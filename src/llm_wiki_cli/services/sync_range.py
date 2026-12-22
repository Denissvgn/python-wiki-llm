"""Read-only planning from a verified landing through the current Git tip.

The trusted caller identifies the last accepted landing. A requested range is
an attribution hint, never a way to narrow the sync inventory or guards.
Plans describe a disposable ordinary preview and confer no write authority.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path

from llm_wiki_engine.analysis_compatibility import producer_contracts
from llm_wiki_engine.host import current_host, discarding_output, using_host
from llm_wiki_engine.io import read_md
from llm_wiki_engine.knowledge_artifacts import KnowledgeCommitResult
from llm_wiki_engine.knowledge_evidence import hash_file
from llm_wiki_engine.knowledge_model import WorkingTreeState
from llm_wiki_engine.layout import DEFAULT_LAYOUT
from llm_wiki_engine.progress import with_progress
from llm_wiki_engine.section_ownership import SectionObservation, observe_page_sections
from llm_wiki_engine.sync_manifest import SyncManifest
from llm_wiki_engine.wiki_surface import collect_wiki_pages

from . import change_selection, knowledge_reuse, sync_analysis_cache, sync_runtime as sync
from .drift_content import ContentMismatch, verify_generated_content
from .drift_owners import _generator_inventory
from .drift_snapshots import DriftSnapshots, DriftSource, _PrivateHost, open_drift_snapshots
from .extraction_jobs import extraction_job_request_for
from .helper_runtime import PreparedHelperHandle
from .inventory_cache import InventoryCacheOptions
from .knowledge_orchestration import capture_committed_knowledge, runtime_source_snapshot_hash
from .sync_guards import GuardCategory, SyncGuard, SyncGuardPlan
from .sync_transitions import PageTransition
from .team import TEAM_CONFIG_PATH, accepted_ownership


@dataclass(frozen=True)
class PageChange:
    """Whole-page hashes and both sides of each changed section, including removals."""

    path: str
    before: str | None
    after: str | None
    sections: tuple[tuple[SectionObservation | None, SectionObservation | None], ...]


@dataclass(frozen=True)
class StorageInput:
    path: str
    digest: str
    needs_write: bool


@dataclass(frozen=True)
class SyncRangePlan:
    """Discovery obligations and actual preview changes stay independent.

    Complete planning can still require review or protective holds. Fresh
    maintenance identities are proposal-specific. No watermarks are advanced.
    """

    requested_base: str
    landed_sha: str
    head_sha: str
    guards: SyncGuardPlan = SyncGuardPlan(())
    profile: str = ""
    fallbacks: tuple[str, ...] = ()
    # Inventory is the complete current set, pending is the guard numerator,
    # and affected includes reverse dependencies at either endpoint.
    inventory: frozenset[str] = frozenset()
    pending: frozenset[str] = frozenset()
    removed: frozenset[str] = frozenset()
    affected: frozenset[str] = frozenset()
    candidates: frozenset[str] = frozenset()
    transitions: tuple[PageTransition, ...] = ()
    workflow_moves: tuple[tuple[str, str], ...] = ()
    obligations: tuple[ContentMismatch, ...] = ()
    incomplete_rules: tuple[str, ...] = ()
    pages: tuple[PageChange, ...] = ()
    storage: tuple[StorageInput, ...] = ()
    tombstones: frozenset[str] = frozenset()

    @property
    def expanded(self) -> bool:
        return bool(self.requested_base) and self.requested_base != self.landed_sha

    @property
    def complete(self) -> bool:
        return bool(self.storage) and self.guards.disposition() != "blocked"

    def blocked(self, reason: str, action: str, *, category: GuardCategory = "invalid") -> SyncRangePlan:
        return replace(self, guards=self.guards.failed(category, reason, reason, action))


def _pages(original: Path, staged: Path) -> tuple[PageChange, ...]:
    """Diff the actual full preview. Graph discovery can add work, never subtract it."""
    def sections(page):
        if page is None:
            return {}
        observed = observe_page_sections(read_md(page.path), page.mcp_uri, page.kind)
        return {row.locator: row for row in observed.sections}

    old, new = ({p.relative_path: p for p in collect_wiki_pages(root)} for root in (original, staged))
    changes = []
    for path in sorted(old.keys() | new.keys()):
        before = hash_file(old[path].path) if path in old else None
        after = hash_file(new[path].path) if path in new else None
        if before == after:
            continue
        left, right = sections(old.get(path)), sections(new.get(path))
        changed = tuple((left.get(key), right.get(key)) for key in sorted(left.keys() | right.keys())
                        if left.get(key) != right.get(key))
        changes.append(PageChange(path, before, after, changed))
    return tuple(changes)


def _storage(result: KnowledgeCommitResult) -> tuple[StorageInput, ...]:
    artifacts = (result.surface_index, result.knowledge_index, result.manifest,
                 *result.storage_objects, result.maintenance_adoption)
    return tuple(StorageInput(item.relative_path, item.content_hash, item.needs_write)
                 for item in artifacts if item is not None)


def _inventory(source: DriftSource, prior: SyncManifest):
    expected = {p for p, outcome in source.admission.paths.items() if outcome.state == "extracted"}
    if (not source.admission.complete or source.inventory.inventory.keys() != expected
            or not set(source.snapshot.all_source_paths) <= source.admission.paths.keys()):
        raise ValueError("Incomplete selected source inventory")
    retained = frozenset(prior.sources) | {
        owner.source_path for owner in prior.page_source_mappings.values() if owner.scope == "module"
    }
    return _generator_inventory(source, retained)


def _basis(pair: DriftSnapshots, root: Path, wiki: str) -> tuple[SyncManifest, list[str]]:
    prior = SyncManifest.load(root)
    state = capture_committed_knowledge(root, prior)
    if state.artifacts is None:
        raise ValueError("Unverified landing artifacts")
    knowledge = state.artifacts.knowledge
    baseline = knowledge.bundle.snapshot
    source = pair.base.accepted
    inventory = _inventory(source, prior)
    hashes = source.snapshot.hashes_for(inventory)
    if (hashes != {path: record.get("hash") for path, record in prior.sources.items()}
            or runtime_source_snapshot_hash(source.snapshot, generation_inputs=prior.generation_inputs)
            != baseline.source_snapshot_hash
            or knowledge_reuse.wiki_input_hashes(root)[0] != baseline.markdown_snapshot_hash):
        raise ValueError("The landing does not cover its sources and wiki")
    accepted_ownership(pair.policy.get(TEAM_CONFIG_PATH.as_posix()), wiki_dir=wiki)
    reasons = []
    reuse = prior.generation_inputs.get(knowledge_reuse.REUSE_INPUT_KEY)
    components = source.inventory.analysis_components or {}
    if (knowledge.bundle.producer.plugins
            or any(not record or name not in components
                   or any(record[key] != components[name][key] for key in ("implementation", "runtime"))
                   for name, record in producer_contracts(knowledge.bundle.producer).items())
            or (isinstance(reuse, Mapping)
                and reuse.get("implementation_hash") != knowledge_reuse.implementation_hash())):
        reasons.append("producer-changed-or-unverified")
    if sync_analysis_cache.EXTENSION not in knowledge.extensions:
        reasons.append("analysis-cache-miss")
    return prior, reasons


def _options(source: DriftSource, root: Path, selection: str | None) -> sync._SyncRunOptions:
    return sync._SyncRunOptions(
        src_dir=str(source.snapshot.root), wiki_dir=root, source_selection=selection,
        allow_external_src=False, cache_options=InventoryCacheOptions(enabled=False),
        cache_stats_enabled=False, parallel_jobs=1, job_request=extraction_job_request_for(1),
        plan_reporter=None, helper_cache_dir=None, include_tests=source.snapshot.include_tests,
        force=False, preserve_semantic=True, initialize_surfaces=frozenset(), flow_categories=None,
        exclude_tests=False, dry_run=True, include_plugins=False, openapi_file=None, clear_openapi_file=False,
    )


_FAILURES = (ValueError, KeyError, TypeError, OSError, RuntimeError, OverflowError, MemoryError, sync.SyncAborted)


def _plan(pair: DriftSnapshots, plan: SyncRangePlan, wiki: str, selection: str | None,
          full_scope: bool) -> SyncRangePlan:
    if pair.pr_merge_base is None or pair.pr_merge_base() != pair.base.sha:
        return plan.blocked("unverified-history", "restore-complete-ancestry")
    if not pair.base.source_present or not pair.head.source_present:
        return plan.blocked("missing-source-root", "restore-source-root")
    root = pair.base.root / wiki
    try:
        prior, reasons = _basis(pair, root, wiki)
    except _FAILURES:
        return plan.blocked("unverified-landing", "restore-verified-wiki-and-source", category="ownership")

    if plan.expanded:
        reasons.append("pending-range-expanded")
    if full_scope:
        reasons.append("full-reference")
    if pair.head.changed_controls:
        reasons.append("selection-changed")
    policy_changed = TEAM_CONFIG_PATH.as_posix() in pair.changed_paths
    if policy_changed:
        reasons.append("ownership-policy-changed")
    wiki_changed = any(path.startswith(wiki + "/") for path in pair.changed_paths)
    if wiki_changed:
        reasons.append("wiki-basis-changed")
    # Only ordinary selected source edits are local. Unknown configuration,
    # resolver and lockfile inputs can affect every destination.
    prefix = pair.base.accepted.snapshot.root.relative_to(pair.base.root).as_posix()
    prefix = "" if prefix == "." else prefix + "/"
    local = {prefix + path for endpoint in (pair.base, pair.head)
             for path in endpoint.accepted.admission.paths
             if endpoint.accepted.snapshot.captured_input_kinds.get(path) == ("source",)}
    if pair.changed_paths - local:
        reasons.append("global-input-changed")

    source = pair.head.accepted
    inventory = _inventory(source, prior)
    plan = replace(plan, inventory=frozenset(inventory), profile=pair.head.profile, fallbacks=tuple(reasons))
    options = _options(source, root, selection)
    try:
        prepared = sync._prepare_sync_run(options, captured=replace(source.inventory, inventory=inventory))
    except _FAILURES as exc:
        return replace(plan, guards=sync._failed_guard_plan(plan.guards, exc))
    if not isinstance(prepared, sync._PreparedSyncRun) or prepared.repair_only or prepared.seed_manifest:
        return plan.blocked("missing-baseline", "restore-verified-landing")

    # The private tree has no .git directory. Its complete immutable Git
    # contents are rechecked on exit. Never use the caller's worktree state.
    prepared = replace(prepared, repository_evidence=replace(
        prepared.repository_evidence, evaluated_revision=pair.head.sha, working_tree=WorkingTreeState.CLEAN,
    ))

    guards = sync._sync_guard_plan(options, prepared)
    if policy_changed:
        policy = SyncGuard("policy", "accepted-policy-change", "policy", 1, next_action="review-policy")
        guards = replace(guards, checks=(*guards.checks, policy))
    if any(check.category == "migration" for check in guards.reasons):
        reasons.append("migration")
    pending = prepared.application_diff.affected_sources
    transitions = prepared.page_transitions
    plan = replace(plan, guards=guards, pending=pending, removed=frozenset(prepared.diff.removed_files),
                   transitions=transitions.transitions if transitions else (),
                   candidates=transitions.affected_paths if transitions else frozenset(),
                   workflow_moves=prepared.surface_plan.workflow_moves,
                   fallbacks=tuple(reasons))
    if wiki_changed:
        # Never charge against a head-supplied manifest or overwrite intervening prose.
        return plan.blocked("changed-wiki", "verify-intervening-wiki-landing", category="ownership")
    if pair.head.changed_controls:
        return plan.blocked("selection-changed", "review-accepted-and-proposed-selection", category="policy")

    # A missing optional cache causes cold extraction of both entire trees.
    # With that reconstruction verified, selective attribution is still sound.
    try:
        content = verify_generated_content(
            pair, wiki_dir=wiki, full_scope=bool(set(reasons) - {"analysis-cache-miss"}),
        )
    except _FAILURES:
        return plan.blocked("unavailable-sections", "restore-section-evidence", category="ownership")
    mapping = content.mapping
    affected = mapping.base.paths | mapping.head.paths | pending
    if any(not fact.complete for fact in mapping.analysis):
        reasons.append("uncertain-dependencies")
        affected |= prior.sources.keys() | inventory.keys()
    candidates = {target.path for side in (mapping.base, mapping.head)
                  for target in (*side.targets, *side.views.pages)}
    obligations = (*content.introduced, *content.base_debt, *content.unclassified)
    candidates.update(item.path for item in obligations)
    plan = replace(plan, affected=frozenset(affected), candidates=plan.candidates | candidates,
                   obligations=obligations, incomplete_rules=tuple(r.rule for r in content.rules if not r.complete),
                   fallbacks=tuple(reasons))
    if not content.complete or content.unclassified:
        plan = plan.blocked("incomplete-section-evidence", "resolve-source-and-section-ownership", category="ownership")
    captures = []
    pages = []
    try:
        sync._simulate_sync_dry_run(
            options, replace(prepared, guard_plan=guards), capture_artifacts=captures.append,
            scratch_parent=pair.base.root.parent,
            visit_staged=lambda staged: pages.extend(_pages(root, staged)),
        )
    except _FAILURES as exc:
        return replace(plan, guards=sync._failed_guard_plan(plan.guards, exc))
    result, = captures
    return replace(plan, pages=tuple(pages), storage=_storage(result),
                   candidates=plan.candidates | {page.path for page in pages},
                   tombstones=frozenset(result.committed_manifest.tombstones))


def plan_sync_range(
    repository: Path, diff: str, *, landed_sha: str, source_root: str = ".",
    wiki_dir: str = DEFAULT_LAYOUT.wiki_dir, source_selection: str | None = None,
    include_tests: tuple[str, ...] = (), trusted_helpers: tuple[PreparedHelperHandle, ...] = (),
    full_scope: bool = False,
) -> SyncRangePlan:
    """Plan from a trusted accepted Git commit, never from a caller-selected subset.

    Both endpoints are always extracted cold. Narrowing only concerns attribution
    and section discovery. The reference preview always uses the entire inventory.
    Missing history cannot be recovered from cache or a head-supplied manifest.
    """
    if not isinstance(landed_sha, str) or not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", landed_sha):
        raise ValueError("Expected the full accepted landing SHA")
    wiki = change_selection._safe_diff_path(wiki_dir)
    change_selection.parse_diff_range(diff)
    plan = SyncRangePlan("", landed_sha, "")
    try:
        requested = change_selection.select_diff_range(repository, diff, source_root=source_root)
        plan = replace(plan, requested_base=requested.base_sha, head_sha=requested.head_sha)
        if requested.head_sha != change_selection._resolve_endpoint(repository, "HEAD", "current"):
            return plan.blocked("stale-head", "select-current-head")
        effective = change_selection.select_diff_range(
            repository, f"{landed_sha}..{requested.head_sha}", source_root=source_root,
        )
        if effective.base_sha != landed_sha or effective.head_sha != requested.head_sha:
            return plan.blocked("git-identity-mismatch", "verify-commit-identities")
    except ValueError:
        return plan.blocked("missing-history", "restore-local-commits")
    try:
        with open_drift_snapshots(
            repository, effective, policy_sha=landed_sha, source_selection=source_selection,
            include_tests=include_tests, trusted_helpers=trusted_helpers, capture_implementation=True,
        ) as pair, using_host(_PrivateHost(pair.head.root, dict(current_host().environ))), discarding_output():
            result = with_progress(None, _plan, pair, plan, wiki, source_selection, full_scope)
    except _FAILURES:
        return plan.blocked("incomplete-capture", "verify-source-providers-and-committed-inputs")
    try:
        if result.head_sha == change_selection._resolve_endpoint(repository, "HEAD", "current"):
            return result
    except ValueError:
        pass
    return plan.blocked("stale-head", "select-current-head")

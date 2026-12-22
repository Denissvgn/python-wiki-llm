"""Local drift checks over pinned Git objects, without write or PR authority."""

from __future__ import annotations

from dataclasses import replace
import os
from pathlib import Path
import shutil
import sys

from llm_wiki_engine.knowledge_evidence import hash_json
from llm_wiki_engine.source_selection import locate_exact_repository_path
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME
from . import change_selection, helper_cache
from .drift_content import verify_generated_content
from .drift_dependencies import compare_dependencies
from .drift_evidence import Collector
from .drift_facts import RuleFacts
from .drift_openapi import compare_openapi
from .drift_ownership import _structural
from .drift_python import compare_python
from .drift_render import render_drift_reports
from .drift_report import build_drift_report
from .drift_snapshots import DriftSnapshotError, DriftSnapshots, open_drift_snapshots
from .extractor_helpers import HELPER_CACHE_DIRNAME, SUPPORTED_HELPERS
from .sync_service import SyncCheckRequest, SyncRequestError, sync_check_request_from_args
from .team import TEAM_CONFIG_PATH, TeamConfigError, accepted_ownership

_LOCAL_LIMIT = "Local checks do not verify PR identity, writer authority or editorial approval."
_BOOTSTRAP = "Restore the committed wiki baseline or bootstrap a new wiki separately, commit it, then rerun the check."
_HISTORICAL_BASELINE = "Choose a base commit with a verified wiki baseline or run sync --check for the committed head alone"


def _repository() -> Path:
    cwd = Path.cwd().resolve()
    root = next((path for path in (cwd, *cwd.parents) if (path / ".git").exists()), None)
    if root is None:
        raise ValueError("Run the read-only drift check inside a Git working tree with a committed source snapshot")
    git = shutil.which("git")
    if not git or Path(git).resolve().is_relative_to(root):
        raise ValueError("Drift check requires a trusted Git executable outside the target working tree")
    raw = change_selection._range_git(
        root, "rev-parse", "--show-toplevel", error="Cannot resolve the local Git working tree",
    )
    result = Path(os.fsdecode(raw.removesuffix(b"\n").removesuffix(b"\r"))).resolve(strict=True)
    if result != root:
        raise ValueError("Cannot bind the drift check to the Git working tree")
    return root


def _root_path(root: Path, value: str | Path) -> str:
    # Scope is relative to the repository, independent of invocation directory.
    # Do not resolve the worktree's source or wiki, which may have changed.
    if not os.fspath(value):
        raise ValueError("Drift check roots must be nonempty committed repository paths")
    path = Path(value)
    if ".." in path.parts:
        raise ValueError("Drift check roots must be within the committed repository")
    if path.is_absolute():
        try:
            path = path.relative_to(root)
        except ValueError:
            raise ValueError("Drift check roots must be within the committed repository") from None
    result = path.as_posix()
    return result if result == "." else change_selection._safe_diff_path(result)


def _trusted_helpers(root: Path, requested: str | Path | None):
    # Never consult a project-local cache, even indirectly through an ambient
    # cache setting. The operator can pre-prepare helpers in a shared location.
    if requested is None:
        directory = helper_cache.user_helper_cache_root().parent
    else:
        if not os.fspath(requested):
            raise DriftSnapshotError("Drift check helper cache must be a nonempty external path")
        directory = root / Path(requested).expanduser()
    directory = directory.resolve()
    cache = (directory / HELPER_CACHE_DIRNAME).resolve()
    if cache.is_relative_to(root):
        if requested is not None:
            raise DriftSnapshotError("Drift check helpers must be prepared outside the target repository")
        return ()
    if not cache.is_dir():
        return ()
    return tuple(
        handle for language in SUPPORTED_HELPERS
        if (handle := helper_cache.lookup_helper(language, root, cache_dir=str(directory))) is not None
    )


def _comparison(selection, wiki: str, mode: str, baseline: str, *, snapshots=None) -> dict:
    return {
        "mode": mode, "base_sha": None if mode == "snapshot" else selection.base_sha,
        "head_sha": selection.head_sha, "source_root": selection.source_root, "wiki_root": wiki,
        "baseline": baseline,
        "provider": snapshots.provider if snapshots else "unavailable",
        "helpers": dict(snapshots.helpers) if snapshots else {},
        "scope_digest": hash_json(["local-drift/v1", mode, wiki, selection.source_root,
                                   snapshots.head.profile if snapshots else "unavailable"]),
        "policy_digest": snapshots.policy_digest if snapshots else hash_json([selection.base_sha, "unavailable"]),
    }


def _report(comparison: dict, facts, rules, findings, *, limitations=()) -> dict:
    return build_drift_report(
        comparison=comparison, rules=rules,
        coverage=[row for fact in facts for row in fact.coverage], findings=findings,
        limitations=sorted({_LOCAL_LIMIT, *limitations, *(gap for fact in facts for gap in fact.limitations)}),
        fallbacks=[], writer={"disposition": "not-evaluated", "reasons": []}, display={}, runtime={},
    )


def _gap(rule: str, origin: str, reason: str, remedy: str) -> RuleFacts:
    request = Collector(origin, "scope")
    return RuleFacts(rule, "1", (request,), (request.unavailable(rule, reason, remedy),), limitations=(reason,))


def _local_policy(snapshots, wiki: str) -> tuple[RuleFacts, list[dict]]:
    request = Collector("accepted-policy", "base")
    name = "local-policy"
    try:
        accepted_ownership(snapshots.policy.get(TEAM_CONFIG_PATH.as_posix()), wiki_dir=wiki)
    except TeamConfigError:
        reason = "Invalid committed team policy"
        row = request.unavailable(name, reason, "Restore a valid accepted team policy and rerun")
        return RuleFacts(name, "1", (request,), (row,), limitations=(reason,)), []
    evidence = RuleFacts(name, "1", (request,), (request.row(name, observed=1, emitted=1),))
    path = TEAM_CONFIG_PATH.as_posix()
    findings = []
    if path in snapshots.changed_paths:
        findings.append({
            "rule": name, "entity": path, "kind": "review", "source": path,
            "before": None, "after": "Committed policy change", "target": {"path": path, "section": "policy"},
            "ownership": "team", "expected_digest": None, "actual_digest": None,
            "reason": "Proposed team policy change", "repair": "Review the policy separately",
        })
    return evidence, findings


def _manifest_present(endpoint, wiki: str) -> bool:
    path = MANIFEST_FILENAME if wiki == "." else f"{wiki}/{MANIFEST_FILENAME}"
    return locate_exact_repository_path(endpoint.root, path) is not None


def _preview_finding(rule, entity, source, before, after, *, remark):
    return {
        "rule": rule, "entity": entity, "kind": "review", "source": source,
        "before": before, "after": after, "target": {"path": source, "section": "source preview"},
        "ownership": "source-only", "expected_digest": None, "actual_digest": None,
        "reason": remark, "repair": "Review source changes against a committed wiki baseline",
    }


def _preview_inputs(snapshots, selection):
    name = "source-preview"
    endpoints = {"base": snapshots.base, "head": snapshots.head}
    collectors, rows, findings = [], [], []
    selected = {}
    for scope, endpoint in endpoints.items():
        selected[scope] = set()
        for control, source in (("accepted", endpoint.accepted), ("proposed", endpoint.proposed)):
            selected[scope].update(source.snapshot.captured_content_hashes)
            if control == "proposed" and source is endpoint.accepted:
                continue
            label = f"{scope}-{control}"
            collectors.extend(source.admission.collectors(scope=label))
            rows.extend(source.admission.evidence(name, scope=label))
    inputs = Collector("committed-source-changes", "range")
    for change in selection.changes:
        before, after = change.before, change.after
        relevant = [side for scope, side in (("base", before), ("head", after))
                    if side and (side.source_path in selected[scope] or side.selection_control)]
        if not relevant:
            continue
        side = relevant[-1]
        path = side.source_path if side.source_path not in (None, ".") else side.path
        findings.append(_preview_finding(
            name, hash_json([before.path if before else None, after.path if after else None]), path,
            f"{before.mode} {before.object_id}" if before else None,
            f"{after.mode} {after.object_id}" if after else None,
            remark=f"Committed source input change ({change.status})",
        ))
    collectors.append(inputs)
    rows.append(inputs.row(name, observed=len(findings), emitted=len(findings)))
    return RuleFacts(name, "1", tuple(collectors), tuple(rows)), findings


def _preview_source_facts(snapshots, selection):
    source, changes = _preview_inputs(snapshots, selection)
    facts = (source, compare_python(snapshots), compare_dependencies(snapshots), compare_openapi(snapshots))
    for fact in facts:
        for change in fact.changes:
            side = change.after or change.before
            assert side is not None  # FactChange requires a genuine before/after change.
            changes.append(_preview_finding(
                fact.rule, change.entity, side.source,
                change.before.value if change.before else None, change.after.value if change.after else None,
                remark=change.reason or f"Static source fact changed ({change.category})",
            ))
    return facts, changes


def _preview(snapshots, selection, wiki, policy, findings, *, missing, head_present):
    if missing and not head_present:
        reason = "No committed wiki manifest is available for the source-only preview"
        recovery = _BOOTSTRAP
    elif missing:
        reason = "The base commit has no wiki manifest. This preview covers source changes only."
        recovery = _HISTORICAL_BASELINE
    else:
        reason = "Wiki verification was not requested for the source-only preview"
        recovery = "Run sync --check against the committed wiki"
    baseline = _gap("wiki-baseline", "baseline", reason, recovery)
    facts, changes = _preview_source_facts(snapshots, selection)
    source = facts[0]
    facts = (*facts, baseline, policy)
    required = {source.rule, baseline.rule, policy.rule}
    rules = {fact.rule: fact.definition(required=fact.rule in required) for fact in facts}
    return _report(_comparison(selection, wiki, "source-only", "missing" if missing else "unavailable",
                               snapshots=snapshots), facts, rules, [*findings, *changes])


def _current_wiki_evidence(snapshots, wiki):
    # The current manifest can define the surfaces to check in its own wiki.
    # It cannot establish what the earlier commit should have contained. Keep
    # the original capture's accepted controls, policy and verified provider.
    current_pair = DriftSnapshots(
        base=snapshots.head, head=snapshots.head, policy_sha=snapshots.policy_sha,
        policy=snapshots.policy, policy_digest=snapshots.policy_digest,
        provider=snapshots.provider, helpers=snapshots.helpers, head_paths=snapshots.head_paths,
    )
    try:
        current = verify_generated_content(current_pair, wiki_dir=wiki, full_scope=True)
    except (ValueError, OSError, RuntimeError, TypeError, KeyError, MemoryError, OverflowError):
        gap = _gap("current-verification", "capture", "Cannot verify the committed current wiki evidence",
                   "Restore trusted current wiki evidence and rerun sync --check")
        return (gap,), {gap.rule: gap.definition(required=True)}, []
    facts = tuple(
        replace(fact, rule=f"current-{fact.rule}", coverage=tuple(
            dict(row, rule=f"current-{fact.rule}") for row in fact.coverage
        )) for fact in (*current.rules, *current.analysis)
    )
    rules = {f"current-{name}": definition for name, definition in current.definitions().items()}
    manifest_verified = bool(current.mapping.base.manifest and current.mapping.head.manifest)
    findings = []
    if manifest_verified:
        findings.extend(
            dict(_structural(item, "structural"), rule="current-generated-head")
            for item in (*current.introduced, *current.base_debt)
        )
    if current.unclassified or not manifest_verified:
        unverified = _gap(
            "current-attribution", "baseline", "Some current wiki obligations could not be verified",
            "Restore the current wiki manifest or incomplete structural evidence and run sync --check",
        )
        facts = (*facts, unverified)
        rules[unverified.rule] = unverified.definition(required=True)
    return facts, rules, findings


def _verify_without_historical_manifest(snapshots, selection, wiki, policy, findings):
    """Report original source evidence and a separately qualified head inspection."""
    source_facts, changes = _preview_source_facts(snapshots, selection)
    gap = _gap(
        "baseline-attribution", "baseline",
        "The base commit has no wiki manifest, so the check cannot determine when drift began.",
        _HISTORICAL_BASELINE,
    )
    facts = (*source_facts, gap, policy)
    required = {source_facts[0].rule, gap.rule, policy.rule}
    rules = {fact.rule: fact.definition(required=fact.rule in required) for fact in facts}
    current_facts, current_rules, current_findings = _current_wiki_evidence(snapshots, wiki)
    rules.update(current_rules)
    return _report(
        _comparison(selection, wiki, "range", "missing", snapshots=snapshots),
        (*facts, *current_facts), rules, [*findings, *changes, *current_findings],
        limitations=(
            "Rules prefixed current- check the head wiki using the original source selection "
            "and the head wiki's recorded generation settings. They cannot establish when drift began.",
        ),
    )


def _verify(snapshots, selection, wiki, mode, *, source_only: bool):
    policy, findings = _local_policy(snapshots, wiki)
    missing = not _manifest_present(snapshots.base, wiki)
    if source_only or missing:
        head_present = _manifest_present(snapshots.head, wiki) if missing else True
        if source_only or not head_present:
            return _preview(snapshots, selection, wiki, policy, findings, missing=missing, head_present=head_present)
        return _verify_without_historical_manifest(snapshots, selection, wiki, policy, findings)
    content = verify_generated_content(snapshots, wiki_dir=wiki, full_scope=mode == "snapshot")
    facts = (*content.rules, *content.analysis, policy)
    rules = content.definitions()
    rules[policy.rule] = policy.definition(required=True)
    for items, kind in (
        (content.introduced, "structural"),
        (content.base_debt, "structural" if mode == "snapshot" else "base-debt"),
        (content.unclassified, "structural"),
    ):
        findings.extend(_structural(item, kind) for item in items)
    if content.unclassified:
        gap = _gap("baseline-attribution", "baseline", "Unverified baseline for a generated obligation",
                   "Restore the committed baseline and repeat structural verification")
        facts = (*facts, gap)
        rules[gap.rule] = gap.definition(required=True)
    baseline = "verified" if content.mapping.base.manifest else "unavailable"
    return _report(_comparison(selection, wiki, mode, baseline, snapshots=snapshots), facts, rules, findings)


def check_sync(request: SyncCheckRequest) -> dict:
    """Produce a deterministic report after both private endpoint trees recheck."""
    root = _repository()
    source = _root_path(root, request.source_root)
    wiki = _root_path(root, request.wiki_root)
    controls = ()
    if request.source_selection is not None:
        override = change_selection._safe_diff_path(request.source_selection)
        controls = (override if source == "." else f"{source}/{override}",)
    if request.diff is None:
        try:
            head = change_selection._resolve_endpoint(root, "HEAD", "snapshot")
        except ValueError as exc:
            raise ValueError(f"{exc}. Commit the source snapshot before checking. {_BOOTSTRAP}") from exc
        selection = change_selection.GitRangeSelection(head, head, source, ())
        mode = "snapshot"
    else:
        selection = change_selection.select_diff_range(root, request.diff, source_root=source, selection_controls=controls)
        mode = "source-only" if request.source_only else "range"
    try:
        helpers = _trusted_helpers(root, request.helper_cache_dir)
        with open_drift_snapshots(
            root, selection, policy_sha=selection.base_sha, source_selection=request.source_selection,
            include_tests=request.include_tests, trusted_helpers=helpers, allow_partial=True,
        ) as snapshots:
            report = _verify(snapshots, selection, wiki, mode, source_only=request.source_only)
        return report
    except (ValueError, OSError, RuntimeError, TypeError, KeyError, MemoryError, OverflowError) as exc:
        reason = str(exc) if isinstance(exc, DriftSnapshotError) else "Cannot verify the committed drift evidence"
        unavailable = _gap("snapshot-inputs", "capture", reason,
                           "Restore trusted local commits, providers and prepared helpers, then rerun the check")
        return _report(_comparison(selection, wiki, mode, "unavailable"), (unavailable,),
                       {unavailable.rule: unavailable.definition(required=True)}, [])


def run_check_cli(args) -> None:
    """Validate options before analysis, then emit only the selected report."""
    try:
        request = sync_check_request_from_args(args)
        report = render_drift_reports(check_sync(request))
    except (SyncRequestError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    print(report.json if request.output_format == "json" else report.markdown, end="")
    raise SystemExit(report.exit_code)

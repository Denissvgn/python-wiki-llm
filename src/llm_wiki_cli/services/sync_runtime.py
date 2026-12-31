"""Incremental wiki sync — update only pages whose source has changed.

Workflow:
    1. Classify the wiki lifecycle, loading a managed manifest, safely seeding a
       legacy wiki with ``index.md``, or routing pristine/partial targets to
       bootstrap/migration before source extraction.
    2. Hash every source file in the current AST inventory.
    3. Compute a diff: new / changed / unchanged / removed files, moved classes.
    4. Apply changes surgically: regenerate pages for new/changed files, add a
       deprecation warning to pages whose source was removed, skip everything else.
    5. Rebuild index.md and append a log entry if anything changed.
    6. Save the updated manifest.
"""

from __future__ import annotations

from llm_wiki_engine.layout import DEFAULT_LAYOUT

from llm_wiki_engine.maintenance_protocol import STORAGE_LOCK_FILENAME, unlink_maintenance_page
from llm_wiki_engine.knowledge_links import iter_resolved_page_links
from .workflow_migration import (
    WorkflowDestination,
    continues_workflow,
    has_generated_surface_shape as _has_generated_surface_shape,
    has_neutral_generated_behavior as _has_neutral_generated_behavior,
    recorded_workflow,
    rendered_workflow_targets as _rendered_workflow_targets,
    rewrite_workflow_links,
)

from contextlib import contextmanager, nullcontext, suppress
from contextvars import ContextVar

from llm_wiki_engine.progress import observed_phase, record_counts

import os
import json
import re
import shutil
import tempfile
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass, field, replace
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Callable, Iterable, Mapping, Optional

from .. import __version__
from llm_wiki_engine.contracts import INITIALIZABLE_SURFACES
from ..config import PathValidationError, validate_path, validate_source_root
from .api_contracts import (
    ApiContractError,
    attach_routes_to_entry_points,
    build_api_contracts,
    link_entry_point_flows,
    load_openapi_document,
)
from .data_flow import (
    analyze_data_flow,
    analyze_data_flow_detailed,
    build_data_flow_context,
)
from .dependencies import (
    analyze_dependencies,
    build_dependency_observations,
    build_external_dependency_observations,
)
from .entrypoints import (
    build_flow,
    build_flow_context,
    build_flow_detailed,
    entry_points_from_detailed_observations,
    get_detailed_entry_points,
    read_console_scripts,
)
from .extraction_jobs import (
    ExtractionJobPlan,
    ExtractionJobRequest,
    extraction_job_request_for,
    print_extraction_job_plan,
)
from .inventory_cache import (
    InventoryCacheOptions,
    cache_options_for,
    cache_options_from_args,
    prepare_cache_options,
    InventoryCacheStats,
    format_cache_stats,
)
from .merge_conflicts import known_texts
from .infrastructure_inventory import (
    get_yaml_infrastructure_inventory,
    infrastructure_display_label,
)
from .infrastructure_sync import (
    InfrastructureSyncError,
    InfrastructureSyncPlan,
    infrastructure_tombstone_markdown,
    build_infrastructure_sync_plan,
    with_infrastructure_deselection_generation_input,
    with_infrastructure_generation_input,
)
from llm_wiki_engine.io import MarkdownEncodingError, read_md, write_md
from llm_wiki_engine.paths import display_project_path, render_shell_command
from .scoped_sync_repair import ScopedRepairBoundary, ScopedRepairError, prepare_boundary, repair_paths
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine import historical_sources as historical
from . import historical_retirement as historical_plan
from . import module_retirement
from llm_wiki_engine.source_retirement import (
    SOURCE_MEMBER_REMOVED_HEADER,
    SourceRetirementError,
    discover_retired_entities,
    read_entity_retirement_state,
    historical_entity_semantics,
    retired_entity_semantics,
    with_entity_retirement_state,
)
from llm_wiki_engine.knowledge_artifacts import (
    ArtifactWriteState,
    KnowledgeCommitResult,
)
from llm_wiki_engine.knowledge_envelope import RepositoryEvidence, build_repository_record
from . import knowledge_reuse
from . import sync_analysis_cache
from llm_wiki_engine.knowledge_evidence import hash_file
from llm_wiki_engine.knowledge_evidence import (
    entity_observation_hash,
    is_valid_sha256,
    module_observation_hash,
)
from llm_wiki_engine.knowledge_evidence import semantic_hash_for_file
from llm_wiki_engine.knowledge_governance import (
    GOVERNANCE_FILENAME,
    GOVERNANCE_LOCK_FILENAME,
    GovernanceError,
    GovernanceLedger,
    load_governance,
)
from .governed_names import identity_moves
from .knowledge_orchestration import (
    RUNTIME_GENERATION_OPTION_DEFAULTS,
    RuntimeKnowledgeInputs,
    CommittedKnowledgeState,
    capture_committed_knowledge,
    collect_runtime_repository_evidence,
    retain_recorded_repository_identity,
    committed_governance_bundle_id,
    committed_runtime_provenance,
    finalize_runtime_knowledge,
    runtime_generation_options,
    runtime_graph_analyzer_limitations,
    runtime_generation_options_hash,
    runtime_source_snapshot_hash,
)
from llm_wiki_engine.markdown_sections import (
    WrittenTexts,
    format_table_row as _service_format_table_row,
    is_placeholder_description as _service_is_placeholder_description,
    is_table_separator as _service_is_table_separator,
    normalize_markdown as _service_normalize_markdown,
    preserve_index_custom_sections as _service_preserve_index_custom_sections,
    preserve_level_two_section_exact as _service_preserve_level_two_section_exact,
    preserve_table_description_cells as _service_preserve_table_description_cells,
    replace_section_body as _service_replace_section_body,
    section_body as _service_section_body,
    section_bounds as _service_section_bounds,
    semantic_table_key as _service_semantic_table_key,
    should_preserve_semantic_value as _service_should_preserve_semantic_value,
    split_table_row as _service_split_table_row,
    table_description_cells as _service_table_description_cells,
    trim_blank_lines as _service_trim_blank_lines,
)
from .module_maps import build_module_dependency_maps
from llm_wiki_engine.paths import is_test_source_path, portable_source_root_label
from .plugins import (
    runtime_plugin_fallback_root,
    runtime_project_plugins_enabled,
)
from llm_wiki_engine.source_selection import (
    SourceSelectionError,
    SourceSelectionPolicy,
    path_is_selected,
    resolve_source_selection,
    validate_persisted_source_selection_identity,
)
from .source_snapshot import (
    SourceSnapshot,
    build_source_snapshot,
    source_snapshot_matches_current_files,
    format_unsupported_source_summary,
    unsupported_source_summary,
)
from llm_wiki_engine.sync_manifest import (
    EVIDENCE_NOT_RECORDED,
    LEGACY_EVIDENCE_UNAVAILABLE,
    MANIFEST_FILENAME,
    MANIFEST_REPAIR_UNAVAILABLE,
    MANIFEST_STATE_UNAVAILABLE,
    MANIFEST_VERSION,  # noqa: F401 - compatibility re-export
    ManifestPageSource,
    SourceSelectionPruneResult,
    SyncManifest,
    generated_semantics_for_file,
    prune_manifest_for_source_selection,
    retained_concept_page_paths,
)
from .sync_analysis import (
    SyncDiff,
    SyncOwnershipError,
    compute_sync_diff as _compute_diff,
)
from .sync_generated_sections import plan_generated_source_repairs, repair_source_sections
from .described_pages import rows_of_former_page
from .sync_transitions import (
    PageTransition, PageTransitionPlan, ReleasedPageInputs, find_missing_source_pages,
    plan_page_transitions,
    source_page_custody,
)
from llm_wiki_engine.sync_transition_execution import (
    PageTransitionExecution,
    assert_no_pending_page_moves,
    preview_maintenance_preimages,
)
from .wiki_lifecycle import (
    WikiLifecycleState,
    bootstrap_guidance,
    classify_wiki_lifecycle,
    migration_guidance,
)
from llm_wiki_engine.section_ownership import (
    SemanticMergeResult,
    merge_entity_semantics as _service_merge_entity_semantics,
    merge_module_semantics as _service_merge_module_semantics,
    merge_semantic_markdown as _service_merge_semantic_markdown,
    replace_generated_section as _service_replace_generated_section,
)
from llm_wiki_engine.wiki_surface import (
    PageKind,
    WikiSurfaceError,
    canonical_path,
    collect_wiki_pages,
    mcp_uri,
)
from llm_wiki_engine.wiki_surface_index import (
    SURFACE_INDEX_FILENAME,
    WIKI_SURFACE_INDEX_SCHEMA_VERSION,
    evaluate_surface_index,
)
from .bootstrap_runtime import (
    _build_entity_relationship_summary_map,
    _build_relationships,
    _generate_api_contracts_md,
    _generate_dependencies_md,
    _generate_entity_md,
    _generate_flow_md,
    _generate_index_md,
    _generate_load_order_md,
    _generate_module_md,
    _generate_workflow_md,
    _generate_infrastructure_md,
    _generated_diagram_style,
    _module_name_from_path,
    _page_name_for_module,
    _source_snapshot_log_lines,
    build_entity_occurrence_page_map,
    build_entity_page_map,
    build_module_page_map,
    shown_docstring,
    shown_semantics,
)
from .extraction_service import (
    InventoryResult,
    get_call_graph,
    get_inventory_result,
    get_docker_inventory,
    print_inventory_failures,
    resolve_call_observations,
    resolve_call_edges,
)
from llm_wiki_engine.host import current_host, deferred_stdout, discarding_stdout, emit, recording_errors
from .sync_guards import SyncGuard, SyncGuardPlan, size_guards
from .sync_service import (
    SYNC_PAGE_COUNTERS,
    SyncError,
    SyncOutcome,
    SyncRequest,
    SyncRequestError,
    SyncStatus,
    uses_sync_check_options,
)

if TYPE_CHECKING:
    from .drift_projection import SyncProjection
    from .merged_pages import Layout
    from .wiki_commits import WikiCommits
    from .wiki_git_delivery import GitDelivery

# Historical private aliases are imported by downstream integrations.
_hash_file = hash_file
_semantic_hash_for_file = semantic_hash_for_file



class SyncAborted(SystemExit):
    """Sync stopped after writing why to the host's stderr.

    ``code`` is the CLI exit status. It derives from ``SystemExit`` so that
    every cleanup path between the stop and the command boundary behaves as it
    did when the command exited; :func:`execute_sync` turns it into
    :class:`SyncError`.
    """


class SyncRequestAborted(SyncAborted):
    """The request's options were rejected before any sync work started."""


class _GuardRefusal(SyncAborted):
    """The write was refused for reasons already present in the plan."""


@dataclass
class _OutcomeRecorder:
    status: SyncStatus = "no-change"
    result: "SyncResult | None" = None
    storage_cleanup: dict | None = None
    historical_release: dict | None = None
    guard_plan: SyncGuardPlan | None = None


_OUTCOME: ContextVar[_OutcomeRecorder | None] = ContextVar("llm_wiki_sync_outcome", default=None)


def _record_outcome(status: SyncStatus, result: object = None) -> None:
    recorder = _OUTCOME.get()
    if recorder is not None:
        recorder.status = status
        recorder.result = result if isinstance(result, SyncResult) else None


# ── Constants ─────────────────────────────────────────────────────────────────

MAX_SYNC_AFFECTED_FILES = 50
MAX_SYNC_AFFECTED_RATIO = 0.30
MIN_SOURCES_FOR_RATIO_GUARD = 10
MAX_INFRASTRUCTURE_AFFECTED_FILES = MAX_SYNC_AFFECTED_FILES
MAX_INFRASTRUCTURE_AFFECTED_RATIO = MAX_SYNC_AFFECTED_RATIO
MIN_INFRASTRUCTURE_SOURCES_FOR_RATIO_GUARD = MIN_SOURCES_FOR_RATIO_GUARD
_SURFACE_POLICY_KEYS = {
    "flows": "flows",
    "dependencies": "dependencies",
    "api-contracts": "api_contracts",
}
MAX_SURFACE_CREATED_PAGES = MAX_SYNC_AFFECTED_FILES
MAX_SURFACE_CREATED_RATIO = MAX_SYNC_AFFECTED_RATIO
MIN_PAGES_FOR_SURFACE_RATIO_GUARD = MIN_SOURCES_FOR_RATIO_GUARD
_GUARD_PATH_SAMPLE_LIMIT = 8
_GUARD_PREVIEW_COMMAND_LIMIT = 3072
_FLOW_CATEGORY_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
_DEPRECATION_HEADER = historical.STALE_HEADER
_FORMER_PAGE_HEADERS = (_DEPRECATION_HEADER, SOURCE_MEMBER_REMOVED_HEADER)
_GENERATED_ENTRY_POINT_RE = re.compile(
    r"(?m)^\*\*Entry point:\*\* `([^`\r\n]+)`"
)


class GeneratedSurfacePruneError(ValueError):
    """A stale generated page cannot be removed without explicit authority."""


class SyncRuntimeRefreshError(ValueError):
    """A runtime-basis transition cannot be applied in the requested mode."""


def _cache_options_from_args(args) -> InventoryCacheOptions:
    return cache_options_from_args(args)


def _print_cache_stats(stats: InventoryCacheStats | None, *, enabled: bool) -> None:
    if not enabled or stats is None:
        return
    for line in format_cache_stats(stats):
        emit(line)


def _is_valid_manifest_hash(value: object) -> bool:
    return is_valid_sha256(value)


def _invalid_manifest_hash_paths(manifest: "SyncManifest") -> list[str]:
    return [
        filepath
        for filepath, info in manifest.sources.items()
        if not _is_valid_manifest_hash(info.get("hash"))
    ]


def _build_manifest_from_inventory(
    inventory: dict,
    src_dir: str,
    *,
    entity_page_cache: dict[tuple[str, str], str] | None = None,
    entity_occurrence_page_cache: dict[tuple[str, str, int], str] | None = None,
    module_page_map: dict[str, str] | None = None,
    surfaces: Mapping[str, Mapping] | None = None,
    generation_inputs: Mapping[str, object] | None = None,
    previous_manifest: SyncManifest | None = None,
    retained_page_paths: Iterable[str] | None = None,
    unknown_evidence_reason: str = EVIDENCE_NOT_RECORDED,
    source_content_hashes: Mapping[str, str] | None = None,
) -> "SyncManifest":
    if entity_page_cache is None:
        _, _, entity_page_cache = _collision_maps(inventory, src_dir)
    if module_page_map is None:
        module_page_map = build_module_page_map(inventory)
    if entity_occurrence_page_cache is None:
        entity_occurrence_page_cache = build_entity_occurrence_page_map(
            inventory, module_page_map
        )
    return SyncManifest.build_from_inventory(
        inventory,
        src_dir,
        entity_page_cache,
        module_page_map,
        entity_occurrence_page_cache=entity_occurrence_page_cache,
        surfaces=surfaces,
        generation_inputs=generation_inputs,
        previous_manifest=previous_manifest,
        retained_page_paths=retained_page_paths,
        unknown_evidence_reason=unknown_evidence_reason,
        source_content_hashes=source_content_hashes,
    )


def _normalize_md(text: str) -> str:
    return _service_normalize_markdown(text)


def _write_md_if_changed(path: Path, text: str) -> str:
    """Write markdown only when content changes.

    Returns ``created``, ``updated``, or ``unchanged``.
    """
    normalized = _normalize_md(text)
    if path.exists():
        existing = _normalize_md(read_md(path))
        if existing == normalized:
            return "unchanged"
        write_md(path, normalized)
        return "updated"
    write_md(path, normalized)
    return "created"


def _section_bounds(lines: list[str], heading: str) -> tuple[int, int, int] | None:
    """Return ``(heading_index, body_start, body_end)`` for a level-2 heading."""
    return _service_section_bounds(lines, heading)


def _trim_blank_lines(lines: list[str]) -> list[str]:
    return _service_trim_blank_lines(lines)


def _section_body(markdown: str, heading: str) -> str | None:
    return _service_section_body(markdown, heading)


def _replace_section_body(markdown: str, heading: str, body: str) -> str:
    return _service_replace_section_body(markdown, heading, body)


def _preserve_level_two_section_exact(
    existing: str, generated: str, heading: str
) -> str:
    """Splice a human-owned level-two section without normalizing its body."""
    return _service_preserve_level_two_section_exact(existing, generated, heading)


def _is_placeholder_description(value: str | None) -> bool:
    return _service_is_placeholder_description(value)


def _should_preserve_semantic_value(
    existing: str | None,
    generated: str | None,
    old_generated: str | None,
) -> bool:
    return _service_should_preserve_semantic_value(
        existing,
        generated,
        old_generated,
    )


def _split_table_row(line: str) -> list[str]:
    return _service_split_table_row(line)


def _format_table_row(cells: list[str]) -> str:
    return _service_format_table_row(cells)


def _is_table_separator(cells: list[str]) -> bool:
    return _service_is_table_separator(cells)


def _semantic_table_key(cell: str) -> str:
    return _service_semantic_table_key(cell)


def _table_description_cells(markdown: str, heading: str) -> dict[str, str]:
    return _service_table_description_cells(markdown, heading)


def _preserve_table_description_cells(
    markdown: str,
    heading: str,
    descriptions: dict[str, str],
    old_descriptions: Mapping[str, str | tuple[str, ...]] | None = None,
) -> tuple[str, int]:
    return _service_preserve_table_description_cells(
        markdown,
        heading,
        descriptions,
        old_descriptions,
    )


def _merge_semantic_markdown(
    existing: str,
    generated: str,
    table_headings: tuple[str, ...],
    *,
    old_description: str | None = None,
    old_table_descriptions: dict[str, dict[str, str]] | None = None,
) -> SemanticMergeResult:
    """Preserve human-written semantic fields in regenerated wiki markdown."""
    return _service_merge_semantic_markdown(
        existing,
        generated,
        table_headings,
        old_description=old_description,
        old_table_descriptions=old_table_descriptions,
    )


def _written_by_syncs(existing: str, old_semantics: Mapping | None, others: Iterable[Mapping]) -> Mapping | None:
    """Return all texts that a sync can have written on a page, first those that it shows."""
    shown = [texts for recorded in (old_semantics, *others) if (texts := shown_semantics(recorded)) is not None]
    if len(shown) < 2:
        return shown[0] if shown else None

    def is_there(texts: Mapping) -> bool:
        text = str(next(iter(texts.get("description", ())), ""))
        return bool(text) and text in existing

    shown.sort(key=lambda texts: not is_there(texts))
    return known_texts(shown)


def _merge_entity_semantics(
    existing: str,
    generated: str,
    old_semantics: Mapping | None = None,
    *,
    docstring: str | None = None,
    others: Iterable[Mapping] = (),
) -> SemanticMergeResult:
    """Keep what a person has written on an entity page.

    The recorded semantics belong to the existing page and the docstring to the
    generated one. ``others`` are those of merged branches.
    """
    return _service_merge_entity_semantics(
        existing, generated, _written_by_syncs(existing, old_semantics, others), description=shown_docstring(docstring),
    )


def _merge_module_semantics(
    existing: str,
    generated: str,
    old_semantics: Mapping | None = None,
    *,
    docstring: str | None = None,
    others: Iterable[Mapping] = (),
) -> SemanticMergeResult:
    """Keep what a person has written on a module page."""
    return _service_merge_module_semantics(
        existing, generated, _written_by_syncs(existing, old_semantics, others), description=shown_docstring(docstring),
    )


# ``SyncManifest`` and its manifest constants are imported above and intentionally
# remain module attributes for one compatibility cycle.


# ── Diff ──────────────────────────────────────────────────────────────────────


def _governance_moves_for_sync(
    diff: SyncDiff,
    manifest: SyncManifest,
    *,
    entity_page_cache: Mapping[tuple[str, str], str],
    page_transitions: PageTransitionPlan | None = None,
    ledger: GovernanceLedger | None = None,
) -> dict[str, str]:
    """Carry identity from the executed plan, or a compatibility diff.

    Older internal callers may supply only a diff; ambiguous route candidates
    in that projection remain excluded. Runtime generation supplies its complete
    validated page plan so occurrence and source ownership stay aligned.
    """

    if page_transitions is not None:
        return identity_moves(page_transitions, ledger)

    candidates: dict[str, set[str]] = {}

    def add(kind: PageKind, old_page: str, new_page: str) -> None:
        if old_page == new_page:
            return
        try:
            old_locator = mcp_uri(kind, old_page)
            new_locator = mcp_uri(kind, new_page)
        except WikiSurfaceError:
            return
        candidates.setdefault(old_locator, set()).add(new_locator)

    for (_entity_name, _filepath, _occurrence), (old_page, new_page) in sorted(
        diff.entity_page_renames.items()
    ):
        add(PageKind.ENTITIES, old_page, new_page)

    for _filepath, (old_page, new_page) in sorted(diff.renamed_module_pages.items()):
        add(PageKind.MODULES, old_page, new_page)

    for entity_name, (old_filepath, new_filepath) in sorted(
        diff.moved_entities.items()
    ):
        old_source = manifest.sources.get(old_filepath)
        if not isinstance(old_source, Mapping):
            continue
        old_entity_pages = old_source.get("entity_pages")
        old_page = (
            str(old_entity_pages[entity_name])
            if isinstance(old_entity_pages, Mapping) and entity_name in old_entity_pages
            else entity_name
        )
        new_page = entity_page_cache.get((entity_name, new_filepath))
        if new_page is not None:
            add(PageKind.ENTITIES, old_page, new_page)

    one_target_per_source = {
        old_locator: next(iter(targets))
        for old_locator, targets in sorted(candidates.items())
        if len(targets) == 1
    }
    source_count_by_target = Counter(one_target_per_source.values())
    return {
        old_locator: target_locator
        for old_locator, target_locator in one_target_per_source.items()
        if source_count_by_target[target_locator] == 1
    }


def _affected_source_files(diff: SyncDiff) -> set[str]:
    return set(diff.affected_sources)


def _source_guards(diff: SyncDiff, manifest: SyncManifest, *, applicable: bool = True):
    return size_guards(
        "sources", len(_affected_source_files(diff)), len(manifest.sources),
        maximum=MAX_SYNC_AFFECTED_FILES, ratio=MAX_SYNC_AFFECTED_RATIO,
        minimum_prior=MIN_SOURCES_FOR_RATIO_GUARD, applicable=applicable,
    )


def _infrastructure_guards(plan: InfrastructureSyncPlan, *, applicable: bool = True):
    return size_guards(
        "infrastructure", plan.affected_count, len(plan.prior_sources),
        maximum=MAX_INFRASTRUCTURE_AFFECTED_FILES, ratio=MAX_INFRASTRUCTURE_AFFECTED_RATIO,
        minimum_prior=MIN_INFRASTRUCTURE_SOURCES_FOR_RATIO_GUARD, applicable=applicable,
    )


def _size_message(
    checks: Iterable[SyncGuard], *, created: int = 0, removed: int = 0,
) -> str | None:
    """Render the first CLI diagnostic without dropping any reasons from the plan."""
    guard = next((g for g in checks if g.category == "size" and g.triggered), None)
    if guard is None:
        return None
    count, prior = guard.numerator, guard.denominator
    assert count is not None
    if guard.dimension == "surfaces":
        action = f"affect {count} page(s) ({created} create, {removed} remove)" if removed else f"create {created} page(s)"
        message = f"surface update would {action}"
        if prior is not None:
            message += f" against {prior} current wiki page(s)"
    else:
        owners = "infrastructure source(s)" if guard.dimension == "infrastructure" else (
            "manifest source file(s)" if prior is not None else "source file(s)"
        )
        amount = str(count) if prior is None else f"{count} of {prior}"
        message = f"sync would affect {amount} {owners}"
    if prior is None:
        return f"{message}, which exceeds the safety limit of {guard.threshold}."
    return f"{message} ({int(count / prior * 100)}%), which exceeds the {guard.threshold}% safety limit."


def _large_diff_message(diff: SyncDiff, manifest: SyncManifest) -> str | None:
    return _size_message(_source_guards(diff, manifest))


def _large_infrastructure_message(plan: InfrastructureSyncPlan) -> str | None:
    return _size_message(_infrastructure_guards(plan))


# ── Apply ─────────────────────────────────────────────────────────────────────


@dataclass
class SyncResult:
    created: int = 0
    updated: int = 0
    metadata_only: int = 0
    skipped: int = 0
    deprecated: int = 0
    preserved_semantic: int = 0
    retired_module_paths: list[str] = field(default_factory=list)
    rendered_module_hashes: dict[str, str] = field(default_factory=dict)
    regenerated_evidence_page_paths: set[str] = field(default_factory=set)


def _record_page_write_state(result: SyncResult | None, state: str) -> None:
    """Fold one deterministic Markdown write state into command page counters."""

    if result is None:
        return
    if state == "created":
        result.created += 1
    elif state == "updated":
        result.updated += 1
    elif state == "unchanged":
        result.skipped += 1
    else:
        raise ValueError(f"unsupported page write state: {state!r}")


def _collision_maps(
    inventory: dict, src_dir: str
) -> tuple[set[str], set[str], dict[tuple[str, str], str]]:
    """Return (colliding_stems, colliding_cls, entity_page_name_cache).

    Uses :func:`build_entity_page_map` for collision-aware entity names.
    The first two sets are retained for API compatibility but are no
    longer consumed directly.
    """
    entity_page_cache = build_entity_page_map(inventory)
    return set(), set(), entity_page_cache


@dataclass(frozen=True)
class _ApplyDiffContext:
    wiki_dir: Path
    src_dir: str
    inventory: dict
    manifest: SyncManifest
    entity_page_cache: dict[tuple[str, str], str]
    entity_occurrence_page_cache: dict[tuple[str, str, int], str]
    module_page_map: dict[str, str]
    relationships: dict
    generated_sections: "_GeneratedSectionContext"
    metadata_only_files: set[str]
    current_entity_page_keys: set[str]
    current_module_page_keys: set[str]
    preserve_semantic: bool
    include_plugins: bool = True
    source_selection_policy: SourceSelectionPolicy | None = None
    page_transitions: PageTransitionPlan | None = None
    transition_execution: PageTransitionExecution | None = None
    previous_entity_counts: dict[str, Counter[str]] = field(default_factory=dict)


@dataclass(frozen=True)
class _GeneratedSectionContext:
    entity_relationship_summaries: Mapping[tuple[str, str], Mapping]
    module_dependency_maps: dict[str, dict] | None = None
    dependency_analysis: dict | None = None


def _empty_generated_section_context() -> "_GeneratedSectionContext":
    return _GeneratedSectionContext(entity_relationship_summaries={})


def _has_existing_module_dependency_sections(wiki_dir: Path) -> bool:
    modules_dir = wiki_dir / "modules"
    if not modules_dir.exists():
        return False
    for path in sorted(modules_dir.glob("*.md")):
        if _section_body(read_md(path), "Local dependency map") is not None:
            return True
    return False


def _fallback_dependency_analysis(
    options: "_SyncRunOptions",
    inventory: dict,
    source_snapshot: SourceSnapshot | None,
) -> dict:
    if source_snapshot is None:
        policy = resolve_source_selection(
            options.src_dir,
            options.source_selection,
        )
        if policy is not None:
            raise SourceSelectionError(
                "source_snapshot",
                "configured sync dependency analysis requires the operation "
                "source snapshot",
            )
    return analyze_dependencies(
        inventory,
        options.src_dir,
        source_snapshot=source_snapshot,
    )


def _build_generated_section_context(
    options: "_SyncRunOptions",
    inventory: dict,
    *,
    call_edges: list[dict] | None = None,
    dependency_analysis: dict | None = None,
    source_snapshot: SourceSnapshot | None = None,
    restore_module_dependencies: bool = False,
) -> "_GeneratedSectionContext":
    call_edges = call_edges if call_edges is not None else resolve_call_edges(inventory)
    entity_relationship_summaries = _build_entity_relationship_summary_map(
        inventory,
        call_edges,
    )
    module_dependency_maps = None
    if restore_module_dependencies or _has_existing_module_dependency_sections(options.wiki_dir):
        dependency_analysis = dependency_analysis or _fallback_dependency_analysis(
            options,
            inventory,
            source_snapshot,
        )
        module_dependency_maps = build_module_dependency_maps(dependency_analysis)
    else:
        dependency_analysis = None
    return _GeneratedSectionContext(
        entity_relationship_summaries=entity_relationship_summaries,
        module_dependency_maps=module_dependency_maps,
        dependency_analysis=dependency_analysis,
    )


def _target_entities_for_diff(diff: SyncDiff, inventory: dict) -> set[tuple[str, str]]:
    target_entities = {
        (cls["name"], filepath)
        for filepath in diff.new_files + diff.changed_files + diff.metadata_only_files
        if filepath in inventory
        for cls in inventory[filepath].get("classes", [])
    }
    for cls_name, (_, new_path) in diff.moved_entities.items():
        if new_path in inventory:
            target_entities.add((cls_name, new_path))
    target_entities.update((name, path) for name, path, _ in diff.entity_page_renames)
    target_entities.update(
        (owner.entity_name, owner.source_path)
        for owner in diff.missing_pages.values() if owner.entity_name is not None
    )
    for filepath in diff.renamed_module_pages:
        if filepath in inventory:
            for cls in inventory[filepath].get("classes", []):
                target_entities.add((cls["name"], filepath))
    return target_entities


def _relationships_for_targets(
    inventory: dict,
    module_page_map: dict[str, str],
    target_entities: set[tuple[str, str]],
) -> dict:
    if not target_entities:
        return {}
    emit(
        f"Building relationships for {len(target_entities)} affected entity target(s)...",
        flush=True,
    )
    relationships = _build_relationships(
        inventory,
        module_page_map,
        target_entities=target_entities,
    )
    emit(
        f"Built affected relationships: {sum(len(v) for v in relationships.values())}.",
        flush=True,
    )
    return relationships


def _refresh_files_for_diff(diff: SyncDiff) -> list[str]:
    return list(
        dict.fromkeys(
            diff.new_files
            + diff.changed_files
            + diff.metadata_only_files
            + [filepath for _, filepath, _ in diff.entity_page_renames]
            + list(diff.renamed_module_pages)
        )
    )


def _file_entity_page_map(
    filepath: str,
    file_data: dict,
    entity_page_cache: dict[tuple[str, str], str],
    entity_occurrence_page_cache: dict[tuple[str, str, int], str] | None = None,
) -> dict[str, str]:
    page_map: dict[str, str] = {}
    seen_names: dict[str, int] = {}
    for cls in file_data.get("classes", []):
        name = cls["name"]
        seen_names[name] = seen_names.get(name, 0) + 1
        page_name = entity_page_cache[(name, filepath)]
        if entity_occurrence_page_cache is not None:
            page_name = entity_occurrence_page_cache.get(
                (name, filepath, seen_names[name]),
                page_name,
            )
        page_map.setdefault(name, page_name)
    return page_map


def _read_transition_page(ctx: _ApplyDiffContext, path: Path) -> str | None:
    assert ctx.transition_execution is not None
    return ctx.transition_execution.read_text(path.relative_to(ctx.wiki_dir).as_posix())


def _write_transition_page(ctx: _ApplyDiffContext, path: Path, text: str) -> str:
    assert ctx.transition_execution is not None
    return ctx.transition_execution.write(path.relative_to(ctx.wiki_dir).as_posix(), text)


def _returned_unchanged(ctx: _ApplyDiffContext, owner: ManifestPageSource, path: str | None) -> bool:
    """Whether the file of a former page is back with the content that the page describes."""
    tombstone = ctx.manifest.tombstones.get(path or "")
    basis = tombstone.last_valid_basis if tombstone is not None else None
    return (basis is not None and owner.source_path in ctx.inventory
            and hash_file(Path(ctx.src_dir) / owner.source_path) == basis.source_content_hash)


def _rows_of_returned_page(ctx: _ApplyDiffContext, item: PageTransition | None) -> WrittenTexts | None:
    """Tell which rows of a former page can go when its file is back.

    Other files can have changed them in the meantime, such as the methods of a
    type in Go. Without such a change, somebody has edited the table.
    """
    tombstone = ctx.manifest.tombstones.get(item.old_path or "") if item is not None else None
    basis = tombstone.last_valid_basis if tombstone is not None else None
    if item is None or basis is None:
        return None
    owner, data = item.owner, ctx.inventory[item.owner.source_path]
    facts = (module_observation_hash(data, inventory_complete=True) if owner.entity_name is None else
             entity_observation_hash(data, owner.entity_name, owner.occurrence or 1, inventory_complete=True))
    return rows_of_former_page if facts != basis.concept_observation_hash else None


def _previous_file_semantics(ctx: _ApplyDiffContext, owner: ManifestPageSource, path: str | None) -> Mapping:
    """Return the texts that the last sync of a file has generated.

    A sync forgets them once the file is gone. A file that returns unchanged
    still generates the same ones.
    """
    source = ctx.manifest.sources.get(owner.source_path)
    if source is not None:
        semantics = source.get("generated_semantics", {})
        return semantics if isinstance(semantics, Mapping) else {}
    if not _returned_unchanged(ctx, owner, path):
        return {}
    return generated_semantics_for_file(owner.source_path, ctx.inventory[owner.source_path])


def _texts_of_merged_branches(ctx: _ApplyDiffContext, path: Path) -> Iterable[Mapping]:
    """Return what merged branches have generated for the class or module of a page."""
    assert ctx.transition_execution is not None
    old_path = ctx.transition_execution.by_path[path.relative_to(ctx.wiki_dir).as_posix()].old_path
    return ctx.manifest.merged.texts.get(old_path, ()) if ctx.manifest.merged is not None else ()


def _previous_module_semantics(ctx: _ApplyDiffContext, path: Path) -> Mapping | None:
    assert ctx.transition_execution is not None
    item = ctx.transition_execution.by_path[path.relative_to(ctx.wiki_dir).as_posix()]
    if item.previous_owner is None:
        return None
    previous = _previous_file_semantics(ctx, item.previous_owner, item.old_path).get("module")
    return previous if isinstance(previous, Mapping) else None


def _previous_entity_semantics(ctx: _ApplyDiffContext, path: Path) -> dict | None:
    assert ctx.transition_execution is not None
    item = ctx.transition_execution.by_path[path.relative_to(ctx.wiki_dir).as_posix()]
    owner = item.previous_owner
    if owner is None or owner.entity_name is None:
        return None
    historical = historical_entity_semantics(ctx.manifest, owner)
    if historical is not None:
        return historical
    source = ctx.manifest.sources.get(owner.source_path)
    if source is None:
        source = {"generated_semantics": _previous_file_semantics(ctx, owner, item.old_path), "entities": [
            str(cls["name"]) for cls in ctx.inventory.get(owner.source_path, {}).get("classes", ())
        ]}
    semantics = source.get("generated_semantics", {})
    if not isinstance(semantics, Mapping):
        return None
    by_occurrence = semantics.get("entity_occurrences", {})
    occurrences = by_occurrence.get(owner.entity_name) if isinstance(by_occurrence, Mapping) else None
    if isinstance(occurrences, list) and owner.occurrence is not None:
        previous = occurrences[owner.occurrence - 1] if owner.occurrence <= len(occurrences) else None
        return previous if isinstance(previous, dict) else None
    if owner.source_path not in ctx.previous_entity_counts:
        ctx.previous_entity_counts[owner.source_path] = Counter(source.get("entities", []))
    if ctx.previous_entity_counts[owner.source_path][owner.entity_name] != 1:
        return None
    entities = semantics.get("entities", {})
    previous = entities.get(owner.entity_name) if isinstance(entities, Mapping) else None
    return previous if isinstance(previous, dict) else None


def _record_page_write(
    result: SyncResult,
    page_kind: str,
    page_name: str,
    write_state: str,
    *,
    metadata_only: bool,
) -> None:
    if write_state == "created":
        result.created += 1
        emit(f"  CREATE {page_kind}: {page_name}")
    elif write_state == "updated":
        if metadata_only:
            result.metadata_only += 1
            emit(f"  METADATA {page_kind}: {page_name}")
        else:
            result.updated += 1
            emit(f"  UPDATE {page_kind}: {page_name}")
    else:
        result.skipped += 1
        emit(f"  SKIP {page_kind} (unchanged): {page_name}")


def _merge_revived_source_page(ctx, path, existing, generated, kind, docstring):
    relative = path.relative_to(ctx.wiki_dir).as_posix()
    row = ctx.manifest.generation_inputs.get(historical.INPUT, {}).get("pages", {}).get(relative)
    if row is None and not ctx.preserve_semantic:
        return None  # Released pages use the ordinary explicit regeneration policy.
    item = ctx.transition_execution.by_path.get(relative) if ctx.transition_execution is not None else None
    body_hash = row["page_hash"] if row is not None else (item.revival_body_hash if item is not None else None)
    if body_hash is None:
        header = next((mark for mark in _FORMER_PAGE_HEADERS if existing is not None and existing.startswith(mark)), None)
        if existing is None or header is None or item is None or not _returned_unchanged(ctx, item.owner, item.old_path):
            return None
        return SemanticMergeResult(repair_source_sections(
            existing.removeprefix(header), generated, kind, relative, docstring, _rows_of_returned_page(ctx, item),
        ))
    from llm_wiki_engine.knowledge_evidence import sha256_bytes
    if existing is None or not historical.page_matches(existing.encode("utf-8"), body_hash):
        raise SourceRetirementError(f"Historical page changed before revival at {relative!r}")
    # Begin from the original body. Replace only recognized generated structures;
    # all authored, mixed-table descriptions, nested and unknown sections stay in place.
    original = existing if sha256_bytes(existing.encode("utf-8")) == body_hash else existing.removeprefix(_DEPRECATION_HEADER)
    return SemanticMergeResult(repair_source_sections(
        original, generated, kind, relative, docstring, _rows_of_returned_page(ctx, item),
    ))


def _keep_own_sections(
    ctx: _ApplyDiffContext, existing: str, merge_result: SemanticMergeResult, *recorded: Mapping | None,
) -> SemanticMergeResult:
    """Keep the sections that somebody has added to the page of a class or module that was gone.

    They are retained authored context. Generated sections still come from the
    new source. ``recorded`` is what syncs have generated for the page before.
    After a merge, a sync also writes pages of unchanged classes again.
    """
    from llm_wiki_engine.markdown_sections import description_parts, is_generated_section, parse_markdown_document

    if not existing.startswith(_FORMER_PAGE_HEADERS) and ctx.manifest.merged is None:
        return merge_result
    generated_doc = parse_markdown_document(merge_result.text, "revived-generated")
    old_doc = parse_markdown_document(existing, "revived-retained")
    known = {section.title.casefold() for section in generated_doc.sections if section.level == 2}
    # A heading of the old docstring is no section of somebody's own.
    for texts in recorded:
        written = shown_docstring((texts or {}).get("description"))
        known.update(title.casefold() for level, title, _ in description_parts(written or "") if level == 2)
    extra = [text for section in old_doc.sections if section.level == 2 and section.title.casefold() not in known
             and not is_generated_section(section.title, text := old_doc.normalized_markdown[section.start:section.end])]
    if not extra:
        return merge_result
    markdown = merge_result.text.rstrip() + "\n\n" + "\n\n".join(section.rstrip() for section in extra) + "\n"
    return replace(merge_result, text=markdown, preserved=merge_result.preserved + len(extra))


def _merge_entity_page(
    ctx: _ApplyDiffContext,
    entity_path: Path,
    generated: str,
    result: SyncResult,
    docstring: str | None,
) -> SemanticMergeResult:
    merge_result = SemanticMergeResult(generated)
    existing = _read_transition_page(ctx, entity_path)
    revived = _merge_revived_source_page(ctx, entity_path, existing, generated, PageKind.ENTITIES, docstring)
    if revived is not None:
        return revived
    if ctx.preserve_semantic and existing is not None:
        previous = _previous_entity_semantics(ctx, entity_path)
        merge_result = _merge_entity_semantics(
            existing,
            generated,
            previous,
            docstring=docstring,
            others=_texts_of_merged_branches(ctx, entity_path),
        )
        merge_result = _keep_own_sections(ctx, existing, merge_result, previous, *_texts_of_merged_branches(ctx, entity_path))
        result.preserved_semantic += merge_result.preserved
    return merge_result


def _merge_module_page(
    ctx: _ApplyDiffContext,
    module_path: Path,
    generated: str,
    result: SyncResult,
    docstring: str | None,
) -> SemanticMergeResult:
    merge_result = SemanticMergeResult(generated)
    existing = _read_transition_page(ctx, module_path)
    revived = _merge_revived_source_page(ctx, module_path, existing, generated, PageKind.MODULES, docstring)
    if revived is not None:
        return revived
    if ctx.preserve_semantic and existing is not None:
        previous = _previous_module_semantics(ctx, module_path)
        merge_result = _merge_module_semantics(
            existing,
            generated,
            previous,
            docstring=docstring,
            others=_texts_of_merged_branches(ctx, module_path),
        )
        merge_result = _keep_own_sections(ctx, existing, merge_result, previous, *_texts_of_merged_branches(ctx, module_path))
        result.preserved_semantic += merge_result.preserved
    return merge_result


def _apply_entity_page(
    ctx: _ApplyDiffContext,
    diff: SyncDiff,
    result: SyncResult,
    filepath: str,
    cls: dict,
    mod_page_name: str,
    entity_page_name: str,
) -> None:
    relative_path = canonical_path(PageKind.ENTITIES, entity_page_name)
    entity_path = ctx.wiki_dir / relative_path

    relationship_summary = ctx.generated_sections.entity_relationship_summaries.get(
        (cls["name"], filepath),
        {},
    )
    generated = _generate_entity_md(
        cls,
        filepath,
        ctx.relationships,
        mod_page_name,
        relationship_summary=relationship_summary,
        module_page_map=ctx.module_page_map,
        diagram_style=_generated_diagram_style(
            "relationships",
            root=ctx.src_dir,
            fallback_root=runtime_plugin_fallback_root(
                ctx.src_dir,
                source_selection_configured=(ctx.source_selection_policy is not None),
            ),
            include_plugins=runtime_project_plugins_enabled(
                ctx.src_dir,
                source_selection_configured=(ctx.source_selection_policy is not None),
                include_plugins=ctx.include_plugins,
            ),
            entity=relationship_summary.get("name"),
            file=relationship_summary.get("file"),
        ),
    )
    merge_result = _merge_entity_page(
        ctx,
        entity_path,
        generated,
        result,
        cls.get("docstring"),
    )
    write_state = _write_transition_page(ctx, entity_path, merge_result.text)
    _record_page_write(
        result,
        "entity",
        entity_page_name,
        write_state,
        metadata_only=filepath in ctx.metadata_only_files,
    )
    result.regenerated_evidence_page_paths.add(relative_path)


def _render_sync_module(filepath, file_data, file_entity_page_map, module_pages, occurrences,
                        dependencies, src_dir, selection_configured, include_plugins):
    module_dependency_map = (dependencies.get(filepath) or {}) if dependencies is not None else None
    return _generate_module_md(
        filepath,
        file_data,
        file_entity_page_map,
        module_dependency_map=module_dependency_map,
        module_page_map=module_pages,
        entity_occurrence_page_map=occurrences,
        diagram_style=_generated_diagram_style(
            "module_dependency",
            root=src_dir,
            fallback_root=runtime_plugin_fallback_root(
                src_dir,
                source_selection_configured=selection_configured,
            ),
            include_plugins=runtime_project_plugins_enabled(
                src_dir,
                source_selection_configured=selection_configured,
                include_plugins=include_plugins,
            ),
            file=filepath,
        )
        if module_dependency_map is not None
        else None,
    )


def _apply_module_page(
    ctx: _ApplyDiffContext,
    diff: SyncDiff,
    result: SyncResult,
    filepath: str,
    file_data: dict,
    mod_page_name: str,
    file_entity_page_map: dict[str, str],
) -> None:
    relative_path = canonical_path(PageKind.MODULES, mod_page_name)
    module_path = ctx.wiki_dir / relative_path

    generated = _render_sync_module(
        filepath, file_data, file_entity_page_map, ctx.module_page_map, ctx.entity_occurrence_page_cache,
        ctx.generated_sections.module_dependency_maps, ctx.src_dir, ctx.source_selection_policy is not None,
        ctx.include_plugins,
    )
    result.rendered_module_hashes[relative_path] = module_retirement.rendered_hash(generated)
    merge_result = _merge_module_page(
        ctx, module_path, generated, result, file_data.get("module_docstring"),
    )
    write_state = _write_transition_page(ctx, module_path, merge_result.text)
    _record_page_write(
        result,
        "module",
        mod_page_name,
        write_state,
        metadata_only=filepath in ctx.metadata_only_files,
    )
    result.regenerated_evidence_page_paths.add(relative_path)


def _apply_refreshed_file_pages(
    ctx: _ApplyDiffContext,
    diff: SyncDiff,
    result: SyncResult,
    refresh_files: list[str],
    *,
    only_pages: frozenset[str] | None = None,
) -> None:
    for filepath in refresh_files:
        file_data = ctx.inventory[filepath]
        mod_page_name = ctx.module_page_map.get(
            filepath, _page_name_for_module(filepath)
        )
        file_entity_page_map = _file_entity_page_map(
            filepath,
            file_data,
            ctx.entity_page_cache,
            ctx.entity_occurrence_page_cache,
        )

        seen_names: dict[str, int] = {}
        for cls in file_data.get("classes", []):
            name = cls["name"]
            seen_names[name] = seen_names.get(name, 0) + 1
            entity_page_name = ctx.entity_occurrence_page_cache.get(
                (name, filepath, seen_names[name]),
                file_entity_page_map[name],
            )
            if only_pages is not None and canonical_path(PageKind.ENTITIES, entity_page_name) not in only_pages:
                continue
            _apply_entity_page(
                ctx,
                diff,
                result,
                filepath,
                cls,
                mod_page_name,
                entity_page_name,
            )
        if only_pages is not None and canonical_path(PageKind.MODULES, mod_page_name) not in only_pages:
            continue
        _apply_module_page(
            ctx,
            diff,
            result,
            filepath,
            file_data,
            mod_page_name,
            file_entity_page_map,
        )


def _record_unchanged_file_skips(
    ctx: _ApplyDiffContext,
    diff: SyncDiff,
    result: SyncResult,
    refresh_files: list[str],
) -> None:
    refresh_file_set = set(refresh_files)
    unchanged_files = [
        filepath
        for filepath in diff.unchanged_files
        if filepath not in refresh_file_set
    ]
    unchanged_pages = sum(
        1 + len(ctx.inventory[filepath].get("classes", []))
        for filepath in unchanged_files
        if filepath in ctx.inventory
    )
    unchanged_sources = set(unchanged_files)
    unchanged_pages -= sum(
        owner.source_path in unchanged_sources
        for owner in (*diff.missing_pages.values(), *diff.generated_page_repairs.values())
    )
    result.skipped += unchanged_pages
    if unchanged_files:
        if diff.missing_pages:
            emit(f"  SKIP surviving source pages: {unchanged_pages} generated page(s)")
        else:
            emit(
                f"  SKIP unchanged source files: {len(unchanged_files)} "
                f"file(s), {unchanged_pages} generated page(s)"
            )


def _deprecate_existing_page(
    path: Path,
    result: SyncResult,
    page_kind: str,
    page_name: str,
    *,
    execution: PageTransitionExecution | None = None,
) -> None:
    relative = (
        execution.retained_paths.get(portable_path_key(f"{path.parent.name}/{path.name}"))
        if execution is not None else None
    )
    if execution is not None and relative is not None:
        text = execution.read_text(relative)
        assert text is not None
        if _DEPRECATION_HEADER not in text:
            if execution.write(relative, _DEPRECATION_HEADER + text) != "unchanged":
                result.deprecated += 1
                emit(f"  DEPRECATE {page_kind}: {page_name}")
        return
    if not path.exists():
        return
    text = read_md(path)
    if _DEPRECATION_HEADER in text:
        return
    write_state = _write_md_if_changed(path, _DEPRECATION_HEADER + text)
    if write_state != "unchanged":
        result.deprecated += 1
        emit(f"  DEPRECATE {page_kind}: {page_name}")


def _departed_pages(
    ctx: _ApplyDiffContext, filepath: str, old_info: Mapping[str, object], sources: Mapping[str, str],
) -> list[str]:
    """Return the pages that a removed file leaves behind, by the names they have now.

    The manifest of an earlier version can lack a page. Its name is a guess
    then, and ``sources`` tells whether it belongs to another file. The pages of
    declarations that were gone before keep the notice they have.
    """
    assert ctx.page_transitions is not None
    retained, tombstones = ctx.page_transitions.retained, ctx.manifest.tombstones
    module = str(old_info.get("module_page") or _module_name_from_path(filepath))
    paths = [
        *(page.final_path for page in retained if page.recorded.source_path == filepath),
        *(f"entities/{name}.md" for name in _removed_entity_page_names(ctx.wiki_dir, filepath, old_info)),
        f"modules/{module}.md",
    ]
    current = {"entities": ctx.current_entity_page_keys, "modules": ctx.current_module_page_keys}
    former = {portable_path_key(path) for path in tombstones.keys() - {page.old_path for page in retained}}
    former.update(portable_path_key(page.final_path) for page in retained if page.old_path in tombstones)
    return [
        path for path in dict.fromkeys(paths)
        if sources.get(portable_path_key(path), filepath) == filepath
        and portable_path_key(path) not in former
        and portable_path_key(Path(path).stem) not in current[Path(path).parent.name]
    ]


def _deprecate_removed_files(
    ctx: _ApplyDiffContext,
    diff: SyncDiff,
    result: SyncResult,
) -> None:
    if not diff.removed_files:
        return
    assert ctx.page_transitions is not None
    retained = ctx.page_transitions.retained
    moved = {page.old_path for page in retained if page.moved}
    sources = {portable_path_key(path): owner.source_path
               for path, owner in ctx.manifest.page_source_mappings.items() if path not in moved}
    sources.update((portable_path_key(page.final_path), page.recorded.source_path) for page in retained)
    if ctx.manifest.merged is not None:
        sources.update(dict.fromkeys(ctx.manifest.merged.of_persons, ""))  # They belong to no file.
    for filepath in diff.removed_files:
        old_info = ctx.manifest.sources.get(filepath)
        if old_info is None:
            old_info = _removed_source_info_from_mappings(ctx.manifest, filepath)
        deselected = ctx.source_selection_policy is not None and not path_is_selected(
            ctx.source_selection_policy, filepath
        )
        for path in _departed_pages(ctx, filepath, old_info, sources):
            page, kind = ctx.wiki_dir / path, "entity" if path.startswith("entities/") else "module"
            if not deselected:
                if path not in diff.module_retirements:
                    _deprecate_existing_page(page, result, kind, page.stem, execution=ctx.transition_execution)
            elif page.is_file():
                # The source still exists, but has left the policy set.
                unlink_maintenance_page(page)
                result.deprecated += 1
                emit(f"  REMOVE deselected {kind}: {page.stem}")


def _removed_source_info_from_mappings(
    manifest: SyncManifest,
    source_path: str,
) -> dict:
    """Recover page coordinates for a repair-pending removed source."""

    module_page = _module_name_from_path(source_path)
    entities: list[str] = []
    entity_pages: dict[str, str] = {}
    occurrences: list[dict[str, object]] = []
    for page_path, mapping in manifest.page_source_mappings.items():
        if mapping.source_path != source_path:
            continue
        page_name = Path(page_path).stem
        if mapping.scope == "module":
            module_page = page_name
            continue
        assert mapping.entity_name is not None
        assert mapping.occurrence is not None
        entities.append(mapping.entity_name)
        entity_pages.setdefault(mapping.entity_name, page_name)
        occurrences.append(
            {
                "name": mapping.entity_name,
                "page": page_name,
                "occurrence": mapping.occurrence,
            }
        )
    return {
        "entities": entities,
        "entity_pages": entity_pages,
        "entity_page_occurrences": occurrences,
        "module_page": module_page,
    }


def _replace_generated_section(existing: str, generated: str, heading: str) -> str:
    return _service_replace_generated_section(existing, generated, heading)


def _record_generated_section_write(
    result: SyncResult,
    diff: SyncDiff,
    filepath: str,
    page_kind: str,
    section_label: str,
    page_name: str,
) -> None:
    result.updated += 1
    if filepath in diff.unchanged_files and result.skipped > 0:
        result.skipped -= 1
    emit(f"  UPDATE {page_kind} {section_label}: {page_name}")


def _refresh_entity_relationship_sections(
    ctx: _ApplyDiffContext,
    diff: SyncDiff,
    result: SyncResult,
) -> None:
    for filepath, file_data in ctx.inventory.items():
        mod_page_name = ctx.module_page_map.get(
            filepath, _page_name_for_module(filepath)
        )
        seen_names: dict[str, int] = {}
        for cls in file_data.get("classes", []):
            name = cls["name"]
            seen_names[name] = seen_names.get(name, 0) + 1
            page_name = ctx.entity_occurrence_page_cache.get(
                (name, filepath, seen_names[name]),
                ctx.entity_page_cache[(name, filepath)],
            )
            entity_path = ctx.wiki_dir / "entities" / f"{page_name}.md"
            if not entity_path.exists():
                continue
            relationship_summary = (
                ctx.generated_sections.entity_relationship_summaries.get(
                    (cls["name"], filepath),
                    {},
                )
            )
            generated = _generate_entity_md(
                cls,
                filepath,
                ctx.relationships,
                mod_page_name,
                relationship_summary=relationship_summary,
                module_page_map=ctx.module_page_map,
                diagram_style=_generated_diagram_style(
                    "relationships",
                    root=ctx.src_dir,
                    fallback_root=runtime_plugin_fallback_root(
                        ctx.src_dir,
                        source_selection_configured=(
                            ctx.source_selection_policy is not None
                        ),
                    ),
                    include_plugins=runtime_project_plugins_enabled(
                        ctx.src_dir,
                        source_selection_configured=(
                            ctx.source_selection_policy is not None
                        ),
                        include_plugins=ctx.include_plugins,
                    ),
                    entity=relationship_summary.get("name"),
                    file=relationship_summary.get("file"),
                ),
            )
            existing = _read_transition_page(ctx, entity_path)
            if existing is None:
                continue
            refreshed = _replace_generated_section(
                existing,
                generated,
                "Relationships",
            )
            if _write_transition_page(ctx, entity_path, refreshed) == "updated":
                _record_generated_section_write(
                    result,
                    diff,
                    filepath,
                    "entity",
                    "relationships",
                    page_name,
                )


def _refresh_module_dependency_sections(
    ctx: _ApplyDiffContext,
    diff: SyncDiff,
    result: SyncResult,
) -> None:
    module_dependency_maps = ctx.generated_sections.module_dependency_maps
    if module_dependency_maps is None:
        return
    for filepath, file_data in ctx.inventory.items():
        mod_page_name = ctx.module_page_map.get(
            filepath, _page_name_for_module(filepath)
        )
        module_path = ctx.wiki_dir / "modules" / f"{mod_page_name}.md"
        if not module_path.exists():
            continue
        file_entity_page_map = _file_entity_page_map(
            filepath, file_data, ctx.entity_page_cache, ctx.entity_occurrence_page_cache,
        )
        generated = _render_sync_module(
            filepath, file_data, file_entity_page_map, ctx.module_page_map, ctx.entity_occurrence_page_cache,
            ctx.generated_sections.module_dependency_maps, ctx.src_dir, ctx.source_selection_policy is not None,
            ctx.include_plugins,
        )
        result.rendered_module_hashes[f"modules/{mod_page_name}.md"] = module_retirement.rendered_hash(generated)
        existing = _read_transition_page(ctx, module_path)
        if existing is None:
            continue
        refreshed = _replace_generated_section(
            existing,
            generated,
            "Local dependency map",
        )
        if _write_transition_page(ctx, module_path, refreshed) == "updated":
            _record_generated_section_write(
                result,
                diff,
                filepath,
                "module",
                "local dependency map",
                mod_page_name,
            )


def _refresh_generated_sections(
    ctx: _ApplyDiffContext,
    diff: SyncDiff,
    result: SyncResult,
) -> None:
    _refresh_entity_relationship_sections(ctx, diff, result)
    _refresh_module_dependency_sections(ctx, diff, result)


def _apply_diff_page_maps(
    inventory: dict,
    src_dir: str,
    entity_page_cache: dict[tuple[str, str], str] | None,
    entity_occurrence_page_cache: dict[tuple[str, str, int], str] | None,
    module_page_map: dict[str, str] | None,
) -> tuple[
    dict[tuple[str, str], str],
    dict[tuple[str, str, int], str],
    dict[str, str],
]:
    if entity_page_cache is None:
        _, _, entity_page_cache = _collision_maps(inventory, src_dir)
    if module_page_map is None:
        module_page_map = build_module_page_map(inventory)
    if entity_occurrence_page_cache is None:
        entity_occurrence_page_cache = build_entity_occurrence_page_map(
            inventory, module_page_map
        )
    return entity_page_cache, entity_occurrence_page_cache, module_page_map


def _build_apply_diff_context(
    *,
    wiki_dir: Path,
    src_dir: str,
    inventory: dict,
    manifest: SyncManifest,
    entity_page_cache: dict[tuple[str, str], str],
    entity_occurrence_page_cache: dict[tuple[str, str, int], str],
    module_page_map: dict[str, str],
    relationships: dict,
    generated_sections: _GeneratedSectionContext | None,
    diff: SyncDiff,
    preserve_semantic: bool,
    include_plugins: bool,
    source_selection_policy: SourceSelectionPolicy | None,
    released_inputs: ReleasedPageInputs | None = None,
    source_content_hashes: Mapping[str, str] | None = None,
) -> _ApplyDiffContext:
    transitions = _plan_source_page_transitions(
        wiki_dir, manifest, inventory, diff, module_page_map, entity_occurrence_page_cache,
        source_selection_policy=source_selection_policy, released_inputs=released_inputs,
        source_content_hashes=source_content_hashes,
    )
    if diff.generated_page_repairs:
        transitions, _ = plan_generated_source_repairs(
            wiki_dir, transitions, manifest, inventory, module_page_map, entity_occurrence_page_cache,
            module_renderer=_generate_module_md, entity_renderer=_generate_entity_md,
        )
    return _ApplyDiffContext(
        wiki_dir=wiki_dir,
        src_dir=src_dir,
        inventory=inventory,
        manifest=manifest,
        entity_page_cache=entity_page_cache,
        entity_occurrence_page_cache=entity_occurrence_page_cache,
        module_page_map=module_page_map,
        relationships=relationships,
        generated_sections=generated_sections or _empty_generated_section_context(),
        metadata_only_files=set(diff.metadata_only_files),
        current_entity_page_keys={portable_path_key(name) for name in entity_occurrence_page_cache.values()},
        current_module_page_keys={portable_path_key(name) for name in module_page_map.values()},
        preserve_semantic=preserve_semantic,
        page_transitions=transitions,
        include_plugins=include_plugins,
        source_selection_policy=source_selection_policy,
    )


def _apply_planned_diff(ctx, diff, result, refresh_files, execution=None, *, refresh_unchanged_sections=True) -> None:
    assert ctx.page_transitions is not None
    if execution is None:
        with PageTransitionExecution(ctx.wiki_dir, ctx.page_transitions) as local:
            _apply_planned_diff(ctx, diff, result, refresh_files, local, refresh_unchanged_sections=refresh_unchanged_sections)
        return
    execution.apply(ctx.page_transitions)
    ctx = replace(ctx, transition_execution=execution)
    for repair in ctx.page_transitions.retained_page_repairs:
        if execution.write(repair.target, repair.text) == "updated":
            result.updated += 1
            emit(f"  UPDATE retained page {repair.reason}: {repair.target}")
            if repair.reason == "generated sections":
                result.regenerated_evidence_page_paths.add(repair.target)
    refresh_files = list(dict.fromkeys(refresh_files + [
        item.owner.source_path for item in ctx.page_transitions.transitions
        if item.action == "rename" or (item.old_path is not None and item.old_path != item.final_path)
    ]))
    _apply_refreshed_file_pages(ctx, diff, result, refresh_files)
    repair_sources = sorted({
        owner.source_path for owner in diff.missing_pages.values()
    } - set(refresh_files))
    if repair_sources:
        emit(f"Repairing {len(diff.missing_pages)} missing managed source page(s)...")
        _apply_refreshed_file_pages(
            ctx, diff, result, repair_sources, only_pages=frozenset(diff.missing_pages)
        )
    _record_unchanged_file_skips(ctx, diff, result, refresh_files)
    if refresh_unchanged_sections:
        _refresh_generated_sections(ctx, diff, result)
    _deprecate_removed_files(ctx, diff, result)


def _apply_diff(
    diff: SyncDiff,
    wiki_dir: Path,
    inventory: dict,
    src_dir: str,
    manifest: SyncManifest,
    *,
    entity_page_cache: dict[tuple[str, str], str] | None = None,
    entity_occurrence_page_cache: dict[tuple[str, str, int], str] | None = None,
    module_page_map: dict[str, str] | None = None,
    generated_sections: _GeneratedSectionContext | None = None,
    preserve_semantic: bool = True,
    include_plugins: bool = True,
    source_selection_policy: SourceSelectionPolicy | None = None,
    transition_execution: PageTransitionExecution | None = None,
    refresh_unchanged_sections: bool = True,
    source_content_hashes: Mapping[str, str] | None = None,
) -> SyncResult:
    """Regenerate pages for new/changed files, deprecate pages for removed files."""
    entity_page_cache, entity_occurrence_page_cache, module_page_map = (
        _apply_diff_page_maps(
            inventory,
            src_dir,
            entity_page_cache,
            entity_occurrence_page_cache,
            module_page_map,
        )
    )

    target_entities = _target_entities_for_diff(diff, inventory)
    relationships = _relationships_for_targets(
        inventory, module_page_map, target_entities
    )
    refresh_files = _refresh_files_for_diff(diff)
    result = SyncResult()
    ctx = _build_apply_diff_context(
        wiki_dir=wiki_dir,
        src_dir=src_dir,
        inventory=inventory,
        manifest=manifest,
        entity_page_cache=entity_page_cache,
        entity_occurrence_page_cache=entity_occurrence_page_cache,
        module_page_map=module_page_map,
        relationships=relationships,
        generated_sections=generated_sections,
        diff=diff,
        preserve_semantic=preserve_semantic,
        include_plugins=include_plugins,
        source_selection_policy=source_selection_policy,
        released_inputs=transition_execution.plan.released_inputs if transition_execution is not None else None,
        source_content_hashes=source_content_hashes,
    )

    emit("Applying wiki page changes...", flush=True)
    _apply_planned_diff(ctx, diff, result, refresh_files, transition_execution, refresh_unchanged_sections=refresh_unchanged_sections)

    emit("Applied wiki page changes.", flush=True)
    return result


def _removed_entity_page_name(
    wiki_dir: Path,
    cls_name: str,
    filepath: str,
    old_info: dict,
) -> Optional[str]:
    """Resolve the existing entity page for a class whose source file was removed."""
    entity_pages = old_info.get("entity_pages", {})
    candidates: list[str] = []
    if isinstance(entity_pages, dict) and entity_pages.get(cls_name):
        candidates.append(str(entity_pages[cls_name]))

    old_mod_page = old_info.get("module_page", _module_name_from_path(filepath))
    if old_mod_page:
        candidates.append(f"{old_mod_page}_{cls_name}")
    candidates.append(cls_name)

    seen: set[str] = set()
    for page_name in candidates:
        if page_name in seen:
            continue
        seen.add(page_name)
        if (wiki_dir / "entities" / f"{page_name}.md").exists():
            return page_name

    matches = sorted((wiki_dir / "entities").glob(f"*_{cls_name}.md"))
    return matches[0].stem if matches else None


def _removed_entity_page_names(
    wiki_dir: Path, filepath: str, old_info: Mapping[str, object]
) -> list[str]:
    """Return every page of a removed file's classes, including repeated ones."""
    directory = wiki_dir / "entities"
    entities = old_info.get("entities", [])
    names = [
        _removed_entity_page_name(wiki_dir, str(name), filepath, dict(old_info))
        for name in (entities if isinstance(entities, list | tuple) else ())
    ]
    # A class that a file defines twice has one page for each definition.
    occurrences = old_info.get("entity_page_occurrences", [])
    names.extend(
        str(row["page"])
        for row in (occurrences if isinstance(occurrences, list | tuple) else ())
        if isinstance(row, Mapping) and row.get("page")
    )
    # A committed manifest names these pages, so keep to the entity directory.
    return [
        name
        for name in dict.fromkeys(names)
        if name and (directory / f"{name}.md").parent == directory
    ]


# ── run ───────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class _SyncRunOptions:
    src_dir: str
    wiki_dir: Path
    allow_external_src: bool
    cache_options: InventoryCacheOptions
    cache_stats_enabled: bool
    parallel_jobs: int
    job_request: ExtractionJobRequest
    plan_reporter: Callable[[ExtractionJobPlan], None] | None
    helper_cache_dir: str | None
    include_tests: Iterable[str] | None
    force: bool
    preserve_semantic: bool
    initialize_surfaces: frozenset[str]
    flow_categories: frozenset[str] | None
    exclude_tests: bool
    dry_run: bool
    include_plugins: bool
    openapi_file: str | None
    clear_openapi_file: bool
    source_selection: str | Path | None
    writer_refused: bool = False
    captured_revision: str | None = None
    rebuild_knowledge: bool = False
    knowledge_format: str | None = None
    capture_cache_options: InventoryCacheOptions | None = None
    repair_paths: tuple[str, ...] = ()
    retire_missing_sources: tuple[str, ...] = ()
    retire_missing_pages: tuple[str, ...] = ()
    release_historical_pages: tuple[str, ...] = ()
    expected_historical_release: str | None = None
    log_date: str = field(default_factory=lambda: current_host().today().isoformat())
    delivery: GitDelivery | None = None
    commits: WikiCommits | None = None
    layout: Layout | None = None  # What the wiki has from both sides of a merge.


@dataclass(frozen=True)
class _SyncPageMaps:
    module_page_map: dict[str, str]
    entity_page_cache: dict[tuple[str, str], str]
    entity_occurrence_page_cache: dict[tuple[str, str, int], str]


@dataclass(frozen=True)
class _ExtractedSyncInventory:
    result: InventoryResult
    source_snapshot: SourceSnapshot


@dataclass(frozen=True)
class _SyncEntryPointAnalysis:
    entries: list[dict]
    observations: dict


@dataclass(frozen=True)
class _RuntimeGraphObservations:
    resolved_call_edges: list[dict]
    call_observations: dict
    dependency_observations: dict
    entrypoint_observations: dict
    surface_flow_entries: list[dict]
    flows: list[dict]
    rendering_flows: list[dict]
    data_flows: list[dict]
    rendering_data_flows: list[dict]
    external_dependencies: list[dict]
    dependency_analysis: dict | None
    analyzer_limitations: dict[str, tuple[str, ...]] = field(default_factory=dict)


@dataclass(frozen=True)
class _SurfaceInitializationPlan:
    surfaces: dict[str, dict]
    policy_changed: bool
    flow_entries: tuple[dict, ...]
    new_flow_entries: tuple[dict, ...]
    excluded_flow_tests: int
    dependency_inventory: dict
    dependency_analysis: dict | None
    dependency_target_pages: tuple[str, ...]
    new_dependency_pages: tuple[str, ...]
    requested_surfaces: frozenset[str]
    excluded_dependency_tests: int = 0
    api_contracts: dict | None = None
    api_contract_target: bool = False
    new_api_contract_page: bool = False
    generation_inputs: dict[str, object] = field(default_factory=dict)
    generation_inputs_changed: bool = False
    managed_flow_page_paths: frozenset[str] = frozenset()
    managed_workflow_page_paths: frozenset[str] = frozenset()
    new_workflow_page_paths: tuple[str, ...] = ()
    workflow_moves: tuple[tuple[str, str], ...] = ()
    managed_surface_index: bool = False
    prior_surface_source_overrides: tuple[tuple[str, str], ...] = ()
    prior_flow_entries: tuple[dict, ...] = ()
    protected_retirement_paths: tuple[str, ...] = ()

    @property
    def created_pages(self) -> int:
        return (
            len(self.new_flow_entries)
            + len(self.new_workflow_page_paths)
            + len(self.new_dependency_pages)
            + int(self.new_api_contract_page)
        )

    @property
    def has_work(self) -> bool:
        return (
            self.policy_changed
            or self.generation_inputs_changed
            or self.created_pages > 0
        )


@dataclass(frozen=True, kw_only=True)
class _GuardInputs:
    """The same observations apply when a normal sync can reuse its prior output."""

    manifest: "SyncManifest"
    source_snapshot: SourceSnapshot
    application_diff: "SyncDiff"
    surface_plan: _SurfaceInitializationPlan
    infrastructure_plan: InfrastructureSyncPlan
    source_selection_prune: SourceSelectionPruneResult
    module_retirement_plan: module_retirement.ModuleRetirementPlan
    committed_state: CommittedKnowledgeState
    deselected_prose: module_retirement.DeselectedPageEvidence = module_retirement.DeselectedPageEvidence()
    page_transitions: PageTransitionPlan | None = None
    seed_manifest: bool = False
    repair_only: bool = False
    generator_refresh_required: bool = False
    runtime_basis_refresh: bool = False
    generation_profile_changed: bool = False


@dataclass(frozen=True)
class _PreparedSyncRun(_GuardInputs):
    inventory_result: InventoryResult
    inventory: dict
    page_maps: _SyncPageMaps
    diff: "SyncDiff"
    repository_evidence: RepositoryEvidence
    graph_observations: _RuntimeGraphObservations
    runtime_provenance_changed: bool
    log_missing: bool
    guard_plan: SyncGuardPlan | None = None
    prior_generator_version: str | None = None
    evidence_refresh_sources: tuple[str, ...] = ()
    reuse_observations_hash: str | None = None
    entrypoint_analysis: _SyncEntryPointAnalysis | None = None
    contracts: dict | None = None
    analysis_reused: bool = False
    analysis_input_key: dict | None = None
    transition_execution: PageTransitionExecution | None = None
    repair_boundary: ScopedRepairBoundary | None = None
    planned_record_ids: dict[str, str] = field(default_factory=dict, compare=False, repr=False)


@dataclass(frozen=True)
class _ReusedSync:
    artifacts: KnowledgeCommitResult
    cache_stats: InventoryCacheStats | None
    guard_plan: SyncGuardPlan = SyncGuardPlan((), 0, 0, unchanged=True)


@dataclass(frozen=True)
class _GeneratedSurfaceTransition:
    """Prior ownership proof and generated pages that cross the live boundary."""

    retired_page_paths: tuple[str, ...] = ()
    protected_retirement_paths: tuple[str, ...] = ()
    managed_flow_page_paths: frozenset[str] = frozenset()
    managed_workflow_page_paths: frozenset[str] = frozenset()
    workflow_moves: tuple[tuple[str, str], ...] = ()
    managed_surface_index: bool = False
    prior_source_overrides: tuple[tuple[str, str], ...] = ()
    prior_flow_entries: tuple[dict, ...] = ()


def _selection_pruning_has_changes(prepared: _PreparedSyncRun) -> bool:
    return bool(
        prepared.source_selection_prune.deselected_source_paths
        or prepared.source_selection_prune.deselected_page_paths
        or prepared.source_selection_prune.deselected_surface_page_paths
        or prepared.infrastructure_plan.deselected_records
    )


def _applied_sync_has_changes(
    options: _SyncRunOptions,
    prepared: _PreparedSyncRun,
    result: SyncResult,
) -> bool:
    """Return whether this command mode actually changed public wiki state."""

    page_changes = bool(
        result.created
        or result.updated
        or result.metadata_only
        or result.deprecated
    )
    if options.initialize_surfaces:
        return bool(
            prepared.surface_plan.has_work
            or _selection_pruning_has_changes(prepared)
            or prepared.log_missing
            or page_changes
        )
    return bool(
        prepared.diff.has_changes
        or bool(prepared.evidence_refresh_sources)
        or prepared.surface_plan.has_work
        or prepared.infrastructure_plan.has_changes
        or _selection_pruning_has_changes(prepared)
        or prepared.runtime_provenance_changed
        or prepared.log_missing
        or page_changes
    )


def _updated_surface_policies(
    options: _SyncRunOptions, manifest: "SyncManifest"
) -> tuple[dict[str, dict], bool]:
    surfaces = deepcopy(manifest.surfaces)
    if "flows" in options.initialize_surfaces:
        surfaces["flows"] = {
            "enabled": True,
            "categories": (
                sorted(options.flow_categories) if options.flow_categories else None
            ),
            "exclude_tests": options.exclude_tests,
        }
    if "dependencies" in options.initialize_surfaces:
        surfaces["dependencies"] = {
            "enabled": True,
            "exclude_tests": options.exclude_tests,
        }
    if "api-contracts" in options.initialize_surfaces or options.openapi_file:
        surfaces["api_contracts"] = {"enabled": True}
    return surfaces, surfaces != manifest.surfaces


def _surface_policy(surfaces: Mapping[str, Mapping], key: str) -> Mapping | None:
    value = surfaces.get(key)
    return value if isinstance(value, Mapping) else None


def _filtered_surface_inventory(inventory: dict, *, exclude_tests: bool) -> dict:
    if not exclude_tests:
        return inventory
    return {
        filepath: file_data
        for filepath, file_data in inventory.items()
        if not is_test_source_path(filepath)
    }


def _flow_plan(
    options: _SyncRunOptions,
    surfaces: Mapping[str, Mapping],
    entry_points: list[dict],
    *,
    allow_legacy_creation: bool,
) -> tuple[tuple[dict, ...], tuple[dict, ...], int]:
    flows_dir = options.wiki_dir / PageKind.FLOWS.value
    existing_ids = (
        {path.stem for path in flows_dir.glob("*.md") if path.is_file()}
        if flows_dir.exists()
        else set()
    )
    policy = _surface_policy(surfaces, "flows")
    if policy is None:
        enabled = bool(existing_ids) and allow_legacy_creation
        categories = None
        exclude_tests = False
    else:
        enabled = bool(policy.get("enabled", False))
        raw_categories = policy.get("categories")
        categories = (
            {str(category) for category in raw_categories}
            if isinstance(raw_categories, list)
            else None
        )
        exclude_tests = bool(policy.get("exclude_tests", False))

    category_entries = [
        entry
        for entry in entry_points
        if categories is None or entry.get("category") in categories
    ]
    excluded_tests = sum(
        1
        for entry in category_entries
        if exclude_tests and is_test_source_path(entry.get("file"))
    )
    allowed_new = {
        str(entry.get("id"))
        for entry in category_entries
        if enabled
        and entry.get("id")
        and not (exclude_tests and is_test_source_path(entry.get("file")))
    }
    target_ids = existing_ids | allowed_new
    target_entries = tuple(
        entry for entry in entry_points if str(entry.get("id")) in target_ids
    )
    new_entries = tuple(
        entry for entry in target_entries if str(entry.get("id")) not in existing_ids
    )
    return target_entries, new_entries, excluded_tests


def _dependency_plan(
    options: _SyncRunOptions,
    surfaces: Mapping[str, Mapping],
    inventory: dict,
    *,
    source_snapshot: SourceSnapshot | None = None,
    cached_analysis: dict | None = None,
) -> tuple[dict, dict | None, tuple[str, ...], tuple[str, ...], int]:
    existing = tuple(
        stem
        for stem, _label in _ARCHITECTURE_PAGES
        if (options.wiki_dir / f"{stem}.md").exists()
    )
    policy = _surface_policy(surfaces, "dependencies")
    if policy is None:
        target_pages = existing
        exclude_tests = False
    elif policy.get("enabled", False):
        target_pages = tuple(stem for stem, _label in _ARCHITECTURE_PAGES)
        exclude_tests = bool(policy.get("exclude_tests", False))
    else:
        target_pages = existing
        exclude_tests = False

    dependency_inventory = _filtered_surface_inventory(
        inventory, exclude_tests=exclude_tests
    )
    excluded_tests = len(inventory) - len(dependency_inventory)
    analysis = (
        cached_analysis or analyze_dependencies(
            dependency_inventory,
            options.src_dir,
            source_snapshot=source_snapshot,
        )
        if target_pages
        else None
    )
    has_nodes = bool(analysis and analysis["graph"]["nodes"])
    new_pages = tuple(
        stem
        for stem in target_pages
        if has_nodes and not (options.wiki_dir / f"{stem}.md").exists()
    )
    active_targets = tuple(dict.fromkeys((*existing, *new_pages)))
    return dependency_inventory, analysis, active_targets, new_pages, excluded_tests


def _build_surface_initialization_plan(
    options: _SyncRunOptions,
    manifest: "SyncManifest",
    inventory: dict,
    entry_points: list[dict],
    *,
    source_changed: bool,
    api_contracts: dict | None,
    generation_inputs: Mapping[str, object],
    source_snapshot: SourceSnapshot | None = None,
    cached_dependency_analysis: dict | None = None,
) -> _SurfaceInitializationPlan:
    surfaces, policy_changed = _updated_surface_policies(options, manifest)
    include_all_enabled = not options.initialize_surfaces
    if include_all_enabled or "flows" in options.initialize_surfaces:
        flow_entries, new_flow_entries, excluded_flow_tests = _flow_plan(
            options,
            surfaces,
            entry_points,
            allow_legacy_creation=source_changed,
        )
    else:
        flow_entries, new_flow_entries, excluded_flow_tests = (), (), 0
    if include_all_enabled or "dependencies" in options.initialize_surfaces:
        (
            dependency_inventory,
            dependency_analysis,
            target_pages,
            new_pages,
            excluded_dependency_tests,
        ) = _dependency_plan(
            options,
            surfaces,
            inventory,
            source_snapshot=source_snapshot,
            cached_analysis=cached_dependency_analysis,
        )
    else:
        dependency_inventory = inventory
        dependency_analysis = None
        target_pages = ()
        new_pages = ()
        excluded_dependency_tests = 0
    api_selected = (
        include_all_enabled
        or "api-contracts" in options.initialize_surfaces
        or bool(options.openapi_file)
        or options.clear_openapi_file
        or dict(generation_inputs) != manifest.generation_inputs
    )
    api_policy = _surface_policy(surfaces, "api_contracts")
    api_contract_path = options.wiki_dir / f"{PageKind.API_CONTRACTS.value}.md"
    api_contract_target = api_selected and bool(
        api_contract_path.exists()
        or (api_policy and api_policy.get("enabled", False))
        or generation_inputs.get("openapi")
        or options.openapi_file
        or "api-contracts" in options.initialize_surfaces
    )
    new_api_contract_page = api_contract_target and not api_contract_path.exists()
    return _SurfaceInitializationPlan(
        surfaces=surfaces,
        policy_changed=policy_changed,
        flow_entries=flow_entries,
        new_flow_entries=new_flow_entries,
        excluded_flow_tests=excluded_flow_tests,
        dependency_inventory=dependency_inventory,
        dependency_analysis=dependency_analysis,
        dependency_target_pages=target_pages,
        new_dependency_pages=new_pages,
        excluded_dependency_tests=excluded_dependency_tests,
        api_contracts=api_contracts if api_contract_target else None,
        api_contract_target=api_contract_target,
        new_api_contract_page=new_api_contract_page,
        generation_inputs=deepcopy(dict(generation_inputs)),
        generation_inputs_changed=(
            dict(generation_inputs) != manifest.generation_inputs
        ),
        requested_surfaces=options.initialize_surfaces,
    )


def _surface_guards(
    plan: _SurfaceInitializationPlan, wiki_dir: Path, removed: int, *, applicable: bool = True,
):
    return size_guards(
        "surfaces", plan.created_pages + removed, len(collect_wiki_pages(wiki_dir)),
        maximum=MAX_SURFACE_CREATED_PAGES, ratio=MAX_SURFACE_CREATED_RATIO,
        minimum_prior=MIN_PAGES_FOR_SURFACE_RATIO_GUARD, applicable=applicable,
    )


def _large_surface_message(
    plan: _SurfaceInitializationPlan,
    wiki_dir: Path,
    *,
    removed_pages: int = 0,
) -> str | None:
    return _size_message(
        _surface_guards(plan, wiki_dir, removed_pages), created=plan.created_pages, removed=removed_pages,
    )


def _unverified_owner(plan: SyncGuardPlan) -> SyncGuardPlan:
    return plan.failed("ownership", "unverified-owner", "write-authority", "restore-ownership")


def _record_guard_plan(options: _SyncRunOptions, plan: SyncGuardPlan) -> SyncGuardPlan:
    """Keep the checkout decision when a preview adds its source and page observations."""
    if options.writer_refused:
        plan = _unverified_owner(plan)
    recorder = _OUTCOME.get()
    if recorder is not None:
        recorder.guard_plan = plan
    return plan


def _sync_guard_plan(
    options: _SyncRunOptions, prepared: _GuardInputs, *, surfaces_planned: bool = True,
) -> SyncGuardPlan:
    """Classify the effective application diff before either staging or writing."""
    manifest, diff = prepared.manifest, prepared.application_diff
    surfaces, infrastructure = prepared.surface_plan, prepared.infrastructure_plan
    prune, modules = prepared.source_selection_prune, prepared.module_retirement_plan
    prose = prepared.deselected_prose
    removed = len(prune.deselected_surface_page_paths)
    ordinary = not prepared.seed_manifest and not prepared.repair_only
    sources_active = ordinary and (
        not options.initialize_surfaces
        or (prepared.runtime_basis_refresh and prepared.generator_refresh_required)
    )
    transitions = prepared.page_transitions
    transfers = sum(
        item.previous_owner is not None and item.previous_owner != item.owner
        for item in transitions.transitions
    ) if transitions else 0
    selection_changed = (
        manifest.generation_inputs.get("source_selection") != prepared.source_snapshot.source_selection_identity
        or manifest.generation_inputs.get("source_selection_inputs") != prepared.source_snapshot.source_selection_inputs
    )
    prior_entities = read_entity_retirement_state(manifest.generation_inputs)
    retired_entities = read_entity_retirement_state(surfaces.generation_inputs).keys() - prior_entities.keys()
    surface_checks = (
        *_surface_guards(surfaces, options.wiki_dir, removed, applicable=not prepared.seed_manifest),
        SyncGuard("surfaces", "surface-retirement", "destructive", removed),
        SyncGuard("surfaces", "authored-behavior", "protected", len(surfaces.protected_retirement_paths),
                  next_action="preserve-authored-content"),
    ) if surfaces_planned else ()
    checks = (
        *_source_guards(diff, manifest, applicable=sources_active),
        *_infrastructure_guards(infrastructure, applicable=ordinary and not options.initialize_surfaces),
        *surface_checks,
        SyncGuard("modules", "module-retirement", "destructive", len(modules.candidates)),
        SyncGuard("modules", "edited-module", "protected", modules.edited, next_action="preserve-authored-content"),
        SyncGuard("modules", "missing-body-evidence", "ownership", modules.unverified,
                  unknown="generated-body" if modules.unverified else None, next_action="restore-evidence"),
        SyncGuard("entities", "entity-retirement", "destructive", len(retired_entities)),
        SyncGuard("sources", "source-removal", "destructive", len(diff.removed_files)),
        SyncGuard("sources", "historical-retirement", "destructive", len(options.retire_missing_sources)),
        SyncGuard("sources", "source-deselection", "destructive", len(prune.deselected_source_paths)),
        SyncGuard("pages", "page-deselection", "destructive", len(prune.deselected_page_paths)),
        SyncGuard("pages", "edited-deselected-page", "protected", prose.edited,
                  next_action="preserve-authored-content"),
        SyncGuard("pages", "unverified-deselected-page", "protected", prose.unverified,
                  unknown="generated-body" if prose.unverified else None, next_action="restore-evidence"),
        SyncGuard("pages", "owner-transfer", "migration", transfers),
        SyncGuard("pages", "page-move", "migration", len(transitions.staged_moves) if transitions else 0),
        SyncGuard("infrastructure", "infrastructure-deselection", "destructive", len(infrastructure.deselected_records)),
        SyncGuard("infrastructure", "infrastructure-removal", "destructive", len(infrastructure.removed_sources)),
        SyncGuard("infrastructure", "infrastructure-move", "migration", len(infrastructure.moved_sources)),
        SyncGuard("infrastructure", "infrastructure-cleanup", "destructive", len(infrastructure.cleanup_moved_pages)),
        SyncGuard("policy", "source-selection", "policy", int(selection_changed), next_action="review-policy"),
        SyncGuard("policy", "surface-policy", "policy", int(surfaces.policy_changed), next_action="review-policy"),
        SyncGuard("policy", "discard-semantics", "protected", int(not options.preserve_semantic),
                  next_action="preserve-authored-content"),
        SyncGuard("generator", "generator-change", "migration", int(prepared.generator_refresh_required)),
        SyncGuard("generator", "generation-profile", "migration", int(prepared.generation_profile_changed)),
        SyncGuard("manifest", "manifest-seed", "migration", int(prepared.seed_manifest)),
        SyncGuard("manifest", "manifest-repair", "invalid", int(prepared.repair_only), next_action="repair-manifest"),
    )
    plan = SyncGuardPlan(checks, surfaces.created_pages if surfaces_planned else None,
                         removed if surfaces_planned else None)
    if not prepared.seed_manifest and prepared.committed_state.artifacts is None:
        plan = plan.failed("storage", "unverified-storage", "committed-artifacts", "restore-evidence")
    return plan


def _print_dry_run_plan(options: _SyncRunOptions, prepared: _PreparedSyncRun) -> bool:
    diff, application_diff = prepared.diff, prepared.application_diff
    plan, infrastructure_plan = prepared.surface_plan, prepared.infrastructure_plan
    source_selection_prune = prepared.source_selection_prune
    evidence_refresh_sources = prepared.evidence_refresh_sources
    emit("\nSync dry-run plan:")
    source_label = (
        "deferred source files" if options.initialize_surfaces else "source files"
    )
    emit(
        f"  {source_label}: "
        f"{len(diff.new_files)} new, {len(diff.changed_files)} changed, "
        f"{len(diff.metadata_only_files)} metadata-only, "
        f"{len(diff.removed_files)} removed"
    )
    emit(
        "  source selection pruning: "
        f"{len(source_selection_prune.deselected_source_paths)} source(s), "
        f"{len(source_selection_prune.deselected_page_paths)} concept page(s), "
        f"{len(infrastructure_plan.deselected_records)} infrastructure record(s)"
    )
    emit(
        "  generated surface retirement: "
        f"{len(source_selection_prune.deselected_surface_page_paths)} "
        "generated surface page(s)"
    )
    if diff.module_retirements:
        emit(f"  missing-source module retirement: {len(diff.module_retirements)} candidate(s), subject to retained links")
    if plan.protected_retirement_paths:
        emit(
            "  protected generated surface retirement: "
            f"{len(plan.protected_retirement_paths)} page(s) with human-authored Behavior"
        )
        for path in plan.protected_retirement_paths:
            emit(f"    PROTECTED {json.dumps(path)} (applying requires --force)")
    infrastructure_label = (
        "deferred infrastructure sources"
        if options.initialize_surfaces
        else "infrastructure sources"
    )
    emit(
        f"  {infrastructure_label}: "
        f"{len(infrastructure_plan.new_sources)} new, "
        f"{len(infrastructure_plan.changed_sources)} changed, "
        f"{len(infrastructure_plan.moved_sources)} moved, "
        f"{len(infrastructure_plan.removed_sources)} removed, "
        f"{len(infrastructure_plan.unsupported_yaml)} unsupported YAML"
    )
    categories = Counter(
        str(entry.get("category") or "unknown") for entry in plan.new_flow_entries
    )
    category_text = (
        ", ".join(
            f"{category}: {count}" for category, count in sorted(categories.items())
        )
        or "none"
    )
    emit(
        f"  flows: {len(plan.new_flow_entries)} create "
        f"({category_text}); {plan.excluded_flow_tests} test candidate(s) excluded"
    )
    emit(f"  workflows: {len(plan.new_workflow_page_paths)} create")
    emit(
        f"  dependency architecture: {len(plan.new_dependency_pages)} create "
        f"({', '.join(plan.new_dependency_pages) or 'none'}); "
        f"{plan.excluded_dependency_tests} test source(s) excluded"
    )
    api_source = (
        str(plan.api_contracts.get("source"))
        if isinstance(plan.api_contracts, Mapping)
        else "disabled"
    )
    emit(
        "  api contracts: "
        f"{int(plan.new_api_contract_page)} create; authority: {api_source}"
    )
    if plan.generation_inputs_changed:
        openapi = plan.generation_inputs.get("openapi")
        if isinstance(openapi, Mapping):
            emit(f"  OpenAPI input: {openapi.get('path')} ({openapi.get('sha256')})")
        else:
            emit("  OpenAPI input: cleared; static authority will be used")
    policy_names = [
        surface
        for surface, key in _SURFACE_POLICY_KEYS.items()
        if plan.surfaces.get(key) != {}
        and key in plan.surfaces
        and surface in plan.requested_surfaces
    ]
    emit(f"  policy updates: {', '.join(policy_names) or 'none'}")
    if prepared.seed_manifest:
        emit("  manifest: seed from the current source inventory")
    emit(
        "  runtime provenance: "
        f"{'update' if prepared.runtime_provenance_changed else 'unchanged'}"
    )
    generator_refresh_count = len(
        _affected_source_files(application_diff) - _affected_source_files(diff) - set(evidence_refresh_sources)
    )
    emit(f"  generator refresh sources: {generator_refresh_count}")
    for line in _sync_guard_detail_lines(
        diff, application_diff, infrastructure_plan,
        generator_refresh_required=prepared.generator_refresh_required,
        prior_generator_version=prepared.prior_generator_version,
        evidence_refresh_sources=evidence_refresh_sources,
        source_selection_prune=source_selection_prune,
        infrastructure_deferred=bool(options.initialize_surfaces),
        complete_paths=True,
    ):
        emit(line)
    emit(f"  missing source pages: {len(application_diff.missing_pages)} repair")
    for path in sorted(application_diff.missing_pages):
        emit(f"    REPAIR {path}")
    emit(f"  generated source sections: {len(application_diff.generated_page_repairs)} repair")
    for path in sorted(application_diff.generated_page_repairs):
        emit(f"    REPAIR generated sections {path}")
    ancillary = [
        "index.md",
        "log.md",
        DEFAULT_LAYOUT.surface_index,
        DEFAULT_LAYOUT.knowledge_index,
        MANIFEST_FILENAME,
    ]
    emit(f"  ancillary files considered: {', '.join(ancillary)}")
    assert prepared.guard_plan is not None
    requires_force = prepared.guard_plan.requires_force
    emit(f"  requires --force: {'yes' if requires_force else 'no'}")
    emit("DRY-RUN: no files modified.")
    return requires_force


def _surface_args(value: object) -> frozenset[str]:
    if value in (None, ""):
        return frozenset()
    raw_items = list(value) if isinstance(value, (list, tuple, set)) else [value]
    surfaces: set[str] = set()
    for raw in raw_items:
        nested = list(raw) if isinstance(raw, (list, tuple, set)) else [raw]
        for item in nested:
            surfaces.update(
                part.strip().lower() for part in str(item).split(",") if part.strip()
            )
    invalid = sorted(surfaces - set(INITIALIZABLE_SURFACES))
    if invalid:
        allowed = ", ".join(INITIALIZABLE_SURFACES)
        emit(
            f"Error: unknown initialization surface {invalid[0]!r}; "
            f"choose from: {allowed}.",
            stream="stderr",
        )
        raise SyncRequestAborted(2)
    return frozenset(surfaces)


def _flow_category_args(value: object) -> frozenset[str] | None:
    if value in (None, ""):
        return None
    raw_items = list(value) if isinstance(value, (list, tuple, set)) else [value]
    categories = frozenset(str(item).strip() for item in raw_items if str(item).strip())
    invalid = sorted(
        category for category in categories if not _FLOW_CATEGORY_RE.fullmatch(category)
    )
    if invalid:
        emit(f"Error: unsafe flow category {invalid[0]!r}.", stream="stderr")
        raise SyncRequestAborted(2)
    return categories or None


def _manifest_openapi_path(manifest: "SyncManifest") -> str | None:
    """Return the persisted OpenAPI path, rejecting malformed v4 state."""
    if "openapi" not in manifest.generation_inputs:
        return None
    value = manifest.generation_inputs.get("openapi")
    if not isinstance(value, Mapping):
        raise ApiContractError("Persisted generation_inputs.openapi must be an object.")
    path = value.get("path")
    if not isinstance(path, str) or not path.strip():
        raise ApiContractError(
            "Persisted generation_inputs.openapi.path must be a non-empty string."
        )
    return path


def _resolve_openapi_generation_input(
    options: _SyncRunOptions,
    manifest: "SyncManifest",
    source_snapshot: SourceSnapshot,
) -> tuple[str | None, dict[str, object]]:
    """Validate OpenAPI state before inventory/cache writes and update metadata."""
    generation_inputs = deepcopy(manifest.generation_inputs)
    if options.clear_openapi_file:
        generation_inputs.pop("openapi", None)
        return None, generation_inputs

    selected = options.openapi_file or _manifest_openapi_path(manifest)
    if not selected:
        return None, generation_inputs
    loaded = load_openapi_document(
        selected,
        source_root=options.src_dir,
        source_snapshot=source_snapshot,
    )
    generation_inputs["openapi"] = {
        key: loaded[key] for key in ("path", "sha256", "format")
    }
    return str(loaded["path"]), generation_inputs


def _linked_api_contracts(
    contracts: Mapping[str, object], entry_points: Iterable[Mapping[str, object]]
) -> dict:
    """Attach stable flow ids to operations with statically linked handlers."""
    return link_entry_point_flows(contracts, entry_points)


def sync_request_from_args(args) -> SyncRequest:
    """Translate an argparse-compatible namespace into a typed sync request."""

    if uses_sync_check_options(args):
        raise SyncRequestError("Read-only drift options cannot be used for writing sync", exit_code=2)
    return SyncRequest(
        source_root=getattr(args, "src_dir", "."),
        wiki_root=getattr(args, "wiki_dir", DEFAULT_LAYOUT.wiki_dir),
        dry_run=bool(getattr(args, "dry_run", False)),
        force=bool(getattr(args, "force", False)),
        plugins=not bool(getattr(args, "no_plugins", False)),
        preserve_semantic=not bool(getattr(args, "no_preserve_semantic", False)),
        initialize_surfaces=getattr(args, "initialize_surfaces", None),
        flow_categories=getattr(args, "flow_category", None),
        exclude_tests=bool(getattr(args, "exclude_tests", False)),
        include_tests=getattr(args, "include_tests", None),
        openapi_file=getattr(args, "openapi_file", None),
        clear_openapi_file=bool(getattr(args, "clear_openapi_file", False)),
        source_selection=getattr(args, "source_selection", None),
        repair_evidence=getattr(args, "repair_evidence", None),
        retire_missing_sources=getattr(args, "retire_missing_source", None),
        retire_missing_pages=getattr(args, "retire_missing_page", None),
        release_historical_pages=getattr(args, "release_historical_page", None),
        expected_historical_release=getattr(args, "expected_historical_release", None),
        allow_external_source=bool(getattr(args, "allow_external_src", False)),
        rebuild_knowledge=bool(getattr(args, "rebuild_knowledge", False)),
        knowledge_format=getattr(args, "knowledge_format", None),
        helper_cache_dir=getattr(args, "helper_cache_dir", None),
        jobs=getattr(args, "jobs", 1),
        requested_jobs=getattr(args, "requested_jobs", None),
        cache=not bool(getattr(args, "no_cache", False)),
        rebuild_cache=bool(getattr(args, "rebuild_cache", False)),
        cache_dir=getattr(args, "cache_dir", None),
        cache_stats=bool(getattr(args, "cache_stats", False)),
        prune_storage=bool(getattr(args, "prune_storage", False)),
        storage_recovery_dir=getattr(args, "storage_recovery_dir", None),
        verify=bool(getattr(args, "verify", False)),
    )


def _sync_run_options_from_args(args) -> _SyncRunOptions:
    return _sync_run_options_from_request(sync_request_from_args(args))


def _job_request(request: SyncRequest) -> ExtractionJobRequest:
    return extraction_job_request_for(request.jobs, request.requested_jobs)


def _sync_run_options_from_request(request: SyncRequest) -> _SyncRunOptions:
    src_dir: str = os.fspath(request.source_root)
    wiki_dir = Path(request.wiki_root)
    dry_run = request.dry_run
    include_plugins = request.plugins
    cache_options = cache_options_for(
        disabled=not request.cache, rebuild=request.rebuild_cache,
        cache_dir=None if request.cache_dir is None else os.fspath(request.cache_dir),
        stats_enabled=request.cache_stats,
    )
    capture_cache_options = cache_options
    if dry_run:
        cache_options = InventoryCacheOptions(enabled=False)
    cache_stats_enabled = request.cache_stats
    parallel_jobs = request.jobs
    job_request = _job_request(request)
    helper_cache_dir = None if request.helper_cache_dir is None else os.fspath(request.helper_cache_dir)
    include_tests = request.include_tests
    force = request.force
    preserve_semantic = request.preserve_semantic
    initialize_surfaces = _surface_args(request.initialize_surfaces)
    flow_categories = _flow_category_args(request.flow_categories)
    exclude_tests = request.exclude_tests
    openapi_file = request.openapi_file
    clear_openapi_file = request.clear_openapi_file
    source_selection = request.source_selection
    try:
        scoped_paths = repair_paths(request.repair_evidence)
        retire_sources = historical_plan.selected_sources(request.retire_missing_sources)
        retire_pages = historical_plan.selected_pages(request.retire_missing_pages)
        release_pages = historical_plan.selected_pages(request.release_historical_pages)
        expected_release = request.expected_historical_release
        if expected_release is not None and (not release_pages or not is_valid_sha256(expected_release)):
            raise SourceRetirementError("--expected-historical-release requires selected pages and their preview digest")
        if release_pages and (retire_sources or retire_pages or scoped_paths or initialize_surfaces or not preserve_semantic
                              or request.knowledge_format or request.rebuild_knowledge or request.prune_storage
                              or openapi_file or clear_openapi_file):
            raise SourceRetirementError("Historical release is a metadata-only operation; run other changes separately")
        if retire_pages and not retire_sources:
            raise SourceRetirementError("--retire-missing-page requires --retire-missing-source")
        if retire_sources and (initialize_surfaces or scoped_paths or not preserve_semantic):
            raise ScopedRepairError("historical source retirement requires ordinary sync preserving semantic Markdown")
        if scoped_paths and include_plugins:
            raise ScopedRepairError("--repair-evidence requires --no-plugins and complete built-in analysis")
        if scoped_paths and (initialize_surfaces or not preserve_semantic or openapi_file or clear_openapi_file
                             or request.knowledge_format or request.rebuild_knowledge):
            raise ScopedRepairError("--repair-evidence cannot change generation/storage policy or initialize surfaces")
    except (ScopedRepairError, SourceRetirementError) as exc:
        emit(f"Error: {exc}", stream="stderr")
        raise SyncRequestAborted(2)
    if openapi_file and clear_openapi_file:
        emit(
            "Error: --openapi-file and --clear-openapi-file are mutually exclusive.",
            stream="stderr",
        )
        raise SyncRequestAborted(2)
    if flow_categories and "flows" not in initialize_surfaces:
        emit(
            "Error: --flow-category requires --initialize-surfaces flows.",
            stream="stderr",
        )
        raise SyncRequestAborted(2)
    if exclude_tests and not initialize_surfaces:
        emit(
            "Error: --exclude-tests requires --initialize-surfaces.",
            stream="stderr",
        )
        raise SyncRequestAborted(2)
    allow_external_src = request.allow_external_source
    src_root = validate_source_root(
        src_dir, "--src-dir", allow_external=allow_external_src
    )
    if not src_root.is_dir():
        # A missing root would otherwise extract an empty inventory and
        # deprecate every page before the snapshot checks notice.
        raise PathValidationError(
            f"Error: --src-dir '{src_dir}' resolves to '{src_root}', "
            "which is not an existing directory."
        )
    if allow_external_src:
        src_dir = str(src_root)
    validate_path(str(wiki_dir), "--wiki-dir")

    return _SyncRunOptions(
        src_dir=src_dir,
        wiki_dir=wiki_dir,
        allow_external_src=allow_external_src,
        rebuild_knowledge=request.rebuild_knowledge,
        knowledge_format=request.knowledge_format,
        cache_options=cache_options,
        capture_cache_options=capture_cache_options,
        cache_stats_enabled=cache_stats_enabled,
        parallel_jobs=parallel_jobs,
        job_request=job_request,
        plan_reporter=print_extraction_job_plan,
        helper_cache_dir=helper_cache_dir,
        include_tests=include_tests,
        force=force,
        preserve_semantic=preserve_semantic,
        initialize_surfaces=initialize_surfaces,
        flow_categories=flow_categories,
        exclude_tests=exclude_tests,
        dry_run=dry_run,
        include_plugins=include_plugins,
        openapi_file=str(openapi_file) if openapi_file else None,
        clear_openapi_file=clear_openapi_file,
        source_selection=source_selection,
        repair_paths=scoped_paths,
        retire_missing_sources=retire_sources,
        retire_missing_pages=retire_pages,
        release_historical_pages=release_pages,
        expected_historical_release=expected_release,
    )


def _load_or_seed_manifest(
    options: _SyncRunOptions,
) -> tuple[Optional["SyncManifest"], bool]:
    from llm_wiki_engine.maintenance_protocol import guard_maintenance_owner

    guard_maintenance_owner(options.wiki_dir)
    state = classify_wiki_lifecycle(options.wiki_dir)
    if state is WikiLifecycleState.MANAGED:
        return SyncManifest.load(options.wiki_dir), False
    if state is WikiLifecycleState.SYNC_SEEDABLE:
        return None, True
    guidance = (
        bootstrap_guidance(src_dir=options.src_dir, wiki_dir=options.wiki_dir)
        if state is WikiLifecycleState.FIRST_USE
        else migration_guidance(src_dir=options.src_dir, wiki_dir=options.wiki_dir)
    )
    emit(
        f"Error: no sync manifest found at {options.wiki_dir / MANIFEST_FILENAME}.\n"
        f"{guidance}",
        stream="stderr",
    )
    raise SyncAborted(1)


def _validate_persisted_source_selection(
    options: _SyncRunOptions,
    manifest: SyncManifest | None,
) -> None:
    if manifest is None:
        return
    current = resolve_source_selection(options.src_dir, options.source_selection)
    validate_persisted_source_selection_identity(
        manifest.generation_inputs,
        None if current is None else current.identity,
        operation="sync",
        explicit_path_authorized=options.source_selection is not None,
        allow_same_path_update=True,
    )


def _extract_current_inventory(
    options: _SyncRunOptions,
    *,
    source_snapshot: SourceSnapshot | None = None,
    implementation_cache_artifacts=None,
) -> _ExtractedSyncInventory:
    emit("Extracting current source inventory...")
    source_snapshot = source_snapshot or build_source_snapshot(
        options.src_dir,
        include_tests=options.include_tests,
        source_selection=options.source_selection,
    )
    inventory_result = get_inventory_result(
        options.src_dir,
        deep=True,
        source_snapshot=source_snapshot,
        cache_options=options.cache_options,
        parallel_jobs=options.parallel_jobs,
        job_request=options.job_request,
        plan_reporter=options.plan_reporter,
        helper_cache_dir=options.helper_cache_dir,
        include_tests=options.include_tests,
        include_plugins=options.include_plugins,
        capture_data_effect_observations=True,
        capture_import_observations=True,
        capture_implementation_observations=True,
        implementation_cache_artifacts=implementation_cache_artifacts,
    )
    if inventory_result.failed:
        print_inventory_failures(inventory_result)
        raise SyncAborted(1)
    source_snapshot = inventory_result.source_snapshot or source_snapshot
    unsupported_message = format_unsupported_source_summary(
        unsupported_source_summary(
            source_snapshot, supported_languages=inventory_result.statuses
        )
    )
    if unsupported_message:
        emit(unsupported_message)
    emit(
        f"Extracted current source inventory: {len(inventory_result.inventory)} file(s)."
    )
    return _ExtractedSyncInventory(
        result=inventory_result,
        source_snapshot=source_snapshot,
    )


def _qualify_surviving_module_inventory(options, snapshot, manifest, result, *, observations=None):
    """Resolve prior-owned sparse paths through attributable parser observations."""
    from ..config import EXTRACTOR_REGISTRY

    captured = snapshot.hashes_for()
    prior = set(manifest.sources) & set(captured)
    languages = {item.rel_path: language for language, files in snapshot.files_by_language.items() for item in files}
    missing = prior - set(result.inventory)
    changed = {
        path for path in prior
        if languages.get(path) in {"python", "typescript"}
        and manifest.sources[path].get("hash") != captured[path]
        and (
            manifest.sources[path].get("empty_module") is True
            or Counter(manifest.sources[path].get("entities", [])) != Counter(cls["name"] for cls in result.inventory.get(path, {}).get("classes", []))
        )
    }
    unqualified_cached = {path for path, data in result.inventory.items() if data.get("empty_module") is True and result.path_outcomes.get(path, {}).get("retained_empty") is not True}
    paths = sorted(missing | changed | unqualified_cached)
    if not paths:
        return result
    emit(f"Qualifying surviving module inputs: {len(paths)} path(s).")
    retry = observations if observations is not None else get_inventory_result(
        options.src_dir, deep=True, only_files=paths, source_snapshot=snapshot,
        include_empty=True, capture_path_outcomes=True,
        helper_cache_dir=options.helper_cache_dir, include_tests=options.include_tests,
        include_plugins=options.include_plugins, parallel_jobs=options.parallel_jobs,
        capture_data_effect_observations=True, capture_import_observations=True,
        capture_implementation_observations=True,
    )
    inventory = dict(result.inventory)
    outcomes = dict(result.path_outcomes)
    for path in paths:
        outcome = retry.path_outcomes.get(path, {})
        record = retry.inventory.get(path)
        language = languages.get(path, "")
        status = retry.statuses.get(language)
        builtin = retry.extractor_registry.get(language) == EXTRACTOR_REGISTRY.get(language) and language in EXTRACTOR_REGISTRY
        if (
            path in missing and language == "python" and builtin
            and status is not None and status.state == "ok" and record is None
            and outcome == {"extraction_state": "no-documentable-content", "reason": "module-alias"}
        ):
            # The built-in parser positively classified a static self-module
            # shim: the source no longer owns pages, exactly like a removal.
            outcomes[path] = dict(outcome)
            continue
        extracted = outcome.get("extraction_state") == "extracted" and outcome.get("reason") == "inventory-entry"
        empty = extracted and outcome.get("retained_empty") is True
        if (
            status is None or status.state != "ok" or not builtin
            or not isinstance(record, dict) or not (empty or extracted)
            or (empty and (record.get("empty_module") is not True or record.get("classes") != [] or record.get("functions") != []))
            or module_observation_hash(record, inventory_complete=True) is None
        ):
            reason = outcome.get("reason", "outcome-not-reported")
            raise SourceRetirementError(f"Selected source is still captured but its module classification is unqualified: {path!r} [reason={reason}]. Resolve parser/coverage before retiring its pages.")
        inventory[path] = record
        outcomes[path] = dict(outcome)
    return replace(result, inventory=inventory, path_outcomes=outcomes)


@observed_phase("page_maps")
def _prepare_sync_page_maps(inventory: dict) -> _SyncPageMaps:
    emit("Preparing sync page maps...", flush=True)
    module_page_map = build_module_page_map(inventory)
    entity_occurrence_page_cache = build_entity_occurrence_page_map(
        inventory, module_page_map
    )
    page_maps = _SyncPageMaps(
        module_page_map=module_page_map,
        entity_page_cache=build_entity_page_map(inventory),
        entity_occurrence_page_cache=entity_occurrence_page_cache,
    )
    record_counts(mapped_pages=len(module_page_map) + len(entity_occurrence_page_cache))
    emit("Prepared sync page maps.", flush=True)
    return page_maps


def _compute_sync_diff(
    manifest: "SyncManifest",
    inventory: dict,
    options: _SyncRunOptions,
    page_maps: _SyncPageMaps,
    source_content_hashes: Mapping[str, str],
) -> "SyncDiff":
    diff = _compute_diff(
        manifest,
        inventory,
        options.src_dir,
        entity_page_cache=page_maps.entity_page_cache,
        module_page_map=page_maps.module_page_map,
        source_content_hashes=source_content_hashes,
    )
    _mark_pending_repair_sources_changed(manifest, inventory, diff)
    if manifest.merged is not None and manifest.merged.refresh:
        diff.metadata_only_files += [path for path in diff.unchanged_files if path in manifest.merged.refresh]
        diff.unchanged_files = [path for path in diff.unchanged_files if path not in manifest.merged.refresh]
    return diff


def _generator_refresh_diff(diff: "SyncDiff", inventory: Mapping[str, Mapping]) -> "SyncDiff":
    """Return an apply-only diff that regenerates every live managed concept page."""

    refresh = deepcopy(diff)
    already_targeted = {
        *refresh.new_files,
        *refresh.changed_files,
        *refresh.metadata_only_files,
    }
    refresh.changed_files.extend(
        source_path
        for source_path in sorted(inventory)
        if source_path not in already_targeted
    )
    refresh.unchanged_files = []
    return refresh


def _mark_pending_repair_sources_changed(
    manifest: SyncManifest,
    inventory: Mapping[str, Mapping],
    diff: "SyncDiff",
) -> None:
    """Force one trusted regeneration for recoverable unknown evidence."""

    pending_live = {
        mapping.source_path
        for page_path, baseline in manifest.evidence_baselines.items()
        if (
            not baseline.is_known
            and baseline.unknown_reason
            in {LEGACY_EVIDENCE_UNAVAILABLE, MANIFEST_REPAIR_UNAVAILABLE}
            and (mapping := manifest.page_source_mappings.get(page_path)) is not None
            and mapping.source_path in inventory
        )
    }
    unchanged = set(diff.unchanged_files)
    promote = unchanged & pending_live
    if promote:
        diff.unchanged_files = [
            source_path
            for source_path in diff.unchanged_files
            if source_path not in promote
        ]
        diff.changed_files.extend(sorted(promote))

    pending_removed = {
        mapping.source_path
        for page_path, tombstone in manifest.tombstones.items()
        if (
            tombstone.unknown_reason == MANIFEST_REPAIR_UNAVAILABLE
            and (mapping := manifest.page_source_mappings.get(page_path)) is not None
            and mapping.source_path not in inventory
        )
    }
    existing_removed = set(diff.removed_files)
    diff.removed_files.extend(sorted(pending_removed - existing_removed))


def _recoverable_evidence_refresh_sources(
    manifest: SyncManifest, inventory: Mapping[str, Mapping], diff: SyncDiff,
) -> tuple[str, ...]:
    """Select unchanged sources whose captured invalid basis now normalizes."""
    from llm_wiki_engine.knowledge_evidence import UNKNOWN_INVALID_INVENTORY

    sources = set()
    for path, baseline in manifest.evidence_baselines.items():
        mapping = manifest.page_source_mappings.get(path)
        if (
            baseline.unknown_reason != UNKNOWN_INVALID_INVENTORY
            or mapping is None or mapping.source_path not in diff.unchanged_files
            or (data := inventory.get(mapping.source_path)) is None
        ):
            continue
        # Owning sync collected a deep inventory. Normalization must actually
        # succeed; age, version labels and a persisted reason are insufficient.
        if mapping.scope == "module":
            observation = module_observation_hash(data, inventory_complete=True)
        elif mapping.scope == "entity":
            assert mapping.entity_name is not None and mapping.occurrence is not None
            observation = entity_observation_hash(
                data, mapping.entity_name, mapping.occurrence, inventory_complete=True,
            )
        else:
            continue
        if observation is not None:
            sources.add(mapping.source_path)
    return tuple(sorted(sources))


def _guard_display_value(value: str) -> str:
    """Keep untrusted paths/producer labels bounded and escape terminal controls."""
    rendered = json.dumps(value, ensure_ascii=True)
    return rendered if len(rendered) <= 256 else json.dumps(value[:20], ensure_ascii=True) + " [truncated]"


def _sync_guard_detail_lines(
    diff: SyncDiff,
    application_diff: SyncDiff,
    infrastructure_plan: InfrastructureSyncPlan,
    *,
    generator_refresh_required: bool,
    prior_generator_version: str | None,
    evidence_refresh_sources: tuple[str, ...] = (),
    source_selection_prune: SourceSelectionPruneResult | None = None,
    infrastructure_deferred: bool = False,
    complete_paths: bool = False,
) -> list[str]:
    """Explain the already computed plan; this does not reclassify or approve it."""
    affected = _affected_source_files(application_diff)
    additional = affected - _affected_source_files(diff)
    evidence_refresh = additional & set(evidence_refresh_sources)
    groups = [
        ("new", set(diff.new_files)),
        ("changed", set(diff.changed_files)),
        ("metadata-only", set(diff.metadata_only_files)),
        ("removed", set(diff.removed_files)),
        ("moved", {path for pair in diff.moved_entities.values() for path in pair}),
        ("page-renamed", {path for _, path, _ in diff.entity_page_renames} | set(diff.renamed_module_pages)),
        ("generator-refresh-additional", additional - evidence_refresh),
    ]
    if evidence_refresh:
        groups.append(("evidence-refresh-additional", evidence_refresh))
    lines = [
        f"  Affected source inputs: {len(affected)} (deduplicated; source files are not rewritten).",
        "  Source reasons (may overlap): " + ", ".join(f"{label}={len(paths)}" for label, paths in groups) + ".",
    ]
    if generator_refresh_required:
        captured = _guard_display_value(prior_generator_version) if prior_generator_version is not None else "unavailable"
        lines.append(
            f"  Generator refresh: captured version={captured}, current version={_guard_display_value(__version__)}; "
            f"{len(additional)} additional source input(s)."
        )
    lines.extend(_guard_path_sample_lines("source", {
        path: ", ".join(label for label, paths in groups if path in paths)
        for path in sorted(affected)
    }, limit=None if complete_paths else _GUARD_PATH_SAMPLE_LIMIT))
    lines.append(
        f"  Infrastructure actions{' (deferred)' if infrastructure_deferred else ''}: "
        f"{len(infrastructure_plan.new_sources)} new, {len(infrastructure_plan.changed_sources)} changed, "
        f"{len(infrastructure_plan.removed_sources)} removed, {len(infrastructure_plan.moved_sources)} moved, "
        f"{len(infrastructure_plan.repair_tombstones)} retirement repair, "
        f"{len(infrastructure_plan.cleanup_moved_pages)} moved-page cleanup, "
        f"{len(infrastructure_plan.deselected_records)} deselected "
        f"({infrastructure_plan.affected_count} guard actions)."
    )
    infrastructure_paths = {
        *infrastructure_plan.new_sources, *infrastructure_plan.changed_sources,
        *infrastructure_plan.removed_sources, *infrastructure_plan.moved_sources,
        *infrastructure_plan.repair_tombstones, *infrastructure_plan.cleanup_moved_pages,
        *infrastructure_plan.deselected_records,
    }
    remaining = max(0, _GUARD_PATH_SAMPLE_LIMIT - len(affected))
    lines.extend(_guard_path_sample_lines("infrastructure action", {path: "" for path in sorted(infrastructure_paths)}, limit=None if complete_paths else remaining))
    if source_selection_prune is not None:
        lines.append(
            f"  Source-selection pruning: {len(source_selection_prune.deselected_source_paths)} source(s), "
            f"{len(source_selection_prune.deselected_page_paths)} concept page(s), "
            f"{len(source_selection_prune.deselected_surface_page_paths)} surface page(s)."
        )
        if complete_paths:
            lines.extend(_guard_path_sample_lines("deselected source", {
                path: "source-selection" for path in source_selection_prune.deselected_source_paths
            }, limit=None))
    lines.append(
        f"  Projection repairs: {len(application_diff.missing_pages)} missing page(s), "
        f"{len(application_diff.generated_page_repairs)} generated-section repair(s) (separate from source-input count)."
    )
    lines.append("  Planned writes target wiki pages/projections and state; preview lists page and artifact actions.")
    return lines


def _guard_path_sample_lines(
    kind: str, reasons: Mapping[str, str], *, limit: int | None = _GUARD_PATH_SAMPLE_LIMIT,
) -> list[str]:
    paths = sorted(reasons)
    sample = paths[:limit]
    label = f"complete {kind} paths" if limit is None else f"{kind} path sample"
    lines = [f"  {label}: {len(sample)} shown, {len(paths) - len(sample)} omitted."]
    for path in sample:
        reason = f" [{reasons[path]}]" if reasons[path] else ""
        display = json.dumps(path, ensure_ascii=True) if limit is None else _guard_display_value(path)
        lines.append(f"    {display}{reason}")
    return lines


def _sync_preview_argv(options: _SyncRunOptions) -> list[str]:
    """Retain the caller's planning bindings without granting write approval."""
    cache = options.capture_cache_options or options.cache_options
    argv = ["llm-wiki", "sync", "--dry-run", "--src-dir", options.src_dir,
            "--wiki-dir", str(options.wiki_dir), "--jobs", str(options.job_request.requested_jobs)]
    values = (
        ("--source-selection", options.source_selection), ("--helper-cache-dir", options.helper_cache_dir),
        ("--cache-dir", cache.cache_dir), ("--openapi-file", options.openapi_file),
        ("--knowledge-format", options.knowledge_format),
    )
    for flag, value in values:
        if value is not None:
            argv.extend((flag, str(value)))
    switches = (
        ("--allow-external-src", options.allow_external_src), ("--no-plugins", not options.include_plugins),
        ("--no-preserve-semantic", not options.preserve_semantic), ("--exclude-tests", options.exclude_tests),
        ("--clear-openapi-file", options.clear_openapi_file), ("--rebuild-knowledge", options.rebuild_knowledge),
        ("--no-cache", not cache.enabled), ("--rebuild-cache", cache.rebuild),
        ("--cache-stats", options.cache_stats_enabled),
    )
    argv.extend(flag for flag, enabled in switches if enabled)
    if options.initialize_surfaces:
        argv.extend(("--initialize-surfaces", ",".join(sorted(options.initialize_surfaces))))
    for category in sorted(options.flow_categories or ()):
        argv.extend(("--flow-category", category))
    for language in sorted(options.include_tests or ()):
        argv.extend(("--include-tests", language))
    argv.extend(f"--retire-missing-source={path}" for path in options.retire_missing_sources)
    argv.extend(f"--retire-missing-page={path}" for path in options.retire_missing_pages)
    argv.extend(f"--release-historical-page={path}" for path in options.release_historical_pages)
    if options.expected_historical_release:
        argv.extend(("--expected-historical-release", options.expected_historical_release))
    if options.repair_paths:
        argv.extend(f"--repair-evidence={path}" for path in options.repair_paths)
    return argv


def _sync_preview_hint(options: _SyncRunOptions) -> str:
    argv = _sync_preview_argv(options)
    command = render_shell_command(argv, windows=os.name == "nt")
    unsafe_text = any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in command)
    if unsafe_text or len(command.encode("utf-8")) > _GUARD_PREVIEW_COMMAND_LIMIT:
        preview = "Repeat the same sync invocation with --dry-run, preserving all roots/options and omitting --force (command display bounded)."
    else:
        preview = f"Preview the complete plan ({'PowerShell' if os.name == 'nt' else 'POSIX shell'}): {command}"
    return preview + "\nReview the preview before explicitly authorizing any broad write; --force is never applied automatically."


def _exit_if_large_unforced_diff(
    options: _SyncRunOptions,
    diff: "SyncDiff",
    manifest: "SyncManifest",
    inventory_result: InventoryResult,
    infrastructure_plan: InfrastructureSyncPlan,
    *,
    include_infrastructure: bool = True,
    source_diff: SyncDiff | None = None,
    generator_refresh_required: bool = False,
    prior_generator_version: str | None = None,
    evidence_refresh_sources: tuple[str, ...] = (),
    source_selection_prune: SourceSelectionPruneResult | None = None,
    checks: Iterable[SyncGuard] | None = None,
) -> None:
    if checks is None:
        checks = (*_source_guards(diff, manifest), *_infrastructure_guards(infrastructure_plan, applicable=include_infrastructure))
    large_diff_message = _size_message(check for check in checks if check.dimension != "surfaces")
    if not large_diff_message or options.force:
        return

    emit(f"Error: {large_diff_message}", stream="stderr")
    for line in _sync_guard_detail_lines(
        source_diff if source_diff is not None else diff, diff, infrastructure_plan,
        generator_refresh_required=generator_refresh_required,
        prior_generator_version=prior_generator_version,
        evidence_refresh_sources=evidence_refresh_sources,
        source_selection_prune=source_selection_prune,
        infrastructure_deferred=not include_infrastructure,
    ):
        emit(line, stream="stderr")
    emit(_sync_preview_hint(options), stream="stderr")
    _print_cache_stats(
        inventory_result.cache_stats, enabled=options.cache_stats_enabled
    )
    raise _GuardRefusal(1)


@observed_phase("page_application")
def _apply_sync_changes(
    options: _SyncRunOptions,
    manifest: "SyncManifest",
    inventory: dict,
    diff: "SyncDiff",
    page_maps: _SyncPageMaps,
    surface_plan: _SurfaceInitializationPlan,
    graph_observations: _RuntimeGraphObservations,
    infrastructure_plan: InfrastructureSyncPlan,
    source_snapshot: SourceSnapshot,
    source_selection_prune: SourceSelectionPruneResult,
    *,
    apply_infrastructure: bool = True,
    transition_execution: PageTransitionExecution | None = None,
    refresh_unchanged_sections: bool = True,
) -> "SyncResult":
    generated_sections = _build_generated_section_context(
        options,
        inventory,
        call_edges=graph_observations.resolved_call_edges,
        dependency_analysis=graph_observations.dependency_analysis,
        source_snapshot=source_snapshot,
        restore_module_dependencies=(
            surface_plan.dependency_analysis is not None
            and any(owner.scope == "module" for owner in diff.missing_pages.values())
        ),
    )
    result = _apply_diff(
        diff,
        options.wiki_dir,
        inventory,
        options.src_dir,
        manifest,
        entity_page_cache=page_maps.entity_page_cache,
        entity_occurrence_page_cache=page_maps.entity_occurrence_page_cache,
        module_page_map=page_maps.module_page_map,
        generated_sections=generated_sections,
        preserve_semantic=options.preserve_semantic,
        include_plugins=options.include_plugins,
        source_selection_policy=source_snapshot.source_selection_policy,
        transition_execution=transition_execution,
        refresh_unchanged_sections=refresh_unchanged_sections,
        source_content_hashes=source_snapshot.hashes_for(inventory),
    )
    _apply_source_selection_prune(
        options.wiki_dir,
        source_selection_prune,
        page_maps,
        result,
    )
    if apply_infrastructure:
        _apply_infrastructure_plan(
            options,
            infrastructure_plan,
            result,
            page_maps=page_maps,
            source_snapshot=source_snapshot,
        )
    else:
        _apply_deselected_infrastructure_pages(
            options,
            infrastructure_plan,
            result,
        )

    _apply_surface_page_changes(
        options,
        inventory,
        page_maps,
        surface_plan,
        graph_observations=graph_observations,
        source_snapshot=source_snapshot,
        result=result,
    )

    index_state = _rebuild_index(
        options.wiki_dir,
        inventory,
        options.src_dir,
        entity_page_cache=page_maps.entity_page_cache,
        entity_occurrence_page_cache=page_maps.entity_occurrence_page_cache,
        module_page_map=page_maps.module_page_map,
        preserve_semantic=options.preserve_semantic,
        workflow_entries=_sync_workflow_index_entries(
            options.wiki_dir,
            inventory,
        ),
        flow_entries=_sync_flow_index_entries(
            options.wiki_dir,
            graph_observations,
        ),
        infra_entries=(
            _sync_infrastructure_index_entries(
                options.wiki_dir,
                infrastructure_plan,
            )
            if apply_infrastructure
            else _initialization_infrastructure_index_entries(
                options.wiki_dir,
                infrastructure_plan,
            )
        ),
        retired_entity_pages=list(read_entity_retirement_state(surface_plan.generation_inputs)),
        previous_history=historical.read_records(manifest.generation_inputs),
        file_history=historical.read_records(surface_plan.generation_inputs),
    )
    _record_page_write_state(result, index_state)

    return result


def _apply_source_selection_prune(
    wiki_dir: Path,
    prune: SourceSelectionPruneResult,
    page_maps: _SyncPageMaps,
    result: SyncResult,
) -> None:
    retained = {
        *(f"modules/{name}.md" for name in page_maps.module_page_map.values()),
        *(
            f"entities/{name}.md"
            for name in page_maps.entity_occurrence_page_cache.values()
        ),
    }
    for relative in prune.deselected_page_paths:
        parts = Path(relative).parts
        if (
            len(parts) != 2
            or parts[0] not in {"modules", "entities"}
            or not parts[1].endswith(".md")
            or parts[1] in {".md", "..md"}
        ):
            raise ValueError(
                f"invalid persisted deselected concept page path: {relative!r}"
            )
        if relative in retained:
            continue
        path = wiki_dir / relative
        if path.is_symlink():
            raise ValueError(
                f"refusing to remove symlinked deselected concept page: {relative}"
            )
        if path.is_file():
            unlink_maintenance_page(path)
            result.deprecated += 1
            emit(f"  REMOVE deselected concept page: {relative}")
    for relative in prune.deselected_surface_page_paths:
        parts = Path(relative).parts
        if (
            len(parts) != 2
            or parts[0] not in {PageKind.WORKFLOWS.value, PageKind.FLOWS.value}
            or not parts[1].endswith(".md")
            or parts[1] in {".md", "..md"}
        ):
            raise ValueError(
                f"invalid persisted deselected surface page path: {relative!r}"
            )
        path = wiki_dir / relative
        if path.is_symlink():
            raise ValueError(
                f"refusing to remove symlinked deselected surface page: {relative}"
            )
        if path.is_file():
            unlink_maintenance_page(path)
            result.deprecated += 1
            emit(f"  REMOVE retired generated surface page: {relative}")


def _workflow_link_updates(wiki_dir: Path, moves: dict[str, str]) -> list[tuple[Path, str]]:
    """Rewrite only parsed workflow destinations. Keep ambiguous references for review."""
    from llm_wiki_engine.knowledge_storage_io import StorageReadSession

    pages = collect_wiki_pages(wiki_dir)
    destinations = {portable_path_key(old): new for old, new in moves.items()}
    updates = []
    documents = {}
    for page in pages:
        relative = page.relative_path
        text = read_md(page.path)
        try:
            rewritten = rewrite_workflow_links(text, relative, destinations)
        except ValueError as exc:
            raise GeneratedSurfacePruneError(f"Review ambiguous workflow links in {relative}") from exc
        documents[relative] = rewritten
        if relative not in moves and rewritten != text:
            # The write guard tracks paths below wiki_dir as given. page.path is
            # resolved, so a Windows short name would leave this write unseen.
            updates.append((wiki_dir / relative, rewritten))

    # Check unpositioned HTML and multiline references before removal.
    def checked_targets(path: str, text: str):
        try:
            yield from _rendered_workflow_targets(text)
        except ValueError as exc:
            raise GeneratedSurfacePruneError(f"Review ambiguous workflow links in {path}") from exc

    session = StorageReadSession(wiki_dir)
    with session.phase() as reader:
        retained = module_retirement.retained_documents(documents, reader)
        targets = ((path, checked_targets(path, text)) for path, text in retained)
        for source, target in iter_resolved_page_links(
            pages, targets, resolve_local_alias=module_retirement.local_alias_resolver(wiki_dir, moves),
        ):
            if portable_path_key(target) in destinations:
                raise GeneratedSurfacePruneError(
                    f"Review unresolved workflow reference from {source} to {target}"
                )
    session.recheck()
    return updates


def _planned_workflow_moves(
    wiki_dir: Path, workflows: dict, pages: list, committed_state: CommittedKnowledgeState | None,
    merged_pages: Mapping[str, str],
) -> tuple[dict[str, str], frozenset[str]]:
    """Return renamed pages, and pages whose name another function takes over.

    Only a committed file owner and a matching generated header can move prose.
    ``merged_pages`` have them in the index of a merged branch.
    """
    owners = {}
    candidates = set()
    collision_paths = set()
    for name, row in workflows.items():
        source = row["entry_module_path"]
        symbol = row["entry"].removeprefix(row["entry_module"] + ".")
        destination = WorkflowDestination(name, source, symbol)
        legacy = destination.legacy
        owners[source, destination.header] = destination
        candidates.update((portable_path_key(name), portable_path_key(legacy)))
        if name != legacy:
            collision_paths.update(portable_path_key(stem + ".md") for stem in (name, legacy))
    moves = {}
    replaced = set()
    directory = wiki_dir / PageKind.WORKFLOWS.value
    if directory.is_symlink():
        raise GeneratedSurfacePruneError("Review symlinked workflow directory")
    occupied = {portable_path_key(p.name) for p in directory.iterdir()} if directory.is_dir() else set()
    unverified = occupied & collision_paths
    for page in pages:
        if not isinstance(page, Mapping) or page.get("kind") != PageKind.WORKFLOWS.value:
            continue
        name, source = page.get("id"), page.get("source_path")
        if not isinstance(name, str) or not isinstance(source, str):
            continue
        old = canonical_path(PageKind.WORKFLOWS, name)
        path = wiki_dir / old
        if old != page.get("canonical_path") or path.is_symlink() or not path.is_file():
            continue
        text = read_md(path)
        header = text.split("\n", 3)
        owner = owners.get((source, header[2])) if len(header) >= 3 else None
        if owner is None:
            if portable_path_key(name) not in candidates or not _has_generated_surface_shape(PageKind.WORKFLOWS, text):
                continue
            if recorded_workflow(name, source, text) is None and any(
                    live.source == source and live.allocates(name) for live in owners.values()):
                raise GeneratedSurfacePruneError(f"Review uncertain workflow owner: {old}")
            # The function has left its file, has another name, or calls too little for a page.
            # Its page goes to the function that continues it, or goes.
            unverified.discard(portable_path_key(path.name))
            if name in workflows and not continues_workflow(text, workflows[name]):
                replaced.add(old)
            continue
        if _has_generated_surface_shape(PageKind.WORKFLOWS, text):
            unverified.discard(portable_path_key(path.name))
        if owner.name == name:
            continue
        new = owner.path
        if (
            committed_state is None or committed_state.artifacts is None
            or name in workflows
            or not owner.accepts(name, source, text)
            or portable_path_key(Path(new).name) in occupied or new in moves.values()
        ):
            raise GeneratedSurfacePruneError(f"Review uncertain workflow migration: {old} to {new}")
        committed_state.require_for(wiki_dir)
        moves[old] = new
    for old, source in merged_pages.items():
        path = wiki_dir / old
        if not old.startswith(f"{PageKind.WORKFLOWS.value}/") or path.is_symlink() or not path.is_file():
            continue
        text, name = read_md(path), path.stem
        header = text.split("\n", 3)
        owner = owners.get((source, header[2])) if len(header) >= 3 and _has_generated_surface_shape(PageKind.WORKFLOWS, text) else None
        if owner is None:
            continue
        if owner.name != name:
            # The merge can have changed its name. If the new one is not free, the page stays as it is.
            if (committed_state is None or committed_state.artifacts is None or name in workflows or not owner.accepts(name, source, text)
                    or portable_path_key(Path(owner.path).name) in occupied or owner.path in moves.values()):
                continue
            committed_state.require_for(wiki_dir)
            moves[old] = owner.path
        unverified.discard(portable_path_key(path.name))
    if unverified:
        raise GeneratedSurfacePruneError(f"Review unverified workflow page: {min(unverified)}")
    if moves:
        assert committed_state is not None
        committed_state.assert_current()
        _workflow_link_updates(wiki_dir, moves)
    return moves, frozenset(replaced)


def _planned_generated_surface_prune(
    wiki_dir: Path,
    source_snapshot: SourceSnapshot,
    inventory: Mapping[str, Mapping],
    graph_observations: _RuntimeGraphObservations,
    *,
    defer_detector_retirement: bool = False,
    migrate_workflows: bool = False,
    committed_state: CommittedKnowledgeState | None = None,
    merged_pages: Mapping[str, str] | None = None,
) -> _GeneratedSurfaceTransition:
    """Prove managed live workflows and generated pages absent from the live set.

    ``merged_pages`` are those that only the index of a merged branch names, each
    with the file of its function.
    """

    surface_path = wiki_dir / SURFACE_INDEX_FILENAME
    if not surface_path.is_file():
        orphaned = _generated_surface_pages_without_index(wiki_dir)
        if orphaned:
            displayed = ", ".join(orphaned[:5])
            if len(orphaned) > 5:
                displayed += f", and {len(orphaned) - 5} more"
            raise GeneratedSurfacePruneError(
                "cannot prove generated flow/workflow ownership because the prior "
                f"surface index is missing: {displayed}. Restore "
                f"{SURFACE_INDEX_FILENAME} from version control before syncing."
            )
        return _GeneratedSurfaceTransition()
    try:
        payload = json.loads(surface_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise GeneratedSurfacePruneError(
            "cannot prove generated flow/workflow ownership from the prior "
            "surface index"
        ) from exc
    if (
        not isinstance(payload, Mapping)
        or payload.get("schema_version") != WIKI_SURFACE_INDEX_SCHEMA_VERSION
        or not isinstance(payload.get("pages"), list)
        or not isinstance(payload.get("flows"), list)
    ):
        raise GeneratedSurfacePruneError(
            "cannot prove generated flow/workflow ownership from the prior "
            "surface index"
        )
    prior_flow_entries: list[dict] = []
    for index, raw_flow in enumerate(payload["flows"]):
        if not isinstance(raw_flow, Mapping) or not isinstance(
            raw_flow.get("id"), str
        ):
            raise GeneratedSurfacePruneError(
                f"surface index flows[{index}] has invalid generated metadata"
            )
        prior_entry = deepcopy(dict(raw_flow))
        raw_entry_point = raw_flow.get("entry_point")
        if isinstance(raw_entry_point, Mapping):
            symbol = raw_entry_point.get("symbol")
            label = raw_entry_point.get("label")
            source_path = raw_entry_point.get("source_path")
            prior_entry["entry"] = symbol or label or ""
            if symbol is not None:
                prior_entry["symbol"] = symbol
            if label is not None:
                prior_entry["label"] = label
            if source_path is not None:
                prior_entry["source_path"] = source_path
        prior_flow_entries.append(prior_entry)

    workflows = get_call_graph(dict(inventory))
    live_paths = {canonical_path(PageKind.WORKFLOWS, name) for name in workflows}
    workflow_moves, replaced = (
        _planned_workflow_moves(wiki_dir, workflows, payload["pages"], committed_state, merged_pages or {})
        if migrate_workflows and not defer_detector_retirement else ({}, frozenset())
    )
    live_paths.update(
        canonical_path(PageKind.FLOWS, str(entry["id"]))
        for entry in graph_observations.surface_flow_entries
        if entry.get("id")
    )
    deselected: set[str] = set()
    managed_flows: set[str] = set()
    managed_workflows: set[str] = set()
    authored_behavior: list[str] = []
    prior_source_overrides: dict[str, str] = {}
    for index, raw_page in enumerate(payload["pages"]):
        if not isinstance(raw_page, Mapping):
            raise GeneratedSurfacePruneError(
                f"surface index pages[{index}] must be an object"
            )
        kind = raw_page.get("kind")
        if kind not in {PageKind.WORKFLOWS.value, PageKind.FLOWS.value}:
            continue
        source_path = raw_page.get("source_path")
        if source_path is None:
            # No persisted source association means user ownership is not
            # disproven; retain the page instead of deleting it speculatively.
            continue
        canonical = raw_page.get("canonical_path")
        page_id = raw_page.get("id")
        if not isinstance(source_path, str) or not isinstance(canonical, str):
            raise GeneratedSurfacePruneError(
                f"surface index pages[{index}] has invalid generated ownership"
            )
        try:
            expected = canonical_path(PageKind(kind), str(page_id))
            source_selected = source_snapshot.path_is_effectively_selected(source_path)
        except (SourceSelectionError, ValueError, WikiSurfaceError) as exc:
            raise GeneratedSurfacePruneError(
                f"surface index pages[{index}] has invalid generated ownership"
            ) from exc
        if canonical != expected:
            raise GeneratedSurfacePruneError(
                f"surface index pages[{index}] has a noncanonical generated path"
            )
        page_path = wiki_dir / canonical
        if page_path.is_symlink():
            raise GeneratedSurfacePruneError(
                f"refusing to inspect symlinked stale generated page: {canonical}"
            )
        if not page_path.is_file():
            continue
        try:
            markdown = read_md(page_path)
        except (OSError, UnicodeError) as exc:
            raise GeneratedSurfacePruneError(
                f"cannot inspect stale generated page: {canonical}"
            ) from exc
        page_kind = PageKind(kind)
        if canonical in workflow_moves:
            continue
        if not _has_generated_surface_shape(page_kind, markdown):
            # A source association can arise from an authored page whose id
            # happens to match a detected entry point.  Shape evidence keeps
            # that collision from becoming deletion authority.
            continue
        if source_selected:
            prior_source_overrides[canonical] = source_path
        if source_selected and canonical in live_paths and canonical not in replaced:
            if page_kind is PageKind.FLOWS:
                managed_flows.add(canonical)
            else:
                managed_workflows.add(canonical)
            continue
        if source_selected and defer_detector_retirement:
            continue
        if not _has_neutral_generated_behavior(page_kind, markdown):
            authored_behavior.append(canonical)
        deselected.add(canonical)
    live_sources = {
        **{canonical_path(PageKind.WORKFLOWS, name): row["entry_module_path"] for name, row in workflows.items()},
        **{canonical_path(PageKind.FLOWS, str(entry["id"])): entry.get("file")
           for entry in graph_observations.surface_flow_entries if entry.get("id")},
    }
    for canonical, source_path in (merged_pages or {}).items():
        page_path = wiki_dir / canonical
        if canonical in workflow_moves or page_path.is_symlink() or not page_path.is_file():
            continue
        page_kind, markdown = PageKind(canonical.partition("/")[0]), read_md(page_path)
        if not _has_generated_surface_shape(page_kind, markdown) or not _has_only_generated_sections(page_kind, markdown):
            continue  # Nobody has asked for a new version of what a person has added.
        is_neutral = _has_neutral_generated_behavior(page_kind, markdown)
        if canonical in live_paths and (is_neutral or live_sources[canonical] == source_path):
            (managed_flows if page_kind is PageKind.FLOWS else managed_workflows).add(canonical)
        elif canonical not in live_paths and is_neutral and not defer_detector_retirement:
            deselected.add(canonical)  # Its function is gone. A page with a text stays until somebody decides.
    return _GeneratedSurfaceTransition(
        retired_page_paths=tuple(sorted(deselected)),
        protected_retirement_paths=tuple(sorted(authored_behavior)),
        managed_flow_page_paths=frozenset(managed_flows),
        managed_workflow_page_paths=frozenset(managed_workflows),
        workflow_moves=tuple(sorted(workflow_moves.items())),
        managed_surface_index=True,
        prior_source_overrides=tuple(sorted(prior_source_overrides.items())),
        prior_flow_entries=tuple(prior_flow_entries),
    )


def _has_only_generated_sections(kind: PageKind, markdown: str) -> bool:
    from llm_wiki_engine.markdown_sections import parse_markdown_document

    titles = {section.title for section in parse_markdown_document(markdown, "merged-surface").sections if section.level == 2}
    return titles <= ({"Call sequence", "Data flow", "Behavior"} if kind is PageKind.FLOWS else {"Sequence", "Touches", "Behavior"})


def _generated_surface_pages_without_index(wiki_dir: Path) -> tuple[str, ...]:
    """Return recognizable generated flow/workflow pages lacking ownership state."""

    generated: list[str] = []
    for kind in (PageKind.FLOWS, PageKind.WORKFLOWS):
        directory = wiki_dir / kind.value
        if directory.is_symlink():
            raise GeneratedSurfacePruneError(
                f"refusing to inspect symlinked generated surface: {kind.value}"
            )
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            relative = path.relative_to(wiki_dir).as_posix()
            if path.is_symlink():
                raise GeneratedSurfacePruneError(
                    f"refusing to inspect symlinked generated page: {relative}"
                )
            try:
                markdown = read_md(path)
            except (OSError, UnicodeError) as exc:
                raise GeneratedSurfacePruneError(
                    f"cannot inspect generated page without a surface index: "
                    f"{relative}"
                ) from exc
            if _has_generated_surface_shape(kind, markdown):
                generated.append(relative)
    return tuple(generated)


def _apply_surface_page_changes(
    options: _SyncRunOptions,
    inventory: dict,
    page_maps: _SyncPageMaps,
    surface_plan: _SurfaceInitializationPlan,
    *,
    graph_observations: _RuntimeGraphObservations | None = None,
    source_snapshot: SourceSnapshot | None = None,
    result: SyncResult | None = None,
) -> None:
    initializing = bool(options.initialize_surfaces)
    generation_options = runtime_generation_options(
        surfaces=surface_plan.surfaces,
        generation_inputs=surface_plan.generation_inputs,
        include_tests=options.include_tests,
        preserve_semantic=options.preserve_semantic,
    )
    _regenerate_workflow_pages(
        options,
        inventory,
        page_maps.module_page_map,
        workflows_enabled=(
            bool(generation_options["workflows_enabled"]) and not initializing
        ),
        managed_page_paths=surface_plan.managed_workflow_page_paths,
        new_page_paths=frozenset(surface_plan.new_workflow_page_paths),
        moves=surface_plan.workflow_moves,
        result=result,
    )
    new_flow_page_paths = frozenset(
        canonical_path(PageKind.FLOWS, str(entry["id"]))
        for entry in surface_plan.new_flow_entries
    )
    _regenerate_flow_pages(
        options,
        inventory,
        page_maps.module_page_map,
        entry_points=_selected_sync_flow_entries(options, surface_plan),
        allow_create=_surface_policy(surface_plan.surfaces, "flows") is not None,
        api_contracts=surface_plan.api_contracts,
        data_flow_enabled=bool(generation_options["data_flow_enabled"]),
        call_edges=(
            graph_observations.resolved_call_edges
            if graph_observations is not None
            else None
        ),
        evaluated_flows=(
            graph_observations.rendering_flows
            if graph_observations is not None
            else None
        ),
        evaluated_data_flows=(
            graph_observations.rendering_data_flows
            if graph_observations is not None
            else None
        ),
        source_snapshot=source_snapshot,
        managed_page_paths=surface_plan.managed_flow_page_paths,
        new_page_paths=new_flow_page_paths,
        result=result,
    )
    _regenerate_dependency_pages(
        options,
        surface_plan.dependency_inventory,
        page_maps.module_page_map,
        dependency_analysis=surface_plan.dependency_analysis,
        source_snapshot=source_snapshot,
        target_pages=(
            surface_plan.new_dependency_pages
            if initializing
            else surface_plan.dependency_target_pages
        ),
        detail=str(generation_options["dependency_graph_detail"]),
        result=result,
    )
    _regenerate_api_contracts_page(
        options,
        page_maps,
        surface_plan,
        result=result,
    )


def _detect_sync_entry_points(
    inventory: dict,
    src_dir: str,
    *,
    source_snapshot: SourceSnapshot | None = None,
    include_plugins: bool = True,
) -> _SyncEntryPointAnalysis:
    console_scripts = read_console_scripts(
        src_dir,
        source_snapshot=source_snapshot,
    )
    observations = get_detailed_entry_points(
        inventory,
        console_scripts=console_scripts,
        root=src_dir,
        fallback_root=runtime_plugin_fallback_root(
            src_dir,
            source_selection_configured=(
                source_snapshot is not None
                and source_snapshot.source_selection_policy is not None
            ),
        ),
        include_plugins=runtime_project_plugins_enabled(
            src_dir,
            source_selection_configured=(
                source_snapshot is not None
                and source_snapshot.source_selection_policy is not None
            ),
            include_plugins=include_plugins,
        ),
        include_warnings=True,
    )
    for warning in observations.pop("warnings", []):
        emit(f"Warning: {warning}", flush=True)
    return _SyncEntryPointAnalysis(
        entries=entry_points_from_detailed_observations(
            observations,
            include_provenance=True,
        ),
        observations=observations,
    )


def _selected_sync_flow_entries(
    options: _SyncRunOptions,
    surface_plan: _SurfaceInitializationPlan,
) -> list[dict]:
    initializing = bool(options.initialize_surfaces)
    selected = (
        surface_plan.new_flow_entries if initializing else surface_plan.flow_entries
    )
    return [dict(entry) for entry in selected]


def _canonical_sync_surface_flow_targets(
    options: _SyncRunOptions,
    entry_points: list[dict],
    surface_plan: _SurfaceInitializationPlan,
) -> list[dict]:
    """Select detected metadata for extant and about-to-be-created flow pages."""

    flows_dir = options.wiki_dir / PageKind.FLOWS.value
    target_ids = (
        {path.stem for path in flows_dir.glob("*.md") if path.is_file()}
        if flows_dir.exists()
        else set()
    )
    target_ids.update(
        str(entry["id"])
        for entry in (*surface_plan.flow_entries, *surface_plan.new_flow_entries)
        if entry.get("id")
    )
    return [dict(entry) for entry in entry_points if str(entry.get("id")) in target_ids]


def _canonical_surface_flow_entries(
    inventory: Mapping[str, Mapping],
    entry_points: list[dict],
    rendering_flows: list[dict],
    rendering_data_flows: list[dict],
) -> list[dict]:
    """Project sync observations into bootstrap's canonical flow metadata."""

    if rendering_data_flows and len(rendering_data_flows) != len(entry_points):
        raise ValueError(
            "rendered data-flow observations must align with flow entry points"
        )
    entries: list[dict] = []
    for index, (entry_point, flow) in enumerate(
        zip(entry_points, rendering_flows, strict=True)
    ):
        data_flow = (
            rendering_data_flows[index] if index < len(rendering_data_flows) else None
        )
        source_path = entry_point.get("file")
        source_info = (
            inventory.get(source_path, {}) if isinstance(source_path, str) else {}
        )
        flow_entry = {
            "id": entry_point["id"],
            "category": entry_point["category"],
            "entry": entry_point["symbol"],
            "file": source_path,
            "label": entry_point.get("label"),
            "detector": entry_point.get("detector", "unknown"),
            "language": source_info.get("language") or "unknown",
            "evidence": {
                "flow": {
                    "step_count": len(flow.get("steps", [])),
                    "truncated": bool(flow.get("truncated")),
                    "modules_touched": list(flow.get("modules_touched", [])),
                },
                "data_flow": (
                    {
                        "generated": True,
                        "step_count": len(data_flow.get("steps", [])),
                        "transfer_count": len(data_flow.get("transfers", [])),
                        "truncated": bool(data_flow.get("truncated")),
                        "boundary_effects": list(data_flow.get("boundaries", [])),
                        "gaps": list(data_flow.get("gaps", [])),
                    }
                    if data_flow is not None
                    else None
                ),
            },
        }
        if entry_point.get("routes"):
            flow_entry["routes"] = entry_point["routes"]
        entries.append(flow_entry)
    return entries


@observed_phase("graph_observations")
def _build_sync_graph_observations(
    options: _SyncRunOptions,
    inventory: dict,
    source_snapshot: SourceSnapshot,
    entry_points: list[dict],
    entrypoint_observations: dict,
    surface_plan: _SurfaceInitializationPlan,
    dependency_analysis: dict | None,
    *,
    data_effect_observations: Mapping | None = None,
    import_observations: Mapping | None = None,
) -> _RuntimeGraphObservations:
    call_edges = [dict(edge) for edge in resolve_call_edges(inventory)]
    call_observations = resolve_call_observations(inventory)
    flow_entries = _selected_sync_flow_entries(options, surface_plan)
    surface_flow_entry_points = _canonical_sync_surface_flow_targets(
        options,
        entry_points,
        surface_plan,
    )
    flow_context = (
        build_flow_context(call_edges)
        if flow_entries or surface_flow_entry_points else None
    )
    rendering_flows = [build_flow(entry, call_edges, context=flow_context) for entry in flow_entries]
    flows = [build_flow_detailed(entry, call_edges, context=flow_context) for entry in flow_entries]
    generation_options = runtime_generation_options(
        surfaces=surface_plan.surfaces,
        generation_inputs=surface_plan.generation_inputs,
        include_tests=options.include_tests,
        preserve_semantic=options.preserve_semantic,
    )
    data_flow_enabled = bool(generation_options["data_flow_enabled"])
    context = (
        build_data_flow_context(
            inventory,
            call_edges,
            data_effect_observations=data_effect_observations,
            include_detailed=bool(flow_entries),
        )
        if data_flow_enabled and surface_flow_entry_points
        else None
    )
    data_flows: list[dict] = []
    rendering_data_flows: list[dict] = []
    if data_flow_enabled:
        for rendering_flow, flow in zip(rendering_flows, flows, strict=True):
            # The versioned graph projection uses unknown locations instead of
            # legacy line-zero placeholders. Retain the old analyzer result
            # separately so regenerated Markdown remains byte-compatible.
            rendering_data_flows.append(
                analyze_data_flow(
                    inventory,
                    rendering_flow,
                    call_edges,
                    context=context,
                )
            )
            data_flows.append(
                analyze_data_flow_detailed(
                    inventory,
                    flow,
                    call_edges,
                    context=context,
                )
            )
    surface_rendering_flows = rendering_flows
    surface_rendering_data_flows = rendering_data_flows
    if surface_flow_entry_points != flow_entries:
        surface_rendering_flows = [
            build_flow(entry, call_edges, context=flow_context) for entry in surface_flow_entry_points
        ]
        surface_rendering_data_flows = (
            [
                analyze_data_flow(
                    inventory,
                    rendering_flow,
                    call_edges,
                    context=context,
                )
                for rendering_flow in surface_rendering_flows
            ]
            if data_flow_enabled
            else []
        )
    limitations = runtime_graph_analyzer_limitations(
        data_flow_enabled=data_flow_enabled,
        dependency_analysis=dependency_analysis,
        excluded_dependency_tests=surface_plan.excluded_dependency_tests,
    )
    return _RuntimeGraphObservations(
        resolved_call_edges=call_edges,
        call_observations=call_observations,
        dependency_observations=build_dependency_observations(
            inventory,
            options.src_dir,
            source_snapshot=source_snapshot,
            import_observations=import_observations,
        ),
        entrypoint_observations=entrypoint_observations,
        surface_flow_entries=_canonical_surface_flow_entries(
            inventory,
            surface_flow_entry_points,
            surface_rendering_flows,
            surface_rendering_data_flows,
        ),
        flows=flows,
        rendering_flows=rendering_flows,
        data_flows=data_flows,
        rendering_data_flows=rendering_data_flows,
        external_dependencies=(
            build_external_dependency_observations(dependency_analysis)
            if dependency_analysis is not None
            else []
        ),
        dependency_analysis=dependency_analysis,
        analyzer_limitations=limitations,
    )


def _print_sync_summary(
    result: "SyncResult",
    diff: "SyncDiff",
    infrastructure_plan: InfrastructureSyncPlan | None = None,
) -> None:
    retired = len(result.retired_module_paths)
    retirements = f", {retired} retired" if retired else ""
    emit(
        f"\nSync complete: {result.created} created, {result.updated} updated, "
        f"{result.metadata_only} metadata-only, {result.skipped} skipped, "
        f"{result.deprecated - retired} deprecated{retirements}."
    )
    if result.preserved_semantic:
        emit(f"Preserved semantic fields: {result.preserved_semantic}")
    if diff.moved_entities:
        names = ", ".join(diff.moved_entities.keys())
        emit(f"Moved entities detected (pages updated in-place): {names}")
    if infrastructure_plan is not None:
        emit(
            "Infrastructure observations: "
            f"{len(infrastructure_plan.new_sources)} added, "
            f"{len(infrastructure_plan.changed_sources)} changed, "
            f"{len(infrastructure_plan.moved_sources)} moved, "
            f"{len(infrastructure_plan.removed_sources)} removed, "
            f"{len(infrastructure_plan.unsupported_yaml)} unsupported YAML."
        )


def _print_surface_summary(plan: _SurfaceInitializationPlan) -> None:
    if not plan.has_work:
        return
    emit(
        "Surface initialization: "
        f"{len(plan.new_flow_entries)} flow page(s), "
        f"{len(plan.new_workflow_page_paths)} workflow page(s), "
        f"{len(plan.new_dependency_pages)} dependency page(s), "
        f"{int(plan.new_api_contract_page)} API-contract page(s), "
        f"policy {'updated' if plan.policy_changed else 'unchanged'}."
    )


def _discover_infrastructure_plan(
    source_snapshot: SourceSnapshot,
    generation_inputs: Mapping[str, object],
) -> InfrastructureSyncPlan:
    docker_inventory = get_docker_inventory(
        str(source_snapshot.root),
        source_snapshot=source_snapshot,
    )
    yaml_inventory = get_yaml_infrastructure_inventory(
        source_snapshot.root,
        source_snapshot=source_snapshot,
    )
    infrastructure_inventory = dict(docker_inventory)
    for source_path, info in yaml_inventory.items():
        infrastructure_inventory.setdefault(source_path, info)
    plan = build_infrastructure_sync_plan(
        source_snapshot,
        infrastructure_inventory,
        generation_inputs=generation_inputs,
    )
    emit(
        "Infrastructure discovery roots: "
        f"{', '.join(plan.discovery_roots)} "
        f"({len(plan.current_sources)} supported source(s), "
        f"{len(plan.unsupported_yaml)} unsupported YAML candidate(s))."
    )
    if plan.unsupported_yaml:
        emit(
            "Unsupported infrastructure YAML: "
            + ", ".join(str(item["path"]) for item in plan.unsupported_yaml)
        )
    return plan


def _with_planned_infrastructure_state(
    plan: _SurfaceInitializationPlan,
    infrastructure_plan: InfrastructureSyncPlan,
) -> _SurfaceInitializationPlan:
    if not infrastructure_plan.state_changed:
        return plan
    generation_inputs = with_infrastructure_generation_input(
        plan.generation_inputs,
        infrastructure_plan,
    )
    return replace(
        plan,
        generation_inputs=generation_inputs,
        generation_inputs_changed=(
            plan.generation_inputs_changed
            or generation_inputs != plan.generation_inputs
        ),
    )


def _with_planned_infrastructure_deselection_state(
    plan: _SurfaceInitializationPlan,
    infrastructure_plan: InfrastructureSyncPlan,
) -> _SurfaceInitializationPlan:
    if not infrastructure_plan.has_deselection_changes:
        return plan
    generation_inputs = with_infrastructure_deselection_generation_input(
        plan.generation_inputs,
        infrastructure_plan,
    )
    return replace(
        plan,
        generation_inputs=generation_inputs,
        generation_inputs_changed=(
            plan.generation_inputs_changed
            or generation_inputs != plan.generation_inputs
        ),
    )


def _sync_reuse_input_basis(
    options: _SyncRunOptions,
    manifest: SyncManifest,
    inventory_result: InventoryResult,
    source_snapshot: SourceSnapshot,
    surface_plan: _SurfaceInitializationPlan,
    repository_evidence: RepositoryEvidence,
    observation_inputs_hash: str | None = None,
) -> dict[str, object] | None:
    if options.repair_paths:
        # Minting a whole-wiki no-op capability belongs to ordinary full sync,
        # outside a selected-source evidence repair's publication scope.
        return None
    generation_options = runtime_generation_options(
        surfaces=surface_plan.surfaces,
        generation_inputs=surface_plan.generation_inputs,
        include_tests=options.include_tests,
        preserve_semantic=options.preserve_semantic,
    )
    return knowledge_reuse.build_reuse_input_basis(
        options.wiki_dir,
        inventory_result,
        source_snapshot,
        surface_plan.generation_inputs,
        generation_options,
        repository_evidence,
        include_plugins=options.include_plugins,
        manifest=manifest,
        observation_inputs_hash=observation_inputs_hash,
    )


def _sync_repository_evidence(options, source_snapshot, committed_state):
    # Private Git snapshots have no .git directory. They are materialized from
    # the pinned commit and rechecked on exit. Use the same evidence for the
    # initial evaluation and the final check of a potential no-op.
    if options.captured_revision is not None:
        from llm_wiki_engine.knowledge_model import WorkingTreeState

        evidence = RepositoryEvidence(evaluated_revision=options.captured_revision, working_tree=WorkingTreeState.CLEAN)
    else:
        evidence = collect_runtime_repository_evidence(
            options.src_dir, options.wiki_dir, source_snapshot=source_snapshot,
        )
    return retain_recorded_repository_identity(evidence, committed_state)


@observed_phase("knowledge_reuse")
def _try_sync_knowledge_reuse(
    options: _SyncRunOptions,
    manifest: SyncManifest,
    inventory_result: InventoryResult,
    source_snapshot: SourceSnapshot,
    surface_plan: _SurfaceInitializationPlan,
    repository_evidence: RepositoryEvidence,
    committed_state: CommittedKnowledgeState,
    observation_inputs_hash: str | None = None,
) -> _ReusedSync | None:
    artifacts = committed_state.artifacts
    if artifacts is None:
        return None
    commitment = artifacts.knowledge.extensions.get(knowledge_reuse.REUSE_EXTENSION_KEY)
    if commitment is None:
        return None
    if any(not basis.is_known for basis in manifest.evidence_baselines.values()) or any(
        tombstone.last_valid_basis is None for tombstone in manifest.tombstones.values()
    ):
        return None
    current_record = build_repository_record(evidence=repository_evidence)
    prior_record = artifacts.knowledge.bundle.repository
    if current_record.evaluated_revision != prior_record.evaluated_revision and (
        current_record.evaluated_revision == "unknown"
        or prior_record.evaluated_revision == "unknown"
    ):
        return None
    basis = _sync_reuse_input_basis(
        options,
        manifest,
        inventory_result,
        source_snapshot,
        surface_plan,
        repository_evidence,
        observation_inputs_hash,
    )
    if (
        basis is None
        or knowledge_reuse.bind_reuse_commitment(basis, manifest) != commitment
    ):
        return None
    maintenance_recheck = None
    if manifest.maintenance_state is not None:
        maintenance_recheck = knowledge_reuse.maintenance_reuse_check(
            options.wiki_dir, manifest, artifacts.knowledge, inventory_result, source_snapshot,
        )
        if maintenance_recheck is None:
            return None
    # Recheck additions, exact source bytes, explicit OpenAPI, and live wiki input
    # before returning without any builder/serialization/artifact write.
    if not source_snapshot_matches_current_files(source_snapshot):
        raise SyncRuntimeRefreshError(
            "source inputs changed while checking knowledge reuse"
        )
    openapi = surface_plan.generation_inputs.get("openapi")
    if isinstance(openapi, Mapping):
        from llm_wiki_engine.validation import resolve_portable_workspace_path

        path = resolve_portable_workspace_path(
            source_snapshot.root,
            str(openapi["path"]),
            path_error=SyncRuntimeRefreshError(
                "invalid OpenAPI path during knowledge reuse"
            ),
            escape_error=SyncRuntimeRefreshError(
                "OpenAPI path escaped during knowledge reuse"
            ),
        )
        if hash_file(path) != openapi["sha256"]:
            raise SyncRuntimeRefreshError(
                "OpenAPI input changed while checking knowledge reuse"
            )
    if knowledge_reuse.wiki_input_hashes(options.wiki_dir) != (
        basis["markdown_snapshot_hash"],
        basis["assets_hash"],
    ):
        raise SyncRuntimeRefreshError(
            "wiki inputs changed while checking knowledge reuse"
        )
    current_repository, _ = _sync_repository_evidence(options, source_snapshot, committed_state)
    if (
        knowledge_reuse.repository_input_hash(
            build_repository_record(evidence=current_repository)
        )
        != basis["repository_hash"]
    ):
        raise SyncRuntimeRefreshError(
            "repository identity changed while checking knowledge reuse"
        )
    if knowledge_reuse.implementation_hash() != basis["implementation_hash"]:
        raise SyncRuntimeRefreshError(
            "implementation changed while checking knowledge reuse"
        )
    if maintenance_recheck is not None:
        maintenance_recheck()
    committed_state.assert_current()
    from llm_wiki_engine.wiki_write_basis import ACTIVE_WRITE_BASIS
    from llm_wiki_engine.knowledge_storage_io import _absolute_path

    write_basis = ACTIVE_WRITE_BASIS.get()
    if write_basis is not None and write_basis.root == _absolute_path(options.wiki_dir):
        write_basis.source_snapshot = source_snapshot
    record_counts(written_artifacts=0)
    return _ReusedSync(
        knowledge_reuse.unchanged_commit_result(
            committed_state, manifest, dry_run=options.dry_run
        ),
        inventory_result.cache_stats,
    )


def _preflight_page_transition_governance(wiki_dir: Path, plan: PageTransitionPlan) -> None:
    if not (wiki_dir / GOVERNANCE_FILENAME).is_file():
        return
    from llm_wiki_engine.knowledge_governance import (
        ConceptGovernanceReference, natural_key_for, reconcile_concepts,
    )
    from llm_wiki_engine.knowledge_model import PAGE_KIND_TO_CONCEPT_KIND

    ledger = load_governance(wiki_dir).ledger
    moves = identity_moves(plan, ledger)
    references = []
    for item in (*plan.transitions, *plan.retained):
        page_kind = PageKind.ENTITIES if item.owner.scope == "entity" else PageKind.MODULES
        concept_kind = PAGE_KIND_TO_CONCEPT_KIND[page_kind].value
        references.append(ConceptGovernanceReference(
            locator=mcp_uri(page_kind, Path(item.final_path).stem),
            concept_kind=concept_kind,
            natural_key=natural_key_for(concept_kind, item.final_path),
        ))
    reconcile_concepts(ledger, references, moves=moves)


def _plan_source_page_transitions(
    wiki_dir: Path,
    manifest: SyncManifest,
    inventory: dict,
    diff: SyncDiff,
    module_page_map: Mapping[str, str],
    entity_occurrence_page_map: Mapping[tuple[str, str, int], str],
    *,
    source_selection_policy: SourceSelectionPolicy | None = None,
    released_inputs: ReleasedPageInputs | None = None,
    source_content_hashes: Mapping[str, str] | None = None,
) -> PageTransitionPlan:
    deleted_sources = frozenset(
        source for source in {
            *manifest.sources, *(owner.source_path for owner in manifest.page_source_mappings.values()),
        }
        if source_selection_policy is not None and not path_is_selected(source_selection_policy, source)
    )
    plan = plan_page_transitions(
        wiki_dir,
        manifest,
        inventory,
        module_page_map=module_page_map,
        entity_occurrence_page_map=entity_occurrence_page_map,
        refresh_sources=frozenset(_refresh_files_for_diff(diff)),
        deleted_source_paths=deleted_sources, released_inputs=released_inputs,
        source_content_hashes=source_content_hashes,
    )
    repairs = {item.path: item for item in plan.retained_page_repairs}
    from .sync_transitions import RetainedPageRepair
    from llm_wiki_engine.knowledge_storage import MAX_EXPANDED_BYTES
    from llm_wiki_engine.knowledge_storage_io import StorageReadSession
    with StorageReadSession(wiki_dir).phase() as reader:
        for number, page in enumerate(plan.retained):
            # A merge can bring a second page of a module that is still there. It is a former one, too. And it can
            # bring the version of a former page from before its file was gone.
            merged = manifest.merged is not None and (
                page.old_path in manifest.tombstones or page.owner.scope == "module" and page.owner.source_path in inventory)
            if not page.retired and not merged:
                continue
            path = page.source_path
            content = reader.read(path, MAX_EXPANDED_BYTES)
            try:
                original = content.decode("utf-8")
            except UnicodeDecodeError:
                try:
                    original = content.decode("cp1252")
                except UnicodeDecodeError as exc:
                    raise SourceRetirementError(f"Retained page encoding is unavailable: {path!r}") from exc
            text = repairs[path].text if path in repairs else original
            if not text.startswith(SOURCE_MEMBER_REMOVED_HEADER if page.retired else _FORMER_PAGE_HEADERS):
                # Its file can have come back without the declaration.
                text = (SOURCE_MEMBER_REMOVED_HEADER if page.retired else _DEPRECATION_HEADER) + text.removeprefix(_DEPRECATION_HEADER)
                repairs[path] = RetainedPageRepair(
                    path, content, text, f"retirement-{number:06d}", "source member retirement",
                    final_path=page.final_path if page.moved else None,
                )
    plan = replace(plan, retained_page_repairs=tuple(repairs.values()))
    _preflight_page_transition_governance(wiki_dir, plan)
    return plan


def _with_merged_pages(options, manifest, inventory, maps, source_content_hashes, committed_state, leaving) -> SyncManifest:
    """Know the pages that a merged branch has brought. This sync removes the ``leaving`` ones."""
    from llm_wiki_engine.maintenance_evidence import current_acknowledgments
    from .described_pages import generated_page
    from .page_custody import MergedPages
    from .sync_transitions import continued_owners, current_page_keys
    from .unrecorded_pages import with_unrecorded_pages

    commits = options.commits
    if commits.merges and not commits.is_unchanged(DEFAULT_LAYOUT.manifest):
        emit("Error: another sync has changed the wiki in the meantime. Run this one again.", stream="stderr")
        raise SyncAborted(2)
    if options.layout.of_persons:
        options.layout.give_way(current_page_keys(
            inventory, module_page_map=maps.module_page_map, entity_occurrence_page_map=maps.entity_occurrence_page_cache))
    result = with_unrecorded_pages(
        options.wiki_dir, manifest, inventory, artifacts=committed_state.artifacts, commits=commits, layout=options.layout, leaving=leaving,
        trace=partial(
            continued_owners, inventory=inventory, module_page_map=maps.module_page_map,
            entity_occurrence_page_map=maps.entity_occurrence_page_cache, source_content_hashes=source_content_hashes,
        ),
        generate=partial(
            generated_page, inventory=inventory, modules=maps.module_page_map, entities=maps.entity_occurrence_page_cache),
    )
    if manifest.maintenance_state is None:
        return result
    ours = {acknowledgment["basis_hash"] for acknowledgment in current_acknowledgments(manifest.maintenance_state)}
    others = tuple(acknowledgment for _, state, _ in commits.other_states() if state.maintenance_state is not None
                   for acknowledgment in current_acknowledgments(state.maintenance_state) if acknowledgment["basis_hash"] not in ours)
    return replace(result, merged=replace(result.merged or MergedPages(), acknowledgments=others)) if others else result


def _prepare_sync_run(
    options: _SyncRunOptions,
    *,
    captured: InventoryResult | None = None,
) -> _PreparedSyncRun | _ReusedSync | None:
    # A range preview already admitted and rechecks every path in its private
    # Git snapshot. Never run helper setup, consult caches or accept a partial
    # inventory in place of that capture.
    if (captured is None) != (options.captured_revision is None):
        raise SyncOwnershipError("A private Git preview requires both inventory and revision")
    if captured is not None and (
        not options.dry_run or options.include_plugins or options.force
        or captured.failed or captured.source_snapshot is None
        or captured.source_snapshot.root != Path(options.src_dir)
    ):
        raise SyncOwnershipError("Invalid source capture for a private sync preview")
    assert_no_pending_page_moves(options.wiki_dir)
    manifest, seed_manifest = _load_or_seed_manifest(options)
    if manifest is None and options.retire_missing_sources:
        raise SourceRetirementError("Historical source retirement needs an intact prior source/wiki snapshot")
    if manifest is None and not seed_manifest:
        return None
    if manifest is not None:
        from llm_wiki_engine.sync_manifest import unrecognised_generation_input_records

        newer = unrecognised_generation_input_records(manifest.generation_inputs)
        if newer:
            raise SyncOwnershipError(
                f"The manifest carries generation input {newer[0]!r}, written by a newer llm-wiki. This version "
                "would rewrite the pages that record binds without updating it. Upgrade llm-wiki, then sync again; "
                "read-only commands still work."
            )

    baseline_manifest = manifest or SyncManifest()
    _validate_persisted_source_selection(options, manifest)
    options = replace(
        options,
        cache_options=prepare_cache_options(options.src_dir, options.cache_options),
    )
    committed_state = capture_committed_knowledge(options.wiki_dir, manifest)
    prior_runtime_provenance = committed_runtime_provenance(
        options.wiki_dir,
        manifest,
        committed_state=committed_state,
    )
    _preflight_sync_governance(
        options.wiki_dir, baseline_manifest, committed_state=committed_state
    )
    emit(f"Syncing wiki from source: {options.src_dir}")
    emit(f"Wiki directory: {options.wiki_dir}")
    source_snapshot = captured.source_snapshot if captured is not None else build_source_snapshot(
        options.src_dir,
        include_tests=options.include_tests,
        source_selection=options.source_selection,
    )
    assert source_snapshot is not None
    source_selection_prune = prune_manifest_for_source_selection(
        baseline_manifest,
        source_snapshot.source_selection_policy,
        source_snapshot=source_snapshot,
    )
    deselected_prose = module_retirement.inspect_deselections(
        options.wiki_dir, baseline_manifest, committed_state, source_selection_prune.deselected_page_paths,
    )
    baseline_manifest = source_selection_prune.manifest
    if manifest is not None:
        manifest = baseline_manifest
    selected_openapi, generation_inputs = _resolve_openapi_generation_input(
        options,
        baseline_manifest,
        source_snapshot,
    )
    cached_analysis = None
    if captured is None:
        from .extraction_service import InventoryRequest, prepare_inventory_helpers
        prepare_inventory_helpers(InventoryRequest(
            src_dir=options.src_dir, source_snapshot=source_snapshot,
            source_selection=options.source_selection,
            helper_cache_dir=options.helper_cache_dir,
            include_tests=options.include_tests,
            include_plugins=options.include_plugins,
        ))
        if manifest is not None and not _invalid_manifest_hash_paths(manifest):
            cached_analysis = sync_analysis_cache.load(
                options, source_snapshot, baseline_manifest, generation_inputs, committed_state,
            )
    cached_wiki_inputs = knowledge_reuse.wiki_input_hashes(options.wiki_dir) if cached_analysis is not None else None
    extracted = _ExtractedSyncInventory(captured, source_snapshot) if captured is not None else (
        _ExtractedSyncInventory(
            sync_analysis_cache.inventory_result(cached_analysis, source_snapshot, options), source_snapshot,
        ) if cached_analysis is not None else _extract_current_inventory(
            options, source_snapshot=source_snapshot,
            implementation_cache_artifacts=committed_state.artifacts,
        )
    )
    inventory_result = extracted.result
    source_snapshot = extracted.source_snapshot
    inventory_result = _qualify_surviving_module_inventory(
        options, source_snapshot, baseline_manifest, inventory_result, observations=captured,
    )
    if inventory_result.inventory != extracted.result.inventory:
        cached_analysis = None
    inventory = inventory_result.inventory
    source_content_hashes = source_snapshot.hashes_for(inventory)
    captured_prior_sources = set(source_snapshot.hashes_for()) & set(baseline_manifest.sources)
    unobserved = sorted(
        path for path in captured_prior_sources - set(inventory)
        if inventory_result.path_outcomes.get(path, {}).get("reason") != "module-alias"
    )
    if unobserved:
        raise SourceRetirementError(
            f"Selected source is still captured but has no documentable inventory: {unobserved[0]!r}. "
            "Resolve parser/coverage or empty-module classification before retiring its pages."
        )
    repair_only = manifest is not None and bool(_invalid_manifest_hash_paths(manifest))
    maps = (
        _SyncPageMaps(
            cached_analysis["module_page_map"],
            {(a, b): c for a, b, c in cached_analysis["entity_page_map"]},
            {(a, b, c): d for a, b, c, d in cached_analysis["entity_occurrence_page_map"]},
        ) if cached_analysis is not None else _prepare_sync_page_maps(inventory)
    )
    if manifest is None:
        manifest = _build_manifest_from_inventory(
            inventory,
            options.src_dir,
            entity_page_cache=maps.entity_page_cache,
            entity_occurrence_page_cache=maps.entity_occurrence_page_cache,
            module_page_map=maps.module_page_map,
            retained_page_paths=retained_concept_page_paths(options.wiki_dir),
            unknown_evidence_reason=MANIFEST_STATE_UNAVAILABLE,
            source_content_hashes=source_content_hashes,
        )
    elif captured is None and options.commits is not None and not repair_only and not options.initialize_surfaces:
        if options.layout is not None:
            source_selection_prune = replace(source_selection_prune, deselected_page_paths=options.layout.without_other_pages(
                source_selection_prune.deselected_page_paths, options.commits))
        manifest = baseline_manifest = _with_merged_pages(
            options, manifest, inventory, maps, source_content_hashes, committed_state,
            frozenset(map(portable_path_key, source_selection_prune.deselected_page_paths)))
    contracts = build_api_contracts(
        inventory,
        openapi_file=selected_openapi,
        source_root=options.src_dir,
        source_snapshot=source_snapshot,
    )
    entrypoint_analysis = _detect_sync_entry_points(
        inventory,
        options.src_dir,
        source_snapshot=source_snapshot,
        include_plugins=options.include_plugins,
    )
    entries = attach_routes_to_entry_points(entrypoint_analysis.entries, contracts)
    contracts = _linked_api_contracts(contracts, entries)
    from dataclasses import asdict
    cached_graph_matches = bool(cached_analysis is not None
                                and cached_analysis["coverage"] == "full"
                                and cached_analysis["entrypoint_analysis"] == asdict(entrypoint_analysis)
                                and cached_analysis["contracts"] == contracts)
    if cached_analysis is not None and not cached_graph_matches:
        reason = "inventory-only-capture" if cached_analysis["coverage"] == "inventory" else "detector-observations-changed"
        emit(f"Sync graph reuse: miss ({reason})", flush=True)
    diff = _compute_sync_diff(
        manifest,
        inventory,
        options,
        maps,
        source_content_hashes,
    )
    # Membership is qualified by prior source coordinates before any unchanged
    # fast path. Absent physical pages do not acquire invented retained content.
    if seed_manifest or repair_only or options.initialize_surfaces:
        # These runs move no pages.
        current_entity_paths = {portable_path_key(canonical_path(PageKind.ENTITIES, name)) for name in maps.entity_occurrence_page_cache.values()}
        retired_pages = [
            (path, owner, owner) for path, owner in discover_retired_entities(manifest, inventory).items()
            if (options.wiki_dir / path).exists()
            and portable_path_key(path) not in current_entity_paths
            and not (owner.entity_name in diff.moved_entities and diff.moved_entities[owner.entity_name][0] == owner.source_path)
        ]
    else:
        retired_pages = [(page.final_path, page.owner, page.recorded) for page in source_page_custody(
            options.wiki_dir, manifest, inventory, module_page_map=maps.module_page_map,
            entity_occurrence_page_map=maps.entity_occurrence_page_cache, source_content_hashes=source_content_hashes,
        ).retained if page.retired]
    earlier = retired_entity_semantics(manifest)
    retained_semantics = {
        path: baseline for path, _, recorded in retired_pages
        if (baseline := historical_entity_semantics(manifest, recorded, retired=earlier)) is not None
    }
    generation_inputs = with_entity_retirement_state(
        generation_inputs, {path: owner for path, owner, _ in retired_pages}, generated_semantics=retained_semantics,
    )
    released_inputs = historical_plan.released_inputs(manifest, committed_state.artifacts, source_snapshot)
    missing_pages = (
        find_missing_source_pages(
            options.wiki_dir, manifest, inventory,
            module_page_map=maps.module_page_map,
            entity_occurrence_page_map=maps.entity_occurrence_page_cache,
            refresh_sources=frozenset(_refresh_files_for_diff(diff)), released_inputs=released_inputs,
            source_content_hashes=source_content_hashes,
        )
        if not seed_manifest and not repair_only and not options.initialize_surfaces
        else {}
    )
    generated_plan = None
    if not seed_manifest and not repair_only and not options.initialize_surfaces:
        generated_plan = _plan_source_page_transitions(
            options.wiki_dir, manifest, inventory, diff,
            maps.module_page_map, maps.entity_occurrence_page_cache,
            source_selection_policy=source_snapshot.source_selection_policy, released_inputs=released_inputs,
            source_content_hashes=source_content_hashes,
        )
        generated_plan, diff.generated_page_repairs = plan_generated_source_repairs(
            options.wiki_dir, generated_plan, manifest, inventory,
            maps.module_page_map, maps.entity_occurrence_page_cache,
            module_renderer=_generate_module_md, entity_renderer=_generate_entity_md,
        )
        if any(item.reason == "source member retirement" for item in generated_plan.retained_page_repairs):
            # Page application must run for recovery/header repair even when
            # source bytes and the already committed retirement marker match.
            diff.retirement_repairs = True
    generation_inputs = historical_plan.plan_retirement(
        options, manifest, committed_state, source_snapshot, inventory, generated_plan, generation_inputs
    )
    retirement_plan = module_retirement.plan(
        options, manifest, committed_state, source_snapshot, inventory, generated_plan, generation_inputs,
    )
    # An ordinary apply still deprecates missing modules. Only explicit manual
    # force or a disposable preview may put candidates on the removal path.
    if options.force or options.dry_run:
        diff.module_retirements = retirement_plan.candidates
    surface_plan = _build_surface_initialization_plan(
        options,
        manifest,
        inventory,
        entries,
        source_changed=diff.has_changes,
        api_contracts=contracts,
        generation_inputs=generation_inputs,
        source_snapshot=source_snapshot,
        cached_dependency_analysis=cached_analysis["graph_observations"]["dependency_analysis"] if cached_analysis is not None and cached_graph_matches else None,
    )
    infrastructure_plan = _discover_infrastructure_plan(
        source_snapshot,
        manifest.generation_inputs,
    )
    infrastructure_plan = _qualify_infrastructure_page_drift(
        options,
        infrastructure_plan,
        page_maps=maps,
        source_snapshot=source_snapshot,
    )
    if not seed_manifest:
        if repair_only or options.initialize_surfaces:
            surface_plan = _with_planned_infrastructure_deselection_state(
                surface_plan,
                infrastructure_plan,
            )
        else:
            surface_plan = _with_planned_infrastructure_state(
                surface_plan,
                infrastructure_plan,
            )
    evaluated_generation_options = runtime_generation_options(
        surfaces=surface_plan.surfaces,
        generation_inputs=surface_plan.generation_inputs,
        include_tests=options.include_tests,
        preserve_semantic=options.preserve_semantic,
    )
    current_source_snapshot_hash = runtime_source_snapshot_hash(
        source_snapshot,
        generation_inputs=surface_plan.generation_inputs,
        plugin_lock_path=inventory_result.plugin_lock_path,
        plugin_lock_hash=inventory_result.plugin_lock_hash,
    )
    current_generation_options_hash = runtime_generation_options_hash(
        evaluated_generation_options,
    )
    generator_refresh_required = bool(
        not seed_manifest
        and (
            prior_runtime_provenance is None
            or prior_runtime_provenance.generator_version != __version__
        )
    )
    generation_profile_changed = (
        prior_runtime_provenance is not None
        and prior_runtime_provenance.generation_options_hash != current_generation_options_hash
    )
    runtime_provenance_changed = bool(
        not seed_manifest
        and (
            prior_runtime_provenance is None
            or prior_runtime_provenance.source_snapshot_hash
            != current_source_snapshot_hash
            or generation_profile_changed
            or generator_refresh_required
        )
    )
    evidence_refresh_sources = (
        _recoverable_evidence_refresh_sources(manifest, inventory, diff)
        if not options.initialize_surfaces
        and not seed_manifest and not repair_only else ()
    )
    runtime_basis_refresh = bool(
        options.initialize_surfaces
        and runtime_provenance_changed
        and not diff.has_changes
        and not repair_only
        and not seed_manifest
    )
    if (
        options.initialize_surfaces
        and generator_refresh_required
        and not runtime_basis_refresh
        and not repair_only
        and not seed_manifest
    ):
        # A generator migration is known before the graph and retirement
        # projection exist. Keep that evidence without inventing surface counts.
        inputs = _GuardInputs(
            manifest=manifest, source_snapshot=source_snapshot, application_diff=diff,
            surface_plan=surface_plan, infrastructure_plan=infrastructure_plan,
            source_selection_prune=source_selection_prune, module_retirement_plan=retirement_plan,
            committed_state=committed_state, deselected_prose=deselected_prose,
            generator_refresh_required=True, generation_profile_changed=generation_profile_changed,
        )
        _record_guard_plan(options, _sync_guard_plan(options, inputs, surfaces_planned=False))
        raise SyncRuntimeRefreshError(
            "cannot initialize optional surfaces while a generator transition "
            "is pending; "
            "run a normal `llm-wiki sync` first"
        )
    reuse_observations_hash = knowledge_reuse.observation_inputs_hash(
        entrypoint_observations=entrypoint_analysis.observations,
        entry_points=entries,
        api_contracts=contracts,
        dependency_analysis=surface_plan.dependency_analysis,
    )
    repository_evidence, identity_note = _sync_repository_evidence(options, source_snapshot, committed_state)
    if identity_note is not None:
        emit(identity_note, flush=True)
    if (
        not options.rebuild_knowledge
        and not options.repair_paths
        and not options.retire_missing_sources
        and historical.INPUT not in baseline_manifest.generation_inputs
        and options.knowledge_format is None
        and not options.initialize_surfaces
        and not seed_manifest
        and not repair_only
        and not runtime_provenance_changed
        and not evidence_refresh_sources
        and not diff.has_changes
        and not diff.module_retirements
        and not surface_plan.has_work
        and not missing_pages
        and not diff.generated_page_repairs
        and not infrastructure_plan.has_changes
        and not source_selection_prune.deselected_source_paths
        and not source_selection_prune.deselected_page_paths
        and manifest.merged is None
    ):
        reused = _try_sync_knowledge_reuse(
            options,
            manifest,
            inventory_result,
            source_snapshot,
            surface_plan,
            repository_evidence,
            committed_state,
            reuse_observations_hash,
        )
        if reused is not None:
            if cached_wiki_inputs is not None and knowledge_reuse.wiki_input_hashes(options.wiki_dir) != cached_wiki_inputs:
                raise sync_analysis_cache.SyncAnalysisMutationError("wiki changed during cached sync planning")
            if cached_analysis is not None and sync_analysis_cache.input_key(
                options, source_snapshot, manifest, surface_plan.generation_inputs,
            ) != cached_analysis["input_key"]:
                raise sync_analysis_cache.SyncAnalysisMutationError("analysis inputs changed during cached sync")
            if retirement_plan.candidates or retirement_plan.edited or retirement_plan.unverified:
                # The default command can leave a deprecated module in place and
                # reuse its artifacts. Preserve the same proposed removals as preview.
                inputs = _GuardInputs(
                    manifest=manifest, source_snapshot=source_snapshot, application_diff=diff,
                    surface_plan=surface_plan, infrastructure_plan=infrastructure_plan,
                    source_selection_prune=source_selection_prune, module_retirement_plan=retirement_plan,
                    committed_state=committed_state,
                )
                return replace(reused, guard_plan=_sync_guard_plan(options, inputs))
            return reused
    graph_options = options
    graph_plan = surface_plan
    if options.initialize_surfaces:
        graph_options = replace(options, initialize_surfaces=frozenset())
        refreshed_manifest = manifest.with_generation_state(
            surfaces=surface_plan.surfaces,
            generation_inputs=surface_plan.generation_inputs,
        )
        refreshed_plan = _build_surface_initialization_plan(
            graph_options,
            refreshed_manifest,
            inventory,
            entries,
            source_changed=False,
            api_contracts=contracts,
            generation_inputs=surface_plan.generation_inputs,
            source_snapshot=source_snapshot,
        )
        graph_plan = refreshed_plan
        if runtime_basis_refresh:
            surface_plan = replace(
                refreshed_plan,
                surfaces=surface_plan.surfaces,
                policy_changed=surface_plan.policy_changed,
                generation_inputs=surface_plan.generation_inputs,
                generation_inputs_changed=surface_plan.generation_inputs_changed,
                requested_surfaces=options.initialize_surfaces,
            )
            graph_plan = surface_plan
    # Initialization can replace the requested surface plan with the effective
    # ordinary-generation plan. Commit that same observation basis in both modes.
    reuse_observations_hash = knowledge_reuse.observation_inputs_hash(
        entrypoint_observations=entrypoint_analysis.observations,
        entry_points=entries,
        api_contracts=contracts,
        dependency_analysis=graph_plan.dependency_analysis,
    )
    graph_observations = _RuntimeGraphObservations(**cached_analysis["graph_observations"]) if cached_analysis is not None and cached_graph_matches else _build_sync_graph_observations(
        graph_options,
        inventory,
        source_snapshot,
        entries,
        entrypoint_analysis.observations,
        graph_plan,
        graph_plan.dependency_analysis,
        data_effect_observations=inventory_result.data_effect_observations,
        import_observations=inventory_result.import_observations,
    )
    generated_surface_transition = (
        _planned_generated_surface_prune(
            options.wiki_dir,
            source_snapshot,
            inventory,
            graph_observations,
            migrate_workflows=bool(evaluated_generation_options["workflows_enabled"]) and not repair_only,
            committed_state=committed_state,
            merged_pages=options.layout.surfaces if options.layout is not None else None,
            defer_detector_retirement=bool(
                options.initialize_surfaces and not runtime_basis_refresh
            ),
        )
        if not seed_manifest
        else _GeneratedSurfaceTransition()
    )
    live_workflow_paths = {
        canonical_path(PageKind.WORKFLOWS, name) for name in get_call_graph(inventory)
    }
    new_workflow_page_paths = (
        tuple(
            sorted(
                path
                for path in live_workflow_paths
                if (
                    not (options.wiki_dir / path).is_file()
                    or path in generated_surface_transition.retired_page_paths
                )
            )
        )
        if (
            generated_surface_transition.managed_surface_index
            and bool(evaluated_generation_options["workflows_enabled"])
            and (not options.initialize_surfaces or runtime_basis_refresh)
        )
        else ()
    )
    surface_plan = replace(
        surface_plan,
        managed_flow_page_paths=(generated_surface_transition.managed_flow_page_paths),
        managed_workflow_page_paths=(
            generated_surface_transition.managed_workflow_page_paths
        ),
        new_workflow_page_paths=new_workflow_page_paths,
        workflow_moves=generated_surface_transition.workflow_moves,
        managed_surface_index=generated_surface_transition.managed_surface_index,
        prior_surface_source_overrides=(
            generated_surface_transition.prior_source_overrides
        ),
        prior_flow_entries=generated_surface_transition.prior_flow_entries,
        protected_retirement_paths=generated_surface_transition.protected_retirement_paths,
    )
    source_selection_prune = replace(
        source_selection_prune,
        deselected_surface_page_paths=(generated_surface_transition.retired_page_paths),
    )
    application_diff = (
        _generator_refresh_diff(diff, inventory)
        if generator_refresh_required
        and (not options.initialize_surfaces or runtime_basis_refresh)
        else diff
    )
    if evidence_refresh_sources:
        application_diff = deepcopy(application_diff)
        application_diff.changed_files.extend(
            path for path in evidence_refresh_sources if path not in application_diff.changed_files
        )
        application_diff.unchanged_files = [
            path for path in application_diff.unchanged_files if path not in evidence_refresh_sources
        ]
    if missing_pages:
        application_diff = deepcopy(application_diff)
        application_diff.missing_pages = missing_pages
    page_transitions = None
    if (
        not seed_manifest
        and not repair_only
        and (not options.initialize_surfaces or runtime_basis_refresh)
        and (application_diff.has_changes or diff.module_retirements or runtime_provenance_changed or runtime_basis_refresh)
    ):
        page_transitions = _plan_source_page_transitions(
            options.wiki_dir, manifest, inventory, application_diff,
            maps.module_page_map, maps.entity_occurrence_page_cache,
            source_selection_policy=source_snapshot.source_selection_policy, released_inputs=released_inputs,
            source_content_hashes=source_content_hashes,
        )
    if page_transitions is not None and generated_plan is not None:
        generated_repairs = tuple(r for r in generated_plan.retained_page_repairs if r.reason == "generated sections")
        if generated_repairs:
            # Source/provider refreshes regenerate complete pages instead.
            regenerated = set(_refresh_files_for_diff(application_diff))
            generated_repairs = tuple(r for r in generated_repairs if diff.generated_page_repairs[r.path].source_path not in regenerated)
            page_transitions = replace(page_transitions, retained_page_repairs=page_transitions.retained_page_repairs + generated_repairs)
    if cached_wiki_inputs is not None and knowledge_reuse.wiki_input_hashes(options.wiki_dir) != cached_wiki_inputs:
        raise sync_analysis_cache.SyncAnalysisMutationError("wiki changed during cached sync planning")
    return _PreparedSyncRun(
        manifest=manifest,
        seed_manifest=seed_manifest,
        repair_only=repair_only,
        inventory_result=inventory_result,
        source_snapshot=source_snapshot,
        inventory=inventory,
        page_maps=maps,
        diff=diff,
        application_diff=application_diff,
        surface_plan=surface_plan,
        repository_evidence=repository_evidence,
        graph_observations=graph_observations,
        infrastructure_plan=infrastructure_plan,
        source_selection_prune=source_selection_prune,
        runtime_provenance_changed=runtime_provenance_changed,
        generator_refresh_required=generator_refresh_required,
        evidence_refresh_sources=evidence_refresh_sources,
        runtime_basis_refresh=runtime_basis_refresh,
        generation_profile_changed=generation_profile_changed,
        deselected_prose=deselected_prose,
        module_retirement_plan=retirement_plan,
        log_missing=not (options.wiki_dir / canonical_path(PageKind.LOG)).is_file(),
        prior_generator_version=(
            prior_runtime_provenance.generator_version if prior_runtime_provenance is not None else None
        ),
        committed_state=committed_state,
        reuse_observations_hash=reuse_observations_hash,
        entrypoint_analysis=entrypoint_analysis,
        contracts=contracts,
        page_transitions=page_transitions,
        analysis_reused=cached_graph_matches,
        analysis_input_key=cached_analysis["input_key"] if cached_analysis is not None else None,
    )


def _preflight_sync_governance(
    wiki_dir: Path,
    manifest: SyncManifest,
    *,
    committed_state: CommittedKnowledgeState | None = None,
) -> None:
    """Reject corrupt or missing committed governance before page mutation."""

    try:
        load_governance(
            wiki_dir,
            expected_bundle_id=committed_governance_bundle_id(
                wiki_dir,
                manifest,
                committed_state=committed_state,
            ),
        )
    except FileNotFoundError:
        marker = manifest.artifact_hashes
        if getattr(marker, "governance_hash", None) is not None:
            raise GovernanceError(
                GOVERNANCE_FILENAME,
                "is missing but the sync manifest commits governed artifacts; "
                "restore the ledger from version control before syncing",
                code="governance-missing",
            )


def _infrastructure_page_path(wiki_dir: Path, record: Mapping[str, object]) -> Path:
    relative = str(record.get("page_path") or "")
    parts = Path(relative).parts
    if (
        len(parts) != 2
        or parts[0] != "infrastructure"
        or not parts[1].endswith(".md")
        or parts[1] in {".md", "..md"}
    ):
        raise ValueError(f"invalid persisted infrastructure page path: {relative!r}")
    return wiki_dir / relative


def _merge_infrastructure_notes(existing: str | None, generated: str) -> str:
    if existing is None or _section_body(existing, "Notes") is None:
        return generated
    return _preserve_level_two_section_exact(existing, generated, "Notes")


def _record_infrastructure_write(
    result: SyncResult,
    state: str,
    *,
    label: str,
) -> None:
    if state == "created":
        result.created += 1
        emit(f"  CREATE infrastructure: {label}")
    elif state == "updated":
        result.updated += 1
        emit(f"  UPDATE infrastructure: {label}")
    else:
        result.skipped += 1
        emit(f"  SKIP infrastructure (unchanged): {label}")


def _write_current_infrastructure_page(
    options: _SyncRunOptions,
    plan: InfrastructureSyncPlan,
    result: SyncResult,
    source_path: str,
    *,
    module_page_map: Mapping[str, str],
    unsupported_sources: Mapping[str, Mapping[str, object]],
    semantic_source: Path | None = None,
) -> Path:
    record = plan.current_sources[source_path]
    path = _infrastructure_page_path(options.wiki_dir, record)
    existing_path = (
        (path if path.is_file() else semantic_source)
        if options.preserve_semantic
        else None
    )
    existing = (
        read_md(existing_path) if existing_path and existing_path.is_file() else None
    )
    generated = _generate_infrastructure_md(
        source_path,
        plan.inventory[source_path],
        module_page_map,
        {source: dict(details) for source, details in unsupported_sources.items()},
    )
    merged = _merge_infrastructure_notes(existing, generated)
    state = _write_md_if_changed(path, merged)
    _record_infrastructure_write(result, state, label=source_path)
    return path


def _qualify_infrastructure_page_drift(
    options: _SyncRunOptions,
    plan: InfrastructureSyncPlan,
    *,
    page_maps: _SyncPageMaps,
    source_snapshot: SourceSnapshot,
) -> InfrastructureSyncPlan:
    """Promote page drift without treating the semantic Notes body as generated."""

    changed = set(plan.changed_sources)
    unsupported_sources = unsupported_source_summary(source_snapshot)
    for source_path in plan.unchanged_sources:
        record = plan.current_sources[source_path]
        path = _infrastructure_page_path(options.wiki_dir, record)
        existing = read_md(path) if path.is_file() else None
        generated = _generate_infrastructure_md(
            source_path,
            plan.inventory[source_path],
            page_maps.module_page_map,
            unsupported_sources,
        )
        expected = _merge_infrastructure_notes(
            existing if options.preserve_semantic else None,
            generated,
        )
        if existing is None or _normalize_md(existing) != _normalize_md(expected):
            changed.add(source_path)

    repair_tombstones: list[str] = []
    cleanup_moved_pages: list[str] = []
    live_pages = {record["page_path"] for record in plan.current_sources.values()}
    raw_tombstones = plan.next_state.get("tombstones")
    tombstones = raw_tombstones if isinstance(raw_tombstones, Mapping) else {}
    for source_path, raw_record in sorted(tombstones.items()):
        if not isinstance(source_path, str) or not isinstance(raw_record, Mapping):
            continue
        if source_path in plan.removed_sources or source_path in plan.moved_sources:
            continue
        path = _infrastructure_page_path(options.wiki_dir, raw_record)
        reason = raw_record.get("reason")
        if reason == "source-moved":
            if path.is_file() and raw_record["page_path"] not in live_pages:
                cleanup_moved_pages.append(source_path)
            continue
        if reason != "source-removed":
            continue
        existing = read_md(path) if path.is_file() else None
        expected = _merge_infrastructure_notes(
            existing if options.preserve_semantic else None,
            infrastructure_tombstone_markdown(source_path, raw_record),
        )
        if existing is None or _normalize_md(existing) != _normalize_md(expected):
            repair_tombstones.append(source_path)

    unchanged = tuple(
        source_path
        for source_path in plan.unchanged_sources
        if source_path not in changed
    )
    return replace(
        plan,
        changed_sources=tuple(sorted(changed)),
        unchanged_sources=unchanged,
        repair_tombstones=tuple(repair_tombstones),
        cleanup_moved_pages=tuple(cleanup_moved_pages),
    )


def _apply_infrastructure_plan(
    options: _SyncRunOptions,
    plan: InfrastructureSyncPlan,
    result: SyncResult,
    *,
    page_maps: _SyncPageMaps,
    source_snapshot: SourceSnapshot,
) -> None:
    _apply_deselected_infrastructure_pages(options, plan, result)
    _apply_current_infrastructure_plan(
        options,
        plan,
        result,
        page_maps=page_maps,
        source_snapshot=source_snapshot,
    )


def _apply_deselected_infrastructure_pages(
    options: _SyncRunOptions,
    plan: InfrastructureSyncPlan,
    result: SyncResult,
) -> None:
    for relative in plan.deselected_page_paths:
        path = _infrastructure_page_path(
            options.wiki_dir,
            {"page_path": relative},
        )
        if path.is_symlink():
            raise ValueError(
                f"refusing to remove symlinked deselected infrastructure page: {relative}"
            )
        if path.is_file():
            unlink_maintenance_page(path)
            result.deprecated += 1
            emit(f"  REMOVE deselected infrastructure page: {relative}")


def _apply_current_infrastructure_plan(
    options: _SyncRunOptions,
    plan: InfrastructureSyncPlan,
    result: SyncResult,
    *,
    page_maps: _SyncPageMaps,
    source_snapshot: SourceSnapshot,
) -> None:
    unsupported_sources = unsupported_source_summary(source_snapshot)
    for old_path, new_path in plan.moved_sources.items():
        old_page = _infrastructure_page_path(
            options.wiki_dir, plan.prior_sources[old_path]
        )
        new_page = _write_current_infrastructure_page(
            options,
            plan,
            result,
            new_path,
            module_page_map=page_maps.module_page_map,
            unsupported_sources=unsupported_sources,
            semantic_source=old_page,
        )
        if old_page != new_page and old_page.is_file():
            unlink_maintenance_page(old_page)
            emit(f"  MOVE infrastructure: {old_path} -> {new_path}")
    for source_path in (*plan.new_sources, *plan.changed_sources):
        prior_record = plan.prior_sources.get(source_path)
        old_page = (
            _infrastructure_page_path(options.wiki_dir, prior_record)
            if prior_record is not None
            else None
        )
        new_page = _write_current_infrastructure_page(
            options,
            plan,
            result,
            source_path,
            module_page_map=page_maps.module_page_map,
            unsupported_sources=unsupported_sources,
            semantic_source=old_page,
        )
        if old_page is not None and old_page != new_page and old_page.is_file():
            unlink_maintenance_page(old_page)
            emit(f"  RENAME infrastructure page mapping: {source_path}")
    for source_path in plan.removed_sources:
        record = plan.prior_sources[source_path]
        path = _infrastructure_page_path(options.wiki_dir, record)
        existing = read_md(path) if path.is_file() else None
        tombstone = _merge_infrastructure_notes(
            existing if options.preserve_semantic else None,
            infrastructure_tombstone_markdown(source_path, record),
        )
        state = _write_md_if_changed(path, tombstone)
        _record_infrastructure_write(result, state, label=f"{source_path} (removed)")
        result.deprecated += 1
    raw_tombstones = plan.next_state.get("tombstones")
    tombstones = raw_tombstones if isinstance(raw_tombstones, Mapping) else {}
    for source_path in plan.repair_tombstones:
        record = tombstones[source_path]
        path = _infrastructure_page_path(options.wiki_dir, record)
        existing = read_md(path) if path.is_file() else None
        tombstone = _merge_infrastructure_notes(
            existing if options.preserve_semantic else None,
            infrastructure_tombstone_markdown(source_path, record),
        )
        state = _write_md_if_changed(path, tombstone)
        _record_infrastructure_write(result, state, label=f"{source_path} (removed)")
    for source_path in plan.cleanup_moved_pages:
        record = tombstones[source_path]
        path = _infrastructure_page_path(options.wiki_dir, record)
        if path.is_file():
            unlink_maintenance_page(path)
            emit(f"  REMOVE moved infrastructure page: {source_path}")


def _apply_prepared_sync(
    options: _SyncRunOptions, prepared: _PreparedSyncRun
) -> SyncResult:
    if prepared.repair_only and not _selection_pruning_has_changes(prepared):
        return SyncResult()
    if prepared.seed_manifest and not options.initialize_surfaces:
        return SyncResult()
    if prepared.repair_only:
        result = SyncResult()
        _apply_source_selection_prune(
            options.wiki_dir,
            prepared.source_selection_prune,
            prepared.page_maps,
            result,
        )
        _apply_deselected_infrastructure_pages(
            options,
            prepared.infrastructure_plan,
            result,
        )
        return result
    if (
        prepared.application_diff.has_changes or prepared.runtime_provenance_changed
    ) and not options.initialize_surfaces:
        return _apply_sync_changes(
            options,
            prepared.manifest,
            prepared.inventory,
            prepared.application_diff,
            prepared.page_maps,
            prepared.surface_plan,
            prepared.graph_observations,
            prepared.infrastructure_plan,
            prepared.source_snapshot,
            prepared.source_selection_prune,
            transition_execution=prepared.transition_execution,
            refresh_unchanged_sections=(prepared.diff.has_changes or prepared.runtime_provenance_changed),
        )
    if prepared.runtime_basis_refresh:
        application_options = replace(options, initialize_surfaces=frozenset())
        return _apply_sync_changes(
            application_options,
            prepared.manifest,
            prepared.inventory,
            prepared.application_diff,
            prepared.page_maps,
            prepared.surface_plan,
            prepared.graph_observations,
            prepared.infrastructure_plan,
            prepared.source_snapshot,
            prepared.source_selection_prune,
            apply_infrastructure=False,
            transition_execution=prepared.transition_execution,
        )
    result = SyncResult()
    _apply_source_selection_prune(
        options.wiki_dir,
        prepared.source_selection_prune,
        prepared.page_maps,
        result,
    )
    if options.initialize_surfaces:
        _apply_deselected_infrastructure_pages(
            options,
            prepared.infrastructure_plan,
            result,
        )
    else:
        _apply_infrastructure_plan(
            options,
            prepared.infrastructure_plan,
            result,
            page_maps=prepared.page_maps,
            source_snapshot=prepared.source_snapshot,
        )
    _apply_surface_page_changes(
        options,
        prepared.inventory,
        prepared.page_maps,
        prepared.surface_plan,
        graph_observations=prepared.graph_observations,
        source_snapshot=prepared.source_snapshot,
        result=result,
    )
    if options.initialize_surfaces:
        index_state = _rebuild_surface_only_index(
            options.wiki_dir,
            prepared.manifest,
            preserve_semantic=options.preserve_semantic,
            workflow_entries=_list_existing_workflow_pages(
                options.wiki_dir / PageKind.WORKFLOWS.value
            ),
            flow_entries=_initialization_flow_entries(
                options,
                prepared.graph_observations,
                prepared.surface_plan,
            ),
            infra_entries=_initialization_infrastructure_index_entries(
                options.wiki_dir,
                prepared.infrastructure_plan,
            ),
            log_present=True,
        )
    else:
        index_state = _rebuild_index(
            options.wiki_dir,
            prepared.inventory,
            options.src_dir,
            entity_page_cache=prepared.page_maps.entity_page_cache,
            entity_occurrence_page_cache=(
                prepared.page_maps.entity_occurrence_page_cache
            ),
            module_page_map=prepared.page_maps.module_page_map,
            preserve_semantic=options.preserve_semantic,
            workflow_entries=_sync_workflow_index_entries(
                options.wiki_dir,
                prepared.inventory,
            ),
            flow_entries=_sync_flow_index_entries(
                options.wiki_dir,
                prepared.graph_observations,
            ),
            infra_entries=_sync_infrastructure_index_entries(
                options.wiki_dir,
                prepared.infrastructure_plan,
            ),
            retired_entity_pages=list(read_entity_retirement_state(prepared.surface_plan.generation_inputs)),
            previous_history=historical.read_records(prepared.manifest.generation_inputs),
            file_history=historical.read_records(prepared.surface_plan.generation_inputs),
        )
    _record_page_write_state(result, index_state)
    return result


def _rebuild_module_hashes(options, prepared):
    """Re-establish renderer evidence from live sources during an explicit knowledge rebuild."""
    maps = prepared.page_maps
    deps = (build_module_dependency_maps(prepared.graph_observations.dependency_analysis or {})
            if _has_existing_module_dependency_sections(options.wiki_dir) else None)
    hashes = {}
    for source, data in prepared.inventory.items():
        entity_pages = _file_entity_page_map(source, data, maps.entity_page_cache, maps.entity_occurrence_page_cache)
        generated = _render_sync_module(
            source, data, entity_pages, maps.module_page_map, maps.entity_occurrence_page_cache,
            deps, options.src_dir, prepared.source_snapshot.source_selection_policy is not None, options.include_plugins,
        )
        hashes[f"modules/{maps.module_page_map[source]}.md"] = module_retirement.rendered_hash(generated)
    return hashes


def _finalize_prepared_sync(
    options: _SyncRunOptions,
    prepared: _PreparedSyncRun,
    result: SyncResult,
    *,
    target_wiki_dir: Path | None = None,
    dry_run: bool = False,
) -> KnowledgeCommitResult:
    target = target_wiki_dir or options.wiki_dir
    source_deferred_initialization = bool(
        options.initialize_surfaces and not prepared.runtime_basis_refresh
    )
    page_source_overrides = None
    retained_surface_source_overrides: dict[str, str] = {}
    if source_deferred_initialization and not prepared.repair_only:
        retained_surface_source_overrides = _retained_initialization_source_overrides(
            options,
            prepared.surface_plan,
        )
        page_source_overrides = {
            page_path: mapping.source_path
            for page_path, mapping in prepared.manifest.page_source_mappings.items()
        }
        page_source_overrides.update(retained_surface_source_overrides)
    surface_entry_points = prepared.graph_observations.surface_flow_entries
    if source_deferred_initialization:
        surface_entry_points = _initialization_flow_entries(
            options,
            prepared.graph_observations,
            prepared.surface_plan,
        )

    def evaluate_surface():
        return evaluate_surface_index(
            options.wiki_dir,
            prepared.inventory,
            src_dir=options.src_dir,
            entity_page_cache=prepared.page_maps.entity_page_cache,
            entity_occurrence_page_cache=(prepared.page_maps.entity_occurrence_page_cache),
            module_page_map=prepared.page_maps.module_page_map,
            entry_points=surface_entry_points,
            workflow_entries=_sync_workflow_index_entries(
                options.wiki_dir,
                prepared.inventory,
            )
            if not source_deferred_initialization
            else _list_existing_workflow_pages(options.wiki_dir / PageKind.WORKFLOWS.value),
            page_source_overrides=page_source_overrides,
        )

    candidates = prepared.diff.module_retirements
    retired_sources = set()
    if candidates:
        removed = module_retirement.retire(
            options.wiki_dir, candidates, prepared.source_snapshot, evaluate_surface(), target
        )
        result.retired_module_paths = sorted(removed)
        retired_sources = {candidates[path][0] for path in removed}
        result.deprecated += len(removed)
        for path in sorted(candidates.keys() - removed):
            page = options.wiki_dir / path
            _deprecate_existing_page(page, result, "module", page.stem)
    applies_source_changes = prepared.application_diff.has_changes and not options.initialize_surfaces
    if (not prepared.repair_only and (not prepared.seed_manifest or options.initialize_surfaces)
            and (applies_source_changes or prepared.runtime_basis_refresh or _applied_sync_has_changes(options, prepared, result))):
        _append_log(
            options.wiki_dir,
            options.src_dir,
            prepared.diff,
            result,
            log_date=options.log_date,
            source_snapshot=prepared.source_snapshot,
            generation_inputs=prepared.surface_plan.generation_inputs,
            plugin_lock_path=prepared.inventory_result.plugin_lock_path,
            plugin_lock_hash=prepared.inventory_result.plugin_lock_hash,
            surface_plan=prepared.surface_plan,
            infrastructure_plan=prepared.infrastructure_plan,
            source_selection_prune=prepared.source_selection_prune,
            source_changes_applied=not source_deferred_initialization,
            infrastructure_changes_applied=not bool(options.initialize_surfaces),
        )
    surface = evaluate_surface()
    if options.rebuild_knowledge and not (prepared.seed_manifest or prepared.repair_only or options.initialize_surfaces):
        result.rendered_module_hashes.update(_rebuild_module_hashes(options, prepared))
    next_manifest = None
    if source_deferred_initialization and not prepared.repair_only:
        next_manifest = prepared.manifest.with_generation_state(
            surfaces=prepared.surface_plan.surfaces,
            generation_inputs=prepared.surface_plan.generation_inputs,
        )
    reuse_basis = _sync_reuse_input_basis(
        options,
        prepared.manifest,
        prepared.inventory_result,
        prepared.source_snapshot,
        prepared.surface_plan,
        prepared.repository_evidence,
        prepared.reuse_observations_hash,
    )
    analysis_payload = sync_analysis_cache.build_payload(options, prepared, surface)
    prior = prepared.committed_state.artifacts if prepared.committed_state is not None else None
    maintenance_migration = bool(options.rebuild_knowledge and prepared.manifest.maintenance_state is not None)
    if (prior is not None and sync_analysis_cache.EXTENSION not in prior.knowledge.extensions
            and not maintenance_migration
            and reuse_basis is not None
            and reuse_basis["source_snapshot_hash"] == prior.knowledge.bundle.snapshot.source_snapshot_hash
            and reuse_basis["markdown_snapshot_hash"] == prior.knowledge.bundle.snapshot.markdown_snapshot_hash):
        if analysis_payload is not None:
            sync_analysis_cache.report_capture(options, "skipped", "unchanged-snapshot")
        analysis_payload = None  # Never change an established no-op just to seed a cache.

    def check_plan(plan, governance):
        if prepared.repair_boundary is not None:
            prepared.repair_boundary.validate_plan(plan)
        if dry_run:
            from llm_wiki_engine.sync_recovery import check_sync_capacity

            ledger = {GOVERNANCE_FILENAME: governance.to_bytes()} if governance is not None else {}
            state, session, _ = check_sync_capacity(target, options.wiki_dir, plan, ledger)
            _preflight_delivery(target, options.delivery, proposal=(state, session))

    def check_publication():
        if retired_sources:
            module_retirement.confirm_absence(prepared.source_snapshot, retired_sources)
        if prepared.repair_boundary is not None:
            prepared.repair_boundary.assert_analysis_current()

    artifact_result = finalize_runtime_knowledge(
        RuntimeKnowledgeInputs(
            target_wiki_dir=target,
            knowledge_format=options.knowledge_format,
            _plan_check=check_plan,
            planned_record_ids=prepared.planned_record_ids,
            _publication_check=check_publication,
            maintenance_page_transitions=prepared.page_transitions,
            inventory=prepared.inventory,
            surface=surface,
            source_snapshot=prepared.source_snapshot,
            module_page_map=prepared.page_maps.module_page_map,
            entity_occurrence_page_map=(
                prepared.page_maps.entity_occurrence_page_cache
            ),
            repository_evidence=prepared.repository_evidence,
            inventory_complete=True,
            previous_manifest=prepared.manifest,
            committed_state=prepared.committed_state,
            reuse_input_basis=reuse_basis,
            allow_maintenance_reuse_migration=maintenance_migration,
            sync_analysis_commitment=sync_analysis_cache.commitment(analysis_payload),
            reuse_typed_graph=prepared.analysis_reused and not options.rebuild_knowledge,
            next_manifest=next_manifest,
            manifest_surfaces=prepared.surface_plan.surfaces,
            manifest_generation_inputs=prepared.surface_plan.generation_inputs,
            unknown_evidence_reason=(
                MANIFEST_REPAIR_UNAVAILABLE
                if prepared.repair_only
                else MANIFEST_STATE_UNAVAILABLE
                if prepared.seed_manifest
                else EVIDENCE_NOT_RECORDED
            ),
            force_unknown_evidence=(prepared.seed_manifest or prepared.repair_only),
            # Scoped repairs may update the selected evidence, but cannot enroll
            # pages for future retirement. Keep the existing renderer commitments.
            rendered_module_hashes={} if prepared.repair_boundary is not None else result.rendered_module_hashes,
            regenerated_evidence_page_paths=frozenset(
                result.regenerated_evidence_page_paths
            ),
            analysis_components=prepared.inventory_result.analysis_components,
            implementation_observations=prepared.inventory_result.implementation_observations,
            extractor_registry=prepared.inventory_result.extractor_registry,
            plugin_extractor_components=(prepared.inventory_result.plugin_components),
            plugin_components=(prepared.inventory_result.producer_plugin_components),
            plugin_lock_path=prepared.inventory_result.plugin_lock_path,
            plugin_lock_hash=prepared.inventory_result.plugin_lock_hash,
            generation_options=runtime_generation_options(
                surfaces=prepared.surface_plan.surfaces,
                generation_inputs=prepared.surface_plan.generation_inputs,
                include_tests=options.include_tests,
                preserve_semantic=options.preserve_semantic,
            ),
            generation_option_defaults=RUNTIME_GENERATION_OPTION_DEFAULTS,
            generation_option_allowlist=tuple(RUNTIME_GENERATION_OPTION_DEFAULTS),
            call_edges=prepared.graph_observations.call_observations,
            dependency_observations=(
                prepared.graph_observations.dependency_observations
            ),
            entrypoint_observations=(
                prepared.graph_observations.entrypoint_observations
            ),
            flows=prepared.graph_observations.flows,
            data_flows=prepared.graph_observations.data_flows,
            external_dependencies=(prepared.graph_observations.external_dependencies),
            graph_analyzer_limitations=(
                prepared.graph_observations.analyzer_limitations
            ),
            governance_moves=_governance_moves_for_sync(
                prepared.diff,
                prepared.manifest,
                entity_page_cache=prepared.page_maps.entity_page_cache,
                page_transitions=prepared.page_transitions,
                ledger=load_governance(target).ledger,
            )
            if prepared.page_transitions is not None and (target / GOVERNANCE_FILENAME).is_file()
            else {},
        ),
        dry_run=dry_run,
    )
    _print_sync_artifact_actions(artifact_result)
    if maintenance_migration:
        enabled = knowledge_reuse.REUSE_INPUT_KEY in artifact_result.committed_manifest.generation_inputs
        emit("Maintenance reuse migration: " + ("prepared" if dry_run and enabled else "completed" if enabled else "skipped (inputs not qualified)"))
    if dry_run:
        if analysis_payload is not None:
            sync_analysis_cache.report_capture(options, "skipped", "dry-run")
        return artifact_result

    if analysis_payload is not None:
        sync_analysis_cache.save(options, analysis_payload)
    if prepared.repair_only:
        invalid_hashes = len(_invalid_manifest_hash_paths(prepared.manifest))
        emit(
            "Sync manifest repaired: "
            f"{invalid_hashes} source entr"
            f"{'y has' if invalid_hashes == 1 else 'ies have'} invalid or missing hashes."
        )
        if _selection_pruning_has_changes(prepared):
            _print_selection_prune_summary(prepared)
            emit(
                "Only boundary-excluded or retired generated pages were removed; "
                "run `llm-wiki sync` again to apply other source changes."
            )
        else:
            emit(
                "Wiki pages were not modified. Run `llm-wiki sync` again to "
                "apply source changes."
            )
    elif prepared.seed_manifest:
        emit(
            "No sync manifest found — seeding from current source state.\n"
            "Existing wiki pages were not modified.\n"
            "Future `llm-wiki sync` runs will update incrementally."
        )
        emit(f"Manifest written to {target / MANIFEST_FILENAME}")
        if artifact_result.committed_manifest.tombstones:
            emit(
                "Retained stale pages with unknown provenance: "
                f"{len(artifact_result.committed_manifest.tombstones)}."
            )
        if options.initialize_surfaces:
            _print_surface_summary(prepared.surface_plan)
    elif options.initialize_surfaces:
        _print_surface_summary(prepared.surface_plan)
        _print_selection_prune_summary(prepared)
        deferred = len(_affected_source_files(prepared.diff))
        if deferred:
            emit(f"Deferred source changes: {deferred} file(s).")
        deferred_infrastructure = max(
            0,
            prepared.infrastructure_plan.affected_count
            - len(prepared.infrastructure_plan.deselected_records),
        )
        if deferred_infrastructure:
            emit(
                f"Deferred infrastructure changes: {deferred_infrastructure} source(s)."
            )
        if prepared.runtime_basis_refresh:
            emit(
                "Runtime-dependent wiki refresh: "
                f"{result.created} created, {result.updated} updated, "
                f"{result.metadata_only} metadata-only, "
                f"{result.deprecated} retired."
            )
        elif not _applied_sync_has_changes(options, prepared, result):
            emit("Requested optional surfaces are up to date.")
    else:
        if _applied_sync_has_changes(options, prepared, result):
            _print_sync_summary(
                result,
                prepared.diff,
                prepared.infrastructure_plan,
            )
            _print_selection_prune_summary(prepared)
        else:
            emit("Wiki is up to date.")
    _print_cache_stats(
        prepared.inventory_result.cache_stats,
        enabled=options.cache_stats_enabled,
    )
    return artifact_result


def _print_selection_prune_summary(prepared: _PreparedSyncRun) -> None:
    if not _selection_pruning_has_changes(prepared):
        return
    selection_changed = bool(
        prepared.source_selection_prune.deselected_source_paths
        or prepared.source_selection_prune.deselected_page_paths
        or prepared.infrastructure_plan.deselected_records
    )
    if selection_changed:
        emit(
            "Source selection pruning: "
            f"{len(prepared.source_selection_prune.deselected_source_paths)} "
            "source(s), "
            f"{len(prepared.source_selection_prune.deselected_page_paths)} "
            "concept page(s), "
            f"{len(prepared.infrastructure_plan.deselected_records)} "
            "infrastructure record(s)."
        )
    retired = len(prepared.source_selection_prune.deselected_surface_page_paths)
    if retired:
        emit(f"Generated surface retirement: {retired} generated surface page(s).")


def _print_sync_artifact_actions(result: KnowledgeCommitResult) -> None:
    prefix = "DRY-RUN: " if result.dry_run else ""
    if result.storage_format != "v1":
        changed = sum(artifact.needs_write for artifact in result.storage_objects)
        emit(f"{prefix}Knowledge storage: {result.storage_format} ({changed} changed objects, {len(result.storage_objects)} referenced)", flush=True)
    labels = (
        ("Surface index", result.surface_index),
        ("Knowledge index", result.knowledge_index),
        ("Manifest", result.manifest),
    )
    for label, artifact in labels:
        if artifact.state is ArtifactWriteState.UNCHANGED:
            action = "unchanged"
        else:
            action = artifact.state.value
        emit(f"{prefix}{label}: {action} ({artifact.relative_path})", flush=True)


def _run_sync_dry_run(
    options: _SyncRunOptions,
    prepared: _PreparedSyncRun,
) -> None:
    with deferred_stdout():
        result = _simulate_sync_dry_run(options, prepared)
    if options.dry_run:
        _record_outcome("synced", result)


def _simulate_sync_dry_run(
    options: _SyncRunOptions, prepared: _PreparedSyncRun, *,
    capture_projection: Callable[[SyncProjection], None] | None = None,
    visit_staged: Callable[[Path], None] | None = None,
    capture_artifacts: Callable[[KnowledgeCommitResult], None] | None = None,
    scratch_parent: Path | None = None,
) -> SyncResult:
    """Optionally expose source expectations and actual pages from a successful preview."""
    unsafe_symlink = _unsafe_dry_run_symlink(options.wiki_dir)
    if unsafe_symlink is not None:
        emit(
            "Error: sync dry-run cannot safely stage a wiki containing an "
            f"external or broken symbolic link: {unsafe_symlink}.",
            stream="stderr",
        )
        raise SyncAborted(2)
    requires_force = _print_dry_run_plan(options, prepared)
    live_root = options.wiki_dir.absolute()

    def ignore_runtime_locks(directory, names):
        # Process coordination stays with the live owner; staged writes use
        # their own locks. Same-name authored files below the root stay data.
        if Path(directory).absolute() != live_root:
            return ()
        return {GOVERNANCE_LOCK_FILENAME, STORAGE_LOCK_FILENAME}.intersection(names)

    from llm_wiki_engine.sync_recovery import check_staging_space

    with tempfile.TemporaryDirectory(prefix="llm-wiki-sync-preview-", dir=scratch_parent) as temp_dir:
        check_staging_space(options.wiki_dir, Path(temp_dir))
        staged_wiki = Path(temp_dir) / "wiki"
        if options.wiki_dir.exists():
            shutil.copytree(
                options.wiki_dir,
                staged_wiki,
                symlinks=True,
                ignore=ignore_runtime_locks,
            )
        else:
            staged_wiki.mkdir(parents=True)
        staged_options = replace(
            options,
            wiki_dir=staged_wiki,
            dry_run=False,
        )
        try:
            with _staged_write_basis(staged_wiki, adopted=prepared.manifest.maintenance_state is not None):
                result = _execute_prepared_sync(
                    staged_options, prepared,
                    target_wiki_dir=options.wiki_dir,
                    dry_run=True,
                    capture_artifacts=capture_artifacts,
                )
            if prepared.repair_boundary is not None:
                prepared.repair_boundary.validate_markdown(staged_wiki)
            if visit_staged is not None:
                visit_staged(staged_wiki)
            if capture_projection is not None:
                from .drift_projection import SyncProjection, project_inventory, staged_source_pages

                policy = _surface_policy(prepared.surface_plan.surfaces, "dependencies")
                expected = project_inventory(
                    prepared.inventory, prepared.source_snapshot, scope="preview",
                    dependencies_enabled=bool(policy and policy.get("enabled")),
                )
                capture_projection(SyncProjection(
                    expected, staged_source_pages(staged_wiki),
                    frozenset(result.regenerated_evidence_page_paths), frozenset(result.retired_module_paths),
                ))
        except MarkdownEncodingError as exc:
            raise _live_page_error(exc, staged_wiki, options.wiki_dir) from None
    if requires_force and not options.writer_refused:
        emit(
            "\nPreview completed. After reviewing the page and artifact actions, "
            "explicitly authorize the update by repeating the same invocation "
            "with --force instead of --dry-run."
        )
        emit(
            "--force replans current inputs; this preview is not an approval token. "
            "If source, helper, selection, provider or wiki inputs change, preview "
            "and review again. Ownership, validation and recovery checks still apply."
        )
    _print_cache_stats(
        prepared.inventory_result.cache_stats,
        enabled=options.cache_stats_enabled,
    )
    return result


def _live_page_error(exc: MarkdownEncodingError, staged_wiki: Path, live_wiki: Path) -> MarkdownEncodingError:
    """Name the user's page, not its copy in the discarded preview directory."""
    if exc.page is None:
        return exc
    page = Path(exc.page)
    for root in (staged_wiki, staged_wiki.resolve()):
        try:
            relative = page.relative_to(root)
        except ValueError:
            continue
        return MarkdownEncodingError(str(live_wiki / relative), exc)
    return exc


@contextmanager
def _staged_write_basis(staged_wiki: Path, *, adopted: bool):
    """Give a dry run's staged copy the write basis a writing sync would have.

    With maintenance adopted, a writing sync captures the whole wiki before
    any write and plans knowledge against those preimages and the bytes it
    writes. The staged copy gets the same basis, without recovery data since
    the copy is discarded, so a dry run plans exactly as the sync would.
    """
    if not adopted:
        yield None
        return
    from llm_wiki_engine.knowledge_storage_io import _absolute_path
    from llm_wiki_engine.maintenance_protocol import WikiWriteBasis, captured_wiki_files
    from llm_wiki_engine.wiki_write_basis import ACTIVE_WRITE_BASIS

    root = _absolute_path(staged_wiki)
    with captured_wiki_files(root) as files:
        basis = WikiWriteBasis(root, files.fork())
        token = ACTIVE_WRITE_BASIS.set(basis)
        try:
            yield basis
        finally:
            basis._close_storage_staging()
            ACTIVE_WRITE_BASIS.reset(token)


def _unsafe_dry_run_symlink(wiki_dir: Path) -> str | None:
    """Return the first symlink that would escape an isolated preview tree."""

    if not wiki_dir.exists():
        return None
    resolved_root = wiki_dir.resolve()
    for directory, directory_names, filenames in os.walk(
        wiki_dir,
        followlinks=False,
    ):
        directory_names.sort()
        filenames.sort()
        parent = Path(directory)
        for name in (*directory_names, *filenames):
            candidate = parent / name
            if not candidate.is_symlink():
                continue
            relative_path = candidate.relative_to(wiki_dir).as_posix()
            try:
                raw_target = Path(os.readlink(candidate))
                if raw_target.is_absolute():
                    return relative_path
                resolved_target = candidate.resolve(strict=True)
                if not resolved_target.is_relative_to(resolved_root):
                    return relative_path
            except (OSError, RuntimeError):
                return relative_path
    return None


def _enforce_sync_write_safety(
    options: _SyncRunOptions,
    prepared: _PreparedSyncRun,
) -> None:
    """Require write authorization before a prepared sync can mutate the wiki."""

    guards = prepared.guard_plan
    assert guards is not None
    if options.force:
        return
    if prepared.diff.module_retirements:
        # A disposable preview may contain exact preimages for a deletion. A
        # live run must have independently selected the manual removal path.
        raise SourceRetirementError("Module retirement requires a fresh, explicitly authorized sync.")
    protected = prepared.surface_plan.protected_retirement_paths
    if protected:
        displayed = ", ".join(protected[:5])
        if len(protected) > 5:
            displayed += f", and {len(protected) - 5} more"
        emit(
            "Error: refusing to remove stale generated page(s) with human-authored "
            f"Behavior: {displayed}. Archive or remove the pages explicitly, "
            "or re-run with `llm-wiki sync --force` to authorize removal.\n"
            + _sync_preview_hint(options),
            stream="stderr",
        )
        raise _GuardRefusal(2)
    _exit_if_large_unforced_diff(
        options,
        prepared.application_diff,
        prepared.manifest,
        prepared.inventory_result,
        prepared.infrastructure_plan,
        include_infrastructure=not bool(options.initialize_surfaces),
        source_diff=prepared.diff,
        generator_refresh_required=prepared.generator_refresh_required,
        prior_generator_version=prepared.prior_generator_version,
        evidence_refresh_sources=prepared.evidence_refresh_sources,
        source_selection_prune=prepared.source_selection_prune,
        checks=guards.checks,
    )
    message = _size_message(
        (check for check in guards.checks if check.dimension == "surfaces"),
        created=prepared.surface_plan.created_pages,
        removed=len(prepared.source_selection_prune.deselected_surface_page_paths),
    )
    if message:
        emit(f"Error: {message}", stream="stderr")
        emit(_sync_preview_hint(options), stream="stderr")
        raise _GuardRefusal(1)


def _execute_prepared_sync(options, prepared, *, target_wiki_dir=None, dry_run=False, capture_artifacts=None) -> SyncResult:
    if dry_run and target_wiki_dir is None:
        raise ValueError("A staged preview requires its original wiki directory")
    if options.layout is not None and prepared.page_transitions is not None:
        # Say everything about the pages of merged branches with the names that they get now.
        moves = {move.source_path: move.final_path for move in prepared.page_transitions.staged_moves}
        names = {**moves, **{item.old_path: item.final_path for item in prepared.page_transitions.transitions if item.old_path is not None},
                 **dict(prepared.surface_plan.workflow_moves)}
        options.layout.dropped = [replace(row, path=names.get(row.path, row.path)) for row in options.layout.dropped]
        for path, reason in options.layout.kept:
            emit(f"  KEEP {moves.get(path, path)}: {reason}. This version stays as a former page.")
    file_history = historical.read_records(prepared.surface_plan.generation_inputs)
    historical_plan.confirm_absence(prepared.source_snapshot, {row["owner"]["source_path"] for row in file_history.values()})
    boundary = (
        PageTransitionExecution(options.wiki_dir, prepared.page_transitions, preview=dry_run)
        if prepared.page_transitions is not None else nullcontext(None)
    )
    previous_history = historical.read_records(prepared.manifest.generation_inputs)
    historical_plan.check_prior_pages(target_wiki_dir or options.wiki_dir, previous_history, file_history)
    historical_pages = previous_history.keys() | file_history.keys()
    if historical_pages:
        historical_pages.add("index.md")
    guarded_pages = historical_pages | prepared.diff.module_retirements.keys()
    # The staged write basis supplies the prior pages' bytes; this guard checks
    # their live originals, and the retained historical pages, so a concurrent
    # edit invalidates the preview.
    prior_pages = (
        preview_maintenance_preimages(target_wiki_dir, options.wiki_dir, prepared.page_transitions,
                                      maintenance_state=prepared.manifest.maintenance_state,
                                      guarded_pages=frozenset(guarded_pages))
        if dry_run and target_wiki_dir is not None and prepared.page_transitions is not None
        and (prepared.manifest.maintenance_state is not None or guarded_pages) else nullcontext(None)
    )
    from llm_wiki_engine.sync_recovery import preflight_sync_pages

    # Charge each new page write, including intermediate images, against the
    # live baseline. The observer never persists recovery data for a preview.
    journal = (
        preflight_sync_pages(target_wiki_dir, options.wiki_dir, prepared.source_snapshot, prepared.manifest)
        if dry_run and target_wiki_dir is not None else nullcontext()
    )
    with journal, prior_pages, boundary as execution:
        active = replace(prepared, transition_execution=execution)
        result = _apply_prepared_sync(options, active)
        artifacts = _finalize_prepared_sync(
            options, active, result, target_wiki_dir=target_wiki_dir, dry_run=dry_run
        )
        if dry_run and capture_artifacts is not None:
            capture_artifacts(artifacts)
    historical_plan.confirm_absence(prepared.source_snapshot, {row["owner"]["source_path"] for row in file_history.values()})
    if not dry_run:
        _record_outcome("synced", result)
    return result


def _preflight_delivery(target: Path, delivery: GitDelivery | None, *, proposal=None) -> None:
    """Check proposed bytes, or the committed snapshot on an explicit no-op handoff."""
    from llm_wiki_engine.knowledge_storage import KnowledgeStorageError
    from llm_wiki_engine.knowledge_storage_lifecycle import _committed_inputs
    from .wiki_git_delivery import check_proposed_delivery

    if proposal is None and delivery is None:
        return
    try:
        if proposal is None:
            state, session, _ = _committed_inputs(target)
        else:
            state, session = proposal
        for warning in check_proposed_delivery(target, state, session, delivery=delivery):
            emit(f"Warning: {warning}", stream="stderr")
    except KnowledgeStorageError as exc:
        emit(f"Error: {exc}", stream="stderr")
        raise SyncAborted(2) from exc


def _preflight_on_staged_copy(options: _SyncRunOptions, prepared: _PreparedSyncRun) -> None:
    """Run the dry run exactly as a standalone one would, before any live write.

    The live wiki's write basis describes the live pages; the staged copy is
    planned without it, as ``sync --dry-run`` plans.
    """
    from llm_wiki_engine.wiki_write_basis import ACTIVE_WRITE_BASIS

    token = ACTIVE_WRITE_BASIS.set(None)
    try:
        with discarding_stdout():
            _run_sync_dry_run(options, prepared)
    finally:
        ACTIVE_WRITE_BASIS.reset(token)


def _run_prepared_sync(options: _SyncRunOptions, prepared: _PreparedSyncRun) -> None:
    from llm_wiki_engine.sync_recovery import capture_new_sync_pages, SyncRecoveryError

    try:
        guards = _record_guard_plan(options, _sync_guard_plan(options, prepared))
        prepared = replace(prepared, guard_plan=guards)
        if prepared.repair_boundary is not None:
            emit(f"Scoped evidence repair: {len(options.repair_paths)} selected source(s); "
                  f"full analysis used {len(prepared.inventory)} inventory file(s). "
                  "Global projections, cache metadata and recovery preimages remain in scope.")
            outside = sum(not baseline.is_known for page, baseline in prepared.manifest.evidence_baselines.items()
                          if page not in prepared.repair_boundary.pages)
            emit(f"Unselected unavailable source evidence: {outside} page(s) retained. "
                  "Repeat strict validation afterward; scoped success does not certify the whole wiki.")
            if not prepared.evidence_refresh_sources:
                prepared.repair_boundary.assert_current()
                _preflight_delivery(options.wiki_dir, options.delivery)
                emit("Requested sources have no captured invalid evidence to refresh; no scoped publication performed.")
                return
        if options.dry_run:
            _run_sync_dry_run(options, prepared)
            return
        _enforce_sync_write_safety(options, prepared)
        if prepared.repair_boundary is not None:
            emit("Preflighting global reconciliation on an isolated wiki copy.")
            prepared.repair_boundary.assert_current()
        elif prepared.manifest.maintenance_state is not None:
            emit("Preflighting the sync on an isolated wiki copy.")
        # Every writer can create pages and publish a new storage generation.
        # Check the whole proposal before the first live edit, including when
        # a caller has explicitly accepted a large change.
        _preflight_on_staged_copy(options, prepared)
        if prepared.repair_boundary is not None:
            prepared.repair_boundary.assert_current()
        from llm_wiki_engine.wiki_write_basis import ACTIVE_WRITE_BASIS
        basis = ACTIVE_WRITE_BASIS.get()
        if basis is not None:
            basis.assert_current()
        with capture_new_sync_pages(options.wiki_dir, prepared.source_snapshot, prepared.manifest):
            _execute_prepared_sync(options, prepared)
    except (GeneratedSurfacePruneError, SyncOwnershipError, SourceRetirementError, sync_analysis_cache.SyncAnalysisMutationError, SyncRecoveryError, ScopedRepairError, MarkdownEncodingError) as exc:
        emit(f"Error: {exc}", stream="stderr")
        raise SyncAborted(2) from exc


def run(args) -> None:
    """CLI entry point: sync from argparse options, exiting like the command."""
    if uses_sync_check_options(args):
        from .drift_check import run_check_cli
        run_check_cli(args)
        return
    run_request(sync_request_from_args(args))


def _failed_guard_plan(plan: SyncGuardPlan | None, exc: BaseException) -> SyncGuardPlan:
    """Keep earlier observations on failure. Never infer a clean plan from a stop."""
    from llm_wiki_engine.knowledge_artifacts import KnowledgeArtifactError
    from llm_wiki_engine.knowledge_storage import KnowledgeStorageError
    from llm_wiki_engine.maintenance_protocol import MaintenanceProtocolError
    from llm_wiki_engine.sync_recovery import SyncRecoveryError

    if isinstance(exc, _GuardRefusal) and plan is not None:
        return plan
    plan = plan or SyncGuardPlan(())
    if isinstance(exc, SyncAborted) and exc.__cause__ is not None:
        exc = exc.__cause__
    if isinstance(exc, SourceSelectionError):
        return plan.failed("policy", "invalid-selection", "effective-policy", "restore-policy")
    if isinstance(exc, MaintenanceProtocolError):
        if exc.reason.startswith("recovery-") or exc.reason in {"wiki-limit", "lock-order"}:
            return plan.failed("storage", exc.reason, "recovery-integrity", "restore-storage")
        if exc.reason.startswith(("owner-", "adoption-")) or exc.reason == "staging-owner":
            return _unverified_owner(plan)
        return plan.failed("invalid", exc.reason, "valid-sync-inputs", "resolve-diagnostics")
    if isinstance(exc, (GovernanceError, SyncOwnershipError, GeneratedSurfacePruneError)):
        return _unverified_owner(plan)
    if isinstance(exc, (KnowledgeArtifactError, KnowledgeStorageError, SyncRecoveryError, OSError)):
        return plan.failed("storage", "storage-failure", "storage-integrity", "restore-storage")
    return plan.failed("invalid", "sync-incomplete", "valid-sync-inputs", "resolve-diagnostics")


def execute_sync(request: SyncRequest, *, delivery: GitDelivery | None = None) -> SyncOutcome:
    """Run one sync without argparse or process exits.

    Progress and diagnostics go to the active host's streams. A stopped sync
    raises :class:`SyncError` (or :class:`SyncRequestError` for rejected
    options) carrying the reported error and the CLI exit status.
    """
    if not isinstance(request, SyncRequest):
        raise TypeError("request must be a SyncRequest")
    recorder = _OutcomeRecorder()
    token = _OUTCOME.set(recorder)
    try:
        with recording_errors() as errors:
            try:
                run_request(request, delivery=delivery)
            except PathValidationError as exc:
                raise SyncRequestError(str(exc), exit_code=1, guard_plan=_failed_guard_plan(recorder.guard_plan, exc)) from exc
            except SyncRequestAborted as exc:
                raise SyncRequestError(errors.error_text() or "invalid sync request", exit_code=_exit_code(exc),
                                       guard_plan=_failed_guard_plan(recorder.guard_plan, exc)) from exc
            except SyncAborted as exc:
                code = _exit_code(exc)
                raise SyncError(errors.error_text() or f"sync stopped with status {code}", exit_code=code,
                                guard_plan=_failed_guard_plan(recorder.guard_plan, exc)) from exc
            except (ValueError, OSError) as exc:
                # Preserve the typed policy/storage failures translated by the public API.
                setattr(exc, "guard_plan", _failed_guard_plan(recorder.guard_plan, exc))
                raise
    finally:
        _OUTCOME.reset(token)
    result = recorder.result
    return SyncOutcome(
        status=recorder.status,
        dry_run=request.dry_run,
        pages={} if result is None else {name: getattr(result, name) for name in SYNC_PAGE_COUNTERS},
        regenerated_evidence_pages=() if result is None else tuple(sorted(result.regenerated_evidence_page_paths)),
        storage_cleanup=recorder.storage_cleanup,
        historical_release=recorder.historical_release,
        guard_plan=recorder.guard_plan,
    )


def _exit_code(exc: SystemExit) -> int:
    return exc.code if isinstance(exc.code, int) else 1


def run_request(request: SyncRequest, *, delivery: GitDelivery | None = None) -> None:
    """Run one sync for a command: output goes to the host, stops raise SyncAborted."""
    if delivery is not None and request.prune_storage:
        # Cleanup removes objects after the sync proposal has been verified.
        # Those removals require a new stage and a separate delivery proof.
        emit("Error: run --prune-storage separately, then stage the resulting wiki before checking Git delivery.",
             stream="stderr")
        raise SyncRequestAborted(2)
    options = _sync_run_options_from_request(request)
    if delivery is not None:
        if options.release_historical_pages:
            emit("Error: historical release has its own write protocol. Check Git delivery in a separate sync.", stream="stderr")
            raise SyncRequestAborted(2)
        options = replace(options, delivery=delivery)
    from llm_wiki_engine.maintenance_protocol import maintenance_write_operation, MaintenanceProtocolError

    prune = request.prune_storage
    recovery = request.storage_recovery_dir
    if recovery is not None:
        if not prune:
            raise ValueError("--storage-recovery-dir requires --prune-storage")
        from llm_wiki_engine.knowledge_storage_lifecycle import _outside_tree
        _outside_tree(Path(recovery), options.wiki_dir)
    if request.verify and options.dry_run:
        emit("Error: --verify checks a written wiki; use it without --dry-run.", stream="stderr")
        raise SyncRequestAborted(2)
    from .wiki_git_delivery import ownership_write_refusal

    refusal = ownership_write_refusal(".")
    if refusal is not None:
        if not options.dry_run:
            emit(f"Error: {refusal}", stream="stderr")
            raise SyncAborted(2) from SyncOwnershipError(refusal)
        # A non-writer may inspect the proposed update. Preserve the refusal
        # even if a later preflight fails before the full plan is available.
        options = replace(options, writer_refused=True)
        _record_guard_plan(options, SyncGuardPlan(()))
        emit("Dry-run only, write blocked by team ownership. Check the team policy and current branch.")
    release = None
    from .wiki_commits import WikiCommits, drop_unneeded_objects

    commits = WikiCommits(options.wiki_dir)
    try:
        wiki, _ = commits.open_conflicts()
        _refuse_open_conflicts(options, commits, [path for path in wiki if not commits.has_no_question(path)])
        layout, restored = _finish_merge(options, commits, wiki)
    except BaseException as exc:
        with suppress(OSError, ValueError):
            commits.undo()
        if not isinstance(exc, (OSError, ValueError)):
            raise
        emit(f"Error: {exc}", stream="stderr")
        raise SyncAborted(2) from exc
    options = replace(options, commits=commits, layout=layout)
    try:
        with maintenance_write_operation(options.wiki_dir, dry_run=options.dry_run) as basis:
            if options.release_historical_pages:
                from .historical_release import run_release
                _record_guard_plan(options, SyncGuardPlan((
                    SyncGuard("pages", "historical-release", "protected", len(options.release_historical_pages),
                              next_action="review-release-digest"),
                ), 0, 0))
                try:
                    release = run_release(options, basis)
                except MaintenanceProtocolError:
                    raise
                except (OSError, ValueError) as exc:
                    emit(f"Error: {exc}. Restore the verified historical files and retry the release preview.", stream="stderr")
                    raise SyncAborted(2) from exc
            else:
                _run_sync_options(options, basis)
    except BaseException as exc:
        # A sync that stops leaves the wiki as it was. If it stops here as well, the next one knows these files.
        with suppress(OSError, ValueError):
            commits.undo()
        if not isinstance(exc, MaintenanceProtocolError):
            raise
        emit(f"Error: {exc}", stream="stderr")
        raise SyncAborted(2) from exc
    if restored:
        drop_unneeded_objects(options.wiki_dir, restored)
    _tell_dropped_texts(commits, layout, options.dry_run)
    if commits.has_missing_commits:
        emit("Warning: Git cannot read all commits of this repository, so this sync has not looked for texts of picked commits. 'git fsck' shows what is missing.",
             stream="stderr")
    if release is not None:
        emit(f"Historical release digest: {release['digest']}")
        emit(f"Historical release {'preview' if options.dry_run else 'applied'} for {len(release['pages'])} page(s).")
        recorder = _OUTCOME.get()
        if recorder is not None:
            recorder.historical_release = release
        _record_outcome("synced")
    if prune and options.dry_run:
        emit("Storage cleanup will validate and prune unreferenced objects after successful sync.")
    elif prune:
        from llm_wiki_engine.knowledge_storage_lifecycle import finalize_knowledge_storage
        cleaned = finalize_knowledge_storage(options.wiki_dir, recovery_dir=recovery)
        recorder = _OUTCOME.get()
        if recorder is not None:
            recorder.storage_cleanup = dict(cleaned)
        emit(f"Storage cleanup removed {len(cleaned['removed'])} objects ({cleaned['bytes']} bytes).")
        if cleaned["recovery_manifest"] is not None:
            emit("Storage recovery manifest " + cleaned["recovery_manifest"])
        elif cleaned.get("recovery_source") == "git-head":
            emit("Removed objects are committed at Git HEAD; no separate recovery copy was written.")
    if request.verify:
        _verify_written_wiki(request, options)


def _refuse_open_conflicts(options: _SyncRunOptions, commits: WikiCommits, wiki: list[str]) -> None:
    """Say what to do first if a merge is not finished. ``wiki`` are pages of the wiki with conflict marks."""
    from .wiki_merge import listed, open_source_conflicts

    if (sources := open_source_conflicts(commits, options.src_dir)) is not None:
        emit(f"Error: {sources}", stream="stderr")
    if wiki:
        command = render_shell_command(["llm-wiki", "team", "resolve-conflicts", "--write", "--src-dir", str(options.src_dir),
                                        "--wiki-dir", display_project_path(options.wiki_dir)], windows=os.name == "nt")
        emit(f"Error: {len(wiki)} file(s) of the wiki still have merge conflicts: {listed(wiki)}. "
             f"Run {command}, decide about the texts that it leaves to you, and sync again.", stream="stderr")
    if sources is not None or wiki:
        raise SyncAborted(2)


def _finish_merge(options: _SyncRunOptions, commits: WikiCommits, conflicts: list[str]) -> tuple[Layout, tuple[str, ...]]:
    """Give the wiki what both sides of a merge have, so that this sync can combine it.

    Return this with the names of files that have come back for the index. A
    page in ``conflicts`` has to get another content. If something fails, the
    caller has to undo what is written.
    """
    from .wiki_commits import last_state_files, lost_state_files
    from .wiki_merge import lay_out, listed

    if commits.merges and (options.initialize_surfaces or options.repair_paths or options.retire_missing_sources
                           or options.retire_missing_pages or options.release_historical_pages):
        emit("Error: two branches have each run a sync, and no sync has combined them since their merge. Run llm-wiki sync without "
             "this option first.", stream="stderr")
        raise SyncAborted(2)
    state = last_state_files(commits)
    if state and not options.dry_run:
        commits.write(state)
    lost, layout = {**state, **lost_state_files(commits)}, lay_out(commits, Path(options.src_dir), options.source_selection)
    _refuse_open_conflicts(options, commits, [
        path for path in conflicts if path.removeprefix(commits.prefix or "") not in layout.contents.keys() | layout.leaving | layout.removed | layout.renamed])
    if not lost and not layout.contents and not layout.removed:
        return layout, ()
    pages = [name for name in layout.contents if name not in layout.aside]
    if options.dry_run:
        emit(f"Error: a merge has mixed up {len(lost)} index file(s) and {len(layout.contents)} other file(s) of the wiki. The next sync puts "
             "them right first, but a preview must not change anything. So there is no preview for this one sync.", stream="stderr")
        raise SyncAborted(2)
    commits.write({**layout.contents, **dict.fromkeys(layout.removed), **{name: data for name, data in lost.items() if name not in state}})
    if lost:
        emit(f"A merge has mixed or removed {len(lost)} file(s) of the index. This sync takes them from Git again.")
    if pages:
        emit(f"A merge has left out or mixed up {len(pages)} file(s). This sync takes them from the commits of both branches: {listed(pages, 10)}.")
    return layout, tuple(lost)


def _tell_dropped_texts(commits: WikiCommits, layout: Layout, is_preview: bool = False) -> None:
    """Say which texts of the branches are not in the wiki, because somebody has chosen others. Nothing else tells about them later."""
    from .merged_surfaces import name_lost_texts

    name_lost_texts(commits, layout, is_preview)
    if not layout.dropped:
        return
    lines = [f"Both branches had texts on {len({row.path for row in layout.dropped})} page(s) that are not there now, such as another version of the same text. "
             "To read them, run"]
    for row in layout.dropped:
        command = render_shell_command(["git", "show", f"{row.commit[:12]}:{commits.prefix}{commits.git_name(row.commit, row.page)}"], windows=os.name == "nt")
        lines.append(f"  {command}  # {row.path}: {', '.join(row.parts)}")
    emit("\n".join(lines), stream="stderr")


def _verify_written_wiki(request: SyncRequest, options: _SyncRunOptions) -> None:
    """Run the strict checks once on the wiki this sync just wrote.

    The checks use the request's own source selection, helpers and inventory
    cache, so the source is not analysed a second time when the cache holds
    the sync's extraction.
    """
    from .lint_service import build_report, render_text

    emit("Verifying the written wiki...")
    report = build_report(
        options.wiki_dir,
        os.fspath(request.source_root),
        strict=True,
        require_fresh=True,
        cache_options=cache_options_for(
            disabled=not request.cache, rebuild=False,
            cache_dir=None if request.cache_dir is None else os.fspath(request.cache_dir),
            stats_enabled=request.cache_stats,
        ),
        parallel_jobs=request.jobs,
        helper_cache_dir=None if request.helper_cache_dir is None else os.fspath(request.helper_cache_dir),
        include_tests=request.include_tests,
        job_request=_job_request(request),
        include_plugins=request.plugins,
        source_selection=request.source_selection,
    )
    emit(render_text(report), end="")
    if not report.passed:
        emit(f"Error: the written wiki failed verification with {report.issue_count} issue(s).", stream="stderr")
        raise SyncAborted(1)
    emit("Verification passed.")


def _run_sync_options(options, write_basis=None) -> None:
    from llm_wiki_engine.knowledge_artifacts import KnowledgeArtifactError

    try:
        try:
            prepared = _prepare_sync_run(options)
        except KnowledgeArtifactError as exc:
            if options.repair_paths:
                raise ScopedRepairError(
                    "Scoped evidence repair requires complete valid committed authority; "
                    "use the existing explicit recovery route before retrying"
                ) from exc
            raise
        if options.repair_paths:
            if not isinstance(prepared, _PreparedSyncRun):
                raise ScopedRepairError("Scoped evidence repair requires a complete owned committed snapshot")
            boundary = prepare_boundary(options, prepared)
            selected = tuple(path for path in prepared.evidence_refresh_sources if path in options.repair_paths)
            application = deepcopy(prepared.diff)
            application.generated_page_repairs = {}
            application.changed_files.extend(selected)
            application.unchanged_files = [p for p in application.unchanged_files if p not in selected]
            maps = prepared.page_maps
            transitions = _plan_source_page_transitions(
                options.wiki_dir, prepared.manifest, prepared.inventory, application,
                maps.module_page_map, maps.entity_occurrence_page_cache,
                source_selection_policy=prepared.source_snapshot.source_selection_policy,
                released_inputs=historical_plan.released_inputs(
                    prepared.manifest, prepared.committed_state.artifacts if prepared.committed_state else None,
                    prepared.source_snapshot,
                ),
                source_content_hashes=prepared.source_snapshot.hashes_for(prepared.inventory),
            )
            if transitions.staged_moves or transitions.retained_page_repairs or any(
                p.action in {"create", "rename"} or p.owner != p.previous_owner for p in transitions.transitions
            ):
                raise ScopedRepairError("Scoped evidence repair cannot create, retire, rename or adopt pages; use ordinary sync --dry-run")
            prepared = replace(prepared, application_diff=application, evidence_refresh_sources=selected,
                               page_transitions=transitions, repair_boundary=boundary)
    except (
        ApiContractError,
        GeneratedSurfacePruneError,
        GovernanceError,
        InfrastructureSyncError,
        SyncOwnershipError,
        SourceRetirementError,
        SyncRuntimeRefreshError,
        sync_analysis_cache.SyncAnalysisMutationError,
        ScopedRepairError,
    ) as exc:
        emit(f"Error: {exc}", stream="stderr")
        raise SyncAborted(2) from exc
    if prepared is None:
        _preflight_delivery(options.wiki_dir, options.delivery)
        return
    if isinstance(prepared, _ReusedSync):
        sync_analysis_cache.report_capture(options, "skipped", "unchanged-knowledge")
        _record_guard_plan(options, prepared.guard_plan)
        _preflight_delivery(options.wiki_dir, options.delivery)
        _record_outcome("up-to-date")
        _print_sync_artifact_actions(prepared.artifacts)
        emit(
            "Dry-run: wiki is up to date." if options.dry_run else "Wiki is up to date."
        )
        _print_cache_stats(prepared.cache_stats, enabled=options.cache_stats_enabled)
        return
    if write_basis is not None:
        write_basis.source_snapshot = prepared.inventory_result.source_snapshot
        write_basis.bind_committed_state(prepared.committed_state)
    _run_prepared_sync(options, prepared)


# ── Index + log helpers ───────────────────────────────────────────────────────


def _preserve_index_custom_sections(old_md: str, new_md: str) -> str:
    return _service_preserve_index_custom_sections(old_md, new_md)


def _overlay_live_index_metadata(
    existing: list[dict],
    live: Iterable[Mapping],
    *,
    key: str,
) -> list[dict]:
    """Retain existing page coverage while preferring canonical live metadata."""

    live_by_id = {
        str(entry[key]): dict(entry) for entry in live if entry.get(key) is not None
    }
    return [live_by_id.get(str(entry[key]), entry) for entry in existing]


def _sync_workflow_index_entries(wiki_dir: Path, inventory: dict) -> list[dict]:
    live_entries = [
        {
            "name": name,
            "entry": workflow["entry"],
            "source_path": workflow["entry_module_path"],
        }
        for name, workflow in get_call_graph(inventory).items()
    ]
    return _overlay_live_index_metadata(
        _list_existing_workflow_pages(wiki_dir / PageKind.WORKFLOWS.value),
        live_entries,
        key="name",
    )


def _sync_flow_index_entries(
    wiki_dir: Path,
    graph_observations: _RuntimeGraphObservations,
    *,
    source_overrides: Mapping[str, str] | None = None,
) -> list[dict]:
    entries = _overlay_live_index_metadata(
        _list_existing_flow_pages(wiki_dir / PageKind.FLOWS.value),
        graph_observations.surface_flow_entries,
        key="id",
    )
    if source_overrides:
        for entry in entries:
            page_path = canonical_path(PageKind.FLOWS, str(entry["id"]))
            source_path = source_overrides.get(page_path)
            if source_path is not None:
                entry["source_path"] = source_path
    return entries


def _retained_initialization_source_overrides(
    options: _SyncRunOptions,
    plan: _SurfaceInitializationPlan,
) -> dict[str, str]:
    """Keep prior generated ownership for surfaces deferred by initialization."""

    overrides = dict(plan.prior_surface_source_overrides)
    if "flows" in options.initialize_surfaces:
        for page_path in plan.managed_flow_page_paths:
            overrides.pop(page_path, None)
    return overrides


def _initialization_flow_entries(
    options: _SyncRunOptions,
    graph_observations: _RuntimeGraphObservations,
    plan: _SurfaceInitializationPlan,
) -> list[dict]:
    """Retain prior rich flow metadata unless flow initialization replaces it."""

    entries = _overlay_live_index_metadata(
        _list_existing_flow_pages(options.wiki_dir / PageKind.FLOWS.value),
        plan.prior_flow_entries,
        key="id",
    )
    if "flows" in options.initialize_surfaces:
        entries = _overlay_live_index_metadata(
            entries,
            graph_observations.surface_flow_entries,
            key="id",
        )
    overrides = _retained_initialization_source_overrides(options, plan)
    for entry in entries:
        page_path = canonical_path(PageKind.FLOWS, str(entry["id"]))
        source_path = overrides.get(page_path)
        if source_path is not None:
            entry["source_path"] = source_path
    return entries


def _sync_infrastructure_index_entries(
    wiki_dir: Path,
    plan: InfrastructureSyncPlan,
) -> list[dict]:
    live_entries = []
    for source_path, info in sorted(plan.inventory.items()):
        record = plan.current_sources[source_path]
        page_name = Path(str(record["page_path"])).stem
        live_entries.append(
            {
                "name": page_name,
                "type": info["type"],
                "label": infrastructure_display_label(source_path, info),
            }
        )
    deselected_names = {Path(relative).stem for relative in plan.deselected_page_paths}
    existing = [
        entry
        for entry in _list_existing_pages(
            wiki_dir / PageKind.INFRASTRUCTURE.value,
            "type",
        )
        if str(entry.get("name", "")) not in deselected_names
    ]
    return _overlay_live_index_metadata(
        existing,
        live_entries,
        key="name",
    )


def _initialization_infrastructure_index_entries(
    wiki_dir: Path,
    plan: InfrastructureSyncPlan,
) -> list[dict]:
    """Retain the persisted infrastructure metadata while source work is deferred."""

    existing = _list_existing_pages(
        wiki_dir / PageKind.INFRASTRUCTURE.value,
        "type",
    )
    existing_by_name = {str(entry["name"]): entry for entry in existing}
    prior_entries: list[dict] = []
    for record in plan.prior_sources.values():
        page_path = record.get("page_path")
        adapter = record.get("adapter")
        if not isinstance(page_path, str) or not isinstance(adapter, str):
            continue
        absolute = wiki_dir / page_path
        if not absolute.is_file():
            continue
        name = Path(page_path).stem
        disk_entry = existing_by_name.get(name, {})
        prior_entries.append(
            {
                "name": name,
                "label": disk_entry.get("label") or _markdown_title(absolute),
                "type": adapter,
            }
        )
    return _overlay_live_index_metadata(existing, prior_entries, key="name")


def _rebuild_index(
    wiki_dir: Path,
    inventory: dict,
    src_dir: str,
    *,
    entity_page_cache: dict[tuple[str, str], str] | None = None,
    entity_occurrence_page_cache: dict[tuple[str, str, int], str] | None = None,
    module_page_map: dict[str, str] | None = None,
    preserve_semantic: bool = True,
    workflow_entries: list[dict] | None = None,
    flow_entries: list[dict] | None = None,
    infra_entries: list[dict] | None = None,
    retired_entity_pages: list[str] | None = None,
    previous_history: Mapping | None = None,
    file_history: Mapping | None = None,
) -> str:
    """Regenerate index.md from the live inventory."""
    if entity_page_cache is None:
        _, _, entity_page_cache = _collision_maps(inventory, src_dir)
    mod_page_map = module_page_map or build_module_page_map(inventory)
    if entity_occurrence_page_cache is None:
        entity_occurrence_page_cache = build_entity_occurrence_page_map(
            inventory, mod_page_map
        )

    all_entity_names: list[str] = []
    seen: set[str] = set()
    module_entries: list[dict] = []

    for filepath, file_data in inventory.items():
        mod_page_name = mod_page_map.get(filepath, _page_name_for_module(filepath))
        module_entries.append(
            {
                "name": mod_page_name,
                "path": filepath,
                "docstring": file_data.get("module_docstring", ""),
            }
        )
        seen_names: dict[str, int] = {}
        for cls in file_data.get("classes", []):
            name = cls["name"]
            seen_names[name] = seen_names.get(name, 0) + 1
            page_name = entity_occurrence_page_cache.get(
                (name, filepath, seen_names[name]),
                entity_page_cache[(name, filepath)],
            )
            if page_name not in seen:
                all_entity_names.append(page_name)
                seen.add(page_name)

    # Collect any existing semantic/user-facing entries from disk.
    if workflow_entries is None:
        workflow_entries = _list_existing_pages(
            wiki_dir / PageKind.WORKFLOWS.value,
            "entry",
        )
    guide_entries = _list_existing_pages(wiki_dir / "guides", "topic")
    if flow_entries is None:
        flow_entries = _list_existing_flow_pages(wiki_dir / PageKind.FLOWS.value)
    if infra_entries is None:
        infra_entries = _list_existing_pages(
            wiki_dir / PageKind.INFRASTRUCTURE.value,
            "type",
        )
    architecture_entries = _list_existing_architecture_pages(wiki_dir)

    index_path = wiki_dir / "index.md"
    new_index = _generate_index_md(
        all_entity_names,
        module_entries,
        retired_entity_pages=retired_entity_pages,
        workflow_entries=workflow_entries or None,
        guide_entries=guide_entries or None,
        infra_entries=infra_entries or None,
        flow_entries=flow_entries or None,
        architecture_entries=architecture_entries or None,
        api_contracts_present=(wiki_dir / "api-contracts.md").is_file(),
    )
    if preserve_semantic and index_path.exists():
        previous_index = read_md(index_path)
        if previous_history or file_history:
            previous_index = historical.remove_bound_registry(previous_index, previous_history or {})
        new_index = _preserve_index_custom_sections(previous_index, new_index)
    if file_history:
        new_index = historical.insert_registry(new_index, file_history)
    write_state = _write_md_if_changed(
        index_path,
        new_index,
    )
    if write_state == "unchanged":
        emit("  SKIP index.md (unchanged)")
    else:
        emit("  WRITE index.md")
    return write_state


def _rebuild_surface_only_index(
    wiki_dir: Path,
    manifest: SyncManifest,
    *,
    preserve_semantic: bool = True,
    workflow_entries: list[dict] | None = None,
    flow_entries: list[dict] | None = None,
    infra_entries: list[dict] | None = None,
    log_present: bool | None = None,
) -> str:
    """Re-index only pages already present during source-deferred backfill."""
    entity_names = [
        path.stem
        for path in sorted((wiki_dir / PageKind.ENTITIES.value).glob("*.md"))
        if path.is_file()
    ]
    source_by_module_page = {}
    description_by_module_page = {}
    for filepath, info in manifest.sources.items():
        page = str(info.get("module_page") or _module_name_from_path(filepath))
        source_by_module_page[page] = filepath
        semantics = info.get("generated_semantics")
        module_semantics = (
            semantics.get("module") if isinstance(semantics, Mapping) else None
        )
        if isinstance(module_semantics, Mapping):
            description = str(module_semantics.get("description") or "")
            description_by_module_page[page] = (
                ""
                if description == f"_Auto-generated from `{filepath}`._"
                else description
            )
    module_entries = [
        {
            "name": path.stem,
            "path": source_by_module_page.get(path.stem, ""),
            "docstring": description_by_module_page.get(path.stem, ""),
        }
        for path in sorted((wiki_dir / PageKind.MODULES.value).glob("*.md"))
        if path.is_file()
    ]
    index_path = wiki_dir / canonical_path(PageKind.INDEX)
    if workflow_entries is None:
        workflow_entries = _list_existing_workflow_pages(
            wiki_dir / PageKind.WORKFLOWS.value
        )
    if flow_entries is None:
        flow_entries = _list_existing_flow_pages(wiki_dir / PageKind.FLOWS.value)
    if infra_entries is None:
        infra_entries = _list_existing_infrastructure_pages(
            wiki_dir / PageKind.INFRASTRUCTURE.value
        )
    new_index = _generate_index_md(
        entity_names,
        module_entries,
        workflow_entries=workflow_entries or None,
        guide_entries=_list_existing_pages(wiki_dir / PageKind.GUIDES.value, "topic")
        or None,
        infra_entries=infra_entries or None,
        flow_entries=flow_entries or None,
        architecture_entries=_list_existing_architecture_pages(wiki_dir) or None,
        api_contracts_present=(
            wiki_dir / canonical_path(PageKind.API_CONTRACTS)
        ).is_file(),
        log_present=(wiki_dir / canonical_path(PageKind.LOG)).is_file()
        if log_present is None
        else log_present,
    )
    if preserve_semantic and index_path.exists():
        new_index = _preserve_index_custom_sections(read_md(index_path), new_index)
    state = _write_md_if_changed(index_path, new_index)
    if state == "unchanged":
        emit("  SKIP index.md (unchanged)")
    else:
        emit("  WRITE index.md")
    return state


def _list_existing_pages(directory: Path, extra_key: str) -> list[dict]:
    """Return a list of ``{"name": stem}`` dicts for every .md file in *directory*."""
    if not directory.exists():
        return []
    return [
        {"name": p.stem, "label": _markdown_title(p), extra_key: ""}
        for p in sorted(directory.glob("*.md"))
        if p.is_file()
    ]


def _markdown_title(path: Path) -> str:
    try:
        for line in read_md(path).splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                return stripped.lstrip("#").strip()
    except OSError:
        return ""
    return ""


# Top-level architecture pages (stem → index label), regenerated and re-linked
# on sync so they neither go stale nor get orphaned.
_ARCHITECTURE_PAGES: tuple[tuple[str, str], ...] = (
    (PageKind.DEPENDENCIES.value, "Dependencies"),
    (PageKind.LOAD_ORDER.value, "Load order"),
)


def _list_existing_architecture_pages(wiki_dir: Path) -> list[dict]:
    """Return ``{"name", "page"}`` entries for architecture pages present on disk."""
    return [
        {"name": label, "page": stem}
        for stem, label in _ARCHITECTURE_PAGES
        if (wiki_dir / f"{stem}.md").exists()
    ]


def _generated_page_entry(path: Path) -> str:
    """Return a generated flow/workflow entry point without interpreting prose."""

    try:
        match = _GENERATED_ENTRY_POINT_RE.search(read_md(path))
    except (OSError, UnicodeError):
        return ""
    return match.group(1) if match is not None else ""


def _generated_page_code_field(path: Path, label: str) -> str:
    """Return one exact backtick-delimited generated metadata field."""

    pattern = re.compile(rf"(?m)^\*\*{re.escape(label)}:\*\* `([^`\r\n]+)`$")
    try:
        match = pattern.search(read_md(path))
    except (OSError, UnicodeError):
        return ""
    return match.group(1) if match is not None else ""


def _list_existing_workflow_pages(directory: Path) -> list[dict]:
    """Return disk-backed workflow metadata used by source-deferred indexing."""

    if not directory.exists():
        return []
    return [
        {
            "name": path.stem,
            "label": _markdown_title(path),
            "entry": _generated_page_entry(path),
        }
        for path in sorted(directory.glob("*.md"))
    ]


def _list_existing_infrastructure_pages(directory: Path) -> list[dict]:
    """Return disk-backed infrastructure metadata during source deferral."""

    if not directory.exists():
        return []
    return [
        {
            "name": path.stem,
            "label": _markdown_title(path),
            "type": _generated_page_code_field(path, "Type"),
        }
        for path in sorted(directory.glob("*.md"))
    ]


def _list_existing_flow_pages(
    directory: Path,
    *,
    source_overrides: Mapping[str, str] | None = None,
) -> list[dict]:
    """Return disk-backed flow metadata for generated index reconstruction.

    ``category`` is derived from the entry-point id prefix so the index can be
    regrouped without re-running entry-point detection.
    """
    if not directory.exists():
        return []
    entries = []
    for path in sorted(directory.glob("*.md")):
        entry = {
            "id": path.stem,
            "category": path.stem.split("-", 1)[0],
            "entry": _generated_page_entry(path),
        }
        if source_overrides is not None:
            page_path = canonical_path(PageKind.FLOWS, path.stem)
            source_path = source_overrides.get(page_path)
            if source_path is not None:
                entry["source_path"] = source_path
        entries.append(entry)
    return entries


def _preserve_flow_behavior(old_md: str, new_md: str) -> str:
    """Carry a human-edited ``## Behavior`` section into regenerated flow md."""
    return _preserve_level_two_section_exact(old_md, new_md, "Behavior")


def _api_operations_for_flow(
    contracts: Mapping[str, object] | None, entry_point: Mapping[str, object]
) -> list[dict]:
    if not contracts:
        return []
    file = str(entry_point.get("file") or "")
    symbol = str(entry_point.get("symbol") or "").rsplit(".", 1)[-1]
    matches = []
    operations = contracts.get("operations")
    if not isinstance(operations, list):
        return []
    for operation in operations:
        if not isinstance(operation, Mapping):
            continue
        handler = operation.get("handler")
        if not isinstance(handler, Mapping):
            continue
        handler_symbol = str(handler.get("symbol") or "").rsplit(".", 1)[-1]
        if str(handler.get("file") or "") == file and handler_symbol == symbol:
            matches.append(dict(operation))
    return matches


def _regenerate_workflow_pages(
    options: _SyncRunOptions,
    inventory: dict,
    module_page_map: dict[str, str],
    *,
    workflows_enabled: bool,
    managed_page_paths: frozenset[str],
    new_page_paths: frozenset[str],
    moves: tuple[tuple[str, str], ...] = (),
    result: SyncResult | None = None,
) -> int:
    """Refresh proven generated workflows and create explicitly planned pages."""

    if not workflows_enabled:
        return 0
    workflows = get_call_graph(inventory)
    if not workflows:
        return 0
    workflows_dir = options.wiki_dir / PageKind.WORKFLOWS.value
    origins = {new: old for old, new in moves}
    regenerated = 0
    for name, workflow in workflows.items():
        relative = canonical_path(PageKind.WORKFLOWS, name)
        path = options.wiki_dir / relative
        exists = path.exists() or path.is_symlink()
        if relative in origins and (exists or relative not in new_page_paths):
            raise GeneratedSurfacePruneError(f"Workflow migration target unavailable: {relative}")
        if exists and relative not in managed_page_paths:
            continue
        if not exists and relative not in new_page_paths:
            continue
        if path.is_symlink():
            raise GeneratedSurfacePruneError(
                f"refusing to regenerate symlinked workflow page: {relative}"
            )
        origin = options.wiki_dir / origins.get(relative, relative)
        old_markdown = read_md(origin) if relative in origins or path.is_file() else None
        new_markdown = _generate_workflow_md(name, workflow, module_page_map)
        if (
            (options.preserve_semantic or relative in origins)
            and old_markdown is not None
            and not _has_neutral_generated_behavior(
                PageKind.WORKFLOWS,
                old_markdown,
            )
        ):
            new_markdown = _preserve_level_two_section_exact(
                old_markdown,
                new_markdown,
                "Behavior",
            )
        if not workflows_dir.exists():
            workflows_dir.mkdir(parents=True, exist_ok=True)
        state = _write_md_if_changed(path, new_markdown)
        _record_page_write_state(result, state)
        if state != "unchanged":
            emit(f"  {state.upper()} workflow: {name}")
            regenerated += 1
    if moves:
        for path, rewritten in _workflow_link_updates(options.wiki_dir, dict(moves)):
            _record_page_write_state(result, _write_md_if_changed(path, rewritten))
        for old, new in moves:
            if not (options.wiki_dir / new).is_file():
                raise GeneratedSurfacePruneError(f"Missing migrated workflow: {new}")
            unlink_maintenance_page(options.wiki_dir / old)
            if result is not None:
                result.deprecated += 1
            emit(f"  MOVE workflow: {old} -> {new}")
    if regenerated:
        emit(f"Regenerated {regenerated} workflow page(s).")
    return regenerated


def _regenerate_flow_pages(
    options: _SyncRunOptions,
    inventory: dict,
    module_page_map: dict[str, str],
    *,
    entry_points: list[dict] | None = None,
    allow_create: bool = False,
    api_contracts: Mapping[str, object] | None = None,
    data_flow_enabled: bool = True,
    call_edges: list[dict] | None = None,
    evaluated_flows: list[dict] | None = None,
    evaluated_data_flows: list[dict] | None = None,
    source_snapshot: SourceSnapshot | None = None,
    managed_page_paths: frozenset[str] = frozenset(),
    new_page_paths: frozenset[str] = frozenset(),
    result: SyncResult | None = None,
) -> int:
    """Regenerate flow pages from the current inventory, preserving Behavior.

    Legacy projects run only when a flow page already exists; explicit surface
    policy can opt into creating selected missing pages. Detection and Mermaid
    diagrams are recomputed from the full inventory, content-equal pages are not
    rewritten, and human-edited ``## Behavior`` is preserved by default.
    """
    flows_dir = options.wiki_dir / "flows"
    has_existing_pages = flows_dir.exists() and any(flows_dir.glob("*.md"))
    if not has_existing_pages and not allow_create:
        return 0

    if entry_points is None:
        entry_points = _detect_sync_entry_points(
            inventory,
            options.src_dir,
            source_snapshot=source_snapshot,
            include_plugins=options.include_plugins,
        ).entries
    edges = (
        call_edges
        if call_edges is not None
        else resolve_call_edges(inventory)
        if entry_points
        else []
    )
    data_flow_context = (
        build_data_flow_context(inventory, edges)
        if data_flow_enabled and entry_points and evaluated_data_flows is None
        else None
    )
    flow_by_id = {
        str(entry.get("id")): flow
        for flow in evaluated_flows or []
        if isinstance(flow, Mapping)
        and isinstance((entry := flow.get("entry")), Mapping)
        and entry.get("id")
    }
    data_flow_by_id = {
        str(entry.get("id")): data_flow
        for data_flow in evaluated_data_flows or []
        if isinstance(data_flow, Mapping)
        and isinstance((entry := data_flow.get("entry")), Mapping)
        and entry.get("id")
    }
    regenerated = 0
    for entry_point in entry_points:
        flow_path = flows_dir / f"{entry_point['id']}.md"
        relative = canonical_path(PageKind.FLOWS, str(entry_point["id"]))
        exists = flow_path.exists() or flow_path.is_symlink()
        if exists and relative not in managed_page_paths:
            continue
        if not exists and relative not in new_page_paths:
            continue
        if flow_path.is_symlink():
            raise GeneratedSurfacePruneError(
                f"refusing to regenerate symlinked flow page: {relative}"
            )
        flow = flow_by_id.get(str(entry_point.get("id"))) or build_flow(
            entry_point, edges
        )
        data_flow = (
            data_flow_by_id.get(str(entry_point.get("id")))
            or analyze_data_flow(inventory, flow, edges, context=data_flow_context)
            if data_flow_enabled
            else None
        )
        new_md = _generate_flow_md(
            flow,
            module_page_map,
            data_flow=data_flow,
            diagram_style=(
                _generated_diagram_style(
                    "data_flow",
                    root=options.src_dir,
                    fallback_root=runtime_plugin_fallback_root(
                        options.src_dir,
                        source_selection_configured=(
                            source_snapshot is not None
                            and source_snapshot.source_selection_policy is not None
                        ),
                    ),
                    include_plugins=runtime_project_plugins_enabled(
                        options.src_dir,
                        source_selection_configured=(
                            source_snapshot is not None
                            and source_snapshot.source_selection_policy is not None
                        ),
                        include_plugins=options.include_plugins,
                    ),
                    flow_id=entry_point.get("id"),
                    category=entry_point.get("category"),
                    symbol=entry_point.get("symbol"),
                )
                if data_flow is not None
                else None
            ),
            api_contract_operations=_api_operations_for_flow(
                api_contracts, entry_point
            ),
        )
        if options.preserve_semantic and flow_path.exists():
            existing = read_md(flow_path)
            if not _has_neutral_generated_behavior(PageKind.FLOWS, existing):
                new_md = _preserve_flow_behavior(existing, new_md)
        state = _write_md_if_changed(flow_path, new_md)
        _record_page_write_state(result, state)
        if state != "unchanged":
            emit(f"  {state.upper()} flow: {entry_point['id']}")
            regenerated += 1
    if regenerated:
        emit(f"Regenerated {regenerated} flow page(s).")
    return regenerated


def _regenerate_api_contracts_page(
    options: _SyncRunOptions,
    page_maps: _SyncPageMaps,
    plan: _SurfaceInitializationPlan,
    *,
    result: SyncResult | None = None,
) -> int:
    """Regenerate the canonical mixed API surface while preserving Notes."""
    if not plan.api_contract_target or plan.api_contracts is None:
        return 0
    if (
        options.initialize_surfaces
        and not plan.new_api_contract_page
        and not plan.generation_inputs_changed
    ):
        return 0
    path = options.wiki_dir / f"{PageKind.API_CONTRACTS.value}.md"
    new_md = _generate_api_contracts_md(
        plan.api_contracts,
        module_page_map=page_maps.module_page_map,
        entity_page_map=page_maps.entity_page_cache,
    )
    if options.preserve_semantic and path.exists():
        new_md = _preserve_notes(read_md(path), new_md)
    state = _write_md_if_changed(path, new_md)
    _record_page_write_state(result, state)
    if state == "unchanged":
        return 0
    emit(f"  {state.upper()} {path.name}")
    return 1


def _preserve_notes(old_md: str, new_md: str) -> str:
    """Carry a human-edited ``## Notes`` section into regenerated architecture md."""
    return _preserve_level_two_section_exact(old_md, new_md, "Notes")


def _regenerate_dependency_pages(
    options: _SyncRunOptions,
    inventory: dict,
    module_page_map: dict[str, str],
    *,
    dependency_analysis: dict | None = None,
    source_snapshot: SourceSnapshot | None = None,
    target_pages: Iterable[str] | None = None,
    detail: str = "auto",
    result: SyncResult | None = None,
) -> int:
    """Regenerate dependencies.md / load-order.md, preserving ``## Notes``.

    Legacy projects regenerate only root pages already present. Explicit
    surface policy may select missing architecture pages for creation. The
    graph, cycles, reconciliation, and load order are computed once; unchanged
    Markdown is not rewritten and human-authored ``## Notes`` is preserved.
    """
    deps_path = options.wiki_dir / "dependencies.md"
    load_path = options.wiki_dir / "load-order.md"
    selected_pages = (
        set(target_pages)
        if target_pages is not None
        else {
            stem
            for stem, _label in _ARCHITECTURE_PAGES
            if (options.wiki_dir / f"{stem}.md").exists()
        }
    )
    if not selected_pages:
        return 0

    analysis = dependency_analysis or _fallback_dependency_analysis(
        options,
        inventory,
        source_snapshot,
    )
    pages = (
        (
            deps_path,
            _generate_dependencies_md(
                analysis,
                module_page_map,
                detail=detail,
                diagram_style=_generated_diagram_style(
                    "dependencies",
                    root=options.src_dir,
                    fallback_root=runtime_plugin_fallback_root(
                        options.src_dir,
                        source_selection_configured=(
                            source_snapshot is not None
                            and source_snapshot.source_selection_policy is not None
                        ),
                    ),
                    include_plugins=runtime_project_plugins_enabled(
                        options.src_dir,
                        source_selection_configured=(
                            source_snapshot is not None
                            and source_snapshot.source_selection_policy is not None
                        ),
                        include_plugins=options.include_plugins,
                    ),
                    detail=detail,
                ),
            ),
        ),
        (load_path, _generate_load_order_md(analysis, module_page_map)),
    )
    regenerated = 0
    for path, new_md in pages:
        if path.stem not in selected_pages:
            continue
        if options.preserve_semantic and path.exists():
            new_md = _preserve_notes(read_md(path), new_md)
        state = _write_md_if_changed(path, new_md)
        _record_page_write_state(result, state)
        if state != "unchanged":
            emit(f"  {state.upper()} {path.name}")
            regenerated += 1
    if regenerated:
        emit(f"Regenerated {regenerated} architecture page(s).")
    return regenerated


def _append_log(
    wiki_dir: Path,
    src_dir: str,
    diff: SyncDiff,
    result: SyncResult,
    *,
    log_date: str,
    source_snapshot: SourceSnapshot,
    generation_inputs: Mapping[str, object],
    plugin_lock_path: str | None,
    plugin_lock_hash: str | None,
    surface_plan: _SurfaceInitializationPlan | None = None,
    infrastructure_plan: InfrastructureSyncPlan | None = None,
    source_selection_prune: SourceSelectionPruneResult | None = None,
    source_changes_applied: bool = True,
    infrastructure_changes_applied: bool = True,
) -> None:
    log_path = wiki_dir / "log.md"
    moved_str = (
        ", ".join(
            f"`{cls}` ({old} → {new})"
            for cls, (old, new) in diff.moved_entities.items()
        )
        if source_changes_applied and diff.moved_entities
        else "none"
    )
    surface_lines = ""
    if surface_plan is not None and surface_plan.has_work:
        categories = Counter(
            str(entry.get("category") or "unknown")
            for entry in surface_plan.new_flow_entries
        )
        category_text = (
            ", ".join(
                f"{category}={count}" for category, count in sorted(categories.items())
            )
            or "none"
        )
        surface_lines = (
            f"- Flow pages initialized: {len(surface_plan.new_flow_entries)} "
            f"({category_text})\n"
            "- Workflow pages created: "
            f"{len(surface_plan.new_workflow_page_paths)}\n"
            "- Dependency pages initialized: "
            f"{len(surface_plan.new_dependency_pages)}\n"
            "- Surface policy updated: "
            f"{'yes' if surface_plan.policy_changed else 'no'}\n"
        )
        if surface_plan.requested_surfaces:
            surface_lines += (
                f"- Source files deferred: {len(_affected_source_files(diff))}\n"
            )
    operation = (
        "Wiki surface initialization"
        if surface_plan is not None and surface_plan.requested_surfaces
        else "Wiki sync"
    )
    infrastructure_lines = ""
    if (
        infrastructure_changes_applied
        and infrastructure_plan is not None
        and infrastructure_plan.has_changes
    ):
        infrastructure_lines = (
            f"- Infrastructure added: {len(infrastructure_plan.new_sources)}\n"
            f"- Infrastructure changed: {len(infrastructure_plan.changed_sources)}\n"
            f"- Infrastructure moved: {len(infrastructure_plan.moved_sources)}\n"
            f"- Infrastructure removed: {len(infrastructure_plan.removed_sources)}\n"
            "- Unsupported infrastructure YAML: "
            f"{len(infrastructure_plan.unsupported_yaml)}\n"
        )
    selection_lines = ""
    if source_selection_prune is not None and (
        source_selection_prune.deselected_source_paths
        or source_selection_prune.deselected_page_paths
    ):
        selection_lines = (
            "- Sources removed by selection: "
            f"{len(source_selection_prune.deselected_source_paths)}\n"
            "- Concept pages removed by selection: "
            f"{len(source_selection_prune.deselected_page_paths)}\n"
        )
    surface_retirement_lines = ""
    if (
        source_selection_prune is not None
        and source_selection_prune.deselected_surface_page_paths
    ):
        surface_retirement_lines = (
            "- Generated surface pages retired: "
            f"{len(source_selection_prune.deselected_surface_page_paths)}\n"
        )
    provenance_lines = _source_snapshot_log_lines(
        source_snapshot,
        generation_inputs=generation_inputs,
        plugin_lock_path=plugin_lock_path,
        plugin_lock_hash=plugin_lock_hash,
    )
    retirement_line = ""
    if result.retired_module_paths:
        paths = ", ".join(f"`{path}`" for path in result.retired_module_paths)
        retirement_line = f"- Generated modules retired: {len(result.retired_module_paths)} ({paths})\n"
    entry = (
        f"\n## {log_date}\n\n"
        f"### {operation}\n"
        f"- Source: `{portable_source_root_label(src_dir)}`\n"
        f"{provenance_lines}"
        f"- Pages created: {result.created}\n"
        f"- Pages updated: {result.updated}\n"
        f"- Pages metadata-only: {result.metadata_only}\n"
        f"- Pages skipped (unchanged): {result.skipped}\n"
        f"- Pages deprecated: {result.deprecated - len(result.retired_module_paths)}\n"
        f"{retirement_line}"
        f"- Semantic fields preserved: {result.preserved_semantic}\n"
        f"- Moved entities: {moved_str}\n"
        f"{surface_lines}"
        f"{infrastructure_lines}"
        f"{selection_lines}"
        f"{surface_retirement_lines}"
    )
    if log_path.exists():
        existing_log = read_md(log_path)
        write_md(log_path, existing_log + entry)
    else:
        write_md(
            log_path, "# Architectural Log\n\nAppend-only chronological log.\n" + entry
        )
    emit("  APPEND log.md")

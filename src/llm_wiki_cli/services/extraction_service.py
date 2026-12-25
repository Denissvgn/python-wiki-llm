from __future__ import annotations

from .analysis_capture import capture_operation

from llm_wiki_engine.progress import observed_phase, current_progress, with_progress, record_counts

import hashlib
import importlib
import json
import re
import shlex
import subprocess
import sys
from collections import Counter
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from copy import deepcopy
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Iterable

from .extractor_registry import EXTRACTOR_REGISTRY
from llm_wiki_engine.path_policy import PathValidationError, validate_source_paths, validate_source_root
from llm_wiki_engine.sync_ownership import SyncOwnershipError
from ..extractors.common import (
    LANGUAGE_EXTENSIONS,  # noqa: F401 - re-exported through commands.extract_cmd
    chunk_source_files_for_cli,
    filter_bundled_source_inventory,
    normalize_include_tests,
)
from .domain_pack import current_pack, pack_extractor, uses_default_pack
from ..extractors.go_extractor import GoExtractionRequest
from ..extractors.haskell_extractor import HaskellExtractionRequest

# Re-export ComponentVisitor so existing callers that import it from here
# continue to work without modification.
from ..extractors.python_extractor import ComponentVisitor  # noqa: F401
from ..extractors.rust_extractor import RustExtractionRequest
from .api_contracts import (
    attach_routes_to_entry_points,
    build_api_contracts,
)
from llm_wiki_engine.contracts import (
    EXTRACT_DATA_FLOW_DETAILS_SCHEMA_VERSION,
    EXTRACT_SCHEMA_VERSION,
)
from .data_flow import (
    DEFAULT_DATA_FLOW_DETAILS_FLOW_LIMIT,
    analyze_data_flow,
    analyze_data_flow_detailed,
    build_data_flow_context,
    data_flow_effective_limits,
)
from .dependencies import analyze_dependencies
from .entrypoints import (
    DEFAULT_FLOW_DEPTH,
    build_flow,
    build_flow_detailed,
    build_flow_context,
    detect_entry_points,
    read_console_scripts,
)
from .entrypoints import get_entry_points as get_entry_points  # noqa: F401
from .extraction_jobs import ExtractionJobPlan, ExtractionJobRequest
from .imports import build_module_path_resolver, stamp_go_import_scopes
from .go_calls import attach_go_receiver_methods, resolve_go_call
from .python_imports import is_python_source
from .python_calls import PythonCallContext, resolve_python_call, resolve_python_call_decision
from .python_observations import (
    data_effect_sidecar,
    import_sidecar,
    partition_sidecars,
    valid_cached_sidecars,
)
from .inventory_cache import (
    LOCAL_FACT_LANGUAGES,
    METADATA_ONLY_LANGUAGES,
    InventoryCache,
    InventoryCacheOptions,
    InventoryCacheStats,
    build_inventory_cache_key,
    cache_representation,
    is_valid_cache_entry,
    make_cache_entry,
    extraction_bundle_hash,
    provider_inputs,
    raw_fact_scope,
)
from . import inventory_trust
from llm_wiki_engine.io import write_text_output
from llm_wiki_engine.validation import portable_path_key
from llm_wiki_engine.wiki_surface import is_safe_page_id
from .packages import discover_packages, package_for_path, stamp_inventory_packages
from .plugins import (
    get_extractor_registry,
    iter_components,
    load_entry_point,
    lock_path,
    parallel_safe_extractor_entry_points,
    runtime_project_plugins_enabled,
)
from .resource_diagnostics import format_resource_failure
from llm_wiki_engine.source_selection import (
    SourceSelectionError,
    SourceSelectionPolicy,
    path_is_selected,
    resolve_source_selection,
    selection_may_contain_path,
)
from .source_snapshot import (
    SourceFile,
    SourceSnapshot,
    SourceSnapshotError,
    build_source_snapshot,
    format_unsupported_source_summary,
    source_snapshot_inputs_match_current_files,
    unsupported_source_summary,
)
from .yaml_syntax import load_yaml_documents
from llm_wiki_engine.host import HostCapabilityError, current_host, emit

# ── Extractor loader ─────────────────────────────────────────────────


def _instantiate_extractor(entry_point: str):
    """Instantiate an extractor without using the shared instance cache."""
    module_path, class_name = entry_point.rsplit(":", 1)
    if entry_point not in EXTRACTOR_REGISTRY.values():
        if entry_point not in current_pack().extractors.values():
            return load_entry_point(entry_point)()
        # The host built the pack; its extractors are importable host code.
        target: Any = importlib.import_module(module_path)
        for attribute in class_name.split("."):
            target = getattr(target, attribute)
        return target()
    module = importlib.import_module(module_path)
    return getattr(module, class_name)()


def _instantiate_plugin_extractor(
    entry_point: str,
    plugin_root: str | Path,
):
    return load_entry_point(entry_point, root=plugin_root)()


@lru_cache(maxsize=None)
def _load_extractor(entry_point: str):
    """Instantiate an extractor from a ``"module.path:ClassName"`` string."""
    return _instantiate_extractor(entry_point)


def _load_plugin_extractor(entry_point: str, plugin_root: str):
    return _instantiate_plugin_extractor(entry_point, plugin_root)


@dataclass(frozen=True)
class ExtractorStatus:
    language: str
    state: str  # ok | skipped | failed
    files_found: int
    message: str = ""


@dataclass(frozen=True)
class InventoryRequest:
    src_dir: str | Path
    deep: bool = False
    only_files: list[str] | None = None
    include_empty: bool = False
    source_snapshot: SourceSnapshot | None = None
    cache_options: InventoryCacheOptions | None = None
    parallel_jobs: int = 1
    helper_cache_dir: str | None = None
    include_tests: Iterable[str] | None = None
    job_request: ExtractionJobRequest | None = None
    plan_reporter: Callable[[ExtractionJobPlan], None] | None = None
    include_plugins: bool = True
    capture_data_effect_observations: bool = False
    capture_import_observations: bool = False
    source_selection: str | Path | None = None
    source_plugins_only: bool = False
    capture_implementation_observations: bool = False
    capture_path_outcomes: bool = False
    retain_empty_paths: tuple[str, ...] = ()
    implementation_cache_artifacts: object | None = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "retain_empty_paths", tuple(self.retain_empty_paths))
        if self.retain_empty_paths:
            object.__setattr__(self, "capture_path_outcomes", True)
        object.__setattr__(
            self, "include_tests", normalize_include_tests(self.include_tests)
        )


@dataclass(frozen=True)
class InventoryResult:
    inventory: dict
    statuses: dict[str, ExtractorStatus]
    cache_stats: InventoryCacheStats | None = None
    extraction_job_plan: ExtractionJobPlan = field(default_factory=ExtractionJobPlan)
    extractor_registry: dict[str, str] = field(default_factory=dict)
    plugin_components: tuple[dict, ...] = ()
    producer_plugin_components: tuple[dict, ...] = ()
    plugin_lock_path: str | None = None
    plugin_lock_hash: str | None = None
    source_snapshot: SourceSnapshot | None = None
    analysis_components: dict | None = field(default=None, repr=False, compare=False)
    data_effect_observations: dict | None = field(
        default=None,
        repr=False,
        compare=False,
    )
    import_observations: dict | None = field(
        default=None,
        repr=False,
        compare=False,
    )
    implementation_observations: dict | None = field(default=None, repr=False, compare=False)
    path_outcomes: dict = field(default_factory=dict)
    extraction_cache_hashes: dict[str, str] = field(default_factory=dict, repr=False, compare=False)

    @property
    def analysis_input_status(self):
        from .analysis_capture import analysis_diagnostics

        return analysis_diagnostics(self.analysis_components)

    @property
    def job_plan(self) -> ExtractionJobPlan:
        return self.extraction_job_plan

    @property
    def failed(self) -> list[ExtractorStatus]:
        return [s for s in self.statuses.values() if s.state == "failed"]


@dataclass(frozen=True)
class ExtractPayloadResult:
    payload: dict
    inventory_count: int
    docker_count: int
    changed_file_count: int | None = None
    no_changed_files: bool = False
    inventory_result: InventoryResult | None = field(
        default=None,
        repr=False,
        compare=False,
        kw_only=True,
    )
    dependency_analysis: dict | None = field(
        default=None,
        repr=False,
        compare=False,
        kw_only=True,
    )


class ExtractorFailureError(RuntimeError):
    """Raised when one or more extractors fail during payload construction."""

    def __init__(self, result: InventoryResult):
        self.result = result
        super().__init__(_extractor_failure_message(result))


def _extractor_failure_message(result: InventoryResult) -> str:
    details = []
    for status in result.failed:
        detail = f": {status.message}" if status.message else ""
        details.append(f"{status.language} extraction failed{detail}")
    return "; ".join(details) or "Source extraction failed."


def print_inventory_failures(result: InventoryResult, *, file=None) -> None:
    """Print extractor failures in a consistent form."""
    for status in result.failed:
        detail = f": {status.message}" if status.message else ""
        if file is None:
            emit(f"Error: {status.language} extraction failed{detail}", stream="stderr")
        else:
            file.write(f"Error: {status.language} extraction failed{detail}\n")


@dataclass(frozen=True)
class _ExtractionPlan:
    language: str
    entry_point: str
    is_builtin: bool
    parallel_safe: bool
    source_files: list[str] | None
    fresh_source_files: list[str]
    files_found: int
    kwargs: dict
    plugin_root: str | None = None


@dataclass(frozen=True)
class _ExtractionOutcome:
    language: str
    state: str
    files_found: int
    extracted: dict
    message: str = ""
    data_effect_observations: dict | None = None
    import_observations: dict | None = None
    implementation_observations: dict | None = None
    path_outcomes: dict | None = None


@dataclass
class _InventoryBuildContext:
    request: InventoryRequest
    source_snapshot: SourceSnapshot
    registry: dict[str, str]
    parallel_jobs: int
    cache: InventoryCache | None
    cache_key: dict | None
    cache_files: dict[str, dict]
    updated_cache_files: dict[str, dict]
    source_file_by_path: dict[str, SourceFile]
    source_hashes: dict[str, str]
    parallel_safe_plugin_entry_points: set[str]
    plugin_components: tuple[dict, ...]
    plugin_lock_path: str | None
    plugin_lock_hash: str | None
    plugin_root: str | Path
    raw_scope: str
    local_receipts: frozenset[str] = frozenset()
    python_sidecars: dict[str, dict] = field(default_factory=dict)
    captured_analysis: dict | None = None
    implementation_analysis_hash: str | None = None
    python_implementations: dict[str, dict] = field(default_factory=dict)
    implementation_cache_hashes: Mapping[str, str] = field(default_factory=dict)
    extraction_cache_hashes: Mapping[str, str] = field(default_factory=dict)
    raw_bundle_hashes: dict[str, str] = field(default_factory=dict)


@dataclass
class _InventoryPlanningResult:
    plans: list[_ExtractionPlan]
    status_by_language: dict[str, ExtractorStatus]
    cached_by_language: dict[str, dict]


@observed_phase("extractor")
def _run_extraction_plan(
    plan: _ExtractionPlan, *, fresh_instance: bool = False
) -> _ExtractionOutcome:
    try:
        if plan.plugin_root is None:
            extractor = (
                _instantiate_extractor(plan.entry_point)
                if fresh_instance
                else _load_extractor(plan.entry_point)
            )
        else:
            extractor = (
                _instantiate_plugin_extractor(plan.entry_point, plan.plugin_root)
                if fresh_instance
                else _load_plugin_extractor(plan.entry_point, plan.plugin_root)
            )
    except Exception as exc:
        return _ExtractionOutcome(
            plan.language,
            "failed",
            plan.files_found,
            {},
            format_resource_failure(exc),
        )
    if hasattr(extractor, "last_error"):
        extractor.last_error = None
    try:
        extracted = extractor.extract(**plan.kwargs)
    except Exception as exc:
        return _ExtractionOutcome(
            plan.language,
            "failed",
            plan.files_found,
            {},
            format_resource_failure(exc),
        )

    error = getattr(extractor, "last_error", None)
    if error:
        message = (
            format_resource_failure(error)
            if isinstance(error, BaseException)
            else str(error)
        )
        return _ExtractionOutcome(
            plan.language, "failed", plan.files_found,
            extracted if (plan.kwargs.get("diagnostics") or getattr(plan.kwargs.get("src_dir"), "diagnostics", False)) else {}, message,
            path_outcomes=getattr(extractor, "last_path_outcomes", None),
        )

    files_found = plan.files_found
    if plan.source_files is None:
        files_found = len(extracted)
    return _ExtractionOutcome(
        plan.language,
        "ok",
        files_found,
        extracted,
        data_effect_observations=getattr(
            extractor,
            "last_data_effect_observations",
            None,
        ),
        import_observations=getattr(
            extractor,
            "last_import_observations",
            None,
        ),
        implementation_observations=getattr(extractor, "last_implementation_observations", None),
        path_outcomes=getattr(extractor, "last_path_outcomes", None),
    )


def _merge_language_inventory(
    target: dict, source_order: list[str], *sources: dict
) -> None:
    seen: set[str] = set()
    for rel_path in source_order:
        for source in sources:
            if rel_path in source:
                target[rel_path] = source[rel_path]
                seen.add(rel_path)
                break
    for source in sources:
        for rel_path in sorted(source):
            if rel_path not in seen:
                target[rel_path] = source[rel_path]
                seen.add(rel_path)


# ── Backward-compatible public API ───────────────────────────────────


_MISSING_INVENTORY_REQUEST = object()
_LEGACY_INVENTORY_REQUEST_FIELDS = (
    "deep",
    "only_files",
    "include_empty",
    "source_snapshot",
    "cache_options",
    "parallel_jobs",
    "helper_cache_dir",
    "include_tests",
    "job_request",
    "plan_reporter",
    "include_plugins",
    "capture_data_effect_observations",
    "capture_import_observations",
    "source_selection",
    "source_plugins_only",
    "capture_implementation_observations",
    "capture_path_outcomes",
    "retain_empty_paths",
    "implementation_cache_artifacts",
)


def _coerce_inventory_request(
    request,
    legacy_args: tuple,
    legacy_kwargs: dict,
) -> InventoryRequest:
    if request is _MISSING_INVENTORY_REQUEST:
        if "src_dir" not in legacy_kwargs:
            raise TypeError(
                "get_inventory_result() missing required argument: 'src_dir'"
            )
        request = legacy_kwargs.pop("src_dir")

    if isinstance(request, InventoryRequest):
        if legacy_args or legacy_kwargs:
            raise TypeError("InventoryRequest cannot be combined with legacy options.")
        return request

    if len(legacy_args) > len(_LEGACY_INVENTORY_REQUEST_FIELDS):
        raise TypeError(
            "get_inventory_result() takes at most "
            f"{len(_LEGACY_INVENTORY_REQUEST_FIELDS) + 1} positional arguments "
            f"({len(legacy_args) + 1} given)"
        )

    values = dict(zip(_LEGACY_INVENTORY_REQUEST_FIELDS, legacy_args))
    duplicates = sorted(set(values) & set(legacy_kwargs))
    if duplicates:
        raise TypeError(
            f"get_inventory_result() got multiple values for argument '{duplicates[0]}'"
        )

    unexpected = sorted(set(legacy_kwargs) - set(_LEGACY_INVENTORY_REQUEST_FIELDS))
    if unexpected:
        raise TypeError(
            f"get_inventory_result() got an unexpected keyword argument '{unexpected[0]}'"
        )

    values.update(legacy_kwargs)
    return InventoryRequest(src_dir=request, **values)


def get_inventory_result(
    request=_MISSING_INVENTORY_REQUEST,
    *legacy_args,
    **legacy_kwargs,
) -> InventoryResult:
    """Scan source files across all registered languages and return inventory.

    Runs every built-in and installed extractor and merges the
    results into a single dict keyed by file path.

    If deep=True, returns enriched data (docstrings, attributes, methods, imports).
    If deep=False, returns the slim format for backward compatibility.
    If only_files is given, restrict to those relative paths.
    If include_empty=True, include all .py files even without extractable components.

    Each entry is stamped with a ``"package"`` key (package name or
    ``None``) derived from ``pyproject.toml`` / ``setup.py`` markers.
    """
    return _build_inventory_result(
        _coerce_inventory_request(request, legacy_args, legacy_kwargs)
    )


@capture_operation
def _build_inventory_result(request: InventoryRequest) -> InventoryResult:
    context = _prepare_inventory_build_context(request)
    assert context is not None
    planning = _plan_inventory_extractions(context)
    extraction_job_plan = _build_extraction_job_plan(context, planning)
    if request.plan_reporter is not None:
        request.plan_reporter(extraction_job_plan)
    outcomes_by_language = _run_inventory_plans(planning.plans, context.parallel_jobs)
    extracted_by_language = _collect_inventory_outcomes(
        context, planning, outcomes_by_language
    )
    inventory = _merge_inventory_results(
        context, planning.cached_by_language, extracted_by_language
    )
    inventory = filter_bundled_source_inventory(
        inventory, source_root=context.source_snapshot.root
    )
    inventory = _filter_selected_inventory(context.source_snapshot, inventory)
    statuses = _ordered_inventory_statuses(
        context.registry, planning.status_by_language
    )
    (
        selected_plugin_components,
        producer_plugin_components,
        evaluated_source_snapshot,
    ) = _inventory_plugin_state(
        context,
        statuses,
        inventory,
    )
    implementation_observations = _implementation_observations(context, outcomes_by_language)
    _save_inventory_cache(context, statuses)
    return _completed_inventory_result(
        context,
        inventory=inventory,
        statuses=statuses,
        extraction_job_plan=extraction_job_plan,
        selected_plugin_components=selected_plugin_components,
        producer_plugin_components=producer_plugin_components,
        evaluated_source_snapshot=evaluated_source_snapshot,
        outcomes_by_language=outcomes_by_language,
        implementation_observations=implementation_observations,
    )


def _completed_inventory_result(
    context: _InventoryBuildContext,
    *,
    inventory: dict,
    statuses: dict[str, ExtractorStatus],
    extraction_job_plan: ExtractionJobPlan,
    selected_plugin_components: tuple[dict, ...],
    producer_plugin_components: tuple[dict, ...],
    evaluated_source_snapshot: SourceSnapshot,
    outcomes_by_language: dict[str, _ExtractionOutcome],
    implementation_observations: dict | None,
) -> InventoryResult:
    record_counts(inventory_files=len(inventory))
    # Attribute a new build to its first consumer, including an uncached
    # inventory. A later request in this operation reuses that artifact.
    stats = context.cache.stats if context.cache is not None else InventoryCacheStats()
    stats.observe_helpers(context.source_snapshot, context.registry, context.captured_analysis,
                          only_files=context.request.only_files)
    if context.cache is not None:
        record_counts(cache_hits=stats.hits, cache_misses=stats.misses)
    from .analysis_capture import capture_analysis
    analysis = context.captured_analysis
    if analysis is not None and not context.request.capture_implementation_observations:
        analysis = capture_analysis(
            context.registry, source_root=context.source_snapshot.root,
            helper_cache_dir=context.request.helper_cache_dir,
            languages={v.get("language", "") for v in inventory.values()},
        )
    return InventoryResult(
        analysis_components=analysis if provider_inputs(analysis) is not None else None,
        inventory=inventory,
        statuses=statuses,
        cache_stats=context.cache.stats if context.cache is not None else None,
        extraction_job_plan=extraction_job_plan,
        extractor_registry=dict(context.registry),
        plugin_components=selected_plugin_components,
        producer_plugin_components=producer_plugin_components,
        plugin_lock_path=(
            context.plugin_lock_path if producer_plugin_components else None
        ),
        plugin_lock_hash=(
            context.plugin_lock_hash if producer_plugin_components else None
        ),
        source_snapshot=evaluated_source_snapshot,
        implementation_observations=implementation_observations,
        extraction_cache_hashes=dict(context.raw_bundle_hashes),
        path_outcomes=_inventory_path_outcomes(context, inventory, outcomes_by_language),
        **_python_extraction_sidecars(context, outcomes_by_language, inventory),
    )


def _inventory_path_outcomes(context, inventory, outcomes_by_language) -> dict:
    if not context.request.capture_path_outcomes:
        return {}
    result = {}
    for language, sources in context.source_snapshot.files_by_language.items():
        outcome = outcomes_by_language.get(language)
        reported = outcome.path_outcomes or {} if outcome is not None else {}
        for source in sources:
            path = source.rel_path
            if context.request.only_files is not None and path not in context.request.only_files:
                continue
            if path not in inventory and reported.get(path, {}).get("retained_empty") is True:
                result[path] = {"extraction_state": "no-documentable-content", "reason": "no-documentable-content"}
            elif path in reported:
                result[path] = dict(reported[path])
            elif path in inventory and language != "typescript":
                result[path] = {"extraction_state": "extracted", "reason": "inventory-entry"}
            elif outcome is not None and outcome.state == "failed":
                result[path] = {"extraction_state": "failed", "reason": "extractor-batch-failed", "failure_scope": "extractor-batch"}
            else:
                result[path] = {"extraction_state": "unavailable", "reason": "outcome-not-reported"}
    return result


def _implementation_observations(context: _InventoryBuildContext, outcomes: dict[str, _ExtractionOutcome]) -> dict | None:
    if not context.request.capture_implementation_observations:
        return None
    from .python_implementation import SCHEMA, comparison_id, envelope, producer
    from .source_snapshot import SourceSnapshotMutationError
    outcome = outcomes.get("python")
    builtin = context.registry.get("python") == EXTRACTOR_REGISTRY["python"]
    captured = outcome.implementation_observations if outcome is not None and builtin else None
    if captured is not None and (not isinstance(captured, dict) or captured.get("schema_version") != SCHEMA):
        raise ValueError("implementation sidecar schema is not owned by the captured extractor")
    files = deepcopy(context.python_implementations)
    if isinstance(captured, dict):
        files.update(deepcopy(captured.get("files", {})))
    expected_producer = producer(context.implementation_analysis_hash)
    if set(files) - set(context.source_snapshot.language_paths("python")):
        raise ValueError("implementation sidecar contains unselected source paths")
    for language, selected in context.source_snapshot.files_by_language.items():
        for source in selected:
            path = source.rel_path
            expected = context.source_snapshot.captured_content_hashes.get(path)
            if path in files:
                if files[path]["source_hash"] != expected:
                    raise SourceSnapshotMutationError("implementation_source", "AST source bytes differ from the captured source commitment")
                if files[path]["producer"] != expected_producer:
                    raise ValueError("implementation sidecar producer differs from the issuer-owned analysis capture")
                for row in files[path]["observations"]:
                    evidence = row["evidence"]
                    if evidence["source_hash"] != expected or evidence["coordinate"]["source_path"] != path:
                        raise SourceSnapshotMutationError("implementation_source", "scoped AST observation differs from the captured source commitment")
                    if evidence["producer"] != expected_producer or expected_producer is None or evidence["comparison_id"] != comparison_id(expected_producer):
                        raise ValueError("scoped implementation producer differs from the issuer-owned analysis capture")
                continue
            reason = "unsupported-language" if language != "python" else "unsupported-producer"
            files[path] = {"source_hash": expected, "producer": None, "status": "unavailable", "reason": reason,
                           "observations": [], "bounds": {"total": 1, "returned": 0, "truncated": True,
                                                         "omitted": 1, "reason": reason}}
    return envelope(files)


@observed_phase("sidecar_observations")
def _python_extraction_sidecars(
    context: _InventoryBuildContext,
    outcomes_by_language: dict[str, _ExtractionOutcome],
    inventory: dict,
) -> dict:
    outcome = outcomes_by_language.get("python")
    result = {
        "data_effect_observations": (
            outcome.data_effect_observations if outcome is not None else None
        ),
        "import_observations": (
            outcome.import_observations if outcome is not None else None
        ),
    }
    if (
        context.registry.get("python") != EXTRACTOR_REGISTRY["python"]
        or not context.source_snapshot.language_paths("python")
        or (outcome is not None and outcome.state != "ok")
    ):
        return result
    paths = context.source_snapshot.language_paths("python")
    if context.request.only_files is not None:
        paths = sorted(set(paths).intersection(context.request.only_files))
    if context.request.capture_data_effect_observations and all(
        "data_effects" in context.python_sidecars.get(path, {}) for path in paths
    ):
        result["data_effect_observations"] = data_effect_sidecar(
            deepcopy(record)
            for sidecars in context.python_sidecars.values()
            for record in sidecars.get("data_effects", {}).get("callables", [])
        )
    if context.request.capture_import_observations and all(
        "imports" in context.python_sidecars.get(path, {}) for path in paths
    ):
        result["import_observations"] = import_sidecar(
            deepcopy(record)
            for path, sidecars in context.python_sidecars.items() if path in inventory
            for record in sidecars.get("imports", {}).get("observations", [])
        )
    return result


def _inventory_plugin_state(
    context: _InventoryBuildContext,
    statuses: dict[str, ExtractorStatus],
    inventory: dict,
) -> tuple[tuple[dict, ...], tuple[dict, ...], SourceSnapshot]:
    extractors = _selected_extractor_plugin_components(context, statuses)
    producers = extractors + tuple(
        component
        for component in context.plugin_components
        if component.get("type") in {"diagram_style", "entrypoint_detector"}
    )
    return (
        extractors,
        producers,
        _snapshot_with_plugin_inventory_paths(
            context.source_snapshot,
            inventory,
            extractors,
        ),
    )


def _selected_extractor_plugin_components(
    context: _InventoryBuildContext,
    statuses: dict[str, ExtractorStatus],
) -> tuple[dict, ...]:
    return tuple(
        component
        for component in context.plugin_components
        if component.get("type") == "extractor"
        and isinstance(component.get("language"), str)
        and (status := statuses.get(component["language"])) is not None
        and status.state == "ok"
        and context.registry.get(component["language"]) == component.get("entry_point")
    )


def _snapshot_with_plugin_inventory_paths(
    snapshot: SourceSnapshot,
    inventory: dict,
    components: tuple[dict, ...],
) -> SourceSnapshot:
    if not components:
        return snapshot
    plugin_languages = {str(component["language"]) for component in components}
    try:
        return snapshot.with_captured_inventory_paths(
            source_path
            for source_path, file_data in inventory.items()
            if str(file_data.get("language", "")) in plugin_languages
        )
    except SourceSnapshotError:
        if snapshot.source_selection_policy is not None:
            raise
        # Extract remains backward compatible with virtual plugin records.
        # Knowledge generation will reject any uncommitted source path.
        return snapshot


def _build_extraction_job_plan(
    context: _InventoryBuildContext,
    planning: _InventoryPlanningResult,
) -> ExtractionJobPlan:
    parallel_plan_ids = tuple(
        sorted(plan.language for plan in planning.plans if plan.parallel_safe)
    )
    sequential_plan_ids = tuple(
        sorted(plan.language for plan in planning.plans if not plan.parallel_safe)
    )
    planned_ids = set(parallel_plan_ids) | set(sequential_plan_ids)
    cache_elided_plan_ids = tuple(
        sorted(
            language
            for language, status in planning.status_by_language.items()
            if status.state == "ok" and language not in planned_ids
        )
    )
    if not planning.plans:
        effective_workers = 0
    elif parallel_plan_ids:
        effective_workers = min(context.parallel_jobs, len(parallel_plan_ids))
    else:
        effective_workers = 1
    job_request = context.request.job_request or ExtractionJobRequest.resolved(
        context.parallel_jobs
    )
    return ExtractionJobPlan(
        requested_jobs=job_request.requested_jobs,
        resolved_jobs=context.parallel_jobs,
        eligible_parallel_plans=len(parallel_plan_ids),
        effective_workers=effective_workers,
        parallel_plan_ids=parallel_plan_ids,
        sequential_plan_ids=sequential_plan_ids,
        cache_elided_plan_ids=cache_elided_plan_ids,
    )


def _prepare_inventory_build_context(
    request: InventoryRequest, *, helpers_only: bool = False,
) -> _InventoryBuildContext | None:
    cache = (
        InventoryCache(request.src_dir, request.cache_options)
        if request.cache_options is not None
        else None
    )
    source_snapshot = _source_snapshot_for_inventory_request(request)
    project_plugins_enabled = runtime_project_plugins_enabled(
        source_snapshot.root,
        source_selection_configured=(
            source_snapshot.source_selection_policy is not None
        ),
        source_plugins_only=request.source_plugins_only,
        include_plugins=request.include_plugins,
    )
    if project_plugins_enabled:
        if (
            source_snapshot.source_selection_policy is None
            and not request.source_plugins_only
        ):
            plugin_components, plugin_root = _selected_runtime_plugin_components(
                request.src_dir
            )
            registry = get_extractor_registry()
            parallel_safe_plugin_entry_points = parallel_safe_extractor_entry_points()
        else:
            plugin_components, plugin_root = _configured_runtime_plugin_components(
                request.src_dir
            )
            registry = get_extractor_registry(root=plugin_root)
            parallel_safe_plugin_entry_points = parallel_safe_extractor_entry_points(
                root=plugin_root
            )
        plugin_lock_path, plugin_lock_hash = _captured_plugin_lock(
            request.src_dir,
            plugin_root=plugin_root,
        )
    else:
        registry = dict(EXTRACTOR_REGISTRY)
        plugin_components = ()
        plugin_root = request.src_dir
        plugin_lock_path = None
        plugin_lock_hash = None
        parallel_safe_plugin_entry_points = set()
    registry.update(current_pack().extractors)
    source_file_by_path = _source_files_by_path(source_snapshot)
    current_pack().helper_toolchain.prepare(
        source_snapshot, registry, only_files=request.only_files,
        cache_dir=request.helper_cache_dir,
    )
    if helpers_only:
        return None
    from .analysis_capture import capture_analysis
    selected_paths = set(request.only_files) if request.only_files is not None else None
    captured_analysis = capture_analysis(
        registry, source_root=source_snapshot.root, helper_cache_dir=request.helper_cache_dir,
        languages={language for language, files in source_snapshot.files_by_language.items()
                   if any(selected_paths is None or source.rel_path in selected_paths for source in files)},
    )
    if provider_inputs(captured_analysis) is None:
        captured_analysis = None
    raw_scope = raw_fact_scope(
        source_snapshot, registry, captured_analysis, deep=request.deep, include_empty=request.include_empty,
        include_tests=request.include_tests or (), include_plugins=request.include_plugins,
        source_plugins_only=request.source_plugins_only, capture_path_outcomes=request.capture_path_outcomes,
        retain_empty_paths=request.retain_empty_paths,
    )
    cache_key, cache_files, source_hashes = _load_inventory_cache_state(
        request, source_snapshot, registry, cache, source_file_by_path, raw_scope, captured_analysis
    )
    implementation_analysis_hash = None
    if request.capture_implementation_observations:
        from .python_implementation import analysis_identity
        if registry.get("python") == EXTRACTOR_REGISTRY["python"]:
            implementation_analysis_hash = analysis_identity(captured_analysis)
    implementation_cache_hashes = {}
    extraction_cache_hashes = {}
    local_receipts: frozenset[str] = frozenset()
    if request.implementation_cache_artifacts is not None:
        from llm_wiki_engine.knowledge_artifacts import require_validated_artifacts
        artifacts = require_validated_artifacts(request.implementation_cache_artifacts)
        commitment = artifacts.knowledge.extensions.get("llm-wiki/sync-analysis-v2")
        if isinstance(commitment, Mapping) and commitment.get("schema_version") == "llm-wiki-sync-analysis/v2":
            hashes = commitment.get("implementation_files")
            if isinstance(hashes, Mapping):
                implementation_cache_hashes = hashes
            bundles = commitment.get("extraction_files")
            if isinstance(bundles, Mapping):
                extraction_cache_hashes = bundles
    elif cache_files and not request.capture_implementation_observations:
        assert cache is not None and cache.path is not None
        local_receipts = inventory_trust.read_receipts(source_snapshot.root, cache.path)
    return _InventoryBuildContext(
        request=request,
        source_snapshot=source_snapshot,
        registry=registry,
        parallel_jobs=max(1, int(request.parallel_jobs or 1)),
        cache=cache,
        cache_key=cache_key,
        cache_files=cache_files,
        updated_cache_files={},
        source_file_by_path=source_file_by_path,
        source_hashes=source_hashes,
        parallel_safe_plugin_entry_points=parallel_safe_plugin_entry_points,
        plugin_components=plugin_components,
        plugin_lock_path=plugin_lock_path,
        plugin_lock_hash=plugin_lock_hash,
        plugin_root=plugin_root,
        raw_scope=raw_scope,
        local_receipts=local_receipts,
        captured_analysis=captured_analysis,
        implementation_analysis_hash=implementation_analysis_hash,
        implementation_cache_hashes=implementation_cache_hashes,
        extraction_cache_hashes=extraction_cache_hashes,
    )


def prepare_inventory_helpers(request: InventoryRequest) -> None:
    """Apply the same validated source/plugin selection before an earlier capture.

    This barrier does not extract files or read/write the inventory cache. It
    lets owning workflows pin their helpers before computing other cache keys.
    """
    from dataclasses import replace
    from .helper_runtime import current_helper_operation
    if current_helper_operation() is None:
        return
    _prepare_inventory_build_context(replace(
        request, cache_options=None, capture_implementation_observations=False,
        implementation_cache_artifacts=None,
    ), helpers_only=True)


def _source_snapshot_for_inventory_request(
    request: InventoryRequest,
) -> SourceSnapshot:
    if request.source_snapshot is None:
        return build_source_snapshot(
            request.src_dir,
            only_files=request.only_files,
            include_tests=request.include_tests,
            source_selection=request.source_selection,
        )

    snapshot = request.source_snapshot
    requested_root = Path(request.src_dir).resolve()
    if snapshot.root.resolve() != requested_root:
        raise SourceSelectionError(
            "source_snapshot",
            "root must match the inventory request source root",
        )
    if request.source_selection is None:
        return snapshot

    requested_policy = resolve_source_selection(
        requested_root,
        request.source_selection,
    )
    requested_identity = (
        requested_policy.identity if requested_policy is not None else None
    )
    if requested_identity != snapshot.source_selection_identity:
        raise SourceSelectionError(
            "source_selection",
            "does not match the supplied source snapshot selection identity",
        )
    return snapshot


def _filter_selected_inventory(
    source_snapshot: SourceSnapshot,
    inventory: dict,
) -> dict:
    policy = source_snapshot.source_selection_policy
    if policy is None:
        return inventory
    return {
        source_path: value
        for source_path, value in inventory.items()
        if source_path in source_snapshot.selected_regular_paths
    }


def _captured_plugin_lock(
    source_root: str | Path,
    *,
    plugin_root: str | Path = ".",
) -> tuple[str | None, str | None]:
    """Capture the exact applicable project-local plugin lock without leaking it."""

    path = lock_path(plugin_root)
    if not path.is_file():
        return None, None
    try:
        content = path.read_bytes()
        relative_path = (
            path.resolve().relative_to(Path(source_root).resolve()).as_posix()
        )
    except (OSError, ValueError):
        return None, None
    return (
        relative_path,
        f"sha256:{hashlib.sha256(content).hexdigest()}",
    )


def _selected_runtime_plugin_components(
    source_root: str | Path,
) -> tuple[tuple[dict, ...], str | Path]:
    """Mirror source-root-first documentation-hook selection without loading it."""

    ambient = tuple(iter_components())
    source = (
        ambient
        if Path(source_root).resolve() == Path.cwd().resolve()
        else tuple(iter_components(root=source_root))
    )
    extractors = tuple(
        component for component in ambient if component.get("type") == "extractor"
    )
    generation: list[dict] = []
    source_selected = False
    for component_type in ("diagram_style", "entrypoint_detector"):
        primary = [
            component for component in source if component.get("type") == component_type
        ]
        fallback = [
            component
            for component in ambient
            if component.get("type") == component_type
        ]
        selected = primary or fallback
        generation.extend(selected)
        source_selected = source_selected or bool(primary)
    return extractors + tuple(generation), (source_root if source_selected else ".")


def _configured_runtime_plugin_components(
    source_root: str | Path,
) -> tuple[tuple[dict, ...], str | Path]:
    """Use only plugins installed in the configured source boundary."""

    components = tuple(
        component
        for component in iter_components(root=source_root)
        if component.get("type")
        in {"extractor", "diagram_style", "entrypoint_detector"}
    )
    return components, source_root


def _source_files_by_path(source_snapshot: SourceSnapshot) -> dict[str, SourceFile]:
    return {
        source_file.rel_path: source_file
        for source_files in source_snapshot.files_by_language.values()
        for source_file in source_files
    }


def _load_inventory_cache_state(
    request: InventoryRequest,
    source_snapshot: SourceSnapshot,
    registry: dict[str, str],
    cache: InventoryCache | None,
    source_file_by_path: dict[str, SourceFile],
    raw_scope: str,
    analysis: dict | None,
) -> tuple[dict | None, dict[str, dict], dict[str, str]]:
    if (cache is None or not cache.enabled or request.only_files is not None
            or source_snapshot.only_files is not None or request.capture_path_outcomes
            or not uses_default_pack()):
        return None, {}, {}
    if analysis is None:
        cache.stats.status = "invalid"
        cache.stats.load_error = "Unknown analysis identity. Extracting fresh inventory."
        return None, {}, {}

    cache_key = build_inventory_cache_key(
        request.src_dir,
        source_snapshot,
        deep=request.deep,
        include_empty=request.include_empty,
        extractor_registry=registry,
        helper_cache_dir=request.helper_cache_dir,
    )
    if cache_key is None:
        cache.stats.status = "unqualified-helper"
        return None, {}, {}
    required = {"agent-wiki-cli", "llm-wiki/extractor/infrastructure"} | {
        "llm-wiki/extractor/" + language for language, files in source_snapshot.files_by_language.items()
        if files and registry.get(language) == EXTRACTOR_REGISTRY.get(language)
    }
    if not required.issubset(analysis):
        cache.stats.status = "invalid"
        cache.stats.load_error = "Incomplete analysis identity. Extracting fresh inventory."
        return None, {}, {}
    cache_key["raw_scope"] = raw_scope
    cache_files = cache.load(cache_key)
    cache.stats.deleted = len(set(cache_files) - set(source_file_by_path))
    source_hashes = source_snapshot.hashes_for(source_file_by_path)
    return cache_key, cache_files, source_hashes


def _plan_inventory_extractions(
    context: _InventoryBuildContext,
) -> _InventoryPlanningResult:
    status_by_language: dict[str, ExtractorStatus] = {}
    cached_by_language: dict[str, dict] = {}
    plans: list[_ExtractionPlan] = []

    for language, entry_point in context.registry.items():
        plan = _plan_language_extraction(
            context, language, entry_point, status_by_language, cached_by_language
        )
        if plan is not None:
            plans.append(plan)

    return _InventoryPlanningResult(plans, status_by_language, cached_by_language)


def _plan_language_extraction(
    context: _InventoryBuildContext,
    language: str,
    entry_point: str,
    status_by_language: dict[str, ExtractorStatus],
    cached_by_language: dict[str, dict],
) -> _ExtractionPlan | None:
    extensions = current_pack().classifier.source_kinds().get(language)
    if extensions is None and entry_point == EXTRACTOR_REGISTRY.get(language):
        # A built-in extractor only reads files the active pack classifies.
        status_by_language[language] = ExtractorStatus(language, "skipped", 0)
        return None
    if extensions is not None:
        source_files = context.source_snapshot.language_paths(language)
        if context.request.only_files is not None:
            requested = set(context.request.only_files)
            source_files = [path for path in source_files if path in requested]
    elif context.source_snapshot.source_selection_policy is not None:
        source_files = sorted(context.source_snapshot.selected_regular_paths)
        if context.request.only_files is not None:
            requested = set(context.request.only_files)
            source_files = [path for path in source_files if path in requested]
    else:
        source_files = None
    if extensions is not None and not source_files:
        status_by_language[language] = ExtractorStatus(language, "skipped", 0)
        return None

    files_found = len(source_files or [])
    if extensions is None and source_files is None and context.request.only_files:
        files_found = len(context.request.only_files)

    is_builtin = extensions is not None and entry_point == EXTRACTOR_REGISTRY.get(
        language
    )
    cached_by_language.setdefault(language, {})
    fresh_source_files = (
        _fresh_inventory_source_files(
            context, language, source_files, cached_by_language
        )
        if _can_use_inventory_cache(context, is_builtin)
        else list(source_files or [])
    )
    if _can_use_inventory_cache(context, is_builtin) and not fresh_source_files:
        status_by_language[language] = ExtractorStatus(language, "ok", files_found)
        return None

    return _ExtractionPlan(
        language=language,
        entry_point=entry_point,
        is_builtin=is_builtin,
        parallel_safe=(
            is_builtin or entry_point in context.parallel_safe_plugin_entry_points
        ),
        source_files=source_files,
        fresh_source_files=fresh_source_files,
        files_found=files_found,
        kwargs=_build_extraction_kwargs(
            context, language, is_builtin, fresh_source_files
        ),
        plugin_root=(
            str(Path(context.plugin_root).resolve())
            if (
                context.request.source_plugins_only
                or context.source_snapshot.source_selection_policy is not None
            )
            and not is_builtin
            and any(
                component.get("entry_point") == entry_point
                for component in context.plugin_components
            )
            else None
        ),
    )


def _can_use_inventory_cache(context: _InventoryBuildContext, is_builtin: bool) -> bool:
    return (
        is_builtin
        and uses_default_pack()
        and context.cache is not None
        and context.cache.enabled
        and context.cache_key is not None
        and not context.request.capture_path_outcomes
    )


def _fresh_inventory_source_files(
    context: _InventoryBuildContext,
    language: str,
    source_files: list[str] | None,
    cached_by_language: dict[str, dict],
) -> list[str]:
    from ..extractors.python_bindings import valid_python_constructor_facts
    fresh_source_files: list[str] = []
    cache = context.cache
    if cache is None:
        return list(source_files or [])

    for rel_path in source_files or []:
        source_file = context.source_file_by_path[rel_path]
        file_hash = context.source_hashes.get(rel_path)
        cached_entry = context.cache_files.get(rel_path)
        if file_hash is None or cached_entry is None:
            cache.stats.misses += 1
            fresh_source_files.append(rel_path)
            continue
        if (is_valid_cache_entry(cached_entry, source_file, file_hash)
                and _verified_raw_entry(context, rel_path, cached_entry)) and (
            language != "python"
            or ((context.registry.get("python") != EXTRACTOR_REGISTRY["python"]
                 or valid_python_constructor_facts(cached_entry["inventory"], require_capability=context.request.deep))
            and valid_cached_sidecars(
                cached_entry.get("python_observations"),
                rel_path,
                cached_entry["inventory"],
                effects=context.request.capture_data_effect_observations,
                imports=context.request.capture_import_observations,
            ) and _valid_cached_implementation(context, rel_path, cached_entry, file_hash))
        ):
            cache.stats.hits += 1
            _record_cached_inventory_entry(
                context, cached_by_language, language, rel_path, cached_entry
            )
            continue
        _record_stale_cache_entry(cache, cached_entry, file_hash, language)
        fresh_source_files.append(rel_path)

    return fresh_source_files


def _verified_raw_entry(context: _InventoryBuildContext, path: str, entry: dict) -> bool:
    """Verify *before* processing any writable inventory or sidecar values."""
    if entry.get("scope") != context.raw_scope:
        return False
    try:
        digest = extraction_bundle_hash(entry)
    except (ValueError, TypeError, RecursionError):
        return False
    if context.request.capture_implementation_observations or context.request.implementation_cache_artifacts is not None:
        return context.extraction_cache_hashes.get(path) == digest
    return digest in context.local_receipts


def _valid_cached_implementation(context, path, entry, source_hash):
    if not context.request.capture_implementation_observations:
        return True
    from .python_implementation import producer, comparison_id
    from llm_wiki_engine.knowledge_evidence import hash_json
    row = entry.get("python_implementation")
    committed_hash = context.implementation_cache_hashes.get(path)
    if not isinstance(row, dict) or not isinstance(committed_hash, str):
        return False
    expected_producer = producer(context.implementation_analysis_hash)
    try:
        if (hash_json(row) != committed_hash or row["source_hash"] != source_hash
                or row["producer"] != expected_producer):
            return False
        from .implementation_evidence import _row
        for observation in row["observations"]:
            evidence = _row(observation)["evidence"]
            if (evidence["source_hash"] != source_hash or evidence["coordinate"]["source_path"] != path
                    or evidence["producer"] != expected_producer or expected_producer is None
                    or evidence["comparison_id"] != comparison_id(expected_producer)):
                return False
    except (KeyError, TypeError, ValueError, RecursionError):
        return False
    return True


def _record_cached_inventory_entry(
    context: _InventoryBuildContext,
    cached_by_language: dict[str, dict],
    language: str,
    rel_path: str,
    cached_entry: dict,
) -> None:
    raw_inventory = cached_entry.get("inventory", {})
    if raw_inventory:
        cached_by_language[language][rel_path] = deepcopy(raw_inventory)
    context.updated_cache_files[rel_path] = cached_entry
    requested = dict(cached_entry)
    if language == "python":
        implementation = cached_entry.get("python_implementation")
        if context.request.capture_implementation_observations and isinstance(implementation, dict):
            context.python_implementations[rel_path] = deepcopy(implementation)
        else:
            requested.pop("python_implementation", None)
        sidecars = cached_entry.get("python_observations")
        selected = deepcopy(sidecars) if isinstance(sidecars, dict) else {}
        if not context.request.capture_data_effect_observations:
            selected.pop("data_effects", None)
        if not context.request.capture_import_observations:
            selected.pop("imports", None)
        context.python_sidecars[rel_path] = requested["python_observations"] = selected
    context.raw_bundle_hashes[rel_path] = extraction_bundle_hash(requested)


def _record_stale_cache_entry(
    cache: InventoryCache, cached_entry: dict, file_hash: str, language: str
) -> None:
    cached_hash = cached_entry.get("hash") if isinstance(cached_entry, dict) else None
    if cached_hash != file_hash:
        cache.stats.changed += 1
    elif language in METADATA_ONLY_LANGUAGES and "inventory" not in cached_entry:
        cache.stats.misses += 1
    else:
        cache.stats.stale += 1


def _build_extraction_kwargs(
    context: _InventoryBuildContext,
    language: str,
    is_builtin: bool,
    fresh_source_files: list[str],
) -> dict:
    kwargs = {
        "src_dir": context.request.src_dir,
        "only_files": (
            fresh_source_files
            if context.source_snapshot.source_selection_policy is not None
            else context.request.only_files
        ),
        "deep": context.request.deep,
    }
    if is_builtin:
        kwargs = _build_builtin_extraction_kwargs(context, language, fresh_source_files)
    elif pack_extractor(language, context.registry.get(language, "")):
        # A pack extractor reads exactly the files the pack classified.
        kwargs["only_files"] = list(fresh_source_files)
    if language == "python":
        kwargs["include_empty"] = context.request.include_empty
        if is_builtin:
            kwargs["defer_inventory_model_kinds"] = True
            # Keep parser-qualified sparse records in the per-file cache. The
            # merged importers decide which of them belong in the inventory.
            kwargs["include_empty"] = context.request.include_empty or context.request.deep
            if context.request.capture_path_outcomes:
                kwargs["diagnostics"] = True
            if context.request.retain_empty_paths:
                kwargs["retain_empty_paths"] = context.request.retain_empty_paths
        if is_builtin and context.request.capture_data_effect_observations:
            kwargs["capture_data_effect_observations"] = (
                context.request.capture_data_effect_observations
            )
        if is_builtin and context.request.capture_import_observations:
            kwargs["capture_import_observations"] = (
                context.request.capture_import_observations
            )
        if is_builtin and context.request.capture_implementation_observations:
            kwargs["capture_implementation_observations"] = True
            kwargs["implementation_analysis_hash"] = context.implementation_analysis_hash
    return kwargs


def _build_builtin_extraction_kwargs(
    context: _InventoryBuildContext, language: str, fresh_source_files: list[str]
) -> dict:
    src_dir = str(context.request.src_dir)
    if language == "go":
        return {
            "src_dir": GoExtractionRequest(
                src_dir=src_dir,
                only_files=context.request.only_files,
                deep=context.request.deep,
                source_files=fresh_source_files,
                diagnostics=context.request.capture_path_outcomes,
                helper_cache_dir=_inventory_helper_cache_dir(context.request),
                include_tests=context.request.include_tests,
                defer_receiver_attachment=True,
            ),
        }
    if language == "rust":
        return {
            "src_dir": RustExtractionRequest(
                src_dir=src_dir,
                only_files=context.request.only_files,
                deep=context.request.deep,
                source_files=fresh_source_files,
                diagnostics=context.request.capture_path_outcomes,
                helper_cache_dir=_inventory_helper_cache_dir(context.request),
            ),
        }
    if language == "haskell":
        return {
            "src_dir": HaskellExtractionRequest(
                src_dir=src_dir,
                only_files=context.request.only_files,
                deep=context.request.deep,
                source_files=fresh_source_files,
                diagnostics=context.request.capture_path_outcomes,
                helper_cache_dir=_inventory_helper_cache_dir(context.request),
            ),
        }
    kwargs = {
        "src_dir": src_dir,
        "only_files": context.request.only_files,
        "deep": context.request.deep,
        "source_files": fresh_source_files,
    }
    if language == "typescript":
        kwargs["helper_cache_dir"] = _inventory_helper_cache_dir(context.request)
        if context.request.include_empty and context.request.capture_path_outcomes:
            kwargs["include_empty"] = True
        if context.request.retain_empty_paths:
            kwargs["retain_empty_paths"] = context.request.retain_empty_paths
        if context.request.capture_path_outcomes:
            kwargs["diagnostics"] = True
    return kwargs


def _inventory_helper_cache_dir(request: InventoryRequest) -> str | None:
    from .helper_runtime import current_helper_operation
    operation = current_helper_operation()
    return (request.helper_cache_dir if request.helper_cache_dir is not None
            else operation.cache_dir if operation is not None else None)


def _run_inventory_plans(
    plans: list[_ExtractionPlan], parallel_jobs: int
) -> dict[str, _ExtractionOutcome]:
    parallel_safe_plans = [plan for plan in plans if plan.parallel_safe]
    sequential_plans = [plan for plan in plans if not plan.parallel_safe]
    outcomes_by_language: dict[str, _ExtractionOutcome] = {}

    _run_parallel_safe_inventory_plans(
        parallel_safe_plans, parallel_jobs, outcomes_by_language
    )
    for plan in sequential_plans:
        outcome = _run_extraction_plan(plan, fresh_instance=False)
        outcomes_by_language[outcome.language] = outcome
    return outcomes_by_language


def _run_parallel_safe_inventory_plans(
    parallel_safe_plans: list[_ExtractionPlan],
    parallel_jobs: int,
    outcomes_by_language: dict[str, _ExtractionOutcome],
) -> None:
    if parallel_jobs > 1 and len(parallel_safe_plans) > 1:
        progress = current_progress()
        max_workers = min(parallel_jobs, len(parallel_safe_plans))
        try:
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                for outcome in executor.map(
                    lambda item: item[0].run(
                        with_progress, progress, _run_extraction_plan,
                        item[1], fresh_instance=True,
                    ),
                    [(copy_context(), plan) for plan in parallel_safe_plans],
                ):
                    outcomes_by_language[outcome.language] = outcome
        except (MemoryError, OSError, RuntimeError) as exc:
            message = format_resource_failure(exc, executor_start=True)
            for plan in parallel_safe_plans:
                outcomes_by_language[plan.language] = _ExtractionOutcome(
                    plan.language,
                    "failed",
                    plan.files_found,
                    {},
                    message,
                )
        return

    use_fresh_instances = parallel_jobs > 1
    for plan in parallel_safe_plans:
        outcome = _run_extraction_plan(plan, fresh_instance=use_fresh_instances)
        outcomes_by_language[outcome.language] = outcome


def _collect_inventory_outcomes(
    context: _InventoryBuildContext,
    planning: _InventoryPlanningResult,
    outcomes_by_language: dict[str, _ExtractionOutcome],
) -> dict[str, dict]:
    extracted_by_language: dict[str, dict] = {}
    for plan in planning.plans:
        outcome = outcomes_by_language[plan.language]
        if outcome.state == "failed":
            planning.status_by_language[plan.language] = ExtractorStatus(
                plan.language, "failed", outcome.files_found, outcome.message
            )
            if not context.request.capture_path_outcomes:
                continue
            extracted_by_language[plan.language] = outcome.extracted
            continue
        # Normalize all built-ins consistently, even when reuse is disabled.
        extracted = _as_served_from_cache(outcome.extracted) if plan.is_builtin else outcome.extracted
        extracted_by_language[plan.language] = extracted
        if plan.language == "python" and plan.is_builtin:
            context.python_sidecars.update(
                cache_representation(
                    partition_sidecars(
                        outcome.data_effect_observations,
                        outcome.import_observations,
                        plan.fresh_source_files,
                    )
                )
            )
            if isinstance(outcome.implementation_observations, dict):
                context.python_implementations.update(
                    cache_representation(outcome.implementation_observations.get("files", {}))
                )
        _update_inventory_cache_entries(context, plan, extracted, outcome.path_outcomes)
        limitation = ""
        if context.request.deep and plan.is_builtin and plan.language == "rust":
            batches = len(chunk_source_files_for_cli(plan.fresh_source_files))
            if batches > 1:
                limitation = (
                    f"Rust method ownership is incomplete across {batches} helper batches. "
                    "Methods are linked only within each batch."
                )
                emit(f"Warning: {limitation}", stream="stderr")
        planning.status_by_language[plan.language] = ExtractorStatus(
            plan.language, "ok", outcome.files_found, limitation
        )
    return extracted_by_language


_RESTAMPED_INVENTORY_KEYS = ("package", "python_import_scope")


def _as_served_from_cache(extracted: dict) -> dict:
    """Give freshly extracted files the form the extraction cache serves.

    The package and import-scope keys are left out, as they are in a cache
    entry: the merge stamps them again on every file.
    """
    served: dict = {}
    for rel_path, entry in extracted.items():
        if isinstance(entry, dict):
            entry = cache_representation(
                {key: value for key, value in entry.items() if key not in _RESTAMPED_INVENTORY_KEYS}
            )
        served[rel_path] = entry
    return served


def _update_inventory_cache_entries(
    context: _InventoryBuildContext, plan: _ExtractionPlan, extracted: dict, outcomes: dict | None
) -> None:
    if not plan.is_builtin:
        return
    persist = _can_use_inventory_cache(context, plan.is_builtin)
    cache = context.cache
    if cache is not None:
        cache.stats.fresh_extracted += len(plan.fresh_source_files)
    if not context.captured_analysis or "llm-wiki/extractor/" + plan.language not in context.captured_analysis:
        return
    for rel_path in plan.fresh_source_files:
        source_file = context.source_file_by_path[rel_path]
        # Logical commitments describe captured analysis, independently of cache
        # I/O. Preview hashes come from the snapshot, never a cache probe/read.
        file_hash = context.source_snapshot.captured_content_hashes.get(rel_path)
        if file_hash is None:
            continue
        # A successful batch may still omit a file after a read, decode or
        # syntax error. Never attest that omission as an empty module.
        outcome = (outcomes or {}).get(rel_path)
        if plan.language == "typescript" and outcome is None:
            # A legacy helper may return a recovery AST without syntax
            # diagnostics. Preserve change tracking, never certify the AST.
            if persist and rel_path in extracted:
                metadata = make_cache_entry(source_file, file_hash, {})
                del metadata["inventory"]
                context.updated_cache_files[rel_path] = metadata
            continue
        if rel_path not in extracted:
            if (plan.language not in {"python", "typescript"} or not isinstance(outcome, dict)
                    or outcome.get("extraction_state") != "no-documentable-content"
                    or (outcome.get("reason") != "no-documentable-content"
                        and not (plan.language == "python" and outcome.get("reason") == "module-alias"))):
                continue
        elif (not isinstance(extracted[rel_path], dict)
              or not all(isinstance(extracted[rel_path].get(key), list) for key in ("classes", "functions"))
              or (outcome is not None and (not isinstance(outcome, dict)
                                          or outcome.get("extraction_state") != "extracted"
                                          or outcome.get("reason") != "inventory-entry"))):
            continue
        raw_entry = deepcopy(extracted.get(rel_path, {}))
        if raw_entry:
            raw_entry.pop("package", None)
            raw_entry.pop("python_import_scope", None)
        entry = make_cache_entry(
            source_file, file_hash, raw_entry
        )
        entry["scope"] = context.raw_scope
        if plan.language == "python":
            entry["python_observations"] = deepcopy(
                context.python_sidecars.get(rel_path, {})
            )
            if rel_path in context.python_implementations:
                entry["python_implementation"] = deepcopy(context.python_implementations[rel_path])
        context.raw_bundle_hashes[rel_path] = extraction_bundle_hash(entry)
        if persist:
            if plan.language not in LOCAL_FACT_LANGUAGES:
                # Track edits and deletions without persisting linked facts.
                del entry["inventory"]
            context.updated_cache_files[rel_path] = entry


def _merge_inventory_results(
    context: _InventoryBuildContext,
    cached_by_language: dict[str, dict],
    extracted_by_language: dict[str, dict],
) -> dict:
    inventory: dict = {}
    for language in context.registry:
        _merge_language_inventory(
            inventory,
            context.source_snapshot.language_paths(language),
            cached_by_language.get(language, {}),
            extracted_by_language.get(language, {}),
        )
    packages = discover_packages(
        str(context.request.src_dir), source_snapshot=context.source_snapshot
    )
    stamp_inventory_packages(
        inventory,
        packages,
        source_paths=context.source_snapshot.language_paths("python"),
        project_root=context.source_snapshot.root,
    )
    stamp_go_import_scopes(inventory, context.source_snapshot)
    if context.request.deep and context.registry.get("go") == EXTRACTOR_REGISTRY.get("go"):
        attach_go_receiver_methods(inventory)
    if context.registry.get("python") == EXTRACTOR_REGISTRY["python"]:
        from ..extractors.python_contracts import finalize_inventory_model_kinds

        python_inventory = {
            path: entry
            for path, entry in inventory.items()
            if entry.get("language") == "python"
        }
        if context.request.deep and not context.request.include_empty:
            for path in _unreferenced_python_modules(python_inventory, context.request.retain_empty_paths):
                del python_inventory[path]
                del inventory[path]
        resolver = build_module_path_resolver(python_inventory)
        finalize_inventory_model_kinds(
            python_inventory, module_candidates=resolver.candidates
        )
    return inventory


def _unreferenced_python_modules(inventory: dict, retain_empty_paths: tuple[str, ...]) -> set[str]:
    """Retain a sparse module only when reachable from a selected Python from-import."""
    sparse = {path for path, entry in inventory.items() if entry.get("empty_module") is True}
    pending = sparse.difference(retain_empty_paths)
    if not pending:
        return pending
    resolver = build_module_path_resolver(inventory)
    sources = list(inventory.keys() - pending)
    while sources:
        importer = sources.pop()
        for record in inventory[importer].get("imports", ()):
            if record.get("type") != "from" or record["name"] == "*":
                continue
            children = resolver.from_import_children(record["module"], record["name"], importer)
            retained = pending.intersection(children)
            pending.difference_update(retained)
            sources.extend(retained)
    return pending


def _ordered_inventory_statuses(
    registry: dict[str, str], status_by_language: dict[str, ExtractorStatus]
) -> dict[str, ExtractorStatus]:
    return {
        language: status_by_language[language]
        for language in registry
        if language in status_by_language
    }


def _save_inventory_cache(
    context: _InventoryBuildContext, statuses: dict[str, ExtractorStatus]
) -> None:
    cache = context.cache
    if cache is None or not cache.enabled or context.cache_key is None:
        return

    cache.finalize_lookup_status()
    if any(status.state == "failed" for status in statuses.values()):
        return
    if not source_snapshot_inputs_match_current_files(context.source_snapshot):
        from .source_snapshot import SourceSnapshotMutationError
        raise SourceSnapshotMutationError("inventory", "source changed during inventory capture")
    if _should_save_inventory_cache(cache):
        cache.save(context.cache_key, context.updated_cache_files)
        if (cache.stats.saved_entries and cache.path is not None
                and not context.request.capture_implementation_observations
                and context.request.implementation_cache_artifacts is None):
            hashes = {extraction_bundle_hash(entry) for entry in context.updated_cache_files.values()
                      if "inventory" in entry}
            if hashes and not inventory_trust.write_receipts(context.source_snapshot.root, cache.path, hashes):
                cache.stats.load_error = "Local receipts unavailable. Future reads may need fresh extraction."


def _should_save_inventory_cache(cache: InventoryCache) -> bool:
    return (
        cache.options.rebuild
        or bool(cache.stats.misses)
        or bool(cache.stats.changed)
        or bool(cache.stats.stale)
        or bool(cache.stats.deleted)
        or bool(cache.stats.fresh_extracted)
    )


def get_inventory(
    src_dir,
    deep=False,
    only_files=None,
    include_empty=False,
    *,
    source_selection: str | Path | None = None,
):
    """Backward-compatible inventory API returning only the inventory dict."""
    return get_inventory_result(
        InventoryRequest(
            src_dir=src_dir,
            deep=deep,
            only_files=only_files,
            include_empty=include_empty,
            source_selection=source_selection,
        )
    ).inventory


def ensure_complete_inventory(result: InventoryResult) -> bool:
    """Return True when all extractors that had matching source files succeeded."""
    return not result.failed


def infer_language_from_path(filepath: str) -> str | None:
    return current_pack().classifier.inventory_language(filepath)


def languages_with_source(
    src_dir: str,
    only_files: list[str] | None = None,
    *,
    source_selection: str | Path | None = None,
) -> set[str]:
    snapshot = build_source_snapshot(
        src_dir,
        only_files=only_files,
        source_selection=source_selection,
    )
    return {
        language
        for language, source_files in snapshot.files_by_language.items()
        if source_files
    }


def _inventory_or_exit(
    src_dir: str,
    *,
    deep: bool = False,
    only_files=None,
    include_empty: bool = False,
    source_selection: str | Path | None = None,
) -> dict:
    result = get_inventory_result(
        InventoryRequest(
            src_dir=src_dir,
            deep=deep,
            only_files=only_files,
            include_empty=include_empty,
            source_selection=source_selection,
        )
    )
    if result.failed:
        print_inventory_failures(result)
        sys.exit(1)
    return result.inventory


def _git_changed_files(
    src_dir: str,
) -> list[str] | None:
    """Return files changed in the last commit, relative to *src_dir*.

    Returns None if git is unavailable or there are no commits.
    """
    try:
        repository = current_host().run(
            ["git", "rev-parse", "--show-toplevel"],
            input="",
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
            cwd=src_dir,
        )
        git_root = Path(repository.stdout.strip()).resolve()
        source_root = Path(src_dir).resolve()
        try:
            source_prefix_path = source_root.relative_to(git_root)
        except ValueError as exc:
            raise SourceSnapshotError(
                "source_root",
                "must be contained by the Git repository used for changed-file "
                "selection",
            ) from exc
        source_prefix = (
            ""
            if source_prefix_path.as_posix() == "."
            else source_prefix_path.as_posix()
        )
        result = current_host().run(
            ["git", "diff", "--name-status", "-z", "HEAD~1..HEAD"],
            input="",
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
            cwd=src_dir,
        )
        repository_paths = _git_name_status_paths(result.stdout)
        paths = []
        for repository_path in repository_paths:
            if source_prefix:
                prefix = source_prefix + "/"
                if not repository_path.startswith(prefix):
                    continue
                path = repository_path[len(prefix) :]
            else:
                path = repository_path
            if path:
                paths.append(path)
        # Return every path in source-root coordinates.  Policy, ignore, global
        # exclusions, and selection-control changes are composed later against
        # one fully evaluated SourceSnapshot.  Filtering here would discard an
        # ancestor .gitignore or an out-of-include profile before it can trigger
        # the required full re-evaluation.
        return paths
    except (
        subprocess.CalledProcessError,
        subprocess.TimeoutExpired,
        FileNotFoundError,
        HostCapabilityError,
    ):
        return None


def _git_name_status_paths(output: str) -> list[str]:
    """Decode NUL-delimited name-status output, retaining both rename sides."""

    tokens = output.split("\0")
    if tokens and tokens[-1] == "":
        tokens.pop()
    paths: list[str] = []
    index = 0
    while index < len(tokens):
        status = tokens[index]
        index += 1
        if not status or status[0] not in "ACDMRTUXB":
            raise SourceSnapshotError(
                "git_diff",
                "returned malformed name-status output",
            )
        path_count = 2 if status[0] in "RC" else 1
        if index + path_count > len(tokens):
            raise SourceSnapshotError(
                "git_diff",
                "returned truncated name-status output",
            )
        for path in tokens[index : index + path_count]:
            if not path:
                raise SourceSnapshotError(
                    "git_diff",
                    "returned an empty changed path",
                )
            if path not in paths:
                paths.append(path)
        index += path_count
    return paths


def _snapshot_path_is_selection_input(
    snapshot: SourceSnapshot,
    path: str,
) -> bool:
    if "selection" in snapshot.captured_input_kinds.get(path, ()):
        return True
    policy = snapshot.source_selection_policy
    if policy is None:
        return False
    if path == policy.path:
        return True
    if Path(path).name != ".gitignore":
        return False
    parent = Path(path).parent.as_posix()
    try:
        return selection_may_contain_path(
            policy,
            "" if parent == "." else parent,
        )
    except SourceSelectionError:
        return False


def _partition_snapshot_git_changes(
    changed: Iterable[str],
    snapshot: SourceSnapshot,
) -> tuple[list[str], bool]:
    """Return selected source changes and whether a selection boundary changed."""
    policy = snapshot.source_selection_policy
    if policy is None:
        return list(changed), False
    selected: list[str] = []
    boundary_changed = False
    for path in changed:
        if _snapshot_path_is_selection_input(snapshot, path):
            boundary_changed = True
            continue
        try:
            if (
                snapshot.path_is_effectively_selected(path)
                and path != snapshot.source_selection_path
            ):
                selected.append(path)
        except SourceSelectionError:
            continue
    return selected, boundary_changed


def filter_source_diff(
    diff_text: str,
    selection_policy: SourceSelectionPolicy | None,
    *,
    retained_roots: Iterable[str] = (),
    source_snapshot: SourceSnapshot | None = None,
) -> str:
    """Drop configured-policy diff blocks that could disclose deselected files."""

    if source_snapshot is not None:
        selection_policy = source_snapshot.source_selection_policy
    if selection_policy is None or not diff_text:
        return diff_text
    requested_retained_roots = tuple(retained_roots)
    retained = tuple(
        root.strip("/")
        for root in requested_retained_roots
        if root.strip("/")
    )
    source_prefix: str | None = None
    if source_snapshot is not None:
        try:
            repository = current_host().run(
                ["git", "rev-parse", "--show-toplevel"],
                input="",
                capture_output=True,
                text=True,
                check=True,
                timeout=15,
                cwd=source_snapshot.root,
            )
            repository_root = Path(repository.stdout.strip()).resolve()
            prefix_path = source_snapshot.root.resolve().relative_to(repository_root)
            source_prefix = (
                "" if prefix_path.as_posix() == "." else prefix_path.as_posix()
            )
            retained = _repository_relative_retained_roots(
                requested_retained_roots,
                repository_root=repository_root,
            )
        except (
            OSError,
            ValueError,
            subprocess.CalledProcessError,
            subprocess.TimeoutExpired,
        ):
            # A configured diff cannot be safely interpreted without proving its
            # Git coordinate system.  In particular, a local wiki path must not
            # become an alias for the same spelling in an external source repo.
            return ""
    blocks: list[list[str]] = []
    current: list[str] = []
    for line in diff_text.splitlines(keepends=True):
        if line.startswith("diff --git "):
            if current:
                blocks.append(current)
            current = [line]
        elif current:
            current.append(line)
    if current:
        blocks.append(current)

    selected_blocks = [
        block
        for block in blocks
        if _diff_block_is_selected(
            block,
            selection_policy,
            retained,
            source_snapshot=source_snapshot,
            source_prefix=source_prefix,
        )
    ]
    return "".join(line for block in selected_blocks for line in block)


def _repository_relative_retained_roots(
    retained_roots: Iterable[str],
    *,
    repository_root: Path,
) -> tuple[str, ...]:
    """Translate real retained paths into the source Git coordinate system."""

    normalized: list[str] = []
    for root in retained_roots:
        if not root.strip("/"):
            continue
        candidate = Path(root)
        if not candidate.is_absolute():
            candidate = Path.cwd() / candidate
        try:
            relative = candidate.resolve().relative_to(repository_root)
        except (OSError, ValueError):
            continue
        relative_text = relative.as_posix().strip("/")
        if relative_text:
            normalized.append(relative_text)
    return tuple(dict.fromkeys(normalized))


def _diff_block_is_selected(
    block: list[str],
    policy: SourceSelectionPolicy,
    retained_roots: tuple[str, ...],
    *,
    source_snapshot: SourceSnapshot | None,
    source_prefix: str | None,
) -> bool:
    paths = _git_diff_block_paths(block)
    if not paths:
        return False
    try:
        for repository_path in paths:
            if any(
                repository_path == root
                or repository_path.startswith(root + "/")
                for root in retained_roots
            ):
                continue
            source_path = repository_path
            if source_prefix:
                prefix = source_prefix + "/"
                if not repository_path.startswith(prefix):
                    return False
                source_path = repository_path[len(prefix) :]
            if source_snapshot is not None and _snapshot_path_is_selection_input(
                source_snapshot,
                source_path,
            ):
                continue
            if source_snapshot is not None:
                if (
                    source_snapshot.path_is_effectively_selected(source_path)
                    and source_path != source_snapshot.source_selection_path
                ):
                    continue
                return False
            if source_path == policy.path or path_is_selected(policy, source_path):
                continue
            return False
        return True
    except SourceSelectionError:
        return False


def _git_diff_block_paths(block: list[str]) -> tuple[str, ...] | None:
    try:
        parts = shlex.split(block[0].rstrip("\r\n"), posix=True)
    except ValueError:
        return None
    if len(parts) != 4 or parts[:2] != ["diff", "--git"]:
        return None
    paths = [
        path
        for value in parts[2:]
        if (path := _git_diff_path(value)) is not None
    ]
    for line in block[1:]:
        value: str | None = None
        prefixed = False
        if line.startswith(("--- ", "+++ ")):
            value = line[4:].rstrip("\r\n")
            prefixed = True
        else:
            for marker in ("rename from ", "rename to ", "copy from ", "copy to "):
                if line.startswith(marker):
                    value = line[len(marker) :].rstrip("\r\n")
                    break
        if value is None:
            continue
        decoded = _git_metadata_path(value, prefixed=prefixed)
        if decoded is _INVALID_DIFF_PATH:
            return None
        if isinstance(decoded, str):
            paths.append(decoded)
    return tuple(paths)


_INVALID_DIFF_PATH = object()


def _git_metadata_path(
    value: str,
    *,
    prefixed: bool,
) -> str | None | object:
    if value.startswith('"'):
        try:
            decoded = shlex.split(value, posix=True)
        except ValueError:
            return _INVALID_DIFF_PATH
        if len(decoded) != 1:
            return _INVALID_DIFF_PATH
        value = decoded[0]
    if value == "/dev/null":
        return None
    if prefixed:
        return _git_diff_path(value) or _INVALID_DIFF_PATH
    return value or _INVALID_DIFF_PATH


def _git_diff_path(value: str) -> str | None:
    if value == "/dev/null":
        return None
    if value.startswith(("a/", "b/")):
        return value[2:]
    return None


def _build_extract_source_snapshot(
    src_root: Path,
    *,
    only_files: Iterable[str] | None,
    include_tests: Iterable[str],
    selection_policy: SourceSelectionPolicy | None,
) -> SourceSnapshot:
    if selection_policy is None:
        return build_source_snapshot(
            str(src_root),
            only_files=only_files,
            include_tests=include_tests,
        )
    return build_source_snapshot(
        str(src_root),
        only_files=only_files,
        include_tests=include_tests,
        selection_policy=selection_policy,
    )


def _canonical_extract_paths(root: Path, paths: Iterable[str]) -> list[str]:
    """Normalize accepted path spellings without admitting paths outside root."""
    selected: set[str] = set()
    for path in paths:
        try:
            selected.add((root / Path(path).expanduser()).resolve().relative_to(root).as_posix())
        except (OSError, ValueError):
            continue
    return sorted(selected)


def _extract_output_paths(
    snapshot: SourceSnapshot, only_files: list[str] | None, package_filter: str | None,
) -> frozenset[str] | None:
    """Select emitted records independently of broader snapshot context."""
    if only_files is None and not package_filter:
        return None
    paths = set(only_files) if only_files is not None else set(snapshot.all_source_paths)
    if only_files is None:
        for candidates in (snapshot.dockerfile_candidates, snapshot.compose_candidates,
                           snapshot.yaml_candidates, snapshot.package_markers,
                           *snapshot.unsupported_files_by_language.values()):
            paths.update(source.rel_path for source in candidates)
    if package_filter:
        packages = discover_packages(str(snapshot.root), source_snapshot=snapshot)
        paths = {path for path in paths
                 if (owner := package_for_path(path, packages)) is not None and owner.name == package_filter}
    return frozenset(paths)


def _compact_summary_names(items: Iterable, key: str | None = None) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()
    for item in items:
        value = item
        if isinstance(item, dict):
            value = item.get(key or "name")
        if not value:
            continue
        name = str(value)
        if name in seen:
            continue
        names.append(name)
        seen.add(name)
    return names


def _summarize_inventory(inventory: dict) -> dict:
    """Produce a compact one-line-per-symbol summary from a shallow inventory."""
    summary: dict[str, dict] = {}
    for fp, data in inventory.items():
        entry: dict[str, list] = {}
        if data.get("language"):
            entry["language"] = data["language"]
        if data.get("package"):
            entry["package"] = data["package"]
        cls_names = [c["name"] for c in data.get("classes", [])]
        fn_names = [f["name"] for f in data.get("functions", [])]
        if cls_names:
            entry["classes"] = cls_names
        if fn_names:
            entry["functions"] = fn_names
        if data.get("language") in {"javascript", "typescript"}:
            imports = _compact_summary_names(data.get("imports", []), "module")
            exports = _compact_summary_names(data.get("exports", []))
            constants = _compact_summary_names(data.get("constants", []), "name")
            module_calls = _compact_summary_names(data.get("module_calls", []), "name")
            if imports:
                entry["imports"] = imports
            if exports:
                entry["exports"] = exports
            if constants:
                entry["constants"] = constants
            if module_calls:
                entry["module_calls"] = module_calls
        if entry:
            summary[fp] = entry
    return summary


def _dependency_extract_block(analysis: dict) -> dict:
    """Project dependency analysis into the public ``extract --deep`` shape."""
    graph = analysis.get("graph", {})
    load_order = analysis.get("load_order", {})
    reconciliation = analysis.get("reconciliation", {})
    languages = reconciliation.get("languages", {})
    external: dict[str, dict] = {}
    for language, report in sorted(languages.items()):
        entry = {
            "used": {
                package: list(files)
                for package, files in sorted(report.get("used", {}).items())
            },
            "undeclared": list(report.get("undeclared", [])),
            "unused": list(report.get("unused", [])),
        }
        versions = report.get("versions", {})
        if versions:
            entry["versions"] = {
                package: dict(metadata)
                for package, metadata in sorted(versions.items())
                if isinstance(metadata, dict)
            }
        external[language] = entry
    result = {
        "edges": [list(edge) for edge in graph.get("edges", [])],
        "cycles": [list(cycle) for cycle in analysis.get("cycles", [])],
        "external": external,
        "load_order": {
            "order": list(load_order.get("order", [])),
            "cycle_groups": [
                list(group) for group in load_order.get("cycle_groups", [])
            ],
        },
    }
    for key in ("type_only_edges", "conditional_import_time_edges"):
        if key in graph:
            result[key] = [list(edge) for edge in graph[key]]
    if "type_only_edges" in graph or "conditional_import_time_edges" in graph:
        result["import_time_edges"] = [list(edge) for edge in graph.get("import_time_edges", [])]
    for key in ("type_cycles", "preserved_cycles", "conditional_cycles"):
        if key in analysis:
            result[key] = [list(group) for group in analysis[key]]
    version_details = reconciliation.get("version_details")
    if isinstance(version_details, dict):
        result["version_details"] = deepcopy(version_details)
    return result


def _data_flow_truncation_reason(coverage: dict) -> str | None:
    if not coverage.get("truncated"):
        return None
    limitations = coverage.get("limitations", [])
    if any(
        isinstance(value, str) and value in {
            "upstream-flow-depth-limit-reached",
            "upstream-effect-collector-limit-reached",
        }
        for value in limitations
    ):
        return "upstream-analyzer-limit"
    if "limit-applies-per-effect-kind-per-emitted-step" in limitations:
        return "per-step-collection-limit"
    return "collection-limit"


def _public_data_flow_coverage(coverage: dict) -> dict:
    public = deepcopy(coverage)
    limitations = [
        str(value)
        for value in public.get("limitations", [])
        if isinstance(value, str)
    ]
    public["truncation_reason"] = _data_flow_truncation_reason(public)
    public["upstream_analyzer_limitations"] = sorted(
        value for value in limitations if value.startswith("upstream-")
    )
    public["effective_limit"] = public.get("limit")
    by_kind = public.get("by_kind")
    if isinstance(by_kind, dict):
        public["by_kind"] = {
            str(kind): _public_data_flow_coverage(dict(record))
            for kind, record in sorted(by_kind.items())
            if isinstance(record, dict)
        }
    return public


def _public_detailed_data_flow(flow: dict) -> dict:
    public = deepcopy(flow)
    coverage = public.get("coverage", {})
    public["coverage"] = {
        str(collection): _public_data_flow_coverage(dict(record))
        for collection, record in sorted(coverage.items())
        if isinstance(record, dict)
    }
    return public


def _data_flow_details_contract(
    *,
    deep: bool,
    inventory: dict,
    unsupported_sources: dict,
    flows: list[dict],
) -> dict:
    if not deep:
        state = "not_evaluated"
        reason = "deep-analysis-disabled"
    elif not inventory and unsupported_sources:
        state = "unsupported"
        reason = "no-supported-language-analyzer"
    else:
        state = "evaluated"
        reason = None

    flow_limit = DEFAULT_DATA_FLOW_DETAILS_FLOW_LIMIT
    observed = len(flows)
    emitted_flows = flows[:flow_limit]
    emitted = len(emitted_flows)
    omitted = observed - emitted
    analyzer_limitations = [
        f"unsupported-source-language:{language}"
        for language in sorted(unsupported_sources)
    ]
    for flow in flows:
        records = [flow.get("analysis")]
        coverage = flow.get("coverage")
        if isinstance(coverage, Mapping):
            records.extend(coverage.values())
        analyzer_limitations.extend(
            reason for record in records if isinstance(record, Mapping)
            for reason in record.get("limitations", [])
            if isinstance(reason, str) and reason.startswith("upstream-")
        )
    analyzer_limitations = sorted(set(analyzer_limitations))
    return {
        "schema_version": EXTRACT_DATA_FLOW_DETAILS_SCHEMA_VERSION,
        "state": state,
        "reason": reason,
        "flows": [_public_detailed_data_flow(flow) for flow in emitted_flows],
        "coverage": {
            "observed": observed,
            "emitted": emitted,
            "omitted": omitted,
            "limit": flow_limit,
            "truncated": omitted > 0,
            "truncation_reason": (
                "collection-limit" if omitted > 0 else None
            ),
            "upstream_analyzer_limitations": analyzer_limitations,
        },
        "effective_limits": data_flow_effective_limits(
            flow_depth=DEFAULT_FLOW_DEPTH,
            flow_limit=flow_limit,
        ),
    }


def build_extract_payload(
    src_dir: str = ".",
    *,
    changed: bool = False,
    summary: bool = False,
    deep: bool = False,
    paths: list[str] | None = None,
    package_filter: str | None = None,
    include_empty: bool = False,
    helper_cache_dir: str | None = None,
    include_tests: Iterable[str] | None = None,
    openapi_file: str | Path | None = None,
    allow_external_src: bool = False,
    read_only: bool = False,
    include_plugins: bool = True,
    source_plugins_only: bool = False,
    source_selection: str | Path | None = None,
    source_snapshot: SourceSnapshot | None = None,
    capture_implementation_observations: bool = False,
    path_diagnostics: bool = False,
) -> ExtractPayloadResult:
    """Build the stable extract JSON payload without printing or exiting."""
    src_root = validate_source_root(
        src_dir,
        "--src-dir",
        allow_external=allow_external_src,
    )
    if package_filter is not None and (
        not isinstance(package_filter, str) or not package_filter.strip()
    ):
        raise ValueError("--package must be a non-empty package name.")
    if openapi_file is not None and not deep:
        raise ValueError("--openapi-file requires --deep.")
    if paths:
        validate_source_paths(src_root, paths, "--paths")

    if changed and paths is not None:
        raise ValueError("--changed and --paths are mutually exclusive.")

    supplied_snapshot = source_snapshot
    if supplied_snapshot is not None:
        supplied_snapshot = _source_snapshot_for_inventory_request(
            InventoryRequest(
                src_dir=src_root,
                source_snapshot=supplied_snapshot,
                source_selection=source_selection,
            )
        )
        selection_policy = supplied_snapshot.source_selection_policy
    else:
        selection_policy = resolve_source_selection(src_root, source_selection)
    include_test_languages = normalize_include_tests(include_tests)
    only_files = None
    changed_file_count: int | None = None
    no_changed_files = False
    changed_boundary_snapshot: SourceSnapshot | None = None

    if changed:
        only_files = _git_changed_files(str(src_root))
        if only_files is not None and selection_policy is not None:
            changed_count = len(only_files)
            evaluated_snapshot = supplied_snapshot or _build_extract_source_snapshot(
                src_root,
                only_files=None,
                include_tests=include_test_languages,
                selection_policy=selection_policy,
            )
            only_files, boundary_changed = _partition_snapshot_git_changes(
                only_files,
                evaluated_snapshot,
            )
            if boundary_changed:
                only_files = None
                changed_file_count = changed_count
                changed_boundary_snapshot = evaluated_snapshot
        if only_files is not None:
            changed_file_count = len(only_files)
        if only_files == []:
            no_changed_files = True
    elif paths is not None:
        only_files = paths

    if only_files is not None:
        only_files = _canonical_extract_paths(src_root, only_files)

    if no_changed_files:
        empty_output = {"schema_version": EXTRACT_SCHEMA_VERSION, "inventory": {}}
        dependency_analysis = None
        if deep:
            source_snapshot = supplied_snapshot or _build_extract_source_snapshot(
                src_root,
                only_files=(),
                include_tests=include_test_languages,
                selection_policy=selection_policy,
            )
            dependency_analysis = analyze_dependencies(
                {},
                str(src_root),
                source_snapshot=source_snapshot,
            )
            empty_output["api_contracts"] = build_api_contracts(
                {},
                openapi_file=openapi_file,
                source_root=src_root,
                source_snapshot=source_snapshot,
            )
            empty_output["dependencies"] = _dependency_extract_block(
                dependency_analysis
            )
            empty_output["data_flows"] = []
        empty_output["data_flow_details"] = _data_flow_details_contract(
            deep=deep,
            inventory={},
            unsupported_sources={},
            flows=[],
        )
        return ExtractPayloadResult(
            empty_output,
            inventory_count=0,
            docker_count=0,
            changed_file_count=0,
            no_changed_files=True,
            dependency_analysis=dependency_analysis,
        )

    source_snapshot = (
        changed_boundary_snapshot
        or supplied_snapshot
        or _build_extract_source_snapshot(
            src_root,
            only_files=only_files,
            include_tests=include_test_languages,
            selection_policy=selection_policy,
        )
    )
    output_paths = _extract_output_paths(source_snapshot, only_files, package_filter)
    inventory_paths = only_files
    if package_filter:
        inventory_paths = sorted(source.rel_path for source in source_snapshot.files_by_language.get("python", ())
                                 if output_paths is not None and source.rel_path in output_paths)
    result = get_inventory_result(
        InventoryRequest(
            src_dir=str(src_root),
            deep=deep,
            only_files=inventory_paths,
            include_empty=include_empty,
            source_snapshot=source_snapshot,
            helper_cache_dir=helper_cache_dir,
            include_tests=include_test_languages,
            capture_data_effect_observations=deep,
            capture_implementation_observations=capture_implementation_observations,
            capture_path_outcomes=path_diagnostics,
            include_plugins=include_plugins,
            source_plugins_only=source_plugins_only,
        )
    )
    if result.failed and not path_diagnostics:
        raise ExtractorFailureError(result)
    inventory = result.inventory
    if output_paths is not None:
        inventory = {path: record for path, record in inventory.items() if path in output_paths}

    if package_filter:
        inventory = {
            fp: data
            for fp, data in inventory.items()
            if data.get("package") == package_filter
        }

    if output_paths is None:
        docker_inv = get_docker_inventory(str(src_root), source_snapshot=source_snapshot)
        unsupported_sources = unsupported_source_summary(source_snapshot, supported_languages=result.statuses)
    else:
        docker_inv = get_docker_inventory(str(src_root), source_snapshot=source_snapshot, only_files=output_paths)
        unsupported_sources = unsupported_source_summary(
            source_snapshot, supported_languages=result.statuses, only_files=output_paths,
        )
    if package_filter and not inventory and not docker_inv and not unsupported_sources:
        raise ValueError(f"No files found for package '{package_filter}'.")

    api_contracts = (
        build_api_contracts(
            inventory,
            openapi_file=openapi_file,
            source_root=src_root,
            source_snapshot=source_snapshot,
        )
        if deep
        else None
    )

    # Entry points need the deep fields (decorators, __all__, __main__); detect
    # before any summary collapse.
    entrypoint_warnings: list[str] = []
    if deep:
        generation_plugins_enabled = runtime_project_plugins_enabled(
            src_root,
            source_selection_configured=(
                source_snapshot.source_selection_policy is not None
            ),
            source_plugins_only=source_plugins_only,
            include_plugins=include_plugins,
        )
        console_scripts = read_console_scripts(str(src_root), source_snapshot=source_snapshot)
        entrypoint_result = detect_entry_points(
            inventory,
            console_scripts=console_scripts,
            root=str(src_root),
            fallback_root=(
                None
                if (
                    source_plugins_only
                    or source_snapshot.source_selection_policy is not None
                )
                and src_root.resolve() != Path.cwd().resolve()
                else Path.cwd()
            ),
            include_plugins=generation_plugins_enabled,
        )
        entrypoints = entrypoint_result.entries
        entrypoints = attach_routes_to_entry_points(entrypoints, api_contracts or {})
        if output_paths is not None:
            selected_scripts = ({(script["name"], script["attr"]) for script in console_scripts}
                                if "pyproject.toml" in output_paths else set())
            entrypoints = [entry for entry in entrypoints if entry.get("file") in output_paths
                          or (entry.get("file") is None and entry.get("category") == "process"
                              and (entry.get("label"), entry.get("symbol")) in selected_scripts)]
        entrypoint_warnings = entrypoint_result.warnings
    else:
        entrypoints = []
    call_edges = resolve_call_edges(inventory) if deep and entrypoints else []
    flow_context = build_flow_context(call_edges) if deep and entrypoints else None
    data_effect_observations = result.data_effect_observations if deep else None
    data_flow_context = (
        build_data_flow_context(
            inventory,
            call_edges,
            data_effect_observations=data_effect_observations,
            include_detailed=True,
        )
        if deep and entrypoints
        else None
    )
    detailed_data_flows = (
        [
            analyze_data_flow_detailed(
                inventory,
                build_flow_detailed(
                    entrypoint,
                    call_edges,
                    max_depth=DEFAULT_FLOW_DEPTH,
                    context=flow_context,
                ),
                call_edges,
                context=data_flow_context,
            )
            for entrypoint in entrypoints
        ]
        if deep
        else []
    )
    data_flows = (
        [
            analyze_data_flow(
                inventory,
                build_flow(entrypoint, call_edges, context=flow_context),
                call_edges,
                context=data_flow_context,
            )
            for entrypoint in entrypoints
        ]
        if deep
        else None
    )
    dependency_analysis = (
        analyze_dependencies(
            inventory,
            str(src_root),
            source_snapshot=source_snapshot,
        )
        if deep
        else None
    )
    dependencies = (
        _dependency_extract_block(dependency_analysis)
        if dependency_analysis is not None
        else None
    )

    if summary:
        inventory = _summarize_inventory(inventory)

    output: dict = {
        "schema_version": EXTRACT_SCHEMA_VERSION,
        "inventory": inventory,
    }
    if docker_inv:
        output["docker"] = docker_inv
    if unsupported_sources:
        output["unsupported_sources"] = unsupported_sources
    if entrypoints:
        output["entrypoints"] = entrypoints
    if data_flows is not None:
        output["data_flows"] = data_flows
    output["data_flow_details"] = _data_flow_details_contract(
        deep=deep,
        inventory=inventory,
        unsupported_sources=unsupported_sources,
        flows=detailed_data_flows,
    )
    if dependencies is not None:
        output["dependencies"] = dependencies
    if api_contracts is not None:
        output["api_contracts"] = api_contracts
    if entrypoint_warnings:
        output["warnings"] = entrypoint_warnings

    return ExtractPayloadResult(
        output,
        inventory_count=len(inventory),
        docker_count=len(docker_inv),
        changed_file_count=changed_file_count,
        no_changed_files=False,
        inventory_result=result,
        dependency_analysis=dependency_analysis,
    )


def run(args):
    src_dir: str = getattr(args, "src_dir", ".")
    changed: bool = getattr(args, "changed", False)
    summary: bool = getattr(args, "summary", False)
    deep: bool = getattr(args, "deep", False)
    paths: list[str] | None = getattr(args, "paths", None)
    package_filter: str | None = getattr(args, "package", None)
    include_empty: bool = getattr(args, "include_empty", False)
    output_path: str | None = getattr(args, "output", None)
    read_only: bool = getattr(args, "read_only", False)
    allow_external_src: bool = getattr(args, "allow_external_src", False)
    helper_cache_dir: str | None = getattr(args, "helper_cache_dir", None)
    include_tests = getattr(args, "include_tests", None)
    openapi_file: str | None = getattr(args, "openapi_file", None)
    source_selection = getattr(args, "source_selection", None)

    if changed and paths:
        emit("Error: --changed and --paths are mutually exclusive.", stream="stderr")
        sys.exit(2)

    if changed:
        emit("Extracting changed file(s)...", stream="stderr")
    elif paths:
        emit(f"Extracting {len(paths)} specified path(s)...", stream="stderr")
    else:
        emit(f"Extracting inventory from {src_dir}...", stream="stderr")

    try:
        result = build_extract_payload(
            src_dir,
            changed=changed,
            summary=summary,
            deep=deep,
            paths=paths,
            package_filter=package_filter,
            include_empty=include_empty,
            helper_cache_dir=helper_cache_dir,
            include_tests=include_tests,
            openapi_file=openapi_file,
            allow_external_src=allow_external_src,
            read_only=read_only,
            source_selection=source_selection,
        )
    except ExtractorFailureError as exc:
        print_inventory_failures(exc.result)
        sys.exit(1)
    except PathValidationError:
        raise
    except ValueError as exc:
        message = str(exc)
        if message.startswith("No files found for package"):
            emit(message, stream="stderr")
            sys.exit(1)
        emit(f"Error: {message}", stream="stderr")
        sys.exit(2)

    if changed:
        if result.no_changed_files:
            emit("No files changed in the last commit.", stream="stderr")
            if not output_path:
                return
        elif result.changed_file_count is None:
            emit(
                "Warning: Could not get changed files from git. Falling back to full scan.",
                stream="stderr",
            )
        else:
            emit(
                f"Extracting {result.changed_file_count} changed file(s)...",
                stream="stderr",
            )

    rendered = json.dumps(result.payload, indent=2)
    if output_path:
        write_text_output(output_path, rendered + "\n")
        emit(f"Extract output written to: {output_path}", stream="stderr")
    else:
        emit(rendered)

    for warning in result.payload.get("warnings", []):
        emit(f"Warning: {warning}", stream="stderr")

    unsupported_message = format_unsupported_source_summary(
        result.payload.get("unsupported_sources", {})
    )
    if unsupported_message:
        emit(unsupported_message, stream="stderr")

    emit(
        f"Extracted {result.inventory_count} files with tracked inventory.",
        stream="stderr",
    )
    if result.docker_count:
        emit(f"Docker inventory: {result.docker_count} file(s).", stream="stderr")
    else:
        emit("No Docker/Compose files found.", stream="stderr")


# ── Call-graph extraction for workflow detection ──────────────────────


def _module_name(filepath: str) -> str:
    return Path(filepath).stem


_TEST_FILE_STEMS = {"conftest"}
_TEST_DIRS = {"tests", "test", "__tests__"}
_WORKFLOW_MODULE_THRESHOLD = 3


def _build_symbol_file_index(inventory: dict) -> dict[str, set[str]]:
    symbol_to_files: dict[str, set[str]] = {}
    for filepath, data in inventory.items():
        for cls in data.get("classes", []):
            symbol_to_files.setdefault(cls["name"], set()).add(filepath)
        for fn in data.get("functions", []):
            symbol_to_files.setdefault(fn["name"], set()).add(filepath)
    return symbol_to_files


def _is_test_file(filepath: str) -> bool:
    fp_path = Path(filepath)
    if fp_path.stem.startswith("test_") or fp_path.stem in _TEST_FILE_STEMS:
        return True
    return bool(_TEST_DIRS & set(fp_path.parts))


def _resolve_import_candidates(
    imp: dict,
    filepath: str,
    symbol_to_files: dict[str, set[str]],
    module_resolver,
) -> set[str]:
    source_name = imp.get("name", "") or ""
    candidates = set(symbol_to_files.get(source_name, set()))
    module_candidates = module_resolver.candidates(imp.get("module", ""), filepath)

    if is_python_source(filepath, module_resolver.inventory.get(filepath)):
        # Names do not prove an import when its declared module is unavailable.
        # Do not narrow multiple roots merely because a symbol appears in one.
        return module_candidates

    if candidates and module_candidates:
        candidates &= module_candidates
    elif not candidates and module_candidates:
        candidates = set(module_candidates)

    candidates.discard(filepath)
    return candidates


def _resolve_imported_symbols(
    filepath: str,
    imports: list[dict],
    symbol_to_files: dict[str, set[str]],
    module_resolver,
) -> dict[str, tuple[str, str]]:
    imported_symbols: dict[str, tuple[str, str]] = {}
    for imp in imports:
        source_name = imp.get("name", "") or ""
        visible_name = imp.get("alias") or source_name
        if not visible_name:
            continue
        candidates = _resolve_import_candidates(
            imp, filepath, symbol_to_files, module_resolver
        )
        if len(candidates) == 1:
            imported_symbols[visible_name] = (next(iter(candidates)), source_name)
    return imported_symbols


def _iter_callable_components(data: dict):
    yield from data.get("functions", [])
    for cls in data.get("classes", []):
        yield from cls.get("methods", [])


def _workflow_call_chain(
    fn: dict,
    filepath: str,
    data: dict,
    class_name: str | None,
    imported_candidates: dict[str, tuple[tuple[str, str], ...]],
    inventory: dict,
    module_resolver,
) -> tuple[set[str], list[str], list[dict]]:
    """Project direct, resolved body calls in their captured source order."""
    touched_module_paths: set[str] = set()
    chain: list[str] = []
    call_sites: list[dict] = []
    parameter_names = {param.get("name") for param in fn.get("params", [])}
    python = is_python_source(filepath, data)
    for call_index, call in enumerate(fn.get("calls", [])):
        attr = call.get("attr", "")
        visible_name = _attr_root(attr) if attr else call["name"]
        if not python and data.get("language") != "go" and (
            visible_name in parameter_names
            or (
                attr
                and (
                    len(attr.split(".")) != 2
                    or not all(part.isidentifier() for part in attr.split("."))
                )
            )
        ):
            continue
        python_decision = None
        if python:
            python_decision = resolve_python_call_decision(call, filepath, data,
                PythonCallContext(fn, call_index, module_resolver, class_name))
            target_file, target_symbol, kind, _ = python_decision.as_tuple()
        else:
            target_file, target_symbol, kind, _ = _resolve_call_observation(
                call,
                filepath,
                class_name,
                data,
                imported_candidates,
                set(imported_candidates),
                _file_local_symbols(data),
                {},
                python_context=PythonCallContext(
                    fn, call_index, module_resolver, class_name
                )
                if python
                else None,
                go_resolver=module_resolver,
            )
        if kind != "internal" or target_file is None or target_file == filepath:
            continue
        target_data = inventory[target_file]
        symbols = _file_local_symbols(target_data)
        if python:
            symbols.update(
                f"{cls['name']}.{method['name']}"
                for cls in target_data.get("classes", [])
                for method in cls.get("methods", [])
            )
        if attr and not python:
            imported = imported_candidates.get(visible_name, ())
            owner = imported[0][1] if len(imported) == 1 else ""
            for cls in target_data.get("classes", []):
                if cls["name"] == owner and any(
                    method["name"] == call["name"] for method in cls.get("methods", [])
                ):
                    target_symbol = f"{owner}.{call['name']}"
                    symbols.add(target_symbol)
        if target_symbol not in symbols:
            continue
        touched_module_paths.add(target_file)
        chain.append(f"{_module_name(target_file)}.{target_symbol}")
        call_sites.append({
            "file": target_file, "symbol": target_symbol, "line": call.get("line", 0),
            "call": attr or call["name"],
            **(python_decision.metadata() if python_decision is not None else {}),
        })
    return touched_module_paths, chain, call_sites


def _workflow_name(fn_name: str, module_name: str) -> str:
    workflow_name = fn_name.lstrip("_")
    if workflow_name == "run":
        return f"{module_name}_flow"
    return workflow_name.replace(".", "_")


def _legacy_workflow_name(source: str, symbol: str) -> str:
    name = _workflow_name(symbol, _module_name(source))
    if source.endswith(".go"):
        # Executables routinely share the name main across packages.
        stem = Path(source).with_suffix("").as_posix().replace("/", "_")
        return f"{stem}_{name}"
    return name


def _workflow_entry(
    filepath: str,
    module_name: str,
    fn: dict,
    touched_module_paths: set[str],
    chain: list[str],
) -> tuple[str, dict]:
    fn_name = fn["name"]
    all_touched_paths = touched_module_paths | {filepath}
    return _legacy_workflow_name(filepath, fn_name), {
        "entry": f"{module_name}.{fn_name}",
        "entry_module": module_name,
        "entry_module_path": filepath,
        "chain": chain,
        "modules_touched": sorted({_module_name(path) for path in all_touched_paths}),
        "modules_touched_paths": sorted(all_touched_paths),
        "docstring": fn.get("docstring", ""),
    }


def _workflow_entries_for_file(
    filepath: str,
    data: dict,
    inventory: dict,
    symbol_to_files: dict[str, set[str]],
    module_resolver,
):
    imported = _detailed_import_candidates(
        filepath, data.get("imports", []), symbol_to_files, module_resolver
    )
    for caller_symbol, fn, class_name in _caller_components(data):
        source_file = fn.get("source_file", filepath) if data.get("language") == "go" else filepath
        touched_module_paths, chain, call_sites = _workflow_call_chain(
            fn, source_file, data, class_name, imported, inventory, module_resolver
        )
        if len(touched_module_paths) >= _WORKFLOW_MODULE_THRESHOLD:
            workflow_name, workflow = _workflow_entry(
                source_file,
                _module_name(source_file),
                {**fn, "name": caller_symbol},
                touched_module_paths,
                chain,
            )
            workflow["call_sites"] = call_sites
            yield workflow_name, workflow


def _qualified_workflow_name(name: str, source: str, symbol: str) -> str:
    # Bind private prefixes and method boundaries lost by the display stem.
    identity = json.dumps((source, symbol), separators=(",", ":"), ensure_ascii=False).encode()
    suffix = hashlib.sha256(identity).hexdigest()[:12]
    stem = re.sub(r"[^a-zA-Z0-9_-]", "_", name)[:220] or "workflow"
    return f"{stem}__{suffix}"


def _allocated_workflows(inventory: dict):
    """Reserve unique legacy names before qualifying every colliding owner."""
    symbols = _build_symbol_file_index(inventory)
    resolver = build_module_path_resolver(inventory)
    candidates = [
        (name, row["entry_module_path"], row["entry"].removeprefix(row["entry_module"] + "."), row)
        for path, data in inventory.items() if not _is_test_file(path)
        for name, row in _workflow_entries_for_file(path, data, inventory, symbols, resolver)
    ]
    # Repeated declarations of one owner are uncertain at that owner's
    # existing destination. Preserve all occurrences for verification below.
    owners = {(name, source, symbol) for name, source, symbol, _ in candidates}
    counts = Counter(portable_path_key(name) for name, _, _ in owners)
    reserved = set(counts)
    allocated = {}
    for name, source, symbol, row in sorted(candidates, key=lambda item: item[:3]):
        owner = source, symbol
        if owner not in allocated:
            page = name
            if counts[portable_path_key(name)] > 1 or not is_safe_page_id(name) or len(name.encode()) > 252:
                page = qualified = _qualified_workflow_name(name, source, symbol)
                attempt = 0
                while portable_path_key(page) in reserved:
                    attempt += 1
                    page = f"{qualified}_{attempt}"
                reserved.add(portable_path_key(page))
            allocated[owner] = page
        yield allocated[owner], source, symbol, row


class AmbiguousWorkflowOwner(SyncOwnershipError):
    """Multiple workflow declarations have the same source and qualified symbol."""


def get_call_graph(inventory: dict) -> dict:
    """Build cross-module call chains from a deep inventory.

    Detects functions with resolved body calls into 3+ other project modules.
    Signatures and prose are not execution evidence. Chains retain captured
    source order, which is not a claim about runtime branching or evaluation.

    Returns a dict of workflow_name -> {entry, chain, modules_touched}.
    """
    workflows: dict[str, dict] = {}
    for name, source, symbol, row in _allocated_workflows(inventory):
        if name in workflows:
            raise AmbiguousWorkflowOwner(f"Ambiguous repeated workflow owner: {source} {symbol}")
        workflows[name] = row
    return workflows


# ── Call-edge resolution for flow detection ───────────────────────────


def _file_local_symbols(data: dict) -> set[str]:
    """Names of functions and classes defined in a single file entry."""
    names = {fn["name"] for fn in data.get("functions", [])}
    names |= {cls["name"] for cls in data.get("classes", [])}
    return names


def _caller_components(data: dict):
    """Yield ``(caller_symbol, fn, class_name)`` for every callable in a file.

    ``caller_symbol`` is the bare name for module-level functions and
    ``Class.method`` for methods; ``class_name`` is ``None`` for functions.
    """
    if data.get("main_block_calls"):
        info = {"calls": data["main_block_calls"]}
        if "main_block_call_bindings" in data:
            info["call_bindings"] = data["main_block_call_bindings"]
        yield "__main__", info, None
    for fn in data.get("functions", []):
        if data.get("language") == "go":
            symbol = fn.get("qualname") or (
                f"{fn['receiver']}.{fn['name']}" if fn.get("receiver") else fn["name"]
            )
            yield symbol, fn, fn.get("receiver")
        else:
            yield fn["name"], fn, None
    for cls in data.get("classes", []):
        for method in cls.get("methods", []):
            yield f"{cls['name']}.{method['name']}", method, cls["name"]
    for fn in data.get("nested_functions", []):
        yield fn["name"], fn, None


def _attr_root(attr: str) -> str:
    return attr.split(".", 1)[0] if attr else ""


def _self_method_target(
    call: dict, class_name: str | None, data: dict, filepath: str
) -> tuple[str, str] | None:
    """Resolve a ``self.x`` / ``cls.x`` call to a method of the same class."""
    if class_name is None or _attr_root(call.get("attr", "")) not in ("self", "cls"):
        return None
    for cls in data.get("classes", []):
        if cls["name"] != class_name:
            continue
        for method in cls.get("methods", []):
            if method["name"] == call["name"]:
                return filepath, f"{class_name}.{call['name']}"
    return None


def _call_uses_import(name: str, attr: str, imported_names: set[str]) -> bool:
    return name in imported_names or _attr_root(attr) in imported_names


def _resolve_call(
    call: dict,
    filepath: str,
    class_name: str | None,
    data: dict,
    imported_internal: dict[str, tuple[str, str]],
    imported_names: set[str],
    local_symbols: set[str],
    symbol_to_files: dict[str, set[str]],
    *,
    python_context: PythonCallContext | None = None,
    go_resolver=None,
) -> tuple[str | None, str, str]:
    """Return ``(to_file, to_symbol, kind)`` for a single call record."""
    if data.get("language") == "go" and go_resolver is not None:
        target, symbol, kind, _ = resolve_go_call(call, filepath, go_resolver)
        return target, symbol, "unresolved" if kind == "ambiguous" else kind
    if python_context is not None:
        target, symbol, kind, _ = resolve_python_call(
            call, filepath, data, python_context
        )
        return target, symbol, "unresolved" if kind == "ambiguous" else kind
    name = call["name"]
    attr = call.get("attr", "")

    target = _self_method_target(call, class_name, data, filepath)
    if target is not None:
        return target[0], target[1], "internal"
    if not attr and name in imported_internal:
        to_file, source_name = imported_internal[name]
        return to_file, source_name, "internal"
    if not attr and name in local_symbols:
        return filepath, name, "internal"
    if not attr and not is_python_source(filepath, data):
        candidates = symbol_to_files.get(name, set())
        if len(candidates) == 1:
            return next(iter(candidates)), name, "internal"
    if _call_uses_import(name, attr, imported_names):
        return None, name, "external"
    return None, name, "unresolved"


def _edges_for_file(
    filepath: str,
    data: dict,
    symbol_to_files: dict[str, set[str]],
    module_resolver,
) -> list[dict]:
    """Resolve the call edges that originate in a single file entry."""
    imports = data.get("imports", [])
    imported_internal = _resolve_imported_symbols(
        filepath, imports, symbol_to_files, module_resolver
    )
    imported_names = {
        visible_name
        for imp in imports
        if (visible_name := (imp.get("alias") or imp.get("name")))
    }
    local_symbols = _file_local_symbols(data)

    edges: list[dict] = []
    for caller_symbol, fn, class_name in _caller_components(data):
        source_file = fn.get("source_file", filepath) if data.get("language") == "go" else filepath
        for call_index, call in enumerate(fn.get("calls", [])):
            python_decision = None
            if is_python_source(filepath, data):
                python_decision = resolve_python_call_decision(call, source_file, data,
                    PythonCallContext(fn, call_index, module_resolver, class_name))
                to_file, to_symbol, kind, _ = python_decision.as_tuple()
                kind = "unresolved" if kind == "ambiguous" else kind
            else:
                to_file, to_symbol, kind = _resolve_call(
                    call,
                    source_file,
                    class_name,
                    data,
                    imported_internal,
                    imported_names,
                    local_symbols,
                    symbol_to_files,
                    python_context=(
                        PythonCallContext(fn, call_index, module_resolver, class_name)
                        if is_python_source(filepath, data)
                        else None
                    ),
                    go_resolver=module_resolver,
                )
            edge = {
                "from": {"file": source_file, "symbol": caller_symbol},
                "to": {"file": to_file, "symbol": to_symbol},
                "name": call.get("attr") or call["name"],
                "kind": kind,
                "line": call.get("line", 0),
            }
            if python_decision is not None:
                edge.update(python_decision.metadata())
            for key in ("args", "kwargs", "invocation"):
                if key in call:
                    edge[key] = call[key]
            edges.append(edge)
    return edges


_CALL_OBSERVATIONS_SCHEMA_VERSION = "llm-wiki-call-observations/v1"


def _detailed_import_candidates(
    filepath: str,
    imports: list[dict],
    symbol_to_files: dict[str, set[str]],
    module_resolver,
) -> dict[str, tuple[tuple[str, str], ...]]:
    """Index every internal import candidate without collapsing ambiguity."""

    by_visible_name: dict[str, set[tuple[str, str]]] = {}
    for imp in imports:
        if not isinstance(imp, dict):
            continue
        source_name = str(imp.get("name") or "")
        visible_name = str(imp.get("alias") or source_name)
        if not visible_name:
            continue
        candidates = _resolve_import_candidates(
            imp,
            filepath,
            symbol_to_files,
            module_resolver,
        )
        by_visible_name.setdefault(visible_name, set()).update(
            (candidate, source_name or visible_name)
            for candidate in candidates
        )
    return {
        name: tuple(sorted(candidates))
        for name, candidates in sorted(by_visible_name.items())
    }


def _resolve_call_observation(
    call: dict,
    filepath: str,
    class_name: str | None,
    data: dict,
    imported_candidates: dict[str, tuple[tuple[str, str], ...]],
    imported_names: set[str],
    local_symbols: set[str],
    symbol_to_files: dict[str, set[str]],
    *,
    python_context: PythonCallContext | None = None,
    go_resolver=None,
) -> tuple[str | None, str, str, list[dict]]:
    """Resolve one call while retaining every ambiguous internal candidate."""
    if data.get("language") == "go" and go_resolver is not None:
        return resolve_go_call(call, filepath, go_resolver)

    if python_context is not None:
        return resolve_python_call(call, filepath, data, python_context)

    name = call["name"]
    attr = call.get("attr", "")
    target = _self_method_target(call, class_name, data, filepath)
    if target is not None:
        return target[0], target[1], "internal", []

    visible_name = _attr_root(attr) if attr else name
    imported = imported_candidates.get(visible_name, ())
    candidate_symbol = name if attr else None
    if len(imported) == 1:
        target_file, source_name = imported[0]
        return target_file, candidate_symbol or source_name, "internal", []
    if len(imported) > 1:
        candidates = [
            {
                "file": target_file,
                "symbol": candidate_symbol or source_name,
            }
            for target_file, source_name in imported
        ]
        return None, candidate_symbol or name, "ambiguous", candidates

    if not attr and name in local_symbols:
        return filepath, name, "internal", []
    if not attr and not is_python_source(filepath, data):
        candidates = sorted(symbol_to_files.get(name, set()))
        if len(candidates) == 1:
            return candidates[0], name, "internal", []
        if len(candidates) > 1:
            return (
                None,
                name,
                "ambiguous",
                [{"file": candidate, "symbol": name} for candidate in candidates],
            )
    if _call_uses_import(name, attr, imported_names):
        return None, name, "external", []
    return None, name, "unresolved", []


def _call_observations_for_file(
    filepath: str,
    data: dict,
    symbol_to_files: dict[str, set[str]],
    module_resolver,
) -> list[dict]:
    imports = data.get("imports", [])
    imported_candidates = _detailed_import_candidates(
        filepath,
        imports,
        symbol_to_files,
        module_resolver,
    )
    imported_names = {
        visible_name
        for imp in imports
        if isinstance(imp, dict)
        and (visible_name := (imp.get("alias") or imp.get("name")))
    }
    local_symbols = _file_local_symbols(data)
    observations: list[dict] = []
    for caller_symbol, fn, class_name in _caller_components(data):
        source_file = fn.get("source_file", filepath) if data.get("language") == "go" else filepath
        for call_index, call in enumerate(fn.get("calls", [])):
            python_decision = None
            if is_python_source(filepath, data):
                python_decision = resolve_python_call_decision(call, source_file, data,
                    PythonCallContext(fn, call_index, module_resolver, class_name))
                to_file, to_symbol, kind, candidates = python_decision.as_tuple()
            else:
                to_file, to_symbol, kind, candidates = _resolve_call_observation(
                    call,
                    source_file,
                    class_name,
                    data,
                    imported_candidates,
                    imported_names,
                    local_symbols,
                    symbol_to_files,
                    python_context=(
                        PythonCallContext(fn, call_index, module_resolver, class_name)
                        if is_python_source(filepath, data)
                        else None
                    ),
                    go_resolver=module_resolver,
                )
            raw_line = call.get("line")
            observation = {
                "from": {"file": source_file, "symbol": caller_symbol},
                "to": {"file": to_file, "symbol": to_symbol},
                "name": call.get("attr") or call["name"],
                "kind": kind,
                "line": (
                    raw_line
                    if isinstance(raw_line, int)
                    and not isinstance(raw_line, bool)
                    and raw_line > 0
                    else None
                ),
            }
            if python_decision is not None:
                observation.update(python_decision.metadata())
            if candidates:
                observation["candidates"] = candidates
            for key in ("args", "kwargs", "invocation"):
                if key in call:
                    observation[key] = call[key]
            observations.append(observation)
    return observations


def resolve_call_observations(inventory: dict) -> dict:
    """Return deterministic, versioned call observations with honest ambiguity."""

    symbol_to_files = _build_symbol_file_index(inventory)
    module_resolver = build_module_path_resolver(inventory)
    observations: list[dict] = []
    for filepath in sorted(inventory):
        observations.extend(
            _call_observations_for_file(
                filepath,
                inventory[filepath],
                symbol_to_files,
                module_resolver,
            )
        )
    observations.sort(
        key=lambda value: json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    emitted = len(observations)
    return {
        "schema_version": _CALL_OBSERVATIONS_SCHEMA_VERSION,
        "observations": observations,
        "coverage": {
            "observed": emitted,
            "emitted": emitted,
            "omitted": 0,
            "limit": None,
            "truncated": False,
            "limitations": [
                "static-call-resolution-does-not-claim-runtime-completeness"
            ],
        },
    }


def resolve_call_edges(inventory: dict) -> list[dict]:
    """Resolve captured ``calls`` records into caller→callee edges.

    Reuses the symbol index and module resolver used for workflow detection.
    Each edge is ``{"from", "to", "name", "kind", "line"}`` where ``kind`` is:

    - ``"internal"`` — resolved to a project ``(file, symbol)``;
    - ``"external"`` — the callee comes from an imported (likely third-party or
      stdlib) name that is not a project symbol;
    - ``"unresolved"`` — could not be tied to a known symbol.

    External and unresolved calls are kept (``to.file`` is ``None``), never
    dropped, so downstream flow assembly can still show boundary crossings.
    """
    symbol_to_files = _build_symbol_file_index(inventory)
    module_resolver = build_module_path_resolver(inventory)
    edges: list[dict] = []
    for filepath, data in inventory.items():
        edges.extend(_edges_for_file(filepath, data, symbol_to_files, module_resolver))
    return edges


# ── Docker / Compose extraction ──────────────────────────────────────

def _parse_dockerfile(text: str) -> dict:
    """Parse Dockerfile source declarations with their owning build stage."""
    from .dockerfile_parser import parse_dockerfile

    return parse_dockerfile(text)


def _parse_inline_yaml_list(value: str) -> list[str] | None:
    """Parse an inline YAML list like ``["CMD", "curl", "-f", "http://..."]``.

    Returns a list of strings if the value is an inline list, otherwise None.
    """
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1]
        items: list[str] = []
        for item in re.split(r",\s*", inner):
            item = item.strip().strip('"').strip("'")
            if item:
                items.append(item)
        return items
    return None


def _parse_compose(text: str) -> dict:
    """Parse one Compose document while preserving nested YAML structures."""
    result: dict = {
        "type": "compose",
        "services": {},
        "networks": [],
        "volumes": [],
    }
    documents, advisories = load_yaml_documents(text)
    if advisories:
        result["advisories"] = advisories
        return result
    if not documents:
        return result
    document = documents[0]
    if len(documents) != 1 or not _valid_compose_document(document):
        result["advisories"] = [
            "Compose requires one mapping document with mapping sections and services."
        ]
        return result
    assert isinstance(document, dict)
    result["services"] = document.get("services") or {}
    result["networks"] = list(document.get("networks") or {})
    result["volumes"] = list(document.get("volumes") or {})
    return result


def _valid_compose_document(document: object) -> bool:
    if not isinstance(document, dict):
        return False
    for section in ("services", "networks", "volumes"):
        value = document.get(section, {})
        if value == "":
            continue
        if not isinstance(value, dict):
            return False
    services = document.get("services") or {}
    return all(
        isinstance(service, dict)
        and isinstance(service.get("build", ""), (str, dict))
        for service in services.values()
    )


def _looks_like_compose(text: str) -> bool:
    """Return True if the file content appears to be a docker-compose file.

    Checks for a ``services`` top-level mapping AND at least one mapped
    service containing a compose-specific key (``image``, ``build``,
    ``ports``, ``depends_on``, ``container_name``, ``environment``,
    ``volumes``, ``command``, ``healthcheck``).  This avoids false positives
    from non-compose YAML files that happen to have a ``services:`` key.
    """
    compose_service_keys = {
        "image",
        "build",
        "ports",
        "depends_on",
        "container_name",
        "environment",
        "volumes",
        "command",
        "healthcheck",
        "restart",
        "networks",
        "deploy",
        "profiles",
    }
    documents, advisories = load_yaml_documents(text)
    if advisories or len(documents) != 1:
        return False
    document = documents[0]
    if not _valid_compose_document(document):
        return False
    assert isinstance(document, dict)
    services = document.get("services") or {}
    return any(compose_service_keys.intersection(service) for service in services.values())


def get_docker_inventory(
    src_dir: str | Path, *, source_snapshot: SourceSnapshot | None = None,
    only_files: Iterable[str] | None = None,
) -> dict:
    """Discover and parse Dockerfiles and Compose files in the source tree.

    Uses two strategies:
    1. **Name-based**: glob patterns from config (Dockerfile*, *.dockerfile,
       docker-compose*.yml, compose*.yml) — searched recursively.
    2. **Content-based**: any ``.yml`` / ``.yaml`` file containing a
       ``services:`` top-level key is treated as a Compose file.  This
       catches non-standard names like ``infra.yml`` or ``core.yml`` that
       are common in split-compose layouts.

    Respects .gitignore by default. An explicit ``only_files`` selection follows
    exact-path discovery, including its ignored-file opt-in, and filters before
    parsing. Empty selections emit nothing. A supplied snapshot remains the
    authority for available candidates and is never expanded by this filter.

    Returns a dict of relative-path -> parsed data.  Keys always use
    forward slashes regardless of the host OS.
    """
    root = source_snapshot.root if source_snapshot is not None else Path(src_dir).resolve()
    selected = None if only_files is None else set(_canonical_extract_paths(root, only_files))
    if source_snapshot is None:
        source_snapshot = (build_source_snapshot(src_dir) if selected is None
                           else build_source_snapshot(src_dir, only_files=selected))
    inventory: dict[str, dict] = {}

    for source_file in source_snapshot.dockerfile_candidates:
        rel = source_file.rel_path
        if selected is not None and rel not in selected:
            continue
        if rel not in inventory:
            inventory[rel] = _parse_dockerfile(
                source_file.abs_path.read_text(errors="replace")
            )

    for source_file in source_snapshot.compose_candidates:
        rel = source_file.rel_path
        if selected is not None and rel not in selected:
            continue
        if rel not in inventory:
            inventory[rel] = _parse_compose(
                source_file.abs_path.read_text(errors="replace")
            )

    for source_file in source_snapshot.yaml_candidates:
        rel = source_file.rel_path
        if selected is not None and rel not in selected:
            continue
        if rel in inventory:
            continue
        text = source_file.abs_path.read_text(errors="replace")
        if _looks_like_compose(text):
            inventory[rel] = _parse_compose(text)

    return inventory

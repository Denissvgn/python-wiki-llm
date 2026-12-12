"""Supported API for extraction, wiki, native knowledge, and documentation."""

from __future__ import annotations

from llm_wiki_engine import analysis_compatibility as ac

import argparse
import inspect
import json
import re
import warnings
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from functools import wraps
from itertools import islice
from pathlib import Path
from typing import (
    TYPE_CHECKING,
    Any,
    NoReturn,
    ParamSpec,
    TypeVar,
    cast,
    Literal,
    overload,
)

from .services import bootstrap_runtime as bootstrap_cmd
from .services.ci_installer import (
    InstallCiResult as InstallCiResult,
    install_documentation_ci_workflow as _install_documentation_ci_workflow,
)
from .services import context_service as context_cmd
from llm_wiki_engine import query_result_format
from .services import extraction_service as extract_cmd
from .api_types import (
    CalleesResult,
    CallersResult,
    ConceptResult,
    ConceptSectionsResult,
    ContextMetadataDetails,
    ContextPayload,
    DataFlowForEntrypointResult,
    DependencyNeighborhoodResult,
    DocumentationQueryResult,
    DocumentationExportResult,
    DoctorResult,
    DoctorV3Result,
    DoctorV4Result,
    EvidenceExplanationResult,
    ExtractSourceResult,
    FlowForEntrypointResult,
    FlowSegmentResult,
    KnowledgeMode,
    KnowledgeCoverageResult,
    NativeInspectionResult,
    MarkdownContextResult,
    PagesForSymbolResult,
    RelatedConceptsResult,
    TypedGraphTraversalResult,
    WikiPage,
    WikiPageCounts,
    WikiPagesResult,
    SearchResult,
    MaintenanceQueueResult,
    MaintenanceStatusResult,
    MaintenanceAdoptionResult,
    MaintenanceAcknowledgmentResult,
    MaintenanceRecoveryResult,
)
from .config import (
    DEFAULT_WIKI_DIR,
    PathValidationError,
    validate_path,
    validate_source_root,
)
from llm_wiki_engine import context_packet as context_packet_service
from .services import context_packet_builder
from .services.context_budget import BudgetedContext as BudgetedContext
from .services.token_counting import TokenCounter as TokenCounter
from llm_wiki_engine.workflow_profile import (
    WorkflowProfile as WorkflowProfile, WorkflowPolicy as WorkflowPolicy, WorkflowRequestError,
)
from llm_wiki_engine.task_contract import TaskContext as TaskContext
from .services.task_compact import CompactTaskContext as CompactTaskContext
from .services.context_session import (
    ContextSession as _ContextSession, SessionReply as SessionReply,
    CompactSessionReply as CompactSessionReply, CanonicalReceipt as CanonicalReceipt,
)
from llm_wiki_engine.context_knowledge_contract import (
    KNOWLEDGE_MODE_REQUEST_FIELD,
    KNOWLEDGE_MODE_VALUES,
)
from llm_wiki_engine import wiki_surface
from llm_wiki_engine.contracts import (
    BOOTSTRAP_SUMMARY_SCHEMA_VERSION,
    CONTEXT_KNOWLEDGE_PROTOCOL_VERSION,
    DOCUMENTATION_AGENT_PACKET_SCHEMA_VERSION,
    DOCUMENTATION_AGENT_RESULT_SCHEMA_VERSION,
    DOCUMENTATION_FINAL_REPORT_SCHEMA_VERSION,
    DOCUMENTATION_MODEL_ROUTING_SCHEMA_VERSION,
    DOCUMENTATION_MODEL_SELECTION_SCHEMA_VERSION,
    DOCUMENTATION_RUN_SCHEMA_VERSION,
    DOCUMENTATION_VERIFICATION_SCHEMA_VERSION,
    DOCTOR_SCHEMA_VERSION,
    EXTRACT_SCHEMA_VERSION,
    P0_CALIBRATION_AGENT_PACKET_SCHEMA_VERSION,
    P0_CALIBRATION_AGENT_RESULT_SCHEMA_VERSION,
    P0_CALIBRATION_DECISION_SCOPE,
    P0_CALIBRATION_DISPATCH_RECEIPT_SCHEMA_VERSION,
    P0_CALIBRATION_RUN_SCHEMA_VERSION,
    P0_CALIBRATION_VERIFICATION_REPORT_SCHEMA_VERSION,
    QUALIFIED_CONTEXT_PACKET_SCHEMA_VERSION,
    QUALIFIED_CONTEXT_PACKET_KNOWLEDGE_SCHEMA_VERSION,
)
from .services.bootstrap_service import (
    BootstrapContractError,
    BootstrapExtractionError,
    BootstrapRequestError,
    BootstrapRequest,
    BootstrapResult,
    BootstrapServiceError,
)
from .services.lint_request import LintRequest, LintRequestError
from .services.migrate_service import MigrateError, MigrateOutcome, MigrateRequest, MigrateRequestError
from .services.sync_service import SyncError, SyncOutcome, SyncRequest, SyncRequestError
from .services.dependencies import analyze_dependencies
from .services.doctor_service import build_doctor_report
from .services.documentation_queries import (
    _attach_query_result_byte_bound,
    DocumentationGraphQueryService,
    DocumentationQueryError,
    MAX_QUERY_OFFSET,
    QUERY_IDENTITY_BYTE_LIMIT,
    QUERY_PROJECTIONS,
    compact_stored_knowledge_concept,
    compact_stored_source_relationship,
    fit_documentation_query_result,
    surface_page_records,
)
from .services.documentation_query_builder import (
    build_live_documentation_query_service,
    build_snapshot_documentation_query_service,
    normalize_concept_coordinate,
    normalize_documentation_query_limit,
    normalize_documentation_query_text,
    normalize_supplied_paths,
    supplied_paths_from_unified_diff,
)
from llm_wiki_engine.knowledge_verification import (
    attach_machine_verification_read_view,
    verification_summaries_for_concepts,
)
from llm_wiki_engine.knowledge_graph import (
    CORE_RELATIONSHIP_KINDS,
    GRAPH_ORIGINS,
    GRAPH_RESOLUTIONS,
)
from .services.documentation_model_policy import (
    DocumentationModelEscalationRule,
    DocumentationModelOverride,
    DocumentationModelPolicyError,
    DocumentationModelRoute,
    DocumentationModelRoutingPolicy,
    DocumentationModelRoutingRequest,
    DocumentationModelSelection,
    select_documentation_model,
    validate_documentation_model_selection,
)
from .services.documentation_policy import DocumentationPolicyError
from .services.publication_maintenance import (
    build_publication_patch as _build_publication_patch,
    prepare_publication_maintenance as _prepare_publication_maintenance,
)
from .services.documentation_run import (
    DocumentationAgentPacket,
    DocumentationAgentResult,
    DocumentationIntegrityError,
    DocumentationIntakeBrief,
    DocumentationRun,
    DocumentationRunError,
    DocumentationRunStatus,
    DocumentationSchemaError,
    DocumentationTransitionError,
    DocumentationVerificationReport,
    build_documentation_agent_packet,
    export_documentation_run as _export_documentation_run_service,
    get_documentation_run_status,
    prepare_documentation_run,
    record_documentation_agent_result,
    verify_documentation_run,
)
from .services.documentation_wiki_input import (
    DocumentationWikiInputError,
    DocumentationWikiSnapshot,
    adopt_documentation_wiki_snapshot,
    fingerprint_documentation_wiki_input,
)

from .services.entrypoints import build_flow
from llm_wiki_engine.wiki_surface_index import evaluate_surface_index
from .services.source_snapshot import SourceSnapshotError
from llm_wiki_engine.source_selection import SourceSelectionError
from llm_wiki_engine.knowledge_coverage import KNOWLEDGE_COVERAGE_SCHEMA_VERSION
from .services.native_inspection import NATIVE_INSPECTION_SCHEMA_VERSION

if TYPE_CHECKING:
    from .services.calibration.controller import (
        P0CalibrationAgentPacket,
        P0CalibrationAgentResult,
        P0CalibrationDispatchReceipt,
        P0CalibrationError,
        P0CalibrationIntegrityError,
        P0CalibrationRecoveryError,
        P0CalibrationRun,
        P0CalibrationSchemaError,
        P0CalibrationStatus,
        P0CalibrationTransitionError,
        P0CalibrationVerificationReport,
    )
    from .services.calibration.host_broker import (
        HostBrokerAuthenticationError,
        HostBrokerAuthenticationProof,
        HostBrokerAuthenticationUnavailable,
        HostBrokerAuthenticator,
    )

QualifiedContextPacket = context_packet_service.QualifiedContextPacket
ContextPacketValidation = context_packet_service.ContextPacketValidation
ContextBasisComparison = context_packet_builder.ContextBasisComparison
ContextPacketReconciliation = context_packet_builder.ContextPacketReconciliation
ContextPacketError = context_packet_service.ContextPacketError
ContextPacketMalformedError = context_packet_service.ContextPacketMalformedError
ContextPacketSourceMutationError = (
    context_packet_builder.ContextPacketSourceMutationError
)
ContextPacketUnavailableError = context_packet_builder.ContextPacketUnavailableError
ContextPacketPathPolicyError = context_packet_service.ContextPacketPathPolicyError

_CALIBRATION_CONTROLLER_TYPE_EXPORTS = frozenset(
    {
        "P0CalibrationAgentPacket",
        "P0CalibrationAgentResult",
        "P0CalibrationDispatchReceipt",
        "P0CalibrationError",
        "P0CalibrationIntegrityError",
        "P0CalibrationRecoveryError",
        "P0CalibrationRun",
        "P0CalibrationSchemaError",
        "P0CalibrationStatus",
        "P0CalibrationTransitionError",
        "P0CalibrationVerificationReport",
    }
)
_CALIBRATION_HOST_TYPE_EXPORTS = frozenset(
    {
        "HostBrokerAuthenticationError",
        "HostBrokerAuthenticationProof",
        "HostBrokerAuthenticationUnavailable",
        "HostBrokerAuthenticator",
    }
)
_CALIBRATION_CONTROLLER_MODULES = frozenset(
    {
        "llm_wiki_cli.services.calibration.controller",
        "llm_wiki_cli.services.documentation_calibration_controller",
    }
)
_CALIBRATION_HOST_MODULES = frozenset(
    {
        "llm_wiki_cli.services.calibration.host_broker",
        "llm_wiki_cli.services.documentation_calibration_host_broker",
    }
)
_CALIBRATION_TYPE_EXPORTS = (
    _CALIBRATION_CONTROLLER_TYPE_EXPORTS | _CALIBRATION_HOST_TYPE_EXPORTS
)


def _load_calibration_type_exports(names: frozenset[str]) -> None:
    """Populate explicitly requested calibration types for runtime introspection."""

    controller_names = names & _CALIBRATION_CONTROLLER_TYPE_EXPORTS
    if controller_names:
        from .services.calibration import controller

        globals().update((name, getattr(controller, name)) for name in controller_names)
    host_names = names & _CALIBRATION_HOST_TYPE_EXPORTS
    if host_names:
        from .services.calibration import host_broker

        globals().update((name, getattr(host_broker, name)) for name in host_names)


class _LazyCalibrationAnnotations(dict[str, Any]):
    """Load calibration types only when an annotation consumer evaluates them."""

    def __init__(
        self,
        annotations: Mapping[str, Any],
        *,
        exports: frozenset[str],
    ) -> None:
        super().__init__(annotations)
        self._exports = exports

    def _resolve(self) -> None:
        _load_calibration_type_exports(self._exports)

    def __getitem__(self, key: str) -> Any:
        self._resolve()
        return super().__getitem__(key)

    def __iter__(self) -> Iterator[str]:
        self._resolve()
        return super().__iter__()

    def copy(self) -> dict[str, Any]:
        self._resolve()
        return super().copy()

    def items(self) -> Any:
        self._resolve()
        return super().items()

    def keys(self) -> Any:
        self._resolve()
        return super().keys()

    def values(self) -> Any:
        self._resolve()
        return super().values()


def _defer_calibration_annotations(
    function: Callable[..., Any],
) -> None:
    """Keep type hints lazy and resolvable across a public wrapper chain."""

    current: Any = function
    seen: set[int] = set()
    while callable(current) and id(current) not in seen:
        seen.add(id(current))
        annotations = dict(getattr(current, "__annotations__", {}))
        exports = frozenset(
            export
            for export in _CALIBRATION_TYPE_EXPORTS
            if any(export in str(annotation) for annotation in annotations.values())
        )
        current.__annotations__ = _LazyCalibrationAnnotations(
            annotations,
            exports=exports,
        )
        current = getattr(current, "__wrapped__", None)


def __getattr__(name: str) -> Any:
    """Resolve supported calibration types only when callers request them."""

    if name not in _CALIBRATION_TYPE_EXPORTS:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    _load_calibration_type_exports(frozenset({name}))
    return globals()[name]


def __dir__() -> list[str]:
    """Include lazy public types in module introspection."""

    return sorted(
        set(globals())
        | _CALIBRATION_CONTROLLER_TYPE_EXPORTS
        | _CALIBRATION_HOST_TYPE_EXPORTS
    )


class LlmWikiApiError(RuntimeError):
    """Base exception raised by the supported Python API."""

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: Mapping[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.details = None if details is None else dict(details)


class InvalidRequestError(LlmWikiApiError):
    """Raised when arguments or a submitted request contract are invalid."""


class WorkspaceStateError(LlmWikiApiError):
    """Raised when workspace state or an operational dependency is unusable."""


class ArtifactIntegrityError(LlmWikiApiError):
    """Raised when persisted or supplied artifact integrity cannot be trusted."""


# Compatibility aliases retain the original catch points while making every
# raised API exception one of the stable taxonomy leaves above.
PathPolicyError = InvalidRequestError
ExtractionError = WorkspaceStateError
BootstrapError = WorkspaceStateError

_API_ERROR_LEAVES = (
    InvalidRequestError,
    WorkspaceStateError,
    ArtifactIntegrityError,
)


def _normalize_optional_knowledge_mode(value: object) -> KnowledgeMode | None:
    if value is None:
        return None
    if not isinstance(value, str) or value not in KNOWLEDGE_MODE_VALUES:
        choices = ", ".join(repr(item) for item in KNOWLEDGE_MODE_VALUES)
        raise InvalidRequestError(
            f"knowledge_mode must be one of {choices}, or None",
            code="invalid-request",
            details={"field": KNOWLEDGE_MODE_REQUEST_FIELD},
        )
    return cast(KnowledgeMode, value)


def _required_knowledge_failure(exc: BaseException) -> dict[str, Any] | None:
    current: BaseException | None = exc
    seen: set[int] = set()
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        code = getattr(current, "code", None)
        if code == "knowledge-required-unavailable" or type(current).__name__ == (
            "KnowledgeRequiredUnavailableError"
        ):
            details = getattr(current, "details", None)
            if isinstance(details, Mapping):
                copied = dict(details)
                nested = copied.get("error")
                if isinstance(nested, Mapping):
                    return dict(nested)
                return copied
            break
        current = current.__cause__ or current.__context__
    if current is None:
        return None
    return {
        "code": "knowledge-required-unavailable",
        "field": KNOWLEDGE_MODE_REQUEST_FIELD,
        "mode": "required",
        "availability": "degraded",
        "reason": "knowledge-required-unavailable",
        "fallback_evidence": [],
        "recovery_command": "none-required",
        "mutation_permitted": False,
    }


def _raise_required_knowledge_api_error(exc: BaseException) -> None:
    details = _required_knowledge_failure(exc)
    if details is None:
        return
    raise WorkspaceStateError(
        str(exc),
        code="knowledge-required-unavailable",
        details=details,
    ) from exc


def _path_error_field(message: str) -> str:
    if "--src-dir" in message:
        return "src_dir"
    if "--wiki-dir" in message:
        return "wiki_dir"
    return "path"


def _raise_context_packet_api_error(exc: BaseException) -> NoReturn:
    """Keep packet exception catch points while preserving safe failure details."""
    _raise_required_knowledge_api_error(exc)
    failure = context_packet_builder.describe_context_packet_error(exc)
    leaf = (
        WorkspaceStateError
        if failure["code"] in {
            "context-read-mutated", "context-packet-unavailable", "workspace-state-error"
        }
        else InvalidRequestError
    )
    raise leaf(
        failure["message"], code=failure["code"], details=failure["details"]
    ) from exc


def _wiki_path_policy_details(exc: BaseException) -> dict[str, Any]:
    details: dict[str, Any] = {"field": "wiki_dir"}
    current: BaseException | None = exc
    seen: set[int] = set()
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        if isinstance(current, wiki_surface.WikiSurfacePathError):
            details["path"] = current.relative_path
            break
        current = current.__cause__ or current.__context__
    return details


_WIKI_INPUT_ARTIFACT_CATEGORIES = frozenset(
    {
        "input_changed_during_snapshot",
        "knowledge_artifact_orphan",
        "knowledge_schema_unsupported",
        "manifest_schema_invalid",
        "manifest_schema_unsupported",
        "metadata_corrupt",
        "metadata_pair_incomplete",
        "native_artifact_form_invalid",
        "native_artifact_invalid",
        "native_artifact_marker_mismatch",
        "native_artifact_marker_missing",
        "native_artifact_set_incomplete",
        "native_markdown_snapshot_invalid",
        "native_markdown_snapshot_mismatch",
        "native_page_parity_mismatch",
        "snapshot_hash_mismatch",
        "surface_schema_invalid",
        "surface_schema_unsupported",
    }
)
_WIKI_INPUT_WORKSPACE_CATEGORIES = frozenset(
    {
        "input_missing",
        "input_not_directory",
        "input_unreadable",
        "secure_copy_unavailable",
        "secure_input_traversal_unavailable",
        "source_not_directory",
        "source_unavailable",
        "workspace_copy_failed",
        "workspace_rollback_failed",
        "workspace_unreadable",
        "workspace_unwritable",
    }
)


_P = ParamSpec("_P")
_R = TypeVar("_R")


def _caused_by(exc: BaseException, expected: type[BaseException]) -> bool:
    """Return whether an explicitly chained cause has the requested type."""

    current = exc.__cause__
    seen: set[int] = set()
    while current is not None and id(current) not in seen:
        if isinstance(current, expected):
            return True
        seen.add(id(current))
        current = current.__cause__
    return False


def _has_exception_origin(
    exc: BaseException,
    module_names: frozenset[str],
) -> bool:
    """Return whether one exception inherits from a named service module."""

    return any(base.__module__ in module_names for base in type(exc).__mro__)


def _calibration_error_category(exc: Exception) -> str | None:
    """Classify calibration failures without importing calibration on core paths."""

    if _has_exception_origin(exc, _CALIBRATION_CONTROLLER_MODULES):
        from .services.calibration import controller

        if isinstance(
            exc,
            (
                controller.P0CalibrationIntegrityError,
                controller.P0CalibrationRecoveryError,
            ),
        ):
            return "artifact"
        if isinstance(exc, controller.P0CalibrationSchemaError):
            return "invalid"
        if isinstance(
            exc,
            (
                controller.P0CalibrationTransitionError,
                controller.P0CalibrationError,
            ),
        ):
            return "workspace"
    if _has_exception_origin(exc, _CALIBRATION_HOST_MODULES):
        from .services.calibration import host_broker

        if isinstance(exc, host_broker.HostBrokerAuthenticationError):
            return "invalid"
    return None


def _raise_api_error(exc: Exception) -> NoReturn:
    """Translate one internal exception at the supported API boundary."""

    _raise_required_knowledge_api_error(exc)
    if isinstance(exc, context_packet_service.ContextPacketError):
        _raise_context_packet_api_error(exc)
    if isinstance(exc, WorkflowRequestError):
        raise InvalidRequestError(str(exc), code="invalid-request", details={"field": exc.field}) from exc
    if _is_maintenance_error(exc):
        _raise_maintenance_api_error(exc)
    for leaf in _API_ERROR_LEAVES:
        if isinstance(exc, leaf):
            raise leaf(str(exc)) from exc
    if isinstance(exc, wiki_surface.WikiSurfacePathError):
        raise PathPolicyError(
            str(exc),
            code="path-policy-error",
            details=_wiki_path_policy_details(exc),
        ) from exc
    calibration_category = _calibration_error_category(exc)
    if calibration_category == "artifact":
        raise ArtifactIntegrityError(str(exc)) from exc
    if calibration_category == "invalid":
        raise InvalidRequestError(str(exc)) from exc
    if calibration_category == "workspace":
        raise WorkspaceStateError(str(exc)) from exc
    if isinstance(exc, (PathValidationError, DocumentationPolicyError)) and (
        _caused_by(exc, OSError)
    ):
        raise WorkspaceStateError(str(exc)) from exc
    if isinstance(exc, DocumentationWikiInputError):
        category = getattr(exc, "category", "invalid_wiki_input")
        if category in _WIKI_INPUT_ARTIFACT_CATEGORIES:
            raise ArtifactIntegrityError(str(exc)) from exc
        if category in _WIKI_INPUT_WORKSPACE_CATEGORIES:
            raise WorkspaceStateError(str(exc)) from exc
        raise InvalidRequestError(str(exc)) from exc
    if isinstance(
        exc,
        (DocumentationIntegrityError,),
    ):
        raise ArtifactIntegrityError(str(exc)) from exc
    if isinstance(
        exc,
        (
            DocumentationSchemaError,
            PathValidationError,
            DocumentationQueryError,
            DocumentationPolicyError,
            DocumentationModelPolicyError,
            BootstrapRequestError,
            wiki_surface.WikiSurfaceError,
            context_cmd.ProtocolRequestError,
            AttributeError,
            ValueError,
            TypeError,
            LookupError,
        ),
    ):
        raise InvalidRequestError(str(exc)) from exc
    if isinstance(
        exc,
        (
            BootstrapExtractionError,
            BootstrapContractError,
            BootstrapServiceError,
            DocumentationTransitionError,
            DocumentationRunError,
            extract_cmd.ExtractorFailureError,
            OSError,
            RuntimeError,
        ),
    ):
        raise WorkspaceStateError(str(exc)) from exc
    raise WorkspaceStateError(str(exc)) from exc


def _is_maintenance_error(exc: Exception) -> bool:
    return type(exc).__module__ in {
        "llm_wiki_engine.maintenance_protocol",
        "llm_wiki_engine.maintenance_shapes",
        "llm_wiki_engine.maintenance_state",
    } and type(exc).__name__ in {"MaintenanceProtocolError", "MaintenanceError"}


def _raise_maintenance_api_error(exc: Exception) -> NoReturn:
    reason = getattr(exc, "reason", getattr(exc, "code", "maintenance-unavailable"))
    details = {"reason": reason, "field": getattr(exc, "field", "maintenance")}
    if reason in {
        "schema-invalid", "identity-invalid", "coordinate-invalid", "target-invalid",
        "selector-limit", "actor-invalid", "recovery-path", "recovery-source",
        "recovery-intent", "registration-invalid", "record-collision",
        "invalid-request", "record-not-found",
    }:
        raise InvalidRequestError(str(exc), code="invalid-request", details=details) from exc
    if reason in {
        "state-changed", "basis-changed", "stale-acknowledgment", "source-changed",
        "wiki-changed", "recovery-conflict", "recovery-newer-owner", "lock-order",
        "knowledge-unavailable", "owner-missing", "adoption-missing", "owner-incompatible",
        "not-adopted", "mapping-unresolved", "basis-unavailable", "prose-reanchor-required",
    }:
        raise WorkspaceStateError(str(exc), code="maintenance-conflict", details=details) from exc
    raise ArtifactIntegrityError(str(exc), code="maintenance-integrity", details=details) from exc


def _bounded_helper_diagnostic(value: str) -> str:
    if len(value) <= 500:
        return value
    # Command failures start with the tool and exit status, and often end
    # with the compiler or package manager's actual diagnosis.
    return value[:125] + " … " + value[-372:]


def _raise_helper_preparation_api_error(exc: BaseException) -> None:
    """Keep preparation failures operational even through service wrappers."""
    current: BaseException | None = exc
    seen: set[int] = set()
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        if _has_exception_origin(current, frozenset({
            "llm_wiki_cli.services.helper_cache",
        })):
            from .services.helper_cache import HelperPreparationError
            if isinstance(current, HelperPreparationError):
                language = current.language if isinstance(current.language, str) and current.language in {
                    "typescript", "go", "rust", "haskell",
                } else "unknown"
                reason = _bounded_helper_diagnostic(str(current.reason))
                details = {"field": "helper_preparation", "language": language, "reason": reason}
                message = f"{language} helper preparation failed: {reason}"
                if current.cache_root is not None:
                    details["cache_root"] = _bounded_helper_diagnostic(str(current.cache_root))
                    message += f" (cache: {details['cache_root']})"
                raise WorkspaceStateError(
                    message,
                    code="helper-preparation-failed",
                    details=details,
                ) from exc
        current = current.__cause__ or current.__context__


def _api_boundary(
    function: Callable[_P, _R],
    *,
    translate_error: Callable[[Exception], NoReturn] = _raise_api_error,
) -> Callable[_P, _R]:
    """Wrap a synchronous public callable in the stable exception taxonomy."""

    signature = inspect.signature(function)

    @wraps(function)
    def wrapped(*args: _P.args, **kwargs: _P.kwargs) -> _R:
        # Invocation-shape TypeError remains Python's normal call contract; only
        # failures raised after a valid call enters the API taxonomy.
        supplied = signature.bind(*args, **kwargs)
        try:
            from .services.helper_runtime import (
                current_helper_operation, helper_operation,
            )
            # Preserve the public bool defaults: omission means an ordinary
            # workspace read, while explicit True at the operation boundary
            # retains the strict no-preparation contract. Nested API calls
            # inherit the caller's operation rather than interpreting internal
            # forwarded defaults as a new user instruction.
            active = current_helper_operation()
            requested_read = supplied.arguments.get("read_only")
            if "read_only" in supplied.arguments and type(requested_read) is not bool:
                raise InvalidRequestError(
                    "read_only must be a boolean", code="invalid-request",
                    details={"field": "read_only"},
                )
            policy = "never" if active is None and requested_read is True else None
            cache = supplied.arguments.get("helper_cache_dir")
            if cache is not None and not isinstance(cache, (str, Path)):
                raise InvalidRequestError(
                    "helper_cache_dir must be a path", code="invalid-request",
                    details={"field": "helper_cache_dir"},
                )
            cache_dir = str(cache) if isinstance(cache, (str, Path)) else None
            with helper_operation(policy, fresh=active is None, cache_dir=cache_dir):
                return function(*args, **kwargs)
        except LlmWikiApiError as exc:
            _raise_helper_preparation_api_error(exc)
            if translate_error is _raise_api_error and type(exc) in _API_ERROR_LEAVES:
                raise
            translate_error(exc)
        except Exception as exc:
            _raise_helper_preparation_api_error(exc)
            translate_error(exc)

    setattr(wrapped, "__llm_wiki_api_boundary__", True)
    return wrapped


@contextmanager
def helper_preparation(
    policy: Literal["auto", "never"], *, cache_dir: str | Path | None = None,
    progress: Callable[[str], None] | None = None,
) -> Iterator[None]:
    """Configure managed helper setup for calls made inside this scope.

    Each top-level API call still receives its own immutable helper bindings.
    ``never`` also provides an explicit opt-out inside another operation.
    Caller-block exceptions are preserved unchanged.
    """
    from .services.helper_runtime import helper_policy

    if cache_dir is not None and not isinstance(cache_dir, (str, Path)):
        raise InvalidRequestError(
            "cache_dir must be a path", code="invalid-request",
            details={"field": "cache_dir"},
        )
    if progress is not None and not callable(progress):
        raise InvalidRequestError(
            "progress must be a callback", code="invalid-request",
            details={"field": "progress"},
        )
    manager = helper_policy(policy, cache_dir=None if cache_dir is None else str(cache_dir),
                            progress=progress)
    try:
        manager.__enter__()
    except Exception as exc:
        _raise_api_error(exc)
    try:
        yield
    finally:
        manager.__exit__(None, None, None)


setattr(helper_preparation, "__llm_wiki_api_boundary__", True)


_NATIVE_QUERY_ERROR_FIELDS = frozenset(
    {
        "request",
        "operation",
        "value",
        "basis",
        "offset",
        "locator_or_exact_route",
        "limit",
        "paths",
        "diff",
        "direction",
        "kinds",
        "origins",
        "resolutions",
        "ownership",
        "include_evidence",
        "include_raw_evidence",
        "read",
        "source_policy",
        "projection",
        "allow_full_inventory",
        "source_selection",
        "src_dir",
        "wiki_dir",
        "path",
        "read_only",
        "allow_external_src",
        "helper_cache_dir",
        "live",
        "service",
        "context",
    }
)


def _raise_native_query_api_error(exc: Exception) -> NoReturn:
    """Retain public catch points while exposing only fixed query diagnostics."""
    from llm_wiki_engine.knowledge_loader import KnowledgeStateLoadError
    from llm_wiki_engine.knowledge_storage import KnowledgeStorageError
    from llm_wiki_engine.validation import require_portable_relative_path

    chain: list[BaseException] = []
    current: BaseException | None = exc
    seen: set[int] = set()
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        chain.append(current)
        current = current.__cause__

    try:
        _raise_api_error(exc)
    except LlmWikiApiError as mapped:
        leaf = type(mapped)
        default_code = (
            "invalid-request"
            if isinstance(mapped, InvalidRequestError)
            else "artifact-integrity-error"
            if isinstance(mapped, ArtifactIntegrityError)
            else "workspace-state-error"
        )
        supplied_code = exc.code if isinstance(exc, LlmWikiApiError) else mapped.code
        code = (
            supplied_code
            if isinstance(supplied_code, str) and supplied_code
            in {
                "invalid-request",
                "artifact-integrity-error",
                "workspace-state-error",
                "context-read-mutated",
                "path-policy-error",
                "full-inventory-required",
            }
            else default_code
        )
        field = "request"
        for item in chain:
            details = getattr(item, "details", None)
            candidate = details.get("field") if isinstance(details, Mapping) else None
            candidate = candidate or getattr(item, "field", None)
            if isinstance(candidate, str) and candidate in _NATIVE_QUERY_ERROR_FIELDS:
                field = candidate
                if candidate != "request":
                    break
        if any(isinstance(item, SourceSelectionError) for item in chain):
            field = "source_selection"
        path_error = next(
            (item for item in chain if isinstance(item, PathValidationError)), None
        )
        if path_error is not None and field == "request":
            field = context_packet_builder.describe_context_packet_error(path_error)[
                "details"
            ]["field"]
        mutation = next(
            (
                item
                for item in chain
                if isinstance(
                    item, context_packet_builder.ContextPacketSourceMutationError
                )
            ),
            None,
        )
        load_error = next(
            (item for item in chain if isinstance(item, KnowledgeStateLoadError)), None
        )
        storage_error = next((item for item in chain if isinstance(item, KnowledgeStorageError)), None)
        if mutation is not None:
            leaf, code = WorkspaceStateError, "context-read-mutated"
            field = "wiki_dir" if mutation.facet == "wiki" else "src_dir"
        elif any(
            isinstance(item, (SourceSnapshotError, extract_cmd.ExtractorFailureError))
            for item in chain
        ) or any(
            isinstance(item, context_cmd.ProtocolRequestError)
            and getattr(item, "field", None) == "src_dir"
            for item in chain
        ):
            leaf, code, field = WorkspaceStateError, "workspace-state-error", "src_dir"
        elif any(
            isinstance(item, context_packet_builder.ContextPacketUnavailableError)
            for item in chain
        ):
            leaf, code = WorkspaceStateError, "workspace-state-error"
        elif storage_error is not None:
            field = "wiki_dir"
            if storage_error.code == "storage-mutation":
                leaf, code = WorkspaceStateError, "context-read-mutated"
            elif storage_error.code in {"storage-budget-exhausted", "storage-limit"}:
                leaf, code, field = WorkspaceStateError, "workspace-state-error", "max_wiki_bytes"
            else:
                leaf, code = ArtifactIntegrityError, "artifact-integrity-error"
        elif load_error is not None:
            missing = all(
                issue.code == "artifact-absent" for issue in load_error.issues
            )
            leaf = WorkspaceStateError if missing else ArtifactIntegrityError
            code = "workspace-state-error" if missing else "artifact-integrity-error"
            field = "wiki_dir"
        elif path_error is not None:
            failure = context_packet_builder.describe_context_packet_error(path_error)
            code, field = failure["code"], failure["details"]["field"]
            leaf = (
                WorkspaceStateError
                if code == "workspace-state-error"
                else InvalidRequestError
            )
        elif any(isinstance(item, wiki_surface.WikiSurfacePathError) for item in chain):
            leaf, code, field = InvalidRequestError, "path-policy-error", "wiki_dir"

        if code == "context-read-mutated":
            message = (
                "Source or wiki changed during the read. Retry with stable inputs."
            )
        elif code == "path-policy-error":
            message = "Path must stay within the allowed workspace and satisfy its path policy."
        elif code == "full-inventory-required":
            message = (
                "Set allow_full_inventory=true to authorize a full-inventory query."
            )
        elif issubclass(leaf, WorkspaceStateError):
            message = (
                "A required documentation input or read capability is unavailable. "
                "Check access and prepared helpers. Run llm-wiki doctor --capabilities "
                "with the same source root (--src-dir), source selection, and helper cache. "
                "If a helper needs "
                "preparation, use its recovery command in an authorized setup step, "
                "then retry the original read."
            )
        elif issubclass(leaf, ArtifactIntegrityError):
            message = "Documentation artifacts do not satisfy the supported integrity contract."
        else:
            message = {
                "limit": "limit must be a positive integer; values above 100 are capped.",
                "basis": "The flow binding is invalid or changed; restart with the same source selection, producer and traversal options.",
                "offset": "Supply a valid offset from a bound flow-segment follow-up.",
                "kinds": "Supply an iterable with at most 100 values and supported relationship kinds.",
                "origins": "Supply an iterable with at most 100 values and supported origins.",
                "resolutions": "Supply an iterable with at most 100 values and supported resolutions.",
                "source_selection": "Supply the recorded --source-selection profile; run llm-wiki sync after an intentional profile change.",
                "read": "Supply read 'full' or 'selected'; a selected read takes neither raw evidence nor source discovery.",
                "projection": "Supply projection 'full' or 'compact'.",
                "value": f"Supply a nonempty query of at most {QUERY_IDENTITY_BYTE_LIMIT} UTF-8 bytes.",
                "locator_or_exact_route": f"Supply an exact coordinate of at most {QUERY_IDENTITY_BYTE_LIMIT} UTF-8 bytes.",
            }.get(
                field,
                "Invalid documentation query input. Check the documented type, value and bounds.",
            )
        cause = (
            exc.__cause__
            if isinstance(exc, LlmWikiApiError) and exc.__cause__ is not None
            else exc
        )
        safe_details = {"field": field}
        if code == "path-policy-error" and field == "wiki_dir":
            # Preserve the existing safe, wiki-relative recovery coordinate;
            # never retain an arbitrary path from caller-supplied exceptions.
            for item in chain:
                if isinstance(item, (wiki_surface.WikiSurfacePathError,
                                     context_packet_service.ContextPacketPathPolicyError)):
                    try:
                        path = require_portable_relative_path(item.relative_path)
                    except (TypeError, ValueError):
                        break
                    if len(path.encode("utf-8")) <= QUERY_IDENTITY_BYTE_LIMIT:
                        safe_details["path"] = path
                    break
        raise leaf(f"{field}: {message}", code=code, details=safe_details) from cause


def _native_query_boundary(function: Callable[_P, _R]) -> Callable[_P, _R]:
    return _api_boundary(function, translate_error=_raise_native_query_api_error)


@_native_query_boundary
@ac.comparison_entrypoint
def get_knowledge_coverage(
    *,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    live: bool = False,
    service: DocumentationGraphQueryService | None = None,
    allow_external_src: bool = False,
    source_selection: str | Path | None = None,
    helper_cache_dir: str | Path | None = None,
    comparison_policy: str | None = None,
) -> KnowledgeCoverageResult:
    """Explain modeled coverage from a snapshot, live capture or existing service.

    A supplied service retains its captured read scope. Source/helper options
    apply only to a new live capture; this operation never initializes agents
    or writes projections.
    """
    from llm_wiki_engine.knowledge_consumption import (
        KnowledgeReadView,
        load_knowledge_read_view,
    )
    from llm_wiki_engine.knowledge_coverage import build_knowledge_coverage

    for field, value in (("live", live), ("allow_external_src", allow_external_src)):
        if not isinstance(value, bool):
            raise InvalidRequestError(
                "must be a boolean", code="invalid-request", details={"field": field}
            )
    if helper_cache_dir is not None and not isinstance(helper_cache_dir, (str, Path)):
        raise InvalidRequestError(
            "helper cache must be a path",
            code="invalid-request",
            details={"field": "helper_cache_dir"},
        )
    if service is not None:
        if (
            live
            or source_selection is not None
            or helper_cache_dir is not None
            or src_dir != "."
            or wiki_dir != DEFAULT_WIKI_DIR
            or allow_external_src
        ):
            raise InvalidRequestError(
                "service owns its read scope",
                code="invalid-request",
                details={"field": "service"},
            )
        view = getattr(service, "knowledge_view", None)
        if not isinstance(view, KnowledgeReadView):
            raise InvalidRequestError(
                "service requires a native read view",
                code="invalid-request",
                details={"field": "service"},
            )
        return cast(KnowledgeCoverageResult, build_knowledge_coverage(view))
    if live:
        captured = context_packet_builder.capture_context_read(
            src_dir,
            wiki_dir,
            read_only=True,
            allow_external_src=allow_external_src,
            source_selection=source_selection,
            helper_cache_dir=None
            if helper_cache_dir is None
            else str(helper_cache_dir),
        )
        payload = build_knowledge_coverage(captured.knowledge_view)
        context_packet_builder._assert_source_unchanged(
            captured.source_snapshot, captured.source_anchor
        )
        context_packet_builder._assert_wiki_unchanged(
            captured.wiki_root, captured.wiki_anchor
        )
    else:
        wiki_root = _validate_wiki_dir(wiki_dir)
        anchor = context_packet_builder._wiki_anchor(wiki_root)
        view = load_knowledge_read_view(wiki_root, snapshot_only=True)
        payload = build_knowledge_coverage(view)
        context_packet_builder._assert_wiki_unchanged(wiki_root, anchor)
    return cast(KnowledgeCoverageResult, payload)


@_native_query_boundary
@ac.comparison_entrypoint
def inspect_concept(
    locator_or_exact_route: object,
    *,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    live: bool = False,
    limit: int = 20,
    include_evidence: bool = False,
    allow_external_src: bool = False,
    source_selection: str | Path | None = None,
    helper_cache_dir: str | Path | None = None,
    comparison_policy: str | None = None,
) -> NativeInspectionResult:
    """Inspect a concept, typed edges, sections and coverage from one read.

    Snapshot-only by default. ``live=True`` performs one full source capture.
    Each collection uses ``limit`` (capped at 100); each query retains its
    64 KiB bound, and the whole result is capped at 256 KiB. Edge evidence is
    opt-in. Source/wiki mutation during composition aborts the operation.
    """
    from .services.native_inspection import inspect_native_concept

    query = _normalize_query_input(
        lambda: normalize_concept_coordinate(locator_or_exact_route)
    )
    bounded_limit = _normalize_query_limit(limit)
    for field, value in (
        ("live", live),
        ("include_evidence", include_evidence),
        ("allow_external_src", allow_external_src),
    ):
        if not isinstance(value, bool):
            raise InvalidRequestError(
                "must be a boolean", code="invalid-request", details={"field": field}
            )
    if helper_cache_dir is not None and not isinstance(helper_cache_dir, (str, Path)):
        raise InvalidRequestError(
            "must be a path",
            code="invalid-request",
            details={"field": "helper_cache_dir"},
        )
    return cast(
        NativeInspectionResult,
        inspect_native_concept(
            query,
            src_dir=src_dir,
            wiki_root=_validate_wiki_dir(wiki_dir),
            live=live,
            limit=bounded_limit,
            include_evidence=include_evidence,
            allow_external_src=allow_external_src,
            source_selection=source_selection,
            helper_cache_dir=helper_cache_dir,
        ),
    )


@_api_boundary
def bootstrap_wiki(
    source_root: str,
    wiki_root: str,
    *,
    depth: str = "full",
    skip_workflows: bool = False,
    skip_flows: bool = False,
    skip_data_flow: bool = False,
    skip_dependencies: bool = False,
    api_contracts: bool = False,
    openapi_file: str | None = None,
    dependency_graph_detail: str = "auto",
    overwrite: bool = False,
    helper_cache_dir: str | None = None,
    include_tests: list[str] | None = None,
    trust_source_plugins: bool = False,
    source_selection: str | Path | None = None,
    knowledge_format: str | None = None,
) -> BootstrapResult:
    """Build a first-use deterministic wiki through the typed service boundary.

    The library boundary always uses source-adapter behavior and therefore does
    not install or rewrite target-repository agent instructions. ``overwrite``
    remains in the signature for compatibility, but ``True`` is rejected before
    source extraction or target writes.
    """

    request = BootstrapRequest(
        source_root=source_root,
        wiki_root=wiki_root,
        depth=depth,
        skip_workflows=skip_workflows,
        skip_flows=skip_flows,
        skip_data_flow=skip_data_flow,
        skip_dependencies=skip_dependencies,
        api_contracts=api_contracts,
        openapi_file=openapi_file,
        dependency_graph_detail=dependency_graph_detail,
        overwrite=overwrite,
        source_adapter=True,
        helper_cache_dir=helper_cache_dir,
        include_tests=include_tests,
        trust_source_plugins=trust_source_plugins,
        source_selection=source_selection,
        knowledge_format=knowledge_format,
    )
    try:
        return bootstrap_cmd.execute_bootstrap(request)
    except BootstrapRequestError as exc:
        raise InvalidRequestError(str(exc)) from exc
    except BootstrapContractError as exc:
        raise WorkspaceStateError(str(exc)) from exc
    except BootstrapServiceError as exc:
        raise WorkspaceStateError(str(exc)) from exc


@_api_boundary
def sync_wiki(
    source_root: str,
    wiki_root: str,
    *,
    dry_run: bool = False,
    force: bool = False,
    preserve_semantic: bool = True,
    initialize_surfaces: list[str] | None = None,
    flow_categories: list[str] | None = None,
    exclude_tests: bool = False,
    include_tests: list[str] | None = None,
    openapi_file: str | None = None,
    clear_openapi_file: bool = False,
    helper_cache_dir: str | None = None,
    trust_source_plugins: bool = False,
    source_selection: str | Path | None = None,
    knowledge_format: str | None = None,
    rebuild_knowledge: bool = False,
    retire_missing_sources: Iterable[str] | None = None,
    retire_missing_pages: Iterable[str] | None = None,
    release_historical_pages: Iterable[str] | None = None,
    expected_historical_release: str | None = None,
) -> SyncOutcome:
    """Incrementally update a managed wiki from its source tree.

    Runs the same sync as ``llm-wiki sync`` without its console output.
    Source plugins load only when ``trust_source_plugins`` is true. A wiki
    that sync cannot update (for example one without a manifest) raises
    :class:`WorkspaceStateError`; contradictory options raise
    :class:`InvalidRequestError`.
    """

    from llm_wiki_engine.host import discarding_output
    from .services.sync_runtime import execute_sync

    request = SyncRequest(
        source_root=source_root,
        wiki_root=wiki_root,
        dry_run=dry_run,
        force=force,
        plugins=trust_source_plugins,
        preserve_semantic=preserve_semantic,
        initialize_surfaces=initialize_surfaces,
        flow_categories=flow_categories,
        exclude_tests=exclude_tests,
        include_tests=include_tests,
        openapi_file=openapi_file,
        clear_openapi_file=clear_openapi_file,
        helper_cache_dir=helper_cache_dir,
        source_selection=source_selection,
        knowledge_format=knowledge_format,
        rebuild_knowledge=rebuild_knowledge,
        retire_missing_sources=retire_missing_sources,
        retire_missing_pages=retire_missing_pages,
        release_historical_pages=release_historical_pages,
        expected_historical_release=expected_historical_release,
    )
    try:
        with discarding_output():
            return execute_sync(request)
    except SyncRequestError as exc:
        raise InvalidRequestError(str(exc)) from exc
    except SyncError as exc:
        raise WorkspaceStateError(str(exc)) from exc


@_api_boundary
def migrate_wiki(
    source_root: str,
    wiki_root: str,
    *,
    dry_run: bool = False,
    chunk_size: int | None = None,
    chunk: int | None = None,
    plan_chunks: bool = False,
    trust_source_plugins: bool = False,
    source_selection: str | Path | None = None,
) -> MigrateOutcome:
    """Bring a wiki written by an older llm-wiki to the current page naming.

    Runs the same migration as ``llm-wiki migrate`` without its console
    output. ``chunk_size`` splits the work into reviewable chunks and
    ``chunk`` applies one of them. Project plugins load only when
    ``trust_source_plugins`` is true. A wiki the migration cannot read raises
    :class:`WorkspaceStateError`; invalid options raise
    :class:`InvalidRequestError`.
    """

    from llm_wiki_engine.host import discarding_output
    from .services.migrate_runtime import execute_migrate

    request = MigrateRequest(
        source_root=source_root,
        wiki_root=wiki_root,
        dry_run=dry_run,
        chunk_size=chunk_size,
        chunk=chunk,
        plan_chunks=plan_chunks,
        plugins=trust_source_plugins,
        source_selection=source_selection,
    )
    try:
        with discarding_output():
            return execute_migrate(request)
    except MigrateRequestError as exc:
        raise InvalidRequestError(str(exc)) from exc
    except MigrateError as exc:
        raise WorkspaceStateError(str(exc)) from exc


@_api_boundary
def lint_wiki(
    source_root: str,
    wiki_root: str,
    *,
    strict: bool = False,
    knowledge_drift_report: bool = False,
    include_tests: list[str] | None = None,
    helper_cache_dir: str | None = None,
    trust_source_plugins: bool = False,
    source_selection: str | Path | None = None,
    media_size_warn_bytes: int | None = None,
) -> dict[str, Any]:
    """Check a wiki against its source tree and return the lint report.

    Runs the same checks as ``llm-wiki lint`` without its console output and
    returns the JSON-ready report: ``ok``, ``issue_count``, ``issues`` and
    ``diagnostics``. A failing lint is a result, not an error. Project plugins
    run only when ``trust_source_plugins`` is true. Paths outside the
    workspace raise :class:`InvalidRequestError`.
    """

    from llm_wiki_engine.host import discarding_output
    from .services.lint_service import execute_lint, report_to_dict

    request = LintRequest(
        wiki_root=wiki_root,
        source_root=source_root,
        strict=strict,
        plugins=trust_source_plugins,
        knowledge_drift_report=knowledge_drift_report,
        include_tests=include_tests,
        helper_cache_dir=helper_cache_dir,
        source_selection=source_selection,
        media_size_warn_bytes=media_size_warn_bytes,
    )
    try:
        with discarding_output():
            report = execute_lint(request)
    except LintRequestError as exc:
        raise InvalidRequestError(str(exc)) from exc
    return report_to_dict(report)


@_api_boundary
def extract_source(
    src_dir: str = ".",
    *,
    changed: bool = False,
    summary: bool = False,
    deep: bool = False,
    paths: list[str] | None = None,
    package: str | None = None,
    include_empty: bool = False,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> ExtractSourceResult:
    """Return the stable ``llm-wiki extract`` JSON payload as a dict."""
    try:
        result = extract_cmd.build_extract_payload(
            src_dir,
            changed=changed,
            summary=summary,
            deep=deep,
            paths=paths,
            package_filter=package,
            include_empty=include_empty,
            allow_external_src=allow_external_src,
            read_only=read_only,
            source_selection=source_selection,
        )
    except PathValidationError as exc:
        if _caused_by(exc, OSError):
            raise WorkspaceStateError(
                str(exc),
                code="workspace-state-error",
                details={"field": _path_error_field(str(exc))},
            ) from exc
        raise PathPolicyError(
            str(exc),
            code="path-policy-error",
            details={"field": _path_error_field(str(exc))},
        ) from exc
    except extract_cmd.ExtractorFailureError as exc:
        raise WorkspaceStateError(str(exc)) from exc
    except ValueError as exc:
        raise InvalidRequestError(str(exc)) from exc
    return cast(ExtractSourceResult, result.payload)


@overload
def build_context(
    src_dir: str = ".",
    *,
    budget: int = 32000,
    format: Literal["json"] = "json",
    focus: str | list[str] = "changed",
    filters: dict[str, Any] | None = None,
    wiki_dir: str = DEFAULT_WIKI_DIR,
    prefer_fresh: bool = False,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
    knowledge_mode: KnowledgeMode | None = None,
    comparison_policy: str | None = None,
) -> ContextPayload: ...


@overload
def build_context(
    src_dir: str = ".",
    *,
    budget: int = 32000,
    format: Literal["markdown"],
    focus: str | list[str] = "changed",
    filters: dict[str, Any] | None = None,
    wiki_dir: str = DEFAULT_WIKI_DIR,
    prefer_fresh: bool = False,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
    knowledge_mode: KnowledgeMode | None = None,
    comparison_policy: str | None = None,
) -> MarkdownContextResult: ...


@overload
def build_context(
    src_dir: str = ".",
    *,
    budget: int = 32000,
    format: str,
    focus: str | list[str] = "changed",
    filters: dict[str, Any] | None = None,
    wiki_dir: str = DEFAULT_WIKI_DIR,
    prefer_fresh: bool = False,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
    knowledge_mode: KnowledgeMode | None = None,
    comparison_policy: str | None = None,
) -> ContextPayload | MarkdownContextResult: ...


@_api_boundary
@ac.comparison_entrypoint
def build_context(
    src_dir: str = ".",
    *,
    budget: int = 32000,
    format: str = "json",
    focus: str | list[str] = "changed",
    filters: dict[str, Any] | None = None,
    wiki_dir: str = DEFAULT_WIKI_DIR,
    prefer_fresh: bool = False,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
    knowledge_mode: KnowledgeMode | None = None,
    comparison_policy: str | None = None,
) -> ContextPayload | MarkdownContextResult:
    """Return a supported context payload without depending on CLI internals."""
    focus_values = _normalise_focus(focus)
    selected_mode = _normalize_optional_knowledge_mode(knowledge_mode)
    request = {
        "protocol": (
            context_cmd.PROTOCOL_VERSION
            if selected_mode is None
            else CONTEXT_KNOWLEDGE_PROTOCOL_VERSION
        ),
        "budget_tokens": budget,
        "focus": focus_values,
        "format": format,
        "filters": {} if filters is None else filters,
        "prefer_fresh": prefer_fresh,
    }
    if selected_mode is not None:
        request[KNOWLEDGE_MODE_REQUEST_FIELD] = selected_mode
    try:
        validated = context_cmd._validate_protocol_request(request)
        payload, warnings = context_cmd._build_context(
            src_dir,
            validated["budget_tokens"],
            validated["format"],
            validated["focus"],
            validated["filters"],
            prefer_fresh=validated["prefer_fresh"],
            emit_warnings=False,
            allow_external_src=allow_external_src,
            read_only=read_only,
            wiki_dir=wiki_dir,
            source_selection=source_selection,
            knowledge_mode=validated.get(KNOWLEDGE_MODE_REQUEST_FIELD),
            include_plugins=True,
        )
    except PathValidationError as exc:
        if _caused_by(exc, OSError):
            raise WorkspaceStateError(
                str(exc),
                code="workspace-state-error",
                details={"field": _path_error_field(str(exc))},
            ) from exc
        raise PathPolicyError(
            str(exc),
            code="path-policy-error",
            details={"field": _path_error_field(str(exc))},
        ) from exc
    except context_cmd.KnowledgeRequiredUnavailableError as exc:
        _raise_required_knowledge_api_error(exc)
        raise WorkspaceStateError(str(exc)) from exc
    except context_cmd.ProtocolRequestError as exc:
        _raise_required_knowledge_api_error(exc)
        if exc.field == "wiki_dir":
            raise PathPolicyError(
                str(exc),
                code="path-policy-error",
                details=_wiki_path_policy_details(exc),
            ) from exc
        if exc.field == "src_dir":
            raise WorkspaceStateError(str(exc)) from exc
        raise InvalidRequestError(
            str(exc),
            code="invalid-request",
            details={"field": exc.field},
        ) from exc

    if validated["format"] == "markdown":
        return cast(
            MarkdownContextResult,
            {
                "content": context_cmd._render_markdown(payload),
                "payload": payload,
                "warnings": warnings,
            },
        )

    result: dict[str, Any] = dict(payload)
    if warnings:
        result["warnings"] = warnings
    return cast(ContextPayload, result)


@_api_boundary
@ac.comparison_entrypoint
def build_budgeted_context(
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    request: Mapping[str, Any] | None = None,
    *,
    counter: TokenCounter | None = None,
    allow_external_src: bool = False,
    source_selection: str | Path | None = None,
    comparison_policy: str | None = None,
) -> BudgetedContext:
    """Render budgeted v3 or compact v4 context with a trusted token counter."""
    from .services.context_budget import build_budgeted_context as build

    return build(
        src_dir, wiki_dir, request, counter=counter,
        allow_external_src=allow_external_src, source_selection=source_selection,
    )


@_api_boundary
def search_wiki(
    query: str, *, src_dir: str = ".", wiki_dir: str = DEFAULT_WIKI_DIR,
    kinds: list[str] | None = None, limit: int = 20,
    mode: Literal["ranked", "ranked-v1", "ranked-v2", "substring"] = "ranked",
    source_selection: str | Path | None = None, allow_external_src: bool = False,
    include_source: bool = False,
    discovery: Literal["qualified-v1"] | None = None,
) -> SearchResult:
    """Search canonical wiki pages with bounded, deterministic lexical ranking."""
    from llm_wiki_engine.search_service import search_wiki as search
    from llm_wiki_engine.search_discovery import DiscoveryError, MAX_DISCOVERY_BYTES

    try:
        return cast(SearchResult, search(query, src_dir=src_dir, wiki_dir=wiki_dir,
                kinds=kinds, limit=limit, mode=mode, source_selection=source_selection,
                allow_external_src=allow_external_src, include_source=include_source,
                discovery=discovery))
    except DiscoveryError as exc:
        raise InvalidRequestError(str(exc), code=exc.code,
            details={"reason": exc.code, "field": exc.field,
                     "max_bytes": MAX_DISCOVERY_BYTES, "required_bytes": exc.required_bytes}) from exc


@_api_boundary
def validate_budgeted_context(
    rendered: str, request: Mapping[str, Any], *, counter: TokenCounter,
) -> dict[str, Any]:
    """Validate a canonical budgeted response and its declared accounting boundary."""
    from .services.context_budget import validate_budgeted_context as validate

    return validate(rendered, request, counter=counter)


@_api_boundary
@ac.comparison_entrypoint
def export_context_metadata(
    input_path: str | Path,
    output_path: str | Path,
    *,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    allow_external_src: bool = False,
    source_selection: str | Path | None = None,
    comparison_policy: str | None = None,
) -> ContextMetadataDetails:
    """Recover the complete source classification into a new local detail file."""
    from llm_wiki_engine.context_budget_format import BudgetedContextResponseError
    from llm_wiki_engine.source_metadata import SourceMetadataError
    from .services.context_metadata_export import ContextMetadataDriftError, export_context_metadata as export

    try:
        return export(
            input_path, output_path, src_dir=src_dir, wiki_dir=wiki_dir,
            allow_external_src=allow_external_src, source_selection=source_selection,
        )
    except (BudgetedContextResponseError, SourceMetadataError) as exc:
        raise ArtifactIntegrityError(str(exc)) from exc
    except ContextMetadataDriftError as exc:
        raise WorkspaceStateError(str(exc)) from exc


@_api_boundary
def load_workflow_profile(
    path: str | Path, *, policy: WorkflowPolicy | None = None,
) -> WorkflowProfile:
    """Load an explicitly selected profile within trusted host ceilings."""
    from llm_wiki_engine.workflow_profile import load_profile

    return load_profile(path, policy=policy)


@_api_boundary
@ac.comparison_entrypoint
def build_task_context(
    request: Mapping[str, Any], *, src_dir: str = ".", wiki_dir: str = DEFAULT_WIKI_DIR,
    profile: WorkflowProfile | Mapping[str, Any] | None = None,
    policy: WorkflowPolicy | None = None, counter: TokenCounter | None = None,
    allow_external_src: bool = False, source_selection: str | Path | None = None,
    helper_cache_dir: str | None = None, cancelled: Callable[[], bool] | None = None,
    comparison_policy: str | None = None,
) -> TaskContext:
    """Compose bounded qualified evidence; coverage does not mean task correctness."""
    from .services.task_context import build_task_context as build

    return build(request, src_dir=src_dir, wiki_dir=wiki_dir, profile=profile, policy=policy,
                 counter=counter, allow_external_src=allow_external_src, source_selection=source_selection,
                 helper_cache_dir=helper_cache_dir, cancelled=cancelled)


@_api_boundary
def validate_task_context(
    rendered: str, request: Mapping[str, Any], *,
    profile: WorkflowProfile | Mapping[str, Any] | None = None,
    policy: WorkflowPolicy | None = None, counter: TokenCounter | None = None,
) -> dict[str, Any]:
    """Validate task/request binding, evidence coverage, packet and accounting."""
    from .services.task_context import validate_task_context as validate

    return validate(rendered, request, profile=profile, policy=policy, counter=counter)


@_api_boundary
def expand_task_storage_receipt(receipt: Mapping[str, Any]) -> dict[str, Any]:
    """Expand compact storage proof data; validate its task binding separately."""
    from llm_wiki_engine.storage_receipts import expand_storage_receipt

    return expand_storage_receipt(receipt)


@_api_boundary
@ac.comparison_entrypoint
def build_compact_task_context(
    request: Mapping[str, Any], *, view_options: Mapping[str, Any] | None = None,
    src_dir: str = ".", wiki_dir: str = DEFAULT_WIKI_DIR,
    profile: WorkflowProfile | Mapping[str, Any] | None = None,
    policy: WorkflowPolicy | None = None, counter: TokenCounter | None = None,
    allow_external_src: bool = False, source_selection: str | Path | None = None,
    helper_cache_dir: str | None = None, cancelled: Callable[[], bool] | None = None,
    comparison_policy: str | None = None,
) -> CompactTaskContext:
    """Build an opt-in view while retaining its exact canonical host receipt."""
    from .services.task_compact_delivery import build_compact_task_context as build

    return build(request, view_options=view_options, src_dir=src_dir, wiki_dir=wiki_dir,
        profile=profile, policy=policy, counter=counter, allow_external_src=allow_external_src,
        source_selection=source_selection, helper_cache_dir=helper_cache_dir, cancelled=cancelled)


@_api_boundary
def render_compact_task_context(
    canonical_text: str, request: Mapping[str, Any], *, view_options: Mapping[str, Any],
    profile: WorkflowProfile | Mapping[str, Any] | None = None,
    policy: WorkflowPolicy | None = None, counter: TokenCounter | None = None,
) -> CompactTaskContext:
    """Present validated saved evidence without claiming current disk validation."""
    from .services.task_compact import render_compact_task_context as render

    return render(canonical_text, request, view_options=view_options,
                  profile=profile, policy=policy, counter=counter)


@_api_boundary
def validate_compact_task_context(
    compact_text: str, canonical_text: str, request: Mapping[str, Any], *,
    view_options: Mapping[str, Any], profile: WorkflowProfile | Mapping[str, Any] | None = None,
    policy: WorkflowPolicy | None = None, counter: TokenCounter | None = None,
) -> dict[str, Any]:
    """Validate a complete view against the original canonical request and receipt."""
    from .services.task_compact import validate_compact_task_context as validate

    return validate(compact_text, canonical_text, request, view_options=view_options,
                    profile=profile, policy=policy, counter=counter)


@_api_boundary
def expand_compact_task_context(
    compact_text: str, canonical_text: str, request: Mapping[str, Any], *,
    view_options: Mapping[str, Any], profile: WorkflowProfile | Mapping[str, Any] | None = None,
    policy: WorkflowPolicy | None = None, counter: TokenCounter | None = None,
) -> dict[str, Any]:
    """Recover projected facts only after full canonical and view validation."""
    from .services.task_compact import expand_compact_task_context as expand

    return expand(compact_text, canonical_text, request, view_options=view_options,
                  profile=profile, policy=policy, counter=counter)


@_api_boundary
@ac.comparison_entrypoint
def reconcile_task_context(
    rendered: str, request: Mapping[str, Any], *, src_dir: str = ".", wiki_dir: str = DEFAULT_WIKI_DIR,
    profile: WorkflowProfile | Mapping[str, Any] | None = None,
    policy: WorkflowPolicy | None = None, counter: TokenCounter | None = None,
    allow_external_src: bool = False, source_selection: str | Path | None = None,
    helper_cache_dir: str | None = None,
    comparison_policy: str | None = None,
) -> dict[str, Any]:
    """Validate saved task context and reconcile through one fresh scoped read."""
    from .services.task_context import reconcile_task_context as reconcile

    return reconcile(rendered, request, src_dir=src_dir, wiki_dir=wiki_dir, profile=profile,
        policy=policy, counter=counter, allow_external_src=allow_external_src,
        source_selection=source_selection, helper_cache_dir=helper_cache_dir)


class ContextSession(_ContextSession):
    """Explicit disposable reuse, with the public API error contract."""

    @_api_boundary
    def read(self, request: Mapping[str, Any], *, if_result_id: str | None = None,
             delta: bool = False, reuse: bool = True,
             cancelled: Callable[[], bool] | None = None) -> SessionReply:
        return super().read(request, if_result_id=if_result_id, delta=delta, reuse=reuse, cancelled=cancelled)

    @_api_boundary
    def read_compact(
        self, request: Mapping[str, Any], *, view_options: Mapping[str, Any] | None = None,
        if_result_id: str | None = None, if_view_id: str | None = None,
        delta: bool = False, reuse: bool = True,
        cancelled: Callable[[], bool] | None = None,
    ) -> CompactSessionReply:
        return super().read_compact(request, view_options=view_options,
            if_result_id=if_result_id, if_view_id=if_view_id, delta=delta,
            reuse=reuse, cancelled=cancelled)

    @_api_boundary
    def canonical_receipt(
        self, request_id: str, result_id: str, *, current: bool = False,
        cancelled: Callable[[], bool] | None = None,
    ) -> CanonicalReceipt:
        return super().canonical_receipt(request_id, result_id,
                                         current=current, cancelled=cancelled)

    @_api_boundary
    def hint(self, *, unsaved_buffers: bool = False) -> None:
        super().hint(unsaved_buffers=unsaved_buffers)

    @_api_boundary
    def close(self) -> None:
        super().close()


@_api_boundary
@ac.comparison_entrypoint
def open_context_session(
    *, src_dir: str = ".", wiki_dir: str = DEFAULT_WIKI_DIR,
    profile: WorkflowProfile | Mapping[str, Any] | None = None,
    policy: WorkflowPolicy | None = None, counter: TokenCounter | None = None,
    source_selection: str | Path | None = None, helper_cache_dir: str | None = None,
    allow_external_src: bool = False, max_entries: int = 8,
    max_bytes: int = 16_777_216, ttl_seconds: float = 300,
    comparison_policy: str | None = None,
) -> ContextSession:
    """Create an explicitly owned, bounded, in-memory context session."""
    return ContextSession(src_dir=src_dir, wiki_dir=wiki_dir, profile=profile, policy=policy,
        counter=counter, source_selection=source_selection, helper_cache_dir=helper_cache_dir,
        allow_external_src=allow_external_src, max_entries=max_entries, max_bytes=max_bytes,
        ttl_seconds=ttl_seconds)


@_api_boundary
def apply_task_delta(
    base: str, delta: Mapping[str, Any], request: Mapping[str, Any], *,
    profile: WorkflowProfile | Mapping[str, Any] | None = None,
    policy: WorkflowPolicy | None = None, counter: TokenCounter | None = None,
) -> TaskContext:
    """Reconstruct and validate a delta against its exact canonical base."""
    from .services.context_session import apply_task_delta as apply

    return apply(base, delta, request, profile=profile, policy=policy, counter=counter)


@_api_boundary
def build_maintenance_queue(
    src_dir: str = ".", wiki_dir: str = DEFAULT_WIKI_DIR, *, limit: int = 30,
    allow_external_src: bool = False, source_selection: str | Path | None = None,
    helper_cache_dir: str | None = None,
) -> MaintenanceQueueResult:
    """Return advisory maintenance evidence without applying recommendations."""
    from .services.maintenance_queue import build_maintenance_queue as build

    return cast(MaintenanceQueueResult, build(src_dir, wiki_dir, limit=limit,
                allow_external_src=allow_external_src, source_selection=source_selection,
                helper_cache_dir=helper_cache_dir))


@_api_boundary
def adopt_maintenance(
    src_dir: str = ".", wiki_dir: str = DEFAULT_WIKI_DIR, *,
    recovery_dir: str | Path, manifest_format: Literal["v7", "indexed-v8"] | None = None,
    source_selection: str | Path | None = None, helper_cache_dir: str | None = None,
    allow_external_src: bool = False,
) -> MaintenanceAdoptionResult:
    """Explicitly adopt durable ordinary review without granting approval."""
    from .services.maintenance_service import adopt_maintenance_authority
    if type(allow_external_src) is not bool or manifest_format not in {None, "v7", "indexed-v8"}:
        raise ValueError("Unsupported maintenance adoption options")
    return cast(MaintenanceAdoptionResult, adopt_maintenance_authority(
        src_dir, _validate_wiki_dir(wiki_dir), recovery_dir=recovery_dir,
        manifest_format=manifest_format, source_selection=source_selection,
        helper_cache_dir=helper_cache_dir, allow_external_src=allow_external_src,
    ))


@_api_boundary
def get_maintenance_status(
    src_dir: str = ".", wiki_dir: str = DEFAULT_WIKI_DIR, *,
    live: bool = True, record_id: str | None = None, limit: int = 30,
    source_selection: str | Path | None = None, helper_cache_dir: str | None = None,
    allow_external_src: bool = False,
) -> MaintenanceStatusResult:
    """Read bounded recorded/current review state without altering authority."""
    from .services.maintenance_service import get_maintenance_status_authority
    from .services.maintenance_queue import validate_queue_limit
    if type(live) is not bool or type(allow_external_src) is not bool:
        raise ValueError("Maintenance status boolean options must be booleans")
    validate_queue_limit(limit)
    return cast(MaintenanceStatusResult, get_maintenance_status_authority(
        src_dir, _validate_wiki_dir(wiki_dir), live=live, record_id=record_id, limit=limit,
        source_selection=source_selection, helper_cache_dir=helper_cache_dir,
        allow_external_src=allow_external_src,
    ))


@_api_boundary
def acknowledge_maintenance(
    src_dir: str = ".", wiki_dir: str = DEFAULT_WIKI_DIR, *,
    record_id: str, expected_state_hash: str, expected_basis: Mapping[str, Any],
    actor_kind: Literal["agent", "human"], actor_id: str,
    recovery_dir: str | Path | None = None,
    source_selection: str | Path | None = None, helper_cache_dir: str | None = None,
    allow_external_src: bool = False,
) -> MaintenanceAcknowledgmentResult:
    """Acknowledge exactly reviewed current source/prose with an explicit actor."""
    from .services.maintenance_service import acknowledge_maintenance_authority
    from llm_wiki_engine.maintenance_state import _detached, maintenance_core
    if type(allow_external_src) is not bool:
        raise ValueError("allow_external_src must be a boolean")
    basis = _detached(expected_basis)
    core = maintenance_core()
    core.validate_schema("maintenance-event-v1", {
        "schema_version": "llm-wiki-maintenance-event/v1", "kind": "acknowledge",
        "record_id": record_id, "expected_state_hash": expected_state_hash,
        "basis": basis,
        "actor": {"kind": actor_kind, "actor_id": actor_id, "authority": "ordinary-maintenance"},
    })
    core._coordinate(basis["coordinate"])
    core._target(basis["target"])
    return cast(MaintenanceAcknowledgmentResult, acknowledge_maintenance_authority(
        src_dir, _validate_wiki_dir(wiki_dir), record_id=record_id,
        expected_state_hash=expected_state_hash, expected_basis=basis,
        actor_kind=actor_kind, actor_id=actor_id, recovery_dir=recovery_dir,
        source_selection=source_selection, helper_cache_dir=helper_cache_dir,
        allow_external_src=allow_external_src,
    ))


@_api_boundary
def recover_maintenance(
    wiki_dir: str = DEFAULT_WIKI_DIR, *, recovery_dir: str | Path,
    expected_adoption_id: str, src_dir: str | None = None,
    allow_prepared_adoption: bool = False, allow_captured_preimage: bool = False,
) -> MaintenanceRecoveryResult:
    """Restore verified authority; unanchored authored bytes require later sync."""
    from .services.maintenance_service import recover_maintenance_authority
    from llm_wiki_engine.maintenance_state import _identity
    if type(allow_prepared_adoption) is not bool or type(allow_captured_preimage) is not bool:
        raise ValueError("Maintenance recovery modes must be booleans")
    _identity(expected_adoption_id)
    return cast(MaintenanceRecoveryResult, recover_maintenance_authority(
        _validate_wiki_dir(wiki_dir), recovery_dir=recovery_dir,
        expected_adoption_id=expected_adoption_id, src_dir=src_dir,
        allow_prepared_adoption=allow_prepared_adoption,
        allow_captured_preimage=allow_captured_preimage,
    ))


@_api_boundary
@ac.comparison_entrypoint
def build_qualified_context(
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    request: Mapping[str, Any] | None = None,
    *,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
    knowledge_mode: KnowledgeMode | None = None,
    comparison_policy: str | None = None,
) -> QualifiedContextPacket:
    """Build a canonical in-memory qualified-context packet."""

    selected_mode = _normalize_optional_knowledge_mode(knowledge_mode)
    packet_request: Mapping[str, Any] | None = request
    if selected_mode is not None:
        if request is not None and KNOWLEDGE_MODE_REQUEST_FIELD in request:
            raise InvalidRequestError(
                "knowledge_mode cannot be supplied both as an API parameter "
                "and in the packet request",
                code="invalid-request",
                details={"field": KNOWLEDGE_MODE_REQUEST_FIELD},
            )
        supplied_protocol = None if request is None else request.get("protocol")
        if supplied_protocol is not None and (
            not isinstance(supplied_protocol, str)
            or supplied_protocol
            not in {
                context_cmd.PROTOCOL_VERSION,
                CONTEXT_KNOWLEDGE_PROTOCOL_VERSION,
            }
        ):
            raise InvalidRequestError(
                "protocol is not supported",
                code="invalid-request",
                details={"field": "protocol"},
            )
        if request is None:
            packet_request = {
                "protocol": CONTEXT_KNOWLEDGE_PROTOCOL_VERSION,
                "budget_tokens": 32_000,
                "focus": ["changed", "neighbors"],
                "format": "json",
                "filters": {},
                "prefer_fresh": False,
                KNOWLEDGE_MODE_REQUEST_FIELD: selected_mode,
            }
        else:
            packet_request = {
                **request,
                "protocol": CONTEXT_KNOWLEDGE_PROTOCOL_VERSION,
                KNOWLEDGE_MODE_REQUEST_FIELD: selected_mode,
            }

    try:
        packet = context_packet_builder.build_qualified_context(
            src_dir,
            wiki_dir,
            packet_request,
            allow_external_src=allow_external_src,
            read_only=read_only,
            source_selection=source_selection,
        )
    except (
        PathValidationError,
        context_packet_service.ContextPacketError,
        context_cmd.ProtocolRequestError,
        context_cmd.KnowledgeRequiredUnavailableError,
        ValueError, TypeError,
    ) as exc:
        _raise_context_packet_api_error(exc)
    return packet


@_api_boundary
def validate_context_packet(
    packet_bytes: bytes | bytearray | memoryview,
) -> ContextPacketValidation:
    """Validate canonical packet bytes without claiming live currentness."""

    try:
        validation = context_packet_service.validate_context_packet(packet_bytes)
    except (context_packet_service.ContextPacketError, ValueError, TypeError) as exc:
        _raise_context_packet_api_error(exc)
    return validation


@_api_boundary
def compare_context_packet_basis(
    packet_bytes: bytes | bytearray | memoryview,
    expected_basis: Mapping[str, Any],
) -> ContextBasisComparison:
    """Compare caller basis without upgrading it to a currentness claim."""

    try:
        comparison = context_packet_builder.compare_context_packet_basis(
            packet_bytes,
            expected_basis,
        )
    except (context_packet_service.ContextPacketError, ValueError, TypeError) as exc:
        _raise_context_packet_api_error(exc)
    return comparison


@_api_boundary
@ac.comparison_entrypoint
def reconcile_context_packet(
    packet_bytes: bytes | bytearray | memoryview,
    src_dir: str = ".",
    *,
    wiki_dir: str = DEFAULT_WIKI_DIR,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
    comparison_policy: str | None = None,
) -> ContextPacketReconciliation:
    """Reconcile packet facets against one fresh official read."""

    try:
        reconciliation = context_packet_builder.reconcile_context_packet(
            packet_bytes,
            src_dir,
            wiki_dir,
            allow_external_src=allow_external_src,
            read_only=read_only,
            source_selection=source_selection,
        )
    except (
        PathValidationError,
        context_packet_service.ContextPacketError,
        context_cmd.ProtocolRequestError,
        context_cmd.KnowledgeRequiredUnavailableError,
        ValueError, TypeError,
    ) as exc:
        _raise_context_packet_api_error(exc)
    return reconciliation


@_api_boundary
def list_wiki_pages(wiki_dir: str = DEFAULT_WIKI_DIR) -> WikiPagesResult:
    """Return registry-backed wiki page metadata without source extraction."""
    try:
        wiki_root = _validate_wiki_dir(wiki_dir)
        pages = [
            _wiki_page_payload(page)
            for page in wiki_surface.collect_wiki_pages(wiki_root)
        ]
    except PathValidationError as exc:
        raise PathPolicyError(str(exc)) from exc
    except wiki_surface.WikiSurfacePathError as exc:
        raise PathPolicyError(
            str(exc),
            code="path-policy-error",
            details=_wiki_path_policy_details(exc),
        ) from exc
    except wiki_surface.WikiSurfaceError as exc:
        raise InvalidRequestError(str(exc)) from exc
    except OSError as exc:
        raise WorkspaceStateError(str(exc)) from exc

    return {
        "wiki_dir": _display_path(wiki_root),
        "counts": _wiki_page_counts(pages),
        "pages": pages,
    }


@_api_boundary
def get_analysis_input_status(*, limit: int = 20) -> dict[str, Any]:
    """Read bounded installed-provider census diagnostics, without source execution."""
    from .services.analysis_capture import analysis_input_status

    return analysis_input_status(limit=limit)


@overload
def doctor(
    src_dir: str = ".", *, wiki_dir: str = DEFAULT_WIKI_DIR, strict: bool = False,
    allow_external_src: bool = False, source_selection: str | Path | None = None,
    report_schema: Literal["v1", "auto"] = "auto",
    comparison_policy: str | None = None,
) -> DoctorResult: ...


@overload
def doctor(
    src_dir: str = ".", *, wiki_dir: str = DEFAULT_WIKI_DIR, strict: bool = False,
    allow_external_src: bool = False, source_selection: str | Path | None = None,
    report_schema: Literal["v3"],
    comparison_policy: str | None = None,
) -> DoctorV3Result: ...


@overload
def doctor(
    src_dir: str = ".", *, wiki_dir: str = DEFAULT_WIKI_DIR, strict: bool = False,
    allow_external_src: bool = False, source_selection: str | Path | None = None,
    report_schema: Literal["v4"], comparison_policy: str | None = None,
) -> DoctorV4Result: ...


@_api_boundary
@ac.comparison_entrypoint
def doctor(
    src_dir: str = ".",
    *,
    wiki_dir: str = DEFAULT_WIKI_DIR,
    strict: bool = False,
    allow_external_src: bool = False,
    source_selection: str | Path | None = None,
    report_schema: Literal["auto", "v1", "v3", "v4"] = "auto",
    comparison_policy: str | None = None,
) -> DoctorResult:
    """Return the stable read-only knowledge health report."""

    report = build_doctor_report(
        wiki_dir,
        src_dir,
        strict=strict,
        allow_external_src=allow_external_src,
        source_selection=source_selection,
        report_schema=report_schema,
    )
    return cast(DoctorResult, report.to_payload(**({"report_schema": report_schema} if report_schema != "auto" else {})))


@_native_query_boundary
@ac.comparison_entrypoint
def build_documentation_query_service(
    src_dir: str = ".",
    *,
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
    helper_cache_dir: str | Path | None = None,
    comparison_policy: str | None = None,
) -> DocumentationGraphQueryService:
    """Build a supported graph query service over derived documentation data."""
    try:
        for field, value in (
            ("read_only", read_only),
            ("allow_external_src", allow_external_src),
        ):
            if not isinstance(value, bool):
                raise InvalidRequestError(
                    "must be a boolean",
                    code="invalid-request",
                    details={"field": field},
                )
        if helper_cache_dir is not None and not isinstance(
            helper_cache_dir, (str, Path)
        ):
            raise InvalidRequestError(
                "must be a path",
                code="invalid-request",
                details={"field": "helper_cache_dir"},
            )
        bounded_limit = normalize_documentation_query_limit(limit)
        src_root = validate_source_root(
            src_dir,
            "--src-dir",
            allow_external=allow_external_src,
        )
        wiki_root = _validate_wiki_dir(wiki_dir)
        if not src_root.is_dir():
            raise WorkspaceStateError(
                "Source directory is unavailable.",
                code="workspace-state-error",
                details={"field": "src_dir"},
            )
        helper_options: dict[str, Any] = (
            {}
            if helper_cache_dir is None
            else {"helper_cache_dir": Path(helper_cache_dir)}
        )
        return build_live_documentation_query_service(
            source_root=src_root,
            wiki_root=wiki_root,
            limit=bounded_limit,
            read_only=read_only,
            include_plugins=False,
            source_selection=source_selection,
            extract_payload_builder=extract_cmd.build_extract_payload,
            source_snapshot_builder=extract_cmd.build_source_snapshot,
            call_edge_resolver=extract_cmd.resolve_call_edges,
            flow_builder=build_flow,
            surface_evaluator=evaluate_surface_index,
            knowledge_view_builder=context_cmd._build_context_knowledge_view,
            query_surface_builder=context_cmd._context_query_surface,
            dependency_analyzer=analyze_dependencies,
            verification_view_attacher=attach_machine_verification_read_view,
            verification_summarizer=verification_summaries_for_concepts,
            service_factory=DocumentationGraphQueryService,
            **helper_options,
        )
    except LlmWikiApiError:
        raise
    except PathValidationError as exc:
        if _caused_by(exc, OSError):
            raise WorkspaceStateError(str(exc)) from exc
        raise PathPolicyError(str(exc)) from exc
    except extract_cmd.ExtractorFailureError as exc:
        raise WorkspaceStateError(str(exc)) from exc
    except DocumentationQueryError as exc:
        field = "limit" if str(exc).startswith("limit ") else "request"
        raise InvalidRequestError(
            str(exc),
            code="invalid-request",
            details={"field": field},
        ) from exc
    except ValueError as exc:
        raise InvalidRequestError(
            str(exc),
            code="invalid-request",
            details={"field": "request"},
        ) from exc
    except OSError as exc:
        raise WorkspaceStateError(str(exc)) from exc


_KNOWLEDGE_QUERY_DIRECTIONS = ("inbound", "outbound", "both")
_KNOWLEDGE_QUERY_KINDS = ("derived_from", "links_to")
_SECTION_OWNERSHIP_VALUES = ("generated", "semantic", "mixed", "unknown")
_TYPED_QUERY_DIRECTIONS = ("incoming", "outgoing", "both")
MAX_QUERY_FILTER_VALUES = 100
_QUALIFIED_GRAPH_KIND_RE = re.compile(
    r"^[A-Za-z][A-Za-z0-9._-]*/[A-Za-z][A-Za-z0-9._-]*$"
)


def _normalize_query_input(callback: Callable[[], _R], *, field: str = "request") -> _R:
    try:
        return callback()
    except DocumentationQueryError as exc:
        raise InvalidRequestError(
            str(exc),
            code="invalid-request",
            details={"field": field},
        ) from exc


def _normalize_query_choice(
    value: object,
    *,
    field: str,
    allowed: tuple[str, ...],
) -> str:
    if not isinstance(value, str) or value not in allowed:
        choices = ", ".join(repr(item) for item in allowed)
        raise InvalidRequestError(
            f"{field} must be one of {choices}.",
            code="invalid-request",
            details={"field": field},
        )
    return value


def _normalize_query_values(
    values: object,
    *,
    field: str,
    allowed: tuple[str, ...],
    allow_qualified: bool = False,
) -> list[str] | None:
    if values is None:
        return None
    if isinstance(values, (str, bytes, Mapping)) or not isinstance(values, Iterable):
        raise InvalidRequestError(
            f"{field} must be an iterable of strings.",
            code="invalid-request",
            details={"field": field},
        )
    try:
        requested = list(islice(values, MAX_QUERY_FILTER_VALUES + 1))
    except Exception as exc:
        raise InvalidRequestError(
            f"{field} could not be read as an iterable of strings.",
            code="invalid-request",
            details={"field": field},
        ) from exc
    if len(requested) > MAX_QUERY_FILTER_VALUES:
        raise InvalidRequestError(
            f"{field} must contain at most {MAX_QUERY_FILTER_VALUES} values.",
            code="invalid-request",
            details={"field": field},
        )
    if any(not isinstance(value, str) for value in requested):
        raise InvalidRequestError(
            f"{field} must contain only strings.",
            code="invalid-request",
            details={"field": field},
        )
    invalid = sorted(
        value
        for value in set(requested)
        if value not in allowed
        and not (allow_qualified and _QUALIFIED_GRAPH_KIND_RE.fullmatch(value))
    )
    if invalid:
        raise InvalidRequestError(
            f"unsupported {field.rstrip('s')}: {invalid[0]!r}.",
            code="invalid-request",
            details={"field": field},
        )
    selected = set(requested)
    return [
        *[value for value in allowed if value in selected],
        *(sorted(selected - set(allowed)) if allow_qualified else []),
    ]


def _normalize_optional_ownership(value: object) -> str | None:
    if value is None:
        return None
    return _normalize_query_choice(
        value,
        field="ownership",
        allowed=_SECTION_OWNERSHIP_VALUES,
    )


def _normalize_query_limit(value: object) -> int:
    return _normalize_query_input(
        lambda: normalize_documentation_query_limit(value),
        field="limit",
    )


def _effective_query_limit(
    service: DocumentationGraphQueryService | None,
    value: int,
) -> int:
    # A prebuilt service owns its bound.  The compatibility-only ``limit``
    # argument cannot change that service and therefore triggers no extraction.
    return value if service is not None else _normalize_query_limit(value)


@_api_boundary
def flow_segment(
    value: str,
    *,
    basis: str | None = None,
    offset: int = 0,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    source_selection: str | Path | None = None,
) -> FlowSegmentResult:
    """Return a bounded exact-callable trace; reuse a service for no new extraction."""
    from .services.flow_followup import validate_request

    _normalize_query_input(lambda: validate_request(value, basis, offset))
    bounded_limit = _effective_query_limit(service, limit)
    return cast(FlowSegmentResult, _run_query(lambda: _query_service(
        service, src_dir=src_dir, wiki_dir=wiki_dir, limit=bounded_limit,
        allow_external_src=allow_external_src, read_only=True,
        source_selection=source_selection,
    ).flow_segment(value, basis=basis, offset=offset)))


@_api_boundary
def flow_for_entrypoint(
    id_or_symbol: object,
    *,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> FlowForEntrypointResult:
    """Return a bounded user-flow query result for an entry point."""
    query = _normalize_query_input(
        lambda: normalize_documentation_query_text(
            id_or_symbol,
            field="id_or_symbol",
        )
    )
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        FlowForEntrypointResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).flow_for_entrypoint(query)
        ),
    )


@_api_boundary
def data_flow_for_entrypoint(
    id_or_symbol: object,
    *,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> DataFlowForEntrypointResult:
    """Return a bounded data-flow query result for an entry point."""
    query = _normalize_query_input(
        lambda: normalize_documentation_query_text(
            id_or_symbol,
            field="id_or_symbol",
        )
    )
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        DataFlowForEntrypointResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).data_flow_for_entrypoint(query)
        ),
    )


@_api_boundary
def callers(
    symbol: object,
    *,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> CallersResult:
    """Return bounded callers for one callable symbol."""
    query = _normalize_query_input(
        lambda: normalize_documentation_query_text(symbol, field="symbol")
    )
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        CallersResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).callers(query)
        ),
    )


@_api_boundary
def callees(
    symbol: object,
    *,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> CalleesResult:
    """Return bounded callees for one callable symbol."""
    query = _normalize_query_input(
        lambda: normalize_documentation_query_text(symbol, field="symbol")
    )
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        CalleesResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).callees(query)
        ),
    )


@_api_boundary
def dependency_neighborhood(
    path: object,
    *,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> DependencyNeighborhoodResult:
    """Return bounded dependency neighbors for one source path."""
    query = _normalize_query_input(lambda: normalize_supplied_paths((path,))[0])
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        DependencyNeighborhoodResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).dependency_neighborhood(query)
        ),
    )


@_api_boundary
def pages_for_symbol(
    symbol: object,
    *,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> PagesForSymbolResult:
    """Return wiki surface pages related to one symbol."""
    query = _normalize_query_input(
        lambda: normalize_documentation_query_text(symbol, field="symbol")
    )
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        PagesForSymbolResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).pages_for_symbol(query)
        ),
    )


@_native_query_boundary
def get_concept(
    locator_or_exact_route: object,
    *,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> ConceptResult:
    """Return one concept by current coordinate, durable UID, or alias."""
    query = _normalize_query_input(
        lambda: normalize_concept_coordinate(locator_or_exact_route)
    )
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        ConceptResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).get_concept(query)
        ),
    )


@_native_query_boundary
def list_concept_sections(
    locator_or_exact_route: object,
    *,
    ownership: str | None = None,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> ConceptSectionsResult:
    """Return bounded document-order sections for one exact concept."""
    query = _normalize_query_input(
        lambda: normalize_concept_coordinate(locator_or_exact_route)
    )
    selected_ownership = _normalize_optional_ownership(ownership)
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        ConceptSectionsResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).list_concept_sections(
                query,
                ownership=selected_ownership,
            )
        ),
    )


@_native_query_boundary
def related_concepts(
    locator_or_exact_route: object,
    *,
    direction: str = "both",
    kinds: Iterable[str] | None = None,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> RelatedConceptsResult:
    """Return bounded knowledge relationships for one exact concept identity."""
    query = _normalize_query_input(
        lambda: normalize_concept_coordinate(locator_or_exact_route)
    )
    selected_direction = _normalize_query_choice(
        direction,
        field="direction",
        allowed=_KNOWLEDGE_QUERY_DIRECTIONS,
    )
    selected_kinds = _normalize_query_values(
        kinds,
        field="kinds",
        allowed=_KNOWLEDGE_QUERY_KINDS,
    )
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        RelatedConceptsResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).related_concepts(
                query,
                direction=selected_direction,
                kinds=selected_kinds,
            )
        ),
    )


@_native_query_boundary
def traverse_typed_graph(
    locator_or_exact_route: object,
    *,
    direction: str = "both",
    kinds: Iterable[str] | None = None,
    origins: Iterable[str] | None = None,
    resolutions: Iterable[str] | None = None,
    include_evidence: bool = False,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> TypedGraphTraversalResult:
    """Traverse persisted typed relationships for one exact concept."""
    query = _normalize_query_input(
        lambda: normalize_concept_coordinate(locator_or_exact_route)
    )
    selected_direction = _normalize_query_choice(
        direction,
        field="direction",
        allowed=_TYPED_QUERY_DIRECTIONS,
    )
    selected_kinds = _normalize_query_values(
        kinds,
        field="kinds",
        allowed=tuple(CORE_RELATIONSHIP_KINDS),
        allow_qualified=True,
    )
    selected_origins = _normalize_query_values(
        origins,
        field="origins",
        allowed=tuple(GRAPH_ORIGINS),
    )
    selected_resolutions = _normalize_query_values(
        resolutions,
        field="resolutions",
        allowed=tuple(GRAPH_RESOLUTIONS),
    )
    if not isinstance(include_evidence, bool):
        raise InvalidRequestError(
            "include_evidence must be a boolean.",
            code="invalid-request",
            details={"field": "include_evidence"},
        )
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        TypedGraphTraversalResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).traverse_typed_graph(
                query,
                direction=selected_direction,
                kinds=selected_kinds,
                origins=selected_origins,
                resolutions=selected_resolutions,
                include_evidence=include_evidence,
            )
        ),
    )


@_native_query_boundary
def explain_evidence(
    locator_or_exact_route: object,
    *,
    service: DocumentationGraphQueryService | None = None,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    limit: int = 20,
    allow_external_src: bool = False,
    read_only: bool = True,
    source_selection: str | Path | None = None,
) -> EvidenceExplanationResult:
    """Return stored and computed evidence for one exact concept identity."""
    query = _normalize_query_input(
        lambda: normalize_concept_coordinate(locator_or_exact_route)
    )
    bounded_limit = _effective_query_limit(service, limit)
    return cast(
        EvidenceExplanationResult,
        _run_query(
            lambda: _query_service(
                service,
                src_dir=src_dir,
                wiki_dir=wiki_dir,
                limit=bounded_limit,
                allow_external_src=allow_external_src,
                read_only=read_only,
                source_selection=source_selection,
            ).explain_evidence(query)
        ),
    )


DOCUMENTATION_QUERY_SCHEMA_VERSION = query_result_format.DOCUMENTATION_QUERY_SCHEMA_VERSION
MAX_RAW_QUERY_EVIDENCE_BYTES = 64 * 1024
_DOCUMENTATION_QUERY_FIELDS = {
    "explain": frozenset({"operation", "value", "source", "limit", "live", "allow_full_inventory"}),
    "concept": frozenset({"operation", "value", "limit"}),
    "related": frozenset({"operation", "value", "limit", "direction", "kinds"}),
    "surface": frozenset({"operation", "value", "limit"}),
    "typed": frozenset(
        {
            "operation",
            "value",
            "limit",
            "direction",
            "kinds",
            "origins",
            "resolutions",
            "include_evidence",
            "offset",
            "projection",
        }
    ),
    "symbol": frozenset({"operation", "value", "limit", "allow_full_inventory"}),
    "entrypoint": frozenset({"operation", "value", "limit", "allow_full_inventory"}),
    "flow-segment": frozenset({"operation", "value", "limit", "allow_full_inventory", "basis", "offset"}),
    "dependency": frozenset({"operation", "value", "limit", "allow_full_inventory"}),
    "impact": frozenset(
        {
            "operation",
            "paths",
            "diff",
            "limit",
            "include_raw_evidence",
            "source_policy",
            "read",
            "offset",
            "projection",
        }
    ),
}
# Operations whose record lists page by offset, and the bounds of those lists.
_PAGED_QUERY_BOUNDS: Mapping[str, tuple[str, ...]] = {
    "typed": ("edges",),
    "impact": ("matches", "concepts", "pages", "relationships"),
}
_IMPACT_READS = ("full", "selected")
# A selected read answers impact without validating the whole wiki. It falls
# back to the full read when the storage cannot serve a selected read or the
# selection would exceed its budget; integrity failures still raise.
_SELECTED_IMPACT_FALLBACK_CODES = frozenset(
    {
        "flat-native-adoption-required",
        "storage-budget-exhausted",
        "unsupported-schema-version",
    }
)
_SELECTED_IMPACT_MAX_BYTES = 64 * 1024 * 1024
_SELECTED_IMPACT_MAX_RECORDS = 10_000
_SELECTED_READ_SELECTOR_LIMIT = 100


def _query_cost(
    scope: str,
    *,
    supplied_paths: int = 0,
) -> dict[str, Any]:
    return {
        "scope": scope,
        "full_inventory_performed": scope == "full-inventory",
        "supplied_paths": supplied_paths,
    }


def _with_query_envelope(
    operation: str,
    payload: Mapping[str, Any],
    *,
    scope: str,
    supplied_paths: int = 0,
    request: Mapping[str, Any] | None = None,
) -> DocumentationQueryResult:
    envelope = {
        "schema_version": DOCUMENTATION_QUERY_SCHEMA_VERSION,
        "operation": operation,
        **dict(payload),
        "cost": _query_cost(scope, supplied_paths=supplied_paths),
    }
    names = _PAGED_QUERY_BOUNDS.get(operation, ()) if request is not None else ()
    if not names:
        return cast(DocumentationQueryResult, fit_documentation_query_result(envelope))
    assert request is not None
    offset = request.get("offset", 0)
    follow_request = {key: value for key, value in request.items() if key != "diff"}
    if "diff" in request:
        # A follow-up names the paths the diff resolved to, not the diff text.
        follow_request["paths"] = list(payload["query"]["paths"])
    totals = [
        bound["total"] for name in names if (bound := payload["bounds"].get(name))
    ]
    # Reserve the largest follow-up this result can carry before fitting it to
    # the byte limit, so settling the real follow-up never makes it larger.
    envelope["follow_up"] = {
        "status": "available",
        "request": {**follow_request, "offset": offset + max(totals, default=0)},
    }
    result = fit_documentation_query_result(envelope)
    bounds = result["bounds"]
    returned = max(
        (bounds[name]["returned"] for name in names if name in bounds), default=0
    )
    remaining = any(
        bounds[name]["total"] > offset + returned for name in names if name in bounds
    )
    if remaining and returned:
        result["follow_up"] = {
            "status": "available",
            "request": {**follow_request, "offset": offset + returned},
        }
    elif remaining:
        result["follow_up"] = {
            "status": "unavailable",
            "reason": "record-exceeds-result-limit",
        }
    elif "offset" in request:
        result["follow_up"] = {"status": "unavailable", "reason": "no-more-records"}
    else:
        result.pop("follow_up", None)
    result_bytes = bounds.get("result_bytes")
    if isinstance(result_bytes, Mapping):
        result, _ = _attach_query_result_byte_bound(
            result, total=result_bytes["total"]
        )
    return cast(DocumentationQueryResult, result)


def _bounded_query_records(
    records: Iterable[Mapping[str, Any]],
    *,
    limit: int,
    offset: int = 0,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    unique: dict[str, dict[str, Any]] = {}
    for record in records:
        copied = dict(record)
        key = json.dumps(copied, sort_keys=True, separators=(",", ":"))
        unique[key] = copied
    ordered = [unique[key] for key in sorted(unique)]
    returned = ordered[offset : offset + limit]
    return returned, {
        "total": len(ordered),
        "returned": len(returned),
        "truncated": len(ordered) > len(returned),
    }


def _bounded_raw_query_evidence(
    records: Iterable[Mapping[str, Any]],
    *,
    limit: int,
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    canonical: dict[bytes, dict[str, Any]] = {}
    for record in records:
        copied = dict(record)
        encoded = json.dumps(
            copied,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        canonical[encoded] = copied
    ordered = sorted(canonical.items(), key=lambda item: item[0])
    # Count the exact compact JSON array representation, including separators,
    # so the disclosed byte limit bounds what callers can actually serialize.
    total_bytes = (
        2 + sum(len(encoded) for encoded, _ in ordered) + max(0, len(ordered) - 1)
    )
    selected: list[dict[str, Any]] = []
    returned_bytes = 2
    for encoded, record in ordered:
        if len(selected) == limit:
            break
        separator_bytes = 1 if selected else 0
        if (
            returned_bytes + separator_bytes + len(encoded)
            > MAX_RAW_QUERY_EVIDENCE_BYTES
        ):
            continue
        selected.append(record)
        returned_bytes += separator_bytes + len(encoded)
    return (
        selected,
        {
            "total": len(ordered),
            "returned": len(selected),
            "truncated": len(selected) < len(ordered),
        },
        {
            "total": total_bytes,
            "returned": returned_bytes,
            "limit": MAX_RAW_QUERY_EVIDENCE_BYTES,
            "truncated": returned_bytes < total_bytes,
        },
    )


def _validate_documentation_query_request(
    request: Mapping[str, Any],
) -> tuple[str, int]:
    if not isinstance(request, Mapping):
        raise InvalidRequestError(
            "request must be an object.",
            code="invalid-request",
            details={"field": "request"},
        )
    non_string_key = next((key for key in request if not isinstance(key, str)), None)
    if non_string_key is not None:
        raise InvalidRequestError(
            "request fields must be strings.",
            code="invalid-request",
            details={"field": "request"},
        )
    operation = request.get("operation")
    if not isinstance(operation, str) or operation not in _DOCUMENTATION_QUERY_FIELDS:
        choices = ", ".join(repr(item) for item in _DOCUMENTATION_QUERY_FIELDS)
        raise InvalidRequestError(
            f"operation must be one of {choices}.",
            code="invalid-request",
            details={"field": "operation"},
        )
    unknown = sorted(set(request) - _DOCUMENTATION_QUERY_FIELDS[operation])
    if unknown:
        raise InvalidRequestError(
            f"unknown {operation} query field: {unknown[0]!r}.",
            code="invalid-request",
            details={"field": unknown[0]},
        )
    limit = _normalize_query_limit(request.get("limit", 20))
    # Operation-specific transport fields are input validation, not part of
    # loading the query service. Reject them before any workspace access.
    if operation == "flow-segment":
        from .services.flow_followup import validate_request

        _normalize_query_input(lambda: validate_request(request.get("value"), request.get("basis"), request.get("offset", 0)))
        _require_full_inventory_opt_in(request)
    elif operation == "explain":
        if type(request.get("live", False)) is not bool:
            raise InvalidRequestError("live must be a boolean.", code="invalid-request", details={"field": "live"})
        if type(request.get("allow_full_inventory", False)) is not bool:
            raise InvalidRequestError("allow_full_inventory must be a boolean.", code="invalid-request", details={"field": "allow_full_inventory"})
        if ("value" in request) == ("source" in request):
            raise InvalidRequestError("Supply exactly one of value or source.", code="invalid-request", details={"field": "value"})
        if request.get("live", False):
            _require_full_inventory_opt_in(request)
        elif request.get("allow_full_inventory", False):
            raise InvalidRequestError("allow_full_inventory requires live=true.", code="invalid-request", details={"field": "allow_full_inventory"})
    elif operation == "impact":
        source_policy = _normalize_query_choice(request.get("source_policy", "explicit"), field="source_policy", allowed=("explicit", "discovery"))
        if _normalize_query_choice(request.get("read", "full"), field="read", allowed=_IMPACT_READS) == "selected":
            for field, conflicting in (
                ("include_raw_evidence", request.get("include_raw_evidence", False) is True),
                ("source_policy", source_policy == "discovery"),
            ):
                if conflicting:
                    raise InvalidRequestError(
                        f"a selected read uses committed knowledge only; {field} is not supported.",
                        code="invalid-request",
                        details={"field": field},
                    )
    elif operation == "related":
        _normalize_query_choice(request.get("direction", "both"), field="direction", allowed=_KNOWLEDGE_QUERY_DIRECTIONS)
        _normalize_query_values(request.get("kinds"), field="kinds", allowed=_KNOWLEDGE_QUERY_KINDS)
    elif operation == "typed":
        _normalize_query_choice(request.get("direction", "both"), field="direction", allowed=_TYPED_QUERY_DIRECTIONS)
        _normalize_query_values(request.get("kinds"), field="kinds", allowed=tuple(CORE_RELATIONSHIP_KINDS), allow_qualified=True)
        _normalize_query_values(request.get("origins"), field="origins", allowed=tuple(GRAPH_ORIGINS))
        _normalize_query_values(request.get("resolutions"), field="resolutions", allowed=tuple(GRAPH_RESOLUTIONS))
        if type(request.get("include_evidence", False)) is not bool:
            raise InvalidRequestError("include_evidence must be a boolean.", code="invalid-request", details={"field": "include_evidence"})
    if operation in _PAGED_QUERY_BOUNDS:
        _query_offset(request)
        _normalize_query_choice(request.get("projection", "full"), field="projection", allowed=QUERY_PROJECTIONS)
    return operation, limit


def _query_offset(request: Mapping[str, Any]) -> int:
    offset = request.get("offset", 0)
    if isinstance(offset, bool) or not isinstance(offset, int) or not 0 <= offset <= MAX_QUERY_OFFSET:
        raise InvalidRequestError(
            f"offset must be an integer from 0 to {MAX_QUERY_OFFSET}.",
            code="invalid-request",
            details={"field": "offset"},
        )
    return offset


def _require_full_inventory_opt_in(request: Mapping[str, Any]) -> None:
    value = request.get("allow_full_inventory", False)
    if not isinstance(value, bool):
        raise InvalidRequestError(
            "allow_full_inventory must be a boolean.",
            code="invalid-request",
            details={"field": "allow_full_inventory"},
        )
    if not value:
        raise InvalidRequestError(
            "this query requires a full source inventory; set "
            "allow_full_inventory=true to authorize that cost.",
            code="full-inventory-required",
            details={"field": "allow_full_inventory"},
        )


def _snapshot_query_service(
    wiki_dir: str,
    *,
    limit: int,
) -> DocumentationGraphQueryService:
    wiki_root = _validate_wiki_dir(wiki_dir)
    return build_snapshot_documentation_query_service(
        wiki_root=wiki_root,
        limit=limit,
    )


def _combined_query_payload(
    query: str,
    payloads: Iterable[Mapping[str, Any]],
    *,
    limit: int,
) -> dict[str, Any]:
    selected = [dict(payload) for payload in payloads]
    matches, matches_bound = _bounded_query_records(
        (
            match
            for payload in selected
            for match in payload.get("matches", [])
            if isinstance(match, Mapping)
        ),
        limit=limit,
    )
    return {
        "query": query,
        "found": any(bool(payload.get("found")) for payload in selected),
        "ambiguous": any(bool(payload.get("ambiguous")) for payload in selected),
        "matches": matches,
        "bounds": {"matches": matches_bound},
        "truncated": matches_bound["truncated"]
        or any(bool(payload.get("truncated")) for payload in selected),
    }


def _surface_query(
    service: DocumentationGraphQueryService,
    coordinate: str,
) -> dict[str, Any]:
    pages = [
        dict(page)
        for page in service.pages
        if coordinate in {page.get("canonical_path"), page.get("mcp_uri")}
    ]
    bound = {
        "total": len(pages),
        "returned": len(pages),
        "truncated": False,
    }
    return {
        "query": coordinate,
        "found": bool(pages),
        "ambiguous": len(pages) > 1,
        "matches": pages,
        "pages": pages,
        "bounds": {"matches": bound, "pages": dict(bound)},
        "truncated": False,
        "knowledge": dict(service.knowledge_status),
    }


def _source_inventory_summary(
    path: str,
    record: Mapping[str, Any] | None,
) -> dict[str, Any]:
    if record is None:
        return {"path": path, "present": False, "counts": {}}
    counts = {
        field: len(value)
        for field in (
            "classes",
            "functions",
            "imports",
            "routes",
            "commands",
        )
        if isinstance((value := record.get(field)), list)
    }
    return {
        "path": path,
        "present": True,
        "language": record.get("language"),
        "counts": counts,
    }


def _existing_supplied_source_paths(
    source_root: Path,
    paths: Iterable[str],
) -> tuple[str, ...]:
    resolved_root = source_root.resolve()
    existing: list[str] = []
    for path in paths:
        candidate = source_root / path
        current = source_root
        for component in Path(path).parts:
            current /= component
            if current.is_symlink():
                raise PathPolicyError(
                    f"supplied source path must not traverse a symlink: {path}"
                )
        try:
            resolved = candidate.resolve(strict=True)
            resolved.relative_to(resolved_root)
        except FileNotFoundError:
            continue
        except (OSError, ValueError) as exc:
            raise PathPolicyError(
                f"supplied source path must stay inside the source root: {path}"
            ) from exc
        if resolved.is_file():
            existing.append(path)
    return tuple(existing)


def _selected_knowledge_records(
    wiki_root: Path,
    selectors: Sequence[str],
    collections: tuple[str, ...],
    bindings: set[tuple[str, str]],
) -> list[Mapping[str, Any]] | None:
    """Read the selected stored records, or ``None`` when a full read is needed."""

    from llm_wiki_engine.knowledge_storage import KnowledgeStorageError
    from llm_wiki_engine.knowledge_storage_access import capture_knowledge_slice

    records: list[Mapping[str, Any]] = []
    for start in range(0, len(selectors), _SELECTED_READ_SELECTOR_LIMIT):
        try:
            captured = capture_knowledge_slice(
                wiki_root,
                selectors[start : start + _SELECTED_READ_SELECTOR_LIMIT],
                max_bytes=_SELECTED_IMPACT_MAX_BYTES,
                max_records=_SELECTED_IMPACT_MAX_RECORDS,
                collections=collections,
            )
            selected = captured.slice.to_payload()
            captured.finish()
        except KnowledgeStorageError as exc:
            if exc.code in _SELECTED_IMPACT_FALLBACK_CODES:
                return None
            raise
        if not selected["lookup_complete"]:
            return None
        bindings.add(
            (selected["root_hash"], selected["bundle"]["snapshot"]["surface_index_hash"])
        )
        if len(bindings) > 1:
            raise KnowledgeStorageError(
                "root",
                "knowledge changed between selected reads",
                code="storage-mutation",
            )
        for collection in collections:
            records.extend(selected["records"][collection])
    return records


def _selected_surface_pages(
    wiki_root: Path,
    bindings: set[tuple[str, str]],
) -> list[dict[str, Any]]:
    """Read the surface index the selected generation commits to."""

    from llm_wiki_engine.knowledge_artifacts import validate_surface_index_bytes
    from llm_wiki_engine.knowledge_evidence import sha256_bytes
    from llm_wiki_engine.knowledge_storage import KnowledgeStorageError
    from llm_wiki_engine.knowledge_storage_io import read_guarded
    from llm_wiki_engine.wiki_surface_index import SURFACE_INDEX_FILENAME

    ((_, surface_hash),) = bindings
    surface_bytes = read_guarded(
        wiki_root / SURFACE_INDEX_FILENAME, _SELECTED_IMPACT_MAX_BYTES
    ).content
    if sha256_bytes(surface_bytes) != surface_hash:
        raise KnowledgeStorageError(
            SURFACE_INDEX_FILENAME,
            "surface index differs from the selected generation",
            code="storage-mixed-generation",
        )
    return surface_page_records(validate_surface_index_bytes(surface_bytes))


def _selected_impact_payload(
    wiki_root: Path,
    selected_paths: Sequence[str],
    *,
    limit: int,
    offset: int,
    diff_supplied: bool,
) -> dict[str, Any] | None:
    """Answer impact from the committed records of the supplied paths only.

    A concept belongs to a path when its basis is that file or it has a
    ``derived_from`` relationship to it, as in a full read. Rows carry each
    concept's identity without the records that need whole-wiki reports.
    Return ``None`` when the storage cannot serve a selected read.
    """

    path_set = set(selected_paths)
    bindings: set[tuple[str, str]] = set()
    rows = _selected_knowledge_records(
        wiki_root,
        [
            selector
            for path in selected_paths
            for selector in ("source:" + path, "in:source:" + path)
        ],
        ("concepts", "relationships"),
        bindings,
    )
    if rows is None:
        return None
    concepts: dict[str, Mapping[str, Any]] = {}
    relationships: dict[str, Mapping[str, Any]] = {}
    for row in rows:
        value = row["value"]
        if "locator" in value and "document" in value:
            concepts[value["locator"]] = value
            continue
        target = value.get("target")
        if (
            value.get("kind") == "derived_from"
            and isinstance(target, Mapping)
            and target.get("source_path") in path_set
            and isinstance(value.get("from"), str)
        ):
            relationships[row["id"]] = value
    missing = sorted(
        {rel["from"] for rel in relationships.values()} - set(concepts)
    )
    if missing:
        extra = _selected_knowledge_records(
            wiki_root,
            ["concept:" + locator for locator in missing],
            ("concepts",),
            bindings,
        )
        if extra is None:
            return None
        for row in extra:
            concepts[row["value"]["locator"]] = row["value"]

    derived_from = {rel["from"] for rel in relationships.values()}
    attributed = {
        locator: concept
        for locator, concept in concepts.items()
        if locator in derived_from
        or compact_stored_knowledge_concept(concept)["source_path"] in path_set
    }
    concept_rows, concept_bound = _bounded_query_records(
        (compact_stored_knowledge_concept(concept) for concept in attributed.values()),
        limit=limit,
        offset=offset,
    )
    page_rows, page_bound = _bounded_query_records(
        (
            page
            for page in _selected_surface_pages(wiki_root, bindings)
            if page.get("source_path") in path_set
        ),
        limit=limit,
        offset=offset,
    )
    relationship_rows, relationship_bound = _bounded_query_records(
        (compact_stored_source_relationship(rel) for rel in relationships.values()),
        limit=limit,
        offset=offset,
    )
    source_rows, source_bound = _bounded_query_records(
        (
            # As in a snapshot-only full read, no source inventory is read.
            {"path": path, "present": False, "counts": {}}
            for path in selected_paths
        ),
        limit=limit,
        offset=offset,
    )
    bounds = {
        "matches": dict(source_bound),
        "paths": dict(source_bound),
        "concepts": concept_bound,
        "pages": page_bound,
        "relationships": relationship_bound,
    }
    return {
        "query": {
            "paths": list(selected_paths),
            "diff_supplied": diff_supplied,
            "read": "selected",
        },
        "found": bool(attributed or relationships),
        "ambiguous": False,
        "matches": source_rows,
        "impacted_paths": [row["path"] for row in source_rows],
        "concepts": concept_rows,
        "pages": page_rows,
        "relationships": relationship_rows,
        "knowledge": {
            "availability": "ready",
            "reason": "selected-records-match-commitments",
            "freshness": "unevaluated (selected read)",
            "freshness_evaluated": False,
            "validation_scope": "selected-records",
            "whole_store_validated": False,
        },
        "bounds": bounds,
        "truncated": any(bool(bound["truncated"]) for bound in bounds.values()),
        "limitations": [
            "knowledge and page attribution use the committed snapshot; "
            "targeted source extraction does not establish global live freshness",
            "a selected read verifies only the records it returns and omits "
            "freshness, implementation, maintenance and review records",
        ],
    }


def _impact_query(
    request: Mapping[str, Any],
    *,
    src_dir: str,
    wiki_dir: str,
    limit: int,
    allow_external_src: bool,
    source_selection: str | Path | None,
) -> DocumentationQueryResult:
    explicit_paths = _normalize_query_input(
        lambda: normalize_supplied_paths(request.get("paths", ())),
        field="paths",
    )
    diff_paths = (
        ()
        if "diff" not in request
        else _normalize_query_input(
            lambda: supplied_paths_from_unified_diff(request["diff"]),
            field="diff",
        )
    )
    selected_paths = _normalize_query_input(
        lambda: normalize_supplied_paths((*explicit_paths, *diff_paths)),
        field="paths",
    )
    if not selected_paths:
        raise InvalidRequestError(
            "impact requires at least one supplied path or unified-diff path.",
            code="invalid-request",
            details={"field": "paths"},
        )
    include_raw = request.get("include_raw_evidence", False)
    if not isinstance(include_raw, bool):
        raise InvalidRequestError(
            "include_raw_evidence must be a boolean.",
            code="invalid-request",
            details={"field": "include_raw_evidence"},
        )

    # Validated with the request: read is "full" or "selected", and a
    # selected read takes neither raw evidence nor source discovery.
    read = request.get("read", "full")
    source_policy = request.get("source_policy", "explicit")
    offset = _query_offset(request)
    compact = request.get("projection", "full") == "compact"

    src_root = validate_source_root(
        src_dir,
        "--src-dir",
        allow_external=allow_external_src,
    )
    wiki_root = _validate_wiki_dir(wiki_dir)
    if read == "selected":
        selected_payload = _selected_impact_payload(
            wiki_root,
            selected_paths,
            limit=limit,
            offset=offset,
            diff_supplied="diff" in request,
        )
        if selected_payload is not None:
            return _with_query_envelope(
                "impact",
                selected_payload,
                scope="snapshot-index-only",
                supplied_paths=len(selected_paths),
                request=request,
            )
    checked_paths = selected_paths
    if source_policy == "discovery":
        from llm_wiki_engine.source_selection import resolve_source_selection, path_is_selected
        policy = resolve_source_selection(src_root, source_selection)
        if policy is not None:
            checked_paths = tuple(path for path in selected_paths if path != policy.path and path_is_selected(policy, path))
    existing_paths = _existing_supplied_source_paths(src_root, checked_paths)
    if existing_paths or source_policy == "discovery":
        policy_options: dict[str, Any] = {"source_policy": source_policy} if source_policy == "discovery" else {}
        service = build_live_documentation_query_service(
            source_root=src_root,
            wiki_root=wiki_root,
            limit=100,
            read_only=True,
            include_plugins=False,
            source_selection=source_selection,
            paths=selected_paths if source_policy == "discovery" else existing_paths,
            extract_payload_builder=extract_cmd.build_extract_payload,
            source_snapshot_builder=extract_cmd.build_source_snapshot,
            call_edge_resolver=extract_cmd.resolve_call_edges,
            flow_builder=build_flow,
            dependency_analyzer=analyze_dependencies,
            verification_view_attacher=attach_machine_verification_read_view,
            verification_summarizer=verification_summaries_for_concepts,
            service_factory=DocumentationGraphQueryService,
            **policy_options,
        )
        scope = "targeted-extraction"
    else:
        service = build_snapshot_documentation_query_service(
            wiki_root=wiki_root,
            limit=100,
        )
        scope = "snapshot-index-only"

    concept_records: list[dict[str, Any]] = []
    for path in selected_paths:
        for concept in service.concepts_by_source_path.get(path, ()):
            locator = concept.get("locator")
            if not isinstance(locator, str):
                continue
            if compact and locator in service.concept_by_locator:
                concept_records.append(
                    compact_stored_knowledge_concept(service.concept_by_locator[locator])
                )
                continue
            selected = service.get_concept(locator).get("concept")
            if isinstance(selected, Mapping):
                concept_records.append(dict(selected))
    concepts, concept_bound = _bounded_query_records(
        concept_records, limit=limit, offset=offset
    )

    page_records = [
        dict(page)
        for page in service.pages
        if page.get("source_path") in set(selected_paths)
    ]
    pages, page_bound = _bounded_query_records(page_records, limit=limit, offset=offset)

    relationship_indexes = sorted(
        {
            index
            for path in selected_paths
            for index in service.relationships_by_source_path.get(path, ())
        },
        key=service._knowledge_relationship_order.__getitem__,
    )
    relationships, relationship_bound = _bounded_query_records(
        (
            service._compact_knowledge_relationship(index, "outbound")
            for index in relationship_indexes
        ),
        limit=limit,
        offset=offset,
    )

    source_summaries, source_bound = _bounded_query_records(
        (
            {**_source_inventory_summary(path, service.inventory.get(path)),
             **getattr(service, "path_outcomes", {}).get(path, {})}
            for path in selected_paths
        ),
        limit=limit,
        offset=offset,
    )
    impacted_paths = [
        path
        for summary in source_summaries
        if isinstance((path := summary.get("path")), str)
    ]
    bounds = {
        "matches": dict(source_bound),
        "paths": dict(source_bound),
        "concepts": concept_bound,
        "pages": page_bound,
        "relationships": relationship_bound,
    }
    payload: dict[str, Any] = {
        "query": {
            "paths": list(selected_paths),
            "diff_supplied": "diff" in request,
        },
        "found": any(
            (concept_records, page_records, relationship_indexes, existing_paths)
        ),
        "ambiguous": False,
        "matches": source_summaries,
        "impacted_paths": impacted_paths,
        "concepts": concepts,
        "pages": pages,
        "relationships": relationships,
        "knowledge": dict(service.knowledge_status),
        "bounds": bounds,
        "truncated": any(bool(bound["truncated"]) for bound in bounds.values()),
        "limitations": [
            "knowledge and page attribution use the committed snapshot; "
            "targeted source extraction does not establish global live freshness"
        ],
    }
    if "source_policy" in request:
        payload["query"]["source_policy"] = source_policy
    if "read" in request:
        payload["query"]["read"] = "full"
    if include_raw:
        raw_records, raw_bound, raw_byte_bound = _bounded_raw_query_evidence(
            (
                {"path": path, "inventory": dict(record)}
                for path in existing_paths
                if (record := service.inventory.get(path)) is not None
            ),
            limit=limit,
        )
        payload["raw_evidence"] = raw_records
        bounds["raw_evidence"] = raw_bound
        bounds["raw_evidence_bytes"] = raw_byte_bound
        payload["truncated"] = (
            bool(payload["truncated"])
            or raw_bound["truncated"]
            or raw_byte_bound["truncated"]
        )
    return _with_query_envelope(
        "impact",
        payload,
        scope=scope,
        supplied_paths=len(selected_paths),
        request=request,
    )


@_native_query_boundary
@ac.comparison_entrypoint
def query_documentation(
    request: Mapping[str, Any],
    *,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    allow_external_src: bool = False,
    source_selection: str | Path | None = None,
    helper_cache_dir: str | Path | None = None,
    comparison_policy: str | None = None,
) -> DocumentationQueryResult:
    """Dispatch one exact bounded read-only documentation query."""

    operation, limit = _validate_documentation_query_request(request)
    if operation == "explain":
        from .services.evidence_explanation import explain_source, explanation_provenance

        if helper_cache_dir is not None and not isinstance(helper_cache_dir, (str, Path)):
            raise InvalidRequestError("must be a path", code="invalid-request", details={"field": "helper_cache_dir"})
        source = "source" in request
        value = _normalize_query_input(
            lambda: normalize_supplied_paths((request.get("source"),))[0]
            if source else normalize_concept_coordinate(request.get("value")),
            field="source" if source else "value",
        )
        source_root = validate_source_root(src_dir, "--src-dir", allow_external=allow_external_src)
        if request.get("live", False):
            service = build_documentation_query_service(
                src_dir, wiki_dir=wiki_dir, limit=limit,
                allow_external_src=allow_external_src, read_only=True,
                source_selection=source_selection, helper_cache_dir=helper_cache_dir,
            )
            scope = "full-inventory"
        else:
            service = _snapshot_query_service(wiki_dir, limit=limit)
            scope = "snapshot-index-only"
        payload = explain_source(service, value) if source else service.explain_evidence(value)
        payload["provenance"] = explanation_provenance(
            service, payload, source_root=source_root, helper_cache_dir=helper_cache_dir,
        )
        payload["limitations"] = [
            "Live explanation performs a full source inventory; snapshot explanation does not extract source or establish fresh normalization.",
            "Helper inspection reads existing receipts/bytes and probes runtime versions; it never prepares dependencies.",
        ]
        return _with_query_envelope(operation, payload, scope=scope, request=request)
    if operation == "impact":
        return _impact_query(
            request,
            src_dir=src_dir,
            wiki_dir=wiki_dir,
            limit=limit,
            allow_external_src=allow_external_src,
            source_selection=source_selection,
        )

    if operation in {"concept", "related", "typed"}:
        value = _normalize_query_input(
            lambda: normalize_concept_coordinate(request.get("value")),
            field="value",
        )
    elif operation == "surface":
        try:
            value = wiki_surface.validate_exact_page_coordinate(request.get("value"))
        except wiki_surface.WikiSurfaceError as exc:
            raise InvalidRequestError(
                str(exc),
                code="invalid-request",
                details={"field": "value"},
            ) from exc
    elif operation == "dependency":
        value = _normalize_query_input(
            lambda: normalize_supplied_paths((request.get("value"),))[0],
            field="value",
        )
    else:
        value = _normalize_query_input(
            lambda: normalize_documentation_query_text(
                request.get("value"),
                field="value",
            ),
            field="value",
        )

    if operation in {"symbol", "entrypoint", "dependency", "flow-segment"}:
        _require_full_inventory_opt_in(request)
        service = build_documentation_query_service(
            src_dir,
            wiki_dir=wiki_dir,
            limit=limit,
            allow_external_src=allow_external_src,
            read_only=True,
            source_selection=source_selection,
        )
        scope = "full-inventory"
    else:
        service = _snapshot_query_service(wiki_dir, limit=limit)
        scope = "snapshot-index-only"

    if operation == "concept":
        payload = service.get_concept(value)
    elif operation == "related":
        direction = _normalize_query_choice(
            request.get("direction", "both"),
            field="direction",
            allowed=_KNOWLEDGE_QUERY_DIRECTIONS,
        )
        kinds = _normalize_query_values(
            request.get("kinds"),
            field="kinds",
            allowed=_KNOWLEDGE_QUERY_KINDS,
        )
        payload = service.related_concepts(
            value,
            direction=direction,
            kinds=kinds,
        )
    elif operation == "surface":
        payload = _surface_query(service, value)
    elif operation == "typed":
        direction = _normalize_query_choice(
            request.get("direction", "both"),
            field="direction",
            allowed=_TYPED_QUERY_DIRECTIONS,
        )
        kinds = _normalize_query_values(
            request.get("kinds"),
            field="kinds",
            allowed=tuple(CORE_RELATIONSHIP_KINDS),
            allow_qualified=True,
        )
        origins = _normalize_query_values(
            request.get("origins"),
            field="origins",
            allowed=tuple(GRAPH_ORIGINS),
        )
        resolutions = _normalize_query_values(
            request.get("resolutions"),
            field="resolutions",
            allowed=tuple(GRAPH_RESOLUTIONS),
        )
        include_evidence = request.get("include_evidence", False)
        if not isinstance(include_evidence, bool):
            raise InvalidRequestError(
                "include_evidence must be a boolean.",
                code="invalid-request",
                details={"field": "include_evidence"},
            )
        payload = service.traverse_typed_graph(
            value,
            direction=direction,
            kinds=kinds,
            origins=origins,
            resolutions=resolutions,
            include_evidence=include_evidence,
            offset=_query_offset(request),
            projection=request.get("projection", "full"),
        )
    elif operation == "symbol":
        pages = service.pages_for_symbol(value)
        caller_result = service.callers(value)
        callee_result = service.callees(value)
        payload = _combined_query_payload(
            value,
            (pages, caller_result, callee_result),
            limit=limit,
        )
        payload.update(
            {
                "symbol": pages.get("symbol"),
                "pages": pages.get("pages", []),
                "callers": caller_result.get("callers", []),
                "callees": callee_result.get("callees", []),
            }
        )
        call_coverage = caller_result.get("coverage")
        if isinstance(call_coverage, Mapping) and call_coverage == callee_result.get(
            "coverage"
        ):
            payload["coverage"] = dict(call_coverage)
        payload["bounds"].update(
            {
                "pages": pages["bounds"]["pages"],
                "callers": caller_result["bounds"]["callers"],
                "callees": callee_result["bounds"]["callees"],
            }
        )
    elif operation == "flow-segment":
        payload = service.flow_segment(value, basis=request.get("basis"), offset=request.get("offset", 0))
    elif operation == "entrypoint":
        flow = service.flow_for_entrypoint(value)
        data_flow = service.data_flow_for_entrypoint(value)
        payload = _combined_query_payload(value, (flow, data_flow), limit=limit)
        payload.update(
            {
                "flow": flow.get("flow"),
                "data_flow": data_flow.get("data_flow"),
            }
        )
        for component in (flow, data_flow):
            payload["bounds"].update(
                {
                    path: bound
                    for path, bound in component.get("bounds", {}).items()
                    if path != "matches"
                }
            )
    else:
        payload = service.dependency_neighborhood(value)

    return _with_query_envelope(operation, payload, scope=scope, request=request)


def _normalise_focus(focus: str | list[str]) -> list[str]:
    if isinstance(focus, str):
        if focus == "all":
            return ["all"]
        if focus == "changed":
            return ["changed", "neighbors"]
        return [focus]
    return list(focus)


def _validate_wiki_dir(wiki_dir: str) -> Path:
    return validate_path(wiki_dir, "--wiki-dir")


def _display_path(path: Path) -> str:
    try:
        return path.relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _wiki_page_payload(page: wiki_surface.WikiSurfacePage) -> WikiPage:
    return {
        "kind": page.kind.value,
        "id": page.page_id,
        "label": page.label,
        "canonical_path": page.relative_path,
        "mcp_uri": page.mcp_uri,
        "role": page.role.value,
        "obsidian_mirror_dir": page.obsidian_mirror_dir,
    }


def _wiki_page_counts(pages: list[WikiPage]) -> WikiPageCounts:
    by_kind = {entry.kind.value: 0 for entry in wiki_surface.iter_page_kinds()}
    for page in pages:
        by_kind[str(page["kind"])] += 1
    architecture_pages = (
        by_kind[wiki_surface.PageKind.API_CONTRACTS.value]
        + by_kind[wiki_surface.PageKind.DEPENDENCIES.value]
        + by_kind[wiki_surface.PageKind.LOAD_ORDER.value]
    )
    return {
        "total": len(pages),
        "by_kind": by_kind,
        "architecture_pages": architecture_pages,
    }


def _query_service(
    service: DocumentationGraphQueryService | None,
    *,
    src_dir: str,
    wiki_dir: str,
    limit: int,
    allow_external_src: bool,
    read_only: bool,
    source_selection: str | Path | None,
) -> DocumentationGraphQueryService:
    if service is not None:
        if source_selection is not None:
            raise InvalidRequestError(
                "source_selection cannot be combined with a prebuilt query service"
            )
        return service
    return build_documentation_query_service(
        src_dir,
        wiki_dir=wiki_dir,
        limit=limit,
        allow_external_src=allow_external_src,
        read_only=read_only,
        source_selection=source_selection,
    )


def _run_query(callback: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    try:
        return callback()
    except DocumentationQueryError as exc:
        raise InvalidRequestError(str(exc)) from exc


# Public service functions are adapted here rather than requiring callers to
# understand each service's private exception family.
install_documentation_ci_workflow = _api_boundary(_install_documentation_ci_workflow)
prepare_publication_maintenance = _api_boundary(_prepare_publication_maintenance)
build_publication_patch = _api_boundary(_build_publication_patch)
_adopt_documentation_wiki_snapshot_impl = adopt_documentation_wiki_snapshot
adopt_documentation_wiki_snapshot = _api_boundary(
    _adopt_documentation_wiki_snapshot_impl
)
_fingerprint_documentation_wiki_input_impl = fingerprint_documentation_wiki_input
fingerprint_documentation_wiki_input = _api_boundary(
    _fingerprint_documentation_wiki_input_impl
)

_prepare_documentation_run_impl = prepare_documentation_run
prepare_documentation_run = _api_boundary(_prepare_documentation_run_impl)
_get_documentation_run_status_impl = get_documentation_run_status
get_documentation_run_status = _api_boundary(_get_documentation_run_status_impl)
_build_documentation_agent_packet_impl = build_documentation_agent_packet
build_documentation_agent_packet = _api_boundary(_build_documentation_agent_packet_impl)
_record_documentation_agent_result_impl = record_documentation_agent_result
record_documentation_agent_result = _api_boundary(
    _record_documentation_agent_result_impl
)
_verify_documentation_run_impl = verify_documentation_run
verify_documentation_run = _api_boundary(_verify_documentation_run_impl)

_export_documentation_run_impl = _export_documentation_run_service


@_api_boundary
def export_documentation_run(
    workspace: str | Path,
    *,
    build: bool = False,
    builder_command: Iterable[str] | None = None,
    knowledge_mode: str | None = None,
    knowledge_public_repository_identity: str | None = None,
) -> DocumentationExportResult:
    """Export a documentation workspace through the stable API boundary."""

    return cast(
        DocumentationExportResult,
        _export_documentation_run_impl(
            workspace,
            build=build,
            builder_command=builder_command,
            knowledge_mode=knowledge_mode,
            knowledge_public_repository_identity=(knowledge_public_repository_identity),
        ),
    )


@_api_boundary
def build_cli_contract(
    parser: argparse.ArgumentParser,
    *,
    package: Mapping[str, Any],
    program: str,
) -> dict[str, Any]:
    """Capture a caller-owned parser as data without parsing application arguments."""
    from .services.cli_reference import build_cli_contract as build

    return build(parser, package=package, program=program)


@_api_boundary
def get_cli_contract() -> dict[str, Any]:
    """Return the installed llm-wiki command definitions as a versioned contract."""
    from .services.cli_reference import get_cli_contract as get_contract

    return get_contract()


@_api_boundary
def render_cli_reference(contract: Mapping[str, Any]) -> str:
    """Validate and render a supplied CLI contract without executing commands."""
    from .services.cli_reference import render_cli_reference as render

    if not isinstance(contract, Mapping):
        raise ValueError("CLI contract must be a mapping")
    return render(dict(contract))


@_api_boundary
def validate_cli_contract(contract: Mapping[str, Any]) -> None:
    """Validate the structure and commitments of a supplied CLI contract."""
    from .services.cli_reference import validate_cli_contract as validate

    if not isinstance(contract, Mapping):
        raise ValueError("CLI contract must be a mapping")
    validate(dict(contract))


@_api_boundary
def get_behavior_facts() -> dict[str, Any]:
    """Describe the installed provider's runtime requirements, defaults and bundled skills."""
    from .services.behavior_reference import get_behavior_facts as get_facts

    return get_facts()


@_api_boundary
def validate_behavior_facts(contract: Mapping[str, Any]) -> None:
    """Validate a versioned behavior facts document and its content commitment."""
    from .services.behavior_reference import validate_behavior_facts as validate

    if not isinstance(contract, Mapping):
        raise ValueError("Behavior facts must be a mapping")
    validate(dict(contract))


@_api_boundary
def render_behavior_reference(contract: Mapping[str, Any]) -> str:
    """Render validated behavior facts as Markdown."""
    from .services.behavior_reference import render_behavior_reference as render

    if not isinstance(contract, Mapping):
        raise ValueError("Behavior facts must be a mapping")
    return render(dict(contract))


@_api_boundary
def export_publication_candidate(
    consumer_root: str | Path = ".",
    *,
    output_dir: str | Path,
    config_path: str | Path = ".llm-wiki/publication.json",
    target_dir: str | Path | None = None,
    baseline: Mapping[str, Any] | None = None,
    reviews: Mapping[str, Any] | None = None,
    previous_receipt: Mapping[str, Any] | None = None,
    candidate_review: Mapping[str, Any] | None = None,
    source_revision: str | None = None,
    target_revision: str | None = None,
) -> dict[str, Any]:
    """Render an explicitly mapped local wiki candidate without remote delivery."""
    from .services.publication_candidate import export_publication_candidate as export

    return export(
        consumer_root,
        output_dir=output_dir,
        config_path=config_path,
        target_dir=target_dir,
        baseline=baseline,
        reviews=reviews,
        previous_receipt=previous_receipt,
        candidate_review=candidate_review,
        source_revision=source_revision,
        target_revision=target_revision,
    )


@_api_boundary
def check_publication_candidate(
    consumer_root: str | Path = ".",
    *,
    candidate_dir: str | Path,
    receipt: Mapping[str, Any],
    config_path: str | Path = ".llm-wiki/publication.json",
    target_dir: str | Path | None = None,
    baseline: Mapping[str, Any] | None = None,
    reviews: Mapping[str, Any] | None = None,
    previous_receipt: Mapping[str, Any] | None = None,
    candidate_review: Mapping[str, Any] | None = None,
    source_revision: str | None = None,
    target_revision: str | None = None,
) -> dict[str, Any]:
    """Recheck candidate bytes, current inputs and exact-basis local review."""
    from .services.publication_candidate import check_publication_candidate as check

    if not isinstance(receipt, Mapping):
        raise ValueError("Publication receipt must be a mapping")
    return check(
        consumer_root,
        candidate_dir=candidate_dir,
        receipt=dict(receipt),
        config_path=config_path,
        target_dir=target_dir,
        baseline=baseline,
        reviews=reviews,
        previous_receipt=previous_receipt,
        candidate_review=candidate_review,
        source_revision=source_revision,
        target_revision=target_revision,
    )


@_api_boundary
def review_publication_candidate(
    receipt: Mapping[str, Any], *, reviewer: str, reason: str
) -> dict[str, Any]:
    """Prepare an exact-candidate approval for the consumer's review process."""
    from .services.publication_candidate import review_publication_candidate as review

    if not isinstance(receipt, Mapping):
        raise ValueError("Publication receipt must be a mapping")
    return review(dict(receipt), reviewer=reviewer, reason=reason)


@_api_boundary
def validate_publication_receipt(receipt: Mapping[str, Any]) -> None:
    """Validate the shape and commitments of a saved local candidate receipt."""
    from .services.publication_candidate import validate_publication_receipt as validate

    if not isinstance(receipt, Mapping):
        raise ValueError("Publication receipt must be a mapping")
    validate(dict(receipt))


@_api_boundary
def capture_publication_basis(
    consumer_root: str | Path = ".",
    *,
    config_path: str | Path = ".llm-wiki/publication.json",
    target_dir: str | Path | None = None,
    baseline: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Capture complete local publication inputs without remote access or writes."""
    from .services.publication_impact import capture_publication_basis as capture

    return capture(
        consumer_root,
        config_path=config_path,
        target_dir=target_dir,
        baseline=baseline,
    )


@_api_boundary
def compare_publication_impact(
    candidate: Mapping[str, Any],
    baseline: Mapping[str, Any] | None = None,
    *,
    reviews: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Compare publication bases and exact-basis review decisions without writes."""
    from .services.publication_impact import compare_publication_impact as compare

    return compare(candidate, baseline, reviews=reviews)


@_api_boundary
def resolve_publication_finding(
    report: Mapping[str, Any],
    candidate: Mapping[str, Any],
    *,
    finding_id: str,
    reviewer: str,
    reason: str,
    reviews: Mapping[str, Any] | None = None,
    decision: str = "still-current",
) -> dict[str, Any]:
    """Return a proposed current or retired decision for caller-owned acceptance."""
    from .services.publication_impact import resolve_publication_finding as resolve

    return resolve(
        report,
        candidate,
        finding_id=finding_id,
        reviewer=reviewer,
        reason=reason,
        reviews=reviews,
        decision=decision,
    )


def _call_calibration_controller(
    name: str,
    *args: Any,
    **kwargs: Any,
) -> Any:
    """Call one isolated calibration operation after an explicit API request."""

    from .services.calibration import controller

    return getattr(controller, name)(*args, **kwargs)


@_api_boundary
def prepare_calibration_run(
    root: str | Path,
    *,
    control_workspaces: Sequence[str | Path],
    execution_manifest: Mapping[str, Any],
) -> P0CalibrationRun:
    """Freeze two matching documentation controls into a fresh cohort."""

    return _call_calibration_controller(
        "prepare_calibration_run",
        root,
        control_workspaces=control_workspaces,
        execution_manifest=execution_manifest,
    )


@_api_boundary
def admit_calibration_run(
    root: str | Path,
    *,
    authority_grant: Mapping[str, Any],
    broker_attestation: Mapping[str, Any] | None = None,
) -> P0CalibrationRun:
    """Authorize one frozen calibration cohort."""

    return _call_calibration_controller(
        "admit_calibration_run",
        root,
        authority_grant=authority_grant,
        broker_attestation=broker_attestation,
    )


@_api_boundary
def get_calibration_run_status(
    root: str | Path,
) -> P0CalibrationStatus:
    """Return verified calibration status without advancing the lifecycle."""

    return _call_calibration_controller("get_calibration_run_status", root)


@_api_boundary
def build_calibration_agent_packet(
    root: str | Path,
    *,
    role: str,
) -> P0CalibrationAgentPacket:
    """Build one bounded calibration role packet."""

    return _call_calibration_controller(
        "build_calibration_agent_packet",
        root,
        role=role,
    )


@_api_boundary
def dispatch_calibration_agent(
    root: str | Path,
    *,
    role: str,
) -> P0CalibrationDispatchReceipt:
    """Dispatch one issued calibration packet."""

    return _call_calibration_controller(
        "dispatch_calibration_agent",
        root,
        role=role,
    )


@_api_boundary
def record_calibration_agent_result(
    root: str | Path,
    *,
    dispatch_receipt: P0CalibrationDispatchReceipt | Mapping[str, Any],
    result: P0CalibrationAgentResult | Mapping[str, Any],
) -> P0CalibrationRun:
    """Import one authenticated calibration result."""

    return _call_calibration_controller(
        "record_calibration_agent_result",
        root,
        dispatch_receipt=dispatch_receipt,
        result=result,
    )


@_api_boundary
def verify_calibration_run(
    root: str | Path,
    *,
    advance: bool = True,
) -> P0CalibrationVerificationReport:
    """Recompute calibration gates and optionally advance the lifecycle."""

    return _call_calibration_controller(
        "verify_calibration_run",
        root,
        advance=advance,
    )


_select_documentation_model_impl = select_documentation_model
select_documentation_model = _api_boundary(_select_documentation_model_impl)
_validate_documentation_model_selection_impl = validate_documentation_model_selection
validate_documentation_model_selection = _api_boundary(
    _validate_documentation_model_selection_impl
)


@contextmanager
def use_calibration_host_broker_authenticator(
    authenticator: HostBrokerAuthenticator,
) -> Iterator[None]:
    """Scope a host authenticator while preserving caller-block exceptions."""

    try:
        from .services.calibration.host_broker import (
            use_calibration_host_broker_authenticator as implementation,
        )

        manager = implementation(authenticator)
        manager.__enter__()
    except Exception as exc:
        _raise_api_error(exc)

    try:
        yield
    except BaseException as body_exc:
        try:
            suppressed = manager.__exit__(
                type(body_exc),
                body_exc,
                body_exc.__traceback__,
            )
        except BaseException as exit_exc:
            if exit_exc is body_exc:
                raise
            if isinstance(exit_exc, Exception):
                _raise_api_error(exit_exc)
            raise
        if not suppressed:
            raise
    else:
        try:
            manager.__exit__(None, None, None)
        except Exception as exc:
            _raise_api_error(exc)


setattr(
    use_calibration_host_broker_authenticator,
    "__llm_wiki_api_boundary__",
    True,
)

for _calibration_api_function in (
    prepare_calibration_run,
    admit_calibration_run,
    get_calibration_run_status,
    build_calibration_agent_packet,
    dispatch_calibration_agent,
    record_calibration_agent_result,
    verify_calibration_run,
    use_calibration_host_broker_authenticator,
):
    _defer_calibration_annotations(_calibration_api_function)
del _calibration_api_function


def _deprecated_api_alias(
    replacement: Callable[..., Any],
    *,
    legacy_name: str,
    replacement_name: str,
) -> Callable[..., Any]:
    @wraps(replacement)
    def legacy(*args: Any, **kwargs: Any) -> Any:
        warnings.warn(
            f"{legacy_name} is deprecated; use {replacement_name} instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return replacement(*args, **kwargs)

    legacy.__name__ = legacy_name
    legacy.__qualname__ = legacy_name
    legacy.__annotations__ = replacement.__annotations__
    setattr(legacy, "__llm_wiki_api_boundary__", True)
    return legacy


prepare_p0_calibration_run = _deprecated_api_alias(
    prepare_calibration_run,
    legacy_name="prepare_p0_calibration_run",
    replacement_name="prepare_calibration_run",
)
admit_p0_calibration_run = _deprecated_api_alias(
    admit_calibration_run,
    legacy_name="admit_p0_calibration_run",
    replacement_name="admit_calibration_run",
)
get_p0_calibration_run_status = _deprecated_api_alias(
    get_calibration_run_status,
    legacy_name="get_p0_calibration_run_status",
    replacement_name="get_calibration_run_status",
)
build_p0_calibration_agent_packet = _deprecated_api_alias(
    build_calibration_agent_packet,
    legacy_name="build_p0_calibration_agent_packet",
    replacement_name="build_calibration_agent_packet",
)
dispatch_p0_calibration_agent = _deprecated_api_alias(
    dispatch_calibration_agent,
    legacy_name="dispatch_p0_calibration_agent",
    replacement_name="dispatch_calibration_agent",
)
record_p0_calibration_agent_result = _deprecated_api_alias(
    record_calibration_agent_result,
    legacy_name="record_p0_calibration_agent_result",
    replacement_name="record_calibration_agent_result",
)
verify_p0_calibration_run = _deprecated_api_alias(
    verify_calibration_run,
    legacy_name="verify_p0_calibration_run",
    replacement_name="verify_calibration_run",
)
use_p0_calibration_host_broker_authenticator = _deprecated_api_alias(
    use_calibration_host_broker_authenticator,
    legacy_name="use_p0_calibration_host_broker_authenticator",
    replacement_name="use_calibration_host_broker_authenticator",
)


__all__ = [
    "InstallCiResult",
    "install_documentation_ci_workflow",
    "helper_preparation",
    "CompactSessionReply",
    "CanonicalReceipt",
    "CompactTaskContext",
    "build_compact_task_context",
    "render_compact_task_context",
    "validate_compact_task_context",
    "expand_compact_task_context",
    "MaintenanceStatusResult",
    "MaintenanceAdoptionResult",
    "MaintenanceAcknowledgmentResult",
    "MaintenanceRecoveryResult",
    "adopt_maintenance",
    "get_maintenance_status",
    "acknowledge_maintenance",
    "recover_maintenance",
    "expand_task_storage_receipt",
    "KNOWLEDGE_COVERAGE_SCHEMA_VERSION",
    "NATIVE_INSPECTION_SCHEMA_VERSION",
    "NativeInspectionResult",
    "inspect_concept",
    "KnowledgeCoverageResult",
    "get_knowledge_coverage",
    "ArtifactIntegrityError",
    "BOOTSTRAP_SUMMARY_SCHEMA_VERSION",
    "CONTEXT_KNOWLEDGE_PROTOCOL_VERSION",
    "BootstrapError",
    "BootstrapRequest",
    "BootstrapResult",
    "MigrateOutcome",
    "SyncOutcome",
    "SyncRequest",
    "BootstrapServiceError",
    "CalleesResult",
    "CallersResult",
    "ConceptResult",
    "ConceptSectionsResult",
    "ContextBasisComparison",
    "ContextPacketError",
    "ContextPacketMalformedError",
    "ContextPacketPathPolicyError",
    "ContextPacketReconciliation",
    "ContextPacketSourceMutationError",
    "ContextPacketUnavailableError",
    "ContextPacketValidation",
    "ContextPayload",
    "DataFlowForEntrypointResult",
    "DependencyNeighborhoodResult",
    "DOCUMENTATION_QUERY_SCHEMA_VERSION",
    "DocumentationAgentPacket",
    "DocumentationAgentResult",
    "DocumentationExportResult",
    "DoctorResult",
    "DoctorV3Result",
    "DoctorV4Result",
    "DOCTOR_SCHEMA_VERSION",
    "EXTRACT_SCHEMA_VERSION",
    "DocumentationGraphQueryService",
    "DocumentationIntegrityError",
    "DocumentationIntakeBrief",
    "DocumentationModelEscalationRule",
    "DocumentationModelOverride",
    "DocumentationModelPolicyError",
    "DocumentationModelRoute",
    "DocumentationModelRoutingPolicy",
    "DocumentationModelRoutingRequest",
    "DocumentationModelSelection",
    "DocumentationPolicyError",
    "DocumentationQueryResult",
    "DOCUMENTATION_AGENT_PACKET_SCHEMA_VERSION",
    "DOCUMENTATION_AGENT_RESULT_SCHEMA_VERSION",
    "DOCUMENTATION_FINAL_REPORT_SCHEMA_VERSION",
    "DOCUMENTATION_MODEL_ROUTING_SCHEMA_VERSION",
    "DOCUMENTATION_MODEL_SELECTION_SCHEMA_VERSION",
    "DOCUMENTATION_RUN_SCHEMA_VERSION",
    "DOCUMENTATION_VERIFICATION_SCHEMA_VERSION",
    "P0_CALIBRATION_AGENT_PACKET_SCHEMA_VERSION",
    "P0_CALIBRATION_AGENT_RESULT_SCHEMA_VERSION",
    "P0_CALIBRATION_DECISION_SCOPE",
    "P0_CALIBRATION_DISPATCH_RECEIPT_SCHEMA_VERSION",
    "P0_CALIBRATION_RUN_SCHEMA_VERSION",
    "P0_CALIBRATION_VERIFICATION_REPORT_SCHEMA_VERSION",
    "QUALIFIED_CONTEXT_PACKET_SCHEMA_VERSION",
    "QUALIFIED_CONTEXT_PACKET_KNOWLEDGE_SCHEMA_VERSION",
    "DocumentationRun",
    "DocumentationRunError",
    "DocumentationRunStatus",
    "DocumentationSchemaError",
    "DocumentationTransitionError",
    "DocumentationVerificationReport",
    "DocumentationWikiInputError",
    "DocumentationWikiSnapshot",
    "EvidenceExplanationResult",
    "ExtractionError",
    "ExtractSourceResult",
    "FlowForEntrypointResult",
    "FlowSegmentResult",
    "LlmWikiApiError",
    "InvalidRequestError",
    "KnowledgeMode",
    "PathPolicyError",
    "WorkspaceStateError",
    "P0CalibrationAgentPacket",
    "P0CalibrationAgentResult",
    "P0CalibrationDispatchReceipt",
    "P0CalibrationError",
    "P0CalibrationIntegrityError",
    "P0CalibrationRecoveryError",
    "P0CalibrationRun",
    "P0CalibrationSchemaError",
    "P0CalibrationStatus",
    "P0CalibrationTransitionError",
    "P0CalibrationVerificationReport",
    "MarkdownContextResult",
    "PagesForSymbolResult",
    "QualifiedContextPacket",
    "RelatedConceptsResult",
    "TypedGraphTraversalResult",
    "WikiPage",
    "WikiPageCounts",
    "WikiPagesResult",
    "HostBrokerAuthenticationError",
    "HostBrokerAuthenticationProof",
    "HostBrokerAuthenticationUnavailable",
    "HostBrokerAuthenticator",
    "admit_calibration_run",
    "admit_p0_calibration_run",
    "adopt_documentation_wiki_snapshot",
    "build_calibration_agent_packet",
    "build_documentation_agent_packet",
    "build_p0_calibration_agent_packet",
    "build_context",
    "build_cli_contract",
    "build_qualified_context",
    "build_budgeted_context",
    "BudgetedContext",
    "ContextMetadataDetails",
    "TokenCounter",
    "bootstrap_wiki",
    "sync_wiki",
    "lint_wiki",
    "migrate_wiki",
    "build_documentation_query_service",
    "export_context_metadata",
    "callees",
    "callers",
    "capture_publication_basis",
    "check_publication_candidate",
    "prepare_publication_maintenance",
    "build_publication_patch",
    "compare_context_packet_basis",
    "compare_publication_impact",
    "data_flow_for_entrypoint",
    "dependency_neighborhood",
    "dispatch_calibration_agent",
    "dispatch_p0_calibration_agent",
    "doctor",
    "get_analysis_input_status",
    "explain_evidence",
    "export_documentation_run",
    "export_publication_candidate",
    "extract_source",
    "flow_for_entrypoint",
    "flow_segment",
    "fingerprint_documentation_wiki_input",
    "get_concept",
    "get_cli_contract",
    "get_behavior_facts",
    "get_calibration_run_status",
    "get_documentation_run_status",
    "get_p0_calibration_run_status",
    "list_concept_sections",
    "list_wiki_pages",
    "pages_for_symbol",
    "prepare_calibration_run",
    "prepare_documentation_run",
    "prepare_p0_calibration_run",
    "query_documentation",
    "record_documentation_agent_result",
    "record_calibration_agent_result",
    "record_p0_calibration_agent_result",
    "reconcile_context_packet",
    "related_concepts",
    "render_cli_reference",
    "render_behavior_reference",
    "resolve_publication_finding",
    "review_publication_candidate",
    "select_documentation_model",
    "traverse_typed_graph",
    "use_calibration_host_broker_authenticator",
    "use_p0_calibration_host_broker_authenticator",
    "validate_context_packet",
    "validate_cli_contract",
    "validate_behavior_facts",
    "validate_publication_receipt",
    "validate_documentation_model_selection",
    "verify_documentation_run",
    "verify_calibration_run",
    "verify_p0_calibration_run",
]

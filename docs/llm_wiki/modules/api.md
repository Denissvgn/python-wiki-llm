# api Module

**Path:** `src/llm_wiki_cli/api.py`

## Description

Provides the stable Python boundary for first-use generation, extraction,
context assembly, wiki discovery, health reporting, graph queries, and
documentation operations. Public wrappers validate arguments and translate
service failures into a small `LlmWikiApiError` hierarchy, allowing library
callers to depend on typed results rather than CLI namespaces or console text.

## Imports

| Source | Symbols |
|--------|---------|
| `.api_types` | `CalleesResult`, `CallersResult`, `ConceptResult`, `ConceptSectionsResult`, `ContextMetadataDetails`, `ContextPayload`, `DataFlowForEntrypointResult`, `DependencyNeighborhoodResult`, `DocumentationQueryResult`, `DocumentationExportResult`, `DoctorResult`, `DoctorV3Result`, `DoctorV4Result`, `EvidenceExplanationResult`, `ExtractSourceResult`, `FlowForEntrypointResult`, `FlowSegmentResult`, `KnowledgeMode`, `KnowledgeCoverageResult`, `NativeInspectionResult`, `MarkdownContextResult`, `PagesForSymbolResult`, `RelatedConceptsResult`, `TypedGraphTraversalResult`, `WikiPage`, `WikiPageCounts`, `WikiPagesResult`, `SearchResult`, `MaintenanceQueueResult`, `MaintenanceStatusResult`, `MaintenanceAdoptionResult`, `MaintenanceAcknowledgmentResult`, `MaintenanceRecoveryResult` |
| `.config` | `DEFAULT_WIKI_DIR`, `PathValidationError`, `validate_path`, `validate_source_root` |
| `.services` | `bootstrap_runtime`, `context_service`, `extraction_service`, `context_packet_builder` |
| `.services.analysis_capture` | `analysis_input_status` |
| `.services.behavior_reference` | `get_behavior_facts`, `validate_behavior_facts`, `render_behavior_reference` |
| `.services.bootstrap_service` | `BootstrapContractError`, `BootstrapExtractionError`, `BootstrapRequestError`, `BootstrapRequest`, `BootstrapResult`, `BootstrapServiceError` |
| `.services.calibration` | `controller`, `host_broker`, `controller`, `host_broker`, `controller` |
| `.services.calibration.controller` | `P0CalibrationAgentPacket`, `P0CalibrationAgentResult`, `P0CalibrationDispatchReceipt`, `P0CalibrationError`, `P0CalibrationIntegrityError`, `P0CalibrationRecoveryError`, `P0CalibrationRun`, `P0CalibrationSchemaError`, `P0CalibrationStatus`, `P0CalibrationTransitionError`, `P0CalibrationVerificationReport` |
| `.services.calibration.host_broker` | `HostBrokerAuthenticationError`, `HostBrokerAuthenticationProof`, `HostBrokerAuthenticationUnavailable`, `HostBrokerAuthenticator`, `use_calibration_host_broker_authenticator` |
| `.services.ci_installer` | `InstallCiResult`, `install_documentation_ci_workflow` |
| `.services.cli_reference` | `build_cli_contract`, `get_cli_contract`, `render_cli_reference`, `validate_cli_contract` |
| `.services.context_budget` | `BudgetedContext`, `build_budgeted_context`, `validate_budgeted_context` |
| `.services.context_metadata_export` | `ContextMetadataDriftError`, `export_context_metadata` |
| `.services.context_session` | `ContextSession`, `SessionReply`, `CompactSessionReply`, `CanonicalReceipt`, `apply_task_delta` |
| `.services.dependencies` | `analyze_dependencies` |
| `.services.doctor_service` | `build_doctor_report` |
| `.services.documentation_model_policy` | `DocumentationModelEscalationRule`, `DocumentationModelOverride`, `DocumentationModelPolicyError`, `DocumentationModelRoute`, `DocumentationModelRoutingPolicy`, `DocumentationModelRoutingRequest`, `DocumentationModelSelection`, `select_documentation_model`, `validate_documentation_model_selection` |
| `.services.documentation_policy` | `DocumentationPolicyError` |
| `.services.documentation_queries` | `_attach_query_result_byte_bound`, `DocumentationGraphQueryService`, `DocumentationQueryError`, `MAX_QUERY_OFFSET`, `QUERY_IDENTITY_BYTE_LIMIT`, `QUERY_PROJECTIONS`, `compact_stored_knowledge_concept`, `compact_stored_source_relationship`, `fit_documentation_query_result`, `surface_page_records` |
| `.services.documentation_query_builder` | `build_live_documentation_query_service`, `build_snapshot_documentation_query_service`, `normalize_concept_coordinate`, `normalize_documentation_query_limit`, `normalize_documentation_query_text`, `normalize_supplied_paths`, `supplied_paths_from_unified_diff` |
| `.services.documentation_run` | `DocumentationAgentPacket`, `DocumentationAgentResult`, `DocumentationIntegrityError`, `DocumentationIntakeBrief`, `DocumentationRun`, `DocumentationRunError`, `DocumentationRunStatus`, `DocumentationSchemaError`, `DocumentationTransitionError`, `DocumentationVerificationReport`, `build_documentation_agent_packet`, `export_documentation_run`, `get_documentation_run_status`, `prepare_documentation_run`, `record_documentation_agent_result`, `verify_documentation_run` |
| `.services.documentation_wiki_input` | `DocumentationWikiInputError`, `DocumentationWikiSnapshot`, `adopt_documentation_wiki_snapshot`, `fingerprint_documentation_wiki_input` |
| `.services.entrypoints` | `build_flow` |
| `.services.evidence_explanation` | `explain_source`, `explanation_provenance` |
| `.services.flow_followup` | `validate_request`, `validate_request` |
| `.services.helper_cache` | `HelperPreparationError` |
| `.services.helper_runtime` | `current_helper_operation`, `helper_operation`, `helper_policy` |
| `.services.lint_request` | `LintRequest`, `LintRequestError` |
| `.services.lint_service` | `execute_lint`, `report_to_dict` |
| `.services.maintenance_queue` | `build_maintenance_queue`, `validate_queue_limit` |
| `.services.maintenance_service` | `adopt_maintenance_authority`, `get_maintenance_status_authority`, `acknowledge_maintenance_authority`, `recover_maintenance_authority` |
| `.services.migrate_runtime` | `execute_migrate` |
| `.services.migrate_service` | `MigrateError`, `MigrateOutcome`, `MigrateRequest`, `MigrateRequestError` |
| `.services.native_inspection` | `NATIVE_INSPECTION_SCHEMA_VERSION`, `inspect_native_concept` |
| `.services.publication_candidate` | `export_publication_candidate`, `check_publication_candidate`, `review_publication_candidate`, `validate_publication_receipt` |
| `.services.publication_impact` | `capture_publication_basis`, `compare_publication_impact`, `resolve_publication_finding` |
| `.services.publication_maintenance` | `build_publication_patch`, `prepare_publication_maintenance` |
| `.services.source_snapshot` | `SourceSnapshotError` |
| `.services.sync_runtime` | `execute_sync` |
| `.services.sync_service` | `SyncError`, `SyncOutcome`, `SyncRequest`, `SyncRequestError` |
| `.services.task_compact` | `CompactTaskContext`, `render_compact_task_context`, `validate_compact_task_context`, `expand_compact_task_context` |
| `.services.task_compact_delivery` | `build_compact_task_context` |
| `.services.task_context` | `build_task_context`, `validate_task_context`, `reconcile_task_context` |
| `.services.token_counting` | `TokenCounter` |
| `__future__` | `annotations` |
| `argparse` | `argparse` |
| `collections.abc` | `Callable`, `Iterable`, `Iterator`, `Mapping`, `Sequence` |
| `contextlib` | `contextmanager` |
| `functools` | `wraps` |
| `inspect` | `inspect` |
| `itertools` | `islice` |
| `json` | `json` |
| `llm_wiki_engine` | `analysis_compatibility`, `query_result_format`, `context_packet`, `wiki_surface` |
| `llm_wiki_engine.context_budget_format` | `BudgetedContextResponseError` |
| `llm_wiki_engine.context_knowledge_contract` | `KNOWLEDGE_MODE_REQUEST_FIELD`, `KNOWLEDGE_MODE_VALUES` |
| `llm_wiki_engine.contracts` | `BOOTSTRAP_SUMMARY_SCHEMA_VERSION`, `CONTEXT_KNOWLEDGE_PROTOCOL_VERSION`, `DOCUMENTATION_AGENT_PACKET_SCHEMA_VERSION`, `DOCUMENTATION_AGENT_RESULT_SCHEMA_VERSION`, `DOCUMENTATION_FINAL_REPORT_SCHEMA_VERSION`, `DOCUMENTATION_MODEL_ROUTING_SCHEMA_VERSION`, `DOCUMENTATION_MODEL_SELECTION_SCHEMA_VERSION`, `DOCUMENTATION_RUN_SCHEMA_VERSION`, `DOCUMENTATION_VERIFICATION_SCHEMA_VERSION`, `DOCTOR_SCHEMA_VERSION`, `EXTRACT_SCHEMA_VERSION`, `P0_CALIBRATION_AGENT_PACKET_SCHEMA_VERSION`, `P0_CALIBRATION_AGENT_RESULT_SCHEMA_VERSION`, `P0_CALIBRATION_DECISION_SCOPE`, `P0_CALIBRATION_DISPATCH_RECEIPT_SCHEMA_VERSION`, `P0_CALIBRATION_RUN_SCHEMA_VERSION`, `P0_CALIBRATION_VERIFICATION_REPORT_SCHEMA_VERSION`, `QUALIFIED_CONTEXT_PACKET_SCHEMA_VERSION`, `QUALIFIED_CONTEXT_PACKET_KNOWLEDGE_SCHEMA_VERSION` |
| `llm_wiki_engine.host` | `discarding_output`, `discarding_output`, `discarding_output` |
| `llm_wiki_engine.knowledge_artifacts` | `validate_surface_index_bytes` |
| `llm_wiki_engine.knowledge_consumption` | `KnowledgeReadView`, `load_knowledge_read_view` |
| `llm_wiki_engine.knowledge_coverage` | `KNOWLEDGE_COVERAGE_SCHEMA_VERSION`, `build_knowledge_coverage` |
| `llm_wiki_engine.knowledge_evidence` | `sha256_bytes` |
| `llm_wiki_engine.knowledge_graph` | `CORE_RELATIONSHIP_KINDS`, `GRAPH_ORIGINS`, `GRAPH_RESOLUTIONS` |
| `llm_wiki_engine.knowledge_loader` | `KnowledgeStateLoadError` |
| `llm_wiki_engine.knowledge_storage` | `KnowledgeStorageError`, `KnowledgeStorageError`, `KnowledgeStorageError` |
| `llm_wiki_engine.knowledge_storage_access` | `capture_knowledge_slice` |
| `llm_wiki_engine.knowledge_storage_io` | `read_guarded` |
| `llm_wiki_engine.knowledge_verification` | `attach_machine_verification_read_view`, `verification_summaries_for_concepts` |
| `llm_wiki_engine.maintenance_state` | `_detached`, `maintenance_core`, `_identity` |
| `llm_wiki_engine.search_discovery` | `DiscoveryError`, `MAX_DISCOVERY_BYTES` |
| `llm_wiki_engine.search_service` | `search_wiki` |
| `llm_wiki_engine.source_metadata` | `SourceMetadataError` |
| `llm_wiki_engine.source_selection` | `SourceSelectionError`, `resolve_source_selection`, `path_is_selected` |
| `llm_wiki_engine.storage_receipts` | `expand_storage_receipt` |
| `llm_wiki_engine.task_contract` | `TaskContext` |
| `llm_wiki_engine.validation` | `require_portable_relative_path` |
| `llm_wiki_engine.wiki_surface_index` | `evaluate_surface_index`, `SURFACE_INDEX_FILENAME` |
| `llm_wiki_engine.workflow_profile` | `WorkflowProfile`, `WorkflowPolicy`, `WorkflowRequestError`, `load_profile` |
| `pathlib` | `Path` |
| `re` | `re` |
| `typing` | `TYPE_CHECKING`, `Any`, `NoReturn`, `ParamSpec`, `TypeVar`, `cast`, `Literal`, `overload` |
| `warnings` | `warnings` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/api.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/api.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (7) |
| Outbound | `src` (74) |

> All 81 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_LazyCalibrationAnnotations](../entities/LazyCalibrationAnnotations.md) | 295 | `dict[str, Any]` | Load calibration types only when an annotation consumer evaluates them. |
| [LlmWikiApiError](../entities/LlmWikiApiError.md) | 376 | `RuntimeError` | Base exception raised by the supported Python API. |
| [InvalidRequestError](../entities/InvalidRequestError.md) | 391 | `LlmWikiApiError` | Raised when arguments or a submitted request contract are invalid. |
| [WorkspaceStateError](../entities/WorkspaceStateError.md) | 395 | `LlmWikiApiError` | Raised when workspace state or an operational dependency is unusable. |
| [ArtifactIntegrityError](../entities/ArtifactIntegrityError.md) | 399 | `LlmWikiApiError` | Raised when persisted or supplied artifact integrity cannot be trusted. |
| [ContextSession](../entities/api_ContextSession.md) | 1814 | `_ContextSession` | Explicit disposable reuse, with the public API error contract. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_load_calibration_type_exports` | `(names: frozenset[str]) -> None` | — | Populate explicitly requested calibration types for runtime introspection. |
| `_defer_calibration_annotations` | `(function: Callable[..., Any]) -> None` | — | Keep type hints lazy and resolvable across a public wrapper chain. |
| `__getattr__` | `(name: str) -> Any` | — | Resolve supported calibration types only when callers request them. |
| `__dir__` | `() -> list[str]` | — | Include lazy public types in module introspection. |
| `_normalize_optional_knowledge_mode` | `(value: object) -> KnowledgeMode \| None` | — | — |
| `_required_knowledge_failure` | `(exc: BaseException) -> dict[str, Any] \| None` | — | — |
| `_raise_required_knowledge_api_error` | `(exc: BaseException) -> None` | — | — |
| `_path_error_field` | `(message: str) -> str` | — | — |
| `_raise_context_packet_api_error` | `(exc: BaseException) -> NoReturn` | — | Keep packet exception catch points while preserving safe failure details. |
| `_wiki_path_policy_details` | `(exc: BaseException) -> dict[str, Any]` | — | — |
| `_caused_by` | `(exc: BaseException, expected: type[BaseException]) -> bool` | — | Return whether an explicitly chained cause has the requested type. |
| `_has_exception_origin` | `(exc: BaseException, module_names: frozenset[str]) -> bool` | — | Return whether one exception inherits from a named service module. |
| `_calibration_error_category` | `(exc: Exception) -> str \| None` | — | Classify calibration failures without importing calibration on core paths. |
| `_raise_api_error` | `(exc: Exception) -> NoReturn` | — | Translate one internal exception at the supported API boundary. |
| `_is_maintenance_error` | `(exc: Exception) -> bool` | — | — |
| `_raise_maintenance_api_error` | `(exc: Exception) -> NoReturn` | — | — |
| `_bounded_helper_diagnostic` | `(value: str) -> str` | — | — |
| `_raise_helper_preparation_api_error` | `(exc: BaseException) -> None` | — | Keep preparation failures operational even through service wrappers. |
| `_api_boundary` | `(function: Callable[_P, _R], *, translate_error: Callable[[Exception], NoReturn] = _raise_api_error) -> Callable[_P, _R]` | — | Wrap a synchronous public callable in the stable exception taxonomy. |
| `helper_preparation` | `(policy: Literal['auto', 'never'], *, cache_dir: str \| Path \| None = None, progress: Callable[[str], None] \| None = None) -> Iterator[None]` | `@contextmanager` | Configure managed helper setup for calls made inside this scope. |
| `_raise_native_query_api_error` | `(exc: Exception) -> NoReturn` | — | Retain public catch points while exposing only fixed query diagnostics. |
| `_native_query_boundary` | `(function: Callable[_P, _R]) -> Callable[_P, _R]` | — | — |
| `get_knowledge_coverage` | `(*, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, live: bool = False, service: DocumentationGraphQueryService \| None = None, allow_external_src: bool = False, source_selection: str \| Path \| None = None, helper_cache_dir: str \| Path \| None = None, comparison_policy: str \| None = None) -> KnowledgeCoverageResult` | `@_native_query_boundary`, `@ac.comparison_entrypoint` | Explain modeled coverage from a snapshot, live capture or existing service. |
| `inspect_concept` | `(locator_or_exact_route: object, *, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, live: bool = False, limit: int = 20, include_evidence: bool = False, allow_external_src: bool = False, source_selection: str \| Path \| None = None, helper_cache_dir: str \| Path \| None = None, comparison_policy: str \| None = None) -> NativeInspectionResult` | `@_native_query_boundary`, `@ac.comparison_entrypoint` | Inspect a concept, typed edges, sections and coverage from one read. |
| `bootstrap_wiki` | `(source_root: str, wiki_root: str, *, depth: str = 'full', skip_workflows: bool = False, skip_flows: bool = False, skip_data_flow: bool = False, skip_dependencies: bool = False, api_contracts: bool = False, openapi_file: str \| None = None, dependency_graph_detail: str = 'auto', overwrite: bool = False, helper_cache_dir: str \| None = None, include_tests: list[str] \| None = None, trust_source_plugins: bool = False, source_selection: str \| Path \| None = None, knowledge_format: str \| None = None) -> BootstrapResult` | `@_api_boundary` | Build a first-use deterministic wiki through the typed service boundary. |
| `sync_wiki` | `(source_root: str, wiki_root: str, *, dry_run: bool = False, force: bool = False, preserve_semantic: bool = True, initialize_surfaces: list[str] \| None = None, flow_categories: list[str] \| None = None, exclude_tests: bool = False, include_tests: list[str] \| None = None, openapi_file: str \| None = None, clear_openapi_file: bool = False, helper_cache_dir: str \| None = None, trust_source_plugins: bool = False, source_selection: str \| Path \| None = None, knowledge_format: str \| None = None, rebuild_knowledge: bool = False, retire_missing_sources: Iterable[str] \| None = None, retire_missing_pages: Iterable[str] \| None = None, release_historical_pages: Iterable[str] \| None = None, expected_historical_release: str \| None = None) -> SyncOutcome` | `@_api_boundary` | Incrementally update a managed wiki from its source tree. |
| `migrate_wiki` | `(source_root: str, wiki_root: str, *, dry_run: bool = False, chunk_size: int \| None = None, chunk: int \| None = None, plan_chunks: bool = False, trust_source_plugins: bool = False, source_selection: str \| Path \| None = None) -> MigrateOutcome` | `@_api_boundary` | Bring a wiki written by an older llm-wiki to the current page naming. |
| `lint_wiki` | `(source_root: str, wiki_root: str, *, strict: bool = False, knowledge_drift_report: bool = False, include_tests: list[str] \| None = None, helper_cache_dir: str \| None = None, trust_source_plugins: bool = False, source_selection: str \| Path \| None = None, media_size_warn_bytes: int \| None = None) -> dict[str, Any]` | `@_api_boundary` | Check a wiki against its source tree and return the lint report. |
| `extract_source` | `(src_dir: str = '.', *, changed: bool = False, summary: bool = False, deep: bool = False, paths: list[str] \| None = None, package: str \| None = None, include_empty: bool = False, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> ExtractSourceResult` | `@_api_boundary` | Return the stable ``llm-wiki extract`` JSON payload as a dict. |
| `build_context` | `(src_dir: str = '.', *, budget: int = 32000, format: Literal['json'] = 'json', focus: str \| list[str] = 'changed', filters: dict[str, Any] \| None = None, wiki_dir: str = DEFAULT_WIKI_DIR, prefer_fresh: bool = False, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None, knowledge_mode: KnowledgeMode \| None = None, comparison_policy: str \| None = None) -> ContextPayload` | `@overload` | — |
| `build_context` | `(src_dir: str = '.', *, budget: int = 32000, format: Literal['markdown'], focus: str \| list[str] = 'changed', filters: dict[str, Any] \| None = None, wiki_dir: str = DEFAULT_WIKI_DIR, prefer_fresh: bool = False, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None, knowledge_mode: KnowledgeMode \| None = None, comparison_policy: str \| None = None) -> MarkdownContextResult` | `@overload` | — |
| `build_context` | `(src_dir: str = '.', *, budget: int = 32000, format: str, focus: str \| list[str] = 'changed', filters: dict[str, Any] \| None = None, wiki_dir: str = DEFAULT_WIKI_DIR, prefer_fresh: bool = False, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None, knowledge_mode: KnowledgeMode \| None = None, comparison_policy: str \| None = None) -> ContextPayload \| MarkdownContextResult` | `@overload` | — |
| `build_context` | `(src_dir: str = '.', *, budget: int = 32000, format: str = 'json', focus: str \| list[str] = 'changed', filters: dict[str, Any] \| None = None, wiki_dir: str = DEFAULT_WIKI_DIR, prefer_fresh: bool = False, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None, knowledge_mode: KnowledgeMode \| None = None, comparison_policy: str \| None = None) -> ContextPayload \| MarkdownContextResult` | `@_api_boundary`, `@ac.comparison_entrypoint` | Return a supported context payload without depending on CLI internals. |
| `build_budgeted_context` | `(src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, request: Mapping[str, Any] \| None = None, *, counter: TokenCounter \| None = None, allow_external_src: bool = False, source_selection: str \| Path \| None = None, comparison_policy: str \| None = None) -> BudgetedContext` | `@_api_boundary`, `@ac.comparison_entrypoint` | Render budgeted v3 or compact v4 context with a trusted token counter. |
| `search_wiki` | `(query: str, *, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, kinds: list[str] \| None = None, limit: int = 20, mode: Literal['ranked', 'ranked-v1', 'ranked-v2', 'substring'] = 'ranked', source_selection: str \| Path \| None = None, allow_external_src: bool = False, include_source: bool = False, discovery: Literal['qualified-v1'] \| None = None) -> SearchResult` | `@_api_boundary` | Search canonical wiki pages with bounded, deterministic lexical ranking. |
| `validate_budgeted_context` | `(rendered: str, request: Mapping[str, Any], *, counter: TokenCounter) -> dict[str, Any]` | `@_api_boundary` | Validate a canonical budgeted response and its declared accounting boundary. |
| `export_context_metadata` | `(input_path: str \| Path, output_path: str \| Path, *, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, allow_external_src: bool = False, source_selection: str \| Path \| None = None, comparison_policy: str \| None = None) -> ContextMetadataDetails` | `@_api_boundary`, `@ac.comparison_entrypoint` | Recover the complete source classification into a new local detail file. |
| `load_workflow_profile` | `(path: str \| Path, *, policy: WorkflowPolicy \| None = None) -> WorkflowProfile` | `@_api_boundary` | Load an explicitly selected profile within trusted host ceilings. |
| `build_task_context` | `(request: Mapping[str, Any], *, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, profile: WorkflowProfile \| Mapping[str, Any] \| None = None, policy: WorkflowPolicy \| None = None, counter: TokenCounter \| None = None, allow_external_src: bool = False, source_selection: str \| Path \| None = None, helper_cache_dir: str \| None = None, cancelled: Callable[[], bool] \| None = None, comparison_policy: str \| None = None) -> TaskContext` | `@_api_boundary`, `@ac.comparison_entrypoint` | Compose bounded qualified evidence; coverage does not mean task correctness. |
| `validate_task_context` | `(rendered: str, request: Mapping[str, Any], *, profile: WorkflowProfile \| Mapping[str, Any] \| None = None, policy: WorkflowPolicy \| None = None, counter: TokenCounter \| None = None) -> dict[str, Any]` | `@_api_boundary` | Validate task/request binding, evidence coverage, packet and accounting. |
| `expand_task_storage_receipt` | `(receipt: Mapping[str, Any]) -> dict[str, Any]` | `@_api_boundary` | Expand compact storage proof data; validate its task binding separately. |
| `build_compact_task_context` | `(request: Mapping[str, Any], *, view_options: Mapping[str, Any] \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, profile: WorkflowProfile \| Mapping[str, Any] \| None = None, policy: WorkflowPolicy \| None = None, counter: TokenCounter \| None = None, allow_external_src: bool = False, source_selection: str \| Path \| None = None, helper_cache_dir: str \| None = None, cancelled: Callable[[], bool] \| None = None, comparison_policy: str \| None = None) -> CompactTaskContext` | `@_api_boundary`, `@ac.comparison_entrypoint` | Build an opt-in view while retaining its exact canonical host receipt. |
| `render_compact_task_context` | `(canonical_text: str, request: Mapping[str, Any], *, view_options: Mapping[str, Any], profile: WorkflowProfile \| Mapping[str, Any] \| None = None, policy: WorkflowPolicy \| None = None, counter: TokenCounter \| None = None) -> CompactTaskContext` | `@_api_boundary` | Present validated saved evidence without claiming current disk validation. |
| `validate_compact_task_context` | `(compact_text: str, canonical_text: str, request: Mapping[str, Any], *, view_options: Mapping[str, Any], profile: WorkflowProfile \| Mapping[str, Any] \| None = None, policy: WorkflowPolicy \| None = None, counter: TokenCounter \| None = None) -> dict[str, Any]` | `@_api_boundary` | Validate a complete view against the original canonical request and receipt. |
| `expand_compact_task_context` | `(compact_text: str, canonical_text: str, request: Mapping[str, Any], *, view_options: Mapping[str, Any], profile: WorkflowProfile \| Mapping[str, Any] \| None = None, policy: WorkflowPolicy \| None = None, counter: TokenCounter \| None = None) -> dict[str, Any]` | `@_api_boundary` | Recover projected facts only after full canonical and view validation. |
| `reconcile_task_context` | `(rendered: str, request: Mapping[str, Any], *, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, profile: WorkflowProfile \| Mapping[str, Any] \| None = None, policy: WorkflowPolicy \| None = None, counter: TokenCounter \| None = None, allow_external_src: bool = False, source_selection: str \| Path \| None = None, helper_cache_dir: str \| None = None, comparison_policy: str \| None = None) -> dict[str, Any]` | `@_api_boundary`, `@ac.comparison_entrypoint` | Validate saved task context and reconcile through one fresh scoped read. |
| `open_context_session` | `(*, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, profile: WorkflowProfile \| Mapping[str, Any] \| None = None, policy: WorkflowPolicy \| None = None, counter: TokenCounter \| None = None, source_selection: str \| Path \| None = None, helper_cache_dir: str \| None = None, allow_external_src: bool = False, max_entries: int = 8, max_bytes: int = 16777216, ttl_seconds: float = 300, comparison_policy: str \| None = None) -> ContextSession` | `@_api_boundary`, `@ac.comparison_entrypoint` | Create an explicitly owned, bounded, in-memory context session. |
| `apply_task_delta` | `(base: str, delta: Mapping[str, Any], request: Mapping[str, Any], *, profile: WorkflowProfile \| Mapping[str, Any] \| None = None, policy: WorkflowPolicy \| None = None, counter: TokenCounter \| None = None) -> TaskContext` | `@_api_boundary` | Reconstruct and validate a delta against its exact canonical base. |
| `build_maintenance_queue` | `(src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, *, limit: int = 30, allow_external_src: bool = False, source_selection: str \| Path \| None = None, helper_cache_dir: str \| None = None) -> MaintenanceQueueResult` | `@_api_boundary` | Return advisory maintenance evidence without applying recommendations. |
| `adopt_maintenance` | `(src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, *, recovery_dir: str \| Path, manifest_format: Literal['v7', 'indexed-v8'] \| None = None, source_selection: str \| Path \| None = None, helper_cache_dir: str \| None = None, allow_external_src: bool = False) -> MaintenanceAdoptionResult` | `@_api_boundary` | Explicitly adopt durable ordinary review without granting approval. |
| `get_maintenance_status` | `(src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, *, live: bool = True, record_id: str \| None = None, limit: int = 30, source_selection: str \| Path \| None = None, helper_cache_dir: str \| None = None, allow_external_src: bool = False) -> MaintenanceStatusResult` | `@_api_boundary` | Read bounded recorded/current review state without altering authority. |
| `acknowledge_maintenance` | `(src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, *, record_id: str, expected_state_hash: str, expected_basis: Mapping[str, Any], actor_kind: Literal['agent', 'human'], actor_id: str, recovery_dir: str \| Path \| None = None, source_selection: str \| Path \| None = None, helper_cache_dir: str \| None = None, allow_external_src: bool = False) -> MaintenanceAcknowledgmentResult` | `@_api_boundary` | Acknowledge exactly reviewed current source/prose with an explicit actor. |
| `recover_maintenance` | `(wiki_dir: str = DEFAULT_WIKI_DIR, *, recovery_dir: str \| Path, expected_adoption_id: str, src_dir: str \| None = None, allow_prepared_adoption: bool = False, allow_captured_preimage: bool = False) -> MaintenanceRecoveryResult` | `@_api_boundary` | Restore verified authority; unanchored authored bytes require later sync. |
| `build_qualified_context` | `(src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, request: Mapping[str, Any] \| None = None, *, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None, knowledge_mode: KnowledgeMode \| None = None, comparison_policy: str \| None = None) -> QualifiedContextPacket` | `@_api_boundary`, `@ac.comparison_entrypoint` | Build a canonical in-memory qualified-context packet. |
| `validate_context_packet` | `(packet_bytes: bytes \| bytearray \| memoryview) -> ContextPacketValidation` | `@_api_boundary` | Validate canonical packet bytes without claiming live currentness. |
| `compare_context_packet_basis` | `(packet_bytes: bytes \| bytearray \| memoryview, expected_basis: Mapping[str, Any]) -> ContextBasisComparison` | `@_api_boundary` | Compare caller basis without upgrading it to a currentness claim. |
| `reconcile_context_packet` | `(packet_bytes: bytes \| bytearray \| memoryview, src_dir: str = '.', *, wiki_dir: str = DEFAULT_WIKI_DIR, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None, comparison_policy: str \| None = None) -> ContextPacketReconciliation` | `@_api_boundary`, `@ac.comparison_entrypoint` | Reconcile packet facets against one fresh official read. |
| `list_wiki_pages` | `(wiki_dir: str = DEFAULT_WIKI_DIR) -> WikiPagesResult` | `@_api_boundary` | Return registry-backed wiki page metadata without source extraction. |
| `get_analysis_input_status` | `(*, limit: int = 20) -> dict[str, Any]` | `@_api_boundary` | Read bounded installed-provider census diagnostics, without source execution. |
| `doctor` | `(src_dir: str = '.', *, wiki_dir: str = DEFAULT_WIKI_DIR, strict: bool = False, allow_external_src: bool = False, source_selection: str \| Path \| None = None, report_schema: Literal['v1', 'auto'] = 'auto', comparison_policy: str \| None = None) -> DoctorResult` | `@overload` | — |
| `doctor` | `(src_dir: str = '.', *, wiki_dir: str = DEFAULT_WIKI_DIR, strict: bool = False, allow_external_src: bool = False, source_selection: str \| Path \| None = None, report_schema: Literal['v3'], comparison_policy: str \| None = None) -> DoctorV3Result` | `@overload` | — |
| `doctor` | `(src_dir: str = '.', *, wiki_dir: str = DEFAULT_WIKI_DIR, strict: bool = False, allow_external_src: bool = False, source_selection: str \| Path \| None = None, report_schema: Literal['v4'], comparison_policy: str \| None = None) -> DoctorV4Result` | `@overload` | — |
| `doctor` | `(src_dir: str = '.', *, wiki_dir: str = DEFAULT_WIKI_DIR, strict: bool = False, allow_external_src: bool = False, source_selection: str \| Path \| None = None, report_schema: Literal['auto', 'v1', 'v3', 'v4'] = 'auto', comparison_policy: str \| None = None) -> DoctorResult` | `@_api_boundary`, `@ac.comparison_entrypoint` | Return the stable read-only knowledge health report. |
| `build_documentation_query_service` | `(src_dir: str = '.', *, wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None, helper_cache_dir: str \| Path \| None = None, comparison_policy: str \| None = None) -> DocumentationGraphQueryService` | `@_native_query_boundary`, `@ac.comparison_entrypoint` | Build a supported graph query service over derived documentation data. |
| `_normalize_query_input` | `(callback: Callable[[], _R], *, field: str = 'request') -> _R` | — | — |
| `_normalize_query_choice` | `(value: object, *, field: str, allowed: tuple[str, ...]) -> str` | — | — |
| `_normalize_query_values` | `(values: object, *, field: str, allowed: tuple[str, ...], allow_qualified: bool = False) -> list[str] \| None` | — | — |
| `_normalize_optional_ownership` | `(value: object) -> str \| None` | — | — |
| `_normalize_query_limit` | `(value: object) -> int` | — | — |
| `_effective_query_limit` | `(service: DocumentationGraphQueryService \| None, value: int) -> int` | — | — |
| `flow_segment` | `(value: str, *, basis: str \| None = None, offset: int = 0, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, source_selection: str \| Path \| None = None) -> FlowSegmentResult` | `@_api_boundary` | Return a bounded exact-callable trace; reuse a service for no new extraction. |
| `flow_for_entrypoint` | `(id_or_symbol: object, *, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> FlowForEntrypointResult` | `@_api_boundary` | Return a bounded user-flow query result for an entry point. |
| `data_flow_for_entrypoint` | `(id_or_symbol: object, *, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> DataFlowForEntrypointResult` | `@_api_boundary` | Return a bounded data-flow query result for an entry point. |
| `callers` | `(symbol: object, *, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> CallersResult` | `@_api_boundary` | Return bounded callers for one callable symbol. |
| `callees` | `(symbol: object, *, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> CalleesResult` | `@_api_boundary` | Return bounded callees for one callable symbol. |
| `dependency_neighborhood` | `(path: object, *, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> DependencyNeighborhoodResult` | `@_api_boundary` | Return bounded dependency neighbors for one source path. |
| `pages_for_symbol` | `(symbol: object, *, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> PagesForSymbolResult` | `@_api_boundary` | Return wiki surface pages related to one symbol. |
| `get_concept` | `(locator_or_exact_route: object, *, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> ConceptResult` | `@_native_query_boundary` | Return one concept by current coordinate, durable UID, or alias. |
| `list_concept_sections` | `(locator_or_exact_route: object, *, ownership: str \| None = None, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> ConceptSectionsResult` | `@_native_query_boundary` | Return bounded document-order sections for one exact concept. |
| `related_concepts` | `(locator_or_exact_route: object, *, direction: str = 'both', kinds: Iterable[str] \| None = None, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> RelatedConceptsResult` | `@_native_query_boundary` | Return bounded knowledge relationships for one exact concept identity. |
| `traverse_typed_graph` | `(locator_or_exact_route: object, *, direction: str = 'both', kinds: Iterable[str] \| None = None, origins: Iterable[str] \| None = None, resolutions: Iterable[str] \| None = None, include_evidence: bool = False, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> TypedGraphTraversalResult` | `@_native_query_boundary` | Traverse persisted typed relationships for one exact concept. |
| `explain_evidence` | `(locator_or_exact_route: object, *, service: DocumentationGraphQueryService \| None = None, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, limit: int = 20, allow_external_src: bool = False, read_only: bool = True, source_selection: str \| Path \| None = None) -> EvidenceExplanationResult` | `@_native_query_boundary` | Return stored and computed evidence for one exact concept identity. |
| `_query_cost` | `(scope: str, *, supplied_paths: int = 0) -> dict[str, Any]` | — | — |
| `_with_query_envelope` | `(operation: str, payload: Mapping[str, Any], *, scope: str, supplied_paths: int = 0, request: Mapping[str, Any] \| None = None) -> DocumentationQueryResult` | — | — |
| `_bounded_query_records` | `(records: Iterable[Mapping[str, Any]], *, limit: int, offset: int = 0) -> tuple[list[dict[str, Any]], dict[str, Any]]` | — | — |
| `_bounded_raw_query_evidence` | `(records: Iterable[Mapping[str, Any]], *, limit: int) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]` | — | — |
| `_validate_documentation_query_request` | `(request: Mapping[str, Any]) -> tuple[str, int]` | — | — |
| `_query_offset` | `(request: Mapping[str, Any]) -> int` | — | — |
| `_require_full_inventory_opt_in` | `(request: Mapping[str, Any]) -> None` | — | — |
| `_snapshot_query_service` | `(wiki_dir: str, *, limit: int) -> DocumentationGraphQueryService` | — | — |
| `_combined_query_payload` | `(query: str, payloads: Iterable[Mapping[str, Any]], *, limit: int) -> dict[str, Any]` | — | — |
| `_surface_query` | `(service: DocumentationGraphQueryService, coordinate: str) -> dict[str, Any]` | — | — |
| `_source_inventory_summary` | `(path: str, record: Mapping[str, Any] \| None) -> dict[str, Any]` | — | — |
| `_existing_supplied_source_paths` | `(source_root: Path, paths: Iterable[str]) -> tuple[str, ...]` | — | — |
| `_selected_knowledge_records` | `(wiki_root: Path, selectors: Sequence[str], collections: tuple[str, ...], bindings: set[tuple[str, str]]) -> list[Mapping[str, Any]] \| None` | — | Read the selected stored records, or ``None`` when a full read is needed. |
| `_selected_surface_pages` | `(wiki_root: Path, bindings: set[tuple[str, str]]) -> list[dict[str, Any]]` | — | Read the surface index the selected generation commits to. |
| `_selected_impact_payload` | `(wiki_root: Path, selected_paths: Sequence[str], *, limit: int, offset: int, diff_supplied: bool) -> dict[str, Any] \| None` | — | Answer impact from the committed records of the supplied paths only. |
| `_impact_query` | `(request: Mapping[str, Any], *, src_dir: str, wiki_dir: str, limit: int, allow_external_src: bool, source_selection: str \| Path \| None) -> DocumentationQueryResult` | — | — |
| `query_documentation` | `(request: Mapping[str, Any], *, src_dir: str = '.', wiki_dir: str = DEFAULT_WIKI_DIR, allow_external_src: bool = False, source_selection: str \| Path \| None = None, helper_cache_dir: str \| Path \| None = None, comparison_policy: str \| None = None) -> DocumentationQueryResult` | `@_native_query_boundary`, `@ac.comparison_entrypoint` | Dispatch one exact bounded read-only documentation query. |
| `_normalise_focus` | `(focus: str \| list[str]) -> list[str]` | — | — |
| `_validate_wiki_dir` | `(wiki_dir: str) -> Path` | — | — |
| `_display_path` | `(path: Path) -> str` | — | — |
| `_wiki_page_payload` | `(page: wiki_surface.WikiSurfacePage) -> WikiPage` | — | — |
| `_wiki_page_counts` | `(pages: list[WikiPage]) -> WikiPageCounts` | — | — |
| `_query_service` | `(service: DocumentationGraphQueryService \| None, *, src_dir: str, wiki_dir: str, limit: int, allow_external_src: bool, read_only: bool, source_selection: str \| Path \| None) -> DocumentationGraphQueryService` | — | — |
| `_run_query` | `(callback: Callable[[], dict[str, Any]]) -> dict[str, Any]` | — | — |
| `export_documentation_run` | `(workspace: str \| Path, *, build: bool = False, builder_command: Iterable[str] \| None = None, knowledge_mode: str \| None = None, knowledge_public_repository_identity: str \| None = None) -> DocumentationExportResult` | `@_api_boundary` | Export a documentation workspace through the stable API boundary. |
| `build_cli_contract` | `(parser: argparse.ArgumentParser, *, package: Mapping[str, Any], program: str) -> dict[str, Any]` | `@_api_boundary` | Capture a caller-owned parser as data without parsing application arguments. |
| `get_cli_contract` | `() -> dict[str, Any]` | `@_api_boundary` | Return the installed llm-wiki command definitions as a versioned contract. |
| `render_cli_reference` | `(contract: Mapping[str, Any]) -> str` | `@_api_boundary` | Validate and render a supplied CLI contract without executing commands. |
| `validate_cli_contract` | `(contract: Mapping[str, Any]) -> None` | `@_api_boundary` | Validate the structure and commitments of a supplied CLI contract. |
| `get_behavior_facts` | `() -> dict[str, Any]` | `@_api_boundary` | Describe the installed provider's runtime requirements, defaults and bundled skills. |
| `validate_behavior_facts` | `(contract: Mapping[str, Any]) -> None` | `@_api_boundary` | Validate a versioned behavior facts document and its content commitment. |
| `render_behavior_reference` | `(contract: Mapping[str, Any]) -> str` | `@_api_boundary` | Render validated behavior facts as Markdown. |
| `export_publication_candidate` | `(consumer_root: str \| Path = '.', *, output_dir: str \| Path, config_path: str \| Path = '.llm-wiki/publication.json', target_dir: str \| Path \| None = None, baseline: Mapping[str, Any] \| None = None, reviews: Mapping[str, Any] \| None = None, previous_receipt: Mapping[str, Any] \| None = None, candidate_review: Mapping[str, Any] \| None = None, source_revision: str \| None = None, target_revision: str \| None = None) -> dict[str, Any]` | `@_api_boundary` | Render an explicitly mapped local wiki candidate without remote delivery. |
| `check_publication_candidate` | `(consumer_root: str \| Path = '.', *, candidate_dir: str \| Path, receipt: Mapping[str, Any], config_path: str \| Path = '.llm-wiki/publication.json', target_dir: str \| Path \| None = None, baseline: Mapping[str, Any] \| None = None, reviews: Mapping[str, Any] \| None = None, previous_receipt: Mapping[str, Any] \| None = None, candidate_review: Mapping[str, Any] \| None = None, source_revision: str \| None = None, target_revision: str \| None = None) -> dict[str, Any]` | `@_api_boundary` | Recheck candidate bytes, current inputs and exact-basis local review. |
| `review_publication_candidate` | `(receipt: Mapping[str, Any], *, reviewer: str, reason: str) -> dict[str, Any]` | `@_api_boundary` | Prepare an exact-candidate approval for the consumer's review process. |
| `validate_publication_receipt` | `(receipt: Mapping[str, Any]) -> None` | `@_api_boundary` | Validate the shape and commitments of a saved local candidate receipt. |
| `capture_publication_basis` | `(consumer_root: str \| Path = '.', *, config_path: str \| Path = '.llm-wiki/publication.json', target_dir: str \| Path \| None = None, baseline: Mapping[str, Any] \| None = None) -> dict[str, Any]` | `@_api_boundary` | Capture complete local publication inputs without remote access or writes. |
| `compare_publication_impact` | `(candidate: Mapping[str, Any], baseline: Mapping[str, Any] \| None = None, *, reviews: Mapping[str, Any] \| None = None) -> dict[str, Any]` | `@_api_boundary` | Compare publication bases and exact-basis review decisions without writes. |
| `resolve_publication_finding` | `(report: Mapping[str, Any], candidate: Mapping[str, Any], *, finding_id: str, reviewer: str, reason: str, reviews: Mapping[str, Any] \| None = None, decision: str = 'still-current') -> dict[str, Any]` | `@_api_boundary` | Return a proposed current or retired decision for caller-owned acceptance. |
| `_call_calibration_controller` | `(name: str, *args: Any, **kwargs: Any) -> Any` | — | Call one isolated calibration operation after an explicit API request. |
| `prepare_calibration_run` | `(root: str \| Path, *, control_workspaces: Sequence[str \| Path], execution_manifest: Mapping[str, Any]) -> P0CalibrationRun` | `@_api_boundary` | Freeze two matching documentation controls into a fresh cohort. |
| `admit_calibration_run` | `(root: str \| Path, *, authority_grant: Mapping[str, Any], broker_attestation: Mapping[str, Any] \| None = None) -> P0CalibrationRun` | `@_api_boundary` | Authorize one frozen calibration cohort. |
| `get_calibration_run_status` | `(root: str \| Path) -> P0CalibrationStatus` | `@_api_boundary` | Return verified calibration status without advancing the lifecycle. |
| `build_calibration_agent_packet` | `(root: str \| Path, *, role: str) -> P0CalibrationAgentPacket` | `@_api_boundary` | Build one bounded calibration role packet. |
| `dispatch_calibration_agent` | `(root: str \| Path, *, role: str) -> P0CalibrationDispatchReceipt` | `@_api_boundary` | Dispatch one issued calibration packet. |
| `record_calibration_agent_result` | `(root: str \| Path, *, dispatch_receipt: P0CalibrationDispatchReceipt \| Mapping[str, Any], result: P0CalibrationAgentResult \| Mapping[str, Any]) -> P0CalibrationRun` | `@_api_boundary` | Import one authenticated calibration result. |
| `verify_calibration_run` | `(root: str \| Path, *, advance: bool = True) -> P0CalibrationVerificationReport` | `@_api_boundary` | Recompute calibration gates and optionally advance the lifecycle. |
| `use_calibration_host_broker_authenticator` | `(authenticator: HostBrokerAuthenticator) -> Iterator[None]` | `@contextmanager` | Scope a host authenticator while preserving caller-block exceptions. |
| `_deprecated_api_alias` | `(replacement: Callable[..., Any], *, legacy_name: str, replacement_name: str) -> Callable[..., Any]` | — | — |

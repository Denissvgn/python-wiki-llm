"""Stable machine-readable contracts exposed by source-adapter commands.

The extract contract stays at ``llm-wiki-extract/v1`` while data-flow metadata
is added as optional fields. Consumers must tolerate inventories without
``data_effects``, call argument summaries, top-level ``data_flows``, or the
versioned ``data_flow_details`` sibling because older payloads and non-Python
extractors may not emit them. A schema version bump is reserved for
incompatible shape changes to existing fields.

Static flow results may add ``analysis`` (``llm-wiki-callable-effect-coverage/v1``)
and per-step qualifications for callable records, source effect observations,
and collector totals. Flow assembly can be evaluated while effect analysis is
partial or unavailable. Observation counts describe captured static evidence;
unavailable collectors cannot establish that a handler body has no effects.
Known collector omissions qualify effect coverage as partial. Additive
``collector_counts`` and ``collector_observations`` retain observed, emitted,
and omitted counts for source steps with available totals; unknown counts
remain null and are excluded from the known subtotal.

Dockerfile records may add ``stage_schema_version`` (``llm-wiki-dockerfile-stages/v1``).
Each stage owns its source declarations and ordered ``instructions`` with source
lines. ``base_stage`` links an earlier named FROM stage; COPY --from does not
imply configuration inheritance. ``configuration_scope`` qualifies flat
configuration fields as final-stage declarations, rather than effective image
defaults. Aggregate COPY/ARG records retain their stage index (or null for
global ARG) and line, while ``global_build_args`` exposes pre-FROM declarations.
No external base-image inspection or build-argument evaluation is performed.

Dependency/load-order architecture decisions also stay additive under the
current extract contract: deep Python inventory may include ``data_effects`` on
function entries, including bounded ``boundary_effects`` for filesystem,
environment, process, network, output, and logging calls; ``module_calls`` only
when module-level side effects exist; ``main_block_calls`` for calls inside a
Python ``if __name__ == "__main__"`` guard; and ``extract --deep`` may include
a top-level ``data_flows`` list plus a top-level ``dependencies`` block.
The dependency block may contain versioned ``version_details`` records; its
legacy per-language ``versions`` map remains unchanged.
TypeScript imports may add ``type_only`` and ``type_only_declaration`` booleans
and ``runtime`` (``erased``, ``conditional``, or ``present``). A type-only
specifier erases its binding, but its statement can retain module evaluation.
Only guaranteed-erased declarations are excluded from startup constraints;
ordinary binding imports remain conditional on compiler emission. Dependency
projections may add possible startup ``import_time_edges``, ``type_only_edges``, ``conditional_import_time_edges``,
``type_cycles``, ``preserved_cycles``, and ``conditional_cycles`` without changing
coupling ``edges`` or the possible startup SCCs in ``cycles``. Preserved cycles
remain explicit even when compiler-dependent edges enlarge their components.
An optional import ``scope`` is a string. Malformed scope metadata cannot
establish known structural evidence; an unclassified scope does not prove that
an import is deferred or erased.
Python dependency reconciliation treats ``sys.stdlib_module_names`` as the
stdlib source when available, falls back to the bundled Python 3.9 list in
dependency analysis, and uses the curated import-to-distribution aliases there
with optional project overrides from ``[tool.llm-wiki.dependency-aliases]``.
Reconstructable Python contracts also remain additive: parameter ``kind``
values preserve declaration separators, while class/attribute records may add
enum members, type-alias targets, normalized Pydantic field state, model
configuration, and validator metadata. Extraction remains syntax-only and
consumers must tolerate these optional records being absent.
Deep TypeScript property records add an ``optional`` boolean for the explicit
question token. Names, types, and defaults retain their existing meanings;
neither a union with ``undefined`` nor an initializer determines optionality.
Deep Python inventory may additionally expose per-file ``frameworks.fastapi``
declarations and the payload may expose top-level ``api_contracts`` assembled
from static syntax or an authoritative source-contained OpenAPI export. These
records, their diagnostics, and entry-point ``routes`` remain optional under
``llm-wiki-extract/v1``.
"""

from __future__ import annotations

EXTRACT_SCHEMA_VERSION = "llm-wiki-extract/v1"
NORMALIZATION_DIAGNOSTIC_SCHEMA_VERSION = "llm-wiki-normalization-diagnostic/v1"
CONTEXT_BUDGET_PROTOCOL_VERSION = "llm-wiki-context/v3"
CONTEXT_COMPACT_PROTOCOL_VERSION = "llm-wiki-context/v4"
CONTEXT_COMPACT_REFUSAL_SCHEMA_VERSION = "llm-wiki-context-budget-refusal/v2"
CONTEXT_METADATA_DETAILS_SCHEMA_VERSION = "llm-wiki-context-metadata-details/v1"
CONTEXT_PROTOCOL_VERSION = "llm-wiki-context/v1"
CONTEXT_KNOWLEDGE_PROTOCOL_VERSION = "llm-wiki-context/v2"
CI_CHECK_SCHEMA_VERSION = "llm-wiki-ci-check/v1"
CI_CHECK_V2_SCHEMA_VERSION = "llm-wiki-ci-check/v2"
CI_CHECK_V3_SCHEMA_VERSION = "llm-wiki-ci-check/v3"
PROGRESS_SCHEMA_VERSION = "llm-wiki-progress/v1"
KNOWLEDGE_REUSE_SCHEMA_VERSION = "llm-wiki-knowledge-reuse/v1"
DOCTOR_SCHEMA_VERSION = "llm-wiki-doctor/v1"
DOCTOR_V3_SCHEMA_VERSION = "llm-wiki-doctor/v3"
HEALTH_DETAILS_SCHEMA_VERSION = "llm-wiki-health-details/v1"
HEALTH_DETAILS_V2_SCHEMA_VERSION = "llm-wiki-health-details/v2"
ANALYSIS_COMPATIBILITY_SCHEMA_VERSION = "llm-wiki-analysis-compatibility/v1"
ANALYSIS_COMPARISON_SCHEMA_VERSION = "llm-wiki-analysis-comparison/v1"
DOCTOR_V4_SCHEMA_VERSION = "llm-wiki-doctor/v4"
CI_CHECK_V4_SCHEMA_VERSION = "llm-wiki-ci-check/v4"
QUALIFIED_CONTEXT_PACKET_SCHEMA_VERSION = "llm-wiki-qualified-context-packet/v1"
QUALIFIED_CONTEXT_PACKET_KNOWLEDGE_SCHEMA_VERSION = (
    "llm-wiki-qualified-context-packet/v2"
)
QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION = (
    "llm-wiki-qualified-context-packet/v3"
)
EVAL_LITE_TASK_SCHEMA_VERSION = "llm-wiki-eval-lite-task/v1"
EVAL_LITE_PLAN_SCHEMA_VERSION = "llm-wiki-eval-lite-plan/v1"
EXTRACT_DATA_FLOW_DETAILS_SCHEMA_VERSION = "llm-wiki-extract-data-flow-details/v1"
DEPENDENCY_VERSION_DETAILS_SCHEMA_VERSION = "llm-wiki-dependency-version-details/v1"
BOOTSTRAP_SUMMARY_SCHEMA_VERSION = "llm-wiki-bootstrap-summary/v1"
KNOWLEDGE_SCHEMA_VERSION = "llm-wiki-knowledge/v1"
KNOWLEDGE_SCHEMA_FILENAME = "llm-wiki-knowledge-v1.schema.json"
TYPED_GRAPH_EXTENSION_KEY = "llm-wiki/typed-graph-v1"
TYPED_GRAPH_SCHEMA_VERSION = "llm-wiki-typed-graph/v1"
SECTION_OWNERSHIP_EXTENSION_KEY = "llm-wiki/section-ownership-v1"
SECTION_OWNERSHIP_SCHEMA_VERSION = "llm-wiki-section-ownership/v1"
GOVERNANCE_SCHEMA_VERSION = "llm-wiki-governance/v1"
GOVERNANCE_EXTENSION_KEY = "llm-wiki/governance-v1"
GOVERNANCE_HASH_EXTENSION_KEY = "llm-wiki/governance-hash"
VERIFICATION_RECEIPT_SCHEMA_VERSION = "llm-wiki-verification-receipt/v1"
BOOTSTRAP_SKIP_DATA_FLOW_FLAG = "--skip-data-flow"
DOCUMENTATION_RUN_SCHEMA_VERSION = "llm-wiki-documentation-run/v1"
DOCUMENTATION_AGENT_PACKET_SCHEMA_VERSION = "llm-wiki-documentation-agent-packet/v1"
DOCUMENTATION_AGENT_RESULT_SCHEMA_VERSION = "llm-wiki-documentation-agent-result/v1"
DOCUMENTATION_WORKLIST_SCHEMA_VERSION = "llm-wiki-documentation-worklist/v1"
DOCUMENTATION_SEMANTIC_READINESS_SCHEMA_VERSION = (
    "llm-wiki-documentation-semantic-readiness/v1"
)
DOCUMENTATION_REVIEW_LEDGER_SCHEMA_VERSION = "llm-wiki-documentation-review-ledger/v1"
DOCUMENTATION_VERIFICATION_SCHEMA_VERSION = "llm-wiki-documentation-verification/v1"
DOCUMENTATION_FINAL_REPORT_SCHEMA_VERSION = "llm-wiki-documentation-final-report/v1"
DOCUMENTATION_MODEL_ROUTING_SCHEMA_VERSION = "llm-wiki-documentation-model-routing/v1"
DOCUMENTATION_MODEL_SELECTION_SCHEMA_VERSION = (
    "llm-wiki-documentation-model-selection/v1"
)
P0_FLOW_CENSUS_SCHEMA_VERSION = "llm-wiki-p0-flow-census/v1"
P0_CALIBRATION_SHADOW_SCHEMA_VERSION = "llm-wiki-p0-calibration-shadow/v1"
P0_CALIBRATION_PREFLIGHT_SCHEMA_VERSION = "llm-wiki-p0-calibration-preflight/v1"
P0_CALIBRATION_VERDICT_SCHEMA_VERSION = "llm-wiki-p0-calibration-verdict/v1"
P0_CALIBRATION_RUN_SCHEMA_VERSION = "llm-wiki-p0-calibration-run/v1"
P0_CALIBRATION_EXECUTION_MANIFEST_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-execution-manifest/v1"
)
P0_CALIBRATION_CONTROL_RECORD_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-control-record/v1"
)
P0_CALIBRATION_RUNTIME_BINDINGS_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-runtime-bindings/v1"
)
P0_CALIBRATION_ADMISSION_SCHEMA_VERSION = "llm-wiki-p0-calibration-admission/v1"
P0_CALIBRATION_EVIDENCE_BUNDLE_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-evidence-bundle/v1"
)
P0_CALIBRATION_AUTHORITY_GRANT_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-authority-grant/v1"
)
P0_CALIBRATION_ISOLATION_ATTESTATION_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-isolation-attestation/v1"
)
P0_CALIBRATION_ROLE_CAPABILITY_MATRIX_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-role-capability-matrix/v1"
)
P0_CALIBRATION_ISOLATION_PROBE_REQUEST_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-isolation-probe-request/v1"
)
P0_CALIBRATION_ISOLATION_PROBE_RESULT_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-isolation-probe-result/v1"
)
P0_CALIBRATION_AGENT_PACKET_SCHEMA_VERSION = "llm-wiki-p0-calibration-agent-packet/v1"
P0_CALIBRATION_AGENT_RESULT_SCHEMA_VERSION = "llm-wiki-p0-calibration-agent-result/v1"
P0_CALIBRATION_DISPATCH_RECEIPT_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-dispatch-receipt/v1"
)
P0_CALIBRATION_ACCESS_EVENT_SCHEMA_VERSION = "llm-wiki-p0-calibration-access-event/v1"
P0_CALIBRATION_TRANSITION_SCHEMA_VERSION = "llm-wiki-p0-calibration-transition/v1"
P0_CALIBRATION_TRANSACTION_SCHEMA_VERSION = "llm-wiki-p0-calibration-transaction/v1"
P0_CALIBRATION_AMBIGUOUS_RECOVERY_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-ambiguous-recovery/v1"
)
P0_CALIBRATION_EMERGENCY_REJECTION_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-emergency-rejection/v1"
)
P0_CALIBRATION_VERIFICATION_REPORT_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-verification-report/v1"
)
P0_CALIBRATION_FROZEN_INTAKE_SCHEMA_VERSION = "llm-wiki-p0-calibration-frozen-intake/v1"
P0_CALIBRATION_TASK_ORACLE_SCHEMA_VERSION = "llm-wiki-p0-calibration-task-oracle/v1"
P0_CALIBRATION_LABEL_FIELD_CONTRACT_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-label-field-contract/v1"
)
P0_CALIBRATION_OPTIMIZER_SEARCH_CONTRACT_SCHEMA_VERSION = (
    "llm-wiki-p0-calibration-optimizer-search-contract/v1"
)
P0_CALIBRATION_DECISION_SCOPE = "p0_policy_default"

# Authoritative registry for public protocol and schema identifiers declared in
# this module.  Entries reference the constants rather than repeating literals
# so a version string cannot silently diverge from its registered value.
PROTOCOL_VERSIONS = (
    EXTRACT_SCHEMA_VERSION,
    NORMALIZATION_DIAGNOSTIC_SCHEMA_VERSION,
    CONTEXT_PROTOCOL_VERSION,
    CONTEXT_KNOWLEDGE_PROTOCOL_VERSION,
    CONTEXT_BUDGET_PROTOCOL_VERSION,
    CONTEXT_COMPACT_PROTOCOL_VERSION,
    CONTEXT_COMPACT_REFUSAL_SCHEMA_VERSION,
    CONTEXT_METADATA_DETAILS_SCHEMA_VERSION,
    CI_CHECK_SCHEMA_VERSION,
    CI_CHECK_V2_SCHEMA_VERSION,
    CI_CHECK_V3_SCHEMA_VERSION,
    CI_CHECK_V4_SCHEMA_VERSION,
    PROGRESS_SCHEMA_VERSION,
    KNOWLEDGE_REUSE_SCHEMA_VERSION,
    DOCTOR_SCHEMA_VERSION,
    DOCTOR_V3_SCHEMA_VERSION,
    DOCTOR_V4_SCHEMA_VERSION,
    HEALTH_DETAILS_SCHEMA_VERSION,
    HEALTH_DETAILS_V2_SCHEMA_VERSION,
    ANALYSIS_COMPATIBILITY_SCHEMA_VERSION,
    ANALYSIS_COMPARISON_SCHEMA_VERSION,
    QUALIFIED_CONTEXT_PACKET_SCHEMA_VERSION,
    QUALIFIED_CONTEXT_PACKET_KNOWLEDGE_SCHEMA_VERSION,
    QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION,
    EVAL_LITE_TASK_SCHEMA_VERSION,
    EVAL_LITE_PLAN_SCHEMA_VERSION,
    EXTRACT_DATA_FLOW_DETAILS_SCHEMA_VERSION,
    DEPENDENCY_VERSION_DETAILS_SCHEMA_VERSION,
    BOOTSTRAP_SUMMARY_SCHEMA_VERSION,
    KNOWLEDGE_SCHEMA_VERSION,
    TYPED_GRAPH_SCHEMA_VERSION,
    SECTION_OWNERSHIP_SCHEMA_VERSION,
    GOVERNANCE_SCHEMA_VERSION,
    VERIFICATION_RECEIPT_SCHEMA_VERSION,
    DOCUMENTATION_RUN_SCHEMA_VERSION,
    DOCUMENTATION_AGENT_PACKET_SCHEMA_VERSION,
    DOCUMENTATION_AGENT_RESULT_SCHEMA_VERSION,
    DOCUMENTATION_WORKLIST_SCHEMA_VERSION,
    DOCUMENTATION_SEMANTIC_READINESS_SCHEMA_VERSION,
    DOCUMENTATION_REVIEW_LEDGER_SCHEMA_VERSION,
    DOCUMENTATION_VERIFICATION_SCHEMA_VERSION,
    DOCUMENTATION_FINAL_REPORT_SCHEMA_VERSION,
    DOCUMENTATION_MODEL_ROUTING_SCHEMA_VERSION,
    DOCUMENTATION_MODEL_SELECTION_SCHEMA_VERSION,
    P0_FLOW_CENSUS_SCHEMA_VERSION,
    P0_CALIBRATION_SHADOW_SCHEMA_VERSION,
    P0_CALIBRATION_PREFLIGHT_SCHEMA_VERSION,
    P0_CALIBRATION_VERDICT_SCHEMA_VERSION,
    P0_CALIBRATION_RUN_SCHEMA_VERSION,
    P0_CALIBRATION_EXECUTION_MANIFEST_SCHEMA_VERSION,
    P0_CALIBRATION_CONTROL_RECORD_SCHEMA_VERSION,
    P0_CALIBRATION_RUNTIME_BINDINGS_SCHEMA_VERSION,
    P0_CALIBRATION_ADMISSION_SCHEMA_VERSION,
    P0_CALIBRATION_EVIDENCE_BUNDLE_SCHEMA_VERSION,
    P0_CALIBRATION_AUTHORITY_GRANT_SCHEMA_VERSION,
    P0_CALIBRATION_ISOLATION_ATTESTATION_SCHEMA_VERSION,
    P0_CALIBRATION_ROLE_CAPABILITY_MATRIX_SCHEMA_VERSION,
    P0_CALIBRATION_ISOLATION_PROBE_REQUEST_SCHEMA_VERSION,
    P0_CALIBRATION_ISOLATION_PROBE_RESULT_SCHEMA_VERSION,
    P0_CALIBRATION_AGENT_PACKET_SCHEMA_VERSION,
    P0_CALIBRATION_AGENT_RESULT_SCHEMA_VERSION,
    P0_CALIBRATION_DISPATCH_RECEIPT_SCHEMA_VERSION,
    P0_CALIBRATION_ACCESS_EVENT_SCHEMA_VERSION,
    P0_CALIBRATION_TRANSITION_SCHEMA_VERSION,
    P0_CALIBRATION_TRANSACTION_SCHEMA_VERSION,
    P0_CALIBRATION_AMBIGUOUS_RECOVERY_SCHEMA_VERSION,
    P0_CALIBRATION_EMERGENCY_REJECTION_SCHEMA_VERSION,
    P0_CALIBRATION_VERIFICATION_REPORT_SCHEMA_VERSION,
    P0_CALIBRATION_FROZEN_INTAKE_SCHEMA_VERSION,
    P0_CALIBRATION_TASK_ORACLE_SCHEMA_VERSION,
    P0_CALIBRATION_LABEL_FIELD_CONTRACT_SCHEMA_VERSION,
    P0_CALIBRATION_OPTIMIZER_SEARCH_CONTRACT_SCHEMA_VERSION,
)

# The CLI, controller, and OCI broker all validate the same direct calibration
# packet bytes; the broker adds no transport envelope. Probe requests use the
# same conservative absolute ceiling. Keep the compatibility names as aliases
# of one source of truth so the consumers cannot drift independently.
CALIBRATION_MAX_PACKET_BYTES = 16 * 1024 * 1024
CALIBRATION_CONTROLLER_MAX_PACKET_BYTES = CALIBRATION_MAX_PACKET_BYTES
OCI_MAX_PACKET_BYTES = CALIBRATION_MAX_PACKET_BYTES

# Knowledge disclosure modes a documentation run accepts.
#: Generated surfaces sync can initialize on request.
INITIALIZABLE_SURFACES = ("flows", "dependencies", "api-contracts")

SUPPORTED_DOCUMENTATION_KNOWLEDGE_MODES = frozenset(
    {"off", "public-portable", "internal"}
)

EXTRACT_ADDITIVE_FIELDS = {
    "call_bindings",
    "main_block_call_bindings",
    "python_bindings",
    "python_constructor_facts_version",
    "classes[].python_constructor_dispatch",
    "python_import_scope",
    "calls[].args",
    "calls[].column",
    "calls[].kwargs",
    "classes[].attributes[].alias",
    "classes[].attributes[].annotated_metadata",
    "classes[].attributes[].constraints",
    "classes[].attributes[].default_factory",
    "classes[].attributes[].description",
    "classes[].attributes[].examples",
    "classes[].attributes[].line",
    "classes[].attributes[].literal_values",
    "classes[].attributes[].nullable",
    "classes[].attributes[].optional",
    "classes[].attributes[].required",
    "classes[].attributes[].serialization_alias",
    "classes[].attributes[].unknowns",
    "classes[].attributes[].validation_alias",
    "classes[].attributes[].value",
    "classes[].class_keywords",
    "classes[].inferred",
    "classes[].kind",
    "classes[].literal_values",
    "classes[].methods[].validator",
    "classes[].model_config",
    "classes[].model_config[].unknowns",
    "classes[].model_kind",
    "classes[].target",
    "classes[].type_params",
    "data_effects",
    "data_effects.inputs[].parameter_kind",
    "data_flow_details",
    "data_flows",
    "dependencies.version_details",
    "entrypoints[].routes",
    "frameworks.fastapi",
    "go_package",
    "go_import_scope",
    "frameworks.go_http",
    "call_limitations",
    "calls[].go_binding",
    "calls[].invocation",
    "functions[].exported",
    "classes[].methods[].exported",
    "classes[].methods[].source_file",
    "main_block_calls",
    "params[].kind",
    "params[].optional",
    "params[].rest",
    "functions[].type_params",
    "functions[].overloads",
    "classes[].methods[].type_params",
    "classes[].methods[].overloads",
    "classes[].target_truncated",
    "classes[].target_sha256",
    "api_contracts",
}

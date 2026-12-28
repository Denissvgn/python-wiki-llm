# drift_ownership Module

**Path:** `src/llm_wiki_cli/services/drift_ownership.py`

## Description

Read-only ownership decisions for a trusted caller with pinned Git inputs.

The caller authenticates repository and user IDs, the target tip, head event,
writer attestations and accepted reviews independently of PR contents. Neither
a branch name, a digest nor a successful decision confers write authority.

## Imports

| Source | Symbols |
|--------|---------|
| `.change_selection` | `_safe_diff_path` |
| `.drift_content` | `ContentMismatch`, `ContentVerification`, `manifest_present`, `verify_generated_content` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `RuleFacts` |
| `.drift_lookups` | `LookupLimits` |
| `.drift_owners` | `_generator_inventory` |
| `.drift_python` | `PythonExport` |
| `.drift_report` | `build_drift_report` |
| `.drift_snapshots` | `DriftSnapshots` |
| `.publication_impact` | `publication_target_observation` |
| `.sync_analysis` | `compute_sync_diff` |
| `.team` | `TEAM_CONFIG_PATH`, `TeamConfigError`, `WikiOwnership`, `accepted_ownership`, `ownership_root` |
| `__future__` | `annotations` |
| `dataclasses` | `asdict`, `dataclass`, `replace` |
| `llm_wiki_engine.knowledge_evidence` | `hash_json` |
| `llm_wiki_engine.knowledge_storage` | `MAX_OBJECT_BYTES` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.source_selection` | `validate_persisted_source_selection_identity` |
| `llm_wiki_engine.sync_manifest` | `MANIFEST_FILENAME` |
| `llm_wiki_engine.validation` | `portable_path_key` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_ownership.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_ownership.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (3) |
| Outbound | `src` (18) |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AuthenticatedWriter](../entities/AuthenticatedWriter.md) | 43 | — | Verified principal for this exact ref, commit and integration basis. |
| [Change](../entities/drift_ownership_Change.md) | 54 | — | — |
| [NarrativeTopic](../entities/NarrativeTopic.md) | 65 | — | Accepted source-relative inputs for a wiki-relative page or ATX section. |
| [AcceptedReview](../entities/AcceptedReview.md) | 84 | — | Authenticated still-current decision from the accepted review ledger. |
| [AcceptedPolicy](../entities/AcceptedPolicy.md) | 94 | — | Host grants and rule inputs at the actual target tip, never the PR head. |
| [OwnershipDecision](../entities/OwnershipDecision.md) | 117 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_identity` | `(value: str) -> bool` | — | — |
| `_identities` | `(values: tuple[str, ...]) -> None` | — | — |
| `_source_root` | `(snapshots: DriftSnapshots) -> str` | — | — |
| `_authority` | `(snapshots: DriftSnapshots, policy: AcceptedPolicy, change: Change, gaps: set[str]) -> tuple[WikiOwnership \| None, bool]` | — | — |
| `_wiki_changes` | `(snapshots: DriftSnapshots, wiki_dir: str, owner: WikiOwnership \| None) -> tuple[tuple[str, ...], tuple[str, ...]]` | — | — |
| `_finding` | `(kind: str, path: str, reason: str, repair: str, *, rule: str = 'ownership', section: str = 'page', source: str \| None = None, entity: str \| None = None, ownership: str = 'generated', expected: str \| None = None, actual: str \| None = None) -> dict` | — | — |
| `_structural` | `(item: ContentMismatch, kind: str, *, pending: bool = False) -> dict` | — | — |
| `_manifest_changed` | `(snapshots: DriftSnapshots, content: ContentVerification) -> bool` | — | — |
| `_narratives` | `(snapshots: DriftSnapshots, policy: AcceptedPolicy, findings: list[dict], limits: LookupLimits) -> tuple[RuleFacts, tuple[str, ...]]` | — | Bind the entire watched source set and exact available content to its owner. |
| `evaluate_ownership` | `(snapshots: DriftSnapshots, *, policy: AcceptedPolicy, change: Change, lookup_limits: LookupLimits = LookupLimits()) -> OwnershipDecision` | — | Run inside open_drift_snapshots. Use the result only after successful exit. |

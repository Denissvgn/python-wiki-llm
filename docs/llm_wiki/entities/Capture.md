# _Capture

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:207`
**Kind:** Class
**Bases:** —
**Module:** [drift_lookups](../modules/drift_lookups.md)

## Description

_Auto-generated from `_Capture` in `src/llm_wiki_cli/services/drift_lookups.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(wiki_root: Path, limits: LookupLimits, partition: LookupPartition \| None = None)` | — | — |
| `charge_records` | `(count: int) -> None` | — | — |
| `charge_metadata` | `(dimension: str, amount: int, reader: KnowledgeStoreReader \| None = None) -> None` | — | Include non-store decodes and repeated catalog work in the same allowance. |
| `batch` | `(keys: Sequence[str], collections: tuple[str, ...]) -> Iterable[tuple[str, Row]]` | — | — |
| `lookup` | `(paths: Sequence[str], page_rows: Sequence[Row], *, include_sections: bool) -> dict[str, Iterable[Row]]` | — | — |
| `sections` | `(page: Row, target: Row) -> list[Row]` | — | — |
| `fallback_blocker` | `(root: bytes, schema: str, field: str) -> str \| None` | — | Reject impossible retries without spending or masking the first failure. |
| `full` | `(root: bytes, surface: bytes, manifest_bytes: bytes, schema: Any) -> tuple[ValidatedKnowledgeArtifacts, SyncManifest]` | — | — |
| `finish` | `() -> None` | — | — |
| `work` | `() -> dict[str, int]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Capture (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1["_capture_impact (src/llm_wiki_cli/services/drift_lookups.py)"]
    n2["_full_records (src/llm_wiki_cli/services/drift_lookups.py)"]
    n3["capture_impact_lookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_lookups.md"
    click n2 "../modules/drift_lookups.md"
    click n3 "../modules/drift_lookups.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 10 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_capture_impact` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `_full_records` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `capture_impact_lookup` | call | [drift_lookups](../modules/drift_lookups.md) | 1 |

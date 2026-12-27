# ContentMismatch

**Location:** `src/llm_wiki_cli/services/drift_content.py:57`
**Kind:** Class
**Bases:** —
**Module:** [drift_content](../modules/drift_content.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

An owned obligation. Human prose is absent from both comparison hashes.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `str` | *required* | — |
| `kind` | `PageKind` | *required* | — |
| `source` | `str \| None` | *required* | — |
| `symbol` | `str \| None` | *required* | — |
| `occurrence` | `int \| None` | *required* | — |
| `category` | `str \| None` | *required* | — |
| `difference` | `SectionDifference` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ContentMismatch (src/llm_wiki_cli/services/drift_content.py)"]
    n1["_difference (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_Inspection.covers (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_partial_repair (src/llm_wiki_cli/services/drift_content.py)"]
    n4["_row_mismatches (src/llm_wiki_cli/services/drift_content.py)"]
    n5["verify_generated_content.#60;locals#62;.obligation (src/llm_wiki_cli/services/drift_content.py)"]
    n6["_structural (src/llm_wiki_cli/services/drift_ownership.py)"]
    n7["src/llm_wiki_cli/services/sync_range.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/drift_content.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/drift_content.md"
    click n6 "../modules/drift_ownership.md"
    click n7 "../modules/sync_range.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_content](../modules/drift_content.md) | 0 | `category`, `difference`, `kind`, `occurrence`, `path`, `source`, `symbol` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_difference` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_difference` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_Inspection.covers` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_partial_repair` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_row_mismatches` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `verify_generated_content.<locals>.obligation` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_structural` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `sync_range` | import | [sync_range](../modules/sync_range.md) | — |

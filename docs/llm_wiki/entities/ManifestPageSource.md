# ManifestPageSource

**Location:** `src/llm_wiki_engine/sync_manifest.py:154`
**Kind:** Class
**Bases:** —
**Module:** [sync_manifest](../modules/sync_manifest.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Last observed source coordinate for one module or entity page.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `scope` | `str` | *required* | — |
| `source_path` | `str` | *required* | — |
| `entity_name` | `str \| None` | `None` | — |
| `occurrence` | `int \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |
| `to_payload` | `() -> dict[str, object]` | — | — |
| `from_payload` | `(value: object, field_name: str) -> ManifestPageSource` | `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ManifestPageSource (src/llm_wiki_engine/sync_manifest.py)"]
    n1["_former_owner (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["_recorded_page (src/llm_wiki_cli/services/drift_content.py)"]
    n4["_recorded_texts (src/llm_wiki_cli/services/drift_content.py)"]
    n5["_retired_content (src/llm_wiki_cli/services/drift_content.py)"]
    n6["_declared (src/llm_wiki_cli/services/drift_mapping.py)"]
    n7["_place (src/llm_wiki_cli/services/governed_names.py)"]
    n8["_original_owners (src/llm_wiki_cli/services/historical_retirement.py)"]
    n9["_lint_retired_entity_mappings (src/llm_wiki_cli/services/lint_service.py)"]
    n10["_current_definitions (src/llm_wiki_cli/services/page_custody.py)"]
    n11["_entity_origins (src/llm_wiki_cli/services/page_custody.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/sync_manifest.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
    click n4 "../modules/drift_content.md"
    click n5 "../modules/drift_content.md"
    click n6 "../modules/drift_mapping.md"
    click n7 "../modules/governed_names.md"
    click n8 "../modules/historical_retirement.md"
    click n9 "../modules/lint_service.md"
    click n10 "../modules/page_custody.md"
    click n11 "../modules/page_custody.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_manifest](../modules/sync_manifest.md) | 3 | `entity_name`, `occurrence`, `scope`, `source_path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_former_owner` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_recorded_page` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_recorded_texts` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_retired_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_declared` | call | [drift_mapping](../modules/drift_mapping.md) | 1 |
| `_declared` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `_place` | type_reference | [governed_names](../modules/governed_names.md) | — |
| `_original_owners` | call | [historical_retirement](../modules/historical_retirement.md) | 2 |
| `_lint_retired_entity_mappings` | type_reference | [lint_service](../modules/lint_service.md) | — |
| `_current_definitions` | call | [page_custody](../modules/page_custody.md) | 1 |
| `_entity_origins` | call | [page_custody](../modules/page_custody.md) | 1 |

> References: showing 12 of 57 logical references; 45 omitted by the 12-row generated summary limit.

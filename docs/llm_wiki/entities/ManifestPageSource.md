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
    n1["current_texts (src/llm_wiki_cli/services/described_pages.py)"]
    n2["declaration (src/llm_wiki_cli/services/described_pages.py)"]
    n3["generated_page (src/llm_wiki_cli/services/described_pages.py)"]
    n4["recorded_rows (src/llm_wiki_cli/services/described_pages.py)"]
    n5["recorded_texts (src/llm_wiki_cli/services/described_pages.py)"]
    n6["_former_owner (src/llm_wiki_cli/services/drift_content.py)"]
    n7["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n8["_recorded_page (src/llm_wiki_cli/services/drift_content.py)"]
    n9["_recorded_texts (src/llm_wiki_cli/services/drift_content.py)"]
    n10["_retired_content (src/llm_wiki_cli/services/drift_content.py)"]
    n11["_written_texts (src/llm_wiki_cli/services/drift_content.py)"]
    n12["_declared (src/llm_wiki_cli/services/drift_mapping.py)"]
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
    n12 --> n0
    click n0 "../modules/sync_manifest.md"
    click n1 "../modules/described_pages.md"
    click n2 "../modules/described_pages.md"
    click n3 "../modules/described_pages.md"
    click n4 "../modules/described_pages.md"
    click n5 "../modules/described_pages.md"
    click n6 "../modules/drift_content.md"
    click n7 "../modules/drift_content.md"
    click n8 "../modules/drift_content.md"
    click n9 "../modules/drift_content.md"
    click n10 "../modules/drift_content.md"
    click n11 "../modules/drift_content.md"
    click n12 "../modules/drift_mapping.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_manifest](../modules/sync_manifest.md) | 3 | `entity_name`, `occurrence`, `scope`, `source_path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `current_texts` | type_reference | [described_pages](../modules/described_pages.md) | — |
| `declaration` | type_reference | [described_pages](../modules/described_pages.md) | — |
| `generated_page` | type_reference | [described_pages](../modules/described_pages.md) | — |
| `recorded_rows` | type_reference | [described_pages](../modules/described_pages.md) | — |
| `recorded_texts` | type_reference | [described_pages](../modules/described_pages.md) | — |
| `_former_owner` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_recorded_page` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_recorded_texts` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_retired_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_written_texts` | call | [drift_content](../modules/drift_content.md) | 1 |
| `_declared` | call | [drift_mapping](../modules/drift_mapping.md) | 1 |

> References: showing 12 of 94 logical references; 82 omitted by the 12-row generated summary limit.

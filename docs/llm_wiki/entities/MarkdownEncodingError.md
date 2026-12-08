# MarkdownEncodingError

**Location:** `src/llm_wiki_engine/io.py:134`
**Kind:** Class
**Bases:** `UnicodeDecodeError`
**Module:** [io](../modules/io.md)

## Description

A Markdown page whose bytes are neither UTF-8 nor Windows-1252.

It is a :class:`UnicodeDecodeError`, so existing handlers still catch it;
its message names the page and how to repair it.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(page: str \| None, cause: UnicodeDecodeError) -> None` | — | — |
| `__str__` | `() -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MarkdownEncodingError (src/llm_wiki_engine/io.py)"]
    n1["UnicodeDecodeError"]
    n2["_live_page_error (src/llm_wiki_cli/services/sync_runtime.py)"]
    n3["decode_markdown_bytes (src/llm_wiki_engine/io.py)"]
    n4["src/llm_wiki_engine/maintenance_evidence.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/io.md"
    click n2 "../modules/sync_runtime.md"
    click n3 "../modules/io.md"
    click n4 "../modules/maintenance_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [io](../modules/io.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `UnicodeDecodeError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_live_page_error` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `_live_page_error` | type_reference | [sync_runtime](../modules/sync_runtime.md) | — |
| `decode_markdown_bytes` | call | [io](../modules/io.md) | 1 |
| `maintenance_evidence` | import | [maintenance_evidence](../modules/maintenance_evidence.md) | — |

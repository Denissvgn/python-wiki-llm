# _Recorded

**Location:** `src/llm_wiki_cli/services/page_custody.py:535`
**Kind:** Class
**Bases:** —
**Module:** [page_custody](../modules/page_custody.md)

## Description

The definitions and pages that the previous sync left behind.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(manifest: SyncManifest, prior: _Ownership, reserved: Set[str], hashes: Mapping[str, str])` | — | — |
| `_can_return` | `(path: str, owner: ManifestPageSource) -> bool` | — | Whether a declaration with the same coordinate can be the one that is gone. |
| `page` | `(owner: ManifestPageSource) -> str \| None` | — | Return the page that continues with a declaration. |
| `definitions` | `(owners: list[ManifestPageSource]) -> list[_Definition]` | — | — |
| `language` | `(source: str) -> object` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Recorded (src/llm_wiki_cli/services/page_custody.py)"]
    n1["_entity_origins (src/llm_wiki_cli/services/page_custody.py)"]
    n2["_retained_pages (src/llm_wiki_cli/services/page_custody.py)"]
    n3["_same_page_claimant (src/llm_wiki_cli/services/page_custody.py)"]
    n4["trace_page_custody (src/llm_wiki_cli/services/page_custody.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/page_custody.md"
    click n1 "../modules/page_custody.md"
    click n2 "../modules/page_custody.md"
    click n3 "../modules/page_custody.md"
    click n4 "../modules/page_custody.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [page_custody](../modules/page_custody.md) | 5 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_entity_origins` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_retained_pages` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `_same_page_claimant` | type_reference | [page_custody](../modules/page_custody.md) | — |
| `trace_page_custody` | call | [page_custody](../modules/page_custody.md) | 1 |

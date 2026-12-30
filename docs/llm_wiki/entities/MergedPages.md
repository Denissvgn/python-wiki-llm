# MergedPages

**Location:** `src/llm_wiki_cli/services/page_custody.py:78`
**Kind:** Class
**Bases:** —
**Module:** [page_custody](../modules/page_custody.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What a merge has done to the pages since the last sync.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `files` | `Mapping[str, str]` | `field(default_factory=dict)` | — |
| `origins` | `Mapping[ManifestPageSource, ManifestPageSource]` | `field(default_factory=dict)` | — |
| `repeated` | `Mapping[str, ManifestPageSource]` | `field(default_factory=dict)` | — |
| `combined` | `Mapping[str, str]` | `field(default_factory=dict)` | — |
| `acknowledgments` | `tuple[Mapping, ...]` | `field(default=(), repr=False)` | — |
| `texts` | `Mapping[str, tuple[Mapping, ...]]` | `field(default_factory=dict, repr=False)` | — |
| `rows` | `Mapping[str, tuple[WrittenTexts, ...]]` | `field(default_factory=dict, repr=False)` | — |
| `refresh` | `frozenset[str]` | `frozenset()` | — |
| `aside` | `frozenset[str]` | `frozenset()` | — |
| `names` | `Mapping[str, ManifestPageSource \| str]` | `field(default_factory=dict, repr=False)` | — |
| `of_persons` | `frozenset[str]` | `frozenset()` | — |
| `given_way` | `frozenset[str]` | `frozenset()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MergedPages (src/llm_wiki_cli/services/page_custody.py)"]
    n1["_with_merged_pages (src/llm_wiki_cli/services/sync_runtime.py)"]
    n2["_retained_page_repairs (src/llm_wiki_cli/services/sync_transitions.py)"]
    n3["_Records.finish (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n4["with_unrecorded_pages (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/page_custody.md"
    click n1 "../modules/sync_runtime.md"
    click n2 "../modules/sync_transitions.md"
    click n3 "../modules/unrecorded_pages.md"
    click n4 "../modules/unrecorded_pages.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [page_custody](../modules/page_custody.md) | 0 | `acknowledgments`, `aside`, `combined`, `files`, `given_way`, `names`, `of_persons`, `origins`, `refresh`, `repeated`, `rows`, `texts` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_with_merged_pages` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `_retained_page_repairs` | type_reference | [sync_transitions](../modules/sync_transitions.md) | — |
| `_Records.finish` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |
| `with_unrecorded_pages` | call | [unrecorded_pages](../modules/unrecorded_pages.md) | 1 |

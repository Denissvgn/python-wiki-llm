# Layout

**Location:** `src/llm_wiki_cli/services/merged_pages.py:91`
**Kind:** Class
**Bases:** —
**Module:** [merged_pages](../modules/merged_pages.md)

**Decorators:** `@dataclass`

## Description

What a wiki needs so that it has the versions of all sides.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `contents` | `dict[str, bytes]` | `field(default_factory=dict)` | — |
| `origins` | `dict[str, Origin]` | `field(default_factory=dict)` | — |
| `aside` | `set[str]` | `field(default_factory=set)` | — |
| `removed` | `set[str]` | `field(default_factory=set)` | — |
| `leaving` | `frozenset[str]` | `frozenset()` | — |
| `renamed` | `set[str]` | `field(default_factory=set)` | — |
| `of_persons` | `dict[str, tuple[Dropped, ...]]` | `field(default_factory=dict)` | — |
| `given_way` | `set[str]` | `field(default_factory=set)` | — |
| `chosen` | `dict[str, tuple[str, ...]]` | `field(default_factory=dict)` | — |
| `dropped` | `list[Dropped]` | `field(default_factory=list)` | — |
| `kept` | `list[tuple[str, str]]` | `field(default_factory=list)` | — |
| `names` | `dict[str, str]` | `field(default_factory=dict)` | — |
| `source` | `Source \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `keys_of_persons` | `() -> frozenset[str]` | `@property` | — |
| `without_other_pages` | `(paths: Iterable[str], commits: WikiCommits) -> tuple[str, ...]` | — | Return the files that still have the page that the index names, and not one of a person or of another side. |
| `give_way` | `(needed: Set[str]) -> None` | — | Let the pages of persons go that only this sync has brought back, if a class or module needs their names. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Layout (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["_Placement.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["lay_out_pages (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["src/llm_wiki_cli/services/sync_runtime.py"]
    n4["_Search.__init__ (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n5["with_unrecorded_pages (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n6["_lay_out_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n7["_lay_out_ledger (src/llm_wiki_cli/services/wiki_merge.py)"]
    n8["_lay_out_other_files (src/llm_wiki_cli/services/wiki_merge.py)"]
    n9["_name_lost_edits (src/llm_wiki_cli/services/wiki_merge.py)"]
    n10["_name_unreadable_pages (src/llm_wiki_cli/services/wiki_merge.py)"]
    n11["_take_surfaces (src/llm_wiki_cli/services/wiki_merge.py)"]
    n12["lay_out (src/llm_wiki_cli/services/wiki_merge.py)"]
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
    click n0 "../modules/merged_pages.md"
    click n1 "../modules/merged_pages.md"
    click n2 "../modules/merged_pages.md"
    click n3 "../modules/sync_runtime.md"
    click n4 "../modules/unrecorded_pages.md"
    click n5 "../modules/unrecorded_pages.md"
    click n6 "../modules/wiki_merge.md"
    click n7 "../modules/wiki_merge.md"
    click n8 "../modules/wiki_merge.md"
    click n9 "../modules/wiki_merge.md"
    click n10 "../modules/wiki_merge.md"
    click n11 "../modules/wiki_merge.md"
    click n12 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 3 | `aside`, `chosen`, `contents`, `dropped`, `given_way`, `kept`, `leaving`, `names`, `of_persons`, `origins`, `removed`, `renamed` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Placement.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `lay_out_pages` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `sync_runtime` | import | [sync_runtime](../modules/sync_runtime.md) | — |
| `_Search.__init__` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `with_unrecorded_pages` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_lay_out_files` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_lay_out_ledger` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_lay_out_other_files` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_name_lost_edits` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_name_unreadable_pages` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `_take_surfaces` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `lay_out` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.

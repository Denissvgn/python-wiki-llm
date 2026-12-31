# Source

**Location:** `src/llm_wiki_cli/services/merged_pages.py:40`
**Kind:** Class
**Bases:** —
**Module:** [merged_pages](../modules/merged_pages.md)

## Description

The source files in the work tree, and which of them a sync reads.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(root: Path, selection: SourceSelectionPolicy \| None = None)` | — | — |
| `definitions` | `(found: Declaration) -> int` | — | Count how often a file seems to define a class. A sync decides about that later. |
| `has_function` | `(file: str, symbol: str) -> bool` | — | Whether a file certainly defines a function, or the class and the method in ``Class.method``. Most languages have a word for it. |
| `is_selected` | `(found: Declaration) -> bool` | — | — |
| `can_continue` | `(earlier: ManifestPageSource, owner: ManifestPageSource) -> bool` | — | Whether one class or file can be what another one was before. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Source (src/llm_wiki_cli/services/merged_pages.py)"]
    n1["_Placement.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["lay_out_pages (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["page_before (src/llm_wiki_cli/services/merged_pages.py)"]
    n4["Side.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n5["Sides.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n6["Source.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n7["Source.can_continue (src/llm_wiki_cli/services/merged_pages.py)"]
    n8["is_about_another_function (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n9["WorkflowWriters.__init__ (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n10["resolve_conflicts (src/llm_wiki_cli/services/team.py)"]
    n11["ConflictResolver.__init__ (src/llm_wiki_cli/services/wiki_merge.py)"]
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
    click n3 "../modules/merged_pages.md"
    click n4 "../modules/merged_pages.md"
    click n5 "../modules/merged_pages.md"
    click n6 "../modules/merged_pages.md"
    click n7 "../modules/merged_pages.md"
    click n8 "../modules/merged_surfaces.md"
    click n9 "../modules/merged_surfaces.md"
    click n10 "../modules/team.md"
    click n11 "../modules/wiki_merge.md"
    click n12 "../modules/wiki_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merged_pages](../modules/merged_pages.md) | 5 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Placement.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `lay_out_pages` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `page_before` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Side.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Source.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Source.can_continue` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `is_about_another_function` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `WorkflowWriters.__init__` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `resolve_conflicts` | call | [team](../modules/team.md) | 1 |
| `ConflictResolver.__init__` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |
| `lay_out` | call | [wiki_merge](../modules/wiki_merge.md) | 1 |

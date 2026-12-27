# PageTransitionError

**Location:** `src/llm_wiki_engine/sync_ownership.py:10`
**Kind:** Class
**Bases:** `SyncOwnershipError`
**Module:** [sync_ownership](../modules/sync_ownership.md)

## Description

The intended page writes cannot preserve verified ownership.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PageTransitionError (src/llm_wiki_engine/sync_ownership.py)"]
    n1["SyncOwnershipError (src/llm_wiki_engine/sync_ownership.py)"]
    n2["_taken (src/llm_wiki_cli/services/governed_names.py)"]
    n3["identity_moves (src/llm_wiki_cli/services/governed_names.py)"]
    n4["_preserve_cells (src/llm_wiki_cli/services/sync_generated_sections.py)"]
    n5["_source_markdown (src/llm_wiki_cli/services/sync_generated_sections.py)"]
    n6["plan_generated_source_repairs (src/llm_wiki_cli/services/sync_generated_sections.py)"]
    n7["repair_source_sections (src/llm_wiki_cli/services/sync_generated_sections.py)"]
    n8["_current_pages (src/llm_wiki_cli/services/sync_transitions.py)"]
    n9["_existing_pages (src/llm_wiki_cli/services/sync_transitions.py)"]
    n10["_inspected_pages (src/llm_wiki_cli/services/sync_transitions.py)"]
    n11["_Ownership.resolve (src/llm_wiki_cli/services/sync_transitions.py)"]
    n12["_page_path (src/llm_wiki_cli/services/sync_transitions.py)"]
    n0 --> n1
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
    click n0 "../modules/sync_ownership.md"
    click n1 "../modules/sync_ownership.md"
    click n2 "../modules/governed_names.md"
    click n3 "../modules/governed_names.md"
    click n4 "../modules/sync_generated_sections.md"
    click n5 "../modules/sync_generated_sections.md"
    click n6 "../modules/sync_generated_sections.md"
    click n7 "../modules/sync_generated_sections.md"
    click n8 "../modules/sync_transitions.md"
    click n9 "../modules/sync_transitions.md"
    click n10 "../modules/sync_transitions.md"
    click n11 "../modules/sync_transitions.md"
    click n12 "../modules/sync_transitions.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_ownership](../modules/sync_ownership.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `SyncOwnershipError` | [sync_ownership](../modules/sync_ownership.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_taken` | call | [governed_names](../modules/governed_names.md) | 2 |
| `_taken` | type_reference | [governed_names](../modules/governed_names.md) | — |
| `identity_moves` | call | [governed_names](../modules/governed_names.md) | 1 |
| `_preserve_cells` | call | [sync_generated_sections](../modules/sync_generated_sections.md) | 2 |
| `_source_markdown` | call | [sync_generated_sections](../modules/sync_generated_sections.md) | 1 |
| `plan_generated_source_repairs` | call | [sync_generated_sections](../modules/sync_generated_sections.md) | 1 |
| `repair_source_sections` | call | [sync_generated_sections](../modules/sync_generated_sections.md) | 2 |
| `_current_pages` | call | [sync_transitions](../modules/sync_transitions.md) | 3 |
| `_existing_pages` | call | [sync_transitions](../modules/sync_transitions.md) | 2 |
| `_inspected_pages` | call | [sync_transitions](../modules/sync_transitions.md) | 1 |
| `_Ownership.resolve` | call | [sync_transitions](../modules/sync_transitions.md) | 2 |
| `_page_path` | call | [sync_transitions](../modules/sync_transitions.md) | 1 |

> References: showing 12 of 28 logical references; 16 omitted by the 12-row generated summary limit.

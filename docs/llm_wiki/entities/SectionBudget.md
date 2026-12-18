# SectionBudget

**Location:** `src/llm_wiki_cli/services/drift_section_budget.py:15`
**Kind:** Class
**Bases:** —
**Module:** [drift_section_budget](../modules/drift_section_budget.md)

## Description

Reserve work before a partition and carry actual charges into the next.

Memory is a bound on live evidence bytes, independent of Python's heap.
Keep the immutable read set, expanded owners and joined evidence. Reserve
four equal working buffers for physical reads, decoded nodes, expanded
values and delivered rows. A partition releases those buffers at the join.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(root: Path, limits: LookupLimits)` | — | — |
| `check_time` | `() -> bool` | — | — |
| `fork` | `() -> SectionBudget` | — | Reuse only an independently rechecked owner capture. Keep its charges. |
| `_remaining` | `(dimension: str, used: str) -> int` | — | — |
| `begin` | `(*, flat: bool = False) -> tuple[LookupLimits, int]` | — | — |
| `dimension` | `(field: str, allowance: LookupLimits) -> str` | — | — |
| `account` | `(part: Mapping[str, int]) -> None` | — | — |
| `_update_reads` | `() -> None` | — | — |
| `recheck` | `(*, owner: bool = False) -> None` | — | Reserve the entire recheck. Interrupted reads still count. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SectionBudget (src/llm_wiki_cli/services/drift_section_budget.py)"]
    n1["SectionBudget.fork (src/llm_wiki_cli/services/drift_section_budget.py)"]
    n2["_load_owners (src/llm_wiki_cli/services/drift_sections.py)"]
    n3["_SectionRun.__init__ (src/llm_wiki_cli/services/drift_sections.py)"]
    n4["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n5["read_recorded_ownership (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/drift_section_budget.md"
    click n1 "../modules/drift_section_budget.md"
    click n2 "../modules/drift_sections.md"
    click n3 "../modules/drift_sections.md"
    click n4 "../modules/drift_sections.md"
    click n5 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_section_budget](../modules/drift_section_budget.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SectionBudget.fork` | call | [drift_section_budget](../modules/drift_section_budget.md) | 1 |
| `SectionBudget.fork` | type_reference | [drift_section_budget](../modules/drift_section_budget.md) | — |
| `_load_owners` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `_SectionRun.__init__` | type_reference | [drift_sections](../modules/drift_sections.md) | — |
| `discover_sections` | call | [drift_sections](../modules/drift_sections.md) | 2 |
| `read_recorded_ownership` | call | [drift_sections](../modules/drift_sections.md) | 1 |

# LookupLimits

**Location:** `src/llm_wiki_cli/services/drift_lookups.py:119`
**Kind:** Class
**Bases:** —
**Module:** [drift_lookups](../modules/drift_lookups.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Bounds for one capture and, separately, a complete source/section join.

Selectors and result pages never renew. A partition can spend only the
lesser of the capture allowance and the remaining endpoint allowance.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `bytes` | `int` | `_MAX_BYTES` | — |
| `expanded_bytes` | `int` | `_MAX_BYTES` | — |
| `records` | `int` | `_MAX_RECORDS` | — |
| `selectors` | `int` | `_MAX_SELECTORS` | — |
| `pages` | `int` | `_MAX_PAGES` | — |
| `total_records` | `int` | `100000` | — |
| `total_bytes` | `int` | `512 << 20` | — |
| `total_decoded_bytes` | `int` | `512 << 20` | — |
| `total_expanded_bytes` | `int` | `256 << 20` | — |
| `recheck_bytes` | `int` | `128 << 20` | — |
| `recheck_operations` | `int` | `100000` | — |
| `memory_bytes` | `int` | `256 << 20` | — |
| `milliseconds` | `int` | `120000` | — |
| `partitions` | `int` | `128` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LookupLimits (src/llm_wiki_cli/services/drift_lookups.py)"]
    n1["_expected_content (src/llm_wiki_cli/services/drift_content.py)"]
    n2["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n3["verify_generated_content (src/llm_wiki_cli/services/drift_content.py)"]
    n4["_History.__init__ (src/llm_wiki_cli/services/drift_history.py)"]
    n5["prove_history (src/llm_wiki_cli/services/drift_history.py)"]
    n6["_Capture.__init__ (src/llm_wiki_cli/services/drift_lookups.py)"]
    n7["capture_impact_lookup (src/llm_wiki_cli/services/drift_lookups.py)"]
    n8["collect_drift_lookups (src/llm_wiki_cli/services/drift_lookups.py)"]
    n9["exhaust_lookup_pages (src/llm_wiki_cli/services/drift_lookups.py)"]
    n10["map_affected_sections (src/llm_wiki_cli/services/drift_mapping.py)"]
    n11["SectionBudget.__init__ (src/llm_wiki_cli/services/drift_section_budget.py)"]
    n12["SectionBudget.begin (src/llm_wiki_cli/services/drift_section_budget.py)"]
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
    click n0 "../modules/drift_lookups.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_content.md"
    click n3 "../modules/drift_content.md"
    click n4 "../modules/drift_history.md"
    click n5 "../modules/drift_history.md"
    click n6 "../modules/drift_lookups.md"
    click n7 "../modules/drift_lookups.md"
    click n8 "../modules/drift_lookups.md"
    click n9 "../modules/drift_lookups.md"
    click n10 "../modules/drift_mapping.md"
    click n11 "../modules/drift_section_budget.md"
    click n12 "../modules/drift_section_budget.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_lookups](../modules/drift_lookups.md) | 1 | `bytes`, `expanded_bytes`, `memory_bytes`, `milliseconds`, `pages`, `partitions`, `recheck_bytes`, `recheck_operations`, `records`, `selectors`, `total_bytes`, `total_decoded_bytes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_expected_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_inspect_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `verify_generated_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `_History.__init__` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `prove_history` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `_Capture.__init__` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `capture_impact_lookup` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `collect_drift_lookups` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `exhaust_lookup_pages` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `map_affected_sections` | type_reference | [drift_mapping](../modules/drift_mapping.md) | — |
| `SectionBudget.__init__` | type_reference | [drift_section_budget](../modules/drift_section_budget.md) | — |
| `SectionBudget.begin` | type_reference | [drift_section_budget](../modules/drift_section_budget.md) | — |

> References: showing 12 of 24 logical references; 12 omitted by the 12-row generated summary limit.

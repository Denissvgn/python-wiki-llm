# FlowInspectionProfile

**Location:** `src/llm_wiki_cli/services/flow_inspection.py:40`
**Kind:** Class
**Bases:** —
**Module:** [flow_inspection](../modules/flow_inspection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Trusted inspection settings. No overrides are read from project files.

Depth and fan-out apply to each expanded owner. Page bytes bound the compact
UTF-8 steps array. Job bytes count each delivered compact step once. Work
counts root lookups, distinct owner visits per walk and edge occurrences.
The index has its own admission bounds. Active time excludes caller delays.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `schema_version` | `str` | `_PROFILE` | — |
| `max_hops` | `int` | `12` | — |
| `page_rows` | `int` | `48` | — |
| `page_bytes` | `int` | `32 * 1024` | — |
| `max_fanout` | `int` | `4096` | — |
| `max_nodes` | `int` | `_MAX_DECLARATIONS` | — |
| `max_edges` | `int` | `_MAX_EDGES` | — |
| `max_work` | `int` | `1000000` | — |
| `max_bytes` | `int` | `64 << 20` | — |
| `max_index_bytes` | `int` | `128 << 20` | — |
| `max_milliseconds` | `int` | `30000` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FlowInspectionProfile (src/llm_wiki_cli/services/flow_inspection.py)"]
    n1["src/llm_wiki_cli/services/documentation_queries.py"]
    n2["FlowInspectionJob.__init__ (src/llm_wiki_cli/services/flow_inspection.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/flow_inspection.md"
    click n1 "../modules/documentation_queries.md"
    click n2 "../modules/flow_inspection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [flow_inspection](../modules/flow_inspection.md) | 1 | `max_bytes`, `max_edges`, `max_fanout`, `max_hops`, `max_index_bytes`, `max_milliseconds`, `max_nodes`, `max_work`, `page_bytes`, `page_rows`, `schema_version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `documentation_queries` | import | [documentation_queries](../modules/documentation_queries.md) | — |
| `FlowInspectionJob.__init__` | type_reference | [flow_inspection](../modules/flow_inspection.md) | — |

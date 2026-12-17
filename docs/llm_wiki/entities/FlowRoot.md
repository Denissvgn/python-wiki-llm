# FlowRoot

**Location:** `src/llm_wiki_cli/services/drift_reachability.py:60`
**Kind:** Class
**Bases:** —
**Module:** [drift_reachability](../modules/drift_reachability.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `FlowRoot` in `src/llm_wiki_cli/services/drift_reachability.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `owner` | `Owner \| None` | *required* | — |
| `category` | `str` | *required* | — |
| `entry_id` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FlowRoot (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1["src/llm_wiki_cli/services/drift_dependents.py"]
    n2["_entry_roster (src/llm_wiki_cli/services/drift_reachability.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_reachability.md"
    click n1 "../modules/drift_dependents.md"
    click n2 "../modules/drift_reachability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_reachability](../modules/drift_reachability.md) | 0 | `category`, `entry_id`, `owner` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_dependents` | import | [drift_dependents](../modules/drift_dependents.md) | — |
| `_entry_roster` | call | [drift_reachability](../modules/drift_reachability.md) | 1 |
| `_entry_roster` | type_reference | [drift_reachability](../modules/drift_reachability.md) | — |

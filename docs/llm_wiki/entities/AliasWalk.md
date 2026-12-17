# _AliasWalk

**Location:** `src/llm_wiki_cli/services/drift_dispatch.py:392`
**Kind:** Class
**Bases:** —
**Module:** [drift_dispatch](../modules/drift_dispatch.md)

**Decorators:** `@dataclass`

## Description

One bounded search across selected imports, re-exports and local aliases.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `origins` | `dict` | *required* | — |
| `remaining` | `int` | `100000` | — |
| `consumers` | `dict[Owner, set[Owner]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `indirect` | `dict[str, set[Owner]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `arguments` | `dict[Owner, set[Owner]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `returns` | `dict[Owner, set[str]]` | `field(default_factory=lambda: defaultdict(set))` | — |
| `direct` | `dict` | `field(init=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `()` | — | — |
| `charge` | `(cost)` | — | — |
| `references` | `(path, reference)` | — | — |
| `receiver_complete` | `(path, receiver, qualified)` | — | Every alternative must end at a selected module or class. |
| `forwarded_values` | `(writers, imports)` | — | Join only values on the reverse call occurrences of a possible writer. |
| `supplied_targets` | `(values, imports, qualified)` | — | Follow values through re-exports and returns, never executing a getter. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_AliasWalk (src/llm_wiki_cli/services/drift_dispatch.py)"]
    n1["build_dispatch (src/llm_wiki_cli/services/drift_dispatch.py)"]
    n1 --> n0
    click n0 "../modules/drift_dispatch.md"
    click n1 "../modules/drift_dispatch.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_dispatch](../modules/drift_dispatch.md) | 6 | `arguments`, `consumers`, `direct`, `indirect`, `origins`, `remaining`, `returns` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_dispatch` | call | [drift_dispatch](../modules/drift_dispatch.md) | 1 |

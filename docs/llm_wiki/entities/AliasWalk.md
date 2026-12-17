# _AliasWalk

**Location:** `src/llm_wiki_cli/services/drift_dispatch.py:386`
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
| `exposed` | `dict[str, set[str]]` | `field(default_factory=dict)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `charge` | `(cost)` | — | — |
| `references` | `(path, reference)` | — | — |
| `receiver_complete` | `(path, receiver, qualified)` | — | Every alternative must end at a selected module or class. |
| `forwarding_paths` | `(writers, imports)` | — | Walk reverse call occurrences once, independent of display depth. |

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
| [drift_dispatch](../modules/drift_dispatch.md) | 4 | `consumers`, `exposed`, `indirect`, `origins`, `remaining` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_dispatch` | call | [drift_dispatch](../modules/drift_dispatch.md) | 1 |

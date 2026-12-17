# _Construction

**Location:** `src/llm_wiki_cli/services/drift_callables.py:1643`
**Kind:** Class
**Bases:** —
**Module:** [drift_callables](../modules/drift_callables.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Construction` in `src/llm_wiki_cli/services/drift_callables.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `proof` | `CallableProof` | *required* | — |
| `fields` | `dict[str, _Field]` | *required* | — |
| `post` | `tuple[Owner, ...]` | *required* | — |
| `members` | `set[str]` | *required* | — |
| `receiver_members` | `set[str]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Construction (src/llm_wiki_cli/services/drift_callables.py)"]
    n1["_base (src/llm_wiki_cli/services/drift_callables.py)"]
    n2["_construct (src/llm_wiki_cli/services/drift_callables.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_callables.md"
    click n1 "../modules/drift_callables.md"
    click n2 "../modules/drift_callables.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_callables](../modules/drift_callables.md) | 0 | `fields`, `members`, `post`, `proof`, `receiver_members` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_base` | call | [drift_callables](../modules/drift_callables.md) | 1 |
| `_construct` | call | [drift_callables](../modules/drift_callables.md) | 1 |

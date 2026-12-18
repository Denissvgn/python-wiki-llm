# EffectKind

**Location:** `src/llm_wiki_cli/services/drift_effects.py:54`
**Kind:** Class
**Bases:** —
**Module:** [drift_effects](../modules/drift_effects.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `EffectKind` in `src/llm_wiki_cli/services/drift_effects.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `observed` | `int` | *required* | — |
| `digest` | `str` | *required* | — |
| `_binding` | `str` | *required* | — |
| `_values` | `tuple[bytes, ...]` | `field(repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `emitted` | `() -> int` | `@property` | — |
| `omitted` | `() -> int` | `@property` | — |
| `_cursor` | `(offset: int) -> str` | — | — |
| `page` | `(cursor: str \| None = None, *, limit: int = 8) -> EffectPage` | — | Continue over the captured prefix. A last page cannot close a capture gap. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["EffectKind (src/llm_wiki_cli/services/drift_effects.py)"]
    n1["_verify (src/llm_wiki_cli/services/drift_effects.py)"]
    n1 --> n0
    click n0 "../modules/drift_effects.md"
    click n1 "../modules/drift_effects.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_effects](../modules/drift_effects.md) | 4 | `_binding`, `_values`, `digest`, `observed` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_verify` | call | [drift_effects](../modules/drift_effects.md) | 1 |

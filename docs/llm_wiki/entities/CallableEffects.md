# CallableEffects

**Location:** `src/llm_wiki_cli/services/drift_effects.py:88`
**Kind:** Class
**Bases:** —
**Module:** [drift_effects](../modules/drift_effects.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `CallableEffects` in `src/llm_wiki_cli/services/drift_effects.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `line` | `int` | *required* | — |
| `digest` | `str` | *required* | — |
| `kinds` | `Mapping[str, EffectKind]` | *required* | — |
| `reason` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `complete` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CallableEffects (src/llm_wiki_cli/services/drift_effects.py)"]
    n1["_verify (src/llm_wiki_cli/services/drift_effects.py)"]
    n2["EffectEvidence.get (src/llm_wiki_cli/services/drift_effects.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_effects.md"
    click n1 "../modules/drift_effects.md"
    click n2 "../modules/drift_effects.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_effects](../modules/drift_effects.md) | 1 | `digest`, `kinds`, `line`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_verify` | call | [drift_effects](../modules/drift_effects.md) | 1 |
| `EffectEvidence.get` | type_reference | [drift_effects](../modules/drift_effects.md) | — |

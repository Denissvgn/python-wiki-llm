# EffectLimits

**Location:** `src/llm_wiki_cli/services/drift_effects.py:32`
**Kind:** Class
**Bases:** —
**Module:** [drift_effects](../modules/drift_effects.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Endpoint-wide ceilings for source reads and retained observations.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `declarations` | `int` | `100000` | — |
| `records` | `int` | `250000` | — |
| `bytes` | `int` | `64 * 1024 * 1024` | — |
| `source_bytes` | `int` | `128 * 1024 * 1024` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["EffectLimits (src/llm_wiki_cli/services/drift_effects.py)"]
    n1["build_effect_evidence (src/llm_wiki_cli/services/drift_effects.py)"]
    n1 --> n0
    click n0 "../modules/drift_effects.md"
    click n1 "../modules/drift_effects.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_effects](../modules/drift_effects.md) | 1 | `bytes`, `declarations`, `records`, `source_bytes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_effect_evidence` | type_reference | [drift_effects](../modules/drift_effects.md) | — |

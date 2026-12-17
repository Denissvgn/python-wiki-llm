# _Budget

**Location:** `src/llm_wiki_cli/services/drift_effects.py:116`
**Kind:** Class
**Bases:** —
**Module:** [drift_effects](../modules/drift_effects.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Budget` in `src/llm_wiki_cli/services/drift_effects.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `limits` | `EffectLimits` | *required* | — |
| `declarations` | `int` | `0` | — |
| `records` | `int` | `0` | — |
| `bytes` | `int` | `0` | — |
| `source_bytes` | `int` | `0` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `admit` | `(row: bytes) -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Budget (src/llm_wiki_cli/services/drift_effects.py)"]
    n1["_collect (src/llm_wiki_cli/services/drift_effects.py)"]
    n2["build_effect_evidence (src/llm_wiki_cli/services/drift_effects.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_effects.md"
    click n1 "../modules/drift_effects.md"
    click n2 "../modules/drift_effects.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_effects](../modules/drift_effects.md) | 1 | `bytes`, `declarations`, `limits`, `records`, `source_bytes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_collect` | type_reference | [drift_effects](../modules/drift_effects.md) | — |
| `build_effect_evidence` | call | [drift_effects](../modules/drift_effects.md) | 1 |

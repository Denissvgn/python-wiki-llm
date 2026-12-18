# EffectEvidence

**Location:** `src/llm_wiki_cli/services/drift_effects.py:100`
**Kind:** Class
**Bases:** —
**Module:** [drift_effects](../modules/drift_effects.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `EffectEvidence` in `src/llm_wiki_cli/services/drift_effects.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `binding` | `str` | *required* | — |
| `declarations` | `Mapping[Owner, Mapping[int, CallableEffects]]` | *required* | — |
| `ambiguous` | `frozenset[Owner]` | *required* | — |
| `issues` | `Mapping[str, str]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `get` | `(owner: Owner, *, line: int \| None = None) -> CallableEffects \| None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["EffectEvidence (src/llm_wiki_cli/services/drift_effects.py)"]
    n1["build_effect_evidence (src/llm_wiki_cli/services/drift_effects.py)"]
    n1 --> n0
    click n0 "../modules/drift_effects.md"
    click n1 "../modules/drift_effects.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_effects](../modules/drift_effects.md) | 1 | `ambiguous`, `binding`, `declarations`, `issues` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_effect_evidence` | call | [drift_effects](../modules/drift_effects.md) | 1 |
| `build_effect_evidence` | type_reference | [drift_effects](../modules/drift_effects.md) | — |

# HistoricalProof

**Location:** `src/llm_wiki_cli/services/drift_history.py:52`
**Kind:** Class
**Bases:** —
**Module:** [drift_history](../modules/drift_history.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `HistoricalProof` in `src/llm_wiki_cli/services/drift_history.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `moves` | `Mapping[str, str]` | *required* | — |
| `bindings` | `Mapping[str, _Binding]` | *required* | — |
| `limitations` | `tuple[str, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["HistoricalProof (src/llm_wiki_cli/services/drift_history.py)"]
    n1["prove_history (src/llm_wiki_cli/services/drift_history.py)"]
    n2["src/llm_wiki_cli/services/drift_mapping.py"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_history.md"
    click n1 "../modules/drift_history.md"
    click n2 "../modules/drift_mapping.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_history](../modules/drift_history.md) | 0 | `bindings`, `limitations`, `moves` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `prove_history` | call | [drift_history](../modules/drift_history.md) | 4 |
| `prove_history` | type_reference | [drift_history](../modules/drift_history.md) | — |
| `drift_mapping` | import | [drift_mapping](../modules/drift_mapping.md) | — |

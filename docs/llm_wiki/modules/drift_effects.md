# drift_effects Module

**Path:** `src/llm_wiki_cli/services/drift_effects.py`

## Description

Private, source-bound Python effect evidence for drift traversal.

Use once per endpoint inside open_drift_snapshots. The legacy inventory stores
display prefixes only. Repeat the same static extraction from committed bytes,
checking each prefix and total before accepting any additional observations.

## Imports

| Source | Symbols |
|--------|---------|
| `..extractors` | `python_extractor` |
| `.data_flow` | `_iter_callables` |
| `.drift_snapshots` | `DriftEndpoint` |
| `.python_observations` | `DATA_EFFECT_OBSERVATIONS_SCHEMA` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `collections` | `defaultdict` |
| `collections.abc` | `Mapping` |
| `dataclasses` | `asdict`, `dataclass`, `field` |
| `json` | `json` |
| `llm_wiki_engine.canonical_json` | `compact_bytes`, `sha256_digest` |
| `types` | `MappingProxyType` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/extractors/python_extractor.py"]
    n1["src/llm_wiki_cli/services/data_flow.py"]
    n2["src/llm_wiki_cli/services/drift_effects.py"]
    n3["src/llm_wiki_cli/services/drift_snapshots.py"]
    n4["src/llm_wiki_cli/services/drift_traversal.py"]
    n5["src/llm_wiki_cli/services/python_observations.py"]
    n6["src/llm_wiki_engine/canonical_json.py"]
    n0 --> n5
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n5
    n2 --> n6
    n3 --> n6
    n4 --> n2
    n4 --> n3
    n4 --> n6
    n5 --> n1
    click n0 "../modules/python_extractor.md"
    click n1 "../modules/data_flow.md"
    click n2 "../modules/drift_effects.md"
    click n3 "../modules/drift_snapshots.md"
    click n4 "../modules/drift_traversal.md"
    click n5 "../modules/python_observations.md"
    click n6 "../modules/canonical_json.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_traversal](../modules/drift_traversal.md) |
| Outbound | [python_extractor](../modules/python_extractor.md) |
| Outbound | [data_flow](../modules/data_flow.md) |
| Outbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Outbound | [python_observations](../modules/python_observations.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [EffectLimits](../entities/EffectLimits.md) | 32 | — | Endpoint-wide ceilings for source reads and retained observations. |
| [EffectPage](../entities/EffectPage.md) | 48 | — | — |
| [EffectKind](../entities/EffectKind.md) | 54 | — | — |
| [CallableEffects](../entities/CallableEffects.md) | 88 | — | — |
| [EffectEvidence](../entities/EffectEvidence.md) | 100 | — | — |
| [_Budget](../entities/Budget.md) | 116 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_collect` | `(path: str, data: dict, source: str, budget: _Budget)` | — | Repeat the declaration walk, including methods and proven lexical helpers. |
| `_declarations` | `(path: str, module: dict) -> dict[str, list[dict]]` | — | — |
| `_verify` | `(path, captured, collected, totals, binding, ambiguous)` | — | Admit only matching declaration identities, bounded values and collector totals. |
| `build_effect_evidence` | `(endpoint: DriftEndpoint, inventory: dict, *, profile: str \| None = None, helpers: Mapping[str, str] \| None = None, limits: EffectLimits = EffectLimits()) -> EffectEvidence` | — | Bind all continuations to this endpoint, analysis and collection profile. |

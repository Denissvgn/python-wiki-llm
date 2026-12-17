# drift_traversal Module

**Path:** `src/llm_wiki_cli/services/drift_traversal.py`

## Description

Private, bounded verification of captured call occurrences and Python effects.

The existing generated trace selects one scope. A separate breadth-first walk
expands each reachable declaration once, retaining every call site. Both scopes
count a declaration's effects once, even in a cycle or at repeated call sites.
No runtime execution or effect coverage of unresolved leaves is implied.

## Imports

| Source | Symbols |
|--------|---------|
| `.drift_callables` | `build_callable_owners` |
| `.drift_dispatch` | `build_dispatch` |
| `.drift_effects` | `build_effect_evidence` |
| `.drift_owners` | `_generator_inventory` |
| `.drift_reachability` | `_declarations` |
| `.drift_snapshots` | `DriftEndpoint` |
| `.extraction_service` | `resolve_call_edges` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict`, `deque` |
| `dataclasses` | `asdict`, `dataclass`, `field` |
| `hashlib` | `hashlib` |
| `llm_wiki_engine.canonical_json` | `CHUNK_BYTES`, `canonical_chunks`, `compact_bytes`, `sha256_digest` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_callables.py"]
    n1["src/llm_wiki_cli/services/drift_content.py"]
    n2["src/llm_wiki_cli/services/drift_dispatch.py"]
    n3["src/llm_wiki_cli/services/drift_effects.py"]
    n4["src/llm_wiki_cli/services/drift_owners.py"]
    n5["src/llm_wiki_cli/services/drift_reachability.py"]
    n6["src/llm_wiki_cli/services/drift_snapshots.py"]
    n7["src/llm_wiki_cli/services/drift_traversal.py"]
    n8["src/llm_wiki_cli/services/drift_view_projection.py"]
    n9["src/llm_wiki_cli/services/extraction_service.py"]
    n10["src/llm_wiki_engine/canonical_json.py"]
    n0 --> n6
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n2 --> n5
    n2 --> n6
    n2 --> n9
    n3 --> n6
    n3 --> n10
    n4 --> n6
    n4 --> n9
    n4 --> n10
    n5 --> n0
    n5 --> n2
    n5 --> n6
    n5 --> n9
    n5 --> n10
    n6 --> n9
    n6 --> n10
    n7 --> n0
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n7 --> n9
    n7 --> n10
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n7
    n8 --> n9
    click n0 "../modules/drift_callables.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_dispatch.md"
    click n3 "../modules/drift_effects.md"
    click n4 "../modules/drift_owners.md"
    click n5 "../modules/drift_reachability.md"
    click n6 "../modules/drift_snapshots.md"
    click n7 "../modules/drift_traversal.md"
    click n8 "../modules/drift_view_projection.md"
    click n9 "../modules/extraction_service.md"
    click n10 "../modules/canonical_json.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_content](../modules/drift_content.md) |
| Inbound | [drift_view_projection](../modules/drift_view_projection.md) |
| Outbound | [drift_callables](../modules/drift_callables.md) |
| Outbound | [drift_dispatch](../modules/drift_dispatch.md) |
| Outbound | [drift_effects](../modules/drift_effects.md) |
| Outbound | [drift_owners](../modules/drift_owners.md) |
| Outbound | [drift_reachability](../modules/drift_reachability.md) |
| Outbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Outbound | [extraction_service](../modules/extraction_service.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TraversalBudgetError](../entities/TraversalBudgetError.md) | 30 | `ValueError` | The endpoint graph cannot fit a required traversal admission dimension. |
| [TraversalLimits](../entities/TraversalLimits.md) | 35 | — | Fixed upper bounds per index, per continuation and across all roots. |
| [EffectCoverage](../entities/EffectCoverage.md) | 52 | — | — |
| [TraversalCoverage](../entities/TraversalCoverage.md) | 62 | — | — |
| [FlowVerification](../entities/FlowVerification.md) | 73 | — | — |
| [_Effect](../entities/Effect.md) | 82 | — | — |
| [_Totals](../entities/Totals.md) | 91 | — | — |
| [_Site](../entities/Site.md) | 113 | — | — |
| [_Graph](../entities/drift_traversal_Graph.md) | 120 | — | — |
| [_GraphBudget](../entities/GraphBudget.md) | 138 | — | Admit canonical JSON lines before retaining graph records or their digests. |
| [_Walk](../entities/Walk.md) | 326 | — | — |
| [FlowVerifier](../entities/FlowVerifier.md) | 342 | — | One indexed endpoint. A continuation resumes only the active root walk. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_owner` | `(record: dict) -> Owner` | — | — |
| `_accepted_graph` | `(endpoint: DriftEndpoint, inventory: dict, edges: list[dict], limits: TraversalLimits, budget: _GraphBudget)` | — | Only generator-approved empty files may be omitted from the display. |
| `_index` | `(endpoint: DriftEndpoint, inventory: dict, edges: list[dict], limits: TraversalLimits, uncertain_providers: frozenset[Owner]) -> _Graph` | — | — |
| `build_flow_verifier` | `(endpoint: DriftEndpoint, inventory: dict, edges: list[dict], *, limits: TraversalLimits = TraversalLimits(), uncertain_providers: frozenset[Owner] = frozenset()) -> FlowVerifier` | — | Capture once per bound snapshot. Never consult a generated display or a disk cache. |

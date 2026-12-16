# drift_reachability Module

**Path:** `src/llm_wiki_cli/services/drift_reachability.py`

## Description

Find candidate flow projections in two captured static call graphs.

Use inside open_drift_snapshots. A root is a candidate for inspection, never
a claim of runtime execution or a finding about the contents of a page.

## Imports

| Source | Symbols |
|--------|---------|
| `.drift_evidence` | `Collector`, `discovery_evidence` |
| `.drift_facts` | `RuleFacts` |
| `.drift_snapshots` | `DriftSnapshots`, `DriftSource` |
| `.entrypoints` | `CATEGORY_PROCESS`, `entry_points_from_detailed_observations`, `get_detailed_entry_points` |
| `.extraction_service` | `_caller_components`, `resolve_call_observations` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `dataclasses` | `dataclass`, `field` |
| `llm_wiki_engine.canonical_json` | `compact_bytes`, `sha256_digest` |
| `tomllib` | `tomllib` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/drift_dependents.py"]
    n1["src/llm_wiki_cli/services/drift_evidence.py"]
    n2["src/llm_wiki_cli/services/drift_facts.py"]
    n3["src/llm_wiki_cli/services/drift_mapping.py"]
    n4["src/llm_wiki_cli/services/drift_reachability.py"]
    n5["src/llm_wiki_cli/services/drift_snapshots.py"]
    n6["src/llm_wiki_cli/services/entrypoints.py"]
    n7["src/llm_wiki_cli/services/extraction_service.py"]
    n8["src/llm_wiki_engine/canonical_json.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n4
    n0 --> n5
    n1 --> n6
    n1 --> n8
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n5 --> n7
    n5 --> n8
    n7 --> n6
    click n0 "../modules/drift_dependents.md"
    click n1 "../modules/drift_evidence.md"
    click n2 "../modules/drift_facts.md"
    click n3 "../modules/drift_mapping.md"
    click n4 "../modules/drift_reachability.md"
    click n5 "../modules/drift_snapshots.md"
    click n6 "../modules/entrypoints.md"
    click n7 "../modules/extraction_service.md"
    click n8 "../modules/canonical_json.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [drift_dependents](../modules/drift_dependents.md) |
| Inbound | [drift_mapping](../modules/drift_mapping.md) |
| Outbound | [drift_evidence](../modules/drift_evidence.md) |
| Outbound | [drift_facts](../modules/drift_facts.md) |
| Outbound | [drift_snapshots](../modules/drift_snapshots.md) |
| Outbound | [entrypoints](../modules/entrypoints.md) |
| Outbound | [extraction_service](../modules/extraction_service.md) |
| Outbound | [canonical_json](../modules/canonical_json.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GraphLimits](../entities/GraphLimits.md) | 29 | — | Admission caps per endpoint, counting declarations and call occurrences. |
| [CallSite](../entities/CallSite.md) | 42 | — | Preserve even identical observations as separate occurrences. |
| [FlowRoot](../entities/FlowRoot.md) | 55 | — | — |
| [EndpointImpact](../entities/EndpointImpact.md) | 62 | — | Inspect both sides of moves separately. Never join on bare names or slugs. |
| [FlowImpact](../entities/FlowImpact.md) | 80 | — | — |
| [_Graph](../entities/drift_reachability_Graph.md) | 87 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_declarations` | `(inventory: dict)` | — | — |
| `_sites` | `(graph: _Graph, observations: list[dict]) -> tuple[CallSite, ...]` | — | — |
| `_scripts` | `(source: DriftSource, request: Collector, rule: str) -> tuple[list[dict], dict]` | — | Read only the selected root marker. The legacy script reader is best effort. |
| `_capture` | `(source: DriftSource, scope: str, rule: str, limits: GraphLimits, collectors: list[Collector], coverage: list[dict]) -> _Graph` | — | — |
| `_walk` | `(reverse: dict[Owner, set[Owner]], seeds: set[Owner]) -> frozenset[Owner]` | — | — |
| `_impact` | `(graph: _Graph, peer: _Graph) -> EndpointImpact` | — | — |
| `discover_flow_impact` | `(snapshots: DriftSnapshots, *, rule: str, limits: GraphLimits = GraphLimits()) -> FlowImpact` | — | Find callers at any static distance using each accepted graph independently. |

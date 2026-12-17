# drift_dependents Module

**Path:** `src/llm_wiki_cli/services/drift_dependents.py`

## Description

Section candidates from the two accepted source graphs, before rendering.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `drift_reachability` |
| `.change_selection` | `_safe_diff_path` |
| `.drift_dependencies` | `_lexical_imports`, `_MAX_INPUT_BYTES` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `RuleFacts` |
| `.drift_reachability` | `FlowRoot`, `GraphLimits` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSnapshots`, `DriftSource` |
| `.imports` | `build_module_path_resolver` |
| `.python_stdlib` | `python_stdlib_module_names` |
| `.relationships` | `_build_class_index`, `_resolved_bases` |
| `__future__` | `annotations` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `Iterable`, `Mapping` |
| `dataclasses` | `dataclass` |
| `llm_wiki_engine.knowledge_storage` | `KnowledgeStorageError`, `digest` |
| `llm_wiki_engine.knowledge_storage_io` | `read_guarded` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_dependents.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_dependents.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (2) |
| Outbound | `src` (11) |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [EndpointDependents](../entities/EndpointDependents.md) | 31 | — | — |
| [Dependents](../entities/Dependents.md) | 39 | — | Keep what will be inspected apart from the graphs that can narrow it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_python_gap` | `(source: DriftSource, path: str, data: dict) -> str \| None` | — | Verify static capture against the same committed bytes as the boundary rule. |
| `_links` | `(source: DriftSource, request: Collector, rule: str, limit: int, *, missing: set[_Missing] \| None = None) -> tuple[set[_Edge], dict]` | — | Retain possible providers as candidates without certifying ambiguous bindings. |
| `_lost_imports` | `(graph: reach._Graph, peer: reach._Graph, missing: set[_Missing]) -> bool` | — | Localize a lost static provider only if every unknown has a witness. |
| `_closure` | `(reverse: dict[str, set[str]], seeds: set[str]) -> frozenset[str]` | — | — |
| `_inheritance` | `(inventory: dict, request: Collector, rule: str, limit: int) -> tuple[set[_Inheritance], dict]` | — | Resolve the generator's structure rows before its per-entity display limit. |
| `_endpoint` | `(graph: reach._Graph, impact: reach.EndpointImpact, edges: set[_Edge], seeds: set[str], extra: set[str], inbound: set[str], full: bool) -> EndpointDependents` | — | — |
| `_scope_evidence` | `(sides: Iterable[tuple[str, reach._Graph, EndpointDependents]], limitations: Iterable[str]) -> RuleFacts` | — | Commit to the enumerated entries and the sources selected from each endpoint. |
| `discover_dependents` | `(snapshots: DriftSnapshots, *, seeds: Iterable[str] = (), rule: str = 'section-dependents', limits: GraphLimits = GraphLimits()) -> Dependents` | — | Map source-relative owner paths plus content changes inside open_drift_snapshots. |

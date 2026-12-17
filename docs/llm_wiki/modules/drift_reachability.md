# drift_reachability Module

**Path:** `src/llm_wiki_cli/services/drift_reachability.py`

## Description

Find candidate flow projections in two captured static call graphs.

Use inside open_drift_snapshots. A root is a candidate for inspection, never
a claim of runtime execution or a finding about the contents of a page.

## Imports

| Source | Symbols |
|--------|---------|
| `..extractors.python_bindings` | `_definition_expressions`, `_scope_names` |
| `.drift_evidence` | `Collector`, `discovery_evidence` |
| `.drift_facts` | `RuleFacts` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSnapshots`, `DriftSource` |
| `.entrypoints` | `CATEGORY_PROCESS`, `entry_points_from_detailed_observations`, `get_detailed_entry_points` |
| `.extraction_service` | `_caller_components`, `resolve_call_observations` |
| `.imports` | `build_module_path_resolver` |
| `.python_calls` | `PythonCallContext`, `resolve_python_call_decision` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `collections` | `Counter`, `defaultdict` |
| `dataclasses` | `dataclass`, `field`, `replace` |
| `llm_wiki_engine.canonical_json` | `compact_bytes`, `sha256_digest` |
| `llm_wiki_engine.knowledge_storage_io` | `read_guarded` |
| `pathlib` | `PurePosixPath` |
| `tomllib` | `tomllib` |
| `typing` | `TypeVar` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_reachability.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_reachability.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (5) |
| Outbound | `src` (10) |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GraphLimits](../entities/GraphLimits.md) | 37 | — | Admission caps per endpoint, counting declarations and call occurrences. |
| [CallSite](../entities/CallSite.md) | 50 | — | Preserve even identical observations as separate occurrences. |
| [FlowRoot](../entities/FlowRoot.md) | 64 | — | — |
| [EndpointImpact](../entities/EndpointImpact.md) | 71 | — | Inspect both sides of moves separately. Never join on bare names or slugs. |
| [FlowImpact](../entities/FlowImpact.md) | 89 | — | — |
| [_Graph](../entities/drift_reachability_Graph.md) | 96 | — | — |
| [_Names](../entities/Names.md) | 160 | — | Spellings in Python source, by owner. An empty symbol stands for module code. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_declarations` | `(inventory: dict)` | — | — |
| `_classes` | `(inventory: dict) -> set[Owner]` | — | A call to a class does not show what its bases, decorators and metaclass run. |
| `_sites` | `(graph: _Graph, observations: list[dict]) -> tuple[CallSite, ...]` | — | — |
| `_spelled` | `(node: ast.AST \| None) -> str` | — | — |
| `_collect_names` | `(tree: ast.Module, path: str, owners: dict[int, Owner], names: _Names) -> None` | — | Attribute every spelling to its recorded callable, or to the closest one around it. |
| `_reflect` | `(names: _Names, aliases: dict[str, set[str]]) -> None` | — | Add what builtins reach by name, whatever the source calls those builtins. |
| `_rebinding_names` | `(symbol: str) -> set[str]` | — | Names whose assignment could replace a declaration. An instance can only replace a method. |
| `unverified_owners` | `(source: DriftSource) -> frozenset[Owner]` | — | Find Python callables whose captured calls may not show what runs. |
| `_scripts` | `(source: DriftSource, request: Collector, rule: str) -> tuple[list[dict], dict]` | — | Read only the selected root marker. The legacy script reader is best effort. |
| `_entry_roster` | `(source: DriftSource, scope: str, rule: str) -> tuple[tuple[FlowRoot, ...], tuple[tuple[Collector, dict], ...]]` | — | Enumerate entries from declarations alone, whatever the call graph costs. |
| `_capture` | `(endpoint: DriftEndpoint, scope: str, rule: str, limits: GraphLimits, collectors: list[Collector], coverage: list[dict]) -> _Graph` | — | — |
| `_lost_python_imports` | `(graph: _Graph, peer: _Graph, sites: set[CallSite])` | — | Resolve the current occurrence's captured import against the opposite inventory. |
| `_check_providers` | `(base: _Graph, head: _Graph, coverage: list[dict]) -> None` | — | A missing selected module can look like an external package to one resolver. |
| `_walk` | `(edges: dict[_Node, set[_Node]], seeds: set[_Node]) -> frozenset[_Node]` | — | — |
| `_impact` | `(graph: _Graph, peer: _Graph) -> EndpointImpact` | — | — |
| `discover_flow_impact` | `(snapshots: DriftSnapshots, *, rule: str, limits: GraphLimits = GraphLimits()) -> FlowImpact` | — | Find callers at any static distance using each accepted graph independently. |

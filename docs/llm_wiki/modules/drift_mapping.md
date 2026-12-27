# drift_mapping Module

**Path:** `src/llm_wiki_cli/services/drift_mapping.py`

## Description

Join committed source facts to candidate wiki sections, without deciding drift.

Use only inside open_drift_snapshots. A source-derived destination is independent
of a claim in a committed wiki. Even an exact locator match says nothing about
the contents of the section.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `bootstrap_runtime` |
| `.change_selection` | `_safe_diff_path` |
| `.domain_pack` | `CODE_DOCS_PACK`, `using_pack` |
| `.drift_dependencies` | `compare_dependencies` |
| `.drift_dependents` | `EndpointDependents`, `discover_dependents` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `FactChange`, `RuleFacts`, `SourceFact` |
| `.drift_history` | `HistoricalProof`, `prove_history` |
| `.drift_lookups` | `LookupLimits` |
| `.drift_openapi` | `compare_openapi` |
| `.drift_owners` | `EndpointOwnership`, `OwnedPage`, `OwnedSection`, `_generator_inventory`, `build_page_ownership` |
| `.drift_python` | `PythonExport`, `compare_python` |
| `.drift_reachability` | `GraphLimits`, `Owner` |
| `.drift_sections` | `ObservedSection`, `OwnerFailure`, `RecordedOwnership`, `SectionDiscovery`, `discover_sections`, `read_recorded_ownership` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSnapshots`, `DriftSource` |
| `.drift_views` | `ViewDiscovery`, `ViewPage`, `discover_views`, `paired_workflow_rosters` |
| `.sync_transitions` | `continued_owners` |
| `__future__` | `annotations` |
| `collections` | `defaultdict` |
| `collections.abc` | `Callable`, `Iterable`, `Mapping`, `Set` |
| `dataclasses` | `dataclass`, `replace` |
| `functools` | `cache` |
| `json` | `json` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.sync_manifest` | `ManifestPageSource`, `SyncManifest` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_mapping.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_mapping.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (3) |
| Outbound | `src` (21) |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PageTarget](../entities/PageTarget.md) | 46 | — | A missing projection or observation is meaningful only with its coverage. |
| [EndpointMapping](../entities/EndpointMapping.md) | 72 | — | — |
| [FactImpact](../entities/FactImpact.md) | 93 | — | Direct destinations. The endpoint also carries the shared indirect work. |
| [SectionImpact](../entities/SectionImpact.md) | 103 | — | Destinations to inspect, under `rules`, and what is known about each. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_paths` | `(change: FactChange, fact: SourceFact) -> tuple[str, ...]` | — | — |
| `_join` | `(owners: EndpointOwnership, paths: frozenset[str], lookup: SectionDiscovery) -> tuple[PageTarget, ...]` | — | — |
| `_bindings` | `(base: EndpointMapping, head: EndpointMapping) -> RuleFacts` | — | Count the projected pages that committed metadata assigns to the same owner. |
| `_moves` | `(manifest: SyncManifest \| None, source: DriftSource) -> _Moves` | — | Ask the planner of a sync which files and classes of the base are at another place. |
| `_declared` | `(source: str, name: str \| None) -> ManifestPageSource` | — | Name a file, or all definitions of one class in a file. |
| `_identities` | `(base: EndpointMapping, head: EndpointMapping, python: RuleFacts, gaps: set[str], planned: Callable[[], _Moves]) -> tuple[tuple[PageTarget, PageTarget], ...]` | — | Pair governed observations only if provenance corroborates continuity. |
| `_destinations` | `(endpoint: EndpointMapping)` | — | — |
| `_selects_alike` | `(endpoint: DriftEndpoint) -> bool` | — | Whether the accepted and the endpoint's own controls admit the same inputs. |
| `map_affected_sections` | `(snapshots: DriftSnapshots, *, wiki_dir: str = DEFAULT_LAYOUT.wiki_dir, public_api: Iterable[PythonExport] = (), boundaries: Mapping[str, str] \| None = None, manifests: Iterable[str] = (), lockfiles: Iterable[str] = (), page_size: int = 100, lookup_limits: LookupLimits = LookupLimits(), graph_limits: GraphLimits = GraphLimits(), changed_pages: frozenset[str] = frozenset(), full_scope: bool = False, verify_unbound_inventory: bool = False) -> SectionImpact` | — | Discover candidates on both endpoints under the accepted source policy. |

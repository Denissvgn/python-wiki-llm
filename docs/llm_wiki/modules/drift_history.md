# drift_history Module

**Path:** `src/llm_wiki_cli/services/drift_history.py`

## Description

Prove legacy entry transfers over immutable, Git-verified endpoint blobs.

Only use inside open_drift_snapshots. A proof is local to that invocation.
Never read approvals or migration assertions from the proposed tree.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `entrypoints` |
| `..extractors.python_bindings` | `_definition_expressions`, `_parameters`, `_scope_names` |
| `..extractors.python_extractor` | `_is_main_guard` |
| `.drift_admission` | `named_paths` |
| `.drift_lookups` | `LookupLimits` |
| `.drift_report` | `_require` |
| `.drift_sections` | `RecordedOwnership`, `_identity`, `_wiki_root` |
| `.drift_snapshots` | `DriftEndpoint`, `DriftSnapshots` |
| `.extraction_service` | `_allocated_workflows`, `_caller_components` |
| `.python_imports` | `PythonModuleIndex` |
| `.workflow_migration` | `WorkflowDestination`, `has_generated_surface_shape`, `has_neutral_generated_behavior`, `rendered_workflow_references`, `rewrite_workflow_links` |
| `__future__` | `annotations` |
| `ast` | `ast` |
| `collections` | `Counter`, `defaultdict` |
| `collections.abc` | `Mapping` |
| `dataclasses` | `dataclass` |
| `fnmatch` | `fnmatchcase` |
| `llm_wiki_engine.canonical_json` | `compact_bytes`, `sha256_digest` |
| `llm_wiki_engine.knowledge_links` | `_build_page_registry`, `_classify_target` |
| `llm_wiki_engine.knowledge_storage` | `MAX_OBJECT_BYTES` |
| `llm_wiki_engine.knowledge_storage_io` | `StorageReadSession` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.markdown_sections` | `GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `llm_wiki_engine.wiki_surface` | `PageKind`, `canonical_path`, `collect_wiki_pages` |
| `markdown_it` | `MarkdownIt` |
| `pathlib` | `Path` |
| `sys` | `sys` |
| `time` | `time` |
| `tomllib` | `tomllib` |
| `urllib.parse` | `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_history.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_history.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (1) |
| Outbound | `src` (19) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [HistoricalProof](../entities/HistoricalProof.md) | 54 | — | — |
| [_History](../entities/History.md) | 60 | — | One bounded read of retained Markdown, including non-registry documents. |
| [_PackageSearch](../entities/PackageSearch.md) | 265 | `ast.NodeVisitor` | Check import-time code, including direct calls into captured registration modules. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_behavior` | `(text: str) -> str` | — | Require a single, real, final Behavior section. Keep authored bytes exact. |
| `_workflows` | `(side: _History)` | — | — |
| `_workflow_move` | `(old, base, head, before, after)` | — | — |
| `_setuptools_backend` | `(side: _History, project: dict) -> None` | — | Support declarative discovery or a direct wheel-hook re-export only. |
| `_package_module` | `(side: _History, project: dict, source: str) -> str` | — | Prove setuptools would discover this module in the accepted src tree. |
| `_guarded_script` | `(side: _History, source: str, symbol: str) -> str` | — | Reconstruct the narrow, unambiguous src-layout console-script case. |
| `_process_move` | `(old: str, base: _History, head: _History) -> tuple[str, _Binding] \| None` | — | — |
| `_check_behavior` | `(old, new, base, head, moves)` | — | — |
| `_reference_context` | `(side, origin, target, reference)` | — | Only exact generated roster rows may change labels or collapse. |
| `_links` | `(side, registry, paths, retired, limits)` | — | — |
| `_retained_origins` | `(base, head, moves, origins)` | — | Corroborate a rename only for a unique exact document after link repair. |
| `_check_references` | `(base, head, moves, limits)` | — | — |
| `_open_removal` | `(old: str, base: _History, head: _History, limits: LookupLimits) -> str \| None` | — | Say what the removal of a page without a proven successor leaves open. |
| `prove_history` | `(snapshots: DriftSnapshots, *, wiki_dir: str, limits: LookupLimits, prior: RecordedOwnership \| None, current: RecordedOwnership \| None) -> HistoricalProof` | — | Only prove deleted, previously committed entries with a verified successor. |

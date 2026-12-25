# drift_snapshots Module

**Path:** `src/llm_wiki_cli/services/drift_snapshots.py`

## Description

Private, cold source inventories for pinned Git endpoints.

The caller supplies the accepted revision and any trusted, previously prepared
helper handles. Nothing in either endpoint grants execution authority. Paths in
the returned inventories and trees are valid only inside the context manager.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `analysis_capture` |
| `.change_selection` | `GitRangeSelection`, `_DEPRECATED_FSYNC_WARNING`, `_safe_diff_path` |
| `.domain_pack` | `CODE_DOCS_PACK`, `using_pack` |
| `.drift_admission` | `Admission`, `CaptureBudget`, `ExtractionPlan`, `PathOutcome`, `spec_outcomes` |
| `.extraction_service` | `InventoryRequest`, `InventoryResult`, `get_inventory_result` |
| `.extractor_registry` | `EXTRACTOR_REGISTRY` |
| `.helper_cache` | `_executable_identity`, `validate_handle` |
| `.helper_runtime` | `PreparedHelperHandle`, `helper_operation`, `helper_policy`, `prepared_helper_operation` |
| `.source_snapshot` | `SourceSnapshot`, `SourceSnapshotError`, `build_source_snapshot`, `source_snapshot_matches_current_files` |
| `.team` | `TEAM_CONFIG_PATH` |
| `__future__` | `annotations` |
| `collections.abc` | `Callable`, `Iterable`, `Iterator`, `Mapping` |
| `contextlib` | `contextmanager` |
| `dataclasses` | `dataclass`, `field` |
| `hashlib` | `hashlib` |
| `llm_wiki_cli` | `llm_wiki_cli` |
| `llm_wiki_engine` | `llm_wiki_engine` |
| `llm_wiki_engine.canonical_json` | `compact_bytes`, `sha256_digest` |
| `llm_wiki_engine.host` | `HostCapabilityError`, `NoProcessHost`, `current_host`, `using_host` |
| `llm_wiki_engine.progress` | `with_progress` |
| `llm_wiki_engine.source_selection` | `SOURCE_SELECTION_PATH`, `SourceSelectionError` |
| `llm_wiki_engine.validation` | `portable_path_key` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `shutil` | `shutil` |
| `stat` | `stat` |
| `subprocess` | `subprocess` |
| `tempfile` | `tempfile` |
| `types` | `MappingProxyType` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_snapshots.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_snapshots.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (20) |
| Outbound | `src` (17) |

> All 37 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DriftSnapshotError](../entities/DriftSnapshotError.md) | 53 | `ValueError` | Missing, unsafe or unverifiable input. No comparison can be certified. |
| [DriftInputError](../entities/DriftInputError.md) | 59 | `DriftSnapshotError` | A committed input that a person can correct. |
| [DriftSource](../entities/DriftSource.md) | 68 | — | — |
| [DriftEndpoint](../entities/DriftEndpoint.md) | 75 | — | — |
| [DriftSnapshots](../entities/DriftSnapshots.md) | 90 | — | — |
| [_Objects](../entities/Objects.md) | 142 | — | Read raw typed objects, verifying the hash chain from commit to bytes. |
| [_Tree](../entities/Tree.md) | 421 | — | — |
| [_Trees](../entities/Trees.md) | 436 | — | — |
| [_PrivateHost](../entities/PrivateHost.md) | 572 | `NoProcessHost` | — |
| [_NodeRuntime](../entities/NodeRuntime.md) | 593 | — | — |
| [_ExtractorHost](../entities/ExtractorHost.md) | 607 | `_PrivateHost` | Grant only the prepared extractors for the current source root. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_environment` | `(work: Path) -> dict[str, str]` | — | — |
| `_write` | `(root: Path, path: str, data: bytes) -> None` | — | — |
| `_stays_inside` | `(path: str, texts: Mapping[str, str], spelled: Mapping[str, str]) -> bool` | — | Follow one link by name alone, through every other link on its way. |
| `_private_links` | `(objects: _Objects, files: Mapping[str, str], special: Mapping[str, tuple[str, str]]) -> dict[str, str]` | — | Reproduce links within the tree. All others must not reach the machine outside it. |
| `_write_links` | `(root: Path, links: Mapping[str, str]) -> None` | — | — |
| `_verify_tree` | `(root: Path, files: Mapping[str, str], links: Mapping[str, str] = MappingProxyType({})) -> None` | — | Check all files and links, including wiki, manifests and ignored paths. |
| `_control` | `(path: str, prefix: str, selection_path: str) -> bool` | — | — |
| `_parents` | `(path: str) -> Iterator[str]` | — | — |
| `_linked_ignores` | `(special: Mapping[str, tuple[str, str]], prefix: str, selection_path: str, required: Iterable[str]) -> dict[str, tuple[str, str]]` | — | Refuse a link or submodule on the way to a control, and return linked ignore files. |
| `_accepted_tree` | `(root, files, controls, policy, policy_ids, links: Mapping[str, str] = MappingProxyType({})) -> tuple[Path, dict[str, str]]` | — | — |
| `_endpoint` | `(objects: _Objects, sha: str, root: Path, source_root: str, source_selection: str \| None, policy: Mapping[str, bytes], policy_ids: Mapping[str, str], trees: dict[Path, _Tree], include_tests: tuple[str, ...], executable: set[str], linked_ignores: Mapping[str, tuple[str, str]] \| None) -> _Trees` | — | — |
| `_runtime_stamp` | `(path: Path) -> tuple` | — | — |
| `_validate_providers` | `(repository: Path) -> None` | — | — |
| `_validate_helper` | `(handle: PreparedHelperHandle, repository: Path) -> None` | — | — |
| `_inventory` | `(snapshot: SourceSnapshot, tree: Path, helpers, host, work, env, components, node_runtime, budget: CaptureBudget, *, implementation: bool = False) -> DriftSource` | — | — |
| `_verified_helpers` | `(repository: Path, trusted_helpers)` | — | — |
| `_capture` | `(repository: Path, selection: GitRangeSelection, policy_sha: str, policy_paths: tuple[str, ...], source_selection: str \| None, include_tests: tuple[str, ...], trusted_helpers, work, env, host, trees, required_specs: tuple[str, ...], allow_partial: bool, budget: CaptureBudget, implementation: bool = False, required_specs_from_base: Callable[[Path, Mapping[str, bytes]], tuple[str, ...]] \| None = None, observe_team_policy: Callable[[bytes \| None], None] \| None = None, allow_links: bool = False) -> tuple[DriftSnapshots, _NodeRuntime \| None]` | — | — |
| `_checked_inputs` | `()` | `@contextmanager` | — |
| `read_commit_entries` | `(repository: Path, sha: str) -> tuple[Mapping[str, str], frozenset[str]]` | — | Read verified blob IDs and executable paths without consulting a checkout. |
| `open_drift_snapshots` | `(repository: str \| Path, selection: GitRangeSelection, *, policy_sha: str, policy_paths: tuple[str, ...] = (), source_selection: str \| None = None, include_tests: tuple[str, ...] = (), trusted_helpers: tuple[PreparedHelperHandle, ...] = (), scratch_parent: Path \| None = None, required_specs: tuple[str, ...] = (), required_specs_from_base: Callable[[Path, Mapping[str, bytes]], tuple[str, ...]] \| None = None, observe_team_policy: Callable[[bytes \| None], None] \| None = None, allow_partial: bool = False, allow_links: bool = False, capture_implementation: bool = False, timeout_seconds: float \| None = None) -> Iterator[DriftSnapshots]` | `@contextmanager` | Bind both complete endpoint trees and an independently accepted policy. |

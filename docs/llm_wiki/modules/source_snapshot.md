# source_snapshot Module

**Path:** `src/llm_wiki_cli/services/source_snapshot.py`

## Description

Performs one bounded, `.gitignore`-aware traversal shared by extractors,
dependency reconciliation, and infrastructure scans. The immutable snapshot
classifies supported and unsupported source, package markers, Docker, Compose,
and targeted YAML candidates; captures exact input hashes; and retains the
resolved source-selection policy so downstream consumers do not rediscover a
different tree.
Known unsupported source languages are retained as advisory counts even without
an explicit selection profile. Their files stay outside built-in extraction and
respect the same directory and ignore boundaries as other discovered inputs.

Language classification retains both the recognized extension and any language
inclusion-policy exclusion. Go `_test.go` files are recognized Go source but
excluded by default; `include_tests=["go"]` admits them through the same source
classification as ordinary Go files. Snapshot inventory selection still omits
excluded files, while supplied-path diagnostics can retain the exclusion reason.
Classification does not prepare or execute extractor helpers.

Infrastructure candidates include `.yml`, `.yaml` and the extensionless
`Kustomization` filename under the same selection and ignore boundary. Candidate
presence means captured input, not recognition as a supported format.

## Imports

| Source | Symbols |
|--------|---------|
| `..extractors.common` | `GENERATED_JAVASCRIPT_BUNDLE_LANGUAGE`, `is_bundled_helper_implementation_path`, `is_generated_javascript_bundle_path`, `normalize_include_tests` |
| `.domain_pack` | `current_pack` |
| `.extractor_registry` | `COMPOSE_PATTERNS`, `DOCKERFILE_PATTERNS` |
| `__future__` | `annotations` |
| `collections.abc` | `Iterable`, `Mapping` |
| `contextlib` | `ExitStack` |
| `dataclasses` | `dataclass`, `field` |
| `fnmatch` | `fnmatch` |
| `hashlib` | `hashlib` |
| `llm_wiki_engine.filesystem_guard` | `fresh_no_follow_stat`, `windows_object_identity`, `_windows_path_handle_metadata`, `guard_windows_directory_chain`, `fresh_no_follow_stat` |
| `llm_wiki_engine.gitignore` | `GitIgnoreMatcher`, `_GitignoreRule`, `_parse_gitignore_text` |
| `llm_wiki_engine.knowledge_envelope` | `ConsumedInput`, `consumed_inputs_from_captured_hashes` |
| `llm_wiki_engine.path_policy` | `EXCLUDED_DIRS`, `is_agent_worktree_path` |
| `llm_wiki_engine.progress` | `observed_phase` |
| `llm_wiki_engine.source_selection` | `SOURCE_SELECTION_INPUTS_SCHEMA_VERSION`, `SOURCE_SELECTION_PATH`, `SourceSelectionError`, `SourceSelectionPolicy`, `locate_exact_repository_path`, `path_is_link_or_reparse`, `path_is_selected`, `resolve_source_selection`, `selection_may_contain_path` |
| `llm_wiki_engine.validation` | `portable_path_key`, `require_repository_relative_path` |
| `os` | `os` |
| `pathlib` | `Path` |
| `stat` | `stat` |
| `typing` | `Any`, `TYPE_CHECKING` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/source_snapshot.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/source_snapshot.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (57) |
| Outbound | `src` (10) |

> All 66 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SourceSnapshotError](../entities/SourceSnapshotError.md) | 97 | `ValueError` | Field-specific failure selecting captured source snapshot state. |
| [SourceSnapshotMutationError](../entities/SourceSnapshotMutationError.md) | 106 | `SourceSnapshotError` | Input identity changed while its content commitment was captured. |
| [SourceFile](../entities/SourceFile.md) | 111 | — | A source-tree file discovered relative to a snapshot root. |
| [SourceFileIntegrity](../entities/SourceFileIntegrity.md) | 123 | — | Filesystem identity used for cheap between-stage mutation checks. |
| [SourceSnapshot](../entities/SourceSnapshot.md) | 135 | — | Filtered source-tree discovery results shared by lint/extract paths. |
| [_SnapshotBuckets](../entities/SnapshotBuckets.md) | 448 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_new_snapshot_buckets` | `(include_tests: Iterable[str] \| None = None, source_selection_policy: SourceSelectionPolicy \| None = None, *, expected_gitignore_paths: frozenset[str] \| None = None, respect_ignores: bool = False, respect_discovery: bool = False, max_control_bytes: int \| None = None, max_scan_entries: int \| None = None, coherent: bool = False) -> _SnapshotBuckets` | — | — |
| `_validate_repository_path` | `(value: object, field: str) -> str` | — | — |
| `_resolve` | `(path: Path) -> Path` | — | Resolve *path* as Python 3.13 and later do. |
| `_normalize_only_files` | `(root: Path, only_files: Iterable[str] \| None) -> set[str] \| None` | — | — |
| `_language_selection_for_path` | `(path: Path, include_tests: frozenset[str]) -> tuple[str \| None, str \| None]` | — | Return the active pack's source kind and any test-policy exclusion. |
| `_language_for_path` | `(path: Path, include_tests: frozenset[str]) -> str \| None` | — | — |
| `_unsupported_language_for_path` | `(path: Path) -> str \| None` | — | — |
| `_is_dockerfile_candidate` | `(path: Path) -> bool` | — | — |
| `_is_compose_candidate` | `(path: Path) -> bool` | — | — |
| `_is_package_marker` | `(path: Path) -> bool` | — | — |
| `_make_source_file` | `(root: Path, path: Path, rel: Path, language: str \| None) -> SourceFile \| None` | — | — |
| `_append_sorted` | `(target: list[SourceFile], source_file: SourceFile \| None) -> None` | — | — |
| `_sha256_bytes` | `(content: bytes) -> str` | — | — |
| `_sha256_file` | `(path: Path, *, metrics: dict[str, int] \| None = None, max_bytes: int \| None = None, integrity_out: dict[Path, SourceFileIntegrity] \| None = None) -> str \| None` | — | — |
| `_source_file_integrity` | `(path: Path) -> SourceFileIntegrity \| None` | — | — |
| `_path_bound_file_integrity` | `(path: Path, opened: os.stat_result) -> SourceFileIntegrity \| None` | — | Retain path metadata after binding it to the actual Windows read handle. |
| `_file_integrity_from_stat` | `(current: os.stat_result) -> SourceFileIntegrity \| None` | — | — |
| `directory_identity` | `(path: Path) -> tuple[int, ...]` | — | Private object/change identity, never a portable content commitment. |
| `_captured_file_integrity` | `(root: Path, content_hashes: Mapping[str, str]) -> dict[str, SourceFileIntegrity]` | — | — |
| `_sha256_labeled_contents` | `(contents: Mapping[str, bytes \| None]) -> str` | — | — |
| `_directory_ignored` | `(matcher: GitIgnoreMatcher, rel_path: str) -> bool` | — | Return whether a directory path is ignored by the current matcher. |
| `_contains_src_lib_segment` | `(path: Path) -> bool` | — | — |
| `_is_root_unanchored_lib_directory_rule` | `(rule: _GitignoreRule \| None) -> bool` | — | — |
| `_last_directory_ignore_rule` | `(matcher: GitIgnoreMatcher, rel_path: str) -> _GitignoreRule \| None` | — | — |
| `_is_rescuable_typescript_src_lib_directory` | `(matcher: GitIgnoreMatcher, rel_dir: Path) -> bool` | — | — |
| `_is_rescuable_typescript_src_lib_file` | `(matcher: GitIgnoreMatcher, rel: Path, language: str \| None) -> bool` | — | — |
| `_empty_source_snapshot` | `(root: Path, source_selection_policy: SourceSelectionPolicy \| None = None, *, include_tests: frozenset[str] = frozenset(), only_files: frozenset[str] \| None = None) -> SourceSnapshot` | — | — |
| `_relative_to_root` | `(path: Path, root: Path) -> Path \| None` | — | — |
| `_walked_rel_dir` | `(root: Path, current_dir: Path, rel_dir: Path) -> Path \| None` | — | Return *rel_dir* when entries of *current_dir* may reuse its resolution. |
| `_is_excluded_walk_directory` | `(rel_dir: Path, only_set: set[str] \| None) -> bool` | — | — |
| `_read_ignore_control` | `(path: Path, buckets: _SnapshotBuckets) -> bytes` | — | — |
| `_record_gitignore_rules` | `(root: Path, current_dir: Path, rel_dir: Path, buckets: _SnapshotBuckets) -> None` | — | — |
| `_only_set_contains_path_under` | `(only_set: set[str] \| None, rel_path: str) -> bool` | — | — |
| `_prune_dirnames` | `(root: Path, dirnames: list[str], rel_dir: Path, matcher: GitIgnoreMatcher, only_set: set[str] \| None, buckets: _SnapshotBuckets) -> None` | — | — |
| `_record_infrastructure_candidates` | `(resolved: Path, source_file: SourceFile \| None, buckets: _SnapshotBuckets) -> None` | — | — |
| `_record_language_candidate` | `(root: Path, resolved: Path, rel: Path, only_set: set[str] \| None, buckets: _SnapshotBuckets) -> None` | — | — |
| `_record_unsupported_language_candidate` | `(root: Path, resolved: Path, rel: Path, only_set: set[str] \| None, buckets: _SnapshotBuckets) -> None` | — | — |
| `_record_generated_javascript_bundle_candidate` | `(root: Path, resolved: Path, rel: Path, only_set: set[str] \| None, buckets: _SnapshotBuckets) -> bool` | — | — |
| `_record_source_file` | `(root: Path, current_dir: Path, filename: str, matcher: GitIgnoreMatcher, only_set: set[str] \| None, buckets: _SnapshotBuckets, walked_rel_dir: Path \| None = None) -> None` | — | Classify one walked file. |
| `_bounded_source_walk` | `(root: Path, maximum: int)` | — | — |
| `_keep_one_record_per_path` | `(buckets: _SnapshotBuckets) -> None` | — | Drop repeated records of one path from every list of walked files. |
| `_collect_source_tree` | `(root: Path, only_set: set[str] \| None, buckets: _SnapshotBuckets) -> None` | — | — |
| `_collect_source_selection_controls` | `(root: Path, buckets: _SnapshotBuckets) -> None` | — | Capture only applicable profile/ignore inputs without reading source files. |
| `capture_source_selection_inputs` | `(src_dir: str \| Path, *, source_selection: str \| Path \| None = None, selection_policy: SourceSelectionPolicy \| None = None, max_bytes: int \| None = None) -> dict[str, object] \| None` | — | Capture exact selection-control commitments before any selected-file read. |
| `_selection_inputs_from_buckets` | `(buckets: _SnapshotBuckets) -> dict[str, object] \| None` | — | — |
| `_add_captured_input_candidates` | `(candidates: dict[str, set[str]], source_files: Iterable[SourceFile], kind: str) -> None` | — | — |
| `_captured_snapshot_candidates` | `(*, sorted_languages: Mapping[str, tuple[SourceFile, ...]], dockerfiles: tuple[SourceFile, ...], compose_files: tuple[SourceFile, ...], yaml_files: tuple[SourceFile, ...], package_markers: tuple[SourceFile, ...], gitignore_contents: Mapping[str, bytes \| None], source_selection_policy: SourceSelectionPolicy \| None) -> tuple[dict[str, set[str]], dict[str, SourceFile]]` | — | — |
| `_captured_snapshot_inputs` | `(*, sorted_languages: Mapping[str, tuple[SourceFile, ...]], dockerfiles: tuple[SourceFile, ...], compose_files: tuple[SourceFile, ...], yaml_files: tuple[SourceFile, ...], package_markers: tuple[SourceFile, ...], gitignore_contents: Mapping[str, bytes \| None], source_selection_policy: SourceSelectionPolicy \| None, max_files: int \| None = None, max_bytes: int \| None = None, metrics: dict[str, int] \| None = None, integrity_out: dict[Path, SourceFileIntegrity] \| None = None) -> tuple[dict[str, str], dict[str, tuple[str, ...]]]` | — | — |
| `_build_source_snapshot` | `(root: Path, buckets: _SnapshotBuckets, *, only_files: frozenset[str] \| None, max_files: int \| None = None, max_bytes: int \| None = None) -> SourceSnapshot` | — | — |
| `unsupported_source_summary` | `(snapshot: SourceSnapshot, *, supported_languages: Iterable[str] = (), only_files: Iterable[str] \| None = None) -> dict[str, dict[str, object]]` | — | Return nonempty unsupported source counts and paths. |
| `format_unsupported_source_summary` | `(summary: dict[str, dict[str, object]]) -> str` | — | Return a concise human-readable unsupported-source summary. |
| `unsupported_source_label` | `(language: str) -> str` | — | Return the human-readable label for an unsupported source bucket. |
| `_format_unsupported_language_count` | `(language: str, data: dict[str, object]) -> str` | — | — |
| `_policies_match` | `(left: SourceSelectionPolicy, right: SourceSelectionPolicy) -> bool` | — | — |
| `_resolve_snapshot_selection` | `(root: Path, *, source_selection: str \| Path \| None, selection_policy: SourceSelectionPolicy \| None) -> SourceSelectionPolicy \| None` | — | — |
| `_validate_capture_options` | `(max_files, max_bytes, respect_ignores, coherent, respect_discovery = False)` | — | — |
| `_capture_buckets` | `(include_tests, policy, max_files, max_bytes, respect_ignores, coherent, respect_discovery = False)` | — | — |
| `build_source_snapshot` | `(src_dir: str \| Path, only_files: Iterable[str] \| None = None, include_tests: Iterable[str] \| None = None, *, source_selection: str \| Path \| None = None, selection_policy: SourceSelectionPolicy \| None = None, expected_selection_inputs: Mapping[str, object] \| None \| object = _UNSET_EXPECTED_SELECTION_INPUTS, max_files: int \| None = None, max_bytes: int \| None = None, respect_ignores: bool = False, respect_discovery: bool = False, coherent: bool = False) -> SourceSnapshot` | `@observed_phase('source_snapshot')` | Build a deterministic source-tree snapshot rooted at *src_dir*. |
| `_hash_extra_inventory_path` | `(root: Path, path: str, *, policy: SourceSelectionPolicy \| None, selected_regular_paths: set[str]) -> str \| None` | — | Hash one extractor-owned path without admitting a newly selected path. |
| `source_snapshot_inputs_match_current_files` | `(snapshot: SourceSnapshot) -> bool` | — | Cheaply verify that every already captured input retains its identity. |
| `source_snapshot_matches_current_files` | `(snapshot: SourceSnapshot, *, metrics: dict[str, int] \| None = None) -> bool` | — | Return whether *snapshot* still matches the selected source tree. |
| `_confirmed_source_path` | `(value: object) -> str` | — | — |
| `confirmed_missing_source_paths` | `(snapshot: SourceSnapshot, requested_paths: Iterable[str]) -> frozenset[str]` | — | Confirm requested absence without converting omitted sources to deletion. |
| `_missing_source_path_no_follow` | `(root: Path, relative: str) -> bool` | — | — |

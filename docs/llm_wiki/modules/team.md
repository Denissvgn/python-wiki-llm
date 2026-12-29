# team Module

**Path:** `src/llm_wiki_cli/services/team.py`

## Description

Shared team policy and conservative wiki conflict resolution.


Text-conflict discovery skips immutable content-addressed storage objects, including compressed packs and index containers. Those objects are restored through their owning roots rather than decoded or merged as Markdown. Indexed-root conflicts retain the committed-root recovery boundary.

## Imports

| Source | Symbols |
|--------|---------|
| `..config` | `DEFAULT_WIKI_DIR` |
| `.bootstrap_runtime` | `_generate_index_md`, `build_entity_occurrence_page_map`, `build_module_page_map`, `build_entity_occurrence_page_map`, `build_entity_page_map`, `build_module_page_map`, `_generate_module_md`, `build_entity_occurrence_page_map`, `build_module_page_map`, `_build_relationships`, `_generate_entity_md`, `build_entity_occurrence_page_map`, `build_module_page_map`, `_generate_infrastructure_md`, `build_module_page_map` |
| `.canonical_pages` | `canonical_generated_pages` |
| `.extraction_service` | `get_docker_inventory`, `get_docker_inventory`, `ExtractorFailureError`, `get_inventory_result` |
| `.infrastructure_inventory` | `get_yaml_infrastructure_inventory` |
| `.merged_pages` | `Source` |
| `.plugins` | `PluginError`, `iter_components` |
| `.source_snapshot` | `SourceSnapshot`, `build_source_snapshot`, `capture_source_selection_inputs` |
| `.wiki_commits` | `WikiCommits`, `lost_state_files`, `INDEX_FILES` |
| `.wiki_merge` | `ConflictResolver`, `Resolution`, `Resolution`, `combine_ledgers`, `ConflictResolver`, `is_in_conflict`, `open_source_conflicts`, `state_to_keep` |
| `__future__` | `annotations` |
| `collections.abc` | `Mapping` |
| `copy` | `deepcopy` |
| `dataclasses` | `dataclass` |
| `functools` | `lru_cache` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `llm_wiki_engine.filesystem_guard` | `atomic_write_guarded_bytes` |
| `llm_wiki_engine.immutable` | `freeze` |
| `llm_wiki_engine.io` | `decode_markdown_bytes`, `read_md`, `write_json_atomic` |
| `llm_wiki_engine.knowledge_storage_io` | `_absolute_path` |
| `llm_wiki_engine.knowledge_storage_lifecycle` | `is_storage_path` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.request_json` | `parse_request` |
| `llm_wiki_engine.source_selection` | `with_source_selection_generation_input`, `SourceSelectionError`, `resolve_source_selection`, `validate_persisted_source_selection_identity` |
| `llm_wiki_engine.sync_manifest` | `SyncManifest`, `SyncManifest`, `MANIFEST_STATE_UNAVAILABLE`, `SyncManifest`, `prune_manifest_for_source_selection`, `retained_concept_page_paths`, `MANIFEST_VERSION`, `SyncManifest`, `SyncManifestError`, `SyncManifest` |
| `llm_wiki_engine.validation` | `require_exact_fields`, `require_portable_relative_path`, `require_string_list`, `resolve_portable_workspace_path` |
| `pathlib` | `Path` |
| `re` | `re` |
| `stat` | `stat` |
| `typing` | `TYPE_CHECKING`, `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/team.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/team.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (10) |
| Outbound | `src` (20) |

> All 30 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TeamConflictError](../entities/TeamConflictError.md) | 82 | `ValueError` | The conflicts of a wiki cannot be decided yet. |
| [TeamConfigError](../entities/TeamConfigError.md) | 86 | `ValueError` | Raised when `.llm-wiki/team.json` is invalid. |
| [WikiOwnership](../entities/WikiOwnership.md) | 91 | — | Which branches may write generated wiki state. |
| [TeamPolicyContext](../entities/TeamPolicyContext.md) | 218 | — | One command's resolved policy and project-anchored wiki identity. |
| [TeamConventionRequest](../entities/TeamConventionRequest.md) | 227 | — | Inputs needed to check wiki files against team conventions. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_validate_branch_name` | `(value: Any, field: str) -> str` | — | — |
| `_validate_authored_path` | `(relative: str) -> None` | — | — |
| `_validate_ownership` | `(value: Any) -> None` | — | — |
| `wiki_ownership` | `(config: Any) -> WikiOwnership` | — | Return the ownership a validated team config declares. |
| `ownership_root` | `(value: str) -> str` | — | Canonicalize redundant POSIX separators and dots while rejecting traversal. |
| `accepted_ownership` | `(raw: bytes \| None, *, wiki_dir: str) -> WikiOwnership` | — | Resolve only a verified Git blob or its proven absence, never the worktree. |
| `default_team_config` | `(wiki_dir: str = DEFAULT_WIKI_DIR, *, ownership: dict[str, Any] \| None = None) -> dict[str, Any]` | — | — |
| `team_config_path` | `(root: str \| Path = '.') -> Path` | — | — |
| `write_default_team_config` | `(wiki_dir: str = DEFAULT_WIKI_DIR, *, root: str \| Path = '.', ownership: dict[str, Any] \| None = None) -> Path` | — | — |
| `_reject_unknown_keys` | `(data: dict[str, Any], allowed: set[str], scope: str) -> None` | — | — |
| `_ensure_string_list` | `(value: Any, field: str) -> list[str]` | — | — |
| `_validate_required_relative_path` | `(relative: str, key: str) -> str` | — | — |
| `_resolve_required_path` | `(wiki_path: Path, relative: str) -> Path` | — | — |
| `validate_team_config` | `(data: Any) -> dict[str, Any]` | — | — |
| `load_team_config` | `(*, required: bool = False, root: str \| Path = '.') -> dict[str, Any] \| None` | — | — |
| `resolve_team_policy` | `(wiki_dir: str \| Path \| None, *, required: bool = False, root: str \| Path = '.') -> TeamPolicyContext` | — | Validate policy identity and contained obligations before expensive work. |
| `team_config_issue` | `(exc: TeamConfigError, *, root: str \| Path = '.') -> dict` | — | Use the same policy diagnostic in standalone and integrated checks. |
| `team_prompt_template_default` | `(root: str \| Path = '.') -> str \| None` | — | — |
| `_issue` | `(category: str, message: str, *, path: str \| None = None, target: str \| None = None) -> dict[str, str \| None]` | — | — |
| `_section_pattern` | `(section: str) -> re.Pattern[str]` | `@lru_cache(maxsize=None)` | — |
| `_has_section` | `(content: str, section: str) -> bool` | — | — |
| `_plugin_refs_by_type` | `(root: str \| Path = '.') -> dict[str, set[str]]` | — | — |
| `check_plugin_requirements` | `(config: dict[str, Any], *, root: str \| Path = '.') -> list[dict[str, str \| None]]` | — | — |
| `_required_path_states` | `(config: dict[str, Any], wiki_path: Path) -> dict[tuple[str, str], bool]` | — | Check every obligation inside the wiki before reading convention pages. |
| `check_team_conventions` | `(request: TeamConventionRequest) -> list[dict[str, str \| None]]` | — | — |
| `build_team_issues` | `(wiki_dir: str \| Path, src_dir: str, inventory: dict, pages: list[Path], *, require_config: bool = False, root: str \| Path = '.', docker_inventory: dict \| None = None, policy: TeamPolicyContext \| None = None, yaml_infrastructure_inventory: dict \| None = None, manifest: SyncManifest \| None = None) -> list[dict[str, str \| None]]` | — | — |
| `has_conflict_markers` | `(text: str) -> bool` | — | — |
| `_existing_page_entries` | `(directory: Path, extra_key: str) -> list[dict[str, str]]` | — | — |
| `_index_content` | `(wiki_dir: Path, inventory: dict) -> str` | — | — |
| `_manifest_content` | `(inventory: dict, src_dir: str, *, wiki_dir: Path \| None = None, surfaces: dict[str, dict] \| None = None, generation_inputs: dict[str, object] \| None = None, previous_manifest: SyncManifest \| None = None, source_snapshot: SourceSnapshot \| None = None) -> str` | — | — |
| `_conflict_variants` | `(text: str) -> tuple[str, str]` | — | — |
| `_manifest_resolution_state_from_conflict` | `(text: str) -> tuple[dict[str, dict] \| None, dict[str, object] \| None, SyncManifest \| None, str]` | — | — |
| `_manifest_state_from_conflict` | `(text: str) -> tuple[dict[str, dict] \| None, dict[str, object] \| None, str]` | — | Return the compatibility three-field manifest-conflict view. |
| `_module_content` | `(page_stem: str, inventory: dict) -> tuple[str \| None, str]` | — | — |
| `_entity_content` | `(page_stem: str, inventory: dict) -> tuple[str \| None, str]` | — | — |
| `_infrastructure_content` | `(page_stem: str, inventory: dict, src_dir: str, *, source_snapshot: SourceSnapshot \| None = None) -> tuple[str \| None, str]` | — | — |
| `_merge_conflicted_log` | `(text: str) -> str` | — | — |
| `_conflict_target` | `(rel_path: str) -> str \| None` | — | — |
| `_resolution_for_target` | `(target: str \| None, path: Path, text: str, wiki_dir: Path, inventory: dict, src_dir: str, *, source_snapshot: SourceSnapshot \| None = None) -> tuple[str \| None, str]` | — | — |
| `_resolved_file` | `(resolver: ConflictResolver, target: str \| None, path: str, wiki_dir: Path, inventory: dict, src_dir: str, source_snapshot: SourceSnapshot) -> Resolution \| None` | — | Combine what both branches have written. Return nothing for a file that has to be generated anew. |
| `resolve_conflicts` | `(wiki_dir: str \| Path, src_dir: str, *, write: bool = False, source_selection: str \| Path \| None = None) -> dict[str, Any]` | — | — |

# uninstall_cmd Module

**Path:** `src/llm_wiki_cli/commands/uninstall_cmd.py`

## Description

_Auto-generated from `src/llm_wiki_cli/commands/uninstall_cmd.py`._

## Imports

| Source | Symbols |
|--------|---------|
| `..config` | `DEFAULT_WIKI_DIR`, `get_agent_config_path`, `validate_path` |
| `..services.ci_installer` | `DOCUMENTATION_WORKFLOW_PATH`, `DRIFT_WORKFLOW_PATH`, `MANAGED_WORKFLOW_PATH`, `is_unmodified_managed_workflow` |
| `..services.legacy_hooks` | `HOOK_NAMES`, `LegacyHookError`, `LegacyHookInspection`, `inspect_legacy_hooks`, `remove_legacy_hooks` |
| `..services.schema` | `ALL_SCHEMA_FILES`, `CONSTRAINT_END`, `CONSTRAINT_START`, `ManagedSchemaBlockError`, `ManagedSchemaBlockState`, `ManagedSchemaPathError`, `classify_managed_schema_block`, `decode_managed_document_bytes`, `encode_managed_document_text`, `require_safe_schema_path`, `strip_wiki_block` |
| `..services.skills` | `BUNDLED_SKILLS_ROOT`, `KNOWN_INSTALL_TARGETS`, `REFERENCE_SKILL_ID`, `ReferenceSkillReason`, `ReferenceSkillState`, `verify_reference_skill` |
| `dataclasses` | `dataclass` |
| `hashlib` | `hashlib` |
| `llm_wiki_engine.filesystem_guard` | `GuardedTreeManifest`, `atomic_write_guarded_bytes`, `guarded_tree_manifest`, `remove_guarded_tree`, `unlink_guarded_bytes`, `windows_object_identity` |
| `llm_wiki_engine.io` | `first_unsafe_path_component` |
| `llm_wiki_engine.paths` | `display_project_path` |
| `pathlib` | `Path` |
| `stat` | `stat` |
| `sys` | `sys` |
| `unicodedata` | `unicodedata` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/cli.py"]
    n1["src/llm_wiki_cli/commands/uninstall_cmd.py"]
    n2["src/llm_wiki_cli/config.py"]
    n3["src/llm_wiki_cli/services/ci_installer.py"]
    n4["src/llm_wiki_cli/services/legacy_hooks.py"]
    n5["src/llm_wiki_cli/services/schema.py"]
    n6["src/llm_wiki_cli/services/skills.py"]
    n7["src/llm_wiki_engine/filesystem_guard.py"]
    n8["src/llm_wiki_engine/io.py"]
    n9["src/llm_wiki_engine/paths.py"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n2 --> n7
    n2 --> n8
    n3 --> n7
    n3 --> n8
    n4 --> n2
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n5 --> n6
    n5 --> n8
    n5 --> n9
    n6 --> n8
    click n0 "../modules/cli.md"
    click n1 "../modules/uninstall_cmd.md"
    click n2 "../modules/config.md"
    click n3 "../modules/ci_installer.md"
    click n4 "../modules/legacy_hooks.md"
    click n5 "../modules/services_schema.md"
    click n6 "../modules/skills.md"
    click n7 "../modules/filesystem_guard.md"
    click n8 "../modules/io.md"
    click n9 "../modules/paths.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [cli](../modules/cli.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [ci_installer](../modules/ci_installer.md) |
| Outbound | [legacy_hooks](../modules/legacy_hooks.md) |
| Outbound | [services_schema](../modules/services_schema.md) |
| Outbound | [skills](../modules/skills.md) |
| Outbound | [filesystem_guard](../modules/filesystem_guard.md) |
| Outbound | [io](../modules/io.md) |
| Outbound | [paths](../modules/paths.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [UnsafeUninstallPathError](../entities/UnsafeUninstallPathError.md) | 69 | `ValueError` | Raised when an uninstall-owned path could escape the project tree. |
| [_SchemaCleanup](../entities/SchemaCleanup.md) | 74 | — | One verified managed-schema cleanup prepared before mutation. |
| [_RuntimeArtifactInspection](../entities/RuntimeArtifactInspection.md) | 84 | — | One runtime path classified without following unsafe entries. |
| [_WikiRemovalInspection](../entities/WikiRemovalInspection.md) | 95 | — | Safe root-level evidence for an optional wiki-tree removal. |
| [_ReferenceSkillInspection](../entities/ReferenceSkillInspection.md) | 108 | — | One managed-reference tree classified for the uninstall preview. |
| [_CiWorkflowInspection](../entities/CiWorkflowInspection.md) | 121 | — | Managed CI ownership evidence collected before confirmation. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_normalized_path_key` | `(path: Path) -> tuple[str, ...]` | — | Return a case-stable absolute key without following path aliases. |
| `_same_path_identity` | `(first: Path, second: Path) -> bool` | — | Return whether two spellings identify the same local path. |
| `_path_contains` | `(ancestor: Path, descendant: Path) -> bool` | — | Return whether ``descendant`` is lexically inside ``ancestor``. |
| `_confirm` | `(prompt: str) -> bool` | — | Ask for y/n confirmation. |
| `_preflight_hooks` | `() -> tuple[_HookInspection, ...]` | — | — |
| `_validate_hook_plan` | `(plan: tuple[_HookInspection, ...]) -> None` | — | — |
| `_remove_hooks` | `(dry_run: bool = False, *, plan: tuple[_HookInspection, ...] \| None = None) -> int` | — | — |
| `_preflight_agent_schemas` | `() -> tuple[_SchemaCleanup, ...]` | — | Validate every possible managed schema and stage safe removals. |
| `_validate_schema_plan` | `(plan: tuple[_SchemaCleanup, ...]) -> None` | — | Ensure schema cleanup evidence is still current before writing. |
| `_clean_agent_schemas` | `(dry_run: bool = False, *, plan: tuple[_SchemaCleanup, ...] \| None = None) -> int` | — | Remove the LLM Wiki constraint block from agent schema files. |
| `_wiki_tree_manifest` | `(wiki_dir: Path) -> GuardedTreeManifest` | — | Capture every removable tree entry without following nested links. |
| `_preflight_wiki_removal` | `(wiki_dir: Path, *, requested: bool) -> _WikiRemovalInspection` | — | Classify the optional wiki root without opening redirected targets. |
| `_remove_wiki_dir` | `(wiki_dir: Path, dry_run: bool = False, *, plan: _WikiRemovalInspection \| None = None) -> bool` | — | Remove the wiki directory tree. |
| `_preflight_reference_skills` | `() -> tuple[_ReferenceSkillInspection, ...]` | — | Capture exact managed-reference states for the uninstall preview. |
| `_validate_reference_plan` | `(plan: tuple[_ReferenceSkillInspection, ...]) -> None` | — | Reject any managed-reference state change after confirmation. |
| `_remove_reference_skill` | `(dry_run: bool = False, *, plan: tuple[_ReferenceSkillInspection, ...] \| None = None) -> int` | — | Remove installed wiki-reference skill copies, but only exact-current ones. |
| `_runtime_artifact_paths` | `(wiki_dir: Path) -> tuple[Path, ...]` | — | Return unique runtime paths, including the resolved local config path. |
| `_preflight_runtime_artifacts` | `(wiki_dir: Path, *, wiki_removal: bool = False, preserved_reference_roots: tuple[Path, ...] = ()) -> tuple[_RuntimeArtifactInspection, ...]` | — | Classify present runtime paths before any uninstall mutation. |
| `_validate_runtime_plan` | `(plan: tuple[_RuntimeArtifactInspection, ...], wiki_dir: Path, *, wiki_removal: bool = False, preserved_reference_roots: tuple[Path, ...] = ()) -> None` | — | Reject runtime path changes after the uninstall preview. |
| `_remove_runtime_artifacts` | `(wiki_dir: Path, dry_run: bool = False, *, plan: tuple[_RuntimeArtifactInspection, ...] \| None = None, wiki_removal: bool = False, preserved_reference_roots: tuple[Path, ...] = ()) -> int` | — | Remove local runtime artifacts created by llm-wiki. |
| `_preflight_ci_workflow` | `(path: Path) -> _CiWorkflowInspection` | — | Capture dedicated CI workflow ownership for the uninstall preview. |
| `_remove_ci_workflow` | `(dry_run: bool = False, *, plan: _CiWorkflowInspection) -> int` | — | Remove the dedicated CI workflow only from its previewed checksum. |
| `run` | `(args)` | — | — |

# drift_check Module

**Path:** `src/llm_wiki_cli/services/drift_check.py`

## Description

Local drift checks over pinned Git objects, without write or PR authority.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `change_selection`, `helper_cache` |
| `.drift_content` | `verify_generated_content` |
| `.drift_dependencies` | `compare_dependencies` |
| `.drift_evidence` | `Collector` |
| `.drift_facts` | `RuleFacts` |
| `.drift_openapi` | `compare_openapi` |
| `.drift_ownership` | `_structural` |
| `.drift_python` | `compare_python` |
| `.drift_render` | `render_drift_reports` |
| `.drift_report` | `build_drift_report` |
| `.drift_snapshots` | `DriftSnapshotError`, `DriftSnapshots`, `open_drift_snapshots` |
| `.extractor_helpers` | `HELPER_CACHE_DIRNAME`, `SUPPORTED_HELPERS` |
| `.sync_service` | `SyncCheckRequest`, `SyncRequestError`, `sync_check_request_from_args` |
| `.team` | `TEAM_CONFIG_PATH`, `TeamConfigError`, `accepted_ownership` |
| `__future__` | `annotations` |
| `dataclasses` | `replace` |
| `llm_wiki_engine.knowledge_evidence` | `hash_json` |
| `llm_wiki_engine.source_selection` | `locate_exact_repository_path` |
| `llm_wiki_engine.sync_manifest` | `MANIFEST_FILENAME` |
| `os` | `os` |
| `pathlib` | `Path` |
| `shutil` | `shutil` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src"]
    n1["src/llm_wiki_cli/services/drift_check.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/drift_check.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `src` (1) |
| Outbound | `src` (18) |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_repository` | `() -> Path` | — | — |
| `_root_path` | `(root: Path, value: str \| Path) -> str` | — | — |
| `_trusted_helpers` | `(root: Path, requested: str \| Path \| None)` | — | — |
| `_comparison` | `(selection, wiki: str, mode: str, baseline: str, *, snapshots = None) -> dict` | — | — |
| `_report` | `(comparison: dict, facts, rules, findings, *, limitations = ()) -> dict` | — | — |
| `_gap` | `(rule: str, origin: str, reason: str, remedy: str) -> RuleFacts` | — | — |
| `_local_policy` | `(snapshots, wiki: str) -> tuple[RuleFacts, list[dict]]` | — | — |
| `_manifest_present` | `(endpoint, wiki: str) -> bool` | — | — |
| `_preview_finding` | `(rule, entity, source, before, after, *, remark)` | — | — |
| `_preview_inputs` | `(snapshots, selection)` | — | — |
| `_preview_source_facts` | `(snapshots, selection)` | — | — |
| `_preview` | `(snapshots, selection, wiki, policy, findings, *, missing, head_present)` | — | — |
| `_current_wiki_evidence` | `(snapshots, wiki)` | — | — |
| `_verify_without_historical_manifest` | `(snapshots, selection, wiki, policy, findings)` | — | Report original source evidence and a separately qualified head inspection. |
| `_verify` | `(snapshots, selection, wiki, mode, *, source_only: bool)` | — | — |
| `check_sync` | `(request: SyncCheckRequest) -> dict` | — | Produce a deterministic report after both private endpoint trees recheck. |
| `run_check_cli` | `(args) -> None` | — | Validate options before analysis, then emit only the selected report. |

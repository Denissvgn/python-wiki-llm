# capability_diagnostics Module

**Path:** `src/llm_wiki_cli/services/capability_diagnostics.py`

## Description

Inspects selected languages, available tool executables, prepared helpers,
unsupported inputs, and installed plugin metadata. Reports provider states and
explicit preparation or validation commands without downloading helpers or
loading project plugin code. The v2 doctor combines these diagnostics with the
existing health report; text output includes failure reasons and shell-labelled,
quoted commands, while JSON retains structured argument lists.

Each provider explains its missing prerequisite, available commands, and next
step. Blocked reports include a recheck command that preserves the source,
wiki, selection, and helper-cache settings. A prepared TypeScript helper that
lacks Node.js requires runtime setup without rebuilding the helper. Tool
overrides follow the same resolution rules as explicit preparation.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `extractor_helpers`, `plugins` |
| `..extractors.common` | `LANGUAGE_EXTENSIONS` |
| `.doctor_service` | `build_doctor_report`, `_render_doctor_payload` |
| `.helper_cache` | `_profile_slots`, `cache_roots`, `preparation_cache_root`, `cache_roots` |
| `.source_snapshot` | `build_source_snapshot` |
| `__future__` | `annotations` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.path_policy` | `validate_source_root` |
| `llm_wiki_engine.paths` | `render_shell_command` |
| `os` | `os` |
| `pathlib` | `Path` |
| `shutil` | `shutil` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/commands/doctor_cmd.py"]
    n1["src/llm_wiki_cli/extractors/common.py"]
    n2["src/llm_wiki_cli/services/capability_diagnostics.py"]
    n3["src/llm_wiki_cli/services/doctor_service.py"]
    n4["src/llm_wiki_cli/services/extractor_helpers.py"]
    n5["src/llm_wiki_cli/services/helper_cache.py"]
    n6["src/llm_wiki_cli/services/plugins.py"]
    n7["src/llm_wiki_cli/services/source_snapshot.py"]
    n8["src/llm_wiki_engine/layout.py"]
    n9["src/llm_wiki_engine/path_policy.py"]
    n10["src/llm_wiki_engine/paths.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n10
    n1 --> n9
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n2 --> n10
    n4 --> n5
    n4 --> n10
    n5 --> n4
    n7 --> n1
    n7 --> n9
    n9 --> n8
    click n0 "../modules/doctor_cmd.md"
    click n1 "../modules/common.md"
    click n2 "../modules/capability_diagnostics.md"
    click n3 "../modules/doctor_service.md"
    click n4 "../modules/extractor_helpers.md"
    click n5 "../modules/helper_cache.md"
    click n6 "../modules/plugins.md"
    click n7 "../modules/source_snapshot.md"
    click n8 "../modules/layout.md"
    click n9 "../modules/path_policy.md"
    click n10 "../modules/paths.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [doctor_cmd](../modules/doctor_cmd.md) |
| Outbound | [common](../modules/common.md) |
| Outbound | [doctor_service](../modules/doctor_service.md) |
| Outbound | [extractor_helpers](../modules/extractor_helpers.md) |
| Outbound | [helper_cache](../modules/helper_cache.md) |
| Outbound | [plugins](../modules/plugins.md) |
| Outbound | [source_snapshot](../modules/source_snapshot.md) |
| Outbound | [layout](../modules/layout.md) |
| Outbound | [path_policy](../modules/path_policy.md) |
| Outbound | [paths](../modules/paths.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `build_capability_diagnostics` | `(src_dir = '.', *, helper_cache_dir = None, source_selection = None, allow_external_src = False, include_tests = None)` | — | — |
| `build_capability_doctor` | `(wiki_dir = DEFAULT_LAYOUT.wiki_dir, src_dir = '.', **kwargs)` | — | — |
| `render_capability_doctor` | `(report)` | — | — |

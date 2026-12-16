# SyncManifestError

**Location:** `src/llm_wiki_engine/sync_manifest.py:67`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [sync_manifest](../modules/sync_manifest.md)

## Description

Field-specific validation failure for decoded manifest state.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(field: str, message: str, *, code: str \| None = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncManifestError (src/llm_wiki_engine/sync_manifest.py)"]
    n1["ValueError"]
    n2["src/llm_wiki_cli/commands/team_cmd.py"]
    n3["src/llm_wiki_cli/services/bootstrap_runtime.py"]
    n4["src/llm_wiki_cli/services/ci_installer.py"]
    n5["src/llm_wiki_cli/services/documentation_wiki_input.py"]
    n6["lookup_gap (src/llm_wiki_cli/services/drift_lookups.py)"]
    n7["src/llm_wiki_cli/services/knowledge_generation.py"]
    n8["src/llm_wiki_cli/services/lint_service.py"]
    n9["src/llm_wiki_cli/services/team.py"]
    n10["src/llm_wiki_engine/knowledge_artifacts.py"]
    n11["src/llm_wiki_engine/knowledge_loader.py"]
    n12["src/llm_wiki_engine/query_request_format.py"]
    n13["src/llm_wiki_engine/source_retirement.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/sync_manifest.md"
    click n2 "../modules/team_cmd.md"
    click n3 "../modules/bootstrap_runtime.md"
    click n4 "../modules/ci_installer.md"
    click n5 "../modules/documentation_wiki_input.md"
    click n6 "../modules/drift_lookups.md"
    click n7 "../modules/knowledge_generation.md"
    click n8 "../modules/lint_service.md"
    click n9 "../modules/team.md"
    click n10 "../modules/knowledge_artifacts.md"
    click n11 "../modules/knowledge_loader.md"
    click n12 "../modules/query_request_format.md"
    click n13 "../modules/source_retirement.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sync_manifest](../modules/sync_manifest.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `team_cmd` | import | [team_cmd](../modules/team_cmd.md) | — |
| `bootstrap_runtime` | import | [bootstrap_runtime](../modules/bootstrap_runtime.md) | — |
| `ci_installer` | import | [ci_installer](../modules/ci_installer.md) | — |
| `documentation_wiki_input` | import | [documentation_wiki_input](../modules/documentation_wiki_input.md) | — |
| `lookup_gap` | type_reference | [drift_lookups](../modules/drift_lookups.md) | — |
| `knowledge_generation` | import | [knowledge_generation](../modules/knowledge_generation.md) | — |
| `lint_service` | import | [lint_service](../modules/lint_service.md) | — |
| `team` | import | [team](../modules/team.md) | — |
| `knowledge_artifacts` | import | [knowledge_artifacts](../modules/knowledge_artifacts.md) | — |
| `knowledge_loader` | import | [knowledge_loader](../modules/knowledge_loader.md) | — |
| `query_request_format` | import | [query_request_format](../modules/query_request_format.md) | — |
| `source_retirement` | import | [source_retirement](../modules/source_retirement.md) | — |

> References: showing 12 of 38 logical references; 26 omitted by the 12-row generated summary limit.

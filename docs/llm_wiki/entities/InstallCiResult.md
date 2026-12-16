# InstallCiResult

**Location:** `src/llm_wiki_cli/services/ci_installer.py:113`
**Kind:** Class
**Bases:** —
**Module:** [ci_installer](../modules/ci_installer.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Outcome of one workflow installation attempt.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `path` | `Path` | *required* | — |
| `operation` | `str` | *required* | — |
| `action_ref` | `str` | *required* | — |
| `dry_run` | `bool` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `changed` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["InstallCiResult (src/llm_wiki_cli/services/ci_installer.py)"]
    n1["src/llm_wiki_cli/api.py"]
    n2["_install_workflow (src/llm_wiki_cli/services/ci_installer.py)"]
    n3["install_ci_workflow (src/llm_wiki_cli/services/ci_installer.py)"]
    n4["install_documentation_ci_workflow (src/llm_wiki_cli/services/ci_installer.py)"]
    n5["install_drift_ci_workflow (src/llm_wiki_cli/services/ci_installer.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/ci_installer.md"
    click n1 "../modules/api.md"
    click n2 "../modules/ci_installer.md"
    click n3 "../modules/ci_installer.md"
    click n4 "../modules/ci_installer.md"
    click n5 "../modules/ci_installer.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [ci_installer](../modules/ci_installer.md) | 1 | `action_ref`, `dry_run`, `operation`, `path` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `api` | import | [api](../modules/api.md) | — |
| `_install_workflow` | call | [ci_installer](../modules/ci_installer.md) | 2 |
| `_install_workflow` | type_reference | [ci_installer](../modules/ci_installer.md) | — |
| `install_ci_workflow` | type_reference | [ci_installer](../modules/ci_installer.md) | — |
| `install_documentation_ci_workflow` | type_reference | [ci_installer](../modules/ci_installer.md) | — |
| `install_drift_ci_workflow` | type_reference | [ci_installer](../modules/ci_installer.md) | — |

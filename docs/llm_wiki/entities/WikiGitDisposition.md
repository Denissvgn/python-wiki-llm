# WikiGitDisposition

**Location:** `src/llm_wiki_cli/services/wiki_git_policy.py:44`
**Kind:** Enum
**Bases:** `str`, `Enum`
**Module:** [wiki_git_policy](../modules/wiki_git_policy.md)

## Description

Whether Git permits wiki handoff instructions for a path.

## Attributes

| Name | Declared value | Description |
|------|-------|-------------|
| `INCLUDED` | `'included'` | — |
| `IGNORED` | `'ignored'` | — |
| `INDETERMINATE` | `'indeterminate'` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WikiGitDisposition (src/llm_wiki_cli/services/wiki_git_policy.py)"]
    n1["Enum"]
    n2["str"]
    n3["src/llm_wiki_cli/commands/generate_prompt_cmd.py"]
    n4["src/llm_wiki_cli/services/wiki_git_delivery.py"]
    n0 --> n1
    n0 --> n2
    n3 --> n0
    n4 --> n0
    click n0 "../modules/wiki_git_policy.md"
    click n3 "../modules/generate_prompt_cmd.md"
    click n4 "../modules/wiki_git_delivery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_git_policy](../modules/wiki_git_policy.md) | 0 | `IGNORED`, `INCLUDED`, `INDETERMINATE` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Enum` | — |
| Base | `str` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `generate_prompt_cmd` | import | [generate_prompt_cmd](../modules/generate_prompt_cmd.md) | — |
| `wiki_git_delivery` | import | [wiki_git_delivery](../modules/wiki_git_delivery.md) | — |

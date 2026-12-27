# ModuleRetirementPlan

**Location:** `src/llm_wiki_cli/services/module_retirement.py:102`
**Kind:** Class
**Bases:** —
**Module:** [module_retirement](../modules/module_retirement.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Potential removals and retained pages, independent of write permission.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `candidates` | `dict[str, tuple[str, str]]` | `field(default_factory=dict)` | — |
| `edited` | `int` | `0` | — |
| `unverified` | `int` | `0` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModuleRetirementPlan (src/llm_wiki_cli/services/module_retirement.py)"]
    n1["plan (src/llm_wiki_cli/services/module_retirement.py)"]
    n1 --> n0
    click n0 "../modules/module_retirement.md"
    click n1 "../modules/module_retirement.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [module_retirement](../modules/module_retirement.md) | 0 | `candidates`, `edited`, `unverified` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `plan` | call | [module_retirement](../modules/module_retirement.md) | 3 |
| `plan` | type_reference | [module_retirement](../modules/module_retirement.md) | — |

# SectionContinuation

**Location:** `src/llm_wiki_cli/services/drift_sections.py:506`
**Kind:** Class
**Bases:** —
**Module:** [drift_sections](../modules/drift_sections.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Single-use, in-process cursor. Never accept serialized state as evidence.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `binding` | `str` | *required* | — |
| `offset` | `int` | *required* | — |
| `_run` | `_SectionRun` | `field(repr=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SectionContinuation (src/llm_wiki_cli/services/drift_sections.py)"]
    n1["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_sections](../modules/drift_sections.md) | 0 | `_run`, `binding`, `offset` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `discover_sections` | call | [drift_sections](../modules/drift_sections.md) | 1 |
| `discover_sections` | type_reference | [drift_sections](../modules/drift_sections.md) | — |

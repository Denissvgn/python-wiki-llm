# _SectionRun

**Location:** `src/llm_wiki_cli/services/drift_sections.py:554`
**Kind:** Class
**Bases:** —
**Module:** [drift_sections](../modules/drift_sections.md)

## Description

Advance the source selector cursor only after its whole join succeeds.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(owners: _Owners, budget: SectionBudget, paths: tuple[str, ...], binding: str)` | — | — |
| `advance` | `(rule: str, request: Collector, page_size: int) -> None` | — | — |
| `finish` | `(rule: str, request: Collector) -> SectionDiscovery` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_SectionRun (src/llm_wiki_cli/services/drift_sections.py)"]
    n1["discover_sections (src/llm_wiki_cli/services/drift_sections.py)"]
    n1 --> n0
    click n0 "../modules/drift_sections.md"
    click n1 "../modules/drift_sections.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_sections](../modules/drift_sections.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `discover_sections` | call | [drift_sections](../modules/drift_sections.md) | 1 |

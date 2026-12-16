# DriftRenderings

**Location:** `src/llm_wiki_cli/services/drift_render.py:40`
**Kind:** Class
**Bases:** —
**Module:** [drift_render](../modules/drift_render.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Delivery formats and the exit to use after writing the selected output.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `json` | `str` | *required* | — |
| `markdown` | `str` | *required* | — |
| `annotations` | `str` | *required* | — |
| `decision` | `str` | *required* | — |
| `exit_code` | `int` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DriftRenderings (src/llm_wiki_cli/services/drift_render.py)"]
    n1["render_drift_reports (src/llm_wiki_cli/services/drift_render.py)"]
    n1 --> n0
    click n0 "../modules/drift_render.md"
    click n1 "../modules/drift_render.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_render](../modules/drift_render.md) | 0 | `annotations`, `decision`, `exit_code`, `json`, `markdown` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `render_drift_reports` | call | [drift_render](../modules/drift_render.md) | 1 |
| `render_drift_reports` | type_reference | [drift_render](../modules/drift_render.md) | — |

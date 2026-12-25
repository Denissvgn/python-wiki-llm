# ViewProjection

**Location:** `src/llm_wiki_cli/services/drift_view_projection.py:60`
**Kind:** Class
**Bases:** —
**Module:** [drift_view_projection](../modules/drift_view_projection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `ViewProjection` in `src/llm_wiki_cli/services/drift_view_projection.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `pages` | `Mapping[str, str]` | *required* | — |
| `evidence` | `RuleFacts` | *required* | — |
| `excluded_headings` | `frozenset[str]` | *required* | — |
| `active` | `frozenset[str] \| None` | *required* | — |
| `infrastructure` | `tuple[ViewPage, ...]` | `()` | — |
| `departed` | `tuple[ViewPage, ...]` | `()` | — |
| `enumerated` | `frozenset[PageKind]` | `frozenset()` | — |
| `occupied` | `frozenset[str]` | `frozenset()` | — |
| `index_omissions` | `Mapping[str, frozenset[str]]` | `field(default_factory=dict)` | — |
| `flow_verification` | `Mapping[str, FlowVerification]` | `field(default_factory=dict)` | — |
| `analysis` | `tuple[RuleFacts, ...]` | `()` | — |
| `standing` | `frozenset[str]` | `frozenset()` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `proves_absent` | `(kind: PageKind, path: str) -> bool` | — | A missing projection alone cannot prove a destination was retired. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ViewProjection (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n1["src/llm_wiki_cli/services/drift_content.py"]
    n2["project_views (src/llm_wiki_cli/services/drift_view_projection.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_view_projection.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_view_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_view_projection](../modules/drift_view_projection.md) | 1 | `active`, `analysis`, `departed`, `enumerated`, `evidence`, `excluded_headings`, `flow_verification`, `index_omissions`, `infrastructure`, `occupied`, `pages`, `standing` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drift_content` | import | [drift_content](../modules/drift_content.md) | — |
| `project_views` | type_reference | [drift_view_projection](../modules/drift_view_projection.md) | — |

# SyncBasis

**Location:** `src/llm_wiki_cli/services/drift_projection.py:55`
**Kind:** Class
**Bases:** —
**Module:** [drift_projection](../modules/drift_projection.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Where a sync of one commit takes the text of its source pages from.

It writes the pages of a source anew if the committed manifest records
another content or another page name for it. An origin names the earlier
page or the earlier source of a rendering whose text it carries over. A
fresh page takes over nothing. The text that has its name now belongs to
another declaration, whose page makes room.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `rewritten` | `frozenset[str]` | `frozenset()` | — |
| `origins` | `Mapping[str, PageTransition]` | `field(default_factory=dict)` | — |
| `fresh` | `frozenset[str]` | `frozenset()` | — |
| `pages` | `frozenset[str] \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SyncBasis (src/llm_wiki_cli/services/drift_projection.py)"]
    n1["_inspect_content (src/llm_wiki_cli/services/drift_content.py)"]
    n2["sync_basis (src/llm_wiki_cli/services/drift_projection.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/drift_projection.md"
    click n1 "../modules/drift_content.md"
    click n2 "../modules/drift_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_projection](../modules/drift_projection.md) | 0 | `fresh`, `origins`, `pages`, `rewritten` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_inspect_content` | type_reference | [drift_content](../modules/drift_content.md) | — |
| `sync_basis` | call | [drift_projection](../modules/drift_projection.md) | 3 |
| `sync_basis` | type_reference | [drift_projection](../modules/drift_projection.md) | — |

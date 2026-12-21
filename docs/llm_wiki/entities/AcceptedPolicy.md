# AcceptedPolicy

**Location:** `src/llm_wiki_cli/services/drift_ownership.py:93`
**Kind:** Class
**Bases:** —
**Module:** [drift_ownership](../modules/drift_ownership.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Host grants and rule inputs at the actual target tip, never the PR head.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `repository_id` | `str` | *required* | — |
| `tip_sha` | `str` | *required* | — |
| `wiki_dir` | `str` | *required* | — |
| `source_root` | `str` | `'.'` | — |
| `writer_ids` | `tuple[str, ...]` | `()` | — |
| `topics` | `tuple[NarrativeTopic, ...]` | `()` | — |
| `reviews` | `tuple[AcceptedReview, ...]` | `()` | — |
| `public_api` | `tuple[PythonExport, ...]` | `()` | — |
| `boundaries` | `tuple[tuple[str, str], ...]` | `()` | — |
| `manifests` | `tuple[str, ...]` | `()` | — |
| `lockfiles` | `tuple[str, ...]` | `()` | — |
| `required_analysis` | `tuple[str, ...]` | `()` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AcceptedPolicy (src/llm_wiki_cli/services/drift_ownership.py)"]
    n1["_authority (src/llm_wiki_cli/services/drift_ownership.py)"]
    n2["_narratives (src/llm_wiki_cli/services/drift_ownership.py)"]
    n3["evaluate_ownership (src/llm_wiki_cli/services/drift_ownership.py)"]
    n4["src/llm_wiki_cli/services/large_draft_preview.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/drift_ownership.md"
    click n1 "../modules/drift_ownership.md"
    click n2 "../modules/drift_ownership.md"
    click n3 "../modules/drift_ownership.md"
    click n4 "../modules/large_draft_preview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [drift_ownership](../modules/drift_ownership.md) | 1 | `boundaries`, `lockfiles`, `manifests`, `public_api`, `repository_id`, `required_analysis`, `reviews`, `source_root`, `tip_sha`, `topics`, `wiki_dir`, `writer_ids` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_authority` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `_narratives` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `evaluate_ownership` | type_reference | [drift_ownership](../modules/drift_ownership.md) | — |
| `large_draft_preview` | import | [large_draft_preview](../modules/large_draft_preview.md) | — |

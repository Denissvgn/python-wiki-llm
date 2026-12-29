# Automatic

**Location:** `src/llm_wiki_cli/services/wiki_commits.py:58`
**Kind:** Class
**Bases:** —
**Module:** [wiki_commits](../modules/wiki_commits.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What Git makes of the wiki in a merge, before anybody has edited it. All versions are identities of Git.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `results` | `tuple[Mapping[str, str], ...]` | `()` | — |
| `conflicts` | `Mapping[str, Mapping[str, str]]` | `field(default_factory=dict)` | — |
| `marked` | `Mapping[str, tuple[str, ...]]` | `field(default_factory=dict)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `result` | `(name: str) -> frozenset[str]` | — | — |
| `versions` | `(name: str) -> frozenset[str]` | — | Return the result for a page, and in a conflict also what somebody can take. For a renamed file, this is not what the branches have. |
| `is_open` | `(name: str, text: str) -> bool` | — | Whether a file has the conflicts as Git has left them. The names in its marks can be others. |
| `is_choice` | `(name: str) -> bool` | — | Whether Git has asked which of two versions of a page is right. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Automatic (src/llm_wiki_cli/services/wiki_commits.py)"]
    n1["WikiCommits._repeated (src/llm_wiki_cli/services/wiki_commits.py)"]
    n2["WikiCommits.automatic (src/llm_wiki_cli/services/wiki_commits.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/wiki_commits.md"
    click n1 "../modules/wiki_commits.md"
    click n2 "../modules/wiki_commits.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_commits](../modules/wiki_commits.md) | 4 | `conflicts`, `marked`, `results` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `WikiCommits._repeated` | call | [wiki_commits](../modules/wiki_commits.md) | 1 |
| `WikiCommits._repeated` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `WikiCommits.automatic` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |

# Change

**Location:** `src/llm_wiki_cli/services/wiki_commits.py:101`
**Kind:** Class
**Bases:** `NamedTuple`
**Module:** [wiki_commits](../modules/wiki_commits.md)

## Description

What a commit has made of a file.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `commit` | `str` | *required* | — |
| `before` | `tuple[str \| None, ...]` | *required* | — |
| `after` | `str \| None` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Change (src/llm_wiki_cli/services/wiki_commits.py)"]
    n1["NamedTuple"]
    n2["WikiCommits._changes (src/llm_wiki_cli/services/wiki_commits.py)"]
    n3["WikiCommits._has_edited (src/llm_wiki_cli/services/wiki_commits.py)"]
    n4["WikiCommits._made (src/llm_wiki_cli/services/wiki_commits.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/wiki_commits.md"
    click n2 "../modules/wiki_commits.md"
    click n3 "../modules/wiki_commits.md"
    click n4 "../modules/wiki_commits.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_commits](../modules/wiki_commits.md) | 0 | `after`, `before`, `commit` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NamedTuple` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `WikiCommits._changes` | call | [wiki_commits](../modules/wiki_commits.md) | 1 |
| `WikiCommits._changes` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `WikiCommits._has_edited` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `WikiCommits._made` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |

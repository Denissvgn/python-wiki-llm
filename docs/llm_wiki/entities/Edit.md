# Edit

**Location:** `src/llm_wiki_cli/services/wiki_commits.py:93`
**Kind:** Class
**Bases:** `NamedTuple`
**Module:** [wiki_commits](../modules/wiki_commits.md)

## Description

What somebody has made of a file after a merge.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `before` | `bytes \| None` | *required* | — |
| `after` | `bytes \| None` | *required* | — |
| `commit` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Edit (src/llm_wiki_cli/services/wiki_commits.py)"]
    n1["NamedTuple"]
    n2["Sides.edits (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["WikiCommits.edits (src/llm_wiki_cli/services/wiki_commits.py)"]
    n4["_generated_before (src/llm_wiki_cli/services/wiki_merge.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/wiki_commits.md"
    click n2 "../modules/merged_pages.md"
    click n3 "../modules/wiki_commits.md"
    click n4 "../modules/wiki_merge.md"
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
| `Sides.edits` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `WikiCommits.edits` | call | [wiki_commits](../modules/wiki_commits.md) | 2 |
| `WikiCommits.edits` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `_generated_before` | type_reference | [wiki_merge](../modules/wiki_merge.md) | — |

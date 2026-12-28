# Commit

**Location:** `src/llm_wiki_cli/services/wiki_commits.py:81`
**Kind:** Class
**Bases:** `NamedTuple`
**Module:** [wiki_commits](../modules/wiki_commits.md)

## Description

_Auto-generated from `Commit` in `src/llm_wiki_cli/services/wiki_commits.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `commit` | `str` | *required* | — |
| `parents` | `tuple[str, ...]` | *required* | — |
| `committed` | `int` | *required* | — |
| `authored` | `int` | *required* | — |
| `author` | `str` | *required* | — |
| `title` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Commit (src/llm_wiki_cli/services/wiki_commits.py)"]
    n1["NamedTuple"]
    n2["src/llm_wiki_cli/services/unfinished_merges.py"]
    n3["_damaged_objects (src/llm_wiki_cli/services/wiki_commits.py)"]
    n4["_removed_objects (src/llm_wiki_cli/services/wiki_commits.py)"]
    n5["_stored_objects (src/llm_wiki_cli/services/wiki_commits.py)"]
    n6["last_state_files (src/llm_wiki_cli/services/wiki_commits.py)"]
    n7["lost_state_files (src/llm_wiki_cli/services/wiki_commits.py)"]
    n8["state_files (src/llm_wiki_cli/services/wiki_commits.py)"]
    n9["WikiCommits.history (src/llm_wiki_cli/services/wiki_commits.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/wiki_commits.md"
    click n2 "../modules/unfinished_merges.md"
    click n3 "../modules/wiki_commits.md"
    click n4 "../modules/wiki_commits.md"
    click n5 "../modules/wiki_commits.md"
    click n6 "../modules/wiki_commits.md"
    click n7 "../modules/wiki_commits.md"
    click n8 "../modules/wiki_commits.md"
    click n9 "../modules/wiki_commits.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_commits](../modules/wiki_commits.md) | 0 | `author`, `authored`, `commit`, `committed`, `parents`, `title` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NamedTuple` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `unfinished_merges` | import | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_damaged_objects` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `_removed_objects` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `_stored_objects` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `last_state_files` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `lost_state_files` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `state_files` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |
| `WikiCommits.history` | call | [wiki_commits](../modules/wiki_commits.md) | 1 |
| `WikiCommits.history` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |

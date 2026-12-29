# _Search

**Location:** `src/llm_wiki_cli/services/unfinished_merges.py:187`
**Kind:** Class
**Bases:** —
**Module:** [unfinished_merges](../modules/unfinished_merges.md)

## Description

Follow the history back to the last states that nobody has combined yet.

The commits since the last state of the wiki are read at once. From the
oldest one on, each of them has what its parents have, unless it brings a
new state or something from another branch.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(commits: WikiCommits)` | — | — |
| `current` | `(head: str, operation: Merge \| None) -> _Found` | — | Return what the wiki has at the moment, also from an open merge. |
| `found` | `(commit: str) -> _Found` | — | Return what the history of a commit has. |
| `_read` | `(commit: str, last: str) -> None` | — | — |
| `_read_versions` | `(commits: Iterable[str]) -> None` | — | — |
| `_version` | `(commit: str) -> str \| None` | — | — |
| `_actions` | `() -> list[tuple[str, str]]` | `@cached_property` | What Git has done last in this copy of the repository, the latest action first, each with the commit after it. |
| `_written` | `() -> dict[str, bool]` | `@cached_property` | Tell for the latest commits whether somebody has written them here, or Git has copied them. The log has nothing about others. |
| `_rebases` | `() -> list[Merge]` | `@cached_property` | The branches of the last finished rebases, the latest one first. Only the log of this copy of the repository names them. |
| `_without_known` | `(merge: Merge) -> Merge \| None` | — | Leave out what the new base of a rebased branch has already, for example after a pull request with the same commits. Git has skipped them. |
| `_find_copies` | `(rows: Sequence[Commit]) -> None` | — | Find what somebody has picked from other branches, or has rebased. |
| `_original` | `(copy: Commit, rows: list[Commit]) -> Commit \| None` | — | Choose the commit that somebody has picked or rebased. |
| `_bits` | `(parents: Iterable[str]) -> int` | — | Return some commits with everything before them, as far as it has been read. Each commit is one bit. |
| `_decided` | `(row: Commit, last: str) -> _Found` | — | — |
| `_can_take_a_branch` | `(row: Commit) -> bool` | — | Whether a commit has only changed the wiki. Then it can have the one of a branch that somebody has squashed or picked before. |
| `_is_synced` | `(commit: str, sources: Iterable[str]) -> bool` | — | Whether somebody has run a sync before the result of a merge has become a commit, instead of taking a state from its ``sources``. |
| `_is_damaged` | `(commit: str) -> bool` | — | Whether Git has mixed the manifests of two branches. |
| `_state` | `(found: _Found) -> str \| None` | — | — |
| `_join` | `(merge: Merge, ours: _Found, theirs: _Found) -> _Found` | — | Put together what two branches have. |
| `_latest` | `(ours: _Found, theirs: _Found) -> _Found \| None` | — | Return which of two states includes the other one, unless each branch has one of its own. |
| `_with_copy` | `(step: Merge, before: _Found) -> _Found \| None` | — | Add what a copied commit has brought, together with those that Git has copied right before it. Return nothing if it is no state. |
| `_is_copy` | `(step: Merge) -> bool` | — | Whether a commit has the same change as another one with the same author and time. Several people can use one name. |
| `_with_steps` | `(found: _Found) -> _Found \| None` | — | Add the single commits that a rebase has copied. Return nothing if a sync has run in between, because it has combined some of them. |
| `_with_changed_rebase` | `(head: str, found: _Found) -> _Found` | — | Add a rebased branch if somebody has changed its last commit since then, or has put all of them together. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Search (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n1["unfinished_merges (src/llm_wiki_cli/services/unfinished_merges.py)"]
    n1 --> n0
    click n0 "../modules/unfinished_merges.md"
    click n1 "../modules/unfinished_merges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [unfinished_merges](../modules/unfinished_merges.md) | 24 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `unfinished_merges` | call | [unfinished_merges](../modules/unfinished_merges.md) | 1 |

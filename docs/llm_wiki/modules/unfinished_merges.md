# unfinished_merges Module

**Path:** `src/llm_wiki_cli/services/unfinished_merges.py`

## Description

Merges of two states of a wiki that no sync has combined yet.

Both branches have run a sync since they parted, and the merge keeps the index
of one of them. Until the next sync writes a new one, the wiki can have pages,
texts and confirmations that this index does not know. If only one branch has
run a sync, as for an ordinary pull request, there is nothing to combine.

## Imports

| Source | Symbols |
|--------|---------|
| `.wiki_commits` | `Commit`, `WikiCommits` |
| `__future__` | `annotations` |
| `collections.abc` | `Iterable`, `Iterator`, `Sequence` |
| `dataclasses` | `dataclass`, `replace` |
| `functools` | `cached_property` |
| `llm_wiki_engine.layout` | `DEFAULT_LAYOUT` |
| `llm_wiki_engine.sync_manifest` | `MANIFEST_FILENAME` |
| `re` | `re` |
| `typing` | `TYPE_CHECKING` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["src/llm_wiki_cli/services/merged_pages.py"]
    n1["src/llm_wiki_cli/services/unfinished_merges.py"]
    n2["src/llm_wiki_cli/services/wiki_commits.py"]
    n3["src/llm_wiki_cli/services/wiki_merge.py"]
    n4["src/llm_wiki_engine/layout.py"]
    n5["src/llm_wiki_engine/sync_manifest.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n5
    n1 --> n2
    n1 --> n4
    n1 --> n5
    n2 --> n1
    n2 --> n4
    n2 --> n5
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n5 --> n4
    click n0 "../modules/merged_pages.md"
    click n1 "../modules/unfinished_merges.md"
    click n2 "../modules/wiki_commits.md"
    click n3 "../modules/wiki_merge.md"
    click n4 "../modules/layout.md"
    click n5 "../modules/sync_manifest.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [merged_pages](../modules/merged_pages.md) |
| Inbound | [wiki_commits](../modules/wiki_commits.md) |
| Inbound | [wiki_merge](../modules/wiki_merge.md) |
| Outbound | [wiki_commits](../modules/wiki_commits.md) |
| Outbound | [layout](../modules/layout.md) |
| Outbound | [sync_manifest](../modules/sync_manifest.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Merge](../entities/Merge.md) | 35 | — | Two branches that Git combines, or has combined. |
| [Branch](../entities/Branch.md) | 57 | — | One of the branches that a sync has to combine. |
| [_Found](../entities/unfinished_merges_Found.md) | 177 | — | What the history of a commit has: one state of the wiki, or several ones that nobody has combined yet. |
| [_Search](../entities/unfinished_merges_Search.md) | 187 | — | Follow the history back to the last states that nobody has combined yet. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `open_operation` | `(commits: WikiCommits) -> Merge \| None` | — | Return what Git is combining at the moment, whatever the branches have done with the wiki. |
| `unfinished_merges` | `(commits: WikiCommits) -> tuple[tuple[Merge, ...], tuple[Branch, ...]]` | — | Return the merges whose states no sync has combined yet, the latest one first, and their branches. |
| `commits_with_states` | `(merges: Iterable[Merge]) -> Iterator[str]` | — | Yield the commits from which the index can come after some merges. In several steps, it can also be one in between. |
| `_is_taken_back` | `(commits: WikiCommits, first: str, branch: Branch) -> bool` | — | Whether somebody has reverted the merge of a branch, so that nothing of it is left. |
| `_is_applied` | `(commits: WikiCommits, merge: Merge) -> bool` | — | Whether somebody has taken over what only the other side has changed. |
| `_pairs` | `(copied: Iterable[Commit], originals: Sequence[Commit]) -> Iterator[tuple[Commit, Commit]]` | — | Yield the commits of a rebased branch with their originals. Both have the same order. |
| `_copy` | `(copy: Commit, original: Commit) -> Merge` | — | Return what Git has combined to copy a commit. |
| `_squashed` | `(commits: WikiCommits, since: Sequence[str]) -> Iterator[Merge]` | — | Yield the squashed branches, if somebody has kept the message of Git. |

# WikiCommits

**Location:** `src/llm_wiki_cli/services/wiki_commits.py:109`
**Kind:** Class
**Bases:** —
**Module:** [wiki_commits](../modules/wiki_commits.md)

## Description

Read files of a wiki as the commits of its repository have them.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(wiki_dir: str \| Path)` | — | — |
| `output` | `(*arguments: str, maximum: int = MAX_EXPANDED_BYTES, input_bytes: bytes \| None = None, missing: bool = False) -> bytes \| None` | — | Return what a Git command says, or nothing if it has found nothing. |
| `is_partial` | `() -> bool` | `@cached_property` | Whether Git has left out files of earlier commits until somebody needs them. A sync does not use the network to get them. |
| `_incomplete` | `() -> KnowledgeStorageError` | — | — |
| `ids` | `(*arguments: str) -> list[str]` | — | — |
| `_places` | `() -> tuple[str, Path] \| None` | `@cached_property` | — |
| `prefix` | `() -> str \| None` | `@property` | The place of the wiki in the repository, or nothing without one. |
| `directory` | `() -> Path \| None` | `@property` | The folder in which Git keeps the state of this working tree. |
| `top` | `() -> Path` | `@property` | The folder of the repository that contains the wiki. |
| `pathspec` | `(name: str) -> str` | — | — |
| `resolve` | `(name: str) -> str \| None` | — | Return the commit with a name, if the repository has it. |
| `head` | `() -> str \| None` | `@cached_property` | Return the current commit. |
| `parents` | `(commit: str) -> list[str]` | — | — |
| `_log_of_all` | `(*arguments: str) -> bytes \| None` | — | Return what ``git log`` finds in everything that the repository still has, also in the commits from before a rebase. |
| `history` | `(*arguments: str, everywhere: bool = False) -> list[Commit]` | — | Return commits as ``git log`` finds them. Each one comes before its parents. |
| `identities` | `(names: Sequence[str]) -> list[str \| None]` | — | Return the identities of many objects at once. |
| `versions_of_wiki` | `(commits: Sequence[str]) -> dict[str, tuple[str \| None, str \| None]]` | — | Return the identities of the manifest and of the whole wiki in many commits. |
| `before` | `(first: str, *others: str) -> tuple[str, ...]` | — | Return the last commits that a branch has in common with the others together. |
| `independent` | `(commits: Iterable[str]) -> set[str]` | — | Return the commits that are not in the history of another one. |
| `last_change` | `(commit: str) -> str \| None` | — | Return the commit that has brought the manifest of this commit. |
| `last_state` | `(commit: str) -> str \| None` | — | Return the commit that has brought the last new state of the wiki. |
| `is_shallow` | `() -> bool` | `@cached_property` | Whether Git does not have the earlier commits, as in the checkout of a CI job. |
| `has_hidden_merge` | `() -> bool` | `@cached_property` | Whether the current commit is a merge, but a shallow clone lacks the two commits before it. |
| `automatic_tree` | `() -> dict[str, str] \| None` | `@cached_property` | Return the identities of all files as Git has merged them before somebody has resolved the conflicts, if this Git keeps them. |
| `is_rebasing` | `() -> bool` | `@property` | — |
| `operation` | `() -> Merge \| None` | `@cached_property` | Return what Git is combining at the moment. |
| `_unfinished` | `() -> tuple[tuple[Merge, ...], tuple[Branch, ...]]` | `@cached_property` | — |
| `_has_two_states` | `() -> bool` | — | Whether both sides of the current merge have brought a state of their own, as far as a clone without earlier folders can tell. |
| `merges` | `() -> tuple[Merge, ...]` | `@property` | Return the merges of several states that no sync has combined yet, the latest one first. |
| `branches` | `() -> tuple[Branch, ...]` | `@property` | Return the branches of these merges in the order in which a sync has to add them. The first one is the current branch. |
| `sides` | `() -> tuple[str, ...]` | `@property` | Return both commits of the latest unfinished merge, ours first. Otherwise, return the current one. |
| `other_states` | `() -> list[tuple[int, SyncManifest, str \| None]]` | — | Return the states that a sync has to combine with the one in the wiki. |
| `open_conflicts` | `() -> tuple[list[str], list[str]]` | — | Return the files with conflict marks, those of the wiki first and then all others of the repository. |
| `_content` | `(path: Path) -> bytes \| None` | — | Read each file only once, so that all decisions fit together. |
| `file` | `(name: str) -> bytes \| None` | — | Return a file of the wiki as it was at the first look at it. |
| `is_unchanged` | `(name: str) -> bool` | — | Whether a file of the wiki is still as it was at the first look at it. |
| `find_recorded` | `(folders: Iterable[str], pages: Set[str]) -> None` | — | Find the files of pages that the index calls otherwise, as in a commit from a system that does not tell upper from lower case. |
| `spelled` | `(name: str) -> str` | — | Return the name that a file of the wiki really has. On some systems, it can differ from the given one in its case. |
| `_write` | `(name: str, data: bytes \| None) -> None` | — | — |
| `write` | `(files: Mapping[str, bytes \| None]) -> None` | — | Write files of the wiki, or remove those without a content, unless somebody has changed one of them or the manifest since the decision about them. |
| `undo` | `() -> None` | — | Give the wiki the files back that it had before ``write``, as far as nobody has changed them since. |
| `is_one_file` | `(name: str, other: str) -> bool` | — | Whether two names stand for the same file here. |
| `is_case_sensitive` | `() -> bool` | `@cached_property` | Whether two names that only differ in case can be two files here. |
| `read` | `(commit: str, name: str) -> bytes \| None` | — | — |
| `_object` | `(name: str) -> bytes \| None` | — | — |
| `_blob` | `(identity: str \| None) -> bytes \| None` | — | Return a text that a commit has. |
| `prepare` | `(versions: Iterable[tuple[str, str]]) -> None` | — | Read many files of commits at once, because each call of Git takes time. |
| `version` | `(name: str, stage: int) -> bytes \| None` | — | Return a file as it was before an open merge (1), or as one of both sides has it (2 and 3). |
| `files` | `(commit: str) -> dict[str, str]` | — | Return the identities of all files that the wiki has in a commit. |
| `pages` | `(commit: str) -> dict[str, str]` | — | Return the identities of the Markdown files that the wiki has in a commit. |
| `git_name` | `(commit: str, page: str) -> str` | — | Return the name that a page of the index has in a commit. |
| `_names_in` | `(commit: str) -> tuple[Mapping[str, str], Set[str]]` | — | Return the names in Git of the pages that the index of a commit calls otherwise, and the files that do not count. |
| `_is_newer` | `(commit: str, name: str, page: str, owner: ManifestPageSource) -> bool` | — | Whether Git has two names for one page, and has only updated the one that the index does not know. |
| `read_page` | `(commit: str, page: str) -> bytes \| None` | — | Return a page by its name in the index of a commit. |
| `recorded_pages` | `(commit: str) -> dict[str, str]` | — | Return the identities of the Markdown files in a commit by the names in its index. |
| `_rows` | `(output: str) -> dict[str, str]` | — | — |
| `tree` | `(commit: str) -> dict[str, str]` | — | Return the identities of all files in a commit. |
| `differences` | `(first: str, second: str) -> dict[str, str \| None]` | — | Return the files of the repository that differ between two commits, with their identity in the second one. |
| `has_version` | `(name: str, identity: str \| None) -> bool` | — | Whether the wiki has this version of a file. Without an identity, it must not have the file. |
| `has_file` | `(path: str, identity: str \| None) -> bool` | — | Whether the working tree has this version of a file of the repository. |
| `is_stored_as` | `(data: bytes, identities: Set[str]) -> bool` | `@staticmethod` | Whether Git stores a text under one of these identities. |
| `changes` | `(name: str, count: int = _EARLIER_COMMITS, *starts: str) -> list[str]` | — | Return the last commits that changed a file, on all sides or before some commits. Git leaves out a branch if its merge has kept nothing of it. |
| `_writers` | `(name: str, count: int) -> Iterator[str]` | — | Yield the last commits that changed a file, first those of this branch and then all that the repository still has. |
| `versions` | `(name: str) -> Iterator[tuple[str, bytes]]` | — | Yield the commits with a version of a file, from the most likely one on. |
| `automatic` | `(merge: Merge) -> Automatic` | — | Return what Git makes of the pages in a merge. |
| `_repeated` | `(merge: Merge) -> Automatic` | — | Repeat a merge without leaving anything in the repository. |
| `_steps` | `() -> dict[str, Merge]` | `@cached_property` | The merges and copied commits on the way to the current one, by their results. |
| `_step` | `(commit: str) -> Merge \| None` | — | Return what Git has combined in a commit, unless a person has made it. |
| `_changes` | `() -> dict[str, list[Change]]` | `@cached_property` | What has happened to the files of the wiki since the first of the unfinished merges, the latest change first. |
| `_made` | `(name: str, identity: str \| None) -> Change \| None` | — | Return the change that a version of a file comes from, unless one of the branches has it already. |
| `_changing` | `() -> frozenset[str]` | `@cached_property` | The commits with these changes. None of the branches has them. |
| `_original` | `(commit: str) -> str \| None` | — | Return the commit that Git has copied, if none of the branches has it. |
| `_is_edit` | `(commit: str) -> bool` | — | Whether somebody has changed single files in a commit. Otherwise, it combines two branches or takes the wiki of one of them. |
| `_has_edited` | `(name: str, change: Change) -> bool` | — | Whether a person has changed a file. Git can also have put the copy of their commit into another file. |
| `_is_edited_now` | `() -> bool` | `@cached_property` | Whether changes that nobody has committed yet are edits as well. In an open merge, Git or the person who resolves it has made them. |
| `edits` | `(name: str) -> Iterator[Edit]` | — | Yield each change of a file that somebody has made since the first of the unfinished merges, the latest one first. |
| `edited_files` | `() -> list[str]` | — | Return the files that somebody has changed in a commit since the first of the unfinished merges. |
| `is_changed_later` | `(name: str) -> bool` | — | Whether a commit after the last merge that has touched a file has changed or removed it, but not the index. |
| `_has_other_name` | `(name: str) -> bool` | — | Whether a file is unchanged under another name that Git has for it, on a system that does not tell upper from lower case. |
| `_names_here` | `() -> dict[str, list[str]]` | `@cached_property` | — |
| `has_no_question` | `(path: str) -> bool` | — | Whether Git has left marks in a page without two versions of it. |
| `is_made_by_git` | `(name: str, now: bytes) -> bool \| None` | — | Whether only Git has changed a page since the first of the unfinished merges, and nobody has edited what it has made. |
| `is_manifest` | `(data: bytes \| None) -> bool` | `@staticmethod` | Whether a manifest has no conflict marks or other damage. |
| `is_same_text` | `(left: bytes \| None, right: bytes \| None) -> bool` | `@staticmethod` | — |
| `has_state` | `(commit: str) -> bool` | — | Whether the wiki has the manifest of a commit. |
| `manifest` | `(commit: str) -> SyncManifest \| None` | — | Return the state of the wiki in a commit, if it is complete and this version can read it. |
| `_load` | `(commit: str) -> SyncManifest \| None` | — | — |
| `state_with_page` | `(path: str, source: str, name: str \| None) -> SyncManifest \| None` | — | Return an earlier state that has recorded a page for this class or module. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WikiCommits (src/llm_wiki_cli/services/wiki_commits.py)"]
    n1["Layout.without_other_pages (src/llm_wiki_cli/services/merged_pages.py)"]
    n2["Side.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n3["Sides.__init__ (src/llm_wiki_cli/services/merged_pages.py)"]
    n4["_page_of_function (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n5["_read (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n6["name_lost_texts (src/llm_wiki_cli/services/merged_surfaces.py)"]
    n7["run_request (src/llm_wiki_cli/services/sync_runtime.py)"]
    n8["resolve_conflicts (src/llm_wiki_cli/services/team.py)"]
    n9["src/llm_wiki_cli/services/unfinished_merges.py"]
    n10["_Search.__init__ (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n11["with_unrecorded_pages (src/llm_wiki_cli/services/unrecorded_pages.py)"]
    n12["_damaged_objects (src/llm_wiki_cli/services/wiki_commits.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/wiki_commits.md"
    click n1 "../modules/merged_pages.md"
    click n2 "../modules/merged_pages.md"
    click n3 "../modules/merged_pages.md"
    click n4 "../modules/merged_surfaces.md"
    click n5 "../modules/merged_surfaces.md"
    click n6 "../modules/merged_surfaces.md"
    click n7 "../modules/sync_runtime.md"
    click n8 "../modules/team.md"
    click n9 "../modules/unfinished_merges.md"
    click n10 "../modules/unrecorded_pages.md"
    click n11 "../modules/unrecorded_pages.md"
    click n12 "../modules/wiki_commits.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wiki_commits](../modules/wiki_commits.md) | 88 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Layout.without_other_pages` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Side.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `Sides.__init__` | type_reference | [merged_pages](../modules/merged_pages.md) | — |
| `_page_of_function` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `_read` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `name_lost_texts` | type_reference | [merged_surfaces](../modules/merged_surfaces.md) | — |
| `run_request` | call | [sync_runtime](../modules/sync_runtime.md) | 1 |
| `resolve_conflicts` | call | [team](../modules/team.md) | 1 |
| `unfinished_merges` | import | [unfinished_merges](../modules/unfinished_merges.md) | — |
| `_Search.__init__` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `with_unrecorded_pages` | type_reference | [unrecorded_pages](../modules/unrecorded_pages.md) | — |
| `_damaged_objects` | type_reference | [wiki_commits](../modules/wiki_commits.md) | — |

> References: showing 12 of 23 logical references; 11 omitted by the 12-row generated summary limit.

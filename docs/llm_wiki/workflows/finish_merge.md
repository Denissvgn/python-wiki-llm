# finish_merge

**Entry point:** `sync_runtime._finish_merge`
**Modules involved:** [host](../modules/host.md), [sync_runtime](../modules/sync_runtime.md), [wiki_commits](../modules/wiki_commits.md), [wiki_merge](../modules/wiki_merge.md)

> Give the wiki what both sides of a merge have, so that this sync can combine it.

Return this with the names of files that have come back for the index. A
page in ``conflicts`` has to get another content. If something fails, the
caller has to undo what is written.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `host.emit`
2. `wiki_commits.last_state_files`
3. `wiki_commits.lost_state_files`
4. `wiki_merge.lay_out`
5. `host.emit`
6. `host.emit`
7. `host.emit`
8. `wiki_merge.listed`

## Touches

- [host](../modules/host.md)
- [sync_runtime](../modules/sync_runtime.md)
- [wiki_commits](../modules/wiki_commits.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `sync_runtime._finish_merge`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# refuse_open_conflicts

**Entry point:** `sync_runtime._refuse_open_conflicts`
**Modules involved:** [host](../modules/host.md), [paths](../modules/paths.md), [sync_runtime](../modules/sync_runtime.md), [wiki_merge](../modules/wiki_merge.md)

> Say what to do first if a merge is not finished. ``wiki`` are pages of the wiki with conflict marks.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `wiki_merge.open_source_conflicts`
2. `host.emit`
3. `paths.render_shell_command`
4. `paths.display_project_path`
5. `host.emit`
6. `wiki_merge.listed`

## Touches

- [host](../modules/host.md)
- [paths](../modules/paths.md)
- [sync_runtime](../modules/sync_runtime.md)
- [wiki_merge](../modules/wiki_merge.md)

## Behavior

This workflow starts at `sync_runtime._refuse_open_conflicts`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

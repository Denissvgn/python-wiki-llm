# tell_dropped_texts

**Entry point:** `sync_runtime._tell_dropped_texts`
**Modules involved:** [host](../modules/host.md), [merged_surfaces](../modules/merged_surfaces.md), [paths](../modules/paths.md), [sync_runtime](../modules/sync_runtime.md)

> Say which texts of the branches are not in the wiki, because somebody has chosen others. Nothing else tells about them later.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `merged_surfaces.name_lost_texts`
2. `paths.render_shell_command`
3. `host.emit`

## Touches

- [host](../modules/host.md)
- [merged_surfaces](../modules/merged_surfaces.md)
- [paths](../modules/paths.md)
- [sync_runtime](../modules/sync_runtime.md)

## Behavior

This workflow starts at `sync_runtime._tell_dropped_texts`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

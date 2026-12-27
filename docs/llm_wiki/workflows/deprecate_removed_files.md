# deprecate_removed_files

**Entry point:** `sync_runtime._deprecate_removed_files`
**Modules involved:** [host](../modules/host.md), [maintenance_protocol](../modules/maintenance_protocol.md), [source_selection](../modules/source_selection.md), [sync_runtime](../modules/sync_runtime.md), [validation](../modules/validation.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `validation.portable_path_key`
3. `source_selection.path_is_selected`
4. `maintenance_protocol.unlink_maintenance_page`
5. `host.emit`

## Touches

- [host](../modules/host.md)
- [maintenance_protocol](../modules/maintenance_protocol.md)
- [source_selection](../modules/source_selection.md)
- [sync_runtime](../modules/sync_runtime.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `sync_runtime._deprecate_removed_files`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

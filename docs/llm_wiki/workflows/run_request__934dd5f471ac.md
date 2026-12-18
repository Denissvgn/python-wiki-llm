# run_request__934dd5f471ac

**Entry point:** `migrate_runtime.run_request`
**Modules involved:** [host](../modules/host.md), [migrate_runtime](../modules/migrate_runtime.md), [migrate_service](../modules/migrate_service.md), [path_policy](../modules/path_policy.md)

> Run one migration for a command: output goes to the host, stops raise MigrateAborted.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `path_policy.validate_source_root`
2. `path_policy.validate_path`
3. `host.emit`
4. `host.emit`
5. `host.emit`
6. `host.emit`
7. `migrate_service.MigrateOutcome`
8. `host.emit`
9. `migrate_service.MigrateOutcome`
10. `host.emit`
11. `host.emit`
12. `host.emit`
13. `migrate_service.MigrateOutcome`
14. `host.emit`
15. `migrate_service.MigrateOutcome`

## Touches

- [host](../modules/host.md)
- [migrate_runtime](../modules/migrate_runtime.md)
- [migrate_service](../modules/migrate_service.md)
- [path_policy](../modules/path_policy.md)

## Behavior

This workflow starts at `migrate_runtime.run_request`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

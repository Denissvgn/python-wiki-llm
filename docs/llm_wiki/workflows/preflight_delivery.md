# preflight_delivery

**Entry point:** `sync_runtime._preflight_delivery`
**Modules involved:** [host](../modules/host.md), [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md), [sync_runtime](../modules/sync_runtime.md), [wiki_git_delivery](../modules/wiki_git_delivery.md)

> Check proposed bytes, or the committed snapshot on an explicit no-op handoff.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage_lifecycle._committed_inputs`
2. `wiki_git_delivery.check_proposed_delivery`
3. `host.emit`
4. `host.emit`

## Touches

- [host](../modules/host.md)
- [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md)
- [sync_runtime](../modules/sync_runtime.md)
- [wiki_git_delivery](../modules/wiki_git_delivery.md)

## Behavior

This workflow starts at `sync_runtime._preflight_delivery`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

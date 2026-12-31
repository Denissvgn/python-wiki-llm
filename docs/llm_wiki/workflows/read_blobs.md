# read_blobs

**Entry point:** `wiki_git_delivery._read_blobs`
**Modules involved:** [host](../modules/host.md), [knowledge_storage_diagnostics](../modules/knowledge_storage_diagnostics.md), [wiki_git_delivery](../modules/wiki_git_delivery.md), [wiki_git_policy](../modules/wiki_git_policy.md)

> Pass each staged object to *visit*: its ID, the SHA-256 of its content, and the content or None.

The content is only kept for the objects in *keep*, up to the size given there.
Git sends one object after the other, so a large wiki needs little memory.
It can also send an object that is cut short or altered. So the content of
each object is compared with its ID.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage_diagnostics._git_call`
2. `wiki_git_policy._git_environment`
3. `host.current_host`

## Touches

- [host](../modules/host.md)
- [knowledge_storage_diagnostics](../modules/knowledge_storage_diagnostics.md)
- [wiki_git_delivery](../modules/wiki_git_delivery.md)
- [wiki_git_policy](../modules/wiki_git_policy.md)

## Behavior

This workflow starts at `wiki_git_delivery._read_blobs`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

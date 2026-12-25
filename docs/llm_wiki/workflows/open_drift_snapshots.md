# open_drift_snapshots

**Entry point:** `drift_snapshots.open_drift_snapshots`
**Modules involved:** [drift_admission](../modules/drift_admission.md), [drift_snapshots](../modules/drift_snapshots.md), [helper_runtime](../modules/helper_runtime.md), [host](../modules/host.md), [pack_interfaces](../modules/pack_interfaces.md), [progress](../modules/progress.md), [source_snapshot](../modules/source_snapshot.md)

> Bind both complete endpoint trees and an independently accepted policy.

Explicit policy paths are required, repository-relative opaque inputs.
The team policy is always captured if present, even outside source_root.
Selection paths are relative to the selected source root. The accepted
controls always come from policy_sha, even for an endpoint that edits them.
Required specs are repository-relative paths checked on both endpoints.
A trusted selector can add paths from the verified base root before
admission. The optional policy observer receives only the accepted team
blob or its verified absence. Neither may read the caller's checkout.
With allow_partial, consult each source's admission and the endpoint's specs
before interpreting missing records. The timeout covers both captures.
With allow_links, the trees contain links as a checkout does, except that
a link out of the repository leads nowhere. Submodules are empty. Consult
each endpoint's links and submodules before relying on a path below them.
Use the result only after a successful context exit verifies the trees.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_admission.CaptureBudget`
2. `host.current_host`
3. `host.using_host`
4. `pack_interfaces.using_pack`
5. `helper_runtime.helper_policy`
6. `helper_runtime.helper_operation`
7. `progress.with_progress`
8. `source_snapshot.source_snapshot_matches_current_files`

## Touches

- [drift_admission](../modules/drift_admission.md)
- [drift_snapshots](../modules/drift_snapshots.md)
- [helper_runtime](../modules/helper_runtime.md)
- [host](../modules/host.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [progress](../modules/progress.md)
- [source_snapshot](../modules/source_snapshot.md)

## Behavior

This workflow starts at `drift_snapshots.open_drift_snapshots`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

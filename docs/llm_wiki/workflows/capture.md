# capture

**Entry point:** `drift_reachability._capture`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_callables](../modules/drift_callables.md), [drift_dispatch](../modules/drift_dispatch.md), [drift_evidence](../modules/drift_evidence.md), [drift_reachability](../modules/drift_reachability.md), [extraction_service](../modules/extraction_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `drift_evidence.Collector`
3. `drift_dispatch.build_dispatch`
4. `drift_callables.build_callable_owners`
5. `canonical_json.sha256_digest`
6. `canonical_json.compact_bytes`
7. `extraction_service.resolve_call_observations`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_callables](../modules/drift_callables.md)
- [drift_dispatch](../modules/drift_dispatch.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_reachability](../modules/drift_reachability.md)
- [extraction_service](../modules/extraction_service.md)

## Behavior

This workflow starts at `drift_reachability._capture`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

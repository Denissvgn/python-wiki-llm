# capture

**Entry point:** `drift_reachability._capture`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_evidence](../modules/drift_evidence.md), [drift_reachability](../modules/drift_reachability.md), [extraction_service](../modules/extraction_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `drift_evidence.Collector`
3. `canonical_json.sha256_digest`
4. `canonical_json.compact_bytes`
5. `extraction_service.resolve_call_observations`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_reachability](../modules/drift_reachability.md)
- [extraction_service](../modules/extraction_service.md)

## Behavior

This workflow starts at `drift_reachability._capture`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

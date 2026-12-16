# capture_page_owners

**Entry point:** `drift_owners._capture_page_owners`
**Modules involved:** [bootstrap_runtime](../modules/bootstrap_runtime.md), [canonical_json](../modules/canonical_json.md), [drift_evidence](../modules/drift_evidence.md), [drift_owners](../modules/drift_owners.md), [validation](../modules/validation.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `bootstrap_runtime.build_module_page_map`
3. `bootstrap_runtime.build_entity_occurrence_page_map`
4. `validation.portable_path_key`
5. `drift_evidence.Collector`
6. `canonical_json.compact_text`

## Touches

- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [canonical_json](../modules/canonical_json.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_owners](../modules/drift_owners.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `drift_owners._capture_page_owners`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

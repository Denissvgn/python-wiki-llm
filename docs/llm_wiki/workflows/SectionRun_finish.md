# SectionRun_finish

**Entry point:** `drift_sections._SectionRun.finish`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [drift_facts](../modules/drift_facts.md), [drift_lookups](../modules/drift_lookups.md), [drift_sections](../modules/drift_sections.md), [immutable](../modules/immutable.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_lookups.check_absent_authorities`
2. `drift_facts.RuleFacts`
3. `canonical_json.sha256_digest`
4. `canonical_json.compact_bytes`
5. `immutable.freeze`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_lookups](../modules/drift_lookups.md)
- [drift_sections](../modules/drift_sections.md)
- [immutable](../modules/immutable.md)

## Behavior

This workflow starts at `drift_sections._SectionRun.finish`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# fit_payload

**Entry point:** `context_budget.fit_payload`
**Modules involved:** [context_budget](../modules/context_budget.md), [context_request_format](../modules/context_request_format.md), [context_service](../modules/context_service.md), [source_metadata](../modules/source_metadata.md)

> Select whole source entries; keep all enrichment and omission evidence.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `source_metadata.SourceMetadataProjection`
2. `context_request_format.budget_request_identity`
3. `context_service._build_entry`

## Touches

- [context_budget](../modules/context_budget.md)
- [context_request_format](../modules/context_request_format.md)
- [context_service](../modules/context_service.md)
- [source_metadata](../modules/source_metadata.md)

## Behavior

This workflow starts at `context_budget.fit_payload`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

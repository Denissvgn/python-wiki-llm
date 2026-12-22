# FlowInspectionJob_page

**Entry point:** `flow_inspection.FlowInspectionJob.page`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [flow_followup](../modules/flow_followup.md), [flow_inspection](../modules/flow_inspection.md), [query_request_format](../modules/query_request_format.md)

> Read the next page for an exact coordinate, using only this captured index.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `flow_followup.validate_request`
2. `query_request_format.DocumentationQueryError`
3. `query_request_format.DocumentationQueryError`
4. `canonical_json.sha256_digest`
5. `canonical_json.compact_bytes`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [flow_followup](../modules/flow_followup.md)
- [flow_inspection](../modules/flow_inspection.md)
- [query_request_format](../modules/query_request_format.md)

## Behavior

This workflow starts at `flow_inspection.FlowInspectionJob.page`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

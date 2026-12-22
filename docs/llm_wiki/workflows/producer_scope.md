# producer_scope

**Entry point:** `flow_inspection._producer_scope`
**Modules involved:** [common](../modules/common.md), [flow_inspection](../modules/flow_inspection.md), [inventory_cache](../modules/inventory_cache.md), [knowledge_evidence](../modules/knowledge_evidence.md), [query_request_format](../modules/query_request_format.md)

> Reconcile selected files with issued analysis roles before issuing a cursor.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `query_request_format.DocumentationQueryError`
2. `query_request_format.DocumentationQueryError`
3. `inventory_cache.provider_inputs`
4. `query_request_format.DocumentationQueryError`
5. `query_request_format.DocumentationQueryError`
6. `knowledge_evidence.is_valid_sha256`
7. `query_request_format.DocumentationQueryError`
8. `common.inventory_language_for_path`
9. `query_request_format.DocumentationQueryError`
10. `query_request_format.DocumentationQueryError`
11. `query_request_format.DocumentationQueryError`
12. `knowledge_evidence.is_valid_sha256`
13. `query_request_format.DocumentationQueryError`

## Touches

- [common](../modules/common.md)
- [flow_inspection](../modules/flow_inspection.md)
- [inventory_cache](../modules/inventory_cache.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [query_request_format](../modules/query_request_format.md)

## Behavior

This workflow starts at `flow_inspection._producer_scope`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

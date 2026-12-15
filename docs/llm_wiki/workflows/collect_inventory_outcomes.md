# collect_inventory_outcomes

**Entry point:** `extraction_service._collect_inventory_outcomes`
**Modules involved:** [common](../modules/common.md), [extraction_service](../modules/extraction_service.md), [host](../modules/host.md), [inventory_cache](../modules/inventory_cache.md), [python_observations](../modules/python_observations.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `inventory_cache.cache_representation`
2. `python_observations.partition_sidecars`
3. `inventory_cache.cache_representation`
4. `common.chunk_source_files_for_cli`
5. `host.emit`

## Touches

- [common](../modules/common.md)
- [extraction_service](../modules/extraction_service.md)
- [host](../modules/host.md)
- [inventory_cache](../modules/inventory_cache.md)
- [python_observations](../modules/python_observations.md)

## Behavior

This workflow starts at `extraction_service._collect_inventory_outcomes`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

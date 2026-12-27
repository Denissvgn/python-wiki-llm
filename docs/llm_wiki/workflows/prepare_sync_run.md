# prepare_sync_run

**Entry point:** `sync_runtime._prepare_sync_run`
**Modules involved:** [api_contracts](../modules/api_contracts.md), [extraction_service](../modules/extraction_service.md), [historical_retirement](../modules/historical_retirement.md), [host](../modules/host.md), [inventory_cache](../modules/inventory_cache.md), [knowledge_orchestration](../modules/knowledge_orchestration.md), [knowledge_reuse](../modules/knowledge_reuse.md), [module_retirement](../modules/module_retirement.md), [source_retirement](../modules/source_retirement.md), [source_snapshot](../modules/source_snapshot.md), [sync_analysis_cache](../modules/sync_analysis_cache.md), [sync_generated_sections](../modules/sync_generated_sections.md), [sync_manifest](../modules/sync_manifest.md), [sync_ownership](../modules/sync_ownership.md), [sync_runtime](../modules/sync_runtime.md), [sync_transition_execution](../modules/sync_transition_execution.md), [sync_transitions](../modules/sync_transitions.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `sync_ownership.SyncOwnershipError`
2. `sync_ownership.SyncOwnershipError`
3. `sync_transition_execution.assert_no_pending_page_moves`
4. `source_retirement.SourceRetirementError`
5. `sync_manifest.unrecognised_generation_input_records`
6. `sync_ownership.SyncOwnershipError`
7. `sync_manifest.SyncManifest`
8. `inventory_cache.prepare_cache_options`
9. `knowledge_orchestration.capture_committed_knowledge`
10. `knowledge_orchestration.committed_runtime_provenance`
11. `host.emit`
12. `host.emit`
13. `source_snapshot.build_source_snapshot`
14. `sync_manifest.prune_manifest_for_source_selection`
15. `module_retirement.inspect_deselections`
16. `extraction_service.prepare_inventory_helpers`
17. `extraction_service.InventoryRequest`
18. `sync_analysis_cache.load`
19. `knowledge_reuse.wiki_input_hashes`
20. `sync_analysis_cache.inventory_result`
21. `source_retirement.SourceRetirementError`
22. `sync_manifest.retained_concept_page_paths`
23. `api_contracts.build_api_contracts`
24. `api_contracts.attach_routes_to_entry_points`
25. `host.emit`
26. `validation.portable_path_key`
27. `wiki_surface.canonical_path`
28. `source_retirement.discover_retired_entities`
29. `validation.portable_path_key`
30. `sync_transitions.source_page_custody`
31. `source_retirement.retired_entity_semantics`
32. `source_retirement.historical_entity_semantics`
33. `source_retirement.with_entity_retirement_state`
34. `historical_retirement.released_inputs`
35. `sync_transitions.find_missing_source_pages`
36. `sync_generated_sections.plan_generated_source_repairs`
37. `historical_retirement.plan_retirement`
38. `module_retirement.plan`
39. `knowledge_orchestration.runtime_generation_options`
40. `knowledge_orchestration.runtime_source_snapshot_hash`
41. `knowledge_orchestration.runtime_generation_options_hash`
42. `knowledge_reuse.observation_inputs_hash`
43. `host.emit`
44. `knowledge_reuse.wiki_input_hashes`
45. `sync_analysis_cache.SyncAnalysisMutationError`
46. `sync_analysis_cache.input_key`
47. `sync_analysis_cache.SyncAnalysisMutationError`
48. `knowledge_reuse.observation_inputs_hash`
49. `wiki_surface.canonical_path`
50. `extraction_service.get_call_graph`
51. `knowledge_reuse.wiki_input_hashes`
52. `sync_analysis_cache.SyncAnalysisMutationError`
53. `wiki_surface.canonical_path`

## Touches

- [api_contracts](../modules/api_contracts.md)
- [extraction_service](../modules/extraction_service.md)
- [historical_retirement](../modules/historical_retirement.md)
- [host](../modules/host.md)
- [inventory_cache](../modules/inventory_cache.md)
- [knowledge_orchestration](../modules/knowledge_orchestration.md)
- [knowledge_reuse](../modules/knowledge_reuse.md)
- [module_retirement](../modules/module_retirement.md)
- [source_retirement](../modules/source_retirement.md)
- [source_snapshot](../modules/source_snapshot.md)
- [sync_analysis_cache](../modules/sync_analysis_cache.md)
- [sync_generated_sections](../modules/sync_generated_sections.md)
- [sync_manifest](../modules/sync_manifest.md)
- [sync_ownership](../modules/sync_ownership.md)
- [sync_runtime](../modules/sync_runtime.md)
- [sync_transition_execution](../modules/sync_transition_execution.md)
- [sync_transitions](../modules/sync_transitions.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `sync_runtime._prepare_sync_run`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

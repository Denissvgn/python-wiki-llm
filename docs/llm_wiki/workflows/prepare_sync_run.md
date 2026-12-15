# prepare_sync_run

**Entry point:** `sync_runtime._prepare_sync_run`
**Modules involved:** [api_contracts](../modules/api_contracts.md), [extraction_service](../modules/extraction_service.md), [historical_retirement](../modules/historical_retirement.md), [host](../modules/host.md), [inventory_cache](../modules/inventory_cache.md), [knowledge_orchestration](../modules/knowledge_orchestration.md), [knowledge_reuse](../modules/knowledge_reuse.md), [module_retirement](../modules/module_retirement.md), [source_retirement](../modules/source_retirement.md), [source_snapshot](../modules/source_snapshot.md), [sync_analysis_cache](../modules/sync_analysis_cache.md), [sync_generated_sections](../modules/sync_generated_sections.md), [sync_manifest](../modules/sync_manifest.md), [sync_ownership](../modules/sync_ownership.md), [sync_runtime](../modules/sync_runtime.md), [sync_transition_execution](../modules/sync_transition_execution.md), [sync_transitions](../modules/sync_transitions.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `sync_transition_execution.assert_no_pending_page_moves`
2. `source_retirement.SourceRetirementError`
3. `sync_manifest.unrecognised_generation_input_records`
4. `sync_ownership.SyncOwnershipError`
5. `sync_manifest.SyncManifest`
6. `inventory_cache.prepare_cache_options`
7. `knowledge_orchestration.capture_committed_knowledge`
8. `knowledge_orchestration.committed_runtime_provenance`
9. `host.emit`
10. `host.emit`
11. `source_snapshot.build_source_snapshot`
12. `sync_manifest.prune_manifest_for_source_selection`
13. `module_retirement.inspect_deselections`
14. `extraction_service.prepare_inventory_helpers`
15. `extraction_service.InventoryRequest`
16. `sync_analysis_cache.load`
17. `knowledge_reuse.wiki_input_hashes`
18. `sync_analysis_cache.inventory_result`
19. `source_retirement.SourceRetirementError`
20. `sync_manifest.retained_concept_page_paths`
21. `api_contracts.build_api_contracts`
22. `api_contracts.attach_routes_to_entry_points`
23. `host.emit`
24. `source_retirement.discover_retired_entities`
25. `validation.portable_path_key`
26. `wiki_surface.canonical_path`
27. `validation.portable_path_key`
28. `source_retirement.historical_entity_semantics`
29. `source_retirement.with_entity_retirement_state`
30. `historical_retirement.released_inputs`
31. `sync_transitions.find_missing_source_pages`
32. `sync_generated_sections.plan_generated_source_repairs`
33. `historical_retirement.plan_retirement`
34. `module_retirement.plan`
35. `knowledge_orchestration.runtime_generation_options`
36. `knowledge_orchestration.runtime_source_snapshot_hash`
37. `knowledge_orchestration.runtime_generation_options_hash`
38. `knowledge_reuse.observation_inputs_hash`
39. `knowledge_orchestration.retain_recorded_repository_identity`
40. `knowledge_orchestration.collect_runtime_repository_evidence`
41. `host.emit`
42. `knowledge_reuse.wiki_input_hashes`
43. `sync_analysis_cache.SyncAnalysisMutationError`
44. `sync_analysis_cache.input_key`
45. `sync_analysis_cache.SyncAnalysisMutationError`
46. `knowledge_reuse.observation_inputs_hash`
47. `wiki_surface.canonical_path`
48. `extraction_service.get_call_graph`
49. `knowledge_reuse.wiki_input_hashes`
50. `sync_analysis_cache.SyncAnalysisMutationError`
51. `wiki_surface.canonical_path`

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

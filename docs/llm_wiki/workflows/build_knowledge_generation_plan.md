# build_knowledge_generation_plan

**Entry point:** `knowledge_generation._build_knowledge_generation_plan`
**Modules involved:** [implementation_evidence](../modules/implementation_evidence.md), [infrastructure_state](../modules/infrastructure_state.md), [knowledge_artifacts](../modules/knowledge_artifacts.md), [knowledge_envelope](../modules/knowledge_envelope.md), [knowledge_generation](../modules/knowledge_generation.md), [knowledge_governance](../modules/knowledge_governance.md), [knowledge_index](../modules/knowledge_index.md), [knowledge_links](../modules/knowledge_links.md), [knowledge_reuse](../modules/knowledge_reuse.md), [maintenance_evidence](../modules/maintenance_evidence.md), [maintenance_projection](../modules/maintenance_projection.md), [module_retirement](../modules/module_retirement.md), [source_retirement](../modules/source_retirement.md), [sync_manifest](../modules/sync_manifest.md), [validation](../modules/validation.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `validation.portable_path_key`
2. `sync_manifest.ManifestEvidenceBaseline.unknown`
3. `knowledge_envelope.build_repository_record`
4. `knowledge_envelope.build_evaluated_envelope`
5. `knowledge_envelope.EnvelopeInputs`
6. `sync_manifest.SyncManifest.build_from_inventory`
7. `knowledge_links.collect_link_observations`
8. `module_retirement.body_records`
9. `knowledge_reuse.bind_reuse_commitment`
10. `infrastructure_state.infrastructure_evidence_by_page`
11. `implementation_evidence.project_concept_implementations`
12. `source_retirement.retired_entity_mappings`
13. `source_retirement.source_retirement_projection`
14. `knowledge_index.KnowledgeIndexInputs`
15. `knowledge_governance.apply_governance_projection`
16. `maintenance_evidence.follow_retained_pages`
17. `maintenance_evidence.captured_observations_from_knowledge`
18. `implementation_evidence.analysis_hash_from_producer`
19. `maintenance_evidence.maintenance_transfers_from_page_plan`
20. `maintenance_evidence.unresolved_transfer_message`
21. `maintenance_evidence.reconcile_pending_maintenance`
22. `maintenance_evidence.repeat_acknowledgments`
23. `maintenance_projection.project_maintenance_knowledge`
24. `knowledge_reuse.bind_reuse_commitment`
25. `knowledge_artifacts.build_knowledge_commit_plan`

## Touches

- [implementation_evidence](../modules/implementation_evidence.md)
- [infrastructure_state](../modules/infrastructure_state.md)
- [knowledge_artifacts](../modules/knowledge_artifacts.md)
- [knowledge_envelope](../modules/knowledge_envelope.md)
- [knowledge_generation](../modules/knowledge_generation.md)
- [knowledge_governance](../modules/knowledge_governance.md)
- [knowledge_index](../modules/knowledge_index.md)
- [knowledge_links](../modules/knowledge_links.md)
- [knowledge_reuse](../modules/knowledge_reuse.md)
- [maintenance_evidence](../modules/maintenance_evidence.md)
- [maintenance_projection](../modules/maintenance_projection.md)
- [module_retirement](../modules/module_retirement.md)
- [source_retirement](../modules/source_retirement.md)
- [sync_manifest](../modules/sync_manifest.md)
- [validation](../modules/validation.md)

## Behavior

This workflow starts at `knowledge_generation._build_knowledge_generation_plan`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

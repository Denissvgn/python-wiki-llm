# Dependencies

Internal module dependency graph and external package reconciliation.

## Module graph

<!-- Collapsed to top-level packages; the full module list is in the Fan-in / Fan-out table below. -->
```mermaid
flowchart TD
    n0["integrations"]
    n1["src"]
    n0 --> n1
```

## Cycles

*No import cycles detected.*

> These additional coupling groups include deferred, `TYPE_CHECKING`, or erased TypeScript imports. Startup cycles, including any smaller cycles within these groups, are listed above.

- [cli_declarations](modules/cli_declarations.md) ⇄ [go_extractor](modules/go_extractor.md) ⇄ [haskell_extractor](modules/haskell_extractor.md) ⇄ [python_extractor](modules/python_extractor.md) ⇄ [rust_extractor](modules/rust_extractor.md) ⇄ [analysis_capture](modules/analysis_capture.md) ⇄ [api_contracts](modules/api_contracts.md) ⇄ [behavior_reference](modules/behavior_reference.md) ⇄ [bootstrap_recovery](modules/bootstrap_recovery.md) ⇄ [bootstrap_runtime](modules/bootstrap_runtime.md) ⇄ [canonical_pages](modules/canonical_pages.md) ⇄ [change_selection](modules/change_selection.md) ⇄ [cli_reference](modules/cli_reference.md) ⇄ [context_budget](modules/context_budget.md) ⇄ [context_packet_builder](modules/context_packet_builder.md) ⇄ [context_service](modules/context_service.md) ⇄ [current_contracts](modules/current_contracts.md) ⇄ [services_dependencies](modules/services_dependencies.md) ⇄ [dependency_versions](modules/dependency_versions.md) ⇄ [described_pages](modules/described_pages.md) ⇄ [documentation_queries](modules/documentation_queries.md) ⇄ [documentation_query_builder](modules/documentation_query_builder.md) ⇄ [domain_pack](modules/domain_pack.md) ⇄ [entrypoints](modules/entrypoints.md) ⇄ [extraction_service](modules/extraction_service.md) ⇄ [extractor_helpers](modules/extractor_helpers.md) ⇄ [flow_followup](modules/flow_followup.md) ⇄ [flow_inspection](modules/flow_inspection.md) ⇄ [governed_names](modules/governed_names.md) ⇄ [health_details](modules/health_details.md) ⇄ [helper_cache](modules/helper_cache.md) ⇄ [helper_preparation](modules/helper_preparation.md) ⇄ [helper_runtime](modules/helper_runtime.md) ⇄ [historical_retirement](modules/historical_retirement.md) ⇄ [implementation_evidence](modules/implementation_evidence.md) ⇄ [imports](modules/imports.md) ⇄ [infrastructure_inventory](modules/infrastructure_inventory.md) ⇄ [infrastructure_sync](modules/infrastructure_sync.md) ⇄ [inventory_cache](modules/inventory_cache.md) ⇄ [knowledge_generation](modules/knowledge_generation.md) ⇄ [knowledge_orchestration](modules/knowledge_orchestration.md) ⇄ [knowledge_reuse](modules/knowledge_reuse.md) ⇄ [lint_service](modules/lint_service.md) ⇄ [maintenance_queue](modules/maintenance_queue.md) ⇄ [maintenance_service](modules/maintenance_service.md) ⇄ [merged_pages](modules/merged_pages.md) ⇄ [merged_surfaces](modules/merged_surfaces.md) ⇄ [metrics](modules/metrics.md) ⇄ [module_coverage](modules/module_coverage.md) ⇄ [module_maps](modules/module_maps.md) ⇄ [module_retirement](modules/module_retirement.md) ⇄ [packages](modules/packages.md) ⇄ [page_custody](modules/page_custody.md) ⇄ [python_calls](modules/python_calls.md) ⇄ [python_implementation](modules/python_implementation.md) ⇄ [python_observations](modules/python_observations.md) ⇄ [reference_providers](modules/reference_providers.md) ⇄ [relationships](modules/relationships.md) ⇄ [source_path_diagnostics](modules/source_path_diagnostics.md) ⇄ [source_snapshot](modules/source_snapshot.md) ⇄ [sync_analysis](modules/sync_analysis.md) ⇄ [sync_analysis_cache](modules/sync_analysis_cache.md) ⇄ [sync_transitions](modules/sync_transitions.md) ⇄ [task_compact](modules/task_compact.md) ⇄ [task_context](modules/task_context.md) ⇄ [task_context_v2](modules/task_context_v2.md) ⇄ [task_evidence](modules/task_evidence.md) ⇄ [task_implementation](modules/task_implementation.md) ⇄ [team](modules/team.md) ⇄ [unfinished_merges](modules/unfinished_merges.md) ⇄ [wiki_commits](modules/wiki_commits.md) ⇄ [wiki_git_delivery](modules/wiki_git_delivery.md) ⇄ [wiki_lifecycle](modules/wiki_lifecycle.md) ⇄ [wiki_merge](modules/wiki_merge.md) ⇄ [workflow_migration](modules/workflow_migration.md)
- [knowledge_cmd](modules/knowledge_cmd.md) ⇄ [knowledge_storage_cmd](modules/knowledge_storage_cmd.md)
- [calibration___init__](modules/calibration___init__.md) ⇄ [broker](modules/broker.md) ⇄ [calibration_contracts](modules/calibration_contracts.md) ⇄ [controller](modules/controller.md) ⇄ [host_broker](modules/host_broker.md) ⇄ [documentation_run___init__](modules/documentation_run___init__.md) ⇄ [documentation_run_contracts](modules/documentation_run_contracts.md) ⇄ [documentation_run_dependencies](modules/documentation_run_dependencies.md) ⇄ [export](modules/export.md) ⇄ [integrity](modules/integrity.md) ⇄ [packet](modules/packet.md) ⇄ [documentation_run_prepare](modules/documentation_run_prepare.md) ⇄ [publication](modules/publication.md) ⇄ [record](modules/record.md) ⇄ [refresh](modules/refresh.md) ⇄ [documentation_run_schema](modules/documentation_run_schema.md) ⇄ [verify](modules/verify.md) ⇄ [workspace](modules/workspace.md)
- [ci_report](modules/ci_report.md) ⇄ [doctor_service](modules/doctor_service.md) ⇄ [health_policy](modules/health_policy.md)
- [publication_candidate](modules/publication_candidate.md) ⇄ [publication_delivery](modules/publication_delivery.md)
- [publication_config](modules/publication_config.md) ⇄ [publication_targets](modules/publication_targets.md)
- [historical_sources](modules/historical_sources.md) ⇄ [knowledge_artifacts](modules/knowledge_artifacts.md) ⇄ [knowledge_audit](modules/knowledge_audit.md) ⇄ [knowledge_envelope](modules/knowledge_envelope.md) ⇄ [knowledge_governance](modules/knowledge_governance.md) ⇄ [knowledge_index](modules/knowledge_index.md) ⇄ [knowledge_kinds](modules/knowledge_kinds.md) ⇄ [knowledge_links](modules/knowledge_links.md) ⇄ [knowledge_model](modules/knowledge_model.md) ⇄ [knowledge_packs](modules/knowledge_packs.md) ⇄ [knowledge_reuse_format](modules/knowledge_reuse_format.md) ⇄ [knowledge_storage](modules/knowledge_storage.md) ⇄ [knowledge_storage_io](modules/knowledge_storage_io.md) ⇄ [knowledge_validators](modules/knowledge_validators.md) ⇄ [maintenance_evidence](modules/maintenance_evidence.md) ⇄ [maintenance_projection](modules/maintenance_projection.md) ⇄ [maintenance_protocol](modules/maintenance_protocol.md) ⇄ [maintenance_recovery](modules/maintenance_recovery.md) ⇄ [maintenance_shapes](modules/maintenance_shapes.md) ⇄ [maintenance_state](modules/maintenance_state.md) ⇄ [manifest_storage](modules/manifest_storage.md) ⇄ [source_retirement](modules/source_retirement.md) ⇄ [storage_sort](modules/storage_sort.md) ⇄ [storage_spool](modules/storage_spool.md) ⇄ [sync_manifest](modules/sync_manifest.md)
- [knowledge_consumption](modules/knowledge_consumption.md) ⇄ [knowledge_verification](modules/knowledge_verification.md)
- [knowledge_storage_diagnostics](modules/knowledge_storage_diagnostics.md) ⇄ [knowledge_storage_lifecycle](modules/knowledge_storage_lifecycle.md)

## Fan-in / Fan-out

| Module | Fan-in | Fan-out |
|--------|--------|---------|
| [validation](modules/validation.md) | 121 | 0 |
| [knowledge_evidence](modules/knowledge_evidence.md) | 76 | 3 |
| [knowledge_storage_io](modules/knowledge_storage_io.md) | 69 | 4 |
| [io](modules/io.md) | 66 | 3 |
| [wiki_surface](modules/wiki_surface.md) | 66 | 1 |
| [knowledge_storage](modules/knowledge_storage.md) | 65 | 10 |
| [sync_manifest](modules/sync_manifest.md) | 65 | 14 |
| [llm_wiki_engine_contracts](modules/llm_wiki_engine_contracts.md) | 63 | 0 |
| [source_snapshot](modules/source_snapshot.md) | 57 | 10 |
| [layout](modules/layout.md) | 53 | 0 |
| [source_selection](modules/source_selection.md) | 50 | 2 |
| [host](modules/host.md) | 46 | 1 |
| [knowledge_model](modules/knowledge_model.md) | 46 | 13 |
| [filesystem_guard](modules/filesystem_guard.md) | 45 | 1 |
| [config](modules/config.md) | 41 | 6 |
| [canonical_json](modules/canonical_json.md) | 41 | 0 |
| [knowledge_artifacts](modules/knowledge_artifacts.md) | 39 | 32 |
| [knowledge_governance](modules/knowledge_governance.md) | 37 | 13 |
| [markdown_sections](modules/markdown_sections.md) | 33 | 2 |
| [extraction_service](modules/extraction_service.md) | 32 | 42 |
| [knowledge_envelope](modules/knowledge_envelope.md) | 31 | 6 |
| [wiki_surface_index](modules/wiki_surface_index.md) | 30 | 6 |
| [path_policy](modules/path_policy.md) | 29 | 4 |
| [bootstrap_runtime](modules/bootstrap_runtime.md) | 28 | 43 |
| [maintenance_protocol](modules/maintenance_protocol.md) | 27 | 16 |
| [knowledge_consumption](modules/knowledge_consumption.md) | 25 | 10 |
| [analysis_compatibility](modules/analysis_compatibility.md) | 24 | 0 |
| [source_retirement](modules/source_retirement.md) | 24 | 6 |
| [wiki_media](modules/wiki_media.md) | 22 | 0 |
| [common](modules/common.md) | 21 | 2 |
| [change_selection](modules/change_selection.md) | 21 | 6 |
| [helper_runtime](modules/helper_runtime.md) | 21 | 4 |
| [progress](modules/progress.md) | 21 | 1 |
| [drift_snapshots](modules/drift_snapshots.md) | 20 | 17 |
| [immutable](modules/immutable.md) | 20 | 0 |
| [integrations](modules/integrations.md) | 19 | 0 |
| [llm_wiki_cli___init__](modules/llm_wiki_cli___init__.md) | 18 | 1 |
| [paths](modules/paths.md) | 18 | 1 |
| [section_ownership](modules/section_ownership.md) | 18 | 5 |
| [drift_evidence](modules/drift_evidence.md) | 17 | 5 |
| [plugins](modules/plugins.md) | 17 | 3 |
| [knowledge_packs](modules/knowledge_packs.md) | 17 | 4 |
| [maintenance_state](modules/maintenance_state.md) | 17 | 4 |
| [domain_pack](modules/domain_pack.md) | 16 | 6 |
| [publication_config](modules/publication_config.md) | 16 | 6 |
| [knowledge_graph](modules/knowledge_graph.md) | 16 | 6 |
| [request_json](modules/request_json.md) | 16 | 0 |
| [extractor_helpers](modules/extractor_helpers.md) | 15 | 7 |
| [knowledge_loader](modules/knowledge_loader.md) | 15 | 10 |
| [knowledge_observability](modules/knowledge_observability.md) | 15 | 11 |
| [analysis_capture](modules/analysis_capture.md) | 14 | 7 |
| [services_dependencies](modules/services_dependencies.md) | 14 | 8 |
| [drift_facts](modules/drift_facts.md) | 14 | 3 |
| [entrypoints](modules/entrypoints.md) | 14 | 5 |
| [knowledge_orchestration](modules/knowledge_orchestration.md) | 14 | 29 |
| [historical_sources](modules/historical_sources.md) | 14 | 10 |
| [context_packet_builder](modules/context_packet_builder.md) | 13 | 33 |
| [documentation_queries](modules/documentation_queries.md) | 13 | 20 |
| [documentation_query_builder](modules/documentation_query_builder.md) | 12 | 19 |
| [extraction_jobs](modules/extraction_jobs.md) | 12 | 1 |
| [inventory_cache](modules/inventory_cache.md) | 12 | 16 |
| [sync_transitions](modules/sync_transitions.md) | 12 | 16 |
| [documentation_run_contracts](modules/documentation_run_contracts.md) | 11 | 6 |
| [documentation_run_dependencies](modules/documentation_run_dependencies.md) | 11 | 24 |
| [imports](modules/imports.md) | 11 | 6 |
| [lint_service](modules/lint_service.md) | 11 | 50 |
| [python_imports](modules/python_imports.md) | 11 | 1 |
| [context_packet](modules/context_packet.md) | 11 | 15 |
| [documentation_run_schema](modules/documentation_run_schema.md) | 10 | 2 |
| [workspace](modules/workspace.md) | 10 | 3 |
| [extractor_registry](modules/extractor_registry.md) | 10 | 0 |
| [helper_cache](modules/helper_cache.md) | 10 | 5 |
| [services_schema](modules/services_schema.md) | 10 | 4 |
| [skills](modules/skills.md) | 10 | 2 |
| [team](modules/team.md) | 10 | 20 |
| [concept_identity](modules/concept_identity.md) | 10 | 2 |
| [maintenance_status](modules/maintenance_status.md) | 10 | 5 |
| [manifest_storage](modules/manifest_storage.md) | 10 | 8 |
| [wiki_write_basis](modules/wiki_write_basis.md) | 10 | 0 |
| [context_service](modules/context_service.md) | 9 | 38 |
| [data_flow](modules/data_flow.md) | 9 | 2 |
| [integrity](modules/integrity.md) | 9 | 9 |
| [drift_lookups](modules/drift_lookups.md) | 9 | 21 |
| [knowledge_reuse](modules/knowledge_reuse.md) | 9 | 25 |
| [publication_candidate](modules/publication_candidate.md) | 9 | 15 |
| [python_implementation](modules/python_implementation.md) | 9 | 2 |
| [wiki_lifecycle](modules/wiki_lifecycle.md) | 9 | 11 |
| [context_request_format](modules/context_request_format.md) | 9 | 6 |
| [knowledge_freshness](modules/knowledge_freshness.md) | 9 | 12 |
| [knowledge_storage_lifecycle](modules/knowledge_storage_lifecycle.md) | 9 | 19 |
| [maintenance_projection](modules/maintenance_projection.md) | 9 | 3 |
| [workflow_profile](modules/workflow_profile.md) | 9 | 2 |
| [api_contracts](modules/api_contracts.md) | 8 | 5 |
| [described_pages](modules/described_pages.md) | 8 | 6 |
| [drift_owners](modules/drift_owners.md) | 8 | 11 |
| [implementation_evidence](modules/implementation_evidence.md) | 8 | 4 |
| [infrastructure_inventory](modules/infrastructure_inventory.md) | 8 | 3 |
| [infrastructure_sync](modules/infrastructure_sync.md) | 8 | 5 |
| [publication_impact](modules/publication_impact.md) | 8 | 8 |
| [api](modules/api.md) | 7 | 71 |
| [python_bindings](modules/python_bindings.md) | 7 | 0 |
| [context_budget](modules/context_budget.md) | 7 | 14 |
| [publication](modules/publication.md) | 7 | 9 |
| [drift_report](modules/drift_report.md) | 7 | 2 |
| [sync_service](modules/sync_service.md) | 7 | 2 |
| [wiki_commits](modules/wiki_commits.md) | 7 | 17 |
| [maintenance_evidence](modules/maintenance_evidence.md) | 7 | 9 |
| [storage_spool](modules/storage_spool.md) | 7 | 1 |
| [task_contract](modules/task_contract.md) | 7 | 3 |
| [drift_admission](modules/drift_admission.md) | 6 | 9 |
| [merge_conflicts](modules/merge_conflicts.md) | 6 | 3 |
| [reference_providers](modules/reference_providers.md) | 6 | 4 |
| [sync_analysis](modules/sync_analysis.md) | 6 | 6 |
| [sync_analysis_cache](modules/sync_analysis_cache.md) | 6 | 20 |
| [llm_wiki_engine___init__](modules/llm_wiki_engine___init__.md) | 6 | 1 |
| [gitignore](modules/gitignore.md) | 6 | 1 |
| [knowledge_index](modules/knowledge_index.md) | 6 | 16 |
| [knowledge_links](modules/knowledge_links.md) | 6 | 4 |
| [knowledge_storage_diagnostics](modules/knowledge_storage_diagnostics.md) | 6 | 16 |
| [knowledge_verification](modules/knowledge_verification.md) | 6 | 4 |
| [query_request_format](modules/query_request_format.md) | 6 | 5 |
| [native_diagnostics](modules/native_diagnostics.md) | 5 | 1 |
| [python_extractor](modules/python_extractor.md) | 5 | 9 |
| [bootstrap_service](modules/bootstrap_service.md) | 5 | 0 |
| [current_contracts](modules/current_contracts.md) | 5 | 10 |
| [doctor_service](modules/doctor_service.md) | 5 | 18 |
| [refresh](modules/refresh.md) | 5 | 10 |
| [drift_reachability](modules/drift_reachability.md) | 5 | 10 |
| [drift_sections](modules/drift_sections.md) | 5 | 28 |
| [health_summary](modules/health_summary.md) | 5 | 3 |
| [knowledge_projection](modules/knowledge_projection.md) | 5 | 14 |
| [legacy_hooks](modules/legacy_hooks.md) | 5 | 4 |
| [merged_pages](modules/merged_pages.md) | 5 | 9 |
| [metrics](modules/metrics.md) | 5 | 9 |
| [page_custody](modules/page_custody.md) | 5 | 9 |
| [publication_targets](modules/publication_targets.md) | 5 | 2 |
| [sync_guards](modules/sync_guards.md) | 5 | 0 |
| [sync_runtime](modules/sync_runtime.md) | 5 | 71 |
| [task_context](modules/task_context.md) | 5 | 22 |
| [workflow_migration](modules/workflow_migration.md) | 5 | 8 |
| [context_knowledge_contract](modules/context_knowledge_contract.md) | 5 | 1 |
| [knowledge_reuse_format](modules/knowledge_reuse_format.md) | 5 | 3 |
| [knowledge_storage_access](modules/knowledge_storage_access.md) | 5 | 17 |
| [redaction](modules/redaction.md) | 5 | 0 |
| [source_metadata](modules/source_metadata.md) | 5 | 4 |
| [sync_ownership](modules/sync_ownership.md) | 5 | 0 |
| [verification_contracts](modules/verification_contracts.md) | 5 | 7 |
| [api_types](modules/api_types.md) | 4 | 0 |
| [cli_declarations](modules/cli_declarations.md) | 4 | 9 |
| [calibration___init__](modules/calibration___init__.md) | 4 | 4 |
| [cli_reference](modules/cli_reference.md) | 4 | 4 |
| [documentation_native](modules/documentation_native.md) | 4 | 25 |
| [documentation_policy](modules/documentation_policy.md) | 4 | 3 |
| [documentation_wiki_input](modules/documentation_wiki_input.md) | 4 | 20 |
| [drift_python](modules/drift_python.md) | 4 | 10 |
| [flow_followup](modules/flow_followup.md) | 4 | 6 |
| [governed_names](modules/governed_names.md) | 4 | 6 |
| [helper_preparation](modules/helper_preparation.md) | 4 | 6 |
| [maintenance_queue](modules/maintenance_queue.md) | 4 | 8 |
| [publication_contracts](modules/publication_contracts.md) | 4 | 8 |
| [python_observations](modules/python_observations.md) | 4 | 2 |
| [python_stdlib](modules/python_stdlib.md) | 4 | 0 |
| [rendering_lifecycle](modules/rendering_lifecycle.md) | 4 | 2 |
| [task_compact](modules/task_compact.md) | 4 | 7 |
| [token_counting](modules/token_counting.md) | 4 | 1 |
| [yaml_syntax](modules/yaml_syntax.md) | 4 | 0 |
| [context_budget_format](modules/context_budget_format.md) | 4 | 5 |
| [freshness_wording](modules/freshness_wording.md) | 4 | 0 |
| [knowledge_kinds](modules/knowledge_kinds.md) | 4 | 3 |
| [knowledge_validators](modules/knowledge_validators.md) | 4 | 5 |
| [pack_interfaces](modules/pack_interfaces.md) | 4 | 3 |
| [runtime_output](modules/runtime_output.md) | 4 | 1 |
| [generate_prompt_cmd](modules/generate_prompt_cmd.md) | 3 | 13 |
| [knowledge_cmd](modules/knowledge_cmd.md) | 3 | 15 |
| [python_contracts](modules/python_contracts.md) | 3 | 1 |
| [behavior_reference](modules/behavior_reference.md) | 3 | 10 |
| [calibration_contracts](modules/calibration_contracts.md) | 3 | 5 |
| [controller](modules/controller.md) | 3 | 12 |
| [host_broker](modules/host_broker.md) | 3 | 2 |
| [ci_installer](modules/ci_installer.md) | 3 | 8 |
| [ci_report](modules/ci_report.md) | 3 | 7 |
| [documentation_run___init__](modules/documentation_run___init__.md) | 3 | 11 |
| [record](modules/record.md) | 3 | 8 |
| [documentation_worklist](modules/documentation_worklist.md) | 3 | 6 |
| [drift_content](modules/drift_content.md) | 3 | 32 |
| [drift_dependencies](modules/drift_dependencies.md) | 3 | 14 |
| [drift_mapping](modules/drift_mapping.md) | 3 | 21 |
| [drift_ownership](modules/drift_ownership.md) | 3 | 18 |
| [drift_render](modules/drift_render.md) | 3 | 5 |
| [drift_views](modules/drift_views.md) | 3 | 16 |
| [health_contract](modules/health_contract.md) | 3 | 4 |
| [health_policy](modules/health_policy.md) | 3 | 2 |
| [historical_retirement](modules/historical_retirement.md) | 3 | 13 |
| [lint_request](modules/lint_request.md) | 3 | 1 |
| [maintenance_service](modules/maintenance_service.md) | 3 | 24 |
| [migrate_service](modules/migrate_service.md) | 3 | 1 |
| [module_retirement](modules/module_retirement.md) | 3 | 13 |
| [packages](modules/packages.md) | 3 | 4 |
| [publication_delivery](modules/publication_delivery.md) | 3 | 4 |
| [publication_links](modules/publication_links.md) | 3 | 2 |
| [publication_snapshot](modules/publication_snapshot.md) | 3 | 19 |
| [python_calls](modules/python_calls.md) | 3 | 3 |
| [relationships](modules/relationships.md) | 3 | 3 |
| [site_export](modules/site_export.md) | 3 | 10 |
| [unfinished_merges](modules/unfinished_merges.md) | 3 | 3 |
| [wiki_git_delivery](modules/wiki_git_delivery.md) | 3 | 12 |
| [wiki_git_policy](modules/wiki_git_policy.md) | 3 | 1 |
| [circuit_breaker](modules/circuit_breaker.md) | 3 | 2 |
| [engine_events](modules/engine_events.md) | 3 | 0 |
| [knowledge_audit](modules/knowledge_audit.md) | 3 | 4 |
| [knowledge_coverage](modules/knowledge_coverage.md) | 3 | 3 |
| [maintenance_recovery](modules/maintenance_recovery.md) | 3 | 11 |
| [query_result_format](modules/query_result_format.md) | 3 | 0 |
| [search_discovery](modules/search_discovery.md) | 3 | 5 |
| [search_rank](modules/search_rank.md) | 3 | 0 |
| [search_service](modules/search_service.md) | 3 | 16 |
| [docs_cmd](modules/docs_cmd.md) | 2 | 7 |
| [init_cmd](modules/init_cmd.md) | 2 | 10 |
| [install_ci_cmd](modules/install_ci_cmd.md) | 2 | 3 |
| [maintenance_cmd](modules/maintenance_cmd.md) | 2 | 4 |
| [publication_cmd](modules/publication_cmd.md) | 2 | 8 |
| [release_cmd](modules/release_cmd.md) | 2 | 1 |
| [trigger_cmd](modules/trigger_cmd.md) | 2 | 13 |
| [api_diff](modules/api_diff.md) | 2 | 1 |
| [broker](modules/broker.md) | 2 | 6 |
| [context_metadata_export](modules/context_metadata_export.md) | 2 | 12 |
| [context_session](modules/context_session.md) | 2 | 12 |
| [dependency_versions](modules/dependency_versions.md) | 2 | 3 |
| [diagrams](modules/diagrams.md) | 2 | 2 |
| [dockerfile_parser](modules/dockerfile_parser.md) | 2 | 0 |
| [documentation_review](modules/documentation_review.md) | 2 | 1 |
| [packet](modules/packet.md) | 2 | 6 |
| [verify](modules/verify.md) | 2 | 10 |
| [drift_check](modules/drift_check.md) | 2 | 16 |
| [drift_dependents](modules/drift_dependents.md) | 2 | 11 |
| [drift_openapi](modules/drift_openapi.md) | 2 | 7 |
| [drift_projection](modules/drift_projection.md) | 2 | 17 |
| [drift_traversal](modules/drift_traversal.md) | 2 | 6 |
| [evidence_diagnostics](modules/evidence_diagnostics.md) | 2 | 2 |
| [flow_inspection](modules/flow_inspection.md) | 2 | 11 |
| [flow_overview](modules/flow_overview.md) | 2 | 1 |
| [go_calls](modules/go_calls.md) | 2 | 0 |
| [health_details](modules/health_details.md) | 2 | 10 |
| [impact](modules/impact.md) | 2 | 6 |
| [knowledge_generation](modules/knowledge_generation.md) | 2 | 25 |
| [merged_surfaces](modules/merged_surfaces.md) | 2 | 9 |
| [migrate_runtime](modules/migrate_runtime.md) | 2 | 25 |
| [module_maps](modules/module_maps.md) | 2 | 1 |
| [publication_maintenance](modules/publication_maintenance.md) | 2 | 9 |
| [resource_diagnostics](modules/resource_diagnostics.md) | 2 | 0 |
| [review_service](modules/review_service.md) | 2 | 12 |
| [site_html_check](modules/site_html_check.md) | 2 | 1 |
| [task_context_v2](modules/task_context_v2.md) | 2 | 31 |
| [task_evidence](modules/task_evidence.md) | 2 | 5 |
| [task_implementation](modules/task_implementation.md) | 2 | 5 |
| [upgrade_service](modules/upgrade_service.md) | 2 | 1 |
| [versioning](modules/versioning.md) | 2 | 0 |
| [wiki_merge](modules/wiki_merge.md) | 2 | 17 |
| [context_response_format](modules/context_response_format.md) | 2 | 4 |
| [implementation_summary](modules/implementation_summary.md) | 2 | 2 |
| [infrastructure_state](modules/infrastructure_state.md) | 2 | 2 |
| [maintenance_status_format](modules/maintenance_status_format.md) | 2 | 1 |
| [normalization_diagnostics](modules/normalization_diagnostics.md) | 2 | 1 |
| [protected_artifacts](modules/protected_artifacts.md) | 2 | 3 |
| [search_source](modules/search_source.md) | 2 | 5 |
| [secure_file](modules/secure_file.md) | 2 | 0 |
| [storage_receipts](modules/storage_receipts.md) | 2 | 4 |
| [storage_sort](modules/storage_sort.md) | 2 | 1 |
| [sync_recovery](modules/sync_recovery.md) | 2 | 14 |
| [sync_retained_links](modules/sync_retained_links.md) | 2 | 5 |
| [sync_transition_execution](modules/sync_transition_execution.md) | 2 | 11 |
| [task_compact_readable](modules/task_compact_readable.md) | 2 | 0 |
| [token_counters](modules/token_counters.md) | 2 | 0 |
| [checkout](modules/checkout.md) | 1 | 5 |
| [commands___init__](modules/commands___init__.md) | 1 | 8 |
| [api_diff_cmd](modules/api_diff_cmd.md) | 1 | 2 |
| [bump_cmd](modules/bump_cmd.md) | 1 | 1 |
| [ci_check_cmd](modules/ci_check_cmd.md) | 1 | 13 |
| [doctor_cmd](modules/doctor_cmd.md) | 1 | 9 |
| [hook_cmd](modules/hook_cmd.md) | 1 | 1 |
| [install_cmd](modules/install_cmd.md) | 1 | 3 |
| [knowledge_storage_cmd](modules/knowledge_storage_cmd.md) | 1 | 9 |
| [mcp_cmd](modules/mcp_cmd.md) | 1 | 3 |
| [metrics_cmd](modules/metrics_cmd.md) | 1 | 2 |
| [obsidian_cmd](modules/obsidian_cmd.md) | 1 | 4 |
| [plugins_cmd](modules/plugins_cmd.md) | 1 | 4 |
| [prepare_extractors_cmd](modules/prepare_extractors_cmd.md) | 1 | 5 |
| [publication_candidate_cmd](modules/publication_candidate_cmd.md) | 1 | 10 |
| [query_cmd](modules/query_cmd.md) | 1 | 3 |
| [queue_cmd](modules/queue_cmd.md) | 1 | 1 |
| [reference_cmd](modules/reference_cmd.md) | 1 | 4 |
| [review_cmd](modules/review_cmd.md) | 1 | 5 |
| [search_cmd](modules/search_cmd.md) | 1 | 2 |
| [site_cmd](modules/site_cmd.md) | 1 | 6 |
| [skills_cmd](modules/skills_cmd.md) | 1 | 2 |
| [status_cmd](modules/status_cmd.md) | 1 | 12 |
| [task_cmd](modules/task_cmd.md) | 1 | 7 |
| [team_cmd](modules/team_cmd.md) | 1 | 8 |
| [uninstall_cmd](modules/uninstall_cmd.md) | 1 | 8 |
| [planner](modules/planner.md) | 1 | 5 |
| [fastapi_contracts](modules/fastapi_contracts.md) | 1 | 0 |
| [go_extractor](modules/go_extractor.md) | 1 | 5 |
| [haskell_extractor](modules/haskell_extractor.md) | 1 | 4 |
| [rust_extractor](modules/rust_extractor.md) | 1 | 4 |
| [analysis_targets](modules/analysis_targets.md) | 1 | 9 |
| [bootstrap_recovery](modules/bootstrap_recovery.md) | 1 | 10 |
| [canonical_pages](modules/canonical_pages.md) | 1 | 3 |
| [capability_diagnostics](modules/capability_diagnostics.md) | 1 | 9 |
| [documentation_claim_evidence](modules/documentation_claim_evidence.md) | 1 | 4 |
| [documentation_model_policy](modules/documentation_model_policy.md) | 1 | 2 |
| [export](modules/export.md) | 1 | 10 |
| [documentation_run_prepare](modules/documentation_run_prepare.md) | 1 | 9 |
| [drift_action](modules/drift_action.md) | 1 | 7 |
| [drift_comparison](modules/drift_comparison.md) | 1 | 6 |
| [drift_effects](modules/drift_effects.md) | 1 | 5 |
| [drift_history](modules/drift_history.md) | 1 | 19 |
| [drift_section_budget](modules/drift_section_budget.md) | 1 | 2 |
| [drift_view_projection](modules/drift_view_projection.md) | 1 | 28 |
| [evidence_explanation](modules/evidence_explanation.md) | 1 | 5 |
| [historical_release](modules/historical_release.md) | 1 | 21 |
| [inventory_trust](modules/inventory_trust.md) | 1 | 5 |
| [large_draft_policy](modules/large_draft_policy.md) | 1 | 2 |
| [mcp_server](modules/mcp_server.md) | 1 | 35 |
| [module_coverage](modules/module_coverage.md) | 1 | 6 |
| [native_inspection](modules/native_inspection.md) | 1 | 5 |
| [obsidian](modules/obsidian.md) | 1 | 12 |
| [plugin_samples](modules/plugin_samples.md) | 1 | 1 |
| [publication_references](modules/publication_references.md) | 1 | 3 |
| [scoped_sync_repair](modules/scoped_sync_repair.md) | 1 | 16 |
| [source_path_diagnostics](modules/source_path_diagnostics.md) | 1 | 5 |
| [storage_usage](modules/storage_usage.md) | 1 | 5 |
| [sync_analysis_storage](modules/sync_analysis_storage.md) | 1 | 5 |
| [sync_generated_sections](modules/sync_generated_sections.md) | 1 | 11 |
| [task_compact_delivery](modules/task_compact_delivery.md) | 1 | 4 |
| [typescript_helper_identity](modules/typescript_helper_identity.md) | 1 | 4 |
| [unrecorded_pages](modules/unrecorded_pages.md) | 1 | 17 |
| [upgrade_runtime](modules/upgrade_runtime.md) | 1 | 16 |
| [wiki_scaffold](modules/wiki_scaffold.md) | 1 | 0 |
| [yaml_formats](modules/yaml_formats.md) | 1 | 1 |
| [engine](modules/engine.md) | 1 | 8 |
| [extract_format](modules/extract_format.md) | 1 | 2 |
| [knowledge_stream_audit](modules/knowledge_stream_audit.md) | 1 | 13 |
| [lockfile](modules/lockfile.md) | 1 | 1 |
| [maintenance_queue_format](modules/maintenance_queue_format.md) | 1 | 1 |
| [maintenance_shapes](modules/maintenance_shapes.md) | 1 | 2 |
| [packet_field_policy](modules/packet_field_policy.md) | 1 | 1 |
| [search_discovery_capture](modules/search_discovery_capture.md) | 1 | 9 |
| [search_lexical](modules/search_lexical.md) | 1 | 3 |
| [surface_index_format](modules/surface_index_format.md) | 1 | 3 |
| [wiki_operations](modules/wiki_operations.md) | 1 | 6 |
| [render_summary](modules/render_summary.md) | 0 | 3 |
| [esbuild.config](modules/esbuild.config.md) | 0 | 0 |
| [llm-wiki_main](modules/llm-wiki_main.md) | 0 | 0 |
| [src_main](modules/src_main.md) | 0 | 0 |
| [git_transport](modules/git_transport.md) | 0 | 5 |
| [publish](modules/publish.md) | 0 | 7 |
| [wiki-candidate_prepare](modules/wiki-candidate_prepare.md) | 0 | 8 |
| [provider](modules/provider.md) | 0 | 2 |
| [run](modules/run.md) | 0 | 4 |
| [observe](modules/observe.md) | 0 | 1 |
| [bind](modules/bind.md) | 0 | 1 |
| [deliver](modules/deliver.md) | 0 | 5 |
| [cli](modules/cli.md) | 0 | 43 |
| [engine___init__](modules/engine___init__.md) | 0 | 27 |
| [eval_lite___init__](modules/eval_lite___init__.md) | 0 | 1 |
| [detectors](modules/detectors.md) | 0 | 0 |
| [styles](modules/styles.md) | 0 | 0 |
| [extractors___init__](modules/extractors___init__.md) | 0 | 0 |
| [ts_extractor](modules/ts_extractor.md) | 0 | 5 |
| [instruction_ownership](modules/instruction_ownership.md) | 0 | 2 |
| [knowledge_maintenance](modules/knowledge_maintenance.md) | 0 | 23 |
| [large_draft_preview](modules/large_draft_preview.md) | 0 | 17 |
| [sync_range](modules/sync_range.md) | 0 | 25 |

## External dependencies

### python

- **Used:** `agent-wiki-cli`, `markdown-it`, `mcp`, `pydantic`, `pyyaml`, `tokenizers`, `tomli`, `uvicorn`
- ⚠️ **Undeclared:** `agent-wiki-cli`, `markdown-it`
- **Unused (declared, not imported):** `llm-wiki-engine`, `markdown-it-py`, `mdurl`, `pyyaml`

### typescript

- **Used:** `builtin-modules`, `esbuild`, `obsidian`

## Notes

Per-concept evidence diagnosis consumes the shared read view and model without
extracting source or writing state. Lint and detailed query explanations use it
separately from aggregate observability, preserving that module's privacy boundary.

The command-line dispatcher is the composition root: it imports command and
service modules so one parser can route the complete product surface. The high
fan-out on `cli` is therefore expected. `validation`, `config`,
`source_snapshot`, `wiki_surface`, and the service contracts have high fan-in
because they centralize boundary rules and shared records rather than product
orchestration.

Nothing imports a cycle into existence at load time. The groups listed above
reach each other only from inside function bodies or under `TYPE_CHECKING`,
which is the boundary each of them was built to have: `calibration` keeps its
initializer free of implementation imports so the OCI stack loads only when a
calibration capability is requested, and `documentation_run` crosses into it
through signature-preserving adapters rather than at module scope. Those lazy
edges are still real coupling, so they count toward fan-in and fan-out; they
just impose no ordering constraint. Keep it that way — a module-scope import
added inside one of these groups would turn it into a genuine cycle.

The MCP implementation remains lazy so the base CLI does not require its
optional stack. The `mcp` extra explicitly declares the SDK, Pydantic types/settings and Uvicorn used by
the installed integration. HTTP transport and its server dependency remain
optional. The bundled Rust, Go, and TypeScript
extractor helpers ship their own manifests but are excluded from project-source
discovery, so no language section here can judge their declared crates and
packages; `llm-wiki lint` reports those manifest scopes as skipped rather than
guessing that their dependencies are unused. Extractor plugins are discovered
dynamically and may not appear as ordinary import edges.

This page is a static projection. Conditional imports, runtime plugin loading,
and generated JavaScript bundle wiring can change effective dependencies. For
startup implications, continue with [load order](load-order.md).

Python dependency and import-reference inventories include class bodies, methods and nested scopes. A dependency record describes coupling; model aliases, inheritance, API response aliases and CLI dispatch separately require matching captured module bindings. Local imports do not become module namespace bindings merely because they appear in this inventory.

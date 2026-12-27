# project_views

**Entry point:** `drift_view_projection.project_views`
**Modules involved:** [api_contracts](../modules/api_contracts.md), [bootstrap_runtime](../modules/bootstrap_runtime.md), [drift_admission](../modules/drift_admission.md), [drift_evidence](../modules/drift_evidence.md), [drift_owners](../modules/drift_owners.md), [drift_sections](../modules/drift_sections.md), [drift_view_projection](../modules/drift_view_projection.md), [pack_interfaces](../modules/pack_interfaces.md), [source_selection](../modules/source_selection.md), [validation](../modules/validation.md), [wiki_surface](../modules/wiki_surface.md)

> Consume only after snapshot verification and alongside mapping coverage.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_evidence.Collector`
2. `validation.portable_path_key`
3. `validation.portable_path_key`
4. `pack_interfaces.using_pack`
5. `drift_owners._generator_inventory`
6. `bootstrap_runtime._prepare_bootstrap_page_maps`
7. `validation.portable_path_key`
8. `drift_sections._wiki_root`
9. `wiki_surface.canonical_path`
10. `pack_interfaces.using_pack`
11. `wiki_surface.canonical_path`
12. `bootstrap_runtime._generate_workflow_md`
13. `validation.portable_path_key`
14. `wiki_surface.canonical_path`
15. `bootstrap_runtime._generate_api_contracts_md`
16. `api_contracts.link_entry_point_flows`
17. `source_selection.locate_exact_repository_path`
18. `drift_sections._wiki_root`
19. `wiki_surface.canonical_path`
20. `drift_admission.named_paths`

## Touches

- [api_contracts](../modules/api_contracts.md)
- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [drift_admission](../modules/drift_admission.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_owners](../modules/drift_owners.md)
- [drift_sections](../modules/drift_sections.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [source_selection](../modules/source_selection.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

## Behavior

This workflow starts at `drift_view_projection.project_views`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

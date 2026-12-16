# prepare__158180a0d45a

**Entry point:** `prepare.prepare`
**Modules involved:** [documentation_native](../modules/documentation_native.md), [helper_cache](../modules/helper_cache.md), [helper_preparation](../modules/helper_preparation.md), [helper_runtime](../modules/helper_runtime.md), [knowledge_evidence](../modules/knowledge_evidence.md), [knowledge_loader](../modules/knowledge_loader.md), [publication_config](../modules/publication_config.md), [source_retirement](../modules/source_retirement.md), [wiki-candidate_prepare](../modules/wiki-candidate_prepare.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `publication_config.load_publication_config`
2. `publication_config.publication_source_root`
3. `publication_config.publication_path`
4. `helper_preparation.selected_helper_languages`
5. `helper_cache.ensure_helper`
6. `knowledge_evidence.hash_json`
7. `publication_config.publication_path`
8. `knowledge_loader.load_knowledge_state`
9. `helper_runtime.helper_operation`
10. `documentation_native.evaluate_documentation_native_freshness`
11. `source_retirement.retired_entity_mappings`

## Touches

- [documentation_native](../modules/documentation_native.md)
- [helper_cache](../modules/helper_cache.md)
- [helper_preparation](../modules/helper_preparation.md)
- [helper_runtime](../modules/helper_runtime.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_loader](../modules/knowledge_loader.md)
- [publication_config](../modules/publication_config.md)
- [source_retirement](../modules/source_retirement.md)
- [wiki-candidate_prepare](../modules/wiki-candidate_prepare.md)

## Behavior

This workflow starts at `prepare.prepare`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

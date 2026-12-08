# report_storage

**Entry point:** `doctor_cmd._report_storage`
**Modules involved:** [doctor_cmd](../modules/doctor_cmd.md), [knowledge_cmd](../modules/knowledge_cmd.md), [knowledge_storage_diagnostics](../modules/knowledge_storage_diagnostics.md), [paths](../modules/paths.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `knowledge_storage_diagnostics.storage_report`
2. `knowledge_cmd._wiki_root`
3. `paths.render_shell_command`

## Touches

- [doctor_cmd](../modules/doctor_cmd.md)
- [knowledge_cmd](../modules/knowledge_cmd.md)
- [knowledge_storage_diagnostics](../modules/knowledge_storage_diagnostics.md)
- [paths](../modules/paths.md)

## Behavior

This workflow starts at `doctor_cmd._report_storage`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# guarded_script

**Entry point:** `drift_history._guarded_script`
**Modules involved:** [drift_history](../modules/drift_history.md), [drift_report](../modules/drift_report.md), [entrypoints](../modules/entrypoints.md), [python_bindings](../modules/python_bindings.md), [python_extractor](../modules/python_extractor.md)

> Reconstruct the narrow, unambiguous src-layout console-script case.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `drift_report._require`
2. `entrypoints._parse_scripts_section`
3. `drift_report._require`
4. `entrypoints._detect_process`
5. `entrypoints._slug`
6. `entrypoints._slug`
7. `entrypoints._slug`
8. `drift_report._require`
9. `python_extractor._is_main_guard`
10. `drift_report._require`
11. `python_bindings._scope_names`

## Touches

- [drift_history](../modules/drift_history.md)
- [drift_report](../modules/drift_report.md)
- [entrypoints](../modules/entrypoints.md)
- [python_bindings](../modules/python_bindings.md)
- [python_extractor](../modules/python_extractor.md)

## Behavior

This workflow starts at `drift_history._guarded_script`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

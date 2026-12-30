# drift_action

**Entry point:** `main` (`process`)
**Source:** [drift_action](../modules/drift_action.md)
**Modules touched:** [api_contracts](../modules/api_contracts.md), [bootstrap_runtime](../modules/bootstrap_runtime.md), [canonical_json](../modules/canonical_json.md), [change_selection](../modules/change_selection.md), and 57 more

**Complete modules touched:**

- [api_contracts](../modules/api_contracts.md)
- [bootstrap_runtime](../modules/bootstrap_runtime.md)
- [canonical_json](../modules/canonical_json.md)
- [change_selection](../modules/change_selection.md)
- [common](../modules/common.md)
- [described_pages](../modules/described_pages.md)
- [domain_pack](../modules/domain_pack.md)
- [drift_action](../modules/drift_action.md)
- [drift_admission](../modules/drift_admission.md)
- [drift_check](../modules/drift_check.md)
- [drift_comparison](../modules/drift_comparison.md)
- [drift_content](../modules/drift_content.md)
- [drift_dependencies](../modules/drift_dependencies.md)
- [drift_dependents](../modules/drift_dependents.md)
- [drift_evidence](../modules/drift_evidence.md)
- [drift_facts](../modules/drift_facts.md)
- [drift_history](../modules/drift_history.md)
- [drift_mapping](../modules/drift_mapping.md)
- [drift_openapi](../modules/drift_openapi.md)
- [drift_owners](../modules/drift_owners.md)
- [drift_ownership](../modules/drift_ownership.md)
- [drift_projection](../modules/drift_projection.md)
- [drift_python](../modules/drift_python.md)
- [drift_reachability](../modules/drift_reachability.md)
- [drift_render](../modules/drift_render.md)
- [drift_report](../modules/drift_report.md)
- [drift_sections](../modules/drift_sections.md)
- [drift_snapshots](../modules/drift_snapshots.md)
- [drift_view_projection](../modules/drift_view_projection.md)
- [drift_views](../modules/drift_views.md)
- [extractor_helpers](../modules/extractor_helpers.md)
- [gitignore](../modules/gitignore.md)
- [helper_cache](../modules/helper_cache.md)
- [helper_runtime](../modules/helper_runtime.md)
- [host](../modules/host.md)
- [io](../modules/io.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)
- [knowledge_orchestration](../modules/knowledge_orchestration.md)
- [knowledge_storage](../modules/knowledge_storage.md)
- [knowledge_storage_io](../modules/knowledge_storage_io.md)
- [markdown_sections](../modules/markdown_sections.md)
- [pack_interfaces](../modules/pack_interfaces.md)
- [page_custody](../modules/page_custody.md)
- [path_policy](../modules/path_policy.md)
- [progress](../modules/progress.md)
- [publication_contracts](../modules/publication_contracts.md)
- [publication_impact](../modules/publication_impact.md)
- [publication_links](../modules/publication_links.md)
- [redaction](../modules/redaction.md)
- [request_json](../modules/request_json.md)
- [source_retirement](../modules/source_retirement.md)
- [source_selection](../modules/source_selection.md)
- [source_snapshot](../modules/source_snapshot.md)
- [sync_analysis](../modules/sync_analysis.md)
- [sync_manifest](../modules/sync_manifest.md)
- [sync_ownership](../modules/sync_ownership.md)
- [sync_transitions](../modules/sync_transitions.md)
- [team](../modules/team.md)
- [typescript_helper_identity](../modules/typescript_helper_identity.md)
- [validation](../modules/validation.md)
- [wiki_surface](../modules/wiki_surface.md)

**Related modules:** [change_selection](../modules/change_selection.md), [drift_check](../modules/drift_check.md), [drift_ownership](../modules/drift_ownership.md), [drift_render](../modules/drift_render.md), and 3 more

**Complete related modules:**

- [change_selection](../modules/change_selection.md)
- [drift_check](../modules/drift_check.md)
- [drift_ownership](../modules/drift_ownership.md)
- [drift_render](../modules/drift_render.md)
- [drift_report](../modules/drift_report.md)
- [drift_snapshots](../modules/drift_snapshots.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as _compare
    participant p2 as _unavailable
    participant p3 as delivery_id
    participant p4 as render_drift_reports
    participant p5 as _Event
    participant p6 as select_diff_range
    participant p7 as _redacted_report
    participant p8 as _gap (src/llm_wiki_cli/services/drift_check.py)
    participant p9 as _portable_path
    participant p10 as _trusted_helpers
    participant p11 as open_drift_snapshots
    participant p12 as evaluate_ownership
    participant p13 as _annotations
    participant p14 as _markdown
    participant p15 as _checked_inputs
    participant p16 as ownership_root
    participant p17 as validate_drift_report
    participant p18 as _safe_diff_path
    participant p19 as _detail_rows
    participant p20 as _authority
    participant p21 as _resolve_endpoint
    participant p22 as _wiki_changes
    participant p23 as _redact_fields
    participant p24 as verify_generated_content
    participant p25 as lookup_helper
    participant p26 as _parse_diff_changes
    participant p27 as _structural
    participant p28 as _manifest_changed
    participant p29 as argparse.ArgumentParser
    participant p30 as parser.add_argument
    p0->>p1: _compare
    p0->>p2: _unavailable
    p0->>p3: delivery_id
    p0->>p4: render_drift_reports
    p0->>p5: _Event
    p1->>p6: select_diff_range
    p4->>p7: _redacted_report
    p2->>p8: _gap (src/llm_wiki_cli/services/drift_check.py)
    p4->>p9: _portable_path
    p1->>p10: _trusted_helpers
    p1->>p11: open_drift_snapshots
    p1->>p12: evaluate_ownership
    p4->>p13: _annotations
    p4->>p14: _markdown
    p11->>p15: _checked_inputs
    p12->>p16: ownership_root
    p7->>p17: validate_drift_report
    p6->>p18: _safe_diff_path
    p14->>p19: _detail_rows
    p12->>p20: _authority
    p6->>p21: _resolve_endpoint
    p12->>p22: _wiki_changes
    p7->>p23: _redact_fields
    p12->>p24: verify_generated_content
    p10->>p25: lookup_helper
    p6->>p26: _parse_diff_changes
    p12->>p27: _structural
    p12->>p28: _manifest_changed
    p0-->>p29: argparse.ArgumentParser(allow_abbrev=False)
    p0-->>p30: parser.add_argument('--repo', type=Path, required=True)
```

> Call sequence diagram shows 30 of 2468 interactions; 2438 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 730 (729 omitted); unresolved 1 of 880 (879 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/drift_action.py:main` | 1 | - | unresolved | 9 |
| `src/llm_wiki_cli/services/drift_action.py:main` | 1 | - | external | 5 |
| `src/llm_wiki_cli/services/change_selection.py:select_diff_range` | 18 | [src/llm_wiki_cli/services/change_selection.py](../modules/change_selection.md) | internal | 5 |
| `src/llm_wiki_cli/services/change_selection.py:parse_diff_range` | 19 | - | external | 5 |
| `src/llm_wiki_cli/services/change_selection.py:parse_diff_range` | 19 | - | unresolved | 7 |
| `src/llm_wiki_cli/services/change_selection.py:_safe_diff_path` | 32 | - | external | 3 |
| `src/llm_wiki_cli/services/change_selection.py:_safe_diff_path` | 32 | - | unresolved | 4 |
| `src/llm_wiki_cli/services/change_selection.py:_safe_diff_path` | 32 | [src/llm_wiki_cli/services/change_selection.py](../modules/change_selection.md) | internal | 1 |
> Omission summary shows 8 of 573 groups; 565 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 859; effect analysis evaluated: 640, partial: 46, unavailable: 173. Counts include steps omitted from the displayed trace.

Collector observations for 686 source steps with known totals: observed: 3858, emitted: 3608, omitted: 250. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `fields` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `field.name.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `vars` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `args.pop` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `args.pop` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_Event` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. argparse.ArgumentParser"]
    s3["3. parser.add_argument"]
    s4["4. parser.add_argument"]
    s5["5. fields"]
    s6["6. parser.add_argument"]
    s7["7. field.name.replace"]
    s8["8. vars"]
    s9["9. parser.parse_args"]
    s10["10. args.pop"]
    s11["11. args.pop"]
    s12["12. _Event"]
    s1 -. "argparse.ArgumentParser(allow_abbrev=False)" .-> s2
    s1 -. "parser.add_argument('--repo', type=Path, required=True)" .-> s3
    s1 -. "parser.add_argument('--helper-cache-dir', type=Path)" .-> s4
    s1 -. "fields(_Event)" .-> s5
    s1 -. "parser.add_argument(..., required=True)" .-> s6
    s1 -. "field.name.replace('_', '-')" .-> s7
    s1 -. "vars(parser.parse_args(...))" .-> s8
    s1 -. "parser.parse_args(argv)" .-> s9
    s1 -. "args.pop('repo')" .-> s10
    s1 -. "args.pop('helper_cache_dir')" .-> s11
    s1 -->|"_Event(**=args)"| s12
    b0["mutation args.pop"]
    s1 -. "mutation args.pop" .-> b0
    b1["mutation args.pop"]
    s1 -. "mutation args.pop" .-> b1
    b2["output sys.stdout.write"]
    s1 -. "output sys.stdout.write" .-> b2
    click s1 "../modules/drift_action.md"
    click s12 "../modules/drift_action.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv: list[str] \| None` | `Path`, `Path`, `_Event` | `report[...]` | `2`, `2`, `rendered.exit_code` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `fields` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `field.name.replace` | - | - | - | - |
| `vars` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `args.pop` | - | - | - | - |
| `args.pop` | - | - | - | - |
| `_Event` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 89 | `argparse.ArgumentParser(allow_abbrev=False)` |
| main | parser.add_argument | 90 | `parser.add_argument('--repo', type=Path, required=True)` |
| main | parser.add_argument | 91 | `parser.add_argument('--helper-cache-dir', type=Path)` |
| main | fields | 92 | `fields(_Event)` |
| main | parser.add_argument | 93 | `parser.add_argument(..., required=True)` |
| main | field.name.replace | 93 | `field.name.replace('_', '-')` |
| main | vars | 94 | `vars(parser.parse_args(...))` |
| main | parser.parse_args | 94 | `parser.parse_args(argv)` |
| main | args.pop | 95 | `args.pop('repo')` |
| main | args.pop | 96 | `args.pop('helper_cache_dir')` |
| main | _Event | 97 | `_Event(**=args)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `args.pop` | `main` | 95 |
| mutation | `args.pop` | `main` | 96 |
| output | `sys.stdout.write` | `main` | 112 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 89 |
| unresolved_call | `main` | `parser.add_argument` | 90 |
| unresolved_call | `main` | `parser.add_argument` | 91 |
| external_call | `main` | `fields` | 92 |
| unresolved_call | `main` | `parser.add_argument` | 93 |
| unresolved_call | `main` | `field.name.replace` | 93 |
| external_call | `main` | `vars` | 94 |
| unresolved_call | `main` | `parser.parse_args` | 94 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

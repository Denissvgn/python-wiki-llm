# llm-wiki

**Entry point:** `main` (`process`)
**Source:** [cli](../modules/cli.md)
**Modules touched:** [analysis_compatibility](../modules/analysis_compatibility.md), [cli](../modules/cli.md), [cli_declarations](../modules/cli_declarations.md), [helper_runtime](../modules/helper_runtime.md), and 3 more

**Complete modules touched:**

- [analysis_compatibility](../modules/analysis_compatibility.md)
- [cli](../modules/cli.md)
- [cli_declarations](../modules/cli_declarations.md)
- [helper_runtime](../modules/helper_runtime.md)
- [progress](../modules/progress.md)
- [resource_diagnostics](../modules/resource_diagnostics.md)
- [sync_service](../modules/sync_service.md)

**Related modules:** [analysis_compatibility](../modules/analysis_compatibility.md), [cli_declarations](../modules/cli_declarations.md), [commands___init__](../modules/commands___init__.md), [config](../modules/config.md), and 5 more

**Complete related modules:**

- [analysis_compatibility](../modules/analysis_compatibility.md)
- [cli_declarations](../modules/cli_declarations.md)
- [commands___init__](../modules/commands___init__.md)
- [config](../modules/config.md)
- [helper_runtime](../modules/helper_runtime.md)
- [progress](../modules/progress.md)
- [resource_diagnostics](../modules/resource_diagnostics.md)
- [runtime_output](../modules/runtime_output.md)
- [sync_service](../modules/sync_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as _build_parser
    participant p2 as _report_cli_errors
    participant p3 as _helper_preparation_policy
    participant p4 as comparison_scope
    participant p5 as _dispatch_command
    participant p6 as helper_operation
    participant p7 as uses_sync_check_options
    participant p8 as _register_commands
    participant p9 as _add_helper_preparation_arguments
    participant p10 as resource_failure_hint
    participant p11 as _add_init_command
    participant p12 as _add_extract_command
    participant p13 as _add_lint_command
    participant p14 as _add_prepare_extractors_command
    participant p15 as _add_ci_check_command
    participant p16 as _add_knowledge_command
    participant p17 as _add_team_command
    participant p18 as _add_trigger_agent_command
    participant p19 as _add_bootstrap_command
    participant p20 as _add_generate_prompt_command
    participant p21 as _add_metrics_command
    participant p22 as _add_review_command
    participant p23 as _add_search_command
    participant p24 as _add_status_command
    participant p25 as _add_queue_command
    participant p26 as _add_maintenance_command
    participant p27 as _add_query_command
    participant p28 as _add_task_context_command
    participant p29 as getattr (src/llm_wiki_cli/cli.py:main)
    participant p30 as parser.parse_args
    p0->>p1: _build_parser
    p0->>p2: _report_cli_errors
    p0->>p3: _helper_preparation_policy
    p0->>p4: comparison_scope
    p0->>p5: _dispatch_command
    p0->>p6: helper_operation
    p0->>p7: uses_sync_check_options
    p1->>p8: _register_commands
    p1->>p9: _add_helper_preparation_arguments
    p2->>p10: resource_failure_hint
    p8->>p11: _add_init_command
    p8->>p12: _add_extract_command
    p8->>p13: _add_lint_command
    p8->>p14: _add_prepare_extractors_command
    p8->>p15: _add_ci_check_command
    p8->>p16: _add_knowledge_command
    p8->>p17: _add_team_command
    p8->>p18: _add_trigger_agent_command
    p8->>p19: _add_bootstrap_command
    p8->>p20: _add_generate_prompt_command
    p8->>p21: _add_metrics_command
    p8->>p22: _add_review_command
    p8->>p23: _add_search_command
    p8->>p24: _add_status_command
    p8->>p25: _add_queue_command
    p8->>p26: _add_maintenance_command
    p8->>p27: _add_query_command
    p8->>p28: _add_task_context_command
    p0-->>p29: getattr (src/llm_wiki_cli/cli.py:main)(args, 'comparison_policy', 'auto')
    p0-->>p30: parser.parse_args
```

> Call sequence diagram shows 30 of 904 interactions; 874 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 61 (60 omitted); unresolved 1 of 678 (677 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/cli_declarations.py:_build_parser` | 2 | - | external | 1 |
| `src/llm_wiki_cli/cli_declarations.py:_build_parser` | 2 | - | unresolved | 2 |
| `src/llm_wiki_cli/cli_declarations.py:_register_commands` | 6 | [src/llm_wiki_cli/cli_declarations.py](../modules/cli_declarations.md) | internal | 19 |
| `src/llm_wiki_cli/cli_declarations.py:_add_reference_command` | 7 | - | unresolved | 9 |
| `src/llm_wiki_cli/cli_declarations.py:_add_init_command` | 17 | - | unresolved | 9 |
| `src/llm_wiki_cli/cli_declarations.py:_add_init_command` | 17 | [src/llm_wiki_cli/cli_declarations.py](../modules/cli_declarations.md) | internal | 2 |
| `src/llm_wiki_cli/cli_declarations.py:_add_helper_cache_argument` | 24 | - | unresolved | 1 |
| `src/llm_wiki_cli/cli_declarations.py:_add_source_selection_argument` | 29 | - | unresolved | 1 |
> Omission summary shows 8 of 120 groups; 112 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 166; effect analysis evaluated: 163, partial: 2, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 165 source steps with known totals: observed: 423, emitted: 406, omitted: 17. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_build_parser` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument (src/llm_wiki_cli/cli_declarations.py:_build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers (src/llm_wiki_cli/cli_declarations.py:_build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_register_commands` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `_add_reference_command` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `subparsers.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers (src/llm_wiki_cli/cli_decl…py:_add_reference_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `behavior.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. _build_parser"]
    s3["3. argparse.ArgumentParser"]
    s4["4. parser.add_argument (src/llm_wiki_cli/cli_declarations.py:_build_parser)"]
    s5["5. parser.add_subparsers (src/llm_wiki_cli/cli_declarations.py:_build_parser)"]
    s6["6. _register_commands"]
    s7["7. _add_reference_command"]
    s8["8. subparsers.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)"]
    s9["9. parser.add_subparsers (src/llm_wiki_cli/cli_decl…py:_add_reference_command)"]
    s10["10. actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)"]
    s11["11. actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)"]
    s12["12. behavior.add_argument"]
    s1 -->|"_build_parser(data not statically known)"| s2
    s2 -. "argparse.ArgumentParser(description='LLM Wiki CLI')" .-> s3
    s2 -. "parser.add_argument (src/llm_wiki_cli/cli_declarations.py:_build_parser)('--version', action='version', version=...)" .-> s4
    s2 -. "parser.add_subparsers (src/llm_wiki_cli/cli_declarations.py:_build_parser)(dest='command', required=True)" .-> s5
    s2 -->|"_register_commands(subparsers)"| s6
    s6 -->|"_add_reference_command(subparsers)"| s7
    s7 -. "subparsers.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)('reference', help='Export deterministic command and behavior reference data')" .-> s8
    s7 -. "parser.add_subparsers (src/llm_wiki_cli/cli_decl…py:_add_reference_command)(dest='reference_action', required=True)" .-> s9
    s7 -. "actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)('cli', help='Export the installed llm-wiki command contract')" .-> s10
    s7 -. "actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)(…)" .-> s11
    s7 -. "behavior.add_argument('--input', help='Render a saved behavior facts contract')" .-> s12
    click s1 "../modules/cli.md"
    click s2 "../modules/cli_declarations.md"
    click s6 "../modules/cli_declarations.md"
    click s7 "../modules/cli_declarations.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | - | `args.helper_preparation` | `none` |
| `_build_parser` | - | `__version__` | - | `parser` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument (src/llm_wiki_cli/cli_declarations.py:_build_parser)` | - | - | - | - |
| `parser.add_subparsers (src/llm_wiki_cli/cli_declarations.py:_build_parser)` | - | - | - | - |
| `_register_commands` | `subparsers` | - | - | - |
| `_add_reference_command` | `subparsers` | - | - | - |
| `subparsers.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)` | - | - | - | - |
| `parser.add_subparsers (src/llm_wiki_cli/cli_decl…py:_add_reference_command)` | - | - | - | - |
| `actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)` | - | - | - | - |
| `actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command)` | - | - | - | - |
| `behavior.add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | _build_parser | 171 | `_build_parser(data not statically known)` |
| _build_parser | argparse.ArgumentParser | 221 | `argparse.ArgumentParser(description='LLM Wiki CLI')` |
| _build_parser | parser.add_argument (src/llm_wiki_cli/cli_declarations.py:_build_parser) | 222 | `parser.add_argument('--version', action='version', version=...)` |
| _build_parser | parser.add_subparsers (src/llm_wiki_cli/cli_declarations.py:_build_parser) | 225 | `parser.add_subparsers(dest='command', required=True)` |
| _build_parser | _register_commands | 226 | `_register_commands(subparsers)` |
| _register_commands | _add_reference_command | 283 | `_add_reference_command(subparsers)` |
| _add_reference_command | subparsers.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command) | 2790 | `subparsers.add_parser('reference', help='Export deterministic command and behavior reference data')` |
| _add_reference_command | parser.add_subparsers (src/llm_wiki_cli/cli_decl…py:_add_reference_command) | 2793 | `parser.add_subparsers(dest='reference_action', required=True)` |
| _add_reference_command | actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command) | 2794 | `actions.add_parser('cli', help='Export the installed llm-wiki command contract')` |
| _add_reference_command | actions.add_parser (src/llm_wiki_cli/cli_decl…py:_add_reference_command) | 2797 | `actions.add_parser('behavior', help='Export installed package, setup, storage, task and skill declarations')` |
| _add_reference_command | behavior.add_argument | 2801 | `behavior.add_argument('--input', help='Render a saved behavior facts contract')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_build_parser` | `argparse.ArgumentParser` | 221 |
| unresolved_call | `_build_parser` | `parser.add_argument` | 222 |
| unresolved_call | `_build_parser` | `parser.add_subparsers` | 225 |
| unresolved_call | `_add_reference_command` | `subparsers.add_parser` | 2790 |
| unresolved_call | `_add_reference_command` | `parser.add_subparsers` | 2793 |
| unresolved_call | `_add_reference_command` | `actions.add_parser` | 2794 |
| unresolved_call | `_add_reference_command` | `actions.add_parser` | 2797 |
| unresolved_call | `_add_reference_command` | `behavior.add_argument` | 2801 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

Serves as the installed `llm-wiki` process entry point. It builds the full
argument parser, handles version output, and dispatches the selected command to
its command or service module. Missing commands are rejected with usage
guidance; validated
path-policy failures are rendered as concise errors and return a nonzero
process status.

The knowledge inspection/comparison parsers accept continuation, exact review identity, record ordinal and byte offset. These arguments reach the same storage review owner; they do not enable setup, mutation or broader validation than the requested read scope. Compact JSON byte limits include the final CLI newline.

The doctor target-runtime branch routes to the bounded committed-metadata diagnostic. Its declaration file is data and cannot supply executable commands. Known mismatch/unknown results return status 2; matching declarations return 0 while preserving the requirement for fresh target-native proof. This branch does not inventory application sources or mutate wiki data.

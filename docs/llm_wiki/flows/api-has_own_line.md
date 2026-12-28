# has_own_line

**Entry point:** `has_own_line` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as has_own_line
    participant p1 as (…).isdisjoint
    participant p2 as _changed_lines
    participant p3 as set().union
    participant p4 as set
    participant p5 as map
    participant p6 as _found_on
    participant p7 as line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)
    participant p8 as line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)
    participant p9 as version.split
    participant p10 as page.split
    participant p11 as line.startswith
    participant p12 as (…).split
    participant p13 as split_table_row
    participant p14 as line.strip (src/llm_wiki_engine/markd…ections.py:split_table_row)
    participant p15 as stripped.startswith
    participant p16 as stripped.endswith
    participant p17 as len
    participant p18 as current.extend
    participant p19 as current.append
    participant p20 as cells.append
    participant p21 as (…).join(…).strip
    participant p22 as ''.join
    p0-->>p1: (…).isdisjoint(_found_on(...))
    p0->>p2: _changed_lines
    p0-->>p3: set().union(...)
    p0-->>p4: set
    p0-->>p5: map(_found_on, others)
    p0->>p6: _found_on
    p2-->>p7: line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)
    p6-->>p8: line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)
    p2-->>p9: version.split('\n')
    p6-->>p10: page.split('\n')
    p2-->>p7: line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)
    p6-->>p11: line.startswith('|')
    p2-->>p12: (…).split('\n')
    p6->>p13: split_table_row
    p13-->>p14: line.strip (src/llm_wiki_engine/markd…ections.py:split_table_row)
    p13-->>p15: stripped.startswith('|')
    p13-->>p16: stripped.endswith('|')
    p13-->>p17: len(body)
    p13-->>p17: len(body)
    p13-->>p18: current.extend((...))
    p13-->>p17: len(body)
    p13-->>p19: current.append(...)
    p13-->>p20: cells.append(...)
    p13-->>p21: (…).join(…).strip
    p13-->>p22: ''.join(current)
    p13-->>p19: current.append(character)
    p13-->>p20: cells.append(...)
    p13-->>p21: (…).join(…).strip
    p13-->>p22: ''.join(current)
```

> Call sequence diagram shows 29 of 29 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 5 (0 omitted); unresolved 21 of 21 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 4; effect analysis evaluated: 4, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 18, emitted: 18, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. has_own_line"]
    s2["2. (…).isdisjoint"]
    s3["3. _changed_lines"]
    s4["4. line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)"]
    s5["5. version.split"]
    s6["6. line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)"]
    s7["7. (…).split"]
    s8["8. set().union"]
    s9["9. set"]
    s10["10. map"]
    s11["11. _found_on"]
    s12["12. line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)"]
    s1 -. "(…).isdisjoint(_found_on(...))" .-> s2
    s1 -->|"_changed_lines(version, base)"| s3
    s3 -. "line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)(data not statically known)" .-> s4
    s3 -. "version.split('\n')" .-> s5
    s3 -. "line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)(data not statically known)" .-> s6
    s3 -. "(…).split('\n')" .-> s7
    s1 -. "set().union(...)" .-> s8
    s1 -. "set(data not statically known)" .-> s9
    s1 -. "map(_found_on, others)" .-> s10
    s1 -->|"_found_on(page)"| s11
    s11 -. "line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)(data not statically known)" .-> s12
    click s1 "../modules/merge_conflicts.md"
    click s3 "../modules/merge_conflicts.md"
    click s11 "../modules/merge_conflicts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `has_own_line` | `page: str`, `version: str`, `base: str \| None`, `others: Iterable[str]` | - | - | `...` |
| `(…).isdisjoint` | - | - | - | - |
| `_changed_lines` | `version: str`, `base: str \| None` | - | - | `...` |
| `line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)` | - | - | - | - |
| `version.split` | - | - | - | - |
| `line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)` | - | - | - | - |
| `(…).split` | - | - | - | - |
| `set().union` | - | - | - | - |
| `set` | - | - | - | - |
| `map` | - | - | - | - |
| `_found_on` | `page: str` | - | - | `...` |
| `line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| has_own_line | (…).isdisjoint | 163 | `(_changed_lines(version, base) - set().union(*map(_found_on, others))).isdisjoint(_found_on(...))` |
| has_own_line | _changed_lines | 163 | `_changed_lines(version, base)` |
| _changed_lines | line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines) | 152 | `line.strip(data not statically known)` |
| _changed_lines | version.split | 152 | `version.split('\n')` |
| _changed_lines | line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines) | 152 | `line.strip(data not statically known)` |
| _changed_lines | (…).split | 152 | `(base or '').split('\n')` |
| has_own_line | set().union | 163 | `set().union(...)` |
| has_own_line | set | 163 | `set(data not statically known)` |
| has_own_line | map | 163 | `map(_found_on, others)` |
| has_own_line | _found_on | 163 | `_found_on(page)` |
| _found_on | line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on) | 157 | `line.strip(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `has_own_line` | `(_changed_lines(version, base) - set().union(*map(_found_on, others))).isdisjoint` | 163 |
| unresolved_call | `_changed_lines` | `line.strip` | 152 |
| unresolved_call | `_changed_lines` | `version.split` | 152 |
| unresolved_call | `_changed_lines` | `(base or '').split` | 152 |
| unresolved_call | `has_own_line` | `set().union` | 163 |
| external_call | `has_own_line` | `map` | 163 |
| unresolved_call | `_found_on` | `line.strip` | 157 |
| step_limit | `has_own_line` | `first 12 steps` | 0 |

## Behavior

This flow starts at `has_own_line` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# has_text

**Entry point:** `has_text` (`api`)
**Source:** [merge_conflicts](../modules/merge_conflicts.md)
**Modules touched:** [markdown_sections](../modules/markdown_sections.md), [merge_conflicts](../modules/merge_conflicts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as has_text
    participant p1 as _found_on
    participant p2 as _changed_lines
    participant p3 as split_table_row
    participant p4 as bool
    participant p5 as ' '.join
    participant p6 as version.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)
    participant p7 as page.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)
    participant p8 as removed.isdisjoint
    participant p9 as line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)
    participant p10 as line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)
    participant p11 as page.split (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)
    participant p12 as version.split (src/llm_wiki_cli/services…onflicts.py:_changed_lines)
    participant p13 as line.startswith
    participant p14 as (…).split
    participant p15 as line.strip (src/llm_wiki_engine/markd…ections.py:split_table_row)
    participant p16 as stripped.startswith
    participant p17 as stripped.endswith
    participant p18 as len
    participant p19 as current.extend
    participant p20 as current.append
    participant p21 as cells.append
    participant p22 as (…).join(…).strip
    participant p23 as ''.join
    p0->>p1: _found_on
    p0->>p2: _changed_lines
    p1->>p3: split_table_row
    p0-->>p4: bool(...)
    p0-->>p5: ' '.join(version.split(...))
    p0-->>p6: version.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)
    p0-->>p5: ' '.join(page.split(...))
    p0-->>p7: page.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)
    p0-->>p8: removed.isdisjoint(found)
    p1-->>p9: line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)
    p2-->>p10: line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)
    p1-->>p11: page.split (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)('\n')
    p2-->>p12: version.split (src/llm_wiki_cli/services…onflicts.py:_changed_lines)('\n')
    p1-->>p13: line.startswith('|')
    p2-->>p10: line.strip (src/llm_wiki_cli/services…onflicts.py:_changed_lines)
    p2-->>p14: (…).split('\n')
    p3-->>p15: line.strip (src/llm_wiki_engine/markd…ections.py:split_table_row)
    p3-->>p16: stripped.startswith('|')
    p3-->>p17: stripped.endswith('|')
    p3-->>p18: len(body)
    p3-->>p18: len(body)
    p3-->>p19: current.extend((...))
    p3-->>p18: len(body)
    p3-->>p20: current.append(...)
    p3-->>p21: cells.append(...)
    p3-->>p22: (…).join(…).strip
    p3-->>p23: ''.join(current)
    p3-->>p20: current.append(character)
    p3-->>p21: cells.append(...)
    p3-->>p22: (…).join(…).strip
```

> Call sequence diagram shows 30 of 32 interactions; 2 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 23 of 24 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_engine/markdown_sections.py:split_table_row` | 10 | - | unresolved | 1 |
| `src/llm_wiki_cli/services/merge_conflicts.py:has_text` | 1 | [src/llm_wiki_cli/services/merge_conflicts.py](../modules/merge_conflicts.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 5, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 21, emitted: 21, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. has_text"]
    s2["2. ' '.join"]
    s3["3. version.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)"]
    s4["4. ' '.join"]
    s5["5. page.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)"]
    s6["6. _found_on"]
    s7["7. line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)"]
    s8["8. page.split (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)"]
    s9["9. line.startswith"]
    s10["10. split_table_row"]
    s11["11. line.strip (src/llm_wiki_engine/markd…ections.py:split_table_row)"]
    s12["12. stripped.startswith"]
    s1 -. "' '.join(version.split(...))" .-> s2
    s1 -. "version.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)(data not statically known)" .-> s3
    s1 -. "' '.join(page.split(...))" .-> s4
    s1 -. "page.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)(…)" .-> s5
    s1 -->|"_found_on(page)"| s6
    s6 -. "line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)(data not statically known)" .-> s7
    s6 -. "page.split (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)('\n')" .-> s8
    s6 -. "line.startswith('|')" .-> s9
    s6 -->|"split_table_row(line)"| s10
    s10 -. "line.strip (src/llm_wiki_engine/markd…ections.py:split_table_row)(data not statically known)" .-> s11
    s10 -. "stripped.startswith('|')" .-> s12
    b0["mutation current.extend"]
    s10 -. "mutation current.extend" .-> b0
    b1["mutation current.append"]
    s10 -. "mutation current.append" .-> b1
    b2["mutation cells.append"]
    s10 -. "mutation cells.append" .-> b2
    b3["mutation current.append"]
    s10 -. "mutation current.append" .-> b3
    b4["mutation cells.append"]
    s10 -. "mutation cells.append" .-> b4
    click s1 "../modules/merge_conflicts.md"
    click s6 "../modules/merge_conflicts.md"
    click s10 "../modules/markdown_sections.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `has_text` | `page: str`, `version: str`, `base: str \| None` | - | - | `True`, `...` |
| `' '.join` | - | - | - | - |
| `version.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)` | - | - | - | - |
| `' '.join` | - | - | - | - |
| `page.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text)` | - | - | - | - |
| `_found_on` | `page: str` | - | - | `...` |
| `line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)` | - | - | - | - |
| `page.split (src/llm_wiki_cli/services…rge_conflicts.py:_found_on)` | - | - | - | - |
| `line.startswith` | - | - | - | - |
| `split_table_row` | `line: str` | - | - | `[...]`, `cells` |
| `line.strip (src/llm_wiki_engine/markd…ections.py:split_table_row)` | - | - | - | - |
| `stripped.startswith` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| has_text | ' '.join | 168 | `' '.join(version.split(...))` |
| has_text | version.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text) | 168 | `version.split(data not statically known)` |
| has_text | ' '.join | 168 | `' '.join(page.split(...))` |
| has_text | page.split (src/llm_wiki_cli/services…erge_conflicts.py:has_text) | 168 | `version.split(data not statically known)` |
| has_text | _found_on | 170 | `_found_on(page)` |
| _found_on | line.strip (src/llm_wiki_cli/services…rge_conflicts.py:_found_on) | 157 | `line.strip(data not statically known)` |
| _found_on | page.split (src/llm_wiki_cli/services…rge_conflicts.py:_found_on) | 157 | `page.split('\n')` |
| _found_on | line.startswith | 158 | `line.startswith('\|')` |
| _found_on | split_table_row | 158 | `split_table_row(line)` |
| split_table_row | line.strip (src/llm_wiki_engine/markd…ections.py:split_table_row) | 543 | `line.strip(data not statically known)` |
| split_table_row | stripped.startswith | 544 | `stripped.startswith('\|')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `current.extend` | `split_table_row` | 554 |
| mutation | `current.append` | `split_table_row` | 562 |
| mutation | `cells.append` | `split_table_row` | 570 |
| mutation | `current.append` | `split_table_row` | 573 |
| mutation | `cells.append` | `split_table_row` | 575 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `has_text` | `' '.join` | 168 |
| unresolved_call | `has_text` | `version.split` | 168 |
| unresolved_call | `has_text` | `page.split` | 168 |
| unresolved_call | `_found_on` | `line.strip` | 157 |
| unresolved_call | `_found_on` | `page.split` | 157 |
| unresolved_call | `_found_on` | `line.startswith` | 158 |
| unresolved_call | `split_table_row` | `line.strip` | 543 |
| unresolved_call | `split_table_row` | `stripped.startswith` | 544 |
| step_limit | `has_text` | `first 12 steps` | 0 |

## Behavior

This flow starts at `has_text` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

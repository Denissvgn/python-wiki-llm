# open_source_conflicts

**Entry point:** `open_source_conflicts` (`api`)
**Source:** [wiki_merge](../modules/wiki_merge.md)
**Modules touched:** [wiki_merge](../modules/wiki_merge.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as open_source_conflicts
    participant p1 as commits.top.resolve
    participant p2 as Path(…).resolve
    participant p3 as Path
    participant p4 as commits.open_conflicts
    participant p5 as (…).is_relative_to
    participant p6 as path.lower().endswith
    participant p7 as path.lower
    participant p8 as len (src/llm_wiki_cli/services…e.py:open_source_conflicts)
    participant p9 as listed
    participant p10 as ', '.join
    participant p11 as len (src/llm_wiki_cli/services/wiki_merge.py:listed)
    p0-->>p1: commits.top.resolve
    p0-->>p2: Path(…).resolve
    p0-->>p3: Path(src_dir)
    p0-->>p4: commits.open_conflicts
    p0-->>p5: (…).is_relative_to(source)
    p0-->>p6: path.lower().endswith('.md')
    p0-->>p7: path.lower
    p0-->>p8: len (src/llm_wiki_cli/services…e.py:open_source_conflicts)(sources)
    p0->>p9: listed
    p9-->>p10: ', '.join(...)
    p9-->>p11: len (src/llm_wiki_cli/services/wiki_merge.py:listed)(paths)
    p9-->>p11: len (src/llm_wiki_cli/services/wiki_merge.py:listed)(paths)
```

> Call sequence diagram shows 12 of 12 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 7 of 7 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 2, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 6, emitted: 6, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. open_source_conflicts"]
    s2["2. commits.top.resolve"]
    s3["3. Path(…).resolve"]
    s4["4. Path"]
    s5["5. commits.open_conflicts"]
    s6["6. (…).is_relative_to"]
    s7["7. path.lower().endswith"]
    s8["8. path.lower"]
    s9["9. len (src/llm_wiki_cli/services…e.py:open_source_conflicts)"]
    s10["10. listed"]
    s11["11. ', '.join"]
    s12["12. len (src/llm_wiki_cli/services/wiki_merge.py:listed)"]
    s1 -. "commits.top.resolve(data not statically known)" .-> s2
    s1 -. "Path(…).resolve(…)" .-> s3
    s1 -. "Path(src_dir)" .-> s4
    s1 -. "commits.open_conflicts(data not statically known)" .-> s5
    s1 -. "(…).is_relative_to(source)" .-> s6
    s1 -. "path.lower().endswith('.md')" .-> s7
    s1 -. "path.lower(data not statically known)" .-> s8
    s1 -. "len (src/llm_wiki_cli/services…e.py:open_source_conflicts)(sources)" .-> s9
    s1 -->|"listed(sources)"| s10
    s10 -. "', '.join(...)" .-> s11
    s10 -. "len (src/llm_wiki_cli/services/wiki_merge.py:listed)(paths)" .-> s12
    click s1 "../modules/wiki_merge.md"
    click s10 "../modules/wiki_merge.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `open_source_conflicts` | `commits: WikiCommits`, `src_dir: str \| Path` | - | - | `...` |
| `commits.top.resolve` | - | - | - | - |
| `Path(…).resolve` | - | - | - | - |
| `Path` | - | - | - | - |
| `commits.open_conflicts` | - | - | - | - |
| `(…).is_relative_to` | - | - | - | - |
| `path.lower().endswith` | - | - | - | - |
| `path.lower` | - | - | - | - |
| `len (src/llm_wiki_cli/services…e.py:open_source_conflicts)` | - | - | - | - |
| `listed` | `paths: list[str]`, `limit: int` | - | - | `...` |
| `', '.join` | - | - | - | - |
| `len (src/llm_wiki_cli/services/wiki_merge.py:listed)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| open_source_conflicts | commits.top.resolve | 73 | `commits.top.resolve(data not statically known)` |
| open_source_conflicts | Path(…).resolve | 73 | `commits.top.resolve(data not statically known)` |
| open_source_conflicts | Path | 73 | `Path(src_dir)` |
| open_source_conflicts | commits.open_conflicts | 74 | `commits.open_conflicts(data not statically known)` |
| open_source_conflicts | (…).is_relative_to | 74 | `(top / path).is_relative_to(source)` |
| open_source_conflicts | path.lower().endswith | 74 | `path.lower().endswith('.md')` |
| open_source_conflicts | path.lower | 74 | `path.lower(data not statically known)` |
| open_source_conflicts | len (src/llm_wiki_cli/services…e.py:open_source_conflicts) | 75 | `len(sources)` |
| open_source_conflicts | listed | 75 | `listed(sources)` |
| listed | ', '.join | 64 | `', '.join(...)` |
| listed | len (src/llm_wiki_cli/services/wiki_merge.py:listed) | 64 | `len(paths)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `open_source_conflicts` | `commits.top.resolve` | 73 |
| unresolved_call | `open_source_conflicts` | `Path(src_dir).resolve` | 73 |
| unresolved_call | `open_source_conflicts` | `commits.open_conflicts` | 74 |
| unresolved_call | `open_source_conflicts` | `(top / path).is_relative_to` | 74 |
| unresolved_call | `open_source_conflicts` | `path.lower().endswith` | 74 |
| unresolved_call | `open_source_conflicts` | `path.lower` | 74 |
| unresolved_call | `listed` | `', '.join` | 64 |
| step_limit | `open_source_conflicts` | `first 12 steps` | 0 |

## Behavior

This flow starts at `open_source_conflicts` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

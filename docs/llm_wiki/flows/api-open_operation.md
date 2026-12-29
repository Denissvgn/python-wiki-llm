# open_operation

**Entry point:** `open_operation` (`api`)
**Source:** [unfinished_merges](../modules/unfinished_merges.md)
**Modules touched:** [unfinished_merges](../modules/unfinished_merges.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as open_operation
    participant p1 as Merge
    participant p2 as _is_applied
    participant p3 as len (src/llm_wiki_cli/services…d_merges.py:open_operation)
    participant p4 as (…).is_dir
    participant p5 as (…).is_file
    participant p6 as commits.resolve
    participant p7 as commits.before
    participant p8 as commits.parents
    participant p9 as _SQUASHED.search
    participant p10 as (…).read_bytes
    participant p11 as squashed[…].decode
    participant p12 as candidates.append
    participant p13 as (…).splitlines
    participant p14 as commits.output
    participant p15 as row.decode(…).split
    participant p16 as row.decode
    participant p17 as tuple
    participant p18 as next
    participant p19 as commits.differences
    participant p20 as sorted
    participant p21 as theirs.items
    participant p22 as sum
    participant p23 as merged.get
    participant p24 as len (src/llm_wiki_cli/services…shed_merges.py:_is_applied)
    participant p25 as commits.tree
    participant p26 as commits.tree(…).items
    p0->>p1: Merge
    p0->>p2: _is_applied
    p0-->>p3: len (src/llm_wiki_cli/services…d_merges.py:open_operation)(parents)
    p0-->>p4: (…).is_dir
    p0-->>p5: (…).is_file
    p0-->>p6: commits.resolve(name)
    p0-->>p7: commits.before(head, commit)
    p0-->>p8: commits.parents(commit)
    p0-->>p9: _SQUASHED.search(...)
    p0-->>p10: (…).read_bytes
    p0-->>p6: commits.resolve(...)
    p0-->>p11: squashed[…].decode('ascii')
    p0-->>p12: candidates.append(Merge(...))
    p0-->>p7: commits.before(head, commit)
    p0-->>p13: (…).splitlines
    p0-->>p14: commits.output('log', '--walk-reflogs', ..., '--format= H P', 'refs/stash', '--', missing=True)
    p0-->>p15: row.decode(…).split
    p0-->>p16: row.decode('ascii')
    p0-->>p12: candidates.append(Merge(...))
    p0-->>p17: tuple(new)
    p0-->>p18: next(..., None)
    p2-->>p19: commits.differences(merge.base, side)
    p2-->>p20: sorted(theirs.items(...))
    p2-->>p21: theirs.items
    p2-->>p22: sum(...)
    p2-->>p23: merged.get(path)
    p2-->>p24: len (src/llm_wiki_cli/services…shed_merges.py:_is_applied)(changed)
    p2-->>p25: commits.tree(merge.ours)
    p2-->>p20: sorted(...)
    p2-->>p26: commits.tree(…).items
```

> Call sequence diagram shows 30 of 39 interactions; 9 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 9 (2 omitted); unresolved 21 of 25 (4 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/unfinished_merges.py:open_operation` | 1 | [src/llm_wiki_cli/services/unfinished_merges.py](../modules/unfinished_merges.md) | internal | 3 |
| `src/llm_wiki_cli/services/unfinished_merges.py:_is_applied` | 25 | - | unresolved | 4 |
| `src/llm_wiki_cli/services/unfinished_merges.py:_is_applied` | 25 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 2, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 15, emitted: 15, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `open_operation` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `(…).is_dir` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).is_file` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commits.resolve` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Merge` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `commits.before` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commits.parents` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (src/llm_wiki_cli/services…d_merges.py:open_operation)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Merge` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_SQUASHED.search` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).read_bytes` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commits.resolve` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. open_operation"]
    s2["2. (…).is_dir"]
    s3["3. (…).is_file"]
    s4["4. commits.resolve"]
    s5["5. Merge"]
    s6["6. commits.before"]
    s7["7. commits.parents"]
    s8["8. len (src/llm_wiki_cli/services…d_merges.py:open_operation)"]
    s9["9. Merge"]
    s10["10. _SQUASHED.search"]
    s11["11. (…).read_bytes"]
    s12["12. commits.resolve"]
    s1 -. "(…).is_dir(data not statically known)" .-> s2
    s1 -. "(…).is_file(data not statically known)" .-> s3
    s1 -. "commits.resolve(name)" .-> s4
    s1 -->|"Merge(head, commit, commits.before(...), in_progress=True)"| s5
    s1 -. "commits.before(head, commit)" .-> s6
    s1 -. "commits.parents(commit)" .-> s7
    s1 -. "len (src/llm_wiki_cli/services…d_merges.py:open_operation)(parents)" .-> s8
    s1 -->|"Merge(head, theirs, (...), in_progress=True, options=(...))"| s9
    s1 -. "_SQUASHED.search(...)" .-> s10
    s1 -. "(…).read_bytes(data not statically known)" .-> s11
    s1 -. "commits.resolve(...)" .-> s12
    b0["mutation candidates.append"]
    s1 -. "mutation candidates.append" .-> b0
    b1["mutation candidates.append"]
    s1 -. "mutation candidates.append" .-> b1
    click s1 "../modules/unfinished_merges.md"
    click s5 "../modules/unfinished_merges.md"
    click s9 "../modules/unfinished_merges.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `open_operation` | `commits: WikiCommits` | `_IN_PROGRESS` | - | `None`, `Merge(...)`, `None`, `Merge(...)`, `next(...)` |
| `(…).is_dir` | - | - | - | - |
| `(…).is_file` | - | - | - | - |
| `commits.resolve` | - | - | - | - |
| `Merge` | - | - | - | - |
| `commits.before` | - | - | - | - |
| `commits.parents` | - | - | - | - |
| `len (src/llm_wiki_cli/services…d_merges.py:open_operation)` | - | - | - | - |
| `Merge` | - | - | - | - |
| `_SQUASHED.search` | - | - | - | - |
| `(…).read_bytes` | - | - | - | - |
| `commits.resolve` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| open_operation | (…).is_dir | 76 | `(directory / 'reftable').is_dir(data not statically known)` |
| open_operation | (…).is_file | 78 | `(directory / name).is_file(data not statically known)` |
| open_operation | commits.resolve | 80 | `commits.resolve(name)` |
| open_operation | Merge | 84 | `Merge(head, commit, commits.before(...), in_progress=True)` |
| open_operation | commits.before | 84 | `commits.before(head, commit)` |
| open_operation | commits.parents | 86 | `commits.parents(commit)` |
| open_operation | len (src/llm_wiki_cli/services…d_merges.py:open_operation) | 87 | `len(parents)` |
| open_operation | Merge | 90 | `Merge(head, theirs, (...), in_progress=True, options=(...))` |
| open_operation | _SQUASHED.search | 93 | `_SQUASHED.search(...)` |
| open_operation | (…).read_bytes | 93 | `(directory / 'SQUASH_MSG').read_bytes(data not statically known)` |
| open_operation | commits.resolve | 97 | `commits.resolve(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `candidates.append` | `open_operation` | 98 |
| mutation | `candidates.append` | `open_operation` | 102 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `open_operation` | `(directory / 'reftable').is_dir` | 76 |
| unresolved_call | `open_operation` | `(directory / name).is_file` | 78 |
| unresolved_call | `open_operation` | `commits.resolve` | 80 |
| unresolved_call | `open_operation` | `commits.before` | 84 |
| unresolved_call | `open_operation` | `commits.parents` | 86 |
| unresolved_call | `open_operation` | `_SQUASHED.search` | 93 |
| unresolved_call | `open_operation` | `(directory / 'SQUASH_MSG').read_bytes` | 93 |
| unresolved_call | `open_operation` | `commits.resolve` | 97 |
| step_limit | `open_operation` | `first 12 steps` | 0 |

## Behavior

This flow starts at `open_operation` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

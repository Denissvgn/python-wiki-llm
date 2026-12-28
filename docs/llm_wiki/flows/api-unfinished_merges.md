# unfinished_merges

**Entry point:** `unfinished_merges` (`api`)
**Source:** [unfinished_merges](../modules/unfinished_merges.md)
**Modules touched:** [unfinished_merges](../modules/unfinished_merges.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as unfinished_merges
    participant p1 as _Search.current
    participant p2 as _Search
    participant p3 as commits_with_states
    participant p4 as _is_taken_back
    participant p5 as _Search._with_changed_rebase
    participant p6 as _Search._with_copy
    participant p7 as _Search._version
    participant p8 as _Search._without_known
    participant p9 as _Search._join
    participant p10 as _Search._with_steps
    participant p11 as _Search._latest
    participant p12 as _Search._is_synced
    participant p13 as _Search.found
    participant p14 as _copy
    participant p15 as _Search._read
    participant p16 as _Search._read_versions
    participant p17 as _Found
    participant p18 as Branch
    participant p19 as _is_applied
    participant p20 as _Search._state
    participant p21 as Merge
    participant p22 as _Search._is_damaged
    participant p23 as _Search._bits
    participant p24 as _Search._find_copies
    participant p25 as _squashed
    participant p26 as _Search._decided
    participant p27 as any (src/llm_wiki_cli/services…rges.py:unfinished_merges)
    participant p28 as commits.file
    participant p29 as commits.is_manifest
    participant p30 as commits.has_state
    p0->>p1: _Search.current
    p0->>p2: _Search
    p0->>p3: commits_with_states
    p0->>p4: _is_taken_back
    p1->>p5: _Search._with_changed_rebase
    p1->>p6: _Search._with_copy
    p5->>p7: _Search._version
    p5->>p8: _Search._without_known
    p5->>p9: _Search._join
    p5->>p10: _Search._with_steps
    p9->>p11: _Search._latest
    p10->>p12: _Search._is_synced
    p9->>p13: _Search.found
    p10->>p14: _copy
    p13->>p15: _Search._read
    p1->>p16: _Search._read_versions
    p6->>p17: _Found
    p6->>p18: Branch
    p5->>p19: _is_applied
    p9->>p20: _Search._state
    p14->>p21: Merge
    p12->>p22: _Search._is_damaged
    p15->>p23: _Search._bits
    p15->>p24: _Search._find_copies
    p15->>p25: _squashed
    p15->>p26: _Search._decided
    p0-->>p27: any (src/llm_wiki_cli/services…rges.py:unfinished_merges)(...)
    p0-->>p28: commits.file(MANIFEST_FILENAME)
    p0-->>p29: commits.is_manifest(state)
    p0-->>p30: commits.has_state(commit)
```

> Call sequence diagram shows 30 of 179 interactions; 149 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 60 (59 omitted); unresolved 3 of 66 (63 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/unfinished_merges.py:_Search._with_changed_rebase` | 3 | [src/llm_wiki_cli/services/unfinished_merges.py](../modules/unfinished_merges.md) | internal | 3 |
| `src/llm_wiki_cli/services/unfinished_merges.py:_Search._read_versions` | 4 | - | external | 1 |
| `src/llm_wiki_cli/services/unfinished_merges.py:_Search._read_versions` | 4 | - | unresolved | 1 |
| `src/llm_wiki_cli/services/unfinished_merges.py:_Search._with_changed_rebase` | 3 | - | external | 3 |
| `src/llm_wiki_cli/services/unfinished_merges.py:_Search._version` | 8 | [src/llm_wiki_cli/services/unfinished_merges.py](../modules/unfinished_merges.md) | internal | 1 |
| `src/llm_wiki_cli/services/unfinished_merges.py:_Search._with_changed_rebase` | 3 | - | unresolved | 3 |
| `src/llm_wiki_cli/services/unfinished_merges.py:_Search._without_known` | 13 | - | unresolved | 2 |
| `src/llm_wiki_cli/services/unfinished_merges.py:_Search._without_known` | 13 | [src/llm_wiki_cli/services/unfinished_merges.py](../modules/unfinished_merges.md) | internal | 3 |
> Omission summary shows 8 of 37 groups; 29 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 54; effect analysis evaluated: 45, partial: 1, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 46 source steps with known totals: observed: 266, emitted: 261, omitted: 5. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `unfinished_merges` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `_Search.current` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `_Search._with_changed_rebase` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `_Search._read_versions` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `dict.fromkeys (src/llm_wiki_cli/services…py:_Search._read_versions)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.commits.versions_of_wiki` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `map (src/llm_wiki_cli/services…arch._with_changed_rebase)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_Search._version` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_Search._read_versions` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `all (src/llm_wiki_cli/services…arch._with_changed_rebase)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. unfinished_merges"]
    s2["2. _Search.current"]
    s3["3. _Search._with_changed_rebase"]
    s4["4. _Search._read_versions"]
    s5["5. dict.fromkeys (src/llm_wiki_cli/services…py:_Search._read_versions)"]
    s6["6. self.commits.versions_of_wiki"]
    s7["7. map (src/llm_wiki_cli/services…arch._with_changed_rebase)"]
    s8["8. _Search._version"]
    s9["9. _Search._read_versions"]
    s10["10. all (src/llm_wiki_cli/services…arch._with_changed_rebase)"]
    s11["11. self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase)"]
    s12["12. self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase)"]
    s1 -->|"_Search.current(commits.head, commits.operation)"| s2
    s2 -->|"_Search._with_changed_rebase(head, self.found(...))"| s3
    s3 -->|"_Search._read_versions(...)"| s4
    s4 -. "dict.fromkeys (src/llm_wiki_cli/services…py:_Search._read_versions)(commits)" .-> s5
    s4 -. "self.commits.versions_of_wiki(missing)" .-> s6
    s3 -. "map (src/llm_wiki_cli/services…arch._with_changed_rebase)(self._version, merge.sides)" .-> s7
    s3 -->|"_Search._version(head)"| s8
    s8 -->|"_Search._read_versions([...])"| s9
    s3 -. "all (src/llm_wiki_cli/services…arch._with_changed_rebase)(...)" .-> s10
    s3 -. "self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase)(..., head)" .-> s11
    s3 -. "self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase)(merge.ours, head)" .-> s12
    b0["mutation result.append"]
    s1 -. "mutation result.append" .-> b0
    click s1 "../modules/unfinished_merges.md"
    click s2 "../modules/unfinished_merges.md"
    click s3 "../modules/unfinished_merges.md"
    click s4 "../modules/unfinished_merges.md"
    click s8 "../modules/unfinished_merges.md"
    click s9 "../modules/unfinished_merges.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `unfinished_merges` | `commits: WikiCommits` | `MANIFEST_FILENAME` | - | `(...)`, `(...)`, `(...)`, `(...)` |
| `_Search.current` | `head: str`, `operation: Merge \| None` | - | - | `found`, `...`, `self._join(...)` |
| `_Search._with_changed_rebase` | `head: str`, `found: _Found` | `self._rebases`, `self._rebases`, `self._version`, `self.commits` | - | `...`, `found` |
| `_Search._read_versions` | `commits: Iterable[str]` | `self._versions` | `self._versions` | - |
| `dict.fromkeys (src/llm_wiki_cli/services…py:_Search._read_versions)` | - | - | - | - |
| `self.commits.versions_of_wiki` | - | - | - | - |
| `map (src/llm_wiki_cli/services…arch._with_changed_rebase)` | - | - | - | - |
| `_Search._version` | `commit: str` | `self._versions`, `self._versions` | - | `...` |
| `_Search._read_versions` | `commits: Iterable[str]` | `self._versions` | `self._versions` | - |
| `all (src/llm_wiki_cli/services…arch._with_changed_rebase)` | - | - | - | - |
| `self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase)` | - | - | - | - |
| `self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| unfinished_merges | _Search.current | 111 | `_Search(commits).current(commits.head, commits.operation)` |
| _Search.current | _Search._with_changed_rebase | 209 | `self._with_changed_rebase(head, self.found(...))` |
| _Search._with_changed_rebase | _Search._read_versions | 528 | `self._read_versions(...)` |
| _Search._read_versions | dict.fromkeys (src/llm_wiki_cli/services…py:_Search._read_versions) | 251 | `dict.fromkeys(commits)` |
| _Search._read_versions | self.commits.versions_of_wiki | 252 | `self.commits.versions_of_wiki(missing)` |
| _Search._with_changed_rebase | map (src/llm_wiki_cli/services…arch._with_changed_rebase) | 530 | `map(self._version, merge.sides)` |
| _Search._with_changed_rebase | _Search._version | 531 | `self._version(head)` |
| _Search._version | _Search._read_versions | 256 | `self._read_versions([...])` |
| _Search._with_changed_rebase | all (src/llm_wiki_cli/services…arch._with_changed_rebase) | 531 | `all(...)` |
| _Search._with_changed_rebase | self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase) | 534 | `self.commits.before(..., head)` |
| _Search._with_changed_rebase | self.commits.before (src/llm_wiki_cli/services…arch._with_changed_rebase) | 534 | `self.commits.before(merge.ours, head)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `result.append` | `unfinished_merges` | 120 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_Search._read_versions` | `dict.fromkeys` | 251 |
| unresolved_call | `_Search._read_versions` | `self.commits.versions_of_wiki` | 252 |
| external_call | `_Search._with_changed_rebase` | `map` | 530 |
| external_call | `_Search._with_changed_rebase` | `all` | 531 |
| unresolved_call | `_Search._with_changed_rebase` | `self.commits.before` | 534 |
| step_limit | `unfinished_merges` | `first 12 steps` | 0 |
| truncated_flow | `unfinished_merges` | `depth limit` | 0 |

## Behavior

This flow starts at `unfinished_merges` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

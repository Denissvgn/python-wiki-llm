# last_state_files

**Entry point:** `last_state_files` (`api`)
**Source:** [wiki_commits](../modules/wiki_commits.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md), [unfinished_merges](../modules/unfinished_merges.md), [wiki_commits](../modules/wiki_commits.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as last_state_files
    participant p1 as state_files
    participant p2 as commits_with_states
    participant p3 as _recorded_hashes
    participant p4 as _has_hash
    participant p5 as _stored_objects
    participant p6 as sha256_digest
    participant p7 as _with_plain_line_ends
    participant p8 as is_storage_path
    participant p9 as any
    participant p10 as commits.has_state
    participant p11 as next
    participant p12 as filter
    participant p13 as commits.before
    participant p14 as commits.read (src/llm_wiki_cli/services…ommits.py:last_state_files)
    participant p15 as INDEX_FILES.items
    participant p16 as json.loads
    participant p17 as hashes.get
    participant p18 as isinstance
    participant p19 as commits.file
    participant p20 as value.get
    participant p21 as commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files)
    participant p22 as commits.last_change
    participant p23 as commits.files
    participant p24 as (…).exists
    participant p25 as commits.prepare
    participant p26 as commits.read (src/llm_wiki_cli/services…commits.py:_stored_objects)
    participant p27 as hashlib.sha256(…).hexdigest
    p0->>p1: state_files
    p0->>p2: commits_with_states
    p0->>p3: _recorded_hashes
    p1->>p4: _has_hash
    p1->>p5: _stored_objects
    p1->>p6: sha256_digest
    p4->>p7: _with_plain_line_ends
    p5->>p8: is_storage_path
    p0-->>p9: any(...)
    p0-->>p10: commits.has_state(branch.commit)
    p0-->>p11: next(filter(...), None)
    p0-->>p12: filter(commits.has_state, commits_with_states(...))
    p0-->>p11: next(..., None)
    p0-->>p13: commits.before(commit, branch.commit)
    p0-->>p14: commits.read (src/llm_wiki_cli/services…ommits.py:last_state_files)(branch.commit, MANIFEST_FILENAME)
    p1-->>p15: INDEX_FILES.items
    p3-->>p16: json.loads(...)
    p1-->>p17: hashes.get(key)
    p3-->>p18: isinstance(value, dict)
    p3-->>p18: isinstance(value.get(...), int)
    p1-->>p19: commits.file(name)
    p3-->>p20: value.get('version')
    p1-->>p21: commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files)(commit, name)
    p3-->>p20: value.get('artifact_hashes')
    p5-->>p22: commits.last_change(commit)
    p5-->>p23: commits.files(commit)
    p5-->>p24: (…).exists
    p5-->>p25: commits.prepare(...)
    p5-->>p26: commits.read (src/llm_wiki_cli/services…commits.py:_stored_objects)(commit, name)
    p6-->>p27: hashlib.sha256(…).hexdigest
```

> Call sequence diagram shows 30 of 40 interactions; 10 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 9 (2 omitted); unresolved 15 of 21 (6 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/wiki_commits.py:_has_hash` | 13 | [src/llm_wiki_engine/canonical_json.py](../modules/canonical_json.md) | internal | 2 |
| `src/llm_wiki_engine/canonical_json.py:sha256_digest` | 14 | - | external | 1 |
| `src/llm_wiki_cli/services/wiki_commits.py:_with_plain_line_ends` | 18 | - | unresolved | 1 |
| `src/llm_wiki_engine/knowledge_storage_lifecycle.py:is_storage_path` | 26 | - | external | 1 |
| `src/llm_wiki_engine/knowledge_storage_lifecycle.py:is_storage_path` | 26 | - | unresolved | 5 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 11; effect analysis evaluated: 11, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 11 source steps with known totals: observed: 31, emitted: 31, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. last_state_files"]
    s2["2. any"]
    s3["3. commits.has_state"]
    s4["4. next"]
    s5["5. filter"]
    s6["6. commits_with_states"]
    s7["7. next"]
    s8["8. commits.before"]
    s9["9. commits.read (src/llm_wiki_cli/services…ommits.py:last_state_files)"]
    s10["10. state_files"]
    s11["11. INDEX_FILES.items"]
    s12["12. hashes.get"]
    s1 -. "any(...)" .-> s2
    s1 -. "commits.has_state(branch.commit)" .-> s3
    s1 -. "next(filter(...), None)" .-> s4
    s1 -. "filter(commits.has_state, commits_with_states(...))" .-> s5
    s1 -->|"commits_with_states(commits.merges)"| s6
    s1 -. "next(..., None)" .-> s7
    s1 -. "commits.before(commit, branch.commit)" .-> s8
    s1 -. "commits.read (src/llm_wiki_cli/services…ommits.py:last_state_files)(branch.commit, MANIFEST_FILENAME)" .-> s9
    s1 -->|"state_files(commits, branch.commit, ...)"| s10
    s10 -. "INDEX_FILES.items(data not statically known)" .-> s11
    s10 -. "hashes.get(key)" .-> s12
    click s1 "../modules/wiki_commits.md"
    click s6 "../modules/unfinished_merges.md"
    click s10 "../modules/wiki_commits.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `last_state_files` | `commits: WikiCommits` | `MANIFEST_FILENAME`, `MANIFEST_FILENAME` | - | `{...}`, `...` |
| `any` | - | - | - | - |
| `commits.has_state` | - | - | - | - |
| `next` | - | - | - | - |
| `filter` | - | - | - | - |
| `commits_with_states` | `merges: Iterable[Merge]` | - | - | - |
| `next` | - | - | - | - |
| `commits.before` | - | - | - | - |
| `commits.read (src/llm_wiki_cli/services…ommits.py:last_state_files)` | - | - | - | - |
| `state_files` | `commits: WikiCommits`, `commit: str`, `hashes: Mapping[str, str]` | - | `needed[...]` | `None`, `...` |
| `INDEX_FILES.items` | - | - | - | - |
| `hashes.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| last_state_files | any | 1008 | `any(...)` |
| last_state_files | commits.has_state | 1008 | `commits.has_state(branch.commit)` |
| last_state_files | next | 1010 | `next(filter(...), None)` |
| last_state_files | filter | 1010 | `filter(commits.has_state, commits_with_states(...))` |
| last_state_files | commits_with_states | 1010 | `commits_with_states(commits.merges)` |
| last_state_files | next | 1012 | `next(..., None)` |
| last_state_files | commits.before | 1012 | `commits.before(commit, branch.commit)` |
| last_state_files | commits.read (src/llm_wiki_cli/services…ommits.py:last_state_files) | 1013 | `commits.read(branch.commit, MANIFEST_FILENAME)` |
| last_state_files | state_files | 1014 | `state_files(commits, branch.commit, ...)` |
| state_files | INDEX_FILES.items | 1029 | `INDEX_FILES.items(data not statically known)` |
| state_files | hashes.get | 1030 | `hashes.get(key)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `last_state_files` | `any` | 1008 |
| unresolved_call | `last_state_files` | `commits.has_state` | 1008 |
| external_call | `last_state_files` | `next` | 1010 |
| external_call | `last_state_files` | `filter` | 1010 |
| external_call | `last_state_files` | `next` | 1012 |
| unresolved_call | `last_state_files` | `commits.before` | 1012 |
| unresolved_call | `last_state_files` | `commits.read` | 1013 |
| unresolved_call | `state_files` | `INDEX_FILES.items` | 1029 |
| unresolved_call | `state_files` | `hashes.get` | 1030 |
| step_limit | `last_state_files` | `first 12 steps` | 0 |

## Behavior

This flow starts at `last_state_files` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

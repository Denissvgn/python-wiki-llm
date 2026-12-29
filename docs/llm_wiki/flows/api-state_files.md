# state_files

**Entry point:** `state_files` (`api`)
**Source:** [wiki_commits](../modules/wiki_commits.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md), [wiki_commits](../modules/wiki_commits.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as state_files
    participant p1 as INDEX_FILES.items
    participant p2 as hashes.get
    participant p3 as _has_hash
    participant p4 as commits.file
    participant p5 as commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files)
    participant p6 as sha256_digest
    participant p7 as _stored_objects
    participant p8 as commits.last_change
    participant p9 as commits.files
    participant p10 as _with_plain_line_ends
    participant p11 as is_storage_path
    participant p12 as (…).exists
    participant p13 as commits.prepare
    participant p14 as commits.read (src/llm_wiki_cli/services…commits.py:_stored_objects)
    participant p15 as hashlib.sha256(…).hexdigest
    participant p16 as data.replace
    participant p17 as bool
    participant p18 as hashlib.sha256
    participant p19 as _OBJECT_NAME.fullmatch
    participant p20 as INDEX_NAME.fullmatch
    participant p21 as PACK_NAME.fullmatch
    participant p22 as INDEX_PAGE_NAME.fullmatch
    participant p23 as MANIFEST_OBJECT_NAME.fullmatch
    p0-->>p1: INDEX_FILES.items
    p0-->>p2: hashes.get(key)
    p0->>p3: _has_hash
    p0-->>p4: commits.file(name)
    p0-->>p5: commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files)(commit, name)
    p0->>p6: sha256_digest
    p0->>p7: _stored_objects
    p3->>p6: sha256_digest
    p7-->>p8: commits.last_change(commit)
    p3->>p6: sha256_digest
    p7-->>p9: commits.files(commit)
    p3->>p10: _with_plain_line_ends
    p7->>p11: is_storage_path
    p7-->>p12: (…).exists
    p7-->>p13: commits.prepare(...)
    p7-->>p14: commits.read (src/llm_wiki_cli/services…commits.py:_stored_objects)(commit, name)
    p6-->>p15: hashlib.sha256(…).hexdigest
    p10-->>p16: data.replace(b'\r\n', b'\n')
    p11-->>p17: bool(...)
    p6-->>p18: hashlib.sha256(data)
    p11-->>p19: _OBJECT_NAME.fullmatch(relative)
    p11-->>p20: INDEX_NAME.fullmatch(relative)
    p11-->>p21: PACK_NAME.fullmatch(relative)
    p11-->>p22: INDEX_PAGE_NAME.fullmatch(relative)
    p11-->>p23: MANIFEST_OBJECT_NAME.fullmatch(relative)
```

> Call sequence diagram shows 25 of 25 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 2 (0 omitted); unresolved 16 of 16 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 8, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 22, emitted: 22, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. state_files"]
    s2["2. INDEX_FILES.items"]
    s3["3. hashes.get"]
    s4["4. _has_hash"]
    s5["5. sha256_digest"]
    s6["6. hashlib.sha256(…).hexdigest"]
    s7["7. hashlib.sha256"]
    s8["8. sha256_digest"]
    s9["9. _with_plain_line_ends"]
    s10["10. data.replace"]
    s11["11. commits.file"]
    s12["12. commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files)"]
    s1 -. "INDEX_FILES.items(data not statically known)" .-> s2
    s1 -. "hashes.get(key)" .-> s3
    s1 -->|"_has_hash(commits.file(...), expected)"| s4
    s4 -->|"sha256_digest(data)"| s5
    s5 -. "hashlib.sha256(…).hexdigest(data not statically known)" .-> s6
    s5 -. "hashlib.sha256(data)" .-> s7
    s4 -->|"sha256_digest(_with_plain_line_ends(...))"| s8
    s4 -->|"_with_plain_line_ends(data)"| s9
    s9 -. "data.replace(b'\r\n', b'\n')" .-> s10
    s1 -. "commits.file(name)" .-> s11
    s1 -. "commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files)(commit, name)" .-> s12
    click s1 "../modules/wiki_commits.md"
    click s4 "../modules/wiki_commits.md"
    click s5 "../modules/canonical_json.md"
    click s8 "../modules/canonical_json.md"
    click s9 "../modules/wiki_commits.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `state_files` | `commits: WikiCommits`, `commit: str`, `hashes: Mapping[str, str]` | - | `needed[...]` | `None`, `...` |
| `INDEX_FILES.items` | - | - | - | - |
| `hashes.get` | - | - | - | - |
| `_has_hash` | `data: bytes \| None`, `expected: str` | - | - | `...` |
| `sha256_digest` | `data: bytes` | - | - | `...` |
| `hashlib.sha256(…).hexdigest` | - | - | - | - |
| `hashlib.sha256` | - | - | - | - |
| `sha256_digest` | `data: bytes` | - | - | `...` |
| `_with_plain_line_ends` | `data: bytes` | - | - | `data.replace(...)` |
| `data.replace` | - | - | - | - |
| `commits.file` | - | - | - | - |
| `commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| state_files | INDEX_FILES.items | 1029 | `INDEX_FILES.items(data not statically known)` |
| state_files | hashes.get | 1030 | `hashes.get(key)` |
| state_files | _has_hash | 1031 | `_has_hash(commits.file(...), expected)` |
| _has_hash | sha256_digest | 918 | `sha256_bytes(data)` |
| sha256_digest | hashlib.sha256(…).hexdigest | 56 | `hashlib.sha256(data).hexdigest(data not statically known)` |
| sha256_digest | hashlib.sha256 | 56 | `hashlib.sha256(data)` |
| _has_hash | sha256_digest | 918 | `sha256_bytes(_with_plain_line_ends(...))` |
| _has_hash | _with_plain_line_ends | 918 | `_with_plain_line_ends(data)` |
| _with_plain_line_ends | data.replace | 909 | `data.replace(b'\r\n', b'\n')` |
| state_files | commits.file | 1031 | `commits.file(name)` |
| state_files | commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files) | 1033 | `commits.read(commit, name)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `state_files` | `INDEX_FILES.items` | 1029 |
| unresolved_call | `state_files` | `hashes.get` | 1030 |
| unresolved_call | `sha256_digest` | `hashlib.sha256(data).hexdigest` | 56 |
| external_call | `sha256_digest` | `hashlib.sha256` | 56 |
| unresolved_call | `_with_plain_line_ends` | `data.replace` | 909 |
| unresolved_call | `state_files` | `commits.file` | 1031 |
| unresolved_call | `state_files` | `commits.read` | 1033 |
| step_limit | `state_files` | `first 12 steps` | 0 |

## Behavior

This flow starts at `state_files` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

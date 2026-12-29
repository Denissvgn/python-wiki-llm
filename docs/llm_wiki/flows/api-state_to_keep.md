# state_to_keep

**Entry point:** `state_to_keep` (`api`)
**Source:** [wiki_merge](../modules/wiki_merge.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [knowledge_storage_lifecycle](../modules/knowledge_storage_lifecycle.md), [wiki_commits](../modules/wiki_commits.md), [wiki_merge](../modules/wiki_merge.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as state_to_keep
    participant p1 as state_files
    participant p2 as KeptState
    participant p3 as _has_hash
    participant p4 as _stored_objects
    participant p5 as sha256_digest
    participant p6 as _with_plain_line_ends
    participant p7 as is_storage_path
    participant p8 as sum
    participant p9 as commits.manifest
    participant p10 as manifest.artifact_hashes.to_payload
    participant p11 as commits.read (src/llm_wiki_cli/services…iki_merge.py:state_to_keep)
    participant p12 as (…).get
    participant p13 as manifest.sources.get
    participant p14 as hashes.get (src/llm_wiki_cli/services…iki_merge.py:state_to_keep)
    participant p15 as hashes.keys
    participant p16 as manifest.sources.keys
    participant p17 as INDEX_FILES.items
    participant p18 as hashes.get (src/llm_wiki_cli/services…iki_commits.py:state_files)
    participant p19 as commits.file
    participant p20 as commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files)
    participant p21 as commits.last_change
    participant p22 as commits.files
    participant p23 as (…).exists
    participant p24 as commits.prepare
    participant p25 as commits.read (src/llm_wiki_cli/services…commits.py:_stored_objects)
    participant p26 as hashlib.sha256(…).hexdigest
    participant p27 as data.replace
    participant p28 as bool
    participant p29 as hashlib.sha256
    participant p30 as _OBJECT_NAME.fullmatch
    p0->>p1: state_files
    p0->>p2: KeptState
    p1->>p3: _has_hash
    p1->>p4: _stored_objects
    p1->>p5: sha256_digest
    p3->>p6: _with_plain_line_ends
    p4->>p7: is_storage_path
    p0-->>p8: sum(...)
    p0-->>p9: commits.manifest(commit)
    p0-->>p10: manifest.artifact_hashes.to_payload
    p0-->>p11: commits.read (src/llm_wiki_cli/services…iki_merge.py:state_to_keep)(commit, MANIFEST_FILENAME)
    p0-->>p12: (…).get('hash')
    p0-->>p13: manifest.sources.get(path)
    p0-->>p14: hashes.get (src/llm_wiki_cli/services…iki_merge.py:state_to_keep)(path)
    p0-->>p15: hashes.keys
    p0-->>p16: manifest.sources.keys
    p1-->>p17: INDEX_FILES.items
    p1-->>p18: hashes.get (src/llm_wiki_cli/services…iki_commits.py:state_files)(key)
    p1-->>p19: commits.file(name)
    p1-->>p20: commits.read (src/llm_wiki_cli/services…iki_commits.py:state_files)(commit, name)
    p4-->>p21: commits.last_change(commit)
    p4-->>p22: commits.files(commit)
    p4-->>p23: (…).exists
    p4-->>p24: commits.prepare(...)
    p4-->>p25: commits.read (src/llm_wiki_cli/services…commits.py:_stored_objects)(commit, name)
    p5-->>p26: hashlib.sha256(…).hexdigest
    p6-->>p27: data.replace(b'\r\n', b'\n')
    p7-->>p28: bool(...)
    p5-->>p29: hashlib.sha256(data)
    p7-->>p30: _OBJECT_NAME.fullmatch(relative)
```

> Call sequence diagram shows 30 of 36 interactions; 6 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 3 (0 omitted); unresolved 20 of 24 (4 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `src/llm_wiki_cli/services/wiki_commits.py:_has_hash` | 6 | [src/llm_wiki_engine/canonical_json.py](../modules/canonical_json.md) | internal | 2 |
| `src/llm_wiki_engine/knowledge_storage_lifecycle.py:is_storage_path` | 19 | - | unresolved | 4 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 10; effect analysis evaluated: 9, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 9 source steps with known totals: observed: 27, emitted: 27, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `state_to_keep` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `commits.manifest` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `state_files` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `INDEX_FILES.items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `hashes.get (src/llm_wiki_cli/services…iki_commits.py:state_files)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_has_hash` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `sha256_digest` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `hashlib.sha256(…).hexdigest` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `hashlib.sha256` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `sha256_digest` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_with_plain_line_ends` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `data.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. state_to_keep"]
    s2["2. commits.manifest"]
    s3["3. state_files"]
    s4["4. INDEX_FILES.items"]
    s5["5. hashes.get (src/llm_wiki_cli/services…iki_commits.py:state_files)"]
    s6["6. _has_hash"]
    s7["7. sha256_digest"]
    s8["8. hashlib.sha256(…).hexdigest"]
    s9["9. hashlib.sha256"]
    s10["10. sha256_digest"]
    s11["11. _with_plain_line_ends"]
    s12["12. data.replace"]
    s1 -. "commits.manifest(commit)" .-> s2
    s1 -->|"state_files(commits, commit, manifest.artifact_hashes.to_payload(...))"| s3
    s3 -. "INDEX_FILES.items(data not statically known)" .-> s4
    s3 -. "hashes.get (src/llm_wiki_cli/services…iki_commits.py:state_files)(key)" .-> s5
    s3 -->|"_has_hash(commits.file(...), expected)"| s6
    s6 -->|"sha256_digest(data)"| s7
    s7 -. "hashlib.sha256(…).hexdigest(data not statically known)" .-> s8
    s7 -. "hashlib.sha256(data)" .-> s9
    s6 -->|"sha256_digest(_with_plain_line_ends(...))"| s10
    s6 -->|"_with_plain_line_ends(data)"| s11
    s11 -. "data.replace(b'\r\n', b'\n')" .-> s12
    click s1 "../modules/wiki_merge.md"
    click s3 "../modules/wiki_commits.md"
    click s6 "../modules/wiki_commits.md"
    click s7 "../modules/canonical_json.md"
    click s10 "../modules/canonical_json.md"
    click s11 "../modules/wiki_commits.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `state_to_keep` | `commits: WikiCommits`, `hashes: Mapping[str, str]` | `MANIFEST_FILENAME`, `MANIFEST_FILENAME` | - | `...` |
| `commits.manifest` | - | - | - | - |
| `state_files` | `commits: WikiCommits`, `commit: str`, `hashes: Mapping[str, str]` | - | `needed[...]` | `None`, `...` |
| `INDEX_FILES.items` | - | - | - | - |
| `hashes.get (src/llm_wiki_cli/services…iki_commits.py:state_files)` | - | - | - | - |
| `_has_hash` | `data: bytes \| None`, `expected: str` | - | - | `...` |
| `sha256_digest` | `data: bytes` | - | - | `...` |
| `hashlib.sha256(…).hexdigest` | - | - | - | - |
| `hashlib.sha256` | - | - | - | - |
| `sha256_digest` | `data: bytes` | - | - | `...` |
| `_with_plain_line_ends` | `data: bytes` | - | - | `data.replace(...)` |
| `data.replace` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| state_to_keep | commits.manifest | 82 | `commits.manifest(commit)` |
| state_to_keep | state_files | 85 | `state_files(commits, commit, manifest.artifact_hashes.to_payload(...))` |
| state_files | INDEX_FILES.items | 1029 | `INDEX_FILES.items(data not statically known)` |
| state_files | hashes.get (src/llm_wiki_cli/services…iki_commits.py:state_files) | 1030 | `hashes.get(key)` |
| state_files | _has_hash | 1031 | `_has_hash(commits.file(...), expected)` |
| _has_hash | sha256_digest | 918 | `sha256_bytes(data)` |
| sha256_digest | hashlib.sha256(…).hexdigest | 56 | `hashlib.sha256(data).hexdigest(data not statically known)` |
| sha256_digest | hashlib.sha256 | 56 | `hashlib.sha256(data)` |
| _has_hash | sha256_digest | 918 | `sha256_bytes(_with_plain_line_ends(...))` |
| _has_hash | _with_plain_line_ends | 918 | `_with_plain_line_ends(data)` |
| _with_plain_line_ends | data.replace | 909 | `data.replace(b'\r\n', b'\n')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `state_to_keep` | `commits.manifest` | 82 |
| unresolved_call | `state_files` | `INDEX_FILES.items` | 1029 |
| unresolved_call | `state_files` | `hashes.get` | 1030 |
| unresolved_call | `sha256_digest` | `hashlib.sha256(data).hexdigest` | 56 |
| external_call | `sha256_digest` | `hashlib.sha256` | 56 |
| unresolved_call | `_with_plain_line_ends` | `data.replace` | 909 |
| step_limit | `state_to_keep` | `first 12 steps` | 0 |

## Behavior

This flow starts at `state_to_keep` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

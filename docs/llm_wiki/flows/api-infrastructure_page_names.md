# infrastructure_page_names

**Entry point:** `infrastructure_page_names` (`api`)
**Source:** [infrastructure_sync](../modules/infrastructure_sync.md)
**Modules touched:** [canonical_json](../modules/canonical_json.md), [infrastructure_inventory](../modules/infrastructure_inventory.md), [infrastructure_sync](../modules/infrastructure_sync.md), and 1 more

**Complete modules touched:**

- [canonical_json](../modules/canonical_json.md)
- [infrastructure_inventory](../modules/infrastructure_inventory.md)
- [infrastructure_sync](../modules/infrastructure_sync.md)
- [knowledge_evidence](../modules/knowledge_evidence.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as infrastructure_page_names
    participant p1 as infrastructure_page_name
    participant p2 as hash_json(…).removeprefix
    participant p3 as hash_json
    participant p4 as source_path.replace(…).replace(…).replace
    participant p5 as sha256_digest
    participant p6 as source_path.replace(…).replace
    participant p7 as compact_bytes
    participant p8 as source_path.replace
    participant p9 as hashlib.sha256(…).hexdigest
    participant p10 as compact_text(…).encode
    participant p11 as hashlib.sha256
    participant p12 as compact_text
    participant p13 as json.dumps
    p0->>p1: infrastructure_page_name
    p0-->>p2: hash_json(…).removeprefix('sha256:')
    p0->>p3: hash_json
    p1-->>p4: source_path.replace(…).replace(…).replace('.', '_')
    p3->>p5: sha256_digest
    p1-->>p6: source_path.replace(…).replace('/', '_')
    p3->>p7: compact_bytes
    p1-->>p8: source_path.replace('\\', '/')
    p5-->>p9: hashlib.sha256(…).hexdigest
    p7-->>p10: compact_text(…).encode('utf-8')
    p5-->>p11: hashlib.sha256(data)
    p7->>p12: compact_text
    p12-->>p13: json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(...), allow_nan=allow_nan)
```

> Call sequence diagram shows 13 of 13 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 2 (0 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 6, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 14, emitted: 14, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. infrastructure_page_names"]
    s2["2. infrastructure_page_name"]
    s3["3. source_path.replace(…).replace(…).replace"]
    s4["4. source_path.replace(…).replace"]
    s5["5. source_path.replace"]
    s6["6. hash_json(…).removeprefix"]
    s7["7. hash_json"]
    s8["8. sha256_digest"]
    s9["9. hashlib.sha256(…).hexdigest"]
    s10["10. hashlib.sha256"]
    s11["11. compact_bytes"]
    s12["12. compact_text(…).encode"]
    s1 -->|"infrastructure_page_name(source_path)"| s2
    s2 -. "source_path.replace(…).replace(…).replace('.', '_')" .-> s3
    s2 -. "source_path.replace(…).replace('/', '_')" .-> s4
    s2 -. "source_path.replace('\\', '/')" .-> s5
    s1 -. "hash_json(…).removeprefix('sha256:')" .-> s6
    s1 -->|"hash_json(source_path)"| s7
    s7 -->|"sha256_digest(canonical_json_bytes(...))"| s8
    s8 -. "hashlib.sha256(…).hexdigest(data not statically known)" .-> s9
    s8 -. "hashlib.sha256(data)" .-> s10
    s7 -->|"compact_bytes(value)"| s11
    s11 -. "compact_text(…).encode('utf-8')" .-> s12
    click s1 "../modules/infrastructure_sync.md"
    click s2 "../modules/infrastructure_inventory.md"
    click s7 "../modules/knowledge_evidence.md"
    click s8 "../modules/canonical_json.md"
    click s11 "../modules/canonical_json.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `infrastructure_page_names` | `source_path: str` | - | - | `(...)` |
| `infrastructure_page_name` | `source_path: str` | - | - | `...` |
| `source_path.replace(…).replace(…).replace` | - | - | - | - |
| `source_path.replace(…).replace` | - | - | - | - |
| `source_path.replace` | - | - | - | - |
| `hash_json(…).removeprefix` | - | - | - | - |
| `hash_json` | `value: Any` | - | - | `sha256_bytes(...)` |
| `sha256_digest` | `data: bytes` | - | - | `...` |
| `hashlib.sha256(…).hexdigest` | - | - | - | - |
| `hashlib.sha256` | - | - | - | - |
| `compact_bytes` | `value: Any`, `allow_nan: bool` | - | - | `...` |
| `compact_text(…).encode` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| infrastructure_page_names | infrastructure_page_name | 62 | `infrastructure_page_name(source_path)` |
| infrastructure_page_name | source_path.replace(…).replace(…).replace | 31 | `source_path.replace('\\', '/').replace('/', '_').replace('.', '_')` |
| infrastructure_page_name | source_path.replace(…).replace | 31 | `source_path.replace('\\', '/').replace('/', '_')` |
| infrastructure_page_name | source_path.replace | 31 | `source_path.replace('\\', '/')` |
| infrastructure_page_names | hash_json(…).removeprefix | 63 | `hash_json(source_path).removeprefix('sha256:')` |
| infrastructure_page_names | hash_json | 63 | `hash_json(source_path)` |
| hash_json | sha256_digest | 202 | `sha256_bytes(canonical_json_bytes(...))` |
| sha256_digest | hashlib.sha256(…).hexdigest | 56 | `hashlib.sha256(data).hexdigest(data not statically known)` |
| sha256_digest | hashlib.sha256 | 56 | `hashlib.sha256(data)` |
| hash_json | compact_bytes | 202 | `canonical_json_bytes(value)` |
| compact_bytes | compact_text(…).encode | 37 | `compact_text(value, allow_nan=allow_nan).encode('utf-8')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `infrastructure_page_name` | `source_path.replace('\\', '/').replace('/', '_').replace` | 31 |
| unresolved_call | `infrastructure_page_name` | `source_path.replace('\\', '/').replace` | 31 |
| unresolved_call | `infrastructure_page_name` | `source_path.replace` | 31 |
| unresolved_call | `infrastructure_page_names` | `hash_json(source_path).removeprefix` | 63 |
| unresolved_call | `sha256_digest` | `hashlib.sha256(data).hexdigest` | 56 |
| external_call | `sha256_digest` | `hashlib.sha256` | 56 |
| unresolved_call | `compact_bytes` | `compact_text(value, allow_nan=allow_nan).encode` | 37 |
| step_limit | `infrastructure_page_names` | `first 12 steps` | 0 |

## Behavior

This flow starts at `infrastructure_page_names` and is classified as `api`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

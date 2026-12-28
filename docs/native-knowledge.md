# Native knowledge reads

LLM Wiki keeps human-editable Markdown as the canonical documentation. After
bootstrap or sync commits a knowledge-capable wiki, its generated observations
are the normal bounded evidence plane for coding agents and other
knowledge-aware readers through the supported context and query interfaces.
The `.llm-wiki-knowledge.json` file is the validated, deterministic projection
behind those interfaces, not the normal consumer interface or an editable
source of truth. It is not an approval record or proof that an observation is
still current.

For operational details, see
[Native knowledge artifact operations](native-knowledge-artifacts.md). For
audience value, adoption tiers, and candidate evaluation designs, see
[Native knowledge use cases](native-knowledge-use-cases.md).
For public imports, installation, workspace boundaries and compatibility, see
[Integrating native knowledge](native-knowledge-provider.md).
For durable source/prose review, explicit acknowledgment and complete recovery,
see [Ordinary documentation review](maintenance.md).
For a small downstream integration, follow the
[native knowledge tutorial](../examples/native-knowledge/README.md). Its Python
client bootstraps a separate project without installing agent instructions.

Knowledge-aware commands read the projection together with
`.llm-wiki-surface.json` and the artifact commitments in
`.llm-wiki-manifest.json`. A consumer never serves knowledge from a mismatched
set of those files.

## Observation basis and computed freshness

A persisted observation basis records what was evaluated when a concept was
generated. Depending on the concept, that basis can include a
repository-relative source path, observation scope, extractor identity,
source-content hash, concept-observation hash, and producer configuration
basis. These values explain an observation; they do not persist a timeless
`current` verdict.

Freshness is computed for one read operation by comparing the recorded basis
with an already-collected live source and producer basis:

| State | Meaning |
|---|---|
| `current` | The complete comparable live basis matches the recorded basis. |
| `nonsemantic-source-change` | Source changed; recorded structure unchanged; behavior not evaluated. |
| `unknown` | The comparison lacks enough reliable information for a stronger result. |
| `source-changed` | The concept-scoped observation changed. |
| `source-missing` | A reliably mapped source is confirmed missing. |
| `basis-incompatible` | The producer, configuration, schema, mapping, or observation basis cannot support a positive comparison. |

The live generation-options commitment is recomputed from the validated
manifest policy, the reader's active options and defaults, and the actual
inventory mode. Readers never reuse the recorded hash as the live value. A
different effective option basis reports `basis-incompatible`; an option basis
that cannot be evaluated leaves freshness unavailable. A positive comparison
requires the same effective source-selection inputs that generated the
projection.

Freshness does not imply truth, human review, lifecycle, or authorization. A
hash match means only that the compared observation basis is unchanged. It
does not make an unverified concept verified or an active concept approved.

Even with live evaluation, flows, workflows and dependency views keep structural
freshness `unknown` (`freshness-not-modeled`). An unchanged entry-point module does not
prove that downstream calls are unchanged. A matching visible trace also does
not establish compatible producers, traversal options or source selection;
an aggregate input hash alone is not a complete per-view observation basis.
These views need their own recorded and live derivation commitments before
they can claim structural currentness. Inspect exact flow or dependency
queries for captured observations, retaining their uncertainty and bounds.
Authored Behavior and other semantic claims still require independent review.

Snapshot-only operations, including `llm-wiki status` and MCP `get_status`, do
not collect a live source basis. They report
`freshness: unevaluated (snapshot-only read)` instead of claiming that
concepts are current. MCP also returns `freshness_evaluated: false`; when a
projection is present, its `knowledge_summary` has null freshness counts. The
status CLI renders the disclosure as a text line.

## Analysis compatibility

A supported sync records the analysis implementation, effective configuration and
runtime identity alongside exact producer versions. Readers automatically use
these commitments to compare knowledge across package releases when the relevant
analysis inputs match. Source edits and deletions still produce freshness findings.
Built-in providers support this contract; custom extractors and third-party plugin
contributions retain exact-version requirements.

Qualified runtime profiles can share a comparison identity across platforms.
Other identified runtimes require an exact runtime match. TypeScript capture
records the active Node version as well as the prepared helper toolchain, so a
changed Node executable changes the comparison basis even with an existing cache. Missing or unsupported
analysis information remains visible and cannot establish freshness. Changes to a
registered implementation input require refresh even when the package version is
unchanged. The first contract uses conservative file-level implementation inputs.

Use `--comparison-policy exact-v1` to require exact producer versions, or
`--comparison-policy analysis-v1` to require the new analysis metadata. The default
`auto` uses conservative comparison for legacy knowledge. An owning sync
refreshes legacy analysis metadata and observations while preserving the
supported storage format. Sharded, packed or indexed storage and ordinary
review tracking require explicit adoption; human governance remains separate.
Read-only commands never migrate. Artifact hashes, verification receipts and
human review retain their existing binding rules.

Doctor and CI reports automatically select v4 for migrated knowledge. Applications
that pin an older report format can select `exact-v1` explicitly. Python read APIs
accept `comparison_policy`; MCP servers accept the same option at startup. A
captured service or context session keeps its comparison policy for its lifetime.

## Availability states

Every native read exposes an availability and a stable reason:

| Availability | Consumer behavior |
|---|---|
| `ready` | All projection commitments match. Validated concepts, relationships, and optionally computed freshness are available. |
| `absent` | No knowledge projection is committed. The independently validated wiki surface remains usable. Absence is not an empty trustworthy graph. |
| `degraded` | Invalid or mixed projection state was rejected and policy selected a surface-only fallback. Knowledge, evidence, and freshness are unavailable. |
| `unsupported` | A knowledge, surface, or manifest schema is newer than the reader supports. The unsupported knowledge is not served. |

Examples of stable reasons include
`all-projection-commitments-match`,
`knowledge-projection-not-present`,
`policy-selected-surface-only-fallback-after-invalid`,
`policy-selected-surface-only-fallback-after-mixed-snapshot`, and the
corresponding `*-version-unsupported` reason.

Callers should branch on `availability`, not interpret `found: false` as proof
that no concept exists. In degraded, unsupported, and absent states, native
queries return explicit status and do not fabricate empty knowledge,
evidence, or freshness.

## Bounded knowledge mode

Use an explicit knowledge mode when context should carry the bounded native
evidence selection and its qualification signals:

```console
llm-wiki context --src-dir . --wiki-dir docs/llm_wiki \
  --budget 32000 --focus changed --knowledge-mode auto --read-only \
  --format json
```

Explicit mode selects the `llm-wiki-context/v2` contract. The same field and
values are available on every context interface:

| Interface | Mode input | Context result |
|---|---|---|
| CLI | `--knowledge-mode` on `llm-wiki context` | `knowledge` and, when requested, `ranking_policy` |
| Python | `build_context(..., knowledge_mode=...)` | `knowledge` and, when requested, `ranking_policy` |
| Python packet | `build_qualified_context(..., knowledge_mode=...)` or `request["knowledge_mode"]` | `response.knowledge` and, when requested, `response.ranking_policy` |
| MCP | `get_context(..., knowledge_mode=...)` | `knowledge` and, when requested, `ranking_policy` |
| MCP packet | `get_context_packet(..., knowledge_mode=...)` | `packet.response.knowledge` and, when requested, `packet.response.ranking_policy` |
| Raw protocol | `knowledge_mode` in a `llm-wiki-context/v2` request | The same v2 context fields |

The mode values have deliberately different availability behavior:

| Mode | Behavior |
|---|---|
| `off` | Does not construct or select native knowledge. It returns `status: disabled`, `availability: not-evaluated`, and `reason: knowledge-selection-disabled`. A qualified packet still records the independently captured knowledge basis. |
| `auto` | Selects bounded native knowledge when it is ready; otherwise returns a successful, read-only fallback with the exact availability and reason. |
| `required` | Selects when availability is ready. Unavailable knowledge produces `knowledge-required-unavailable` and no normal context response or packet. It does not require every selected concept to be live-current. |

A ready projection with no relevant concepts is a successful fallback in both
`auto` and `required`: `status` is `fallback`, availability remains `ready`,
and the reason is `no-relevant-native-selection`. Snapshot-only knowledge can
also satisfy `required` because the availability is ready, but its freshness
limitation remains explicit.

### Outcome and fallback signals

Every successful v2 response carries `mode`, `status`, `availability`,
`reason`, `selected`, `freshness_evaluated`, three independent `bounds`
records, and `fallback`. Consumers should use those fields together:

| Outcome | Status and availability | Stable reason |
|---|---|---|
| Native selection | `selected`, `ready` | `knowledge-ready`, `knowledge-snapshot-only`, `knowledge-source-changed`, or `knowledge-results-truncated` |
| No relevant native selection | `fallback`, `ready` | `no-relevant-native-selection` |
| Projection absent | `fallback`, `absent` in `auto` | `knowledge-projection-not-present` |
| Projection or basis rejected | `fallback`, `degraded` in `auto` | `policy-selected-surface-only-fallback-after-invalid`, `policy-selected-surface-only-fallback-after-mixed-snapshot`, `surface-validation-failed`, `knowledge-basis-incompatible`, or `governance-missing` |
| Projection schema too new | `fallback`, `unsupported` in `auto` | `knowledge-schema-version-unsupported` |
| Minimal selection exceeds the wire limit | `fallback`, `degraded` in `auto` | `knowledge-result-exceeds-size-limit` |

For an unavailable `required` request, these availability and reason values
appear in the `knowledge-required-unavailable` error instead of a normal
response. The error does not emit a packet or authorize a mutation.

An `auto` fallback reports its evidence order in `fallback.evidence`:
`independently-validated-surface` when that surface is safe, then `markdown`,
then `targeted-source-or-runtime`. A failed surface validation omits the first
entry. The array is a conservative next-evidence route, not an assertion that
the fallback evidence proves the missing native conclusion. In particular,
`found: false` remains inconclusive whenever native knowledge was not selected.

Selected native results are bounded independently at 20 `concepts`, 20
`pages`, and 40 `relationships`. Each collection reports exact `total`,
`returned`, and `truncated` values. The source-file token budget and
`bounds.files` remain a separate boundary. When serialized size requires
further reduction, the response drops relationships, then pages, then concepts
deterministically; it never presents a reduced result as complete.

### Optional freshness preference

`prefer_fresh` defaults to false and never controls whether native knowledge
is included. When explicitly requested, it is only a current-first ordering
preference within an existing source relevance tier, and only under budget
pressure. It applies only when `auto` or `required` selected knowledge and
qualified freshness ranks are available. It does not filter stale content,
move a less-relevant file into a higher tier, or turn `current` into a truth or
review claim. The CLI spelling is `--prefer-fresh`; Python, MCP, and raw
requests use `prefer_fresh`.

A successful response includes `ranking_policy` only when the preference was
requested. Inspect `applied` and `reason`; the stable non-application reasons
are `knowledge-selection-disabled`, `knowledge-unavailable`,
`no-budget-pressure`, and `qualified-freshness-ranks-unavailable`.

### Snapshot-only versus live-qualified reads

Snapshot-only operations use committed or captured bytes without collecting a
live source basis. Status validates the committed wiki view, packet-byte
validation checks the retained packet bytes, and the command-line derived
projections described below use their committed input view. They must retain
`freshness_evaluated: false` or the exact snapshot-only disclosure and must not
infer currentness.

An explicit `auto` or `required` live context request, or a live documentation
query service, collects a live source basis and produces bounded output. Even
then, inspect each concept's `state`, `reason`, and
`live_comparison_performed`: an evaluated aggregate can contain concepts for
which no reliable live comparison was possible. Packet reconciliation
performs a new binding comparison; it does not retroactively turn a
snapshot-only per-concept result into a live-qualified one. Neither kind of
read establishes runtime behavior, semantic truth, approval, or authorization.

### Recovery is separate from governance adoption

Fallback is read-only and never initializes governance or refreshes artifacts
implicitly. If an ordinary ungoverned projection is absent or a generated
projection is drifted while its authority inputs remain valid, explicitly run
sync with the same source root, wiki root, source-selection policy, and any
external-source authorization. If the installed reader does not support the
projection schema, update that installed package first, verify its version,
and only then sync.

If a governed projection declares a ledger that is missing, restore
`.llm-wiki-governance.json` from version control or an owner-approved backup
before regeneration. Do not run `knowledge init` as recovery. Choosing to
adopt durable governance in a previously ungoverned repository remains a
separate, explicit product decision described below.

## Semantics you should expect

Three conservative results are deliberate consumer contracts:

- Branch on `freshness_evaluated` before interpreting any per-concept
  freshness state. `false` means that no live evaluation was performed, so a
  consumer must not infer `current` or `stale`. `true` means a freshness report
  was produced, but does not guarantee that every concept had a live basis:
  inspect each result's `live_comparison_performed` flag and reason, including
  `live-evaluation-not-performed`. When live evaluation is available,
  document-only and aggregate-scoped concepts report `unknown` with
  `freshness-not-modeled`. Infrastructure is not unconditionally unknown: a
  concept with a complete recorded infrastructure basis is live-comparable.
  An older concept without a reliable basis normally reports `unknown` with
  `recorded-basis-unavailable`; if its partial basis maps to a source that is
  reliably known missing, the reason is
  `missing-source-has-no-reliable-recorded-basis` instead. Any `unknown` result
  establishes neither currentness nor staleness.
- A governance ledger stores the anchors and provenance of a human review, not
  a lasting validity verdict. Validity is computed from the current section
  and evidence anchors whenever a governance projection or live review report
  is assembled. If those anchors no longer match, the review event remains
  available with state `expired` and a reason. Treat `expired` as
  advisory-invalid: preserve its provenance, but do not use it as current
  review or approval evidence.
- A ledger-first governance update or an interrupted artifact write can leave
  the authoritative ledger temporarily out of step with its generated
  projection and manifest commitment. When a read reports `degraded`, use it
  only as a read-only surface fallback: do not serve native knowledge,
  evidence, or freshness, and do not interpret the rejected projection as an
  empty graph. After validating or restoring the ledger, rerun the
  `llm-wiki sync` command; readers return `ready` only after all commitments
  match again.

## Durable identity and governance

Projects can opt into durable concept identity with:

```bash
llm-wiki knowledge init --wiki-dir docs/llm_wiki
```

Initialization creates the version-controlled
`.llm-wiki-governance.json` ledger, establishes a checkout-independent bundle
identity, and allocates a stable UID for each current concept. Repeating the
command is idempotent. Once allocated, a UID comes from the ledger rather than
being recomputed from the current path. Sync and migration allocate only
genuinely new concepts and keep older allocations even when their source or
page is temporarily absent. The bundle ID is immutable after its first
committed projection; a different live ledger namespace is a conflict, not an
implicit reinitialization.

The ledger is the authority for stable allocations, historical locator and
natural-key aliases, explicit lifecycle events, and section-scoped human
reviews. The governance data joined into `.llm-wiki-knowledge.json` is a
disposable query projection. The manifest commits the exact governance input
hash, but neither the manifest nor the generated projection can recreate or
override the ledger.

Inspect current state with:

```bash
llm-wiki knowledge status --wiki-dir docs/llm_wiki
llm-wiki knowledge status --wiki-dir docs/llm_wiki --format json
```

Exact UID, locator-alias, and natural-key-alias lookup is available through the
Python and MCP concept queries. Locator-only projects remain compatible when
no ledger exists; their locators are not described as stable IDs.

Governance authoring is a repository-local, explicitly adopted capability. The
core does not promote it into downstream integrations, infer that a generic
wiki/artifact reader is a native-governance consumer, or initialize it to
satisfy an adapter. An external consumer must separately demonstrate that it
uses UID, lifecycle, review-validity, and limitation fields correctly before
its integration can be treated as qualified.

### Moves and aliases

Supported sync and migration renames carry the existing UID and retain prior
coordinates as aliases. There is one exception. If a class moves to another file
or a file to another folder, and the page gets another name, sync carries the
text along, but the UID stays with the old name. Otherwise, nothing else could
ever have this name. To carry the UID as well, or for an ambiguous manual
rename, stage the identity move between the content rename and sync. The old
name then belongs to this concept for good:

```bash
# Rename the page or source first.
llm-wiki knowledge move \
  --wiki-dir docs/llm_wiki \
  --uid lw:guide:0123456789abcdef0123456789abcdef \
  --to-locator llm-wiki://guides/new-name \
  --to-natural-key guide:guides/new-name.md
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki
```

The staged boundary is intentionally degraded: the ledger has moved while the
last generated projection still names the previous locator. Readers do not
serve that mixed state. The following sync restores parity without changing
the UID. If the target is already owned by another UID, the move fails and no
automatic merge occurs.

Add a known historical coordinate without moving the current concept:

```bash
llm-wiki knowledge alias \
  --wiki-dir docs/llm_wiki \
  --uid lw:guide:0123456789abcdef0123456789abcdef \
  --type locator \
  --value llm-wiki://guides/older-name
```

All governance mutations support `--dry-run`.

### Lifecycle and human review

Lifecycle is explicit and independent of evidence freshness. Source removal
does not deprecate a concept. Every lifecycle command requires an actor and a
real authored event time:

```bash
llm-wiki knowledge lifecycle set \
  --wiki-dir docs/llm_wiki \
  --uid lw:module:0123456789abcdef0123456789abcdef \
  --state active \
  --actor-kind human \
  --actor-id maintainer.example \
  --authored-at 2026-07-27T12:00:00Z

llm-wiki knowledge supersede \
  --wiki-dir docs/llm_wiki \
  --uid lw:module:0123456789abcdef0123456789abcdef \
  --successor-uid lw:module:fedcba9876543210fedcba9876543210 \
  --actor-kind human \
  --actor-id maintainer.example \
  --authored-at 2026-07-27T12:30:00Z
```

Allowed transitions are `unknown` to `draft`, `active`, or `deprecated`;
`draft` to `active` or `deprecated`; `active` to `deprecated` or
`superseded`; and `deprecated` to `active` or `superseded`. A superseded
concept is terminal. Supersession requires a different existing UID and cycles
are rejected.

Human review binds one semantic section, not an entire page:

```bash
llm-wiki knowledge review \
  --wiki-dir docs/llm_wiki \
  --uid lw:module:0123456789abcdef0123456789abcdef \
  --section 'llm-wiki://modules/accounts#section/accounts%20Module~1/Description~1' \
  --reviewer-kind human \
  --reviewer-id reviewer.example \
  --method manual-review \
  --method-version 1 \
  --authored-at 2026-07-27T13:00:00Z
```

Review validity is computed from the current semantic section hash and its
declared evidence basis. An expired review reports `scope-changed`,
`evidence-changed`, `basis-incompatible`, `section-missing`, or
`concept-missing`. Generated-only churn does not expire a review when the
semantic projection and evidence basis are unchanged.

### Safe machine verification

Machine checks are separate from human review and semantic authorship. They run
only through the explicit command:

```bash
llm-wiki knowledge verify \
  --wiki-dir docs/llm_wiki \
  --checker artifact-integrity \
  --checker internal-links
```

The application owns the checker registry. Knowledge or Markdown can name
neither a command, arguments, executable, helper, URL, environment, container,
plugin, subprocess, network operation, nor language-model instruction.
Verification writes the disposable deterministic
`.llm-wiki-verification.json` receipt, bound to the selected scope, current
knowledge hash, surface/envelope commitments, optional governance hash, and
checker versions. Consumers that inspect the receipt, including API queries
and lint, only validate and compare it; they never run a checker. Unknown
checker IDs fail closed, and a failed check remains failed machine evidence
rather than becoming a review or truth claim.

Receipts are unsigned, repository-local, disposable evidence rather than
remote attestations. Repository permissions and version-control review supply
their provenance.

### Conflict resolution and recovery

The ledger uses map-keyed records plus predecessor-linked lifecycle events so
ordinary independent additions merge predictably and conflicting ownership or
event forks remain visible. After a merge, `llm-wiki team resolve-conflicts --write`
joins the additions of both branches. If they contradict each other, it leaves
the ledger to you:

1. preserve every previously allocated UID;
2. keep both non-conflicting additions;
3. ensure each UID, locator, natural key, and alias has one owner;
4. resolve lifecycle forks rather than choosing by timestamp or branch order;
5. retain digest-bound review events that still reference allocated UIDs;
6. run sync, which validates the resolved ledger before page mutation and
   regenerates its projection, then run `knowledge status`.

If a governed manifest or projection exists but the ledger is missing, restore
`.llm-wiki-governance.json` from version control or backup. Do not run
`knowledge init`: the command fails closed rather than reallocating identities.
If generated artifacts alone are damaged, retain the ledger and rerun sync.
An interrupted ledger-first update is safe to resume; readers reject the
temporary ledger/projection mismatch.

## Safe derived projections

Static-site and Obsidian mirrors can opt into a bounded knowledge summary after
durable identity has been initialized and the wiki has been synchronized:

```bash
llm-wiki site export \
  --wiki-dir docs/llm_wiki \
  --out-dir site \
  --format mkdocs \
  --knowledge-metadata summary

llm-wiki site check \
  --wiki-dir docs/llm_wiki \
  --out-dir site \
  --knowledge-metadata summary

llm-wiki obsidian export \
  --wiki-dir docs/llm_wiki \
  --vault-dir ~/Vaults/project \
  --knowledge-metadata summary

llm-wiki obsidian check \
  --wiki-dir docs/llm_wiki \
  --vault-dir ~/Vaults/project \
  --knowledge-metadata summary
```

Enrichment is disabled by default. With no `--knowledge-metadata` option, the
exporters retain their ordinary output contract and do not load native
knowledge. Deleting either mirror loses no authority; rerun the corresponding
export command to rebuild it. Canonical Markdown, repository source, and the
durable governance ledger remain authoritative for their respective fact
classes. Non-default projection options are rejected unless
`--knowledge-metadata summary` is also present.

For byte-compatible legacy behavior, an unenriched Obsidian export retains its
existing optional source-inventory relationship scan. Knowledge enrichment
replaces that path with the committed native graph and does not scan source.

Both exporters build from one validated, committed `KnowledgeReadView`. They
reject absent, invalid, mixed-snapshot, page-mismatched, or ungoverned
projections instead of publishing optimistic metadata. The command-line export
uses a snapshot-only view, so `knowledge_freshness` is `not-evaluated`; it does
not scan source merely to claim current freshness. A separate caller that has
already collected a complete live evaluation can supply the resulting
projection through the service API.

Every enriched page carries the read-wide disclosure separately from its
per-concept result. A command-line snapshot export includes this front-matter
fragment:

```yaml
llm_wiki:
  freshness: "unevaluated (snapshot-only read)"
  knowledge_freshness: "not-evaluated"
  knowledge_freshness_reason: "not-evaluated"
```

The `freshness` value describes aggregate evaluation for the projection;
`knowledge_freshness` and `knowledge_freshness_reason` describe that page's
concept.

The summary is written under `llm_wiki` front matter and contains only:

- the projection schema and selected redaction profile;
- the bundle-namespaced concept UID and concept kind;
- the repository identity and identity source, which remain `unknown` in the
  portable profile unless the caller explicitly corroborates a
  `configured-public` identity;
- explicit lifecycle state and an optional namespaced successor UID;
- structural evidence state and reason;
- the aggregate `freshness` disclosure plus per-concept freshness state and
  reason;
- bounded section-review state, counts, truncation, and safe section results;
- a separate disposable machine-check state, reason, recorded result, and
  aggregate check counts; and
- the exact committed source knowledge hash used for parity checking.

The default `public-portable` profile is allowlist-only. It omits raw evidence,
source coordinates, local actors, producer and plugin detail, unknown
extensions, private repository identities, non-parity hashes, credential-like
values, environment detail, and absolute paths. Repository identity remains
`unknown` unless trusted current command configuration supplies
`--knowledge-public-repository-identity` and that value exactly corroborates a
`configured-public` identity in the committed artifact. The `internal` profile
can retain safe repository, producer, actor, evidence, and extension detail,
but it still rejects or omits credentials, raw private remotes, environment
dumps, raw plugin settings, and machine-local absolute paths:

```bash
llm-wiki site export \
  --wiki-dir docs/llm_wiki \
  --out-dir private-site \
  --knowledge-metadata summary \
  --knowledge-profile internal
```

These profiles govern added native-knowledge metadata, not the canonical
Markdown body that the mirrors are designed to preserve. Treat canonical prose
and media as publication input and review them separately before publishing a
public site or vault.

Site enrichment enables effective front matter for every projected page. In a
user-profile site, the canonical wiki `index.md` concept is attached to
`generated-reference.md`, not to the human landing page. Site checking compares
every emitted value to the same committed source hash, validates unique UIDs
and successor references, and checks cross-wiki hub collisions before a hub
export writes output. Enriched export also refuses unsafe destinations or
unexpected stale Markdown carrying projected knowledge before its first write;
checking rejects duplicate front-matter keys, unallowlisted `llm_wiki` fields,
and knowledge metadata on the user-profile landing page.

Obsidian enrichment renders a deterministic `Typed Relationships` section from
the same native graph used by query, context, API, and MCP consumers. It reports
direction, kind, resolution, evidence counts, coverage, totals, limits, and
truncation. Only a resolved concept that is present in the exported vault
becomes a wikilink; external, ambiguous, unresolved, absent, and truncated
relations remain labeled text. The exporter performs no independent source
inventory scan, and re-export never overwrites a human sidecar note. When a
caller intentionally keeps sidecar notes outside the vault, enriched pages use
a path-free label instead of emitting an absolute transclusion. An enriched
re-export also refuses a stale generated mirror page that still carries
projected knowledge metadata, while leaving unrelated Markdown and human
sidecars untouched.

The current interface intentionally has no OKF export command. A one-way OKF
mapping remains conditional on a named consumer that supplies required fields,
an approved example bundle and delivery workflow, and a responsible maintainer.
Native artifacts and canonical Markdown will remain authoritative if such an
interchange view is added later.

## Typed graph and section ownership extensions

The knowledge index keeps its closed `llm-wiki-knowledge/v1` core contract.
Richer structural relationships and section-scoped ownership are published as
two reserved, independently versioned extensions:

| Extension key | Extension schema | Purpose |
|---|---|---|
| `llm-wiki/typed-graph-v1` | `llm-wiki-typed-graph/v1` | Evidence-backed structural relationships and analyzer coverage. |
| `llm-wiki/section-ownership-v1` | `llm-wiki-section-ownership/v1` | Ordered Markdown sections, ownership, and scoped hashes. |
| `llm-wiki/governance-v1` | `llm-wiki-governance/v1` | Disposable stable-identity, alias, lifecycle, successor, and computed review projection. |

This keeps the existing `derived_from` and `links_to` records and their query
behavior unchanged. A v1 consumer that does not use these extensions can
continue to use the core projection. A knowledge projection can also be
`ready` while the typed-graph extension is absent; graph traversal then reports
`typed-graph-extension-not-present` rather than claiming that an empty graph
was observed.

### Typed relationship contract

Every typed edge has a deterministic `key`, `kind`, `from`, `target`, `origin`,
`resolution`, `evidence`, and `coverage`. Core directions are fixed:

| Kind | Direction and meaning | Required evidence |
|---|---|---|
| `contains` | Source-module concept → code-entity concept. | `containment` sample with source and target symbols. |
| `imports` | Importing source-module concept → imported module concept or unresolved/external endpoint. | `import` sample with source and target; location when the extractor provides one. |
| `calls` | Caller-owner concept → callee-owner concept or unresolved/external endpoint. | `call` sample with exact callable endpoints; ambiguous candidates retain their source symbols. |
| `entrypoint_for` | Callable-owner concept → user-flow concept. | `entrypoint` sample with callable endpoints and detector identity/version. |
| `reads` / `writes` | Observed flow or owner concept → concept or external resource. | `data-effect` sample with its observed owner and resource. |
| `depends_on` | Concept → explicitly declared package or external dependency; it is not a duplicate of every import. | `dependency` sample tied to the explicit declaration analysis. |
| `supersedes` | Reserved for governance-backed stable identity and is not emitted by structural analysis. | Governance-origin `supersession` sample with source, successor, and reason. |

Endpoints are one of a concept locator/UID, a source symbol, an external
resource, or an unresolved raw target with optional candidates. `origin` is
`extracted`, `inferred`, `markdown`, or `governance`; `resolution` is
`resolved`, `ambiguous`, `external`, or `unresolved`. Ambiguous and unresolved
analyzer observations remain so after concept lifting. Qualified plugin edge
kinds use `namespace/name` spelling and cannot shadow an unqualified core kind.

Repeated observations with the same edge identity are aggregated. Evidence
retains the full observed and unique counts, an input-basis hash, and a
deterministically selected bounded sample. Evidence `emitted` and `omitted`
describe that sample; the corresponding edge `coverage.truncated` states
whether samples were omitted. Per-edge `coverage` describes the materialized
observations for that edge; top-level graph `coverage` describes each upstream
analyzer, including its limitations. Query `bounds` are a third, independent
boundary applied after filtering. A non-truncated query therefore does not
imply complete analyzer coverage, and a truncated evidence sample does not
change the query's edge total.

The graph records static observations, not transitive truth or runtime
completeness. Import resolution is relative to the evaluated inventory; call
ownership is lifted while preserving source symbols; entry-point evidence
identifies its detector; and reads, writes, and dependencies appear only when
their analyzers provide supported observations. Missing locations stay unknown
instead of becoming line `0`. Analyzer depth limits, unsupported language
semantics, unresolved targets, and omitted evidence are disclosed rather than
upgraded to resolved facts.

Analyzer limitation codes are part of the graph's committed input basis.
`deep-analysis-disabled`, `flow-analysis-disabled`, and
`data-flow-analysis-disabled` mean the corresponding collection was not
evaluated. Dependency analysis additionally distinguishes disabled,
not-evaluated, and source-selection-limited scopes. Import locations depend on
extractor support; unavailable locations remain absent. Entry-point coverage
identifies invalid plugin records and failed detectors. Flow and data-flow
coverage reports static-inference, depth, per-collection, and upstream-total
limits; when an older extractor cannot supply pre-limit effect totals, the
graph says that those totals may be unavailable instead of claiming
completeness.

### Section ownership contract

Section observations are built from final post-merge Markdown. The parser
normalizes line endings, follows the heading hierarchy, and ignores headings in
frontmatter, fenced blocks, and indented code. A section locator is derived
from its page locator, heading path, and duplicate occurrence. Renaming a
heading intentionally changes its locator. Ordinals, parent locators, and a
page ordering hash make removal and reordering observable.

Every section has an exact hash and one conservative ownership state:

- `generated` sections have a structural hash;
- `semantic` sections have a semantic hash;
- `mixed` tables have separate structural and semantic projection hashes;
- `unknown` sections have neither scoped hash, so an unrecognized structure is
  never treated optimistically.

The policy mirrors the existing generation and sync authority boundary.
Descriptions and guide prose are semantic. Entity `Attributes`/`Methods` and
module `Classes`/`Functions` tables are mixed: generated row structure is
separate from the human-preserved description cells. Relationship, import,
local-dependency, flow, API, dependency-architecture, load-order, and known
infrastructure sections are generated. Flow `Behavior` and architecture
`Notes` sections are semantic. Recognized navigation sections are generated;
custom navigation sections carried forward by sync are semantic. Duplicate
canonical headings and unrecognized sections fall back to `unknown` unless a
document-specific rule explicitly preserves them. `SurfaceRole` remains the
coarse whole-page compatibility summary.

## Strict lint policy

`llm-wiki lint --strict` and `llm-wiki ci-check` validate native knowledge only
when the wiki contains or declares knowledge-capable artifacts. A legacy wiki
with no knowledge projection remains valid in surface-only mode.

Strict validation treats these conditions as hard issues:

- malformed, schema-invalid, unsupported, uncommitted, or mixed projection
  state;
- a mismatch between canonical Markdown, the surface index, the knowledge
  index, and manifest artifact commitments;
- missing or invalid promised structural evidence for module and entity
  concepts;
- invalid, missing, conflicting, bundle-mismatched, or projection-mismatched
  governance when a ledger or governance commitment is present;
- missing governed UIDs, invalid lifecycle history, supersession cycles, or
  malformed and expired review summaries;
- a present verification receipt that is malformed, stale, references an
  unknown checker version, or records a failed check.

Native freshness/drift reporting is disabled by default. Use
`--knowledge-drift-report` to include `unknown`, `source-changed`,
`source-missing`, `basis-incompatible`, `nonsemantic-source-change`, and
failure to construct a reliable live evaluation as warning diagnostics. On
`lint`, the flag also enables strict mode. These findings are always
nonblocking; there is no native-drift blocking mode. Disabling the report does
not suppress required structure, stale sync-manifest, projection/evidence
integrity, governance, review, or verification failures.
Dependency diagnostics such as cycles, undeclared dependencies, and unused
dependencies also remain non-failing diagnostics.

Use profile output when an integration needs the structured report and
separate knowledge load, evaluation, and check durations:

```bash
llm-wiki lint --strict --profile \
  --src-dir . \
  --wiki-dir docs/llm_wiki
```

When present, `knowledge_summary` contains aggregate availability, concept,
freshness, evidence-issue, degraded-reason, and operation-duration values. It
does not contain concept locators, source hashes, actors, private remotes, or
absolute paths.

## Context filters and ranking

The omitted-mode `llm-wiki-context/v1` compatibility protocol accepts
`freshness`, `evidence`, and typed-relationship filters as concept
refinements. Each refinement must accompany `surface` or `symbol`, because
those fields produce the concept candidates to refine. This legacy candidate
ordering is separate from the optional v2 `prefer_fresh` source-file ranking
described above.

```json
{
  "protocol": "llm-wiki-context/v1",
  "budget_tokens": 8000,
  "focus": ["changed", "neighbors"],
  "format": "json",
  "filters": {
    "surface": "entities",
    "freshness": "current",
    "evidence": "present",
    "relationship_kind": "calls",
    "relationship_origin": "extracted",
    "relationship_resolution": "resolved",
    "relationship_direction": "incoming"
  }
}
```

`freshness` accepts the six computed states listed above. `evidence` accepts
`present`, `missing`, `invalid`, `unknown`, or `not-applicable`.
`relationship_kind` accepts a core or qualified plugin edge kind;
`relationship_origin` and `relationship_resolution` accept the typed-graph
values described above; and `relationship_direction` accepts `incoming`,
`outgoing`, or `both`.

Knowledge refinements affect concept references, not the source-file token
budget or source-file priority. Candidates are filtered before the context
limit is applied. With live freshness available, the deterministic ranking is:

1. `current`;
2. `nonsemantic-source-change`;
3. `unknown`;
4. `source-changed`;
5. `source-missing`;
6. `basis-incompatible`;
7. evidence presence, then canonical path, as tie-breakers.

Without an explicit freshness filter, stale and unknown candidates are retained
and a warning explains their presence. If knowledge or live freshness is
unavailable, context does not apply optimistic ranking: it uses deterministic
path order, reports the availability reason, and explains whether a requested
refinement matched no candidates.

This refinement ranking does not remove a stale or unknown candidate unless
the request supplied an explicit filter. It also does not change relevance
tiers or imply that a `current` observation is true, reviewed, or representative
of runtime state.

The `knowledge_selection` object on a knowledge-aware surface or symbol result
discloses:

- `unfiltered_total`;
- `filtered_total`;
- `returned`;
- `truncated`.

The context source-file budget also returns
`bounds.files = {total, returned, truncated}`. Here `truncated` means files were
omitted. The existing top-level context `truncated` field is broader and can
also be true when a returned file was downgraded to a smaller detail level.
JSON and Markdown protocol envelopes retain these bounds together with the
omitted- and downgraded-file summaries.

The `knowledge` object reports `availability`, `reason`, `freshness`, and
`freshness_evaluated`. For example, a live context response can include:

```json
{
  "knowledge": {
    "availability": "ready",
    "reason": "all-projection-commitments-match",
    "freshness": "evaluated (6 concepts)",
    "freshness_evaluated": true
  }
}
```

The aggregate `freshness` count means that the evaluator returned one result
per concept. It does not assert that every concept had a live comparison.
Enriched page references use compact origin, evidence, semantic verification,
freshness, lifecycle, section-review, and machine verification summaries.
Inspect a page's freshness `state`, `reason`, and
`live_comparison_performed` before making a concept-specific claim. Review
summaries contain only state counts, truncation, and stable reason codes.
Machine-verification summaries contain only receipt state and check counts;
reviewer identities, event metadata, receipt scope identifiers, diagnostics,
full evidence, and hashes are not embedded in ordinary context.

Typed-graph enrichment appears only when at least one relationship filter is
supplied. It reports graph availability/reason, direction, all-incident and
filtered totals, returned/truncated counts, and compact analyzer/edge coverage.
It never embeds graph edges, evidence samples, or hashes. When the extension is
absent or the knowledge projection is unavailable, context reports that state
instead of treating the graph as empty.

## Python API

For one exact target, `inspect_concept` returns the existing concept, typed
graph and section query envelopes plus a separate coverage report from one
read view:

```python
from llm_wiki_cli import api

inspection = api.inspect_concept(
    "llm-wiki://entities/User",
    src_dir="src",
    wiki_dir="wiki",
    live=True,
    limit=20,
)
```

The default is `live=False`: snapshot-only, with no source extraction and no
live-currentness claim. `live=True` authorizes one full inventory using built-in
source adapters. Helpers must already be prepared; Python callers can pass
`helper_cache_dir` to this operation or the live service builder. Source
selection and root policies retain their usual meaning. Run from the consumer
workspace; `allow_external_src` applies only to the source root.

The result schema is `llm-wiki-native-inspection/v1`. `concept`, `graph`, and
`sections` preserve their individual availability, freshness, resolution,
coverage and bounds. `coverage` is described below; `read_scope` and `cost`
disclose what was read. Cost uses the existing query scopes
`snapshot-index-only` or `full-inventory`, with `supplied_paths: 0` for an exact
target. Limits are explicit: one target, default 20 and maximum
100 entries per collection, 64 KiB per query, 16 KiB for coverage, and 256 KiB
for the complete compact JSON result. `truncated` also reflects component
truncation. Edge evidence samples remain opt-in with `include_evidence=True`;
compact evidence counts remain present by default. Source/wiki changes detected
during composition abort the whole read. This operation does not retain a
session cache or refresh projections.

The supported API exports `get_concept`, `related_concepts`,
`list_concept_sections`, `traverse_typed_graph`, and `explain_evidence`. Build one service when running
several queries so source extraction, live evaluation, and indexes are reused:

```python
from llm_wiki_cli.api import (
    build_documentation_query_service,
    explain_evidence,
    get_concept,
    related_concepts,
    traverse_typed_graph,
)

service = build_documentation_query_service(
    src_dir=".",
    wiki_dir="docs/llm_wiki",
)

concept = get_concept(
    "llm-wiki://entities/User",
    service=service,
)
neighbors = related_concepts(
    "llm-wiki://entities/User",
    direction="both",
    kinds=["derived_from", "links_to"],
    service=service,
)
typed_neighbors = traverse_typed_graph(
    "llm-wiki://entities/User",
    direction="incoming",
    kinds=["calls"],
    origins=["extracted"],
    resolutions=["resolved"],
    include_evidence=False,
    service=service,
)
evidence = explain_evidence(
    "llm-wiki://entities/User",
    service=service,
)
```

The identity lookup is exact. Accepted coordinates are a durable UID, current
concept locator/MCP URI, exact canonical wiki path, or a persisted locator or
natural-key alias; there is no fuzzy identity match.

Knowledge query results share this envelope (compact concept fields are
abbreviated here):

```json
{
  "knowledge": {
    "availability": "ready",
    "reason": "all-projection-commitments-match",
    "freshness": "evaluated (6 concepts)",
    "freshness_evaluated": true
  },
  "query": "llm-wiki://entities/User",
  "found": true,
  "ambiguous": false,
  "matches": [
    {
      "locator": "llm-wiki://entities/User",
      "canonical_path": "entities/User.md"
    }
  ],
  "bounds": {
    "matches": {
      "total": 1,
      "returned": 1,
      "truncated": false
    }
  },
  "total": 1,
  "returned": 1,
  "truncated": false
}
```

Here `knowledge.freshness` is the aggregate disclosure for the read. It does
not replace the compact concept's freshness `state`, `reason`, and
`live_comparison_performed`, which determine whether that particular concept
was compared with a live basis.

Method-specific fields are additive:

- `get_concept` adds one compact `concept`;
- `related_concepts` adds `concept`, `direction`, `kinds`, bounded
  `relationships`, `related_concepts`, `unresolved_targets`, and
  `external_targets`;
- `traverse_typed_graph` adds typed-graph availability, the selected
  direction/kind/origin/resolution filters, and bounded `edges`;
- `explain_evidence` adds `concept` and full stored/computed `evidence`, with
  its relationship observations bounded by the query limit.

Typed traversal omits evidence samples and their aggregate input hash by
default. Pass `include_evidence=True` only when the repository-sensitive
source-symbol, location, detector, reason, and attribute samples are needed.
Compact results still carry evidence counts and coverage, so omission is not
presented as completeness.

The default query limit is 20. A caller can pass a different positive limit
when building the Python service. Supplying `service=` to an API wrapper reuses
that service and performs no new extraction.
Treat a reused service as one captured operation, and rebuild it for later
work that requires a fresh view.

### Coverage diagnostics

`api.get_knowledge_coverage(wiki_dir="wiki")` reports snapshot eligibility;
adding `src_dir="src", live=True` evaluates freshness. Passing `service=service`
instead derives the report from that service without another scan; the service
owns its read scope, so root/helper/selection overrides are rejected.

The separate `llm-wiki-knowledge-coverage/v1` report leaves existing aggregate
summaries and packet v1/v2 contracts unchanged. `counts` and `by_kind` expose
`total`, `modeled`, `unmodeled`, `compared`, and `modeled_freshness`. Modeled
means the structural observation contract applies, even if its recorded or
live basis is missing or incompatible. Aggregate observations and unsupported
page kinds remain unmodeled. Only actual live comparisons enter `compared`.
Thus `total = modeled + unmodeled`, `compared <= modeled`, and live
`modeled_freshness` counts sum to `modeled`.

`reasons` counts stable outcome codes. Snapshot-only reports have null
`modeled_freshness` and `reasons`; unavailable native knowledge has null counts,
kind groups and reasons, rather than fabricated zeroes. A ready empty model
has zero counts. Kind/reason labels are allowlisted; extension labels group
under `other`. The aggregate report contains no concept identities, source
paths or raw evidence. It is diagnostic and does not create a CI gate.

### Native query failures

The native APIs retain the public exception classes and expose safe `code`
and `details` values with a `field`; wiki path-policy errors can also retain a
validated wiki-relative `path` for recovery. Codes include `invalid-request`,
`full-inventory-required`, `path-policy-error`, `workspace-state-error`,
`artifact-integrity-error`, and `context-read-mutated`. Missing source or
unprepared read helpers are workspace failures; invalid committed artifacts
without a trusted fallback are integrity failures. A snapshot read with no
validated surface is unavailable. Live or snapshot reads with a documented
validated fallback retain that result, and `found=False` under unavailable
knowledge does not establish that the concept is absent from the project.

Default exception messages omit resolved roots and offending values. Raw
causes remain available through `__cause__` for local debugging. Ordinary
Python argument-binding errors keep their normal behavior.

## MCP tools

The read-only MCP server exposes the same knowledge queries:

- `get_concept(locator_or_exact_route, limit=20)`;
- `inspect_concept(locator_or_exact_route, live=false, limit=20, include_evidence=false)`;
- `get_knowledge_coverage(live=false)`;
- `list_concept_sections(locator_or_exact_route, ownership=None, limit=20)`;
- `related_concepts(locator_or_exact_route, direction="both", kinds=None,
  limit=20)`;
- `traverse_typed_graph(locator_or_exact_route, direction="both", kinds=None,
  origins=None, resolutions=None, include_evidence=false, limit=20)`;
- `explain_evidence(locator_or_exact_route, limit=20)`.

Their result envelopes and degraded behavior match the Python query service.
MCP accepts positive limits, caps them at 100, and reports truncation. Existing
Markdown resources and `llm-wiki://...` resource URIs are unchanged.
`inspect_concept` and `get_knowledge_coverage` default to snapshot-only reads;
the existing dedicated query tools keep their live-service behavior. Native
semantic failures use `isError: true` with the same code/details in structured
content and JSON text. Argument-schema validation remains the MCP SDK's
responsibility.

MCP validates knowledge coordinates before constructing the live query service.
It accepts canonical wiki paths, exact `llm-wiki://` URI forms, durable UIDs,
and persisted governance aliases. Malformed, unsafe, or noncanonical
coordinates fail before source extraction. A syntactically valid coordinate
whose concept is absent still returns the standard `found: false` query
envelope.

`query_graph` continues to provide the legacy bounded flow, call,
dependency-neighborhood, and page-for-symbol queries. Typed traversal is
additive and does not change those operations. `search_wiki` defaults to 20
results, applies the same MCP cap of 100, and returns exact `total`, `returned`,
`truncated`, and `results`; legacy `count` remains an alias for `returned`.

MCP `get_status` is snapshot-only. Its relevant response fragment is:

```json
{
  "knowledge": {
    "availability": "ready",
    "reason": "all-projection-commitments-match",
    "freshness": "unevaluated (snapshot-only read)",
    "freshness_evaluated": false
  }
}
```

When a projection is present, the low-cardinality `knowledge_summary` repeats
the exact `freshness: unevaluated (snapshot-only read)` disclosure, reports
`concepts_evaluated: 0`, and leaves `freshness_counts` null. Status does not
run source extraction and does not claim current freshness.

MCP `check_wiki(strict=true, knowledge_drift_report=false)` uses the same
disabled native freshness default as the CLI. Set
`knowledge_drift_report=true` to include nonblocking native freshness
diagnostics; it implies strict validation. Structured output includes
`knowledge_drift_report`; the legacy `knowledge_drift_gate` field is always
`false`.

## Bounds and truncation

Bounded query collections default to 20 items. For Python callers, the service
limit controls the bound; externally supplied MCP limits never exceed 100.
Filtering is applied before limiting, and results are ordered deterministically.
Governance alias lookup indexes every persisted alias, while compact concept
responses apply the same query limit and report exact `alias_coverage`.
Governance authoring rejects more than 10,000 aliases for one concept rather
than generating a projection that violates its schema.

Every bounded query envelope includes a `bounds` mapping keyed by the response
path of the limited collection, for example `matches`, `callers`, `flow.steps`,
`pages`, `relationships`, `edges`, or `evidence.relationships`. Each entry
contains:

- `total`, the exact post-filter and post-deduplication candidate count before
  the response limit;
- `returned` is the number emitted;
- `truncated` is `true` when `total > returned`.

Knowledge relationship and evidence queries retain their top-level
`total`/`returned` aliases. Surface and MCP search responses retain `count` as
an alias for `returned`. These counts describe response-layer limiting, not
whether an upstream analyzer stopped at its own depth boundary.

Treat `truncated: true` as an incomplete graph. Increase the limit within the
supported boundary or narrow the direction/kind/filter; never infer that an
omitted neighbor does not exist.

There is no supported in-place edit or partial deletion for either reserved
extension. Consumers that do not need typed relationships can omit graph
filters and continue using the stable core queries. Legacy wikis that never
declared a knowledge projection remain readable in surface-only mode, but the
current CLI does not convert a committed knowledge-capable artifact set into
that legacy shape. If generated projections alone are damaged while the
manifest and any required governance ledger remain valid, use `llm-wiki sync`
to regenerate the manifest, surface, and knowledge artifacts together. Restore
missing or invalid manifest or governance state from version control or backup
before syncing. When the selected release requires migration, follow its
`llm-wiki migrate` and release-specific migration guidance. Deleting or editing
one extension by hand makes the committed artifact invalid or mixed rather
than rolling it back.

## Read-only and no-execution rules

Knowledge artifacts are inert data. Loading, validation, serialization,
freshness comparison, status, and query methods never execute a command,
subprocess, hook, plugin, URL, or extension value obtained from the artifact.
Artifact contents cannot grant access, authorize an operation, or select a
projection/redaction policy.

Verification receipts are inert data too. Only `knowledge verify` invokes the
fixed application-owned pure checker registry. Receipt loading and strict lint
compare recorded anchors and checker versions without invoking the recorded
checker.

After a documentation query service is built, its query methods perform no
filesystem or network I/O. Building a live service performs static source
analysis through application configuration and may use explicitly prepared
language helpers. Built-in extractors and helpers do not import or execute the
target application. The core MCP knowledge adapters expose no write operation
and core-owned paths do not write wiki, manifest, cache, hook, or configuration
files.

Installed extractor plugins remain trusted, unsandboxed project-local Python.
They can perform I/O or other effects while a live service is being built, so
their behavior remains governed by the existing trusted-plugin security model.
Plugin selection comes from application configuration, never from knowledge
artifact metadata.

`explain_evidence` intentionally returns detailed stored and computed evidence.
Treat that response as repository-sensitive and avoid copying it into public
logs. Ordinary context, status, and metrics surfaces use compact or aggregate
summaries instead.

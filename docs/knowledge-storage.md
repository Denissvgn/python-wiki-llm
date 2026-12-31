# Knowledge storage

Keep every reader and writer on a compatible library release. Normal project
setup selects current formats automatically: new bootstrap uses compressed
`packed-v4-deflate` knowledge and `indexed-v8` ordinary maintenance storage.
After a package update, run `llm-wiki upgrade` with the project's actual source
and wiki roots to upgrade valid older data. It retains recovery preimages and
reports their locations; preserve those copies until the upgrade is accepted.
Readers never migrate data, and damaged authority requires recovery.

Explicit older formats remain available for compatibility: the original JSON
file (`v1`), indexed JSON objects (`sharded-v2`) and indexed ZIP packs
(`packed-v3` and `packed-v4`). The format-specific commands below serve those
explicit compatibility or layout operations; agents need not select a format
for normal installation or upgrade.

Sharded storage keeps a small `.llm-wiki-knowledge.json` root and JSON objects in
`.llm-wiki-knowledge/objects/`. Commit the root, referenced objects, surface index
and sync manifest together. A normal checkout needs neither Git LFS nor a rebuild
to read that snapshot.

Markdown and `.llm-wiki-governance.json` remain the authority for authored content,
stable identity and review history. Storage migration preserves them.

## Choose the task read route

- A task request v2 with only source requirements can use
  `options.knowledge_mode: "off"` without a wiki. See the executable
  [source-only recipe](native-agent-workflow.md#source-only-task-without-a-wiki).
- A versionless native task uses the current bounded storage created by
  bootstrap or project upgrade. Existing flat storage is valid for its supported full readers;
  selected native task reads reject it. Use an authorized project upgrade with
  the actual source/wiki roots, retain the reported recovery copies, then run
  `storage-check --full`. See the
  [native recipe](native-agent-workflow.md#native-task-with-explicit-storage-adoption).
- Required native evidence stays required when missing, corrupt, unsupported or
  over budget. Reads do not migrate, bootstrap, sync or downgrade the request.

Current bootstrap and project upgrade establish ordinary maintenance ownership
with pending review, independently of human governance. Its
immutable `.llm-wiki-maintenance-adoption.json` marker requires the matching
manifest state and projections. A missing adopted owner must be restored from a
complete [maintenance recovery snapshot](maintenance.md#recover-complete-authority),
before any sync; manifestless seeding is not recovery. `indexed-v8` is available
only for an adopted maintenance owner and changes manifest storage independently
of sharded or packed knowledge. It does not make a flat knowledge root support
selected native task reads.

Canonical page names may contain words such as `Secret`, `Password` or `ApiKey`.
These are valid identifiers in both governed and ungoverned wikis. Paths still
must be normalized and relative, without traversal, control characters or URI
credentials. If an older reader or writer rejects an ordinary page name as
`credential-like fields`, upgrade every reader and writer to `agent-wiki-cli`
2.3.1 or newer before migrating. Preserve the page names and
the complete snapshot; initializing governance does not resolve that error.

## Choose a format for a large repository

| Format | Use it when |
|---|---|
| `sharded-v2` | You want bounded JSON files that ordinary text tools can inspect. |
| `packed-v3` | You want fewer checked-out files while Git handles repository compression. |
| `packed-v3-deflate` | You also want compressed files in the working directory. |
| `packed-v4` | You want finer routing and smaller writes, with more data packs than v3. |
| `packed-v4-deflate` | You want that finer layout with individually compressed members. |
| `packed-v4-fine`, `packed-v4-fine-deflate` | Several people or agents refresh the wiki often and its Git history must stay small. |

All packed formats contain the same logical knowledge. `packed-v3` uses
uncompressed ZIP members (`ZIP_STORED`); `packed-v3-deflate` compresses members
individually. V3 packs grow toward 4 MiB and have an 8 MiB hard ceiling, including
archive headers. Large collections split into additional packs. An individual
record that cannot fit is reported before publication.

The current v4 `local-v1` profile targets 1 MiB data packs, with the same 8 MiB
hard ceiling. Its locator leaves contain at most 24 rows. Small index pages
share content-addressed containers of at most 1 MiB under
`.llm-wiki-knowledge/index-pages/`; readers fetch committed page ranges directly.
This avoids a separate file for every small locator page. Full audits verify
every container and its exact page membership. Selected reads verify only the
pages and members they consume. A record may exceed the pack target while
remaining within the hard ceiling.

The root stays at `.llm-wiki-knowledge.json`. Both versions store packed data in
`.llm-wiki-knowledge/packs/`. V3 routing files live in
`.llm-wiki-knowledge/pack-index/`; v4 routing containers live in
`.llm-wiki-knowledge/index-pages/`. Commit all referenced files and companion
artifacts together. Readers access selected members directly; no extraction,
external database, network service or Git LFS is required.

Git normally displays ZIP changes as binary changes. Use the logical inspection
and comparison commands below to review the underlying records. Compression
savings and update costs depend on the data and the breadth of each change.

## Keep each refresh small

With the other packed formats, a sync that creates one page rewrites most of
the store. Two things cause it. Every link is recorded with its character
offset in the page, so a new entry in `index.md` gives every later link a new
identity. And packs hold about 1 MiB each, so a few scattered changes still
replace nearly every pack.

The fine profile changes both:

- A link is located by its offset within its own line, marked with the
  `llm-wiki/location-basis: line` extension, and does not repeat its page's
  hash; the page's own record already holds that hash. A link keeps its
  identity when other lines of the page change.
- Packs target 128 KiB. Git transfers a rewritten pack whole, so smaller packs
  make each push smaller. Expect roughly nine times as many pack files, each
  smaller; the total size of the store does not grow.
- Catalog nodes, the small parents of the knowledge tree, are packed apart from
  the records they point to. Most of them change whenever a record below them
  does, so sharing packs with records made each one rewrite a whole pack. A
  pack whose bucket starts with `1` holds catalog nodes; one that starts with
  `0` holds records.
- The locator finds a member by its place in the knowledge tree and takes its
  byte range from the pack's own ZIP directory. A locator row therefore stays
  the same when the member's content, size or position in its pack changes,
  and only a node added to or removed from the tree touches it. Locator leaves
  hold up to 96 rows, and each is stored in an index page file of its own so
  an unchanged leaf keeps its file.

On this project's own wiki, a sync that added one page changed 53% of the
stored members with `packed-v4-deflate` and about 1% with the fine profile.

Adopt it with a writing sync, and leave it the same way:

```sh
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki --knowledge-format packed-v4-fine-deflate --prune-storage
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki --knowledge-format packed-v4-deflate --prune-storage
```

The first sync after either change rewrites the whole store once. Later syncs
keep the adopted profile, and `llm-wiki upgrade` leaves it in place.
`bootstrap --knowledge-format packed-v4-fine-deflate` starts a wiki with it.
`knowledge migrate` does not accept the fine profile in either direction,
because link records have to be regenerated, not copied.

Upgrade every reader and writer before adopting it. A release without the
fine profile stops at the knowledge root with `unsupported-schema-version` and
reads nothing. Tools that consume link offsets must check the location's
`llm-wiki/location-basis` extension: without it the offsets count from the
start of the page, with `line` from the start of the link's line. Task
receipts and storage reports keep naming the family `packed-v4`.

## Adopt packed storage

Upgrade every reader and writer to support the selected schema before adoption:
`llm-wiki-knowledge/v3` for v3 packs or `llm-wiki-knowledge/v4` for v4 packs.
Migration accepts either an existing v1 wiki or an adopted v2 wiki:

```sh
llm-wiki knowledge migrate --wiki-dir docs/llm_wiki --to packed-v3 --dry-run
llm-wiki knowledge migrate --wiki-dir docs/llm_wiki --to packed-v3
```

Use `--to packed-v3-deflate` to select compressed members explicitly. On projects
without Git, supply a recovery directory outside the wiki. You can return to
indexed JSON through `--to sharded-v2`; recovery and v1 export also remain
available. Migration preserves a verified recovery snapshot and does not remove
old generated files. Preview and apply `prune-storage` after a successful
migration to remove obsolete objects and packs.

Generation can adopt either packed profile directly:

```sh
llm-wiki bootstrap --src-dir . --wiki-dir docs/llm_wiki --knowledge-format packed-v3
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki --knowledge-format packed-v3-deflate
```

Subsequent owning writes preserve the chosen profile. A missing or invalid packed
root requires recovery or an explicitly selected rebuild format.

For finer routing, upgrade all readers and writers to support
`llm-wiki-knowledge/v4`, then adopt it explicitly:

```sh
llm-wiki knowledge migrate --wiki-dir docs/llm_wiki --to packed-v4-deflate --dry-run
llm-wiki knowledge migrate --wiki-dir docs/llm_wiki --to packed-v4-deflate
```

The same values are accepted by `bootstrap --knowledge-format` and
`sync --knowledge-format`. V3 remains available with its original layout.

## Keep manifest reads small

Manifest v6 stores artifact commitments and small generation policy in
`.llm-wiki-manifest.json`. Large source, evidence and page-mapping fields live in
bounded catalogs under `.llm-wiki-manifest/objects/`. The commit root and every
catalog have a 64 KiB ceiling. Large policy values also use committed catalogs;
reading them still counts against the request's byte budget.

Catalogs end at boundaries chosen from their own content, so adding or removing
a few sources leaves the other catalogs byte-identical and a sync writes only
the ones that hold a real change.

Upgrade every reader and writer to support manifest v6, then adopt it explicitly:

```sh
llm-wiki knowledge migrate --wiki-dir docs/llm_wiki --to indexed-v6 --dry-run
llm-wiki knowledge migrate --wiki-dir docs/llm_wiki --to indexed-v6
```

This setting is independent of the knowledge pack profile. Full readers recover
all manifest entries; selected queries read the commit header and policy.
Generation, governance and review writes preserve adoption and publish the
manifest last. Commit its referenced catalogs alongside the other artifacts.
Older manifest writers reject version 6. A conflicted v6 root requires restoring
one complete committed root before sync can rebuild it. After a merge,
`llm-wiki team resolve-conflicts --write` does that.

Unchanged packed members and compatible compressed bytes can be reused during
generation. Global logical hashing and complete validation still run where
required. Compression profile changes explicitly invalidate compressed reuse.

## Review logical changes

Inspect records independently of their physical storage format:

```sh
llm-wiki knowledge inspect-storage --wiki-dir docs/llm_wiki --limit 100
llm-wiki knowledge diff-storage --wiki-dir docs/llm_wiki \
  --against-wiki ../before/docs/llm_wiki --limit 100
```

The comparison takes another complete wiki snapshot, such as one in a separate
Git worktree. Both commands validate the committed inputs and emit JSON with
logical record identities, hashes and available values. `--max-bytes` bounds the
output; omitted records or values are counted explicitly. A storage-only
migration produces no logical differences.

Continue a bounded review with the returned `next_cursor`:

```sh
llm-wiki knowledge diff-storage --wiki-dir docs/llm_wiki \
  --against-wiki ../before/docs/llm_wiki --limit 100 --cursor "$NEXT_CURSOR"
```

Keep both snapshots unchanged and use the same roots, operation and selectors.
Changed snapshot commitments or scope reject continuation; restart the review.
The cursor is a consistency check, not an authorization credential. The ordering
uses canonical logical keys, including distinct occurrences of duplicate
relationships. `record_index` is an ordinal within that exact review.

Each page reports the global `total`, its starting `offset`, records not in that
page as `omitted`, and records after it as `remaining`. `next_cursor: null` and
`enumeration_complete: true` end enumeration. They do not establish complete
value review. `values_omitted` counts returned rows lacking full values;
`complete` retains its single-response meaning: all records and values are in
that response. A later page therefore does not approve earlier pages or values.

For any omitted value, read the exact canonical row using its `record_index` and
the page's `review_id`, then continue at each returned `next_offset`:

```sh
llm-wiki knowledge diff-storage --wiki-dir docs/llm_wiki \
  --against-wiki ../before/docs/llm_wiki --review-id "$REVIEW_ID" \
  --record-index 0 --record-offset 0 --max-bytes 4096
```

Decode each `data_base64` chunk and concatenate the bytes in offset order. Check
their total against `bytes` and their SHA-256 against `hash` before parsing the
canonical JSON row. Byte boundaries can split UTF-8 characters. This route also
recovers an identity too large for a page: its summary reports `key_omitted`
and retains the ordinal and complete-row hash/size instead of truncating a key.
Do not count such a summary as reviewed content.

The item/byte bounds are unchanged; the byte bound includes compact UTF-8 JSON
and its CLI newline. Chunk reads return one record's bytes per call and require
the original snapshot binding. Every page and chunk repeats validation and
logical materialization for its declared scope. Small output is not a streaming
scan, a latency guarantee or live-source freshness. The commands are read-only;
they do not repair, migrate or approve a snapshot.

For a bounded selected read, supply a selector explicitly:

```sh
llm-wiki knowledge inspect-storage --wiki-dir docs/llm_wiki \
  --selector page:modules/app.md --limit 10
```

This mode reports `selected-records-and-policy`; unread records and companion
authority remain unverified. Without a selector, inspection validates the full
snapshot even when `--limit` is small.
Continuation and exact-record reads retain this same selected validation scope
when the same selectors are supplied. Selected inspection does not enable scoped
comparison or certify unread authority.

## Adopt sharded storage

Use a provider that supports `llm-wiki-knowledge/v2` for every application that
reads or writes the wiki. Older writers must be upgraded before adoption.

Preview an existing wiki:

```sh
llm-wiki knowledge migrate --wiki-dir docs/llm_wiki --to sharded-v2 --dry-run
```

Apply the migration:

```sh
llm-wiki knowledge migrate --wiki-dir docs/llm_wiki --to sharded-v2
```

In a Git repository, the recovery copy defaults to Git's metadata directory.
For a project without Git, provide an empty recovery directory outside the wiki:

```sh
llm-wiki knowledge migrate --wiki-dir wiki --to sharded-v2 --recovery-dir ../wiki-recovery
```

The command validates the original snapshot, preserves its recovery bytes and
compares the reconstructed knowledge before committing the new format. Repeating
an unchanged migration makes no artifact changes. A read never migrates a wiki.

You can also select the format during generation:

```sh
llm-wiki bootstrap --src-dir . --wiki-dir docs/llm_wiki --knowledge-format sharded-v2
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki --knowledge-format sharded-v2
```

Subsequent sync, governance and review updates preserve the adopted format when
the option is omitted.

## Inspect size and integrity

```sh
llm-wiki knowledge storage-check --wiki-dir docs/llm_wiki
llm-wiki knowledge storage-check --wiki-dir docs/llm_wiki --full
```

For a readable retention summary, run `llm-wiki doctor --storage --wiki-dir docs/llm_wiki`.
It shows whether namespace and size inspection completed, the known reachability
counts and the next cleanup action when available. `--format json` returns the
full storage report. An incomplete audit exits with a failure status.

Quick reporting inspects sizes and identifies pointer-only LFS files. It does
not claim that the complete snapshot is valid. `--full` validates all referenced
objects, native records, routing and current Markdown; it also identifies
unreferenced objects. Both commands return JSON and use a nonzero exit status for
failed checks.

Before capturing a release or another complete repository archive, run the size
report and, when available, `storage-check --full`. Its `retention` fields
separate namespace/size inspection from audited active references and
unreferenced candidates. A quick report leaves reachability unknown. Candidates
are not validated for deletion by this report; unrecognized namespace entries
remain separately listed as `unknown_entries`.

A `storage-limit` failure retains the observed size prefix, the unchanged budget
and explicit incomplete inspection. It returns a `next_action` for the maintained
`prune-storage` preview, while keeping the check failed. Preview independently
validates the current generation and candidate bytes; it can also fail or exhaust
its own budget. Review and save its plan, then explicitly apply approved
candidates with verified recovery copies outside the wiki. Repeat the full audit
before capture. Reads never prune files or increase limits, and small physical
archives do not remove oversized objects from Git history.

### How large a wiki can get

`sync` and `git-check` stop when a wiki reaches a limit. `storage-check --full`
shows in `capacity` how much of each limit it uses:

| `quantity` | What counts | Limit |
|---|---|---:|
| `decoded-bytes` | The knowledge store without its compression | 1 GiB |
| `expanded-bytes` | The records in it, with a copy of each shared value wherever it is used | 1 GiB |
| `checked-bytes` | What one `sync` reads, which is each file twice. `git-check` reads a little more | 1 GiB |
| `files` | The files of the wiki. This limit only applies if Git does not ignore the wiki | 100,000 |

So a wiki has to stay well below 1 GiB. For example, one of 128 MiB for 1,850
source files uses a third of the first limit. It can grow to about 400 MiB. The
format `v1` has no store, so the first two lines are missing there.

If 80 % of a limit are used, `storage-check --full` warns, and so does each `sync`
that changes the wiki. The warning names the limit that comes first. To make room,
leave out sources that need no pages, with a
[source selection](wiki-guide.md#source-selection). Objects of earlier versions do
not count here, so `prune-storage` does not help.

`storage-check --stream` audits every referenced storage object, native record
shape, logical commitment, reference and routing membership using private spill
files. It reports `complete-storage-and-routing`. Surface/Markdown/governance
authority and complete native projection parity require `--full`.

The streaming mode limits each expanded record to 1 MiB, each alias group to
8 MiB, each spill index to 16 MiB of charged key metadata, and each spill file to
2 GiB of writes. Merge batches use 1 MiB and at most 32 input handles. Decoder
caches are bounded separately; process memory also includes decoded JSON and
the bounded physical routing tables. Exceeding a limit produces an explicit
failure. Private files are removed when the operation ends or is cancelled.

### See and reclaim the tool's disk use

```sh
llm-wiki knowledge storage-usage --wiki-dir docs/llm_wiki
llm-wiki knowledge storage-usage --wiki-dir docs/llm_wiki --reclaim caches --reclaim storage-recovery
llm-wiki knowledge storage-usage --wiki-dir docs/llm_wiki --reclaim caches --reclaim storage-recovery --apply
```

The report lists every location the tool owns for this wiki, with bytes and
file counts by class:

| Class | What it holds | Reclaim |
|---|---|---|
| `wiki-store` | Knowledge and manifest objects in the wiki | Use `prune-storage`; it checks references first |
| `maintenance-recovery` | Recovery copies of adopted wiki writes | Retired by the next writing sync |
| `storage-recovery` | Copies of objects removed by cleanup or migration | `--reclaim storage-recovery` |
| `upgrade-recovery` | Copies written by bootstrap and upgrade in the system temporary directory | `--reclaim upgrade-recovery` |
| `caches` | Extraction and analysis caches | `--reclaim caches` |
| `helpers` | Prepared language helpers | `--reclaim helpers`; prepare them again afterwards |

It covers the wiki, this checkout's Git directory, the shared Git directory of
a linked worktree, `LLM_WIKI_CACHE_DIR` when set, and this wiki's entries in
the system temporary directory. Without `--apply` nothing is deleted and
`reclaim.candidates` shows what would be. Recovery classes keep entries newer
than `--older-than-days` (default 7). Symbolic links are never followed.

Storage cleanup keeps its own footprint small. When Git's `HEAD` holds every
object it removes, no second copy is written and the result reports
`recovery_source: git-head`. A writing sync on an adopted wiki retires the
recovery copies of wiki directories that no longer exist, such as removed
worktrees, after seven days.

To include the size policy in an existing report, use `ci-check --storage-check`.
Optional `--storage-git-base` and `--storage-git-head` add the explicit Git range
check to that same report. Neither command installs hooks or changes Git state.

The sharded root is limited to 256 KiB, with an 8 MiB ceiling per object. Objects
normally use smaller targets to keep selected reads bounded. An oversized record
is reported explicitly; its evidence is never silently truncated. Companion
surface/manifest files remain subject to size checks and caller read budgets.

## Check the commits you intend to push

Specify both ends of the outgoing range; no upstream or default branch is inferred:

```sh
llm-wiki knowledge storage-check --wiki-dir docs/llm_wiki \
  --git-base origin/main --git-head HEAD
```

The range check examines Git blob sizes, including intermediate versions deleted
from the latest tree. It warns above 50 MiB and fails at 95 MiB, leaving room below
GitHub's 100 MiB limit. It reports object IDs and sizes, performs no fetch or push,
and rejects incomplete or partial-clone object databases. These limits apply to
uncompressed Git objects. [GitHub's file-size guidance](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

Splitting the current file does not remove an oversized blob from outgoing
history. Preserve a recovery reference, identify the commits containing it, and
correct the unpushed commits or migrate those blobs to LFS. The appropriate
amend/rebase/filter operation depends on the branch history. This tool never
rewrites history or installs a Git hook. [GitHub's LFS migration guidance](https://docs.github.com/en/repositories/working-with-files/managing-large-files/moving-a-file-in-your-repository-to-git-large-file-storage).

Git LFS is an optional alternative for an existing large file. Collaborators and
automation must hydrate its content before native readers can use it. LFS does
not reduce local parsing work, and changed versions consume storage as complete
files. [GitHub's LFS accounting](https://docs.github.com/en/billing/concepts/product-billing/git-lfs).

## Recover, export or clean up

Restore the verified snapshot of an interrupted migration:

```sh
llm-wiki knowledge recover-storage --wiki-dir wiki --recovery-dir ../wiki-recovery --dry-run
llm-wiki knowledge recover-storage --wiki-dir wiki --recovery-dir ../wiki-recovery
```

Recovery refuses to overwrite an unrelated newer root or changed authored
content. It restores exact previous artifacts; an old oversized file still needs
push-history remediation.

Export a complete v1 file for an older consumer without changing the active wiki:

```sh
llm-wiki knowledge export-storage --wiki-dir wiki --to v1 --output ../knowledge-v1.json
```

Exports exceeding the 95 MiB policy fail without writing a partial file.

Preview and explicitly remove recognized, unreferenced objects:

```sh
llm-wiki knowledge prune-storage --wiki-dir wiki
llm-wiki knowledge prune-storage --wiki-dir wiki --apply
```

Cleanup requires a valid current generation. It preserves referenced objects,
unrecognized files and busy files. Review and commit the resulting changes using
your normal Git workflow.

To prune automatically after a successful sync, enable the writer option:

```sh
llm-wiki sync --src-dir . --wiki-dir wiki --prune-storage --storage-recovery-dir ../wiki-recovery
```

The writer validates the completed generation, creates a generation-bound plan,
applies it with verified recovery copies and audits the resulting storage. A dry
run reports the cleanup policy. The command fails when
cleanup is incomplete, its inspection budget is exhausted or unknown objects
need attention. Its output identifies any recovery manifest. The optional
recovery directory stays outside the wiki. The default uses Git metadata when
available.

Require a fully referenced generation in read-only automation:

```sh
llm-wiki knowledge storage-check --wiki-dir wiki --full --require-referenced
```

This audits the complete snapshot and fails on unreferenced or unrecognized
objects. The wiki-integrity action exposes the same check through
`require-referenced-storage: 'true'`. Keep recovery copies outside the tracked
wiki so only the current generation and its referenced files are committed.

To apply exactly the reviewed candidates, save a bounded plan outside the wiki:

```sh
llm-wiki knowledge prune-storage --wiki-dir wiki --save-plan cleanup.json
llm-wiki knowledge prune-storage --wiki-dir wiki --plan cleanup.json --apply --recovery-dir ../wiki-recovery
```

Plans bind the current generation, wiki location and candidate bytes. Apply
rechecks reachability and preimages; changed candidates or a moved wiki require a
new plan. `--max-bytes` bounds orphan bytes inspected and reports retained work
when the budget is exhausted. Applying a saved plan inspects its named candidates.

After applying a batch, preview again and save the next plan under a new
filename. Each plan binds the current generation. Retain the recovery manifest
from each batch. When a preview returns no candidates, inspect
`budget_exhausted` and `next_action`. An exhausted budget leaves eligibility
unknown for the remaining files. A complete preview with zero candidates ends
cleanup. Repeat `storage-check --full` to see the resulting inventory.

Cleanup verifies recovery copies before deleting anything. `--recovery-dir`
selects their location outside the wiki. Otherwise recovery uses Git metadata,
or a sibling `.llm-wiki-storage-recovery` directory for a non-Git wiki. Identical
preimages share recovery objects; recovery records and unknown files are retained.
The result identifies the recovery manifest. Preview or restore its absent files:

```sh
llm-wiki knowledge restore-pruned --wiki-dir wiki --recovery-manifest PATH
llm-wiki knowledge restore-pruned --wiki-dir wiki --recovery-manifest PATH --apply
```

This restores owned preimages without changing the active root, authored content
or differing existing files. Preview and apply require the root and manifest to
match the generation recorded at cleanup. A changed generation is rejected and
the recovery backup is preserved. These checks do not require every current
storage object to be present. Recovery bytes, obsolete generation bytes and Git
history are separate storage costs; cleanup does not compact Git history.

## Request scoped task context

Use `llm-wiki-task-request/v2` to opt into selected native storage reads. The
Python API, `task-context` CLI and task/session MCP tools accept this version.
Existing task v1 requests retain their full-validation behavior.

```json
{
  "schema_version": "llm-wiki-task-request/v2",
  "requirements": [
    {"id": "contract", "facet": "source-contract", "selector": "app.py:limit"}
  ],
  "options": {"knowledge_mode": "off"}
}
```

For selected native concepts or semantic sections, use an adopted v2, v3 or v4 wiki and
`knowledge_mode: "auto"` or `"required"`. `read_scope: "snapshot"` skips live
source extraction. Required mode requires the selected native inputs; it does
not establish source freshness or semantic correctness.

A task v2 result reports its validated storage scope, consumed inputs, actual
storage bytes including final rechecks, and unverified records. It carries no
legacy packet claiming whole-artifact validity. Missing input, corruption or a
read limit cannot turn into a complete graph or a satisfied requirement.

Sessions revalidate consumed objects and source inputs before reuse. Delta v2
binds the exact v2 base and result; v1 and v2 deltas cannot be interchanged.

Packed-v3 reads use the `llm-wiki-task-storage/v2` receipt by default. Packed-v4
reads and requests with explicit `storage_options` use `llm-wiki-task-storage/v3`.
Both packed receipt versions record consumed file ranges and report
`archive_validation_scope: selected-members`.
Unconsumed members and archive metadata remain unverified until a full audit.
Sessions recheck the consumed ranges and pack identities before reuse. Actual
routing, range and final recheck bytes count against the caller's read budget;
compressed members also have bounded expansion. Broad requests can still exceed
that budget, including when surface, manifest or governance companions grow.

### Select only needed collections and compact the proof

Task v2 can explicitly request the version-3 storage receipt:

```json
{
  "schema_version": "llm-wiki-task-request/v2",
  "options": {"read_scope": "snapshot", "knowledge_mode": "required"},
  "storage_options": {
    "selection": "required-facets-v1",
    "receipt": "compact-v1"
  },
  "requirements": [
    {"id": "concept", "facet": "concept", "selector": "modules/app.md"}
  ]
}
```

`required-facets-v1` selects concepts and adds edges or sections when the requested
facets need them. Its scope is `selected-committed-collections`; other collections
remain explicitly unverified. `all-collections-v1` retains the broader selection.
`compact-v1` uses a file table and compact range rows while retaining every hash,
coordinate, size and work count. `expanded-v1` keeps named fields. V4 storage uses
the version-3 receipt even without these options so metadata-page ranges are
distinguished from archive members.

Compact digests use canonical base64url encodings of the same SHA-256 bytes.
Repeated whole-file commitments can refer to their file-table entry; expansion
restores their full `sha256:` form.

`api.validate_task_context` validates either representation against its request.
`api.expand_task_storage_receipt(result["storage"])` reconstructs a compact proof
for inspection; expansion alone does not establish authenticity or freshness.
The Python, CLI and MCP task/session interfaces use the same canonical result.
Receipt layout and selection affect request/result and delta bindings. Output
accounting measures emitted UTF-8 text; disk compression is a separate measure.

Guarded reads reuse at most 128 handles per phase and reopen names for final
validation. Explicit storage options enable exact-adjacency range batching for
rechecks, with no speculative extra bytes. Every consumed byte remains charged.
Sessions may share immutable input bytes within one workspace, while each entry
retains and revalidates its own dependencies. Mutable provider installations
continue to require complete producer validation.

# Command reference

[Back to README](../README.md) · [Wiki guide](wiki-guide.md) · [Automation](automation.md)

Use `llm-wiki <command> --help` for the complete option list. The sections below
explain command behavior, output contracts, and recovery procedures.

Follow the [runnable examples](../examples/README.md) for a complete Python
documentation cycle, production FastAPI contracts, Go HTTP analysis, or a custom
task detector with Mermaid styling.

| Task | Commands |
|---|---|
| Set up a wiki | [init](#init), [prepare-extractors](#prepare-extractors), [bootstrap](#bootstrap) |
| Maintain and diagnose | [sync](#sync), [lint / ci-check](#lint-and-ci-check), [doctor](#doctor), [queue](#queue), [maintenance](#maintenance) |
| Read and analyze | [extract](#extract), [context](#context), [task-context](#task-context), [source integration](#codebase-source-integration), [search](#search), [review](#review), [api-diff](#api-diff) |
| Work with agents | [generate-prompt](#generate-prompt), [MCP](#mcp), [skills](#skills), [manual triggers](automation.md#manual-agent-triggers) |
| Author and export docs | [docs](#docs), [site](#site), [Obsidian](#obsidian) |
| Extend and collaborate | [install / plugins](#install-and-plugins), [team](#team), [knowledge](#knowledge) |
| Manage an installation | [upgrade](#upgrade), [migrate](#migrate), [metrics](#metrics), [status / release / bump / uninstall](#status-release-bump-and-uninstall) |

## Automatic helper preparation

Ordinary source analysis prepares a missing or stale bundled extractor helper
when the selected files need it, then continues the original command. This
applies to extraction, bootstrap, sync and source-backed context. JavaScript and
TypeScript share one helper; Python needs none. Excluded files, unselected
languages and snapshot-only queries do not trigger setup.

```bash
llm-wiki extract --deep --paths src/main.ts
llm-wiki bootstrap --src-dir . --wiki-dir docs/llm_wiki
llm-wiki sync --helper-preparation never
llm-wiki extract --deep --read-only --paths src/main.ts
```

`--helper-preparation auto` is the ordinary default. It prepares only the
library's bundled helper and may download locked dependencies or compile that
helper in a managed cache. It does not install or upgrade Node.js, npm, Go,
Cargo or GHC, change project dependencies, or modify source/wiki files for
setup. The requested command retains its own normal workspace behavior.
Progress and setup failures go to stderr, keeping JSON results on stdout clean.

Use `--helper-preparation never` to reuse existing validated helpers without
building, downloading or creating helper caches. This also provides an offline
route after prewarming. Explicit `--read-only`, `sync --check`, preview/dry-run modes,
`prepare-extractors --plan` and `doctor --capabilities` never prepare helpers.
An explicit request for `auto` conflicts with these strict modes; a request for
`never` conflicts with an explicit setup command such as `prepare-extractors`
or `init --prepare-extractors`.

Normal automatic setup uses a dedicated user cache shared across projects:
`~/Library/Caches/agent-wiki/llm-wiki-extractors` on macOS,
`${XDG_CACHE_HOME:-~/.cache}/agent-wiki/llm-wiki-extractors` on Linux, and
`%LOCALAPPDATA%/agent-wiki/llm-wiki-extractors` on Windows. Existing valid
project helpers may be reused. An explicit helper cache argument or
`LLM_WIKI_CACHE_DIR` remains authoritative; inventory and wiki state stay
project-scoped. Projects without Git can use automatic preparation too.

Current helpers are reused without their compiler or package manager;
TypeScript/JavaScript still needs Node.js to execute its helper. If preparation
cannot finish, the error identifies the actual missing tool, download, timeout
or cache problem. Fix that cause and retry the original command. There is no
fallback to an empty successful inventory.

## Recover captured evidence

Keep the failure's source, cause and qualifications. Use the same source/wiki
roots, selection, helper cache and generation options through diagnosis and
repair. For example, with source `src`, wiki `wiki`, selection
`config/sources.json` and an existing helper cache `.cache/helpers`, save a
permitted request file `evidence.json` containing:

```json
{"operation":"explain","source":"orders.py","limit":5}
```

```bash
llm-wiki query --request evidence.json --src-dir src --wiki-dir wiki --source-selection config/sources.json --helper-cache-dir .cache/helpers
llm-wiki extract --src-dir src --paths orders.py --deep --read-only --source-selection config/sources.json --helper-cache-dir .cache/helpers
llm-wiki sync --dry-run --jobs 1 --src-dir src --wiki-dir wiki --source-selection config/sources.json --helper-cache-dir .cache/helpers
```

Replace these example bindings with the original command's actual values.
Request `source` and extract `--paths` are canonical POSIX paths relative to
`--src-dir`; filesystem and cache arguments use native paths. Explanation is
snapshot-only by default; choose an exact locator from ambiguous results.
`live:true` plus `allow_full_inventory:true` authorizes full current analysis.
The [explanation route](#context) separates captured/current source and producer
bases, helper identity and active runtime. The explicit read-only extraction
above prints JSON, installs no dependencies and cannot repair a stored manifest.

For a missing/stale helper in strict read-only mode, use its exact
[preparation remedy](#prepare-extractors) with setup authority, then retry the
original read once with the same selection and cache. Ordinary analysis performs
this preparation automatically when permitted. Preparation takes `--cache-dir`, reads take `--helper-cache-dir`.
Do not combine explicit `--language` preparation with `--source-selection`.
A current helper with a runtime mismatch needs the reported runtime selected on
PATH; preparation does not change PATH. No hand-linked dependencies or internal
helper-script invocation is required.

Fix fresh normalization rejection before repair; invalid evidence stays blocking.
If raw output is valid but captured evidence is unavailable, the authorized
[owning sync](#sync) must commit the repair. Review the complete preview, including
removals. Broad changes require explicit authority for the same invocation with
`--force` replacing `--dry-run`; never force automatically. Review again after
any input change. The bounded `--repair-evidence` writer retains its own adoption,
stable-producer and scope conditions and still performs full analysis.
Missing/corrupt authority needs its recovery route, not generated JSON edits or
reinitialization. Review semantic prose, re-anchor edits through owning sync,
then run strict lint and CI with the same bindings. Keep current defaults and
strict gates. Storage upgrade and diagnostic reads alone do not establish repair.

## Resource-aware execution

In an interactive IDE or whenever host capacity is unknown, run one heavy gate
at a time. Heavy gates include `context`, full validation, coverage, builds, browser
suites, `sync`, `lint`, and `ci-check`. The supervising agent owns that
schedule; subagents may inspect bounded files and diffs, but should not launch
heavy gates unless explicitly assigned.

Use `--jobs 1` for interactive source scans. `--jobs auto` remains an uncapped
opt-in for an isolated terminal or a controlled CI runner with reserved
capacity; do not combine it with nested heavy-gate fan-out. If ENOSPC, inotify,
file-descriptor, severe swapping, or editor-responsiveness failures occur, stop
launching work and do not retry the same burst. Recover capacity first, then
attempt at most one manual retry with `--jobs 1`; unfinished gates remain
inconclusive. Watcher-limit symptoms are host/IDE resource evidence, not proof
that `llm-wiki` leaked a watcher.

Before extraction, `sync`, `lint`, `ci-check`, and `context` write one flushed
plan line to stderr without contaminating stdout, for example:

```text
Extractor plan: requested=auto resolved=20 eligible_parallel=2 effective_workers=2 parallel=python,typescript sequential=- cache_elided=-
```

## `init`

Scaffold the wiki structure and agent constraint file.

```bash
llm-wiki init --agent claude
llm-wiki init --agent claude --prepare-extractors
llm-wiki init --prepare-extractors --helper-cache-dir .cache/llm-wiki-helpers
llm-wiki init --agent copilot --wiki-dir .wiki
llm-wiki init --agent cursor --no-quality-hints
llm-wiki init --agent generic --issue-reporting
```

Supported agents are `claude`, `aider`, `opencode`, `copilot`, `cursor`, and
`generic`. `--issue-reporting` includes instructions that ask agents to record
`llm-wiki` tool failures under the local `llm-wiki-issues/` directory. The
instructions are off by default; use `--no-issue-reporting` to explicitly omit
them when refreshing an existing initialization. On a refresh, omitting
`--agent` reuses the stored agent; a project with no stored selection defaults
to `generic`.

Add `--prepare-extractors` to automatically prepare missing or stale extractor
helpers before creating or refreshing the wiki scaffold. Setup detects helper
languages from the selected source files, honoring `--source-selection` and
the stored selection on subsequent runs. Current helpers are reused without
requiring their build tools. Preparation may download dependencies or compile
bundled helpers; the relevant Node.js/npm, Go, Cargo, or GHC toolchain must be
available when a helper needs preparation. TypeScript/JavaScript analysis still
requires Node.js to run its prepared helper.

If preparation fails, setup exits unsuccessfully before changing the scaffold
or agent configuration. Fix the reported problem and rerun the same command;
helpers that were successfully prepared are reused. This flag is optional
prewarming: ordinary later analysis handles missing or stale helpers itself.
Explicit read-only commands continue to reuse existing helpers only.

`--helper-cache-dir PATH` requires `--prepare-extractors` and selects the same
cache base as `prepare-extractors --cache-dir PATH`. Otherwise setup uses
`LLM_WIKI_CACHE_DIR` or the repository's `.git/llm-wiki-extractors/`. Projects
without Git need an explicit cache location only when selected languages need
helpers. A custom cache location is not saved in the agent configuration:
pass it to later commands with `--helper-cache-dir PATH`, or set
`LLM_WIKI_CACHE_DIR` consistently for setup and analysis.

## `bootstrap`

Generate the initial full wiki for an existing project.

```bash
llm-wiki bootstrap --src-dir . --wiki-dir docs/llm_wiki
llm-wiki bootstrap --depth shallow
llm-wiki bootstrap --skip-workflows
llm-wiki bootstrap --skip-flows
llm-wiki bootstrap --skip-data-flow
llm-wiki bootstrap --skip-dependencies
llm-wiki bootstrap --api-contracts
llm-wiki bootstrap --api-contracts --openapi-file openapi.yaml
llm-wiki bootstrap --include-tests go
llm-wiki bootstrap --helper-cache-dir .cache/llm-wiki-helpers
llm-wiki bootstrap --format json --source-adapter
```

`bootstrap` is first-use only. It accepts a nonexistent or empty target and the
exact untouched scaffold created by `llm-wiki init`. If the target already
contains a manifest, legacy or partial pages, custom prose, governance, or
verification state unrelated to an interrupted bootstrap, it stops before
source extraction or target writes. Use `sync --jobs 1` for a maintained wiki
and `migrate --dry-run` before migrating an
older or partial layout. The retained `--overwrite` compatibility option always
fails; neither that option nor a request phrased as “re-bootstrap” authorizes
replacement.

Bootstrap acquires both writer locks before changing wiki content. If a lock
cannot be opened, fix its access permissions and retry the same command. If
bootstrap is interrupted later, retrying uses its local recovery journal to
restore only unchanged output from that operation, then captures fresh source
evidence. Edited pages or unrelated files stop recovery before restoration.
Preserve the entire incomplete wiki outside the configured wiki path before
starting over when those edits need to be kept. Keep the recovery journal until
setup succeeds; it is stored under `.git/bootstrap-recovery` when a `.git`
directory is available, otherwise under `llm-wiki/bootstrap-recovery` in the
system temporary directory. Recovery state stays outside a non-Git source tree.

An older failed bootstrap without a journal cannot be identified safely from
its generated pages alone. For a confirmed new setup containing only that
failed output, preserve the incomplete directory elsewhere and bootstrap a
fresh target. `sync` retains unknown provenance when seeding existing pages;
`--no-cache` and `--rebuild-knowledge` do not recover the missing evidence.
An established adopted wiki with missing authority still requires its complete
committed recovery snapshot.

With built-in extractors and complete source evidence, full bootstrap records
validated knowledge and matching reuse metadata with the generated pages. The
first `sync` preserves those artifacts when the source, wiki content, and
generation settings are unchanged. This also holds with
`sync --no-cache` and `sync --rebuild-knowledge`. Optional flow, dependency, and
API-contract pages retain the scope selected during bootstrap.

`bootstrap` writes entity, module, workflow, flow, infrastructure, index, log,
dependency architecture, and manifest files. User-flow pages under `flows/` are
generated from detected entry points with a call sequence, generated static
`## Data flow` section, boundary-effects table, and editable `## Behavior`; use
`--skip-flows` to omit them or `--skip-data-flow` to keep flow pages without the
generated data-flow section. Large generated call-sequence diagrams select up to
30 representative captured interactions and include an omitted-interaction note so Mermaid
output stays readable on large repositories.
Selection favors resolved internal continuations and distinct target coordinates,
with captured boundary examples. Repeated sites remain in the underlying trace;
the diagram reports display omissions separately from traversal limits and is
not runtime execution order.
Sequence participants distinguish same-named functions in different modules
and calls through different receivers. A delegated call such as
`service.check_wiki()` stays distinct from a `check_wiki` wrapper; genuine
self-calls retain their self-arrows.
Calls on returned objects use compact labels such as `ReportBuilder(…).build`
in both diagrams. Matching compact labels receive context or a number to keep
their targets distinct. Full captured calls remain in the evidence tables;
dashed arrows identify external or unresolved calls, including methods whose
receiver type is unknown.
Workflow pages require resolved body calls into at least three other project
modules. Their sequences follow captured source order, without claiming runtime
branching or evaluation order. Type annotations and docstrings do not create
call steps. When an upgraded detector no longer recognizes a generated
workflow, sync retires generated-only pages; it stops before removing a page
with authored `Behavior` so you can archive that content explicitly.
Dependency architecture pages are generated as `dependencies.md` and
`load-order.md`; use `--skip-dependencies` for projects that do not want those
pages or lint diagnostics. Generated `index.md` is a registry-backed landing
page with a surface overview table, per-surface counts, grouped user-flow
entries, optional dependency architecture links, and a direct log link.
`--api-contracts` adds the optional `api-contracts.md` production HTTP
inventory and generated API-contract sections on matching HTTP flow pages.
Passing `--openapi-file` implies `--api-contracts`; the supplied OpenAPI 3.0 or
3.1 JSON/YAML document is authoritative for wire fields, while syntax-only
source analysis contributes handler, module, entity, and flow links. The target
application is never imported or executed.
Dynamic route expressions remain visible as unknown API-contract evidence.
Only concrete routes are attached to flow metadata, so unresolved paths do not
prevent bootstrap or sync and are never replaced with invented URLs. Supply an
OpenAPI export when authoritative concrete paths are needed.
`--depth full` is the default and includes
docstrings, imports, attributes, method signatures, generated relationship
sections, bounded per-module dependency mini-map summaries, and diagram data
where extractors provide it. Haskell module pages render declared module names,
qualified imports, aliases, signatures, values, and type declarations using the
same generated module/entity surfaces as other languages. Haskell declaration
entity relationship summaries show the declaration kind rather than methods and
attributes columns. Generated Mermaid diagrams and generated structure are
refreshed by the CLI; edit the semantic sections instead. Use
`--source-adapter` when callers need bootstrap to write only under `--wiki-dir`;
this skips agent constraint-file updates outside the generated wiki directory.
Use `--format json` to emit a machine-readable summary with created, updated,
and skipped files plus source counts and the manifest path.
Bootstrap failure diagnostics go to stderr in both text and JSON modes.
Rejected first-use or overwrite requests exit with code 2 before changing files;
source extraction failures exit with code 1.
Go `_test.go` files are excluded by default; pass `--include-tests go` when
behavior-spec or integration-test modules should be documented.
Executable Go `main` functions are retained in both shallow and full extraction.
Full extraction also retains private functions and receiver methods for analysis;
their `exported` flag distinguishes them from public declarations. A Go process
entry requires a receiver-free `main` with no parameters or results in `package
main`; initialization functions do not become independent process entries.
Use `--helper-cache-dir PATH` when prepared Go/Rust/Haskell helpers live in a
separate cache from the source repository.

## `sync`

Incrementally regenerate only pages whose source files changed since the last
manifest.

```bash
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki
llm-wiki sync --jobs 1 --cache-stats --src-dir . --wiki-dir docs/llm_wiki
llm-wiki sync --cache-dir .cache/llm-wiki-inventory --helper-cache-dir .cache/llm-wiki-helpers
llm-wiki sync --include-tests go --src-dir . --wiki-dir docs/llm_wiki
llm-wiki sync --no-plugins --src-dir . --wiki-dir docs/llm_wiki
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki --dry-run
llm-wiki sync --initialize-surfaces flows,dependencies --flow-category http --exclude-tests --dry-run
llm-wiki sync --initialize-surfaces api-contracts --openapi-file openapi.yaml --dry-run
llm-wiki sync --src-dir /path/to/repo --wiki-dir docs/llm_wiki --allow-external-src
```

To check committed wiki content without writing, run the installed CLI from a
Git checkout. Install the CLI and engine outside that checkout. Prepare any
required extractor helpers separately in a trusted cache outside it.

The following check and range options are available from the source checkout
described in the [wiki guide](wiki-guide.md#working-from-source). They are not
available in the published 6.5.0 CLI. Use the checkout's
`.venv/bin/llm-wiki` in place of `llm-wiki` after installing the CLI and engine.

```bash
llm-wiki sync --check --src-dir . --wiki-dir docs/llm_wiki
llm-wiki sync --check --diff HEAD~1..HEAD --format json
llm-wiki sync --diff HEAD~1..HEAD --dry-run --no-plugins
```

`--check` alone inspects the full committed `HEAD` snapshot. With `--diff` it
compares exactly the two named commits and distinguishes new drift from
pre-existing debt. Both forms ignore staged and uncommitted changes. Paths
are relative to the repository root. The default report is Markdown. Use
`--format json` for a machine-readable `llm-wiki-drift/v1` report.

The report lists files that the wiki does not cover as an advisory gap, such as
files that cannot be parsed. With `--diff`, gaps that are older than the range
are advisory too. The
[drift workflow guide](automation.md#install-the-read-only-drift-workflow)
lists the changes that the check cannot decide about.

| Exit | Meaning |
|---|---|
| 0 | All required checks completed without unresolved required drift. Review items may remain. |
| 1 | The check found required structural drift or a policy violation. |
| 2 | Required evidence is incomplete or the request is invalid. Inspect the reported gaps even when the report also contains findings. |

`--diff` with `--dry-run` previews source changes only and exits 2. If the
repository has no wiki, run `bootstrap` separately and commit the result.
When the first wiki appears only in the head commit, check that commit on its
own or choose a range starting at an initialized commit. Without a baseline
at the start of the range, the check cannot identify when drift began.

Range writes are unsupported. To preview changes to working files, use
ordinary `sync --dry-run` without a range. Keep `ci-check` for independent
integrity checks. A local drift result grants no permission to publish a wiki.

If an older wiki has `index.md` but no manifest, `sync` seeds
`.llm-wiki-manifest.json` without modifying pages. If neither a manifest nor an
existing wiki is present, run `bootstrap` first. Sync uses the same safe
persistent inventory cache as lint when a git directory is available. Use
`--no-cache`, `--rebuild-cache`, `--cache-dir PATH`, and `--cache-stats` to
control or inspect inventory cache behavior. Use `--helper-cache-dir PATH` to
point TypeScript/JavaScript, Go, Rust, and Haskell extraction at prepared
helpers in a separate cache.
Python inventory caching also preserves per-source import and data-effect
observations. A changed file refreshes its observations; deletions remove them.
Cross-file class classification is recalculated after cached and fresh files
are combined.

A cache hit does not mean that all analysis was avoided. Read the fresh-file
counters and extractor phases as well as the hit count. In the source checkout,
ordinary extraction verifies cached files against hashes kept in a private
temporary directory. If those hashes are missing, it extracts the files again.
For Python implementation evidence, sync requires matching hashes from a
validated wiki snapshot. Use `--cache-stats` to distinguish helper builds and
reuse, file extraction and whole-snapshot reuse. A file must match both its
source content and the extraction settings.

After a successful sync records its generation inputs, an unchanged run can
reuse the validated knowledge snapshot without rebuilding the graph or
rewriting artifacts. Source/configuration, Markdown, assets, implementation,
and lifecycle changes invalidate reuse. Governed or plugin-driven generation
uses the full path. `--rebuild-knowledge` explicitly runs the full knowledge
builder; `--no-cache` controls source extraction independently.

Eligible ordinary syncs also retain `llm-wiki-sync-analysis.json` beside the
inventory cache. Its exact content is bound to the last complete knowledge
commit. When source bytes, selection, generation settings, schema, implementation,
and prepared helper identities match, a later Markdown edit can reuse static
inventory, page maps and source graph observations. The source-derived typed
graph is reused only when its inventory, producer, options and concept
coordinates still match. Markdown sections, links, assets and final commitments
are evaluated again; page ownership and required writes retain their ordinary
checks.

The command reports `Sync analysis reuse: hit` or `miss` with a reason, and
progress includes a `sync_analysis_reuse` phase. Missing, corrupted, oversized
or redirected cache files fall back to ordinary analysis. Source changes,
generated-section changes, unavailable helpers and incompatible inputs prevent
reuse. An eligible ordinary maintenance owner is part of the input binding;
cached observations never acknowledge review or replace current owner checks.
Governed and plugin-configured projects use ordinary analysis.
`--no-cache`, `--rebuild-cache` and `--rebuild-knowledge` disable this
shortcut. An established unchanged snapshot is preserved without adding cache
metadata solely to warm a cache. Standalone strict lint and CI still validate
their own invocation inputs.

Keep inventory caches in a trusted project-owned location. Restoring a
sync-analysis file alone cannot authorize reuse without the matching native
commitment. The integrity Action already restores exact prepared-helper caches
and saves newly prepared ones only after successful default-branch pushes.
Additional transport of application analysis data needs its own source-root,
producer/runtime, settings and trust boundaries. Assess archive size, transfer,
validation and required fresh work together; local warm timings do not establish
a hosted net saving.

`sync`, `lint`, `ci-check` and `maintenance status` accept `--progress auto|always|never` and
`--progress-format text|json`. Progress events are flushed to stderr. `auto`
shows phases in an interactive terminal and heartbeats for long phases in
automation; `always` shows every phase. JSON result output stays on stdout.
Heartbeats describe process activity, not verification results.
`--no-plugins` disables project-local extractor and generation plugins for
trusted automation that must not import repository Python extensions. The
interactive default is `--jobs 1`. Use `--jobs N` or `--jobs auto` to opt
into parallel extraction for built-in languages and plugin extractors whose
manifests set `"parallel_safe": true`; reserve `auto` for an isolated terminal
or controlled CI runner with known capacity.
Sync repairs
manifests with invalid source hashes without touching pages, and stops unusually
broad diffs unless `--force` is used.

The affected-source count names inputs whose wiki projections may change;
sync does not rewrite those source files. A generator-version transition can
refresh every managed source even when source bytes are unchanged. A storage
repack alone is separate from that generator refresh.
When a broad update is refused, the message separates source-change reasons
from additional generator-refresh inputs, identifies captured/current generator
versions when available, and shows a bounded path sample with omitted counts.
Reason counts can overlap; the total source-input count is deduplicated.
Use the supplied `--dry-run` command with the same source/wiki roots, source
selection and cache bindings to inspect the full page and artifact plan before
authorizing a broad write. The preview lists complete affected input paths and
their reasons, including paths omitted from the refusal sample.
An oversized, control-containing or non-UTF-8 command is not
printed; repeat the original invocation with `--dry-run` and omit `--force`.
The path sample bounds the diagnostic output, not extraction or preview work.

For a generator upgrade, review the complete dry-run page and artifact actions,
including removals, before explicitly repeating the same invocation with
`--force` in place of `--dry-run`. Keep the source/wiki roots, selection,
helper/cache bindings and generation options unchanged. This is an owning
refresh: it regenerates evidence with the current provider and commits matching
projections and provenance. Already matching managed pages keep their bytes and
are not rewritten. Changed generated content still appears as a page update;
it is not classified as a source metadata edit merely because sources match.

A preview is not a saved approval token. `--force` computes a new plan from
current inputs; repeat preview and review if source, helper, selection, provider
or wiki inputs change. It can authorize broad changes and stale generated
surface removal, including authored Behavior on those retired surfaces. It does
not waive ownership or integrity checks, adopt foreign state or recover missing
authority. After the refresh and semantic review, re-anchor any prose edits with
ordinary sync, then run strict lint and CI integrity validation using the same
roots and selection. A subsequent sync with unchanged inputs should be a no-op.
If publication is rejected, follow its explicit recovery diagnostic before
retrying; do not delete authority files or reinitialize an established wiki.

After deleting a source file, run `llm-wiki sync --dry-run` to see which
module pages can be removed. Apply the preview with `llm-wiki sync --force`.
Sync checks the former owner, compares the entire page with the recorded
generator output, and keeps pages that still have incoming wiki links.
Ordinary sync marks missing-source pages stale. A later forced sync can
remove eligible modules even when the source diff is empty. If another file has
the path of the deleted one by now, sync keeps the old module page. If you no
longer need it, delete it yourself, together with the pages of its former
classes.

If an older wiki reports missing generated-body evidence, start from a copy
of the matching pre-deletion source and wiki. Run
`llm-wiki sync --rebuild-knowledge` there to record the generator output, then replay the
source deletion and preview again.

Use `--retire-missing-source` when the original documentation for a deliberately
removed source file should remain accessible at its established module and
entity URLs. Start with the intact wiki that still records that source. Preview
the selection before applying it with an otherwise identical invocation.

```bash
llm-wiki sync --src-dir src --wiki-dir wiki --retire-missing-source reports/legacy.py --dry-run
llm-wiki sync --src-dir src --wiki-dir wiki --retire-missing-source reports/legacy.py
```

Repeat the option for each exact, repository-relative path under `--src-dir`.
When a removed file has both obsolete pages and declarations that continue
elsewhere, add one `--retire-missing-page=modules/example.md` or
`--retire-missing-page=entities/Example.md` for each exact historical page.
Every chosen page must belong to a named source and have no competing live
owner. Other pages follow the ordinary sync plan. Without page selectors,
a competing transfer must have a uniquely matched exact source fingerprint.
The command requires a complete source scan that confirms absence, an original
native source and producer binding, unique page ownership and an exact prior
Markdown commitment. Verified transfers to current declarations keep their
existing owners. The generated Historical source files list in the index links
to the retained pages. Their native `llm-wiki/historical-source-file` records
preserve historical proof separately from the structural evidence available
with the current producer. Authored page bodies and prior maintenance
acknowledgments retain their original attribution.

If a previous ordinary sync has already dropped the active source basis, use a
complete, verified wiki snapshot from before that change and preview the same
source transition again. Missing proof, a current source, a conflicting target,
or an intervening Markdown edit stops enrollment. Once enrolled, ordinary sync
retains the registry. If the exact source file returns with its original bytes
and declaration coordinates, ordinary sync restores current-source coverage.
Exact revival preserves the entire archived body, including custom sections.
Omit `--no-preserve-semantic` for that operation. A changed replacement at
the same path requires an explicit release and separate archival decision.

Use a release preview to return selected pages to ordinary lint and source
ownership policy. It validates the current native snapshot and exact Markdown,
proposes only a registry/index change, and prints a digest for that selection.
Set `RELEASE_DIGEST` to the complete value printed by that preview.

```bash
llm-wiki sync --src-dir src --wiki-dir wiki --release-historical-page entities/Example.md --dry-run
llm-wiki sync --src-dir src --wiki-dir wiki --release-historical-page entities/Example.md \
  --expected-historical-release "$RELEASE_DIGEST"
```

Release leaves the original pages and acknowledged maintenance history intact,
appends their original evidence and measured page hashes to the native release
ledger, and removes the selected historical list entries and exemptions.
Source changes remain pending until ordinary sync. Stale, orphan and missing
evidence findings can therefore be expected for released pages. Partial
release leaves other enrolled pages protected. A different selection or
changed native snapshot needs a new preview. If a protected file or index
was deleted or edited, restore its exact bytes from a verified earlier
commit or backup before releasing it. Release requires the complete canonical
wiki Markdown to match the native snapshot. Re-anchor unrelated Markdown
changes separately, or restore the prior complete snapshot. A released page
whose original source remains absent cannot be re-enrolled from that
already-released generation. Use the prior intact wiki where the source was
live, or wait for a genuine revival and subsequent removal.

Keep a verified pre-release copy of the native wiki, including the original
`index.md`, before applying. The native writer rechecks Markdown immediately
before replacing its manifest. A direct external edit can still occur between
that check and the replacement or after publication. Re-read the committed
native state and run strict lint and CI after release. An adopted release never
rewrites the maintenance adoption marker. A hard process or machine stop
between the index write and native manifest publication leaves a pending
change. Restore the complete verified pre-release native snapshot and original
index from Git or a backup (or use the matching adopted recovery catalogue),
verify it, then obtain a fresh preview before retrying. Preserve concurrent
authored edits separately before restoring a snapshot.

If a replacement needs a released page's URL, separately move the measured
old Markdown to a tracked history path outside the generated wiki. For example,
after releasing `wiki/entities/Example.md`, choose a destination in the
repository's history documentation, use `git mv`, and verify its byte digest
against the release event. Ordinary sync can then create a fresh source page.
For an ordinary generated-link repair, retaining the released file in place
lets the next sync perform the native repair. Legacy migration, optional
surface initialization and managed upgrade require the active registry to be
released first. Regular sync, a full `--rebuild-knowledge`, an otherwise
supported `--knowledge-format` conversion and scoped `--repair-evidence`
on eligible live source preserve the enrolled registry. Ordinary scoped
repair still requires its original prerequisites, including `--no-plugins`.
Bootstrap remains a first-use operation.

`ValidatedKnowledgeArtifacts.retired_locators` contains both retained
declarations from live files and explicitly enrolled pages from missing source
files. Each retains its own native evidence contract. A released page receives
ordinary checks. The URL remains protected only while the most recently
released original owner and its measured original page are still there. If
that exact source returns with its original bytes and canonical coordinate,
ordinary sync can revive its own page in place. Once a separate live owner
acquires the URL, subsequent syncs use that owner's native source and page
evidence. Its own documented file can disappear and return without inheriting
the earlier owner's authorship.

A release digest identifies a verified historical operation.
After native storage pruning, it remains a commitment to the predecessor.
Recovering the full earlier source, wiki or native artifact requires a retained
backup or Git revision. Cross-platform checkouts must preserve the original
Markdown bytes. For tracked UTF-8 files with canonical LF, a repository
`.gitattributes` policy such as `wiki/**/*.md text eol=lf` prevents platform
checkout conversion. Restore exact original bytes when a working copy differs.

Add `--prune-storage` to validate and clean unreferenced native storage after
successful sync. The writer uses a fresh generation-bound plan and verified
recovery copies. `--storage-recovery-dir` selects a directory outside the wiki.
Use `knowledge storage-check --full --require-referenced` for a read-only gate.
The [storage lifecycle guide](knowledge-storage.md) describes recovery and the
complete audit.

Add `--verify` to run the strict checks on the wiki the sync just wrote. The
run exits with status 1 when they report an issue; the written wiki stays in
place for inspection. The checks use the same roots, source selection, helper
cache and inventory cache as the sync and apply `--require-fresh`. `--verify`
does not combine with `--dry-run`.

For a narrowly authorized repair of captured invalid evidence, use
`--repair-evidence` with canonical POSIX source paths relative to `--src-dir`:

```bash
llm-wiki sync --src-dir src --wiki-dir wiki --no-plugins --repair-evidence package/module.py --dry-run
llm-wiki sync --src-dir src --wiki-dir wiki --no-plugins --repair-evidence package/module.py
```

Keep the project's source selection, helper/cache bindings and other applicable
options on both invocations. This mode requires an already adopted, coherent
wiki, unchanged source and generation policy, and matching complete built-in
producer/helper/runtime commitments. Run the authorized ordinary owning update
first after a generator or producer transition. Missing or corrupt authority
requires its explicit recovery route; scoped repair never adopts or migrates it.

The writer repairs a selected source's existing module and entity evidence
together, preserves unselected captured failures and review history, and does
not acknowledge review. It refuses mixed source/prose edits, missing or renamed
pages, new/retired identities, and any reconciliation that changes unselected
facts or the global typed graph. `--force` can authorize a reviewed broad input
count; it cannot override these scope conditions. A selected known basis must
match the fresh observation; otherwise use ordinary owning sync for full review.

This is scoped application after **full analysis**, not one-file extraction.
Source verification, global graph/projection reconciliation, an isolated wiki
copy, native objects, log/cache metadata and complete recovery preimages still
require global work. The command checks its candidate before live application
and again before publication. A changed source, helper, provider, selection or
wiki invalidates the prepared operation. Existing publication recovery remains
active; the isolated preflight does not replace a recoverable owning commit.
Already matching selected evidence produces no scoped publication. Success
does not certify the whole wiki: unselected unknown evidence remains unknown,
so repeat strict lint and CI validation afterward.

`--initialize-surfaces` enters a surface-only backfill mode for `flows`,
`dependencies`, and/or `api-contracts`: ordinary entity/module source changes
are reported but deferred. `--flow-category` is repeatable, `--exclude-tests`
uses a cross-platform test-path classifier for the selected flow/dependency
analysis. `--dry-run` previews ordinary source changes or optional-surface
initialization, including the surface/knowledge/manifest artifact actions,
without writing the wiki, manifest, log, index, projections, or cache.
Selected flow categories and test filtering are persisted in the sync manifest so a
later ordinary sync cannot silently expand an HTTP-only backfill to every flow.
Pass `--include-tests go` to include Go `_test.go` files in the synced
inventory and generated module pages; the default remains production Go source
only.
For trusted source trees outside the runner workspace, pass
`--allow-external-src`; same-owner or system-administrator-owned symlinks are
disclosed with a warning, symlinks owned by another user are rejected, and
`--wiki-dir` remains constrained to the current project root.

`sync` is deterministic: it updates AST/docstring-based page skeletons and does
not call an LLM. In agent workflows, treat sync as the first step, then inspect
created or updated pages and replace generic `_Auto-generated from ..._`,
copied-docstring-only, or knowable `—` placeholders with project-specific
semantic explanations.

For entity and module pages, `sync` also keeps generated `## Relationships` and
`## Local dependency map` sections current when another changed source file
alters relationship or dependency data, including Haskell imports resolved by
declared module name. Those generated sections are replaced without rewriting
human-authored semantic descriptions or table descriptions.
Older module pages that do not already have a local dependency map are left in
their existing shape.

When `dependencies.md` or `load-order.md` already exists, `sync` also
regenerates those architecture pages from the current dependency inventory and
keeps their human-authored `## Notes` sections unless `--no-preserve-semantic`
is set. Those notes are the agent's responsibility: document intentional cycles,
dynamic imports, side effects, and notable dependency rationale. Projects
bootstrapped with `--skip-dependencies`, or older wikis without those pages,
stay untouched.

When flow pages already exist, `sync` also refreshes generated call-sequence and
`## Data flow` content from the current inventory while preserving the
human-authored `## Behavior` section by default.

When `api-contracts.md` exists, sync refreshes its generated operation inventory
and matching flow-page contract sections while preserving `## Notes` and
`## Behavior`. A bootstrap/sync OpenAPI input is stored as a source-relative
path and hash; a specification-only change refreshes contracts even when source
files are unchanged. Use `--clear-openapi-file` to return deliberately to
static contract authority.

When `sync` rebuilds `index.md`, the generated landing-page overview and
per-surface link sections are replaced from the live registry and inventory.
With semantic preservation enabled, old custom top-level index sections are
kept at the end, and old free-form intro text is migrated under `## Notes`.
Use `--no-preserve-semantic` to regenerate a clean index without those custom
sections.

## `extract`

Print source inventory as JSON. All registered extractors run; missing optional
prepared helpers are skipped when there are no matching source files.

```bash
llm-wiki extract --src-dir .
llm-wiki extract --src-dir . --changed
llm-wiki extract --src-dir . --summary
llm-wiki extract --src-dir . --deep
llm-wiki extract --src-dir . --deep --openapi-file openapi.json
llm-wiki extract --src-dir . --paths src/foo.py src/bar.ts
llm-wiki extract --src-dir . --package llm_wiki_cli
llm-wiki extract --src-dir . --include-empty
llm-wiki extract --src-dir . --include-tests go
llm-wiki extract --src-dir . --summary --output sources/code.json --read-only
llm-wiki extract --src-dir /path/to/repo --allow-external-src --summary
```

`--paths` selects emitted code, Docker/Compose records, and unsupported-source
advisories by source-relative file path. Referenced Docker build contexts and
`COPY` sources do not add files to that selection. Explicit ignored files can be
inspected with `--paths`; configured source-selection exclusions still apply.
`--changed` applies the same
scope to files changed in the last commit; when a Git diff is unavailable or
source-selection controls changed, extraction reevaluates the selected source
tree. Use `--paths` for an exact file selection.
`--package` uses the nearest recognized Python project marker (`pyproject.toml`
or `setup.py`) to select Python code and infrastructure; nested projects own their own
files. Its name must be a non-empty string; blank selectors are rejected before
extraction. It can return infrastructure without code records. Combining package and
path/change selectors takes their intersection. Project manifests and lockfiles
remain context for package ownership and dependency reconciliation.
In the Python API, an empty `paths` list selects no files; omitting `paths`
selects the source tree.
Scoped entry points bind to selected files. Unresolved project-script declarations
remain visible when their `pyproject.toml` is selected, including full-tree reads.
Distinct unresolved script names remain separate entries even when they share a
callable name such as `main`; their handler analysis remains unavailable.

The JSON output includes `schema_version: "llm-wiki-extract/v1"` plus
`inventory` and optional `docker` and `unsupported_sources` objects.
Deep flow output separates evaluated flow assembly from source effect analysis.
Its additive `analysis` object (`llm-wiki-callable-effect-coverage/v1`) reports
`evaluated`, `partial`, `unavailable`, or `not_applicable` effect coverage,
with callable-record and collector-total availability for each step. Known
limitations also appear in generated flow pages, including when no effects or
call-resolution gaps were captured. Empty observations from an unavailable
collector do not establish an empty handler body or runtime completeness.
Known collector omissions remain visible as partial coverage with observed,
emitted, and omitted counts. Collector subtotals include only source steps
with available totals; unknown counts remain unavailable.
Dockerfile records carry `stage_schema_version: "llm-wiki-dockerfile-stages/v1"`.
Each stage owns its configuration declarations and ordered source instructions.
An earlier named `FROM` stage is linked through `base_stage`; `COPY --from`
records a file transfer. Infrastructure pages show each stage separately and
identify inherited stages and unknown external defaults. The view records source
declarations; effective image settings also depend on Docker's inheritance/reset
rules, variable expansion, and build arguments. Flat configuration fields are
qualified by `configuration_scope: "final-stage-declarations"` and `final_stage`.
Aggregate copies and build arguments retain their owning stage and source line;
global pre-FROM arguments are also available in `global_build_args`.
To inspect one file without rebuilding the wiki, use
`llm-wiki extract --src-dir . --paths src/dyn.mjs --deep --read-only`.
The command prints JSON and uses the same prepared helper cache as other source
reads; it does not install helpers. If a helper is unavailable, follow its
`prepare-extractors` recovery command and retry with the same cache base.
Unresolved JavaScript `import()` and computed `require()` calls remain explicit
gap records in `imports`; they do not establish a resolved dependency or runtime
completeness. Generated import tables label these gaps with their reason and
source line.
TypeScript deep declarations retain optional (`?`) and rest (`...`) parameter
markers, generic binder declarations in `type_params`, and type-alias expressions
in `target`. Interfaces keep their declaration kind in entity pages and module
summaries. Alias expressions are limited to 4,096 Unicode characters; longer
definitions carry `target_truncated: true` and a full-expression `target_sha256`.
Their pages disclose the bounded preview and refer to source for the remainder.
The digest keeps changes outside the preview visible to freshness comparisons.
Deep function and class-method records retain declared overloads in `overloads`,
including their source lines, generic binders, optional/rest markers and result
types. Implementation records keep their existing identities for call analysis.
Reference pages distinguish the implementation row from the generated overload
declarations. The generated section has an explicit ownership marker; unmarked
`Overloads` sections retain their authored content. Generic arguments in declared base and interface applications are
retained; relationship lookup uses the named base identity.
TypeScript imports retain explicit type-only binding and declaration markers
as `type_only` and `type_only_declaration`. Their `runtime` qualification is
`erased`, `conditional`, or `present`. Declaration-level `import type` and
declaration-file imports are excluded from startup constraints. A specifier-only
`import { type T }` can retain module evaluation, and ordinary binding imports
depend on compiler emission, so both remain qualified as compiler-dependent.
Bare side-effect imports remain startup constraints. The dependency view keeps
explicit type dependencies and type cycles alongside the full coupling graph;
load-order and cycle diagnostics distinguish possible runtime cycles from
guaranteed-erased dependencies. Deep dependency output exposes these projections
as optional `import_time_edges` (possible startup constraints), `type_only_edges`, `conditional_import_time_edges`, `type_cycles`,
`preserved_cycles`, and `conditional_cycles` fields. Preserved startup cycles
remain visible when compiler-dependent imports join them into a larger possible
cycle group; `cycles` continues to describe the full possible startup projection.
Import `scope` values must be strings when supplied. Malformed scope metadata
cannot establish known inventory evidence; unclassified scopes remain possible
startup dependencies unless a separate qualification guarantees erasure.
Go `_test.go` files are omitted unless `--include-tests go` is supplied; Python
test files remain part of normal Python extraction.

Extraction detail controls which facts are collected. Bootstrap's `--depth`
selects shallow or full page detail. Flow queries and diagrams have separate
traversal and display limits. A short diagram can leave out calls that the
analysis verified. If traversal stopped early, observations were discarded
or calls could not be resolved, those gaps remain even when every captured
row fits in the diagram.

Python deep extraction can capture a bounded static subset of nested helpers.
A unique, unconditional, undecorated helper with no lexical free variables can
resolve direct calls after its definition when its binding is neither reassigned
nor escaped. These functions use qualified symbols such as
`run.<locals>.clean` in the existing `nested_functions` list; optional
`python_lexical_functions` witnesses identify the enclosing declaration and
exact call locations. Their contract is `llm-wiki-python-lexical-functions/v1`.
The original lexical call-binding records remain intact. Readers without these
witnesses retain unresolved answers; malformed or unsupported witnesses cannot
establish a target. Caller/callee queries and bounded flows use the same proven
source target. Closure captures, callbacks, decorators, namespace mutation and
ambiguous or reassigned bindings remain outside this subset. Extraction uses
syntax and symbol tables without executing project imports; resolved static
edges do not establish runtime behavior or complete flow coverage.

JavaScript `.js` and `.jsx` files are handled by the TypeScript extractor
family and use `language: "javascript"` in inventory output. Prepare the same
helper with `llm-wiki prepare-extractors --language typescript`.
Native knowledge records the selected producing extractor independently of this
language label, including TypeScript-family plugins that emit JavaScript.
After upgrading from artifacts with unknown JavaScript producer configuration,
run `llm-wiki sync --rebuild-knowledge` to record a fresh basis, then check health
with `llm-wiki doctor --strict`. Other health findings retain their usual meaning.
Plain `.js` files include named top-level function declarations in the
`functions` list even when they are local CommonJS helpers. Those functions are
rendered on module pages; JavaScript function declarations do not create entity
pages, which remain class/type/declaration oriented. Raw Node
`http.createServer` and `https.createServer` calls in JavaScript create HTTP
entry points for `extract --deep`, flow pages, and data-flow summaries. Named
handler arguments resolve to the handler symbol when available; inline
callbacks fall back to the assigned server variable such as `server`. Lint and
CI keep the non-blocking `javascript_flow_unsupported` diagnostic only for
`createServer` patterns outside the supported raw Node `http`/`https` shape.
`unsupported_sources` reports known source extensions that are visible in the
tree but not handled by an active extractor. Haskell is registered as a
built-in language, so `.hs` and `.lhs` files no longer appear in this advisory
block. When Haskell files are present, extraction requires a prepared helper and
reports a clear `prepare-extractors --language haskell` message if it is
missing. Haskell internal dependency edges resolve through declared module
names from inventory entries rather than filepath stems.
Extractor helper processes use a 120-second runtime timeout by default. Set
`LLM_WIKI_EXTRACTOR_TIMEOUT` to an integer number of seconds (minimum `1`) for
larger repositories.
Go HTTP detection uses AST registrations from `net/http.HandleFunc`, a mux bound
by `mux := http.NewServeMux()` and registered with `mux.HandleFunc`, and named handlers supplied to
`ListenAndServe` or `ListenAndServeTLS`, including `http.HandlerFunc` wrappers.
Constructed `http.Server` literals remain explicit server entries.
Import aliases and handlers in another selected file of the same package are
supported. Handler matching requires one defining file in the same directory
and Go package; ambiguous matches remain unresolved. Unknown receiver bindings
and function values remain unresolved.
Registration evidence does not prove that a server starts or a callback executes.

Go body calls in full extraction carry optional `go_binding` evidence and an
`invocation` marker for `go` or `defer`. Package markers selected with the source
scope supply `go_import_scope`; unrelated same-named functions are not treated
as call targets. Calls into imported packages require explicit `exported: true`
evidence on the target function; missing or malformed visibility remains
unresolved. Private functions in the same package remain valid call targets.
Receiver calls resolve only to supported concrete declarations.
Nested function-literal bodies have separate callable records. Dynamic dispatch
and function-value calls remain unresolved, and source order is not runtime
execution order. Workflow pages require resolved direct calls into at least
three other selected project modules; an executable need not meet that threshold.
When a receiver type and its method are declared in different files, workflow
entry labels and source paths use the file that defines the method.
The [Go HTTP example](../examples/go-http/README.md) demonstrates helper
preparation, cross-file handlers, package calls, and sync after a method rename.
Haskell file entries are additive under `llm-wiki-extract/v1`. A Haskell entry
uses `language: "haskell"`, `imports`, `classes`, and `functions`, with `module`
present when the source declares one. Import records use `module`, `qualified`,
`alias`, and `line`. The `classes` bucket stores type-oriented declarations with
`kind` values such as `data`, `newtype`, `type`, `class`, and `instance`.
The `functions` bucket stores top-level signatures, functions, and values with
`kind` values such as `signature`, `function`, and `value`; signature entries
may include `signature`. Haskell-specific fields such as `language_pragmas`,
`exports`, and `deriving` are optional best-effort metadata and consumers must
tolerate their absence.
The Haskell helper emits syntax-only inventory without typechecking the target
project and does not start Haskell Language Server. Haskell dependency
reconciliation reads `*.cabal` `build-depends` statically, scopes nested Cabal
packages by nearest manifest directory, treats library/executable/common
dependencies as required, and treats test-suite, benchmark, setup, Stack
`extra-deps`, and Nix hints as optional.
With `--deep`, Python function entries may carry optional `data_effects` blocks
(inputs, selected global/attribute reads, writes, returns, and boundary effects
such as filesystem, environment, process, network, output, and logging calls)
and optional `calls` lists (in-body call targets, optionally with compact `args`
and `kwargs` expression summaries). Function `params` include reconstructable
parameter kinds for positional-only, positional-or-keyword, variadic,
keyword-only, and variadic-keyword declarations. Python model/type inventory
also carries optional required/nullable/default/factory, alias, constraint,
description/example, `Annotated`, validator/config, enum-member, literal, and
type-alias metadata without importing Pydantic or application modules.
Python call targets follow lexical bindings. Builtins remain file-less calls;
local declarations, aliases, and imports resolve only when their targets are
justified. Uniquely resolved local constructors, assigned constructor instances
and explicit imported class aliases can identify method callers. Factories,
shadowed or conflicting bindings, receiver/member mutations and uncertain
control-flow paths remain located unresolved observations. Captured module, class
and receiver namespace mutations can invalidate a target. Resolution uses lexical
scope and captured evaluation order, including conditional and short-circuit
expressions; it does not establish runtime execution. An absent edge never
proves that no runtime caller exists. Uncertain closures do not link to unrelated
same-named functions. Optional `call_bindings` entries parallel a
callable's `calls` list, `python_bindings` describes module bindings, and
`main_block_call_bindings` parallels guarded process-entry calls. Older
inventories may omit these fields.
TypedDict classes use `model_kind: "typeddict"`; their fields' `required` flags
describe whether dictionary keys must be present. `total=False` applies to keys
declared by that class, while inherited keys retain their original presence
rules. Resolvable `Required`/`NotRequired` annotations override totality.
An explicit `total` expression is retained in `class_keywords.total`; when its
value cannot be determined statically, key presence is unknown unless overridden.
Entity pages show a separate **Presence** column for TypedDict keys, independently
of nullability and value defaults.
The payload also gains an optional top-level
`entrypoints` array (detected user-reachable entry points: `{id, category, file,
symbol, label}`), a `data_flows` list for detected user flows, plus a top-level
`dependencies` object with internal `edges`, `cycles`, per-language external
dependency reconciliation, optional resolved-version metadata, and `load_order`.
Version metadata is best-effort and appears only when a supported lockfile or
exact pin is available: Go `go.sum`, Rust `Cargo.lock`, Python `poetry.lock`
and exact `requirements*.txt` pins, npm `package-lock.json`, and narrowly
supported `pnpm-lock.yaml` package entries. Haskell lockfile pinning is
intentionally out of scope for this metadata. When `--deep` is combined with
`--changed`, `--paths`, `--package`, or `--summary`, `data_flows` and
`dependencies` describe the emitted inventory before summary collapse. Inventory
keys are POSIX paths relative to `--src-dir`, never absolute paths. The v1
contract permits additive fields; incompatible shape changes require a new
schema version. The data-flow fields are therefore optional additions under
`llm-wiki-extract/v1`, not a schema bump.
Deep Python extraction also emits optional per-file `frameworks.fastapi`
declarations and a top-level `api_contracts` object. Static uncertainty is
reported through `unknowns` and diagnostics; test-source and
`include_in_schema=False` operations are excluded from the production operation
inventory by default. With `--openapi-file`, OpenAPI defines the operation set
and wire contract, external references are never fetched, and unmatched or
conflicting static declarations remain visible as diagnostics.
The production graph also excludes test-origin application/router declarations,
aliases, and router mounts before resolving their owners. A test mounting a
production router, or modifying an imported production app, does not add a
production operation. Raw test declarations remain in extraction inventory,
and exclusion diagnostics identify their source files. Distinct production apps
and legitimate repeated mounts retain their own operation contexts.
Installed `entrypoint_detector` plugin hooks also contribute to the same
`entrypoints` array in deep output. Detector failures are isolated: built-in
entry-point detection still runs, `extract` prints a warning to stderr, and the
JSON payload includes top-level `warnings` only when such diagnostics exist.

## `prepare-extractors`

Prewarm TypeScript/JavaScript dependencies and cached Go/Rust/Haskell helper
binaries, or diagnose setup independently. Ordinary analysis prepares needed
helpers automatically; this separate command is optional.
`llm-wiki init --prepare-extractors` can also prewarm helpers before scaffolding.

TypeScript and JavaScript preparation records the complete cached `node_modules`
tree, including sibling and nested dependencies. A dependency change makes that
helper unavailable until preparation succeeds again. Older receipts
remain readable for diagnosis but cannot establish this complete identity;
rerun `prepare-extractors --language typescript` with the same cache base after
updating the CLI. Explicit strict read-only operations do not migrate receipts or install packages.
Go, Rust and Haskell retain their existing receipt formats.

The TypeScript identity read is limited to 10,000 entries, 128 MiB total,
32 MiB per file and 32 path components; receipt metadata is limited to 1 MiB.
Links, reparse points, hard links,
special files and detected changes during observation refuse qualification.
These are observed cached bytes, independent of the active Node runtime and
not proof of package authenticity.

```bash
llm-wiki prepare-extractors --src-dir .
llm-wiki prepare-extractors --src-dir . --plan --format json
llm-wiki prepare-extractors --language typescript --language go --language haskell
llm-wiki prepare-extractors --cache-dir .cache/llm-wiki-helpers
```

When `--language` is omitted, only helper languages detected in `--src-dir` are
prepared. `--plan` validates the same source-selection boundary and reports the
detected helper languages without creating a cache or invoking a toolchain;
`--format json` emits the versioned machine-readable plan used by portable CI.
Explicit prewarming keeps its project cache behavior: `--cache-dir`, then
`LLM_WIKI_CACHE_DIR`, then `.git/llm-wiki-extractors/`. Ordinary automatic
preparation uses the shared user cache described above when no cache override
or valid existing project helper is selected. If Go is installed in a
nonstandard location or the `go` on `PATH` cannot run, set
`LLM_WIKI_GO=/path/to/go` before running `prepare-extractors`. If GHC is
installed in a nonstandard location, set `LLM_WIKI_GHC=/path/to/ghc` before
preparing Haskell helpers. GHC 9.6.x is the supported Haskell helper toolchain;
newer GHC 9.x releases are best-effort, and older or malformed GHC version
output fails during helper preparation.
Commands that consume prepared Go/Rust/Haskell helpers accept
`--helper-cache-dir PATH`.
This is separate from inventory-command `--cache-dir PATH`, which only controls
where `llm-wiki-inventory-cache.json` is read and written.

Missing-helper errors include a preparation command for the failing language,
source root, and resolved helper cache. In strict read-only or `never` mode, run that command as an authorized setup
step, then retry the original analysis with the same options. Ordinary automatic
analysis attempts preparation before reporting its actual failure. Keep
`--source-selection` on the analysis command; a language-specific preparation
command uses `--language` and cannot also take `--source-selection`. Outside Git,
the suggested command targets the managed user cache by default so the next
read can find the prepared helper. Preparation failures include toolchain and
retry guidance. `llm-wiki doctor --capabilities` provides read-only diagnosis.
After updating the package, `llm-wiki upgrade` refreshes managed agent
instructions so agents follow the helper recovery procedure.

## `lint` and `ci-check`

Validate wiki links, orphan pages, entities, modules, workflows,
infrastructure, plugin lint rules, and team policy.

```bash
llm-wiki lint --wiki-dir docs/llm_wiki --src-dir .
llm-wiki lint --strict --wiki-dir docs/llm_wiki --src-dir .
llm-wiki lint --knowledge-drift-report --wiki-dir docs/llm_wiki --src-dir .
llm-wiki lint --profile --wiki-dir docs/llm_wiki --src-dir .
llm-wiki lint --cache-stats --wiki-dir docs/llm_wiki --src-dir .
llm-wiki lint --cache-dir .cache/llm-wiki-inventory --helper-cache-dir .cache/llm-wiki-helpers
llm-wiki lint --include-tests go --wiki-dir docs/llm_wiki --src-dir .
llm-wiki lint --jobs 1 --wiki-dir docs/llm_wiki --src-dir .
llm-wiki lint --wiki-dir docs/llm_wiki --src-dir /path/to/repo --allow-external-src
```

Strict mode also requires the core wiki structure and a fresh sync manifest.
For a knowledge-capable wiki, it validates the committed
surface/knowledge/manifest set, promised module/entity evidence, and live
concept freshness. Invalid or mixed projections and invalid promised evidence
are hard issues. Native freshness/drift reporting is disabled by default. Pass
`--knowledge-drift-report` to include `unknown`, `source-changed`,
`source-missing`, `basis-incompatible`, `nonsemantic-source-change`, and
inability to construct a live comparison as nonblocking warning diagnostics;
on `lint` the flag also enables strict mode. There is no blocking native-drift
mode. Required wiki structure, sync-manifest consistency,
projection/evidence integrity, governance, review, and verification checks
retain their normal blocking policy.
Legacy wikis with no declared knowledge projection continue in surface-only
mode. See [Native knowledge reads][native-knowledge-strict]
for the complete policy.

CI text, Markdown and Action summaries show structural integrity separately
from the embedded non-strict advisory health result. A passing integrity check
can accompany degraded health. Native drift is explicitly `disabled` or
`report-only`; that diagnostic mode does not change the blocking integrity
checks. Ordinary CI and doctor reports disclose release policy as unavailable:
only the separate release-policy verifier can establish its outcome from
authenticated evidence matching the candidate, scope and captured inputs.

Full Markdown reports start with captured health guidance and a bounded diagnostic
preview. The complete diagnostic index reconciles category/kind totals and links
to every emitted row. Routine external-call boundaries appear separately from
unresolved or unfamiliar call findings and explicit step/depth truncation. Preview
returned/omitted counts describe emitted records; they do not establish that the
underlying source analysis was complete. Canonical lint/CI JSON retains the
original findings, severities and hints. CI text and compact Action summaries use
the same category/kind distinctions without changing their existing failure rules.

Python coverage diagnostics distinguish static compatibility redirects from
implementation gaps. A single unconditional, import-bound
`sys.modules[__name__]` redirect can produce an informational
`module_source_routes` record naming its selected, extracted destination.
The source path and captured hash remain visible; the route creates no duplicate
implementation or durable governance alias and does not prove runtime import
behavior. Destination wiki coverage is checked separately. Re-exports keep
their own module entries. Conditional or dynamic redirects, ambiguous package
bindings, cycles, excluded targets and missing extraction remain uncovered or
unresolved rather than acquiring an inferred owner.

Comment/docstring-only package initializers produce informational
`module_source_presence` records with their captured hashes when they have no
module entry. Initializers with declarations, exports or executable setup retain
the normal coverage checks. Classification reads at most 1 MiB per selected file
and follows at most 16 redirect hops; unavailable or bounded-out proof stays
unresolved. It never executes project imports or changes source selection.

`--profile` suppresses the human-readable lint text and prints one JSON object
to stdout containing the normal lint report, diagnostics, and phase timings.
The JSON contract is preserved for extractor failures as well; lint still exits
nonzero, but stdout remains machine-readable.
Structural evidence errors retain their blocking policy. Where the manifest
captures the information, the existing `message` field names the source path,
extractor and underlying cause; `reason_code` retains the top-level category
and `hint` gives the next action. For example, `promised-evidence-unknown`
can report the underlying `invalid-inventory-shape` cause. The JSON finding
fields remain unchanged for strict report consumers.
Inspect the named source with the read-only
single-file extraction command above, repair the underlying producer or source
problem, then run owning sync before repeating strict validation. Editing a
generated wiki table does not repair invalid extractor evidence.
Diagnostics distinguish a captured failure with no fresh result, a captured
failure whose fresh normalization succeeds, and a fresh observation that still
fails normalization. Where captured source hashes exist, they distinguish
unchanged bytes from changed or incomparable inputs. Producer metadata and
version labels do not identify historical package bytes; unavailable provenance
and rejected-record details remain explicit.

Fresh normalization rejections can include `Fresh normalization diagnostic: `
followed by a JSON object in the existing finding `message` or evidence freshness
`description`. The object has its own
[`llm-wiki-normalization-diagnostic/v1` schema](../src/llm_wiki_cli/schemas/llm-wiki-normalization-diagnostic-v1.schema.json).
It identifies the source, scope and extractor, the entity's named occurrence
when applicable, a record `pointer`, the failed `rule`, the `expected` shape,
and redacted `actual` type/summary. For example, an import can identify
`/imports/0/module` with rule `import-module`; a near-miss explicit dynamic
import can instead identify its missing `/imports/0/reason`.

Exact pointers use JSON Pointer with zero-based array indexes. Entity occurrence
coordinates remain one-based among declarations with the same name. A missing
occurrence points to the declaration collection, without inventing an index.
An unknown recursion/encoding location uses a null pointer. When an arbitrary
mapping key is redacted, the pointer identifies an ancestor and `pointer_exact`
is false. Bounded coordinate prefixes are listed in `truncated_fields` and must
not be treated as exact identities.

The rendered diagnostic is limited to 4,096 UTF-8 bytes, including its prefix.
Rejected string values, container contents and arbitrary mapping keys are redacted;
actual summaries retain safe shape facts such as type, length, emptiness or
non-finiteness. No arbitrary object representation is rendered. A surrounding
query may impose a tighter response bound and disclose truncation separately.
Missing detail does not establish valid evidence.

This versioned object is carried as diagnostic text; existing outer report and
evidence-basis fields are unchanged. Older decoders can retain that text without
parsing it. A consumer interpreting the object must recognize its schema version;
unknown versions are not an inferred current contract. Native comparison data
still requires its compatible outer report schema. Raw `extract` output remains
inventory, not an annotated normalization report. Historical reason-only snapshots
do not acquire reconstructed record pointers: details describe only a rejection
observed by the current normalization run. Valid observation hashes, reason codes
and strict failure policy remain unchanged.

Fresh extraction and evidence explanation are reads: a valid fresh observation
does not make an unknown committed baseline current. Ordinary owning sync can
refresh a captured invalid module/entity basis after current deep normalization
succeeds, including when the generator version label is unchanged. Its preview
labels this as `evidence-refresh-additional`, separately from source edits and
generator transitions. Broad refreshes retain the normal review guards. If fresh
normalization is still invalid, repair that cause; `--force` does not waive
evidence validity. If fresh normalization succeeds but owning sync is refused by
the broad-update guard, follow its complete preview and reviewed apply route.
`lint --profile` and `ci-check --format json` additionally include this shape:

```json
{
  "execution": {
    "extractor_jobs": {
      "requested_jobs": "auto",
      "resolved_jobs": 20,
      "eligible_parallel_plans": 2,
      "effective_workers": 2,
      "parallel_plan_ids": ["python", "typescript"],
      "sequential_plan_ids": [],
      "cache_elided_plan_ids": []
    }
  }
}
```

This metadata is additive only in those two JSON modes. Default lint report
serialization, MCP lint responses, CI text/Markdown output, sync state and
manifests, and the `llm-wiki-context/v1` protocol stay unchanged.
Lint uses a persistent deep-inventory cache by default when a git directory is
available, storing `.git/llm-wiki-inventory-cache.json`. Override the cache
directory with `LLM_WIKI_CACHE_DIR` or `--cache-dir PATH`; the CLI flag wins for
inventory caching. Use `--helper-cache-dir PATH` when prepared Go/Rust/Haskell
helpers live somewhere else. Use `--no-cache` to disable load/save,
`--rebuild-cache` to ignore and rewrite the cache, and `--cache-stats` to
include cache diagnostics.
An unwritable implicit cache is disabled with a warning. An explicit
`--cache-dir` or `LLM_WIKI_CACHE_DIR` destination is checked before extraction;
an unusable explicit destination is a configuration error. A later cache-save
failure preserves the computed results and emits a warning even without
`--cache-stats`. `--no-cache` cannot be combined with `--cache-dir` or
`--rebuild-cache`.
Cache corruption or invalid fingerprints fall back to a full extraction without
reducing lint coverage. With `--profile --cache-stats`, the JSON payload includes a top-level
`cache` object. Use `--jobs N` or `--jobs auto` to opt into parallel extraction
for built-in languages and plugin extractors whose manifests set
`"parallel_safe": true`; the default and recommended interactive setting is
`--jobs 1`. Reserve `auto` for an isolated terminal or controlled CI runner
with known capacity. Plugin extractors without that opt-in remain sequential.
Use `--include-tests go` when a wiki intentionally documents Go `_test.go`
files; omit it to lint against the default production-source inventory.
For trusted source trees outside the runner workspace, pass
`--allow-external-src`; same-owner or system-administrator-owned symlinks are
disclosed with a warning, symlinks owned by another user are rejected, and
`--wiki-dir` remains constrained to the current project root.

When dependency architecture pages exist, lint reruns dependency analysis and
surfaces import cycles, undeclared dependencies, and unused declared
dependencies as warning diagnostics. These warnings are visible in human output
and profile JSON but do not make `lint`, `lint --strict`, or `ci-check` fail by
themselves. Stale architecture pages with no current source modules remain hard
issues.
Skipped unused-dependency checks name the actual manifest paths and source scope.
Where supported by the captured scope and package ownership guard, they distinguish
excluded bundled helper implementations, missing source witnesses, source present
without extraction, and unsupported inputs. Unknown ownership or coverage stays
unknown. Skipping provides no unused-package verdict and does not diagnose helper
preparation. Review the exact named paths read-only; helper-specific verification
or preparation remains a separate operation with its existing toolchain needs.
Python dependency reconciliation reads `pyproject.toml` and `requirements*.txt`
manifests, including nested manifests scoped to their directory. Python imports
use the selected source root, conventional `src` layouts, and declared packaging
roots; a nested file's basename is not a repository-wide import alias.
An import that these roots do not explain is looked up in the folders above the
importing file, from its own folder up to its project root, as Python does for
scripts that import a neighbour by bare name. Folders with an `__init__.py` are
packages and are skipped, and a standard library name never refers to a file
found this way. The import is ambiguous when several of these folders have a
match, or when the nearest one and an import root do.
`python_import_scope` records source-relative project and search roots when
packaging metadata is available. For files whose imports need the folders above
them, with or without packaging metadata, it also lists them as `folder_roots`,
nearest first. Literal setuptools `package-dir`/`find.where`
and Poetry package `from` settings support custom layouts. Ambiguous candidates
are disclosed without becoming unconditional dependency edges or import cycles.
Legitimate local standard-library shadowing and explicit relative imports remain
supported; runtime import-hook and `sys.path` changes are not executed.
TypeScript and
JavaScript reconciliation reads the nearest scoped `package.json` and resolves
first-party imports through the nearest `tsconfig.json` `baseUrl`/`paths`
aliases before reporting undeclared external packages. Generic internal import
matching is scoped by the importer's language before external dependency
reconciliation, so same-stem files in other languages do not consume external
imports. Dependency manifests inside generated agent worktree copies,
gitignored directories, and other paths outside the default source snapshot
boundary are ignored during reconciliation. Go
`// indirect` requirements are treated as optional transitive dependencies, so
they do not produce unused-dependency warnings by themselves. Haskell
reconciliation reads Cabal `build-depends` statically, records Stack
`extra-deps` and Nix package hints as optional only, scopes nested Cabal
packages by nearest manifest directory, and reports only explicit known
module-prefix mappings such as `Data.Text` -> `text`.
When supported lockfiles are present, reconciliation also exposes optional
resolved-version metadata under each language's `versions` mapping. Missing or
unparseable lockfiles fail open by omitting version records; they do not affect
lint pass/fail behavior or undeclared/unused package diagnostics.
When generated entity/module diagram sections exist, lint validates Mermaid
`click` links as hard broken-link issues and reports over-large generated
diagrams as warning diagnostics with page and section targets.
When guide or other semantic pages embed local media, lint treats image and
video targets separately from Markdown page links. It recognizes inline
Markdown images and media links, same-page reference-style images, and raw
`<img>`, `<video>`, and `<source>` tags, including local `srcset` candidates.
Fenced code blocks and backtick code spans are ignored by the media pass so
examples do not create media diagnostics; the general page-link check is
unchanged. Missing local media files are hard `media_link_broken` issues.
Missing image alt text, media files over the default 2 MB warning threshold,
unreferenced media files under `assets/`, media stored outside the preferred
`assets/` convention, unrecognized non-hidden files under `assets/`, and
symlinked media that resolves outside the wiki root are warning diagnostics
(`media_missing_alt_text`, `media_oversize`, `media_orphan`,
`media_outside_assets`, `asset_unrecognized_type`, and
`media_symlink_escape`). Use `--media-size-warn-bytes` to tune the size warning
for a project.
When flow pages exist, lint also reports generated data-flow gaps, such as
unresolved calls that static analysis cannot classify, as warning diagnostics.
Known but unsupported source files are reported as informational diagnostics
and do not make `lint`, `lint --strict`, or `ci-check` fail. Haskell `.hs` and
`.lhs` files are now registered as built-in source files. The prepared helper
parses syntax-only inventory during normal extraction; if the helper is missing,
commands report the Haskell preparation command instead of treating those files
as unsupported sources.

For CI:

```bash
llm-wiki ci-check --src-dir . --wiki-dir docs/llm_wiki
llm-wiki ci-check --knowledge-drift-report --src-dir . --wiki-dir docs/llm_wiki
# Capacity-reserved CI only; shared or unknown-capacity runners should use jobs 1.
llm-wiki ci-check --jobs auto --src-dir . --wiki-dir docs/llm_wiki
llm-wiki ci-check --helper-cache-dir .cache/llm-wiki-helpers --src-dir . --wiki-dir docs/llm_wiki
llm-wiki ci-check --include-tests go --src-dir . --wiki-dir docs/llm_wiki
llm-wiki ci-check --src-dir /path/to/repo --wiki-dir docs/llm_wiki --allow-external-src
llm-wiki ci-check --format json --report .git/llm-wiki-ci-report.md
llm-wiki ci-check --format json --report-schema v2 --comparison-policy exact-v1 --no-report --cache-dir .cache/llm-wiki-inventory
llm-wiki ci-check --format markdown
```

`ci-check` always runs strict validation, attempts a Markdown report unless
`--no-report` is selected, records a local metrics event, uses the same safe inventory cache when available, and
exits nonzero on validation failure. Native freshness/drift is disabled unless
`--knowledge-drift-report` is supplied, and enabled findings remain
nonblocking. Structured output discloses the report mode through
`knowledge_drift_report`; the legacy `knowledge_drift_gate` compatibility field
is always `false`. For legacy knowledge, automatic JSON output uses the closed
`llm-wiki-ci-check/v1` envelope with a `llm-wiki-doctor/v1` health projection.
Migrated knowledge selects `llm-wiki-ci-check/v4` with a `llm-wiki-doctor/v4`
projection and captured analysis compatibility. The `knowledge_health` member is
composed from the same lint report, not a second source scan. The top-level
`ok`, issue count, and process exit remain the authoritative blocking integrity
result; the nested health status presents availability, freshness, snapshot,
governance, drift, and verification state without changing that policy.
Use `--report-schema v2` for the `llm-wiki-ci-check/v2` envelope. It adds
`runtime.cache`, `runtime.report`, `check_exit_code`, and `command_exit_code`.
Report status is `written`, `disabled`, or `failed`; the nested doctor health
continues to describe the check itself. Automatic output selects v1 for legacy
knowledge and v4 for knowledge carrying analysis compatibility metadata.

For migrated knowledge, explicit v2 and v3 formats require
`--comparison-policy exact-v1`. Use
`--report-schema v3 --comparison-policy exact-v1` for `llm-wiki-ci-check/v3`.
It retains the v2 runtime
fields and includes a `llm-wiki-doctor/v3` health projection with captured
coverage, snapshot commitments and producer versions. It reuses the same
evaluation and preserves the integrity exit policy. Generic lint and MCP lint
payloads retain their existing contracts.
Detailed coverage describes the captured evaluation; `knowledge_drift_report`
continues to control lint diagnostic occurrences.

CI accepts the same `--cache-dir`, `--no-cache`, `--rebuild-cache`, and
`--cache-stats` controls as lint and sync. Reports are replaced atomically.
If the implicit `.git/llm-wiki-ci-report.md` cannot be saved, CI prints its
findings, warns on stderr, and preserves the check's exit status (`0` or `1`).
An unusable explicit report/cache path fails early with exit `2`. If an
explicitly required report fails after computation, findings are still printed
and the command exits `2`; v2 records the separate check and command outcomes.
`--report` and `--no-report` are mutually exclusive.
`--no-plugins` disables project-local extractor, generation, and lint plugins;
the portable integrity workflow always uses this fail-closed mode.
For trusted source trees outside the runner workspace, pass
`--allow-external-src`; same-owner or system-administrator-owned symlinks are
disclosed with a warning, symlinks owned by another user are rejected, and
`--wiki-dir` remains constrained to the current project root.
`--report` is an output path, so explicit
absolute paths and relative artifact paths outside the project root are allowed.

### Analysis comparison policy

`doctor`, `ci-check`, `context` and `mcp` accept
`--comparison-policy auto|exact-v1|analysis-v1`. `auto` uses supported analysis
commitments after sync and conservative comparison for legacy knowledge.
`exact-v1` additionally requires producer versions to match. `analysis-v1` requires
supported analysis commitments and reports unknown or incompatible inputs.

`--report-schema v4` selects `llm-wiki-doctor/v4` or `llm-wiki-ci-check/v4`, with
`llm-wiki-health-details/v2`. These reports retain exact versions and add the
comparison policy and captured compatibility identities. Explicit older health
report formats require `--comparison-policy exact-v1` for migrated knowledge.
The capability report remains the separate doctor v2 contract.

## `doctor`

Inspect current wiki knowledge health in one read-only command:

```bash
llm-wiki doctor --wiki-dir docs/llm_wiki --src-dir .
llm-wiki doctor --wiki-dir docs/llm_wiki --src-dir . --format json
llm-wiki doctor --wiki-dir docs/llm_wiki --src-dir . --strict
```

For storage growth, run `llm-wiki doctor --storage --wiki-dir docs/llm_wiki`.
It reports inspection completeness, referenced objects, and a cleanup preview
command when available. `--format json` returns the full storage audit.

The default report composes the existing availability, live freshness, snapshot parity,
governance and review, drift, and verification-receipt checks. It does not
define a separate source analyzer. Human output is a compact screen summary.
It states the health classification mode; `--strict` does not by itself prove
release admission. The doctor Action separately displays its configured failure
threshold, which remains independent of the report's classification mode.

Governance adoption and running verification checkers are explicit operations;
expected optional absence is disclosed without inventing review or semantic approval.
A source member retained by sync with a validated retirement record is historical
and makes no current structural evidence promise. Its freshness is unmodeled
(`unknown`, `freshness-not-modeled`), so it does not make doctor unhealthy or
require a governance lifecycle decision. Coverage includes it in the unmodeled
count, and its recorded evidence remains available as history. When owning sync
revives the declaration, ordinary live freshness comparison resumes. A reliably
missing source file remains distinct from a declaration removed from a file that
still exists.
A valid governance ledger does not establish current human-review coverage,
and zero expired findings does not mean every section was reviewed. Inspect
the scoped review records. A valid machine receipt covers its recorded scope
and checks only. A stale receipt retains its historical result while current
validity fails; stale, failed and invalid receipts remain unhealthy. Missing
previously committed governance authority remains invalid and requires the
exact ledger to be restored. Reports never adopt governance, acknowledge a
review or execute verification checkers. See [`knowledge`](#knowledge) for
explicit adoption, review and verification operations.

For legacy knowledge, automatic JSON output uses `llm-wiki-doctor/v1` and contains the same
six named sections, complete freshness counts when evaluation succeeds, and
the required evaluated or snapshot-only disclosure.

Select conservative detailed JSON with
`--report-schema v3 --comparison-policy exact-v1 --format json`, or call
`llm_wiki_cli.api.doctor(..., report_schema="v3", comparison_policy="exact-v1")`.
The default `auto` selects v1 for legacy knowledge and v4 for migrated knowledge.
The v3 `health_details` object adds:

- Captured source/wiki scope, source-selection fingerprints and snapshot hashes.
- Recorded and live tool, extractor and plugin versions, configuration hashes
  and generation-option hashes. Comparison still uses exact producer versions;
  `analysis_contract: null` means no cross-version compatibility contract is available.
- Disjoint `modeled` and `unmodeled` counts whose sum is `total`. Modeled outcomes
  distinguish current, source-byte change with unchanged recorded structure, changed/missing source, incompatible
  basis and unknown evidence. Missing recorded evidence does not make a modeled
  concept unmodeled.
- Separate evaluation, comparison-attempt and compatible-content counts.
  Confirmed missing sources are outside compatible-content comparisons, because
  absence can be established before comparing producer versions.
- Primary reason counts in unique concepts, with at most three sorted example
  locators per reason and an exact omitted count. Diagnostic occurrence counts
  remain separate and can include overlapping findings.

Unavailable inventory and unevaluated comparison counts are `null`, not zero.
Partial extraction is disclosed explicitly. These details describe the captured
evaluation; later filesystem or installed-package changes do not rewrite it.
Snapshot hashes identify declared input sets and do not themselves prove freshness.
The v3 option cannot be combined with `--capabilities`, which retains its
separate v2 contract.

With native analysis metadata, fresh report diagnostics and live evidence
explanations identify which contract, implementation, configuration or runtime
commitments differ. Human health summaries use the same captured comparisons.
Runtime-only drift calls for reviewing the execution runtime and target-host
capture, rather than restoring unchanged configuration. Missing, unbound or
unsupported comparisons remain explicitly unavailable.

Historical primary reason codes and compact projection hints remain compatible.
A configuration-related legacy reason code can group several analysis-basis
differences; use the precise diagnostic and recorded/live commitments to choose
the repair. Reporting does not perform preparation, sync or capture.

To keep the health read from executing project plugin code, `doctor` never
loads source plugins. Evidence that only a source plugin can produce may
therefore be unavailable or basis-incompatible; strict mode can classify the
resulting indeterminate drift as unhealthy.

| Exit code | Status | Meaning |
|---|---|---|
| `0` | `healthy` | The committed snapshot is coherent and no health downgrade was found. |
| `1` | `degraded` | Knowledge remains usable, but availability is degraded, freshness was not evaluated, a review expired, or drift is indeterminate or source bytes changed while recorded structure matched. |
| `2` | `unhealthy` | A mixed snapshot, invalid governance or receipt, unsupported state, or confirmed stale concept was found. |
| `3` | `absent` | Knowledge artifacts are absent or the wiki has not been initialized. |

`--strict` promotes indeterminate and source-byte drift from degraded to
unhealthy. It does not change the JSON shape. Shell automation should capture
the JSON before applying its own threshold because codes `1` through `3` are
health results, not serialization failures. The supported Python API exposes
the identical object through
`llm_wiki_cli.api.doctor(src_dir=".", wiki_dir="docs/llm_wiki")`.

Add `--capabilities` to diagnose source-provider preparation alongside health:

```bash
llm-wiki doctor --capabilities --format json --src-dir .
llm-wiki doctor --capabilities --helper-cache-dir /path/to/prepared-cache
```

This opts into `llm-wiki-doctor/v2`, with separate `health` and `capabilities`
objects. It reports selected languages, provider capabilities, missing or stale
helpers, missing tools, unsupported inputs, installed plugin metadata, and
explicit preparation command arguments. Unsupported Java, C#, C/C++, Ruby,
PHP, and Kotlin sources are reported by language even without a source-selection
profile, while ignored and excluded paths stay outside the report. Go and GHC
tool overrides use the same path resolution as helper preparation, including
`~` expansion. An unreadable helper manifest produces a preparation remedy.
Tool versions and execution viability
remain unknown until invoked. Diagnosis never downloads helpers or loads
project plugin code. When a selected provider needs preparation, health is
unevaluated and the command exits `2`; otherwise it retains the health exit code.
Preparation is an explicit action and may download dependencies or compile a
bundled helper. Append `--plan --format json` to a suggested preparation command
to inspect it first. Text output includes a quoted shell command (or a
PowerShell command on Windows), plugin validation details, and the full health
summary when health can be evaluated.

Each provider explains what is missing and whether its commands were found.
Preparation remedies include a plain-language `next_step`; when a prepared
TypeScript helper only lacks Node.js, the remedy identifies that runtime and
leaves `argv` null. A blocked report includes a `recheck` command and working
directory that preserve the source, wiki, selection, and helper-cache options.
Text output shows these next steps directly.

## `context`

Use `--request FILE --format packet` to deliver a canonical v1/v2 packet from
a filter-bearing request file. The file owns semantic options; explicit
budget, focus, freshness-preference, or knowledge-mode overrides are rejected.
Packet flags and request files with no protocol use the current v2 contract
and automatic native-knowledge selection. Explicit v1 requests remain supported.
The file's inner format remains JSON or Markdown. For v3 requests, the declared
outer format must agree with any explicit format flag. See
[qualified context packets](qualified-context-packets.md) for request examples,
error codes, and the distinction between validation and currentness.

Build a token-budgeted source snapshot for agents.

```bash
llm-wiki context --budget 8000 --src-dir . --format json
llm-wiki context --budget 8000 --src-dir . --format markdown
llm-wiki context --budget 8000 --focus changed
llm-wiki context --budget 8000 --focus all
llm-wiki context --budget 8000 --focus changed --knowledge-mode auto --read-only
llm-wiki context --budget 8000 --focus all --prefer-fresh
llm-wiki context --budget 12000 --format json --focus all --output context.json --read-only
```

`--focus changed` is the default. Changed files get full detail, one-hop import
neighbors get slim detail, and remaining files get names only.
`--knowledge-mode` enables the explicit knowledge-aware context contract:
`auto` returns bounded native knowledge when it is ready and otherwise reports
the qualified fallback, `off` disables native selection, and `required` fails
with a structured recovery reason unless ready qualified knowledge can be
produced. Omitting the option preserves the legacy context response.
`--prefer-fresh` is opt-in: under budget pressure it prefers current knowledge
within an existing relevance tier, without moving candidates across relevance
tiers or dropping content solely because it is stale. It controls ranking, not
whether knowledge is included. JSON output discloses whether the ranking policy
was evaluated and applied.

For broad repository-wide work, run one serialized
`llm-wiki context --budget 8000 --focus changed --knowledge-mode auto --read-only`,
then read only the source and wiki pages it selects. For a narrow task with
supplied files or a supplied diff, use the bounded
`llm_wiki_cli.api.query_documentation(...)` function or the MCP
`query_documentation` tool with the `impact` operation. Exact concept,
related-concept, surface, and typed queries use the committed snapshot;
supplied file or unified-diff impact queries use targeted extraction. Symbol,
entrypoint, flow-segment, and dependency queries
perform a full inventory only when `allow_full_inventory=true` is supplied.
The context budget and focus bound emitted output after a full deep inventory;
they do not make that scan computationally cheap.

Inspect transitions omitted from a bounded flow with an exact callable owner:

```bash
printf '%s\n' '{"operation":"flow-segment","value":"src/orders.py:submit","allow_full_inventory":true}' | llm-wiki query --request - --src-dir . --wiki-dir docs/llm_wiki
```

The same request works through Python `query_documentation` and MCP
`query_documentation` (inside its `request` argument). The additive
`llm-wiki-flow-segment/v1` result uses `file:symbol`, including class or nested
qualification when present. Missing or duplicate owners remain unselected.
It returns at most 12 trace rows and keeps the existing depth limit of 6;
`limit` can request fewer rows. Legacy flow and data-flow results retain their
existing shapes, ordering and limits.

Follow an available top-level `follow_up.request` to inspect the next rows.
An available `steps[].follow_up.request` narrows a depth frontier to a new
root in the same graph; its depths and counts start from that root. Supply the
returned request unchanged, with the same roots, source selection and prepared
helpers. Its `basis` binds captured source bytes, source generation/selection,
producer commitments, graph order and traversal options. Changed bindings are
rejected; restart instead of appending results from a different basis. An
unavailable follow-up includes its reason, including missing capture bindings
or a row that exceeds the delivery byte budget.

`coverage` separates observed reachable rows, depth-eligible rows, returned
rows, omissions before/after the page, and depth omissions. `work` separately
counts the complete inventory/graph binding and graph traversal/counting work.
Every CLI/MCP dispatcher request repeats full source inventory; a smaller
segment does not make that inventory cheaper. For repeated Python queries,
reuse `api.flow_segment("src/orders.py:submit", service=service)` on a built
documentation query service. That route performs no new extraction or file I/O
and answers the service's captured view; build a fresh service after source
changes. Static order, a complete page or a matching binding never proves
runtime execution, runtime completeness or live freshness.

Explain one exact concept using the existing evidence service:

```bash
printf '%s\n' '{"operation":"explain","value":"llm-wiki://modules/orders"}' | llm-wiki query --request - --src-dir . --wiki-dir docs/llm_wiki
printf '%s\n' '{"operation":"explain","source":"src/orders.py","limit":10}' | llm-wiki query --request - --src-dir . --wiki-dir docs/llm_wiki
printf '%s\n' '{"operation":"explain","value":"llm-wiki://modules/orders","live":true,"allow_full_inventory":true}' | llm-wiki query --request - --src-dir . --wiki-dir docs/llm_wiki --helper-cache-dir .git
```

Supply exactly one `value` (exact concept locator, UID or canonical route) or
canonical POSIX `source` path relative to `--src-dir`. A source with multiple
concepts returns bounded choices; repeat with one exact locator to see evidence.
The default reads the committed snapshot without extraction. Set `live:true`
and explicitly authorize `allow_full_inventory:true` to compare against a full
current source inventory. Existing evidence freshness includes recorded/live
source bases, cause and bounded fresh normalization detail when available;
snapshot reads never reconstruct historical rejected-record details.

`provenance` separates stored/live producer records, the installed package
fingerprint and version, the structural inventory contract, and active Python
runtime. The fingerprint covers installed files and runtime/version inputs; it
does not identify the original distribution archive or prove release authenticity.
For a selected external extractor, existing preparation receipt source/artifact
identities and preparation toolchain are reported separately from active runtime.
TypeScript also checks the source copy in the prepared execution directory against
the bundled source fingerprint; missing or changed copies require preparation again.
The native artifact fingerprint covers the executable. The TypeScript fingerprint
covers the complete prepared `node_modules` tree, including transitive dependencies.
Snapshot explanations inspect existing helpers. An authorized live inventory
can prepare a missing helper in its managed cache. Use `--helper-preparation never`
for an existing-only read. If that read reports a missing helper, its recovery
command identifies the cache to prewarm before retrying. A runtime mismatch
also requires selecting the matching Node runtime on PATH. Output limits and truncation
disclosures apply to explanation and provenance together.

External tools can use the `llm-wiki-context/v1` JSON request protocol:

```bash
llm-wiki context --request request.json --src-dir .
cat request.json | llm-wiki context --request - --src-dir .
llm-wiki context --request request.json --src-dir . --wiki-dir docs/llm_wiki
```

Example request:

```json
{
  "protocol": "llm-wiki-context/v1",
  "budget_tokens": 8000,
  "focus": ["changed", "neighbors"],
  "format": "json",
  "filters": {
    "language": "python",
    "symbol": "build_context",
    "entrypoint": "llm-wiki-context",
    "surface": "flows"
  }
}
```

Version 1 remains the compatibility protocol and does not accept
`knowledge_mode`. To request explicit knowledge behavior, use
`llm-wiki-context/v2` and include exactly one of `"off"`, `"auto"`, or
`"required"`:

```json
{
  "protocol": "llm-wiki-context/v2",
  "budget_tokens": 8000,
  "focus": ["changed", "neighbors"],
  "format": "json",
  "filters": {},
  "prefer_fresh": false,
  "knowledge_mode": "auto"
}
```

The Python `build_context(...)` function and MCP `get_context` tool expose the
same optional `knowledge_mode`. Qualified packet versioning and validation are
described in [Qualified context packets](qualified-context-packets.md).

`filters.language` and `filters.module` scope the budgeted `files` payload.
Module filters are glob patterns over extensionless paths or dotted module
names: use `app/service` or `app.service`, rather than `app/service.py`.
Check the returned file set and native selection before relying on the result;
an unmatched valid filter can correctly produce an empty selection.
`filters.symbol`, `filters.entrypoint`, and `filters.surface` add bounded
`graphs` and `surface` sections without changing the file-priority budget.
`filters.freshness` and `filters.evidence` refine concept references and require
either `filters.surface` or `filters.symbol`. Refinements are applied before the
limit. Without an explicit freshness filter, stale and unknown concepts remain
visible and produce a warning; when live freshness is available, concepts rank
from `current` through `nonsemantic-source-change`, `unknown`,
`source-changed`, `source-missing`, and `basis-incompatible`. Selection output
reports unfiltered, filtered, returned, and truncated counts. Source-file
budgeting also reports exact `bounds.files` totals; its top-level `truncated`
field additionally covers files returned at downgraded detail. See
[Native knowledge reads][native-knowledge-context].
`--wiki-dir` selects the wiki surface metadata used for graph page references.

`--output PATH` writes the generated JSON or Markdown directly instead of
printing it to stdout. `--read-only` documents source-adapter intent: the command
does not write wiki files, hooks, manifests, local config, or helper/cache state,
except for an explicit `--output` artifact.

For accounting of the complete emitted representation, opt into
`llm-wiki-context/v3`:

```bash
llm-wiki context --budget 8000 --budget-mode estimated --format markdown
llm-wiki context --budget 8000 --budget-mode exact --tokenizer tokenizer.json
llm-wiki context --budget 8000 --budget-mode exact --tokenizer tokenizer.json --format packet
llm-wiki context --budget 8000 --base main --head HEAD
llm-wiki context --budget 8000 --staged
llm-wiki context --budget 8000 --changed-path src/app.py --changed-path src/models.py
```

The local tokenizer backend requires Python 3.11+, the optional
`agent-wiki-cli[tokens]` dependency, and an explicit local tokenizer JSON file.
All CLI, MCP, and counting modes require Python 3.11 or newer.
The counter identity binds its bytes and
backend version. Counting disables saved truncation, padding, and special-token
insertion; it covers the output text, including knowledge, metadata, accounting,
the packet envelope when selected, and its final newline. Host chat framing is
outside this budget. Estimated mode uses UTF-8 byte length divided by four,
rounded up, and always reports `exact_compliance: false`.

The v3 envelope reports a conservative `used_tokens` upper bound that can be
recounted with the named counter. Broad fitting jointly reduces source detail,
optional native relationships, and whole native concept/page groups. Relevance
tiers take precedence; requested currentness preference applies within a tier.
Within an equal rank, optional relationships and deep source detail yield before
native concepts and whole source summaries. When available, a useful source row
and a fully qualified native group remain. Explicit target enrichment is retained.
Native collection maxima are ceilings rather than fixed budget reservations.
Source omissions/detail reductions and independent native bounds disclose the
actual selection; neither omitted evidence nor an unavailable result is a
negative fact. Scoped task/session requirement semantics are separate. If the
remaining envelope cannot fit, stdout is empty, stderr contains a JSON
`cannot-fit` result, and the command exits `3` without writing an output file.
Its bounded `diagnostics` bind the request and counter, describe exhausted
selection reductions, and disclose source/native counts and serialized JSON
component sizes. Component bytes are not additive tokenizer costs. Failure
usage describes the rejected candidate, not emitted context or a global minimum.
Choose a scoped task/session or documentation query matching the requirements,
or explicitly authorize a larger complete-output budget and independently fit
and recount it. Keep required native evidence and its qualifications. Do not
repeat an unchanged broad read or execute generated recovery commands.
Legacy v1/v2 allocation and qualified-packet schemas remain available.

Explicit changes also opt into v3, using estimated mode unless exact mode is
requested. Choose one base/head pair, staged changes, or repeated paths.
Supplied paths are relative to `--src-dir`, work without Git, and accept Windows
separators. Range and staged inputs retain both sides of renames and deletions.
The response records resolved Git/index or path identities and direct affected
page mappings. Without explicit changes, selection retains the legacy last
commit behavior. A range identifies changed paths; source details come from the
current checkout, so check out the intended candidate before reading context.

Protocol clients put these options in the request:

```json
{
  "protocol": "llm-wiki-context/v3",
  "budget_tokens": 8000,
  "budget_mode": "estimated",
  "format": "json",
  "knowledge_mode": "auto",
  "changes": {"mode": "paths", "paths": ["src/app.py"]}
}
```

Other change forms are `{"mode":"range","base":"main","head":"HEAD"}`
and `{"mode":"staged"}`. Protocol v3 defaults to exact mode; supply the local
tokenizer with `--tokenizer`. An optional `counter_id` must match the selected
counter. Python callers use `llm_wiki_cli.api.build_budgeted_context(...)` with
a trusted counter implementing `identity`, `exact`, and `count(text)`; the
result contains the emitted `rendered` text, `accounting`, and `ok` status.

### Compact source metadata and `context-metadata`

If a large repository's path lists consume the budget, add
`--source-metadata compact` to a packet request with an explicit budget mode.
The packet keeps selected sources and native evidence. It summarizes source
priorities and omissions in at most 1,024 UTF-8 bytes. Existing commands
continue to return full metadata.

From the source root, save the packet for a changed file named `app.py`.
Use a fresh filename for the optional details export.

```bash
llm-wiki context --src-dir . --wiki-dir wiki --budget 8000 \
  --budget-mode estimated --source-metadata compact --format packet \
  --knowledge-mode auto --changed-path app.py --read-only --output packet.json
llm-wiki context-metadata --input packet.json --output details.json \
  --src-dir . --wiki-dir wiki
```

The first command counts the complete v4 envelope, including its qualified
v3 packet and final newline. Exact mode requires `--budget-mode exact`,
`--tokenizer FILE` and the optional `agent-wiki-cli[tokens]` dependency.
If required evidence cannot fit, the command exits `3` with empty stdout,
leaves the output untouched and reports refusal v2 on stderr.
If `--knowledge-mode required` cannot obtain qualified knowledge, the command
exits `1` and reports `knowledge-required-unavailable` on stderr.

The second command accepts a canonical successful envelope up to 16 MiB.
Use the same source, wiki, selection and comparison settings as the original
read. The default wiki directory is `docs/llm_wiki`. Export verifies the
current inputs and digest before writing the full priority map and sorted
omitted paths to a new file in an existing directory. Choose a location
outside the wiki and Git metadata that will not become a source input.
This separate read needs no token counter and spends none of the packet budget.

For `--request`, Python `api.build_budgeted_context` and MCP
`build_budgeted_context`, supply all semantic options in the request object.
Use unique JSON keys and keep the v4 request within 1 MiB.

```json
{
  "protocol": "llm-wiki-context/v4",
  "format": "packet",
  "source_metadata": "compact",
  "budget_tokens": 8000,
  "budget_mode": "estimated",
  "knowledge_mode": "auto",
  "changes": {"mode": "paths", "paths": ["app.py"]}
}
```

MCP requires explicit changes and uses the host counter for exact mode.
Detail export is local to the CLI and Python
`api.export_context_metadata(input_path, output_path, src_dir=..., wiki_dir=...)`.
See [compact packet validation](qualified-context-packets.md#budgeted-compact-packets)
for the digest and freshness guarantees.

## `task-context`

Gather evidence for explicit task requirements. Prefer task request v2 when
supported; task v1 and legacy `context` calls retain their existing contracts.
Save a request outside the source tree and use source-root-relative selectors.
For example, with `src/app.py` defining `limit`, save `source-task.json`:

```json
{
  "kind": "contract-change",
  "requirements": [
    {"id": "contract", "facet": "source-contract", "selector": "app.py:limit"}
  ],
  "options": {"knowledge_mode": "off", "budget_tokens": 32000}
}
```

```bash
llm-wiki task-context --request source-task.json --src-dir src --wiki-dir wiki
llm-wiki task-context --request source-task.json --src-dir src --wiki-dir wiki --view compact --view-budget-tokens 32000 --canonical-output receipts/source-context.json
```

Canonical text is the default. Compact delivery is opt-in and needs a separate
host-accessible canonical receipt outside both roots. Keep the request, profile,
selection, tokenizer and output paths distinct. `--view-budget-tokens` chooses
its separate presentation budget; no fixed token saving or small-budget fit is
promised. Include the selected view once in the coding host.

Use `--view compact` for the current readable JSON containing complete selected facts,
citations, requirements, coverage, gaps and limitations. It requires the same
explicit view budget and canonical receipt destination. Python and session
calls omit the version field in `view_options`; an omitted view object uses
the effective host budget. Explicit `compact-v1` and `compact-v2` remain compatibility aliases. Validation and expansion require the original canonical text,
request and view options. The body is self-contained and may be larger than
compact-v1's encoded body. Canonical delivery remains the default.

MCP `read_compact_context_session` with these v2 options retains identity,
conditional base, state, validation scope and limitations in its smaller default
envelope. Set `include_metadata: true` for full work/reuse telemetry; v1 retains
its full envelope. Python session replies retain full metadata. Count host
framing, setup and any required receipt/metadata follow-ups in addition to the
view budget; no complete-host token cap is implied by `--view-budget-tokens`.

Choose `knowledge_mode: "off"` only when no native evidence is required; this
route works without a wiki. Native requirements use current bounded storage from bootstrap or project
upgrade. Keep `required` mode and the native requirements
when a read fails; a failure never authorizes bootstrap or migration.
`snapshot` reads committed native evidence, while `selected` captures declared
source scope. `--allow-full-inventory` permits an explicitly requested broader
scan; it does not expand an empty selection automatically.

Request validation errors exit 2, workspace errors exit 1, and a minimum context
that cannot fit exits 3 without partial context. A compact budget failure can
retain a valid canonical receipt and leaves the view destination untouched.
Facts, citations, gaps and static coverage remain qualified; a behavior
requirement needs host verification. Session reuse is an optional Python/MCP
interface with current input revalidation, not a general speedup guarantee.
See [workflow recipes and limits](native-agent-workflow.md).

## Codebase source integration

`llm-wiki doctor --analysis-inputs --format json` checks the installed provider's
Python/helper classification and registered implementation files without
scanning application source, executing code or preparing helpers. Python callers
use `api.get_analysis_input_status(limit=20)`. The report lists bounded relative
paths, reason, omitted counts and the registry-review route; exit 0 means the
census/files are ready and exit 2 means unavailable. This mode is exclusive with
`--capabilities` and explicit `--report-schema` selection. It does not establish
runtime/helper readiness, semantic correctness or producer authority.

The default and `--format text` show a readable summary with the same status,
path and omission counts, corrective route and qualifications. Use `--format
json` for the structured report and its schema; output format does not change
the readiness exit policy or read scope.

Provider source additions require deliberate review of
`services/analysis_contracts.json`: classify presentation/consumer files in the
census and observation changes in their correct producer input lists. Missing
or unclassified inputs retain unavailable analysis. Inventory results expose
`analysis_input_status`; affected canonical task v2 results include it in `work`
and sync-cache misses emit the bounded diagnostic. Compact callers can inspect
the host-owned canonical receipt. Healthy task output retains its existing
shape; diagnostics provide information without changing source/review claims.

For research or indexing systems that need codebase evidence without adopting
the maintained wiki format, prefer the read-only source-adapter commands:

```bash
llm-wiki extract --src-dir <repo> --summary --read-only
llm-wiki context --src-dir <repo> --budget 12000 --format json --focus all --read-only
llm-wiki bootstrap --src-dir <repo> --wiki-dir sources/code_wikis/<source_id> --format json --source-adapter
llm-wiki sync --src-dir <repo> --wiki-dir sources/code_wikis/<source_id> --allow-external-src
llm-wiki lint --src-dir <repo> --wiki-dir sources/code_wikis/<source_id> --allow-external-src
llm-wiki ci-check --src-dir <repo> --wiki-dir sources/code_wikis/<source_id> --allow-external-src --report ci-report.md
```

By default, `--src-dir` must resolve inside the current working directory. For a
trusted source tree outside cwd, pass `--allow-external-src`; explicit
`--paths` are still constrained to the chosen source root and can opt into an
otherwise excluded generated worktree file. `sync`, `lint`, and `ci-check` use
the same opt-in to continue a source-adapter wiki generated by `bootstrap`,
while `--wiki-dir` remains constrained to the runner project.
Explicit output paths such as `--output` and `--report` may be absolute or
outside the project root because they are caller-selected artifacts.

Example `extract --summary` payload:

```json
{
  "schema_version": "llm-wiki-extract/v1",
  "inventory": {
    "models.py": {
      "language": "python",
      "package": "sample",
      "classes": ["User"],
      "functions": ["load_user"]
    }
  }
}
```

Example `context --format json` payload:

```json
{
  "budget": 12000,
  "used": 320,
  "truncated": false,
  "omitted_files": [],
  "downgraded_files": {},
  "bounds": {
    "files": {"total": 1, "returned": 1, "truncated": false}
  },
  "files": {
    "models.py": {
      "priority": "high",
      "detail": "deep",
      "classes": [{"name": "User"}],
      "functions": []
    }
  }
}
```

Example `bootstrap --format json --source-adapter` summary:

```json
{
  "schema_version": "llm-wiki-bootstrap-summary/v1",
  "src_dir": "/path/to/repo",
  "generated_wiki_path": "sources/code_wikis/repo",
  "depth": "full",
  "source_files": 12,
  "classes": 8,
  "functions": 31,
  "docker_files": 1,
  "infrastructure_files": 3,
  "github_actions_files": 0,
  "kubernetes_files": 0,
  "runtime_config_files": 2,
  "runtime_config_by_type": {
    "prometheus": 1,
    "prometheus_rules": 1
  },
  "workflows": 2,
  "cross_references": 14,
  "created_files": ["sources/code_wikis/repo/index.md"],
  "updated_files": [],
  "skipped_files": [],
  "manifest_path": "sources/code_wikis/repo/.llm-wiki-manifest.json",
  "knowledge_path": "sources/code_wikis/repo/.llm-wiki-knowledge.json",
  "knowledge_status": "created",
  "knowledge_schema_version": "llm-wiki-knowledge/v1"
}
```

## `generate-prompt`

Build a sync prompt for IDE agents or for manual review.

```bash
llm-wiki generate-prompt
llm-wiki generate-prompt --print
llm-wiki generate-prompt --change-type feature
llm-wiki generate-prompt --template compact
```

The generated prompt includes change-type guidance. Installed prompt templates
can override the default prompt body. The default prompt asks agents to run
`sync` first, then perform a semantic pass on affected pages before accepting a
lint-clean wiki as complete. LLM Wiki always appends the final repository-policy
handoff: Git-ignored or indeterminate wiki paths remain local-only, while a
nonignored path is merely eligible for a separate commit when the user and
applicable repository rules authorize it. The handoff never force-adds a wiki
or changes ignore/exclude rules.

Prompt templates may use `{wiki_git_disposition}`, `{wiki_git_reason}`,
`{wiki_git_handoff_eligible}`, and `{wiki_git_handoff}` for explanatory prose.
They cannot contain `git add`, `git commit`, or `LLM_WIKI_AUTO_COMMIT`;
application-owned prompt rendering supplies the guarded Git or local handoff.

## `mcp`

Run a local MCP server exposing workspace read-only wiki tools and resources.
Source analysis may prepare bundled helpers in managed caches; it never changes
project dependencies or source/wiki files for setup.

```bash
llm-wiki mcp --wiki-dir docs/llm_wiki --src-dir .
llm-wiki mcp --transport http --host 127.0.0.1 --port 8765
llm-wiki mcp --helper-preparation never
llm-wiki mcp --helper-cache-dir .cache/llm-wiki-helpers
```

MCP defaults to automatic helper preparation for operations that actually need
source extraction. `--helper-preparation never` keeps every request on existing
helpers only, suitable for offline or strictly inert deployments.
`--helper-cache-dir` selects the same helper cache base used by other commands.
Each request binds its own validated helpers; independent requests do not share
a mutable active-helper selection. Preparation failures retain the
`helper-preparation-failed` code and a bounded language/reason diagnostic.

The MCP server exposes registry-backed wiki resources and search across index,
log, entities, modules, workflows, guides, flows, infrastructure, dependencies,
and load order. It also exposes direct page tools including `get_flow(flow_id)` and
`get_architecture_page(page)`, where `page` is `dependencies` or `load-order`.
Use `query_graph({"type": "callers", "value": "run", "limit": 20})` for
bounded graph queries; supported types are `flow_for_entrypoint`,
`data_flow_for_entrypoint`, `callers`, `callees`, `dependency_neighborhood`,
and `pages_for_symbol`. Class lookups support the same source-qualified route as
callables, such as `{"type": "pages_for_symbol", "value": "src/models.py:Item"}`.
The source path and class name must match exactly. Names shared by files and
callable/class collisions remain ambiguous. Repeated class declarations retain
the existing graph's file/name identity. Missing or invalid source routes do not
fall back to another file. Related pages retain their source identity and
existing bounds.
Bounded query collections expose exact
`bounds.<response-path>` totals, returned counts, and truncation. Context
payloads, lint summaries, and status
information report the same canonical surfaces. HTTP mode is intended for local
use and defaults to loopback.

Knowledge-aware MCP clients can call `get_concept`, `related_concepts`, and
`explain_evidence`. These tools use the shared read-only query envelope,
including knowledge availability, exact-match state, totals, returned counts,
and explicit truncation. Their default limit is 20 and externally supplied
limits are capped at 100. Malformed or noncanonical knowledge coordinates fail
before source extraction; valid but absent coordinates return `found: false`.
`get_status` is snapshot-only and never claims that
freshness is current. See
[Native knowledge reads][native-knowledge-api] for the shared
envelope and [MCP tools][native-knowledge-mcp] for adapter
behavior.

## `install` and `plugins`

Install and manage local plugins.

```bash
llm-wiki install ./vendor/my-plugin --yes
llm-wiki install my-catalog-plugin --dry-run
llm-wiki plugins list
llm-wiki plugins validate ./vendor/my-plugin
llm-wiki plugins remove my-plugin
```

Plugin manifests can register extractors, entry-point detectors, diagram styles,
prompt templates, lint rules, and agent skill blocks. Plugin references are
resolved from project-local paths or `.llm-wiki/catalog.json`. Extractor,
lint-rule, entry-point detector, and diagram-style entry points must resolve to
Python files inside the plugin directory; installed entry points are checked
again before runtime import. Each installed plugin is imported as its own
package, so plugins never share module names with each other or with the host
and nothing is added to `sys.path`. Reach a sibling module of the same plugin
with a relative import such as `from . import helpers`; a bare `import helpers`
does not look inside the plugin directory. Extractor components may set `"parallel_safe": true`
to opt into `--jobs` parallel execution; omit it unless the extractor is safe to
run concurrently in a fresh instance.

Prompt templates own task prose but not version-control mutation. Templates
containing Git staging/commit commands or `LLM_WIKI_AUTO_COMMIT` are rejected;
the generated prompt's final repository-policy handoff cannot be replaced by a
plugin.

A tested sample documentation-hooks plugin lives at
`examples/plugins/documentation-hooks` in source checkouts. It can be
inspected or installed like any other local plugin:

```bash
llm-wiki plugins validate examples/plugins/documentation-hooks
llm-wiki install examples/plugins/documentation-hooks --yes
```

Installed packages can export the same bundled sample before installing it:

```bash
llm-wiki plugins samples list
llm-wiki plugins samples export documentation-hooks --dest vendor/documentation-hooks
llm-wiki plugins validate vendor/documentation-hooks
llm-wiki install vendor/documentation-hooks --yes
```

The sample manifest declares `documentation-hooks/worker-tasks`
(`detectors:detect_worker_tasks`) and
`documentation-hooks/brand-flowcharts` (`styles:style_flowcharts`). The
detector only reads the plain inventory it receives and returns task handler
records; the style hook only returns normalized direction, class, and color
hints for generated flowcharts.

An `entrypoint_detector` hook is called with the plain extracted inventory and
returns entry-point records shaped as `{category, file, symbol, label}`. `file`
may be `null` or a relative POSIX inventory path, `label` is optional, and any
plugin-supplied `id` is ignored so core deduplication and stable id assignment
remain authoritative. Detector exceptions or invalid records become warnings in
`extract --deep`, `bootstrap`, and `sync`; built-in detectors still run.

A `diagram_style` hook is called with a plain context object such as
`{"surface": "relationships"}` or `{"surface": "data_flow"}` and may return
only bounded style hints: `direction` (`TB`, `TD`, `BT`, `RL`, or `LR`),
`node_classes` mapping exact generated node labels to non-reserved Mermaid class
identifiers no longer than 64 characters, and `category_colors` mapping those
class names to `#RGB` or `#RRGGBB` colors. Runtime rendering ignores invalid
values and unknown keys, while explicit plugin validation rejects them, so
plugins cannot inject Markdown, labels, hrefs, or raw Mermaid lines. Core
renderers keep labels Unicode-safe and bounded, and validate and percent-encode
relative `click` hrefs.

Data-flow style contexts also include `flow_id`, `category`, and the entry
`symbol` with its original case. Hooks can use `symbol` to match the first
numbered node label, such as `1. HANDLE_TASK`.

These hooks are deterministic local extension contracts over explicit inputs;
they do not perform network discovery and they do not mutate Markdown directly.
They are not a sandbox, though: installing a plugin runs trusted project-local
Python code, so use plugins only from paths you control.

## `team`

Manage shared team policy for prompt defaults, required plugin components, and
generated-wiki conflict handling.

```bash
llm-wiki team init --wiki-dir docs/llm_wiki
llm-wiki team check --src-dir . --wiki-dir docs/llm_wiki
llm-wiki team resolve-conflicts --wiki-dir docs/llm_wiki
llm-wiki team resolve-conflicts --write --wiki-dir docs/llm_wiki
```

When `team check` omits `--wiki-dir`, it uses the directory in
`.llm-wiki/team.json`. An explicit directory must identify the same wiki.
Lint and CI retain their usual directory defaults and reject a mismatch with
configured team policy before extraction.

Required file and directory entries must be canonical relative paths inside
the wiki, using forward slashes. Traversal, absolute paths, and symlinks that
escape the wiki are rejected. The default missing `log.md` obligation produces
one diagnostic. Canonical naming uses deep inventory, collision-safe page
names, supported infrastructure YAML, and validated retained removal records;
unmapped pages still produce naming issues. Team check also accepts `--jobs`,
`--helper-cache-dir`, `--include-tests`, and `--no-plugins` extraction controls.

`resolve-conflicts` resolves conflicts in the wiki after a merge. It takes the
index files of the branch whose last `sync` fits the merged source best, and
combines the texts that people have written in both branches. Without `--write`,
it only lists what it would do. If both branches have changed the same text, the
conflict marks stay around it, and the exit status is 1. Resolve the conflicts in
the source first, and pass its root with `--src-dir`. See
[When you merge branches](automation.md#when-you-merge-branches).

### Wiki ownership

The default `branch` mode lets each branch sync its own generated wiki. Two branches
that both sync change the same index and manifest files, so the second one to
merge conflicts and has to sync again. See
[When you merge branches](automation.md#when-you-merge-branches). A team with
several open pull requests can avoid this by giving the wiki one writer:

```bash
llm-wiki team init --wiki-dir docs/llm_wiki --ownership trunk --writer-branch llm-wiki/refresh
```

This records the following in `.llm-wiki/team.json`. Add the same object by
hand to an existing policy file.

```json
"ownership": {
  "mode": "trunk",
  "trunk": "main",
  "writer_branches": ["llm-wiki/refresh"]
}
```

| Field | Meaning |
| --- | --- |
| `mode` | `branch` (default) or `trunk`. |
| `trunk` | Branch that owns the generated wiki. Defaults to `main`. |
| `writer_branches` | Other branches that may write it, such as the branch of a refresh pull request. |
| `authored_paths` | Wiki-relative paths that people edit and any branch may change. Defaults to `["guides"]`. |

Under trunk ownership:

- A writing `sync` runs only on the trunk or a writer branch. Elsewhere it
  stops before analysis with exit status 2 and changes nothing. A detached
  checkout is not a writer. `sync --dry-run` works on every branch.
- `lint` and `ci-check` on other branches report a stale sync manifest and
  undocumented or stale generated pages as pending refresh, without failing.
  Pass `--require-fresh` on the branch that refreshes the wiki, including when
  its checkout is detached.
- `knowledge git-check --base REF` fails when such a branch changed a
  generated wiki path.

Refresh the wiki from the trunk after each merge, for example from a job
that runs on every push to the trunk. A refresh covers every change merged
since the previous one, so the longer refreshes wait, the larger each one
becomes:

```bash
git switch -C llm-wiki/refresh origin/main
llm-wiki sync --prune-storage --verify --src-dir . --wiki-dir docs/llm_wiki
git add -A docs/llm_wiki
llm-wiki knowledge git-check --wiki-dir docs/llm_wiki --staged
```

`--verify` runs the strict checks on the written wiki in the same run, with
`--require-fresh` applied, and reuses the sync's cached extraction. No
separate preview is needed: a refresh that is too broad stops on its own (see
[Broad refreshes](#broad-refreshes)). Commit the wiki directory on its own and
deliver it through the project's usual review. Until it lands, the wiki on the
trunk describes an earlier commit; freshness reports name the sources that
changed since then.

#### Broad refreshes

A writing sync stops before it changes anything when it would affect more
than 50 source files. Once the manifest records at least 10 source files, it
also stops when it would affect more than 30% of them. Infrastructure sources
and newly created surface pages have the same limits. The limits are fixed
and team policy cannot change them. The sync exits with status 1, counts the
affected files by reason (new, changed, metadata-only, removed, moved,
page-renamed, and files that a newer llm-wiki release regenerates), and
prints a preview command.

Refreshing after each merge keeps most refreshes under these limits. A
refresh can still be broad in three cases: after a merge that touched many
files, after upgrading llm-wiki, or when several merges are refreshed
together, for example at a release cut. Run a broad refresh as a separate,
approved step:

1. Preview it with the command the refusal printed. That is the same sync
   with `--dry-run` and without `--prune-storage`, `--verify` and `--force`.
   For the refresh above:

   ```bash
   llm-wiki sync --dry-run --src-dir . --wiki-dir docs/llm_wiki
   ```

   It lists the planned changes and ends with `requires --force: yes`.
   Nothing is written.
2. Have whoever approves broad writes in your project review that preview.
   llm-wiki never applies `--force` on its own. The preview is not an approval
   token either, because the forced run plans again from the checkout it runs
   in. Run it from the commit that was reviewed.
3. Run the refresh with `--force` added:

   ```bash
   llm-wiki sync --prune-storage --verify --force --src-dir . --wiki-dir docs/llm_wiki
   ```

4. Stage the wiki directory and run `knowledge git-check --staged` as above,
   then commit the result on its own.

The approval can hold up a release, so don't leave the refresh for the
release's closing step. Refresh after each merge, or run the broad refresh
and get its approval before the cut.

Every reader and writer must run a release that knows the `ownership` key.
Older releases reject the policy file.

## `obsidian`

Export and validate an Obsidian-friendly mirror of the canonical wiki.

```bash
llm-wiki obsidian export --wiki-dir docs/llm_wiki --vault-dir ~/Vaults/project
llm-wiki obsidian export --wiki-dir docs/llm_wiki --vault-dir ~/Vaults/project --knowledge-metadata summary
llm-wiki obsidian check --wiki-dir docs/llm_wiki --vault-dir ~/Vaults/project
llm-wiki obsidian install-plugin --vault-dir ~/Vaults/project
```

The mirror adds frontmatter, wikilinks, related links, and sidecar human notes.
Page discovery follows the canonical surface registry, so guides, flows, and
optional architecture pages are mirrored when present. The canonical source of
truth remains `docs/llm_wiki/`; generated mirror output is not edited as an
independent documentation source.

`--knowledge-metadata summary` is an opt-in projection of governed native
identity, lifecycle, evidence, scoped review, machine-check, and snapshot
parity fields. It also renders deterministic typed relationship groups without
running a separate source inventory scan. Only resolved concepts present in
the vault become wikilinks. The default `public-portable` redaction profile is
allowlist-only; use `--knowledge-profile internal` only for a private derived
mirror. See [Safe derived projections][native-knowledge-projections] for the
identity-disclosure, rollback, checker, and authority rules.

## `reference`

Generate versioned command data with `llm-wiki reference cli --format json` or
render it with `--format markdown`. `reference render --input FILE` validates
and renders a saved command contract. Use `llm-wiki reference behavior` for
the installed Python requirement, setup and storage defaults, task behavior
and bundled skill inventory. Add `--input FILE` to render a saved behavior
contract. The [reference-data guide](cli-reference-data.md) covers the Python
APIs and topic bindings for both kinds of reference.

## `docs`

Use `docs impact` for read-only architecture-to-sibling wiki review. Configure
topics, owners and evidence dependencies in `.llm-wiki/publication.json`.
Compare against an accepted basis with `--baseline`, inspect JSON or Markdown
findings, and prepare exact-basis decisions with `docs impact resolve`.
The [sibling wiki guide](sibling-wiki.md) covers source-only setup, manual and
repository-authored topics, accepted review ledgers and the portable CI action.

Use `docs wiki export` to render mapped repository content into a fresh GitHub
wiki candidate. `docs wiki check` verifies its files and current evidence;
`docs wiki review` prepares an exact-artifact review record. The
[candidate guide](sibling-wiki-candidates.md) explains page ownership, assets,
manual-page adoption, receipts and the consumer review workflow.

Use `docs wiki maintain` to give an isolated documentation workspace the
authored pages and findings for selected topics. After independent review
and `docs verify`, `docs wiki patch --format patch` writes the proposed
repository changes to standard output. The [mapped topic guide](sibling-wiki-candidates.md#propose-a-reviewed-edit-to-a-mapped-topic)
shows the author, reviewer and supervisor handoffs.

Prepare and supervise an isolated, agent-driven human-documentation workspace.
This mode does not replace the managed repo-local wiki workflow.

Build a deterministic baseline from a read-only source tree:

```bash
llm-wiki docs prepare \
  --workspace ./project-docs \
  --baseline bootstrap-source \
  --src-dir /path/to/project \
  --allow-external-src \
  --site-name "Project" \
  --audience user,operator \
  --site-format mkdocs \
  --file-friendly
```

Or preserve and classify semantic prose from an existing wiki created by
`llm-wiki` commands and agent skills:

```bash
llm-wiki docs prepare \
  --workspace ./project-docs \
  --baseline existing-wiki \
  --input-wiki-dir /path/to/project/docs/llm_wiki \
  --src-dir /path/to/project \
  --wiki-freshness require-current \
  --allow-external-src \
  --site-name "Project" \
  --audience user,operator
```

The lifecycle is explicit and resumable:

```bash
llm-wiki docs status --workspace ./project-docs --format json
llm-wiki docs packet --workspace ./project-docs --stage wiki-enrichment --format markdown
llm-wiki docs record-result --workspace ./project-docs --result ./wiki-result.json --format json
llm-wiki docs packet --workspace ./project-docs --stage user-docs --format markdown
llm-wiki docs record-result --workspace ./project-docs --result ./user-docs-result.json --format json
llm-wiki docs packet --workspace ./project-docs --stage review --format markdown
llm-wiki docs record-result --workspace ./project-docs --result ./review-result.json --format json
llm-wiki docs export --workspace ./project-docs --format mkdocs --output-format json
llm-wiki docs verify --workspace ./project-docs --format json --no-advance
```

The host must record a valid result after each packet before requesting the
next stage. Results are reconciled against actual wiki diffs, source/input
hashes, and generated ownership. `require-current` fails closed;
`refresh-snapshot` refreshes only the isolated workspace copy while retaining
imported semantic prose; `allow-unverified` permits source-unavailable local
artifacts but cannot claim source-verified publication readiness.

Existing-wiki adoption preserves legacy index-only inputs and pre-native
manifest v4/surface pairs. A markerless v5 manifest with its surface index
remains surface-only. Native snapshots in supported manifest formats (v5–v8)
must include the matching surface and knowledge indexes and all referenced
storage objects. Their hashes and canonical Markdown commitment must validate
together. Adopted v7 and v8 manifests also require the matching maintenance
adoption marker. Orphan, partial, mixed, corrupt, and future
artifact combinations fail closed. The three native JSON artifacts remain
controller-owned in the workspace. After an accepted semantic Markdown edit,
the controller refreshes the native projection and re-anchors generated
ownership before later validation or dispatch; workers never edit or report
those generated files as their own changes.

Generated ownership evidence includes a `coverage` disclosure alongside the
legacy `fingerprints` map. It hashes five root files (manifest, surface,
knowledge, governance and verification) when present, plus generated Markdown
sections. The disclosure also names the ordinary maintenance adoption marker
and immutable manifest objects, knowledge objects, packs, pack indexes and index
pages, which this inventory does not fingerprint or include in root-file rollback.
These roles describe custody;
they do not establish that an artifact exists or has passed validation.
Native readers and the maintenance owner guard retain their separate validation
obligations, including ordinary pending and acknowledged review history.
Workers may not create, change, remove or replace these native paths. The
controller publishes new content-addressed objects through the native writers;
the inventory grants no additional write, deletion or review authority.

Preparation also writes a priority-blind calibration flow census and an
evidence-only current-versus-candidate shadow under `.llm-wiki-docs/evidence/`.
They preserve source citations, detector/language provenance, route,
call/data-flow, boundary-confidence, gap, and dependency evidence without
changing the v1 worklist. Candidate fields remain unevaluated unless a separate
qualified calibration runner supplies a complete policy result; the core never
treats diagnostic family hints as semantic equivalence or a new default.

Run protected calibration only from a fresh controller root outside the source,
both documentation controls, packet outputs, and implementation worktrees. The
paths below assume `/path/to/operator-calibration` is a dedicated operator
directory outside the source and implementation checkout; its controller,
controls, manifests, and pre-created packet directory are siblings. Substitute
equivalent absolute paths on Windows:

```bash
llm-wiki docs calibration prepare \
  --root /path/to/operator-calibration/controller \
  --control-workspace /path/to/operator-calibration/control-a \
  --control-workspace /path/to/operator-calibration/control-b \
  --execution-manifest /path/to/operator-calibration/execution-manifest.json

llm-wiki docs calibration admit \
  --root /path/to/operator-calibration/controller \
  --authority-grant /path/to/operator-calibration/authority-grant.json

llm-wiki docs calibration status \
  --root /path/to/operator-calibration/controller
llm-wiki docs calibration packet \
  --root /path/to/operator-calibration/controller \
  --role intake-a \
  --output /path/to/operator-calibration/packets/intake-a.json
llm-wiki docs calibration dispatch \
  --root /path/to/operator-calibration/controller \
  --role intake-a
llm-wiki docs calibration verify \
  --root /path/to/operator-calibration/controller \
  --no-advance
```

`local_no_egress` is the reference qualification profile. It reads the OCI
runtime, digest-pinned images, entrypoints, limits, and timeouts only from the
frozen manifest, invokes Docker or Podman without a shell, and admits the
cohort only when all required denial probes pass. Persistent worker output is
restricted to one pre-created private result file mounted read-write into an
otherwise read-only container filesystem. A hard file-size limit matches the
frozen result-byte budget, and admission must prove that an over-limit write
and creation of a sibling output are both denied. A host whose runtime,
filesystem sharing, user mapping, or resource-limit implementation cannot
enforce those checks blocks admission; qualification on one host or platform
does not establish it on another. The
`external_authorized` contract is provider-neutral, but a self-asserted
attestation is insufficient: a separately authenticated host broker must
establish the attestation and every imported receipt. No provider credential,
SDK, external-broker adapter, dynamic authenticator loader, or CLI
authenticator selector is included; an embedding host must establish that
same-process trust boundary with
`use_calibration_host_broker_authenticator`.
The strict local execution-manifest and authority-grant templates, including
the prepare-then-bind hash sequence, are in the
[standalone documentation guide](standalone-documentation.md#protected-calibration-admission-and-intake).

Packets are always written to an explicit file and are never printed to
standard output. Run the three intake roles independently, then the verifier;
each role has at most two attempts. `record-result` is reserved for a
separately executed authenticated broker. Local OCI results enter through the
controller-owned `dispatch` path. A successful verification ends at
`INTAKE_FROZEN` with deterministic task-oracle, label-field, and optimizer
contracts that contain no labels, weights, scores, or candidate policy.

For an adopted manifest v4 wiki, `require-current` builds the current
supported-source inventory and compares its path set and hashes with the
imported manifest, along with recorded generation inputs such as OpenAPI. For a
native snapshot, it additionally evaluates the current source,
generation options, inventory policy, and trusted producer commitments
independently of the recorded generation-options hash. An unavailable or failed
live evaluation remains unverified, while a computed source or generation-basis
mismatch is verified stale. Neither can be called current; a policy that permits
continuation keeps the validated snapshot explicitly snapshot-only. These
checks detect supported source files that were added, removed, or changed, but
do not prove semantic completeness, the relevance of unsupported files, or the
accuracy of prior human/LLM prose.

Packets are provider-neutral. The supported Python API can choose
credential-free low-cost runner metadata for `generic-agent` and `handoff`
modes across OpenAI/Codex, OpenAI-compatible, Anthropic, Google Gemini,
Mistral, DeepSeek, Alibaba/Qwen, local/self-hosted, and other providers. The
small v1 family enum represents unlisted publishers as `other`; first-class
publisher/backend/transport bindings are planned but not yet implemented. Both
defaults must be low-cost; configured signals or an explicit user override are
required to use balanced/capability routes. Model
selection remains host-owned: the `llm-wiki` core imports no provider SDK,
calls no model, and never deploys or installs target agent instructions.
Provider families and cost/capability tiers are host-maintained labels, not
native adapters or independently verified pricing. The host must keep them
current and persist any concrete selection receipt separately; the lifecycle
does not prove which runner or model was used.

See [Standalone documentation workspaces](standalone-documentation.md)
for the result schema, trust boundary, skills, Python API, model-policy example,
builder limitations, and troubleshooting.

## `site`

Export and validate a static-site-friendly mirror of the canonical wiki.

```bash
llm-wiki site export --wiki-dir docs/llm_wiki --out-dir site --format mkdocs --profile reference
llm-wiki site export --wiki-dir docs/llm_wiki --out-dir site --format mkdocs --profile user --site-name "Project Docs"
llm-wiki site export --wiki-dir docs/llm_wiki --out-dir site --format mkdocs --profile user --site-name "Project Docs" --file-friendly
llm-wiki site export --wiki-dir docs/llm_wiki --out-dir site --format mkdocs --dry-run --output-format json
llm-wiki site export --wiki-dir docs/llm_wiki --out-dir site --format mkdocs --knowledge-metadata summary
llm-wiki site export --wiki-root sources/code_wikis --out-dir site --format docusaurus
llm-wiki site export --wiki sources/code_wikis/api --wiki sources/code_wikis/web --out-dir site
llm-wiki site check --wiki-dir docs/llm_wiki --out-dir site
llm-wiki site check --wiki-dir docs/llm_wiki --out-dir site --profile user --site-name "Project Docs"
llm-wiki site check --wiki-dir docs/llm_wiki --out-dir site --built-site-dir _site --link-mode http
llm-wiki site check --wiki-dir docs/llm_wiki --out-dir site --built-site-dir _site --link-mode file --profile user --site-name "Project Docs"
llm-wiki site check --wiki-dir docs/llm_wiki --out-dir site --knowledge-metadata summary
llm-wiki site check --wiki-root sources/code_wikis --out-dir site
llm-wiki site check --out-dir site --output-format json
```

`--format` supports `plain`, `mkdocs`, and `docusaurus`; `--output-format`
controls text versus JSON reports. `--wiki-dir` exports or checks one canonical
wiki. `--wiki-root` discovers source wikis from immediate child directories,
and repeated `--wiki` flags select explicit source wiki directories; both hub
modes write each wiki under `<out-dir>/<source_id>/` and generate a top-level
hub `index.md`. MkDocs hub exports group navigation by source ID. Docusaurus
hub exports namespace document IDs by source ID to avoid collisions.
MkDocs exports include safe `llm_wiki` front matter and a generated
`mkdocs.yml` with registry-ordered navigation. `--profile reference` is the
default agent/reference mirror. `--profile user --site-name ...` writes a
concise human landing page, expects guide pages, and moves the exhaustive
generated inventory to `generated-reference.md`; its check adds quality gates
for default site names, missing guides, bloated landing pages, and placeholder
text in primary human docs. Docusaurus exports include Docusaurus front matter
and generated `sidebars.json` metadata. When multiple exported pages share the
same Markdown heading, generated MkDocs and Docusaurus labels include page-id
context such as `agent / ArtifactStore` so static-site navigation remains
unambiguous. Plain exports can add `llm_wiki` front matter with
`--front-matter`.

`--knowledge-metadata summary` enables effective front matter and adds only the
selected safe native projection. It requires committed governed UIDs, rejects
invalid or mixed snapshots, and defaults to `--knowledge-profile
public-portable`. The matching `site check` invocation verifies the exact
source knowledge hash, values, UIDs, successor references, and hub collisions.
The user profile attaches the canonical index concept to
`generated-reference.md`, leaving the human landing page projection-free. See
[Safe derived projections][native-knowledge-projections] for the complete
redaction and compatibility contract.

MkDocs defaults target HTTP hosting. `--file-friendly` is an opt-in MkDocs mode
for direct disk handoffs: it writes `use_directory_urls: false`, a small
MkDocs theme override for file-safe home links, and reports
`distribution_mode: "file"`. After building a site, `site check
--built-site-dir _site --link-mode http|file` validates generated HTML links.
`http` mode accepts MkDocs directory URLs that resolve to `index.html`; `file`
mode requires concrete `.html` targets and reports directory-style links as
hard issues.

Agent-owned usage media should live under the semantic `assets/` surface,
using the mirrored path convention
`assets/<surface>/<page-stem>/<name>.<ext>`. Markdown image embeds and media
links, same-page reference-style images, and raw `<img>`, `<video>`, and
`<source>` tags are recognized for `.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`,
`.svg`, `.mp4`, and `.webm` files; local `srcset` candidates are validated and
mirrored too. `site export` copies every referenced media file that resolves
inside the wiki root, including media kept beside a page outside `assets/`,
and reports asset operations separately from page operations. Symlinked media
that resolves outside the wiki root is warning-visible and is not mirrored.
`site check --built-site-dir` validates built HTML media targets and local
`srcset` candidates in both `http` and `file` link modes.

The service layer also exposes the same pure mirror builder for integrations:

```python
from llm_wiki_cli.services.site_export import export_site_hub, export_site_mirror

report = export_site_mirror(
    wiki_dir="docs/llm_wiki",
    out_dir="site",
    format="mkdocs",
)

hub = export_site_hub(
    wiki_root="sources/code_wikis",
    out_dir="site",
    format="docusaurus",
)
```

The builder copies registry-backed wiki pages in canonical order, preserves
Mermaid fences, rewrites resolvable internal Markdown links to remain local to
the mirror, writes MkDocs config comments that point users at a Mermaid plugin
when diagram rendering is desired, and refuses source/output overlap unless
explicitly allowed. Docusaurus exports also escape MDX-sensitive text outside
code fences and inline code spans while preserving fenced Mermaid diagrams.
Link rewriting and `site check` ignore Markdown-looking links inside fenced code
blocks and backtick code spans, while resolvable live links are rewritten and
broken or unsafe live links remain hard `issues`. `site check` validates the
generated mirror without external builders: missing pages, malformed generated
front matter, metadata mismatches, duplicate Docusaurus document ids, and output
paths outside the mirror are also hard `issues`; mixed mirrors that omit front
matter on some pages emit non-failing `warnings` in JSON and text reports.

## `skills`

List, export, and install the agent skills bundled with the package. Each
skill is a directory holding a `SKILL.md` workflow definition (Claude
Code-compatible frontmatter plus instructions) and optional supporting files.
The bundled workflow catalog includes:

- `agent-docs`: standalone documentation supervisor workflow — record intake
  once, prepare/resume an isolated source or existing-wiki baseline, dispatch
  provider-neutral stage packets, reconcile results, preserve read-only roots,
  and produce a local deployment handoff without installing target
  instructions or committing/deploying for the target.
- `attack-surface`: defensive security-review preparation — prepare
  extractor helpers, run `extract --deep --read-only`, seed required
  coverage from `SECURITY.md`, treat data-flow gaps as unknown surface,
  supplement with a source-level sink scan, and write a prioritized
  `AS-NNN` exposure report that hands suspicious paths to deeper review
  (reconnaissance, not a SAST replacement).
- `dep-audit`: dependency diagnostics triage — consume existing lint,
  ci-check, review JSON, and wiki dependency outputs; classify
  dependency-cycle, undeclared-dependency, and unused-dependency findings;
  verify source evidence before source, manifest, or wiki edits; and report
  deferred items explicitly.
- `dep-vuln-triage`: vulnerable-dependency exposure triage — build a
  per-language dependency inventory with lockfile-resolved versions from the
  deep extract, look up advisories per package, rank hits by import-site
  reachability, and write a severity × reachability `DVT-NNN` report with
  proposed bumps or mitigations; packages without resolved versions are
  reported as unknowns, never safe paths.
- `doc-hub`: the owner of multi-repository hub aggregation — keep every source
  wiki current, freeze the source selection, and export/check the mechanical
  namespaced hub. No durable authored hub-overview surface exists, so it never
  invents cross-repository synthesis or runs a builder/deploy step.
- `doc-review`: documentation review follow-through — start from review JSON,
  branch diffs, patch findings, lint, or sync diagnostics; validate each
  finding against source truth; update semantic wiki/source-doc surfaces; run
  lint/ci-check; and preserve unresolved findings with rationale.
- `impact-analysis`: change blast-radius tracing — run bounded
  `callers`/`callees`/`dependency_neighborhood`/`flow_for_entrypoint` graph
  queries via `context --request` or MCP, map hits to the wiki pages that
  describe them, and emit a docs-to-update checklist in the same
  classification vocabulary `doc-review` uses so its output feeds directly
  into that skill.
- `infra-review`: deployment-surface review — enumerate generated
  Dockerfile/Compose/Kubernetes/GitHub-Actions `infrastructure/` pages,
  apply a checklist for privileged containers, host mounts, exposed ports,
  plaintext secrets, and over-broad Actions permissions, reading raw source
  for the fields (K8s security context, Actions permissions) the generated
  pages don't capture.
- `native-coding`: gather qualified source or committed-wiki evidence for an
  explicitly selected coding workflow, support the authorized change, and
  preserve a validated handoff for resume.
- `onboarding-guide`: persona-scoped navigation narratives — verify the
  wiki is current, rank the flows a newcomer actually hits, write one
  guided-tour page per persona into the agent-owned `guides/` surface with
  links into existing wiki pages, record deferred personas as an explicit
  remainder, and validate with `lint --strict` and a sync re-link pass. This
  authors navigation; it does not establish human completion time, reuse, or
  static/runtime comprehension.
- `publish-docs`: the owner of publication/build handoff — export one wiki or
  consume the checked mirror returned by `doc-hub`, validate the frozen
  selection, run the real mkdocs/docusaurus builder when installed, check the
  build, and hand off (never perform) deployment. Existing multi-wiki callers
  move only their aggregation/export/first-check stage to `doc-hub`; public
  `site` CLI behavior is unchanged.
- `usage-examples`: capture evidence-linked examples for user docs — run
  documented flows in a disposable environment, attach screenshots or
  recordings under `assets/<surface>/<page-stem>/`, validate media links and
  built-site media targets, and defer honestly when capture tooling or runtime
  access is unavailable.
- `user-docs-author`: full user documentation authoring pass — run
  deterministic `sync`/`lint`/`site export --profile user`/`site check`
  evidence first, write only evidence-linked semantic wiki prose such as
  `guides/*.md`, and loop on validation-backed user-site issues without
  editing generated blocks or static-site output directly.
- `wiki-bootstrap`: the first-adoption workflow for an existing codebase —
  prepare extractor helpers, run deterministic `bootstrap --format json`, do
  a centrality-ranked semantic pass on the most central pages, write an
  explicit `bootstrap-remainder.md` record for deferred pages, validate with
  `lint --strict`/`ci-check`, and use a repository-policy-aware local or Git
  handoff.
- `wiki-reference`: a one-hop managed reference router for maintenance,
  canonical surfaces and naming, repository-aware handoff, qualified knowledge
  consumption, context/query selection, durable governance, extractors and
  dependencies, publishing projections, and resource-aware execution. The
  legacy `reference.md` remains only as a compact anchor-compatible index.
- `wiki-semantic-enhance`: resumable standalone semantic-enrichment pass —
  ground or reuse imported LLM prose, complete/defer stable worklist IDs within
  budget, edit only agent-owned semantic surfaces, and return readiness/result
  evidence without changing source, the input wiki, or generated owners.
- `wiki-sync`: the post-change documentation loop — deterministic `sync`, a
  semantic-only prose pass, a `lint --strict` validation loop, and a
  repository-policy-aware handoff. A separate `docs(wiki):` commit is used only
  when the wiki is nonignored and applicable instructions authorize it.

```bash
llm-wiki skills list
llm-wiki skills install                          # configured agent's project skill dir
llm-wiki skills install --skill wiki-sync        # includes wiki-reference automatically
llm-wiki skills export --dest ~/.claude/skills   # personal skills directory
llm-wiki skills export --dest exported --format json
```

`install` writes into the current project's configured agent directory
(`.claude/skills/` for Claude and `.llm-wiki/skills/` for other configured
agents; an unconfigured project keeps the Claude default) and must stay inside
the project root. `export` accepts any destination directory.
Both are idempotent: identical existing files are kept, and files that were
edited locally are never overwritten without `--force` — the run reports
`existing_file_differs` and exits non-zero instead, so local skill
customizations survive package upgrades by default.

On a new project, `init` enables and provisions only the managed
`wiki-reference` tree by default; the other bundled workflows remain explicit
install/export choices. `init --no-skills` records an opt-out and renders the
self-contained `expanded_inline` instructions. Omitting the skills flag on a
later `init` or `upgrade` preserves the stored preference. The opt-out neither
deletes an existing reference tree nor disables read-only knowledge and context
interfaces.

Each repeated `--skill` value is a requested root. The CLI expands those roots
to their complete bundled dependency closure in deterministic dependency-first
order, so selecting a workflow that consumes managed policy automatically
includes and verifies `wiki-reference` at the same destination. JSON reports
use `requested_skills` and `dependency_skills`, text reports label the same two
sets, and `skills` records the effective install/export order. If an included
reference tree has local drift, an ordinary run preserves it, reports the
conflict, and stops before writing its consumers; use `--force` only after
reviewing changes to expected regular files. Unexpected or conflicting entries
remain preserved and keep consumers blocked until they are moved aside.
Explicit `--skill wiki-reference` and all-skills operations remain supported.

When managed references remain enabled, `llm-wiki upgrade` refreshes the
generated agent constraints and the CLI-owned `wiki-reference` policy as one
exact nested tree. This is the deliberate force-refresh path for expected
regular files: a locally edited or missing managed topic is restored even when
the command does not include `--force`. `init` and ordinary `skills install`/`skills export` keep differing regular files
unless their own force behavior is requested. Unexpected, conflicting, or
unsafe entries are always preserved and reported; inspect and back them up,
then move them aside if intended before retrying the reference refresh.
Existing installed workflow-skill copies remain untouched; review local changes
before deliberately refreshing `wiki-sync`, `wiki-bootstrap`, or
`onboarding-guide` with repeated `--skill` options and `--force`.

`init` and `upgrade` verify that managed reference tree before choosing the
schema profile. A verified current tree permits the `compact` profile;
`--no-skills`, an unavailable package, an installation error, or a tree that
is incomplete or preserved with local changes selects the safe
`expanded_inline` profile. The versioned profile marker lives inside the
existing managed-block boundaries, so older installations can still replace
or remove the block. During an agent switch, the destination schema is made
usable before an old managed schema is removed. When managed references are
enabled, the destination reference must also verify current before an exact
unmodified source reference is removed. Opt-out, modified, and incomplete
reference trees remain preserved. User prose and unregistered or source-only
plugin blocks are preserved; blocks owned by installed plugins refresh
independently.

The compact profile keeps a bounded knowledge-first kernel in the always-loaded
block: one qualified packet route with `--knowledge-mode auto`, exact query and
fallback rules, authority and repository handoff boundaries, semantic ownership,
maintenance activation, and direct links to the verified managed topics. The
expanded profile retains the complete inline procedure, so opt-out and recovery
states remain usable without opening a managed topic. Both profiles carry the
same durable repository-content safeguards, and plugin blocks remain separate
from the compact core.

If an interrupted switch leaves two managed agent schemas, `status` reports
the ambiguity instead of choosing one. Its bounded recovery may use
`upgrade --cleanup-source-agent <source>` only after you explicitly select the
target; that option removes the named source's managed schema block and exact
current managed-reference tree only when managed references are enabled and the
target reference verifies current. Opt-out, modified, and incomplete trees are
preserved.

### Managed instruction migration and rollback

The schema profile is selected from live state rather than from a free-form
profile setting. A current exact managed reference selects `compact`; an
explicit opt-out or an unavailable, incomplete, or unverifiable reference
selects `expanded_inline`. Both profiles use knowledge mode `auto` when they
build a qualified packet, and the expanded profile remains a complete inline
procedure when no topic can be opened. The `expanded_inline` renderer remains
supported through at least the next minor compatibility cycle after compact
delivery becomes the default.

`init` and `upgrade` recognize an older unversioned LLM Wiki block when it is
already in the configured agent's current schema path. They replace only that
bounded managed block with a versioned profile: user-authored text outside it
is preserved, and installed plugin components remain inline in their own
separately owned blocks. Use `upgrade`, not `migrate`, for this
instruction-block conversion; `migrate` reconciles the wiki's page layout and
canonical names.

The legacy generic `.agents.md` filename is not relocated automatically.
`init` or `upgrade` creates or refreshes the current `AGENTS.md` schema and
leaves `.agents.md` unchanged as user-owned, manually managed content. Inspect
and copy any user prose you still need before retiring that obsolete file under
your repository's normal policy.

To roll a configured installation back to the self-contained profile, then
move it forward after inspection:

```bash
llm-wiki upgrade --no-skills
llm-wiki status
llm-wiki upgrade --skills
```

That concise sequence intentionally uses the default `docs/llm_wiki` path.
Omitting `--wiki-dir` does not discover a custom path used by an earlier
initialization. For a non-default installation, carry the same existing path
through every lifecycle read and write; for example:

```bash
llm-wiki upgrade --wiki-dir .wiki --no-skills
llm-wiki status --wiki-dir .wiki
llm-wiki upgrade --wiki-dir .wiki --skills
```

The first command persists the opt-out, leaves any existing reference tree in
place, and renders `expanded_inline`. The final command refreshes the managed
tree and returns to `compact` only after exact verification. For a missing or
drifted topic, start with `status`, back up changes you need, remove or move
aside preserved conflicting/extra entries, and rerun `upgrade --skills`,
retaining the same explicit `--wiki-dir` when it is non-default. Reference
recovery does not require or imply `knowledge init`.

Agent relocation uses the same ordering and the same wiki-path rule. Run
`upgrade --agent <target>` with the existing `--wiki-dir` when non-default; the
target schema and its configured destination (`.claude/skills` for Claude,
`.llm-wiki/skills` otherwise) become usable before the source managed block is
removed. If cleanup was interrupted, inspect `status` with that path and use
its exact `--cleanup-source-agent <source>` recovery command. Modified source
references at a distinct obsolete location are not removed, and all
user-authored schema text remains in place for review.

## `metrics`

Show local quality and automation metrics.

```bash
llm-wiki metrics --last 30d
llm-wiki metrics --format json
```

Metrics are stored locally under `.git/llm-wiki-metrics.jsonl` when available.

## `review`

Run a static wiki-aware review of proposed code changes.

```bash
llm-wiki review --base main --head HEAD
llm-wiki review --patch change.patch --format json
llm-wiki review --staged --format impact-json
llm-wiki review --changed-path src/app.py --format impact-markdown
llm-wiki review --base main --head HEAD --format github \
  --impact-output impact.json --summary-output impact.md
```

The review command compares code changes with full-surface wiki coverage and
reports stale or missing documentation risks. Module/entity pages, source-linked
user-flow pages, workflow pages, infrastructure notes, and dependency/load-order
architecture pages all count as relevant review coverage when they describe the
changed code or dependency relationship.

When configured source selection excludes every requested changed path, review
reports that exclusion before deep extraction or unrelated helper requirements.
It distinguishes physical file metadata, selection and an extraction inventory
that was not evaluated. Native impact and wiki accuracy remain unknown; empty
impact arrays do not establish that a change has no effect. The configured
source snapshot is still discovered and captured, so this is not a narrow
filesystem scan. Metadata disclosure is bounded to 100 paths and 32 source-relative
components, with exact omission counts and no excluded file-content reads.

Mixed changes, selected paths and selection-control changes retain the full
inventory and applicable helper requirements. Helpers are never prepared and
source selection is never overridden implicitly. For configured selection,
`impact-json` adds `review_scope` with path states, scope counts and actual
inventory cost; plain review retains its existing JSON envelope and finding
fields. Metadata limitations do not change path admission or extraction bounds.

`impact-json` returns the stable `llm-wiki-impact/v1` payload, with direct
source-to-page mappings, candidate dependency edges and manifests, static
FastAPI operations, findings, limitations, and an impact identity. Equivalent
change inputs against the same checkout produce the same impact. Missing pages
can appear as expected mappings; deleted sources need retained wiki provenance
to identify their former pages. Source details describe the current checkout.
Impact uses built-in extraction with project plugins disabled. Its findings
describe candidate coverage without asserting whether wiki pages were edited
in the patch. Absent sources with no retained mapping keep previous coverage
unknown; they do not produce missing-page regeneration advice.

`impact-markdown` emits a summary capped at 64 KiB and 50 findings. `github`
emits up to 50 escaped warning/notice annotations; omitted counts are explicit.
`--summary-output` and `--impact-output` save the corresponding artifacts.
These reports are advisory and do not make freshness or compatibility claims.

## `api-diff`

Compare two source-contained OpenAPI 3.0 or 3.1 exports:

```bash
llm-wiki api-diff --baseline api/before.json --candidate api/after.json
llm-wiki api-diff --baseline api/before.yaml --candidate api/after.yaml --format markdown
```

The `llm-wiki-api-diff/v1` report identifies both exports and flags known
operation removals, newly required wire inputs or plain body properties, and
removed explicit success responses. Path-placeholder renames and header-name
case changes preserve wire identity. Read-only body fields do not become
required request inputs, including fields reached through local references.
Unresolved references, malformed parameter/body/response evidence, schema
composition, recursion, response ranges, and other narrowing remain advisory.
Nested reference diagnostics apply to their owning operation. Conflicting
inherited definitions of the same header stay advisory instead of introducing
a required-input verdict.
The command reads local JSON/YAML without importing an application, running its build, or
fetching external references. Exit `1` means a declared breaking change; `0`
means compatible or advisory, not a complete compatibility proof.

## `search`

Search a managed wiki through the same ranked service used by MCP `search_wiki`:

```bash
llm-wiki search "source selection" --limit 5 --format json
llm-wiki search "KnowledgeModelError" --kind entities
llm-wiki search "exact phrase" --mode substring
```

Ranked mode keeps exact page IDs, paths and defined symbols ahead of fuzzy
candidates, then weights informative lexical terms, section roles, titles,
paths and bounded inbound-link relevance. The default `ranked` mode and explicit
`ranked-v2` mode use `ranking_version: "llm-wiki-search/lexical-v2"`;
`--mode ranked-v1` explicitly retains the earlier policy. Results include scores, reasons,
snippets, content hashes, a corpus identity, and the ranking version. Stable
path ordering resolves ties. `--mode substring` retains the earlier
case-insensitive substring behavior and page ordering; MCP accepts the same
`mode` option. Ranked searches are limited to 10,000 selected pages and 64 MiB
of UTF-8 content, with 1–100 returned results. Exceeding a corpus limit fails
explicitly; narrow `--kind` or choose a smaller wiki. Search is read-only and
does not require embeddings or a model service.

Lexical-v2 uses approximate English word families for discovery while preserving
literal page and symbol identity checks. Strong matches in diagnostic guide
sections can also surface explicitly linked module/entity pages already in the
captured corpus. These one-hop leads report `linked_evidence` with the guide's
hash, section locator and target path. A link-derived candidate without its own
text match has no fabricated matched-section location; its provenance identifies
linked discovery. Links do not trigger network reads, source indexing or recursive
traversal. Inspect exact source before treating any candidate as an explanation.

The query must contain a non-whitespace character. Nonblank queries retain
their original whitespace, including in substring mode. `--limit` accepts a
positive integer, defaults to 20, and caps the returned results at 100 even when
a larger value is requested. Blank queries and invalid limits exit `2`, leave
stdout empty, and print argument diagnostics to stderr in both output formats.
A valid query with no matches exits `0` with empty results.

JSON responses from both the CLI and MCP name their format
(`schema_version: "llm-wiki-search-result/v1"`) and disclose `mode` (`ranked`,
`ranked-v1`, `ranked-v2` or `substring`), `total`, `returned`, and
`bounds.results`, including truncation.
Ranked scores and provenance remain specific to ranked mode.

Source augmentation and qualification are explicit read choices:

```bash
llm-wiki search "retry failure" --src-dir src --wiki-dir wiki --mode ranked-v2 --include-source
llm-wiki search "retry failure" --src-dir src --wiki-dir wiki --discovery qualified-v1
```

Source indexing requires a valid committed manifest and only reads mapped
module sources inside the selected boundary. Qualified discovery groups the
returned candidates by validated owner and preserves section, omission and
recorded review details. It does not establish live source freshness or approve
prose. Both choices have additional capture/revalidation costs. Select an exact
candidate, inspect its source and qualifiers, and retain missing or contradictory
evidence. See [qualified discovery](native-agent-workflow.md#choose-an-interface).

## `queue`

Select advisory maintenance work for a managed wiki:

```bash
llm-wiki queue --src-dir . --wiki-dir docs/llm_wiki --limit 30
llm-wiki queue --src-dir . --wiki-dir docs/llm_wiki --format json
```

The `llm-wiki-maintenance-queue/v1` report ranks pages using observed source
changes, semantic-work signals, lint severity, reachability from the index,
and source fan-in. Every recommendation explains its score, ownership, and
whether it is actionable or informational. Unknown or incompatible provenance
remains explicit; it is never promoted to confirmed source drift. The queue
reuses existing freshness and worklist evidence, loads no project plugins, and
does not edit pages or change the integrity gate. Prepared helpers are required
for the selected source languages; `--helper-cache-dir` selects their cache.

`--limit` accepts integers from 1 through 1000 inclusive and defaults to 30.
Invalid limits exit `2` before reading the queue inputs, with empty stdout and
an argument diagnostic on stderr in either output format.

The JSON report includes the requested `limit`, `total`, `returned`, and
`omitted`; `returned` equals the number of `items`, and `total` equals
`returned + omitted`. The `limit` field is additive metadata in
`llm-wiki-maintenance-queue/v1`. Consumers should accept additional fields.
The `queue_id` hashes the complete report, including `limit`: identical inputs
and limits give the same identity, while different limits give different
identities even if every item fits. Reports from versions without this field
have different identities. A valid advisory queue exits `0`, including when
there is no recommended work.

The JSON report's `qualification.ordinary_review_custody` describes captured
ordinary-review authority. Its `availability` is `ready`, `partial`,
`unadopted` or `unavailable`; `durable_owner_available` identifies whether
an ordinary-review owner was captured, and `live_evaluation_performed` reports
whether its status was evaluated against live inputs. Partial, unadopted or
unavailable custody does not establish completed review. Even a ready status or
an empty queue leaves `source_prose_correctness` as `not-established`.
Inspect the affected source and semantic prose; use explicit
[ordinary review tracking](maintenance.md) when durable review is needed.
An empty queue does not establish ordinary-review completion.

On a coherent unadopted native wiki, captured source-backed semantic sections
appear as informational coverage gaps, including after sync makes structural
freshness current. Each item's `coverage_gaps` identifies the exact untracked
section; `coverage_gap_bounds` reports omitted details. These candidates need
source/prose inspection and remain untracked even after a prose correction.
Durable pending and acknowledgment history require explicit ordinary-review
adoption.

## `maintenance`

Ordinary review tracking is optional and independent of human governance and
knowledge storage format. Start from a coherent wiki, explicitly adopt, and
retain the complete recovery snapshot outside the source and wiki roots:

```bash
llm-wiki maintenance adopt --src-dir src --wiki-dir wiki --recovery-dir maintenance-recovery
llm-wiki maintenance status --src-dir src --wiki-dir wiki --format json
llm-wiki maintenance status --src-dir src --wiki-dir wiki --snapshot --record-id RECORD_UUID
```

Live status scans the selected sources. To inspect the record named in a
blocked sync, use `--snapshot --record-id RECORD_UUID` to read its recorded
owner and section directly from the wiki.

Adoption makes existing tracked prose unreviewed and preserves authored content.
The marker, maintenance manifest owner and knowledge projections belong to one
committed set. Flat maintenance manifests use v7; `--manifest-format indexed-v8`
explicitly selects bounded manifest storage. Upgrade all readers and writers
before adopting. This does not adopt sharded or packed knowledge automatically.

Review the exact source and semantic section, then run the owning sync after
the last prose edit. Capture current status for the selected record. Save its
non-null `expected_basis` as `basis.json` outside both roots and substitute the
actual record ID and captured state hash:

```bash
llm-wiki maintenance acknowledge --src-dir src --wiki-dir wiki --record-id RECORD_UUID --expected-state-hash STATE_HASH --basis-file basis.json --actor-kind agent --actor-id documentation-agent
```

Stale source, prose or state refuses acknowledgment. A repeated successful
acknowledgment with the same actor/basis is idempotent. Later relevant changes
reopen review, which survives sync and restarts. An agent or ordinary human
actor records operational review; it neither grants human governance approval
nor revives expired governance events. Snapshot status is historical, and
read-only queue/context/MCP operations never acknowledge work.

A missing or corrupt adopted owner needs its matching complete recovery bundle;
sync cannot reconstruct history from projections:

```bash
llm-wiki maintenance recover --wiki-dir wiki --recovery-dir maintenance-recovery/committed --expected-adoption-id ADOPTION_UUID
```

Use the retained adoption ID. Recovery refuses unrelated edits or newer work;
prepared-adoption and captured-preimage retries need their explicit options.
See [ordinary review and recovery](maintenance.md) for exact eligibility and
Python/MCP interfaces.

### Recover new pages from a rejected sync

If sync emits `new_page_recovery`, retain its recovery directory and exact
`expected_journal_hash`. Preview the pages before applying recovery:

```bash
llm-wiki maintenance recover-new-pages --wiki-dir wiki --recovery-dir RECOVERY_DIR --expected-journal-hash JOURNAL_SHA256 --dry-run
```

After reviewing the list, repeat without `--dry-run` to remove only unchanged
Markdown pages created by that rejected operation. Their exact postimages remain
in the recovery directory. Existing prose, source files and committed authority
are not restored or overwritten. Edited/replaced pages, changed selection or
authority, unsafe links, another wiki and altered journals are refused.

Run the original sync again after recovery. This command does not make an
interrupted generation current, repair missing maintenance authority, or replace
the complete adopted recovery route above. Recovery is not atomic across pages:
an I/O failure can leave a partially removed set, with all original postimages
retained for explicit inspection and restoration. A missing or changed candidate
is refused; do not blindly replay or manufacture another journal hash.
Capture is bounded to 10,000 baseline/created-page entries, an 8 MiB journal
and individual postimages, and 64 MiB of postimages per operation. Limits stop
the new write rather than authorize unrecorded pages. Without an original
rejection journal, this command cannot authorize removal of older stranded pages.

## `upgrade`

Refresh framework-managed artifacts in place.

```bash
llm-wiki upgrade
llm-wiki upgrade --agent copilot
llm-wiki upgrade --wiki-dir .wiki
llm-wiki upgrade --no-skills
llm-wiki upgrade --skills
llm-wiki upgrade --agent claude --cleanup-source-agent generic
llm-wiki upgrade --no-quality-hints
llm-wiki upgrade --issue-reporting
llm-wiki upgrade --no-issue-reporting
```

`upgrade` removes unmodified legacy Git hooks and refreshes agent instruction
blocks, wiki directories, plugin skill blocks, and persisted local config. The
legacy `--force` flag remains accepted for compatibility and has no effect on
hook ownership; customized hooks are preserved. The issue-reporting pair explicitly
enables or disables the local agent guidance; without either flag, `upgrade`
preserves the stored preference. Configurations created before this preference
existed default to disabled. For older wiki layouts, `upgrade`
idempotently adds registry-standard directories such as `flows/` and missing
`.gitkeep` files without rewriting existing index, log, semantic pages, or
optional `dependencies.md` / `load-order.md` pages. Run `bootstrap` only for an
untouched new scaffold, or use `sync` for an existing wiki, to generate
user-flow and dependency architecture pages; after upgrading, `site export` and
MCP automatically see any `flows/*.md` pages that exist.

## `migrate`

Reconcile older wiki layouts with current canonical names.

```bash
llm-wiki migrate --dry-run
llm-wiki migrate --chunk-size 50 --plan-chunks
llm-wiki migrate --chunk-size 50 --chunk 1
```

This command migrates canonical wiki pages. To convert an older unversioned
managed instruction block or change its compact/expanded delivery, use
`llm-wiki upgrade` and the lifecycle guidance under [`skills`](cli-reference.md#skills).

## `knowledge`

### Git delivery completeness

```bash
llm-wiki knowledge git-check --wiki-dir wiki
llm-wiki knowledge git-check --wiki-dir wiki --staged
```

The read-only diagnostic follows the validated native snapshot, including
referenced packs, manifest catalogs, governance records, Markdown and assets.
It reports `delivery_state` as `git-eligible`, `local-only`, `mixed` or
`indeterminate`, with counts and bounded ignored-path samples. Effective Git
rules include nested ignores, repository excludes and global excludes. A check
of only the wiki directory and `index.md` cannot establish completeness.

Without `--staged`, a known local-only or mixed state is advisory and exits 0;
inspect `delivery_state` before separately authorized staging. Intentionally
local-only wikis can still pass local integrity checks. With `--staged`, success
requires Git eligibility and every required file in the index with current
content. The active Git index is checked, including a temporary index used for
a partial commit. Unexpected staged governance or maintenance-adoption files
also fail when the validated snapshot requires their absence.
Native and binary bytes must match exactly; Markdown newline
normalization is accepted. Missing, unmerged or mismatched files fail, and an
unavailable or changing snapshot/index is indeterminate. Unreferenced caches
and orphan objects are outside this snapshot check.

The check has the same limits as the store: 1 GiB and 100,000 files. If it cannot
decide, `delivery_state` is `indeterminate`, and `error` says why. For example, it
names a limit with the measured and the allowed number, or a staged object that
is damaged. `sync` makes the same check before it writes, unless Git ignores the
wiki.

With `--base REF`, the command checks a branch against team ownership instead
of inspecting the snapshot:

```bash
llm-wiki knowledge git-check --wiki-dir docs/llm_wiki --base origin/main
llm-wiki knowledge git-check --wiki-dir docs/llm_wiki --base "$BASE_SHA" --branch "$HEAD_BRANCH"
```

It lists the wiki paths changed between the merge base with `REF` and `HEAD`.
Under [trunk ownership](#wiki-ownership) a branch that may not write the wiki
fails when it changed any generated path; authored paths are counted
separately. `--branch` names the branch under evaluation when the checkout is
detached, as in most pull-request jobs. The report uses
`llm-wiki-branch-wiki-check/v1` with `reason` set to
`generated-paths-unchanged`, `generated-paths-changed`, `writer-branch`,
`branch-ownership`, `base-unresolved` or `diff-unavailable`. Only Git metadata
is read, so the check needs no helpers and finishes in seconds. `--base` and
`--staged` are separate checks.

Run the staged gate after authorized staging and before commit or delivery.
Neither command authorizes Git writes, changes ignore rules, force-adds files,
prepares helpers, accesses the network or changes the storage format.

### Coverage and governance

Read eligibility and freshness diagnostics without enabling governance:

```bash
llm-wiki knowledge coverage --wiki-dir wiki
llm-wiki knowledge coverage --src-dir src --wiki-dir wiki --live --format json
```

The default reads the committed snapshot only. `--live` performs source
extraction with prepared helpers; `--source-selection`, `--helper-cache-dir`
and `--allow-external-src` preserve the corresponding source options.
The versioned report separates modeled concepts, intentionally unmodeled
content, actual comparisons and missing/incompatible bases. It is advisory;
`unknown` over all concepts is not a defect rate. Unavailable knowledge has
null counts, while a valid empty model has zeroes. JSON failures leave stdout
empty and emit a safe code/field record on stderr with exit 1; usage errors
retain exit 2. See [coverage diagnostics](native-knowledge.md#coverage-diagnostics).

Initialize durable identity, inspect governance, record explicit lifecycle or
section review events, stage ambiguous moves, and run application-owned pure
verification checkers:

```bash
llm-wiki knowledge init --wiki-dir docs/llm_wiki
llm-wiki knowledge status --wiki-dir docs/llm_wiki
llm-wiki knowledge lifecycle set --wiki-dir docs/llm_wiki \
  --uid UID --state active --actor-kind human --actor-id maintainer \
  --authored-at 2026-07-27T12:00:00Z
llm-wiki knowledge verify --wiki-dir docs/llm_wiki \
  --checker artifact-integrity --checker internal-links
```

Governance mutations support `--dry-run`; actors and event times are explicit.
For move, alias, review, supersession, conflict-resolution, and recovery
details, see [Native knowledge reads][native-knowledge].

## `status`, `release`, `bump`, and `uninstall`

```bash
llm-wiki status
llm-wiki release --stage
llm-wiki bump --patch --stage
llm-wiki uninstall --dry-run
llm-wiki uninstall --remove-wiki
```

`bump` and `release` write validation and staging errors to stderr and exit with
code 1. Successful summaries remain on stdout. Rejected validation requests do
not change version or changelog files.

`status` reports knowledge availability from the committed wiki snapshot. It
does not run source extraction or live freshness evaluation; a ready snapshot
therefore reports freshness as not evaluated rather than current. It also
classifies the live managed lifecycle, including `compact/current`,
`expanded/skills-disabled`, `expanded/reference-unavailable`,
`legacy-expanded`, and `compact/broken`. The schema marker and exact live
reference tree determine health; persisted profile fields explain the last
successful render but cannot make broken files healthy. Recovery guidance is
scoped to the configured agent and keeps read-only knowledge available
independently.

`uninstall` removes project integration artifacts, including an unmodified
workflow created by `install-ci`. A locally modified or unmanaged workflow is
preserved. Exact current managed-reference trees are removable; locally
modified, incomplete, extra-bearing, or unverifiable trees are retained.
Managed schema cleanup completes before reference removal, and both legacy and
profiled blocks use the same ownership boundaries. The command does not
uninstall the CLI itself; remove the Python package separately with
`pip uninstall agent-wiki-cli llm-wiki-engine`.

[native-knowledge]: native-knowledge.md
[native-knowledge-strict]: native-knowledge.md#strict-lint-policy
[native-knowledge-context]: native-knowledge.md#context-filters-and-ranking
[native-knowledge-api]: native-knowledge.md#python-api
[native-knowledge-mcp]: native-knowledge.md#mcp-tools
[native-knowledge-projections]: native-knowledge.md#safe-derived-projections

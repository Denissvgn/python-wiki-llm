# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- `llm-wiki install-ci --profile drift` now installs a working check for pull
  requests. It reports whether the wiki still matches the code: `clean`,
  `drift` or `incomplete`. The workflow from 6.5.0 always reports `incomplete`.
  To replace it, run the command from the
  [guide](docs/automation.md#install-the-read-only-drift-workflow), which
  contains the new commit.
- `sync` warns when a wiki has used 80 % of a limit at which it stops.
  `llm-wiki knowledge storage-check --full` shows how much of each limit a wiki
  uses. See [How large a wiki can get](docs/knowledge-storage.md#how-large-a-wiki-can-get).

### Fixed

- `llm-wiki knowledge git-check --staged` no longer fails for a wiki above
  128 MiB or 20,000 files, or in a repository with very many other files. It now
  has the [limits of the store](docs/knowledge-storage.md#how-large-a-wiki-can-get).
  If it cannot decide, the result contains the message in `error`.
- Python files that import a neighbour by bare name are now linked to it, for
  example in a folder of scripts or in a package below a subfolder such as
  `backend/app`. Before, this only worked when the wiki covered just that
  folder. From the repository root, these files had no callers and no
  dependency links, and their imports were listed as undeclared packages. The
  next `sync` can add links and workflow pages for them. An import that
  several files match is reported as ambiguous.
- `sync` now updates the page of every definition when a file goes away that
  defines the same class more than once, for example in both branches of an
  `if`. Before, only the page of the first definition was marked as stale, or
  removed if the source selection had changed.
- `sync` now updates the description of a property whose setter has no
  docstring. Before, it kept the first description that it had written, as if a
  person had edited it. After the upgrade, run `sync` once before you change
  such a docstring.
- `sync` no longer cuts hand-written text at a line in a code block that looks
  like a heading, such as a comment in a shell script. Before, it dropped the
  rest of a Notes or Behavior section, of an edited Description or of a section
  that you had added to the index.
- `sync` now updates the Description of a module or class if its docstring
  contains a heading, a link, a title underlined with tildes, or a code block
  with a comment, or if you have only added a heading with one or two `#`
  between its paragraphs. Before, it took the text for an edited one and kept
  it. The same happened to a table description with a link or a `|`.
- Text that you edit below a heading from the docstring now stays as long as the
  docstring has that heading. Edited descriptions in a table now stay even if
  the docstring contains the heading of that table, such as `## Methods`.
- `sync` no longer stops with `ambiguous repeated heading` if a Description
  contains a heading such as `## Methods`. It also no longer stops with
  `ambiguous Description cell` because a table lists a name twice and somebody
  has formatted it or added a line above it.
- `sync` no longer stops with `shared-implementation-mismatch` when a docstring
  gets a new heading, or loses a heading or a code block. Before, that depended
  on the names, and every further `sync` stopped as well.
- The first `sync` after an upgrade no longer copies one generated description
  into all rows with the same name, such as several `from` functions in Rust.
- Changing a docstring that contains a code block no longer damages the page.
  Before, `sync` could keep half of the block, which hid the tables below it,
  and every further `sync` added the same tables again.
- `sync` no longer stops when a class or file comes back, when something else
  needs the page name of a former one, or when a file keeps only some of the
  definitions of a class. Your text stays with its class, and the page of a
  former class gets a longer name if necessary. See
  [When code moves](docs/automation.md#when-code-moves).
- If several files have a class with the same name, a page now follows its class
  when the class moves, provided that `sync` can tell which one it is. Before,
  `sync` stopped or left your text behind.
- Your text about a class no longer goes to a different one that has nothing but
  the name in common, such as a new `Config` with other members in another file.
  The new class gets a page of its own. The same applies to a new file with the
  name of an earlier one in another folder.
- If a file defines a class more than once, your text now stays with its
  definition when their order changes. Before, another definition got it.
- `sync` no longer stops with `Review uncertain workflow owner` when a function
  takes over the page name of a workflow that has no page any more, such as
  `_release` after `release`. If the function has only got a new name, so that it
  makes most of the same calls, your Behavior text stays on the page.
- A workflow page keeps its Behavior text when its function moves to another
  file and no other workflow has the same name. Before, `sync` stopped.
- In Go and Rust, `sync` no longer stops when a method with a comment is in
  another file than its type, and you delete or rename it, or the file of the
  type goes and comes back. The page of the type now also follows the comments
  in other files. Before, it kept the old text, as if a person had written it.
  If a page still shows an old text after the upgrade, delete it and run `sync`.
  Descriptions that you have edited on this page go as well.
- The drift check now knows what every `sync` in a pull request has done. Before,
  it could report `drift` or `incomplete` for a current wiki, for example if a
  class changed or appeared in one commit and went in a later one.
- `sync` no longer stops when a page gets a new name while its class changes and
  its Description contains a heading.
- `sync` no longer stops at every second run after a Dockerfile has moved between
  two folders with the same page name, such as `a/b` and `a_b`.
- When a file goes away, `sync` no longer marks the page of a former class in
  another file as stale. This happened if somebody had already deleted a page of
  the first file.
- The page of a former class now links to the page of its module when that gets a
  new name. Before, `lint` reported a broken link that `sync` did not repair.
- The index now keeps sections of yours that start with a single `#`, and those
  with a title that it does not use itself at the moment, such as
  `## Architecture`.

- After a merge of two branches that have both run `sync`, the next `sync` now
  combines the versions of both, however you resolve the conflicts in the wiki.
  So every class and file has one page with the text of either branch. Before,
  `sync` stopped after most of these merges, or text of one branch was gone. See
  [When you merge branches](docs/automation.md#when-you-merge-branches).
- After such a merge, the text on a workflow page now stays with its function,
  even if the page has another name in each branch, or if one branch has given its
  name to another function. If `sync` cannot tell to which function a page belongs,
  it stops and names the page. At the end, it names every text of a branch that is
  not on the page of its function.
- After a merge, a text no longer ends up on the page of a similar class. Git
  could put it there without a conflict.
- `llm-wiki team resolve-conflicts --write` now combines the texts of both
  branches on a page and leaves only those to you that both have changed. Before,
  it could replace both with generated text, and the next `sync` stopped. It also
  keeps the entries of both logs whole, instead of each line only once.

### Security

- The TypeScript extractor helper now installs minimatch 11.0.31, which fixes
  GHSA-p9q2-3w37-w9wr. Because the helper's locked dependencies changed, an
  existing managed helper cache is prepared again on first use.

### Compatibility

- The first `sync` after the upgrade writes every page again and repairs those
  that 6.5.0 has damaged. It keeps hand-written text in the places that the
  [guide](docs/automation.md#what-sync-keeps) lists. With 10 or more source
  files, it needs `--force`.
- Compare the Description of a damaged page with the source, because it can be
  incomplete. To find these pages, run `llm-wiki sync --check --format json`
  before the first `sync`. It lists them with the reason `missing-section` or
  `duplicate-section`.
- A description that 6.5.0 has left outdated looks like an edited one. `sync`
  keeps it, and no check can find it. To renew a page, delete it and run
  `sync`. For a class, delete the page of its module, too.
- If neither a person nor an agent has edited the wiki, you can renew all pages
  instead: run the first `sync` with `--force --no-preserve-semantic`. Do not
  use `--no-preserve-semantic` later. It then leaves outdated descriptions as
  they are, but deletes hand-written text in other places.

## [6.5.0] - 2026-12-18

### Added

- `llm-wiki install-ci --profile drift` installs an optional, read-only
  workflow that verifies which Git revisions a pull request or merge queue
  run would compare against `main`. It is a preview: the workflow reports
  `incomplete` and exits with code 2 even when the revisions are valid, so
  keep it out of required checks. Reinstalling and uninstalling preserve a
  workflow you have edited.

### Changed

- Workflow pages whose names collide now each get their own stable page.
  Before, workflows with the same name in different files shared one page and
  only one of them was kept. The next `sync` moves an affected page, keeps
  its Behavior text and updates links to it. When the previous owner cannot
  be confirmed, `sync` stops and names the page to review. Pages with unique
  names keep their file names.
- TypeScript, JavaScript and Rust sources are extracted together on every
  run instead of being reused file by file from the cache. Repeat runs on
  projects in these languages can take longer. Python and Go still reuse
  unchanged files.
- Deep Rust extraction warns when a project is large enough to be split into
  several batches, because methods are linked to their types only within one
  batch.
- Source discovery is faster on macOS and Linux. Each time `llm-wiki`
  captured the sources or checked that they had not changed, which it also
  does before every wiki write, it resolved the full path of every file under
  the source root twice. It now resolves each directory once and resolves
  only symbolic links in full. Results are unchanged. In one measurement,
  `llm-wiki bootstrap` on a project without a source-selection file took 15%
  less time.

### Fixed

- Renaming or removing an export or method in one TypeScript, JavaScript or
  Rust file no longer leaves the old name in the wiki pages of other files.
- JavaScript modules now list their named, default, aliased, namespace and
  star exports. Private JSDoc types are no longer listed as exports.
- A command declared in `pyproject.toml` is now traced to its function when
  the package lives in a directory such as `src/`.
- Credential redaction now covers the whole value. Before, only the first
  4,096 characters of a longer password or token assignment were removed, and
  the rest stayed visible.
- A project with a symbolic link to one of its own source files can now be
  bootstrapped and synced. `llm-wiki` counted that file once for itself and
  once for each link to it, so the check before every wiki write failed with
  "Source changed after maintenance capture" although no source had changed.
  Each file is now counted once, and a real source edit is still rejected at
  the next write. The "Unsupported sources detected" message no longer
  repeats a linked file.
- On Python 3.11 and 3.12, a symbolic link that leads back to itself inside
  the source tree no longer stops `llm-wiki` with a "Symlink loop" error.
  Such a link is skipped, as it already was on Python 3.13 and later.

## [6.4.0] - 2026-12-12

### Added

- On large repositories, `llm-wiki context` can now reserve more of the
  packet budget for the changed files and their evidence. Use
  `--source-metadata compact` with `--format packet` and an explicit
  `--budget-mode` to replace the full priority and omission lists with a
  summary of at most 1,024 UTF-8 bytes. Full metadata remains the default.
- `llm-wiki context-metadata` exports the full source priorities and omitted
  paths from a saved compact packet. It verifies the source and wiki snapshot
  before writing, so a later change cannot silently alter the export.

## [6.3.0] - 2026-12-09

### Added

- `llm-wiki doctor --storage` reports native storage retention, whether the
  storage audit inspected everything, and the cleanup actions available.

### Fixed

- A forced `sync` removes the generated module pages of deleted source files,
  including pages it had already marked stale. Before, it only deprecated
  them, so `lint --strict` failed and no further sync cleared the failure.
  Authored pages and pages still linked from runbooks are kept, including
  links written over several lines or with different letter case. The log
  lists each removed page.
- `sync` checks the size of the recovery catalog before it writes any wiki
  data. When a large wiki would exceed the catalog's limit, the error names
  the catalog and how to preview cleanup, and the wiki is left unchanged.
  Before, the sync failed with "Recovery catalog exceeds its metadata bound"
  part way through and left page-move data behind.
- A new symbol with the same name as a renamed one no longer blocks `sync`
  with `semantic-section-transfer-unconfirmed`. When the rename is proven,
  the page keeps its maintenance record and review history. When the source
  or authored evidence is ambiguous, the error names the affected record and
  how to retry.
- `knowledge prune-storage` can run in several recoverable batches. A saved
  plan with nothing to remove now directs you to preview the namespace again.
- Both GitHub Action runtime locks include the Markdown parser.

### Security

- The `tokens` extra now requires filelock 4.3.0 or later. That release fixes
  security advisories in its file-locking code, including lock recovery,
  read-write locks and async locks. Installs that add `agent-wiki-cli[tokens]`
  no longer resolve to an affected filelock version.
- The TypeScript extractor helper now installs minimatch 11.0.10, which fixes
  GHSA-3924-r96c-gp9w. Because the helper's locked dependencies changed, an
  existing managed helper cache is prepared again on first use.
- The Rust extractor helper now builds with serde_json 1.0.157, which fixes
  RUSTSEC-2026-0649, RUSTSEC-2026-0650 and RUSTSEC-2026-0659. Because the
  helper's locked dependencies changed, an existing managed Rust helper is
  built again on first use.

## [6.2.0] - 2026-11-29

### Added

- `impact` queries accept `"read": "selected"`, which answers from the
  committed records of the supplied paths instead of validating the whole
  wiki first. On a wiki of about 2,000 concepts an answer takes well under a
  second instead of more than 20 seconds. It lists the same concepts, pages and
  relationships as a full read of the committed snapshot. Concepts carry their
  identity, origin, evidence, verification and lifecycle, but not freshness,
  implementation, maintenance or review records. `knowledge` reports that only
  the returned records were validated. When the storage cannot serve a
  selected read, the request is answered with a full read, and `query.read`
  says which read answered it. The default full read is unchanged.
- `typed` and `impact` queries can page through results that do not fit the
  64 KiB result limit. A request accepts an `offset`, and a result with more
  records carries a `follow_up` whose `request` reads the next page. An impact
  request made with `diff` is followed up with the paths the diff resolved
  to. Before, a caller could not read past the records in the first result.
- `typed` and `impact` queries accept `"projection": "compact"`, which keeps
  each embedded concept's identity, origin, evidence, verification and
  lifecycle and leaves out its freshness, implementation, maintenance and
  review records. A typed edge then takes under 1 KB instead of about 5 KB.
- Team policy can reserve the generated wiki for one writer. Set
  `ownership.mode` to `trunk` in `.llm-wiki/team.json`, or run
  `llm-wiki team init --ownership trunk`, and only the trunk branch and the
  listed writer branches may run a writing `sync`. Other branches keep
  `sync --dry-run`. Branches that never write the wiki cannot conflict on it,
  so parallel pull requests no longer need a sync each. The default,
  `branch`, keeps the earlier behaviour.
- `llm-wiki knowledge git-check --base REF` reports generated wiki paths a
  branch changed since `REF` and fails when a branch that may not write the
  wiki changed any. It reads Git metadata only. `--branch NAME` names the
  branch under evaluation for a detached checkout.
- `lint` and `ci-check` accept `--require-fresh`. Under trunk ownership, a
  branch that may not write the wiki reports a stale sync manifest and
  undocumented or stale generated pages as pending refresh without failing;
  `--require-fresh` restores the failure for the branch that refreshes the
  wiki. Integrity checks stay blocking everywhere.
- `sync --verify` runs the strict checks once on the wiki it just wrote and
  exits with status 1 when they find an issue. The checks reuse the sync's
  cached extraction, so the source is analysed once. One command replaces a
  preview, a sync, a repeat preview and separate `lint`, `ci-check` and
  `team check` runs.
- `llm-wiki knowledge storage-usage` reports the disk space the tool owns for
  a wiki: the committed store, recovery copies, caches and prepared helpers,
  in the wiki, the Git directory and the system temporary directory.
  `--reclaim` previews removing caches, helpers, storage-recovery copies or
  upgrade-recovery copies, and `--apply` deletes them. Recovery copies newer
  than `--older-than-days` (default 7) are kept.
- New storage formats `packed-v4-fine` and `packed-v4-fine-deflate` keep a
  refresh close to what really changed. Links are located within their own
  line and no longer repeat their page's hash, so adding a page does not give
  every later link in `index.md` a new identity, and packs target 128 KiB
  instead of 1 MiB. On this project's wiki, a sync that added one page changed
  about 1% of stored members instead of 53%. The locator finds a member by
  its place in the knowledge tree and reads its byte range from the pack's
  own directory, so index pages change only where the tree itself changed;
  the same sync rewrote about 0.26 MB of index pages instead of all 1.5 MB.
  Catalog nodes are packed apart from records, so a changed parent no longer
  rewrites a pack of unrelated records; a sync that added one module wrote
  103 storage objects instead of 183.
  Adopt with
  `sync --knowledge-format packed-v4-fine-deflate`; the default format is
  unchanged. Every reader and writer must be upgraded first: earlier releases
  refuse such a wiki at the knowledge root. `knowledge migrate` does not
  accept these formats; a writing sync adopts and leaves them.

### Changed

- Indexed manifests (`indexed-v6`, `indexed-v8`) now cut their catalogs where
  the content says so, not every 32 KiB. A source added early in a field no
  longer shifts every later catalog, so a sync leaves most manifest objects
  byte-identical. On this project's wiki a page-creating sync wrote about
  0.14 MB of manifest objects where it wrote 0.7 MB before. Existing readers
  read the result unchanged. The first sync after upgrading rewrites the
  catalogs once, and a wiki holds roughly twice as many, smaller, manifest
  objects.
- Storage cleanup writes no second recovery copy when Git's `HEAD` already
  holds every removed object with the same bytes; restore one with
  `git checkout HEAD -- <path>`. An explicit `--storage-recovery-dir`, or an
  object that is not committed, still gets its copy. This applies to
  `sync --prune-storage` and `knowledge prune-storage --apply`, whose results
  now name the `recovery_source`.
- A writing sync on an adopted wiki also retires completed recovery copies
  that belong to a wiki directory which no longer exists, such as a removed
  worktree, once they are seven days old. Earlier such copies stayed for good
  and kept their shared objects from being collected.

- Bundled workflow skills link the shared `wiki-reference` topics relative to
  their own directory instead of naming `.claude/skills` and
  `.llm-wiki/skills`. The links now resolve from any agent's install
  directory, from a `skills export` destination such as a personal skills
  directory, and from a documentation-run workspace.
- Workflow skills carry a shorter repository preflight and native-knowledge
  note and leave the full rules to `wiki-reference`, which every one of them
  already requires. Rules for `external_agent_docs` runs are stated once per
  skill instead of inside each step.
- Nine skill descriptions lead with the request they answer, so an agent
  matches them to a task more readily. Skill names are unchanged.
- Installed workflow skills keep their earlier text until refreshed. Run
  `llm-wiki skills install --force` with the `--skill` options you use to
  pick up the shorter versions.

### Removed

- `wiki-sync/reference.md` is no longer shipped. Its guidance on unattended
  callers moved into `wiki-sync/SKILL.md`. A copy installed by an earlier
  release is left in place and nothing reads it.

### Fixed

- A wiki committed together with its source is no longer reported as out of
  date. The knowledge records whether the working tree was clean or dirty
  when it was generated, and a sync used to treat a change of that flag alone
  as a wiki change. Committing right after a sync, or leaving an untracked
  file in the checkout, therefore made `sync --dry-run` report a pending
  knowledge and manifest update and made the next sync rewrite them. A sync
  now keeps the recorded revision and state until it has something else to
  write.
- `sync` explains how to proceed when a new declaration maps to the page of a
  retired source member. The "Occupied target has no verified outgoing owner"
  error now names the retired member, the file that declares the new one, and
  the remedy: move the retained page to a tracked history path outside the
  generated wiki, after which sync creates a new page. For a file sync does
  not own, the error says to move or rename it.
- A committed wiki no longer depends on where its checkout lives. The
  sync-analysis record committed to the absolute source path, so a clone at
  another path previewed the knowledge index and manifest as "updated" with
  no source or page change. The first sync with this version rewrites that
  record once.
- A checkout whose remote names no public repository, such as a clone made
  from a local path, keeps the repository identity an earlier sync recorded.
  Before, `sync --dry-run` reported the knowledge index and manifest as
  "updated" for such a clone. Sync prints a "Repository identity" line when
  the checkout and the recorded identity differ, and still records a
  different resolvable identity, such as a fork's.
- The "adopted prior projection is invalid; complete recovery is required"
  error now includes the check that failed, for example the manifest field and
  the validator message. `maintenance status`, `sync --dry-run` and `upgrade`
  all report it, so a maintainer can choose a recovery point without calling
  the validator by hand. When the recorded hashes do not match the stored
  artifacts, the "cannot be used as a repair seed" error names which ones.
- `sync` refuses a manifest that carries a versioned llm-wiki generation
  record it does not recognise, and asks for an upgrade. Before, an older
  version kept such a record while rewriting the pages and mappings it binds,
  which could leave the wiki needing complete recovery. Read-only commands
  are unaffected.
- A documentation query result that exceeds the 64 KiB result limit returns
  the leading records that fit instead of none. Before, a `typed` query for a
  module with more than about ten importers, or an `impact` query over a few
  large modules, came back with no edges or rows. Each record list keeps the
  same number of leading records in its usual order, and its bound reports
  how many were returned. A result is marked omitted only when not even its
  header fits, and an omitted `impact` result still lists `concepts`,
  `impacted_paths` and `limitations`.
- An invalid `source_policy` in a documentation query is now reported against
  that field instead of the whole request.

## [6.1.1] - 2026-11-25

### Fixed

- A wiki in a linked Git worktree or a submodule keeps its locks and recovery
  journals in that checkout's own Git directory. Before, the search ignored
  the checkout's `.git` file and used the `.git` directory of an enclosing
  repository, so lock files could be written into an unrelated repository and
  a worktree nested in its main checkout shared one lock with it. A `.git`
  file is followed only when the Git directory it names refers back to the
  checkout; otherwise the wiki directory holds the locks, as it does outside
  Git. A bootstrap interrupted in a linked worktree by an earlier release
  remains recoverable. Do not run this release and an earlier one against the
  same linked worktree at the same time: they use different lock files.
- A sync in a clean linked worktree records the working tree as `clean`, and
  a later `sync --dry-run` on the committed wiki reports no changes. Before,
  the first sync in a new worktree created its lock files inside the wiki
  directory and then counted them as uncommitted changes, so it recorded
  `dirty` and every later preview reported changed knowledge objects. Lock
  files that a wiki keeps in its own directory no longer count as changes.
  A wiki already committed with a `dirty` record is corrected by its next
  sync.
- `llm-wiki sync --dry-run` and the sync that follows it record the same
  `sync-analysis` commitment for the same inputs. Before, a file read from
  the extraction cache and the same file extracted in the current run could
  list keyword-derived entries, such as unresolved `FastAPI(...)` settings,
  in different orders, so the two runs disagreed and the sync rewrote
  knowledge objects whose content had not changed. The first sync after
  upgrading may update this commitment once.
- `sync --retire-missing-source` now accepts pages with CRLF line endings,
  for example from git `core.autocrlf=true` or a Windows editor. It used to
  refuse them, saying the page had "no exact Markdown preimage in the
  authenticated predecessor". The predecessor commits to the page text as
  sync reads it, with newlines normalized, so enrollment now compares that
  text. Retirement then writes the marked page with LF line endings. Later
  custody checks and `--release-historical-page` still require those exact
  bytes, so line endings changed after enrollment or after a release preview
  are still refused.

## [6.1.0] - 2026-11-24

### Added

- Sync can retain the original module and entity pages of explicitly selected
  missing source files. The index lists their historical location and the native
  record retains the original source, page and producer commitments. A
  digest-bound release returns selected pages to ordinary ownership checks
  and preserves their historical evidence. Legacy migration, optional surface
  initialization and managed upgrade require prior release of enrolled pages.
- The source-analysis producer and native validator identities now include
  their historical enrollment, release and evidence-check components. A producer change can leave current structural evidence
  unknown while a separately validated predecessor remains available.

### Fixed

- A sync preview in a wiki with adopted maintenance now fails if a page
  that a source move hands to a new owner changes while the preview runs,
  instead of reporting a plan built from text that is no longer there.
  `sync --dry-run` prints its plan, and an engine host receives its message
  events, only after the preview has been validated.
- When same-named declarations gain separate pages, maintenance keeps the
  transferred record and its history. A new record requires captured source
  and prose for its current owner.
  Coverage lists new sections as untracked until a sync captures both and
  registers them. Existing records retain their identity when a basis is missing.

## [6.0.0] - 2026-11-23

### Added

- `llm_wiki_engine.Engine` runs with no `llm_wiki_cli` code: it applies a
  host, a domain pack, validators, kinds and integrations to each operation
  and reports engine events, like `llm_wiki_cli.engine.Engine`, but never
  prepares helpers and serves no publication targets. Importing it loads no
  application code. `Engine.bootstrap()`, `Engine.sync()` and `Engine.lint()`
  (`llm_wiki_engine.wiki_operations`) run a wiki through the pack alone: the
  pack's classifier and in-process extractors read the sources, its page
  namer and renderer write module and entity pages, and the engine writes
  `index.md`, `log.md` and the sync manifest. Sync keeps each page's reviewed
  `Description` and retires pages of removed sources; lint reports missing,
  unowned and stale pages and broken links.
- `llm_wiki_engine.pack_interfaces` now holds a `DomainPack` that needs no
  application parts: by default it names pages with `StemPageNamer`, writes
  the built-in Markdown with `BuiltInPageRenderer`, relates no sources
  (`NoContextSource`), serves no references and prepares no helpers. Its
  `using_pack()` and `active_pack()` choose the pack for a block of code.
  `llm_wiki_cli`'s `DomainPack`, `StemPageNamer` and `BuiltInPageRenderer`
  are subclasses that keep today's code-documentation defaults, so packs
  describe themselves exactly as before.
- Engines in one process can use different knowledge-core providers. An
  `IntegrationSet` names providers for some capabilities; a `DomainPack`
  carries one (`integrations`, `with_integrations()`), and
  `Engine(integrations=...)` adds its own on top of the pack's. Each engine
  call resolves capabilities through its set first, so two engines never
  see each other's providers. A set built with `inherit=False` uses only
  the providers it names and never falls back to the process-wide ones.
  `llm_wiki_engine.integrations.using_integrations()` applies a set to a
  block of code outside an engine.

- `llm_wiki_engine.context_packet.validate_context_packet()` takes
  `accepted_generators` to admit packets from producers other than
  `agent-wiki-cli`. Without it, only `agent-wiki-cli` packets validate, as
  before (`DEFAULT_ACCEPTED_GENERATORS`).
- `llm_wiki_engine.layout.DEFAULT_LAYOUT` names every file and directory the
  knowledge core keeps on disk (the wiki directory, the sync manifest, the
  knowledge index and store, the surface index, governance and lock files,
  the maintenance adoption record, the verification receipt, page-move
  recovery and circuit breaker state). The existing name constants are
  taken from it; the names themselves are unchanged.

### Changed

- The domain pack interfaces (`SourceClassifier`, `PageNamer`,
  `PageRenderer`, `ContextSource`, `HelperToolchain`), the page request
  types, `ExtensionSourceClassifier` and `NoHelperToolchain` now live in
  `llm_wiki_engine.pack_interfaces`. They stay importable from
  `llm_wiki_cli.services.domain_pack` and `llm_wiki_cli.engine`, but a pack
  description now names `ExtensionSourceClassifier` and `NoHelperToolchain`
  by their engine module.
- The Qualified Context Packet format moves to `llm_wiki_engine.context_packet`,
  together with `context_response_format`, `context_budget_format` and the
  implementation summary check (`llm_wiki_engine.implementation_summary`).
  Validating a packet now loads no `llm_wiki_cli` code. The
  `llm_wiki_cli.services` paths of the three modules still work and raise a
  `DeprecationWarning` naming the engine path. The packet builder names
  `context_packet` re-exports come from the new `packet_builders` integration,
  which `llm_wiki_cli` provides.
- `task_contract`, `search_service` and `sync_transition_execution` move to
  `llm_wiki_engine`; their `llm_wiki_cli.services` paths are deprecated
  aliases. The documentation query request checks (`DocumentationQueryError`,
  the limit, coordinate and supplied-path normalizers and the live
  source-selection check) now live in `llm_wiki_engine.query_request_format`,
  and `SyncOwnershipError` and `PageTransitionError` in
  `llm_wiki_engine.sync_ownership`. All stay importable from their previous
  modules as the same objects.
- `TokenCounter` and `EstimatedCounter` now live in
  `llm_wiki_engine.token_counters` and stay importable from
  `llm_wiki_cli.services.token_counting`, which keeps `LocalTokenizerCounter`
  (it needs the optional `tokenizers` package; a host passes it in as the
  counter).
- `llm_wiki_engine.integrations.provided()` reports the providers in effect
  where it is called, including an active `IntegrationSet`;
  `integrations.defaults()` reports the process-wide ones.

### Removed

- The 85 `llm_wiki_cli.services.<module>` aliases of engine modules that
  have raised a `DeprecationWarning` since 5.0.0 are removed. Import those
  modules from `llm_wiki_engine.<module>` instead. The aliases added after
  5.0.0 (`context_packet`, `context_response_format`, `context_budget_format`,
  `search_service`, `sync_transition_execution` and `task_contract`) still
  work and warn.

### Fixed

- The knowledge health and full integrity GitHub Actions now install their
  runtime dependencies from a hash-pinned `requirements.txt` beside each
  action (matching `release/validation-requirements.txt`) and run on
  Python 3.13.18. A new
  PyYAML or Python patch release therefore no longer makes infrastructure
  pages of a wiki captured with the locked versions read as
  basis-incompatible, which failed strict health.
- `llm-wiki sync --dry-run` no longer stops with "Unresolved maintenance
  transfer prevents publication: previous-semantic-preimage-unavailable" in a
  wiki with adopted maintenance when a module moved, was renamed or was
  split. A dry run now reads the pages it would hand to a new owner from the
  unchanged wiki, as a writing sync captures them before it writes. A dry
  run also no longer counts a deleted page it would recreate as both present
  and absent. A transfer that cannot be verified, for example because the
  maintained page was deleted, is still refused by both, and the error names
  the affected pages.
- A writing sync in a wiki with adopted maintenance no longer leaves
  rewritten pages next to the previous manifest when it is refused while
  planning knowledge. It first runs the same sync on a staged copy of the
  wiki and writes nothing if that is refused. This adds one staged pass to
  each such sync.
- A wiki page whose bytes are neither UTF-8 nor Windows-1252 now stops sync
  (and other readers) with an error that names the page, the byte and its
  offset and says how to repair it, instead of a bare codec error.

## [5.0.0] - 2026-11-19

### Added

- `llm_wiki_cli.engine` embeds wiki operations in another application. An
  `Engine` runs each call against a `Host` that supplies processes,
  environment, working directory, clock and output streams; `NoProcessHost`
  refuses subprocesses, and helper preparation stays off unless granted.
  The date bootstrap and sync write to the wiki log comes from the host's
  calendar (`Host.today()`).
- `api.sync_wiki()` and `Engine.sync()` run an incremental sync without the
  CLI. The API call is silent and returns a `SyncOutcome` with page counts;
  `Engine.sync()` writes progress to the host's streams. Source plugins load
  through the API only with `trust_source_plugins=True`.
- `api.lint_wiki()` and `Engine.lint()` run lint without the CLI. The API
  call is silent and returns the JSON-ready lint report; `Engine.lint()`
  returns the report object. A failing lint is a result, not an exception.
  `Engine.bootstrap()` runs a first-use bootstrap the same way.
- `api.migrate_wiki()` and `Engine.migrate()` run a legacy wiki migration,
  including chunked migration, without the CLI and return a `MigrateOutcome`
  with page totals. Migration archive names use the host's clock.
- `Engine.upgrade()` refreshes the managed agent schema, skills and wiki
  layout from an `UpgradeRequest` and returns an `UpgradeOutcome`; stops
  raise `UpgradeError` instead of exiting.
- A `Host` built with `events=` receives an `EngineEvent` for each engine
  use case: `operation.started`, one `message` per line written to the host's
  streams, then `operation.finished` with the JSON-ready result or
  `operation.failed` with the error. Events of one call share an
  `operation_id`, so one event sink can serve several engines.
- Knowledge index validation runs through a `ValidatorRegistry`. An embedding
  application can add a `ModelValidator` with `with_validator()` and pass the
  registry as `Engine(validators=...)`; earlier validation results are not
  reused under a different registry.
- A `KindRegistry` declares the custom concept, relationship and typed-graph
  edge kinds (`namespace/name`) a knowledge index may use. A declared concept
  kind names the page kinds it may appear on and can be document-only;
  `rejecting_undeclared()` refuses custom kinds the registry does not
  declare. Pass it as `Engine(kinds=...)`. By default every qualified custom
  kind is still accepted, and page kinds stay those of the knowledge format.
- A `DomainPack` decides which repository files are sources, how generated
  module and entity pages are named, how every generated page is written,
  and what budgeted context shows. A pack combines a
  `SourceClassifier` (for example an `ExtensionSourceClassifier` mapping
  source kinds to file extensions) with a `PageNamer` (by default
  `StemPageNamer`, today's names) and a `PageRenderer` that writes the
  Markdown of generated pages. Subclass `BuiltInPageRenderer` to adjust
  today's pages: each `ModulePageRequest` or `EntityPageRequest` carries the
  source data and the built-in Markdown, and a `PageRequest` does the same
  for the index, workflow, flow, infrastructure, API contract, dependency
  and load-order pages. Sync keeps what people wrote in each page kind's
  reviewed sections (`Description` and table description cells on module
  and entity pages, `Behavior` on workflows and flows, `Notes` on
  infrastructure, API contract, dependency and load-order pages, custom
  index sections) and takes the rest of the page from the renderer. A
  `ContextSource` decides which sources are
  related to a changed one and what budgeted context shows of each source
  at each detail level; `CodeContextSource` keeps today's import neighbors
  and class/function entries. Qualified context packets, and task context
  that seals them, refuse a replaced context source because their policy
  names the built-in ranking. Pass a pack as `Engine(pack=...)`; built-in
  extractors only read the files the pack classifies for their language.
  `CODE_DOCS_PACK` is the default and keeps current behavior.
- Domain packs contribute the reference providers a publication policy may
  declare (`DomainPack.reference_providers`). A `ReferenceProvider` serves one
  `kind`: it reads a repository JSON file (`reads_file`, configuration
  `{"kind", "path"}`) or captures its contract from the installation,
  normalizes the selectors topics use to depend on part of it, checks stored
  contracts and commits the selected part. The code-documentation pack keeps
  `llm-wiki-cli`, `llm-wiki-behavior` and `contract-file`; add more with
  `DomainPack.with_reference_provider()`. Custom providers change the
  candidate provider fingerprint. Existing policies and evidence are
  unchanged.
- Engine events and capabilities are published formats.
  `EngineEvent.to_dict()` writes `llm-wiki-engine-event/v1` and
  `Engine.capabilities()` returns `llm-wiki-engine-capabilities/v1`; both
  carry a `schema_version` and ship JSON Schemas
  (`llm-wiki-engine-event-v1.schema.json`,
  `llm-wiki-engine-capabilities-v1.schema.json`). `validate_engine_event()`
  and `EngineEvent.from_dict()` check and read serialized events. Shared
  conformance cases for each format (`schemas/conformance/*.cases.json`,
  format `llm-wiki-conformance-cases/v1`) list valid and invalid documents
  so tools in any language can test their own validators.
- Qualified context packets have JSON Schemas:
  `llm-wiki-qualified-context-packet-v1.schema.json` and
  `llm-wiki-qualified-context-packet-v2.schema.json`. They describe the
  packet structure; the canonical encoding, the `packet_id` digest, the path
  policy receipt and cross-field consistency still need
  `validate_context_packet`. Their conformance cases mark documents that
  only those checks reject (`schema_valid: true`, `valid: false`).
- Responses to `llm-wiki-context/v1` and `llm-wiki-context/v2` requests have
  JSON Schemas: `llm-wiki-context-response-v1.schema.json` and
  `llm-wiki-context-response-v2.schema.json`. Each covers the successful
  budgeted context, which is the body a qualified packet carries as
  `response`, and the error envelopes. `validate_context_response()` in
  `llm_wiki_cli.engine` also checks what a schema cannot: the response
  fields form a normalized request, `used_tokens` stays within the budget,
  and version 2 knowledge follows the native selection rules.
- Documentation query results and wiki search results have JSON Schemas:
  `llm-wiki-documentation-query-v1.schema.json` and
  `llm-wiki-search-result-v1.schema.json`. The query schema covers the
  shared envelope of every `llm-wiki query` operation and the type of each
  payload field; the search schema covers each search mode.
  `validate_documentation_query_result()` and `validate_search_result()` in
  `llm_wiki_cli.engine` also check the bound arithmetic a schema cannot.
- The wiki surface index (`.llm-wiki-surface.json`) has a JSON Schema:
  `llm-wiki-surface-index-v1.schema.json`. `validate_surface_index()` in
  `llm_wiki_cli.engine` also checks what a schema cannot: each page's path
  and MCP URI follow from its kind and id, pages are in canonical order,
  links and assets name indexed pages, counts match what they count, and
  flows describe exactly the indexed flow pages.
- `extract` output has a JSON Schema: `llm-wiki-extract-v1.schema.json`. The
  format is additive, so file records and analysis blocks accept fields the
  schema does not list; `data_flow_details` is strict. `validate_extract_payload()`
  in `llm_wiki_cli.engine` also checks that the `--deep` blocks appear
  together, data flows follow the entry points, symbol lists are all names
  (`--summary`) or all records, and `data_flow_details` agrees with the rest
  of the payload.
- `maintenance status` output has a JSON Schema:
  `llm-wiki-maintenance-status-v1.schema.json`, covering the per-page form
  documentation queries embed. `validate_maintenance_status()` in
  `llm_wiki_cli.engine` also checks that availability and evaluation match the
  analysis scope, bounds count what they bound, each record's qualification
  follows from what was evaluated, and a per-page summary counts its records.
- `queue` output has a JSON Schema: `llm-wiki-maintenance-queue-v1.schema.json`.
  The format is additive, so consumers accept fields the schema does not list.
  `validate_maintenance_queue()` in `llm_wiki_cli.engine` also checks that
  counts add up, items are ranked by score and each score is the sum of its
  reasons, review details count what they list, and `queue_id` hashes the
  rest of the report.
- The maintenance ledger schemas (`llm-wiki-maintenance-adoption`, `-state`,
  `-event`, `-basis`, `-binding` and `-record-binding`, all v1) have
  conformance cases. Cases with `schema_valid: true` and `valid: false` cover
  what only the ledger enforces: adoption and record ids are canonical
  UUIDv4, source paths are relative and owners are dotted identifiers,
  section locators point into their page, record projections count the
  records they list, and a state's records, observations, acknowledgments and
  bases agree with each other.
- Responses to `llm-wiki-context/v3` (budgeted context) requests have a JSON
  Schema: `llm-wiki-context-response-v3.schema.json`. It covers the JSON and
  packet envelopes, the JSON block that opens Markdown output, the
  invalid-request envelope and the `cannot-fit` refusal with its diagnostics.
  The embedded body is a version 2 context response or a version 2 qualified
  packet, with the same definitions as those schemas.
  `validate_budgeted_context_response()` in `llm_wiki_cli.engine` checks the
  document on its own: usage stays within the budget (and a refused candidate
  exceeds it), exact compliance follows the mode, change paths are portable,
  sorted and hashed into `paths_id`, refusal counts agree, and the embedded
  context or packet passes its own checks. Binding `request_id` to a request
  and recounting the text still needs the request and the counter
  (`validate_budgeted_context()`). A failure to provide required knowledge is
  still reported with the version 2 error envelope.
- A domain pack can extract source kinds of its own:
  `DomainPack.extractors` maps each kind its classifier declares to a
  `"module:attribute"` entry point the host can import (also
  `DomainPack.with_extractor()`). The extractor receives the files the pack
  classified for that kind. Together with a classifier, renderer, context
  source and `NoHelperToolchain`, a pack can document non-code sources, such
  as a folder of notes, through bootstrap, sync, lint, search and context.
- A domain pack's `HelperToolchain` names the analysis helpers a source tree
  needs and prepares them before extraction. The code-documentation pack uses
  `BundledHelperToolchain` (today's bundled helpers and helper cache);
  `NoHelperToolchain` prepares none. Replace it with
  `DomainPack.with_helper_toolchain()`.
- A `PublicationTarget` serves one `target.kind` of a publication policy:
  it validates repository names, prepares each owned page for publishing
  and checks the composed candidate tree. `GitHubWikiTarget`
  (`"github-wiki"`) is built in. Add targets with
  `PublicationTargetRegistry.with_target()` and pass the registry as
  `Engine(publication_targets=...)`; a policy may then name the new kind.
  A candidate prepared with custom targets has a different provider
  fingerprint, so it is only rechecked and delivered under the same
  targets. Candidates and deliveries to a GitHub wiki are unchanged.

### Changed

- The standard-library-only core of the engine is now its own distribution,
  `llm-wiki-engine` (import package `llm_wiki_engine`), and `agent-wiki-cli`
  pins its exact version. Both are released together under the same version
  number, and each release publishes both. It holds canonical JSON encodings
  and digests, the host boundary, path and request validation, guarded
  filesystem writes and wiki file I/O, path, ignore-file and source-selection
  rules, protected-artifact checks, the knowledge graph and evidence
  vocabularies, the knowledge store (model, index, governance, packed
  storage, the sync manifest, maintenance state and recovery, freshness,
  consumption and verification), analysis-compatibility records, wiki
  surface, media and surface-index rules, search ranking and the
  published-format validators. The store borrows what depends on source
  analysis (implementation evidence, source snapshots, the active domain pack
  and a few issued state types) through `llm_wiki_engine.integrations`;
  `agent-wiki-cli` provides them once `llm_wiki_cli` is imported, and an
  operation that needs a missing provider fails with `IntegrationUnavailable`. `pip install agent-wiki-cli` installs it
  automatically; a source checkout installs it from `src/`
  (`pip install ./src .`). The old `llm_wiki_cli.services.<module>` import
  paths for the moved modules remain as aliases of the same modules, so
  existing imports and patches keep working; they are deprecated (see
  Deprecated). Classes from these modules
  now report `llm_wiki_engine.<module>` as their `__module__`.
- Wiki search results name their format: `llm-wiki search --format json`,
  MCP `search_wiki` and `api.search_wiki()` return
  `"schema_version": "llm-wiki-search-result/v1"`. The other fields are
  unchanged.
- A Python module whose whole body redirects itself
  (`sys.modules[__name__] = impl`) still counts as an alias, not a module of
  its own, when it first announces its deprecation with one literal
  `warnings.warn(..., DeprecationWarning)` or `PendingDeprecationWarning`
  call. Such a shim gets no wiki page, like any other alias.
- Bundled analysis helpers are built, probed and run through the engine's
  host. Under a `NoProcessHost` a helper is reported as unavailable instead
  of being started. Changed-file selection for context asks the host for Git
  as well; without it, no files count as changed.
- Checking a qualified context packet's format no longer loads the source
  analyzers or the packet builders. `services.context_packet` now holds only
  the packet wire format and `validate_context_packet`, and the new
  `services.context_request_format` holds the context, budget and
  change-selection request checks. Building and reconciling packets moved to
  `services.context_packet_builder`; the builder names stay importable from
  `services.context_packet`, and the moved request checks from their old
  modules.
- `llm-wiki reference cli` and `api.get_cli_contract()` describe the CLI
  without loading command implementations or the Python API. Custom option
  types and actions in the contract are now named under
  `llm_wiki_cli.cli_declarations` instead of `llm_wiki_cli.cli`, so contracts
  saved by earlier versions have a different `contract_id`.
- **Breaking for plugin authors:** each installed plugin is imported as its
  own package instead of being added to `sys.path`. Plugins can now reuse
  module names already taken by other plugins or by the host, but a plugin
  module that imports a sibling by bare name (`import helpers`) must switch
  to a relative import (`from . import helpers`). The unused
  `plugins.activate_plugin_paths()` helper is removed.

### Deprecated

- The `llm_wiki_cli.services.<module>` import paths of modules that moved to
  `llm-wiki-engine` now raise a `DeprecationWarning` naming the
  `llm_wiki_engine.<module>` path to use instead. They still return the same
  module object and will be removed in a future release.

### Fixed

- When sync kept a hand-written entity or module description, it wrote the
  page without its final newline and then rewrote it to restore it, so the
  wiki log could count the page as updated twice.
- `llm-wiki sync`, `api.sync_wiki()` and `Engine.sync()` now reject a
  `--src-dir` that does not exist or is not a directory before reading the
  wiki. Before, sync treated every page as removed, marked them stale and
  rewrote the index and log, then failed with a misleading "directory changed
  during missing-source confirmation" error.
- `llm-wiki sync` no longer stops when a documented Python module becomes a
  static self-module alias (`sys.modules[__name__] = impl`). The built-in
  parser's alias classification now retires the module like a removed
  source: classes that moved to another module keep their pages and authored
  text, and the old module page is marked stale for audit. Parse failures and
  unreported or unavailable outcomes still stop sync.
- `llm-wiki sync` no longer stops with "Occupied target has no verified
  outgoing owner" when a Python module moves to another directory under the
  same page name, with or without an alias left at the old path. The moved
  module now continues its existing page, keeping authored text, instead of
  the old page being marked stale.
- The same applies to classes whose name another module also uses. Their
  pages carry the module's name (`model_Draft`), so sync could not match the
  move by class name and stopped with the same error. A class that moves
  with its module now keeps its page and authored text.

## [4.1.1] - 2026-11-13

### Fixed

- Retired source members retain their historical evidence without making doctor
  report stale current structure. Coverage counts them as unmodeled, and normal
  freshness checks resume when the declaration returns.
- Wiki candidate preparation continues to reject retained source history as a
  current publication baseline, with guidance to preserve it separately.

## [4.1.0] - 2026-11-11

### Added

- GitHub wiki candidates render explicitly mapped Markdown and assets into a
  portable, reviewable snapshot. Source-only projects and existing native wikis
  can use the same read-only candidate workflow.
- Sibling wiki impact reports identify affected documentation, retain accepted
  review decisions, and support independently reviewed patches for mapped pages.
  Optional delivery verifies the reviewed candidate, checks the remote result,
  and retains guarded rollback support.
- Stable CLI reference data and installed behavior facts provide structured
  evidence for documentation review.

### Changed

- Source operations automatically prepare missing or stale bundled language
  helpers in a shared managed cache. Read-only operations and previews reuse
  existing helpers without setup, and callers can select an explicit preparation
  policy.
- Opt-in storage pruning after wiki updates verifies cleanup and preserves
  recovery data. Read-only retention checks report eligible cleanup without
  changing stored snapshots.

### Fixed

- Helper preparation isolates builds from project dependencies, publishes
  independent native executables, and reports damaged shared helpers with
  actionable recovery guidance.
- GitHub wiki review preserves manual content, validates mapped links and exact
  review inputs, and supports consumer layouts and native platform boundaries.
- Reused committed analysis preserves constraint ordering so repeated syncs
  produce consistent rendered documentation.
- CLI reference data rejects rooted and drive-relative Windows path defaults,
  preserving portable reference output across platforms.

## [4.0.1] - 2026-11-03

### Changed

- PyPI metadata identifies the project as beta.

### Fixed

- Repeated syncs can reuse authenticated extraction and graph observations and
  avoid rebuilding unchanged knowledge artifacts.
- Maintenance recovery shares unchanged files and safely expires eligible older
  snapshots while preserving failed operations and explicit recovery pins.
- Large legacy wikis upgrade to packed knowledge and indexed manifests before
  maintenance adoption, preserving recovery preimages and authored content.
- Failed or interrupted project initialization and upgrades report retained
  native upgrade recovery locations.
- Dry-run sync previews show protected workflow retirements and the explicit
  authorization required to apply them, while ordinary sync preserves authored
  Behavior sections.
- Unsupported context-protocol errors list every supported version, including
  `llm-wiki-context/v3`.

## [4.0.0] - 2026-11-01

### Changed

- Python 3.11 or later is required for the core CLI, MCP, and optional backends.
  Python 3.10 is no longer supported.

### Added

- Read-only native wiki Git-delivery diagnostics identify ignored required
  artifacts and incomplete staged snapshots. Handoff guidance checks all
  referenced files while preserving intentionally local-only wikis.

### Fixed

- Optional local tokenizer counting uses the patched Filelock dependency line.

- Native wiki Git-delivery checks follow temporary staging indexes and preserve
  authority absence, path safety and request-time mutation checks.

- TypeScript reference pages preserve optional/rest parameters, generics, alias
  expressions and interface identity.
- Explicit type-only TypeScript imports remain type dependencies and no longer
  create runtime startup cycles.
- Dockerfile documentation retains stage ownership and inherited configuration
  without combining independent build stages.
- JavaScript HTTP flow pages disclose missing handler and effect-analysis
  coverage instead of treating empty observations as complete analysis.
- Exact-path extraction applies the same selection to infrastructure output.
- Snapshot queries reuse validated immutable knowledge and graph models within
  a request while retaining integrity, custody and compatibility checks.
- Bootstrap recovery handles interrupted ownership setup without replacing
  existing wiki history.
  Windows short-path aliases work for bootstrap and maintenance adoption
  without placing recovery journals inside the wiki.
- Combined native and source context respects one shared response budget.

- Symbol page lookup accepts source-qualified class names while retaining
  ambiguity for duplicate definitions and existing callable lookup behavior.

- Reviews of changes excluded by configured source selection disclose their
  limited scope before unrelated extraction, while mixed changes retain full
  source and helper checks.

- Documentation ownership reports disclose ordinary authority markers and
  immutable storage outside the root-file fingerprint and rollback inventory,
  while preserving native write restrictions and legacy evidence.

- Release coordination reads authenticated final qualification bundles through
  a dedicated bounded reader while retaining source and producer artifact limits.

- TypeScript and JavaScript helper reuse verifies the complete prepared
  dependency tree. Legacy preparation receipts remain available for diagnosis
  and require an explicit refresh before reuse.

## [3.3.0] - 2026-10-25

### Fixed

- Release wiki captures support a complete preview and require its matching
  caller-approved binding before an explicit broad generator refresh.

- Builds and development installations use patched Setuptools 84.1.0.
- Qualification tooling pins unaffected Filelock 3.20.3 while retaining
  Python 3.10 support.

- Routine Node/npm preparation supports native Linux ARM64 with a separately
  locked artifact, preserving checksum verification and existing host limits for
  other toolchains.

- Bounded flow diagnostics identify an exact callable query. Source-bound static
  segments recover omitted transitions with explicit paging, depth frontiers and
  work counts, rejecting follow-ups after their captured basis changes.

- Static caller/callee and flow analysis resolves direct calls to closed,
  unescaped nested helpers while preserving uncertainty for callbacks, closures,
  rebinding and dynamic namespace changes.

- Coverage reports distinguish static compatibility module routes and
  declaration-free package initializers from missing extraction, while keeping
  ambiguous routes and genuine implementation gaps visible.

- Validation reports put health guidance first, separate external call boundaries
  from unresolved calls and truncation, and link bounded previews to complete rows.
- Skipped dependency checks name their manifests and explain observed source
  scope without inferring unused packages or helper preparation state.

- Integrity and health summaries distinguish blocking checks, advisory drift,
  release-policy evidence, human review and scoped machine verification.
- Stale machine receipts retain their earlier result without being mistaken for
  currently passing verification.

- Knowledge health diagnostics identify changes in analysis implementation,
  configuration and execution runtime while preserving historical reason codes
  and stored evidence compatibility.

- Optional MCP installations explicitly declare the Pydantic types and Uvicorn
  HTTP server they use, while the default installation stays lightweight.

## [3.2.0] - 2026-10-20

### Fixed

- Local release preparation identifies committed wiki captures that require a
  different declared proof runtime before hosted verification. The read-only
  `doctor --target-runtime` diagnostic preserves unknown prerequisites and keeps
  target-native proof separate from local readiness.

- Scoped evidence repair can refresh a captured invalid record after a producer
  upgrade when complete analysis verifies unchanged retained observations and
  preserves unselected evidence, pages, graph facts and review history.

- Python dependency inventory includes imports inside class bodies, methods and
  nested scopes, preserving deferred and type-only execution classification.

## [3.1.0] - 2026-10-18

### Added

- Bounded evidence explanation queries expose captured and live producer,
  package, helper and execution-runtime provenance for exact concepts or sources.

- Installed recovery guidance connects captured-evidence explanation, one-file
  raw inspection and authorized owning repair, including the inline fallback.

- Fresh normalization diagnostics identify bounded record locations, rules and
  expected shapes without exposing rejected source values or changing evidence hashes.

- Scoped evidence repair for unchanged owned sources with matching producer
  commitments, preserving unselected evidence and normal review/recovery guards
  while disclosing full analysis and global reconciliation.

- Logical storage inspection and comparison support snapshot-bound continuation
  and bounded exact-record reads, so omitted changes and oversized values can be
  reviewed without increasing output limits.

### Fixed

- Bootstrap recipe refresh preserves explicit-language helper preparation and
  recognizes source-selection flags separately from option-looking path values.

- Evidence diagnostics distinguish captured failures from fresh normalization
  results. Owning sync refreshes a captured invalid basis when current deep
  normalization succeeds, including without a generator-version change.

- Broad sync refusals explain source-change and generator-refresh reasons, show
  bounded affected-path samples, and preserve the caller's options in preview
  guidance. Successful broad previews explain the explicitly reviewed refresh
  route and the need to review again when inputs change.

- Explicit committed maintenance recovery restores absent validated projection
  roots and referenced native objects under the retained ownership anchor,
  preserving refusals for authored changes, unknown files and newer authority.

- Packet refusals identify damaged ordinary maintenance authority with a shared
  domain cause and explicit matching-recovery requirements across Python, CLI
  and MCP, preserving strict refusal and read-only behavior.

- Rejected syncs retain a hash-bound recovery journal for newly created pages.
  Explicit recovery preserves their bytes and refuses edited pages or changed
  authority, allowing a later sync to proceed without replacing existing prose.

## [3.0.0] - 2026-10-15

Installation and upgrade now select current knowledge storage and workflow
contracts automatically, with guarded recovery for existing projects.

### Compatibility

- Qualified packet calls now default to v2 with automatic native-knowledge
  selection. Clients consuming packets must accept the v2 contract before
  upgrading from 2.5.0. API and CLI clients requiring canonical v1 packets can
  supply `protocol: "llm-wiki-context/v1"` explicitly; existing v1 packet
  validation remains supported. MCP packet calls use the current v2 contract.
- New bootstrap and project upgrade use packed knowledge and indexed
  maintenance roots. Integrations reading physical roots must support those
  layouts before project upgrade. New projects can explicitly use
  `bootstrap --knowledge-format v1` for compatibility.

### Changed

- Normal bootstrap and project upgrade prepare packed knowledge, indexed
  ordinary maintenance, and pending review while preserving authored pages and
  existing governance. Explicit compatibility formats remain available.
- Managed instructions for all supported agents, including the inline fallback,
  use current task and compact-view defaults without requiring version selection.
- Versionless qualified packets use the current native-knowledge contract across
  the API, CLI, and MCP. Bounded MCP context sessions are available by default.
  The current contract descriptor advertises those packet defaults while
  retaining the frozen legacy descriptor for explicit compatibility use.
- Both composite Actions default to compatibility-aware v4 reports, so fresh
  native wikis need no report-version configuration.
- Structural analysis caching remains available under ordinary maintenance
  ownership; changed prose still reopens review and preserves acknowledgment
  history.

### Fixed

- Logical storage comparisons distinguish JSON booleans from numeric zero and
  one, including nested extension values.
- Unresolved JavaScript imports and computed requires remain valid structural
  gap evidence and render explicitly in generated import tables. Evidence
  errors expose captured source paths and underlying causes for diagnosis.
- Broad packet reads reduce oversized source detail before final packet
  validation, with less repeated rendering under estimated delivery budgets.
- Read-only Git probes isolate stdin so scoped MCP sessions do not block while
  waiting for client input on Windows.
- Conflict discovery leaves immutable native storage objects to their guarded
  restoration routes instead of decoding them as text.

- Lint text output exposes bounded data-flow and unfamiliar advisory diagnostics,
  with omitted counts and complete-report guidance. Passing lint reports no
  blocking issues without implying complete analysis or semantic correctness.

- Storage-size limit failures retain bounded inspection details and an actionable
  prune-preview recovery route. Full reports distinguish active references from
  unvalidated retention candidates without automatically cleaning files.

## [2.5.0] - 2026-10-13

This release broadens JavaScript and YAML coverage, adds a portable default
development workflow, and improves bounded task delivery and symptom discovery.
Synchronization preserves more source-backed context while reporting extraction
and cache limitations explicitly.

### Added

- Structured YAML coverage for Compose and existing infrastructure/runtime
  families, plus action metadata, GitLab CI, CircleCI, Azure Pipelines, Kustomize,
  Helm chart metadata and Ansible playbooks. Kubernetes discovery recognizes
  content outside `k8s/`, resource lists and CronJob containers; bounded parsing
  reports malformed, ambiguous and unsupported inputs.

- Read-only `doctor --analysis-inputs` and `get_analysis_input_status` report
  bounded installed-provider classification/file gaps and their review route.
  Capture, cache and canonical task diagnostics explain unavailable analysis
  while preserving unknown producer authority.

- Opt-in `compact-v2` task delivery exposes complete selected evidence as
  readable JSON, with canonical receipts and separately counted view budgets.
  MCP retains delivery qualifications while offering detailed telemetry through
  `include_metadata: true`.

- Versioned, bounded static-analysis capture can reuse inventory and page maps
  when full graph observations exceed the cache budget. Partial hits preserve
  extraction sidecars and rebuild graph projections with their coverage intact.

- Authenticated static-analysis reuse for eligible Markdown-only wiki syncs,
  with explicit hit/miss reasons, source and ownership checks, and bounded
  operation-local validation reuse for native storage writers.

- A default development workflow in managed agent instructions and the
  `wiki-reference` topic, with a complete inline fallback when skills are disabled
  or unavailable and shared guidance for explicitly selected native coding.
  Verification follows the project's interface contracts, supported environments
  and existing commands, with explicit conditional coverage and runtime checks.

- JavaScript `.mjs` and `.cjs` coverage across discovery, extraction, source
  commitments, and static import resolution, including side-effect ESM imports
  and direct unshadowed literal CommonJS `require` calls.
- Opt-in impact-query discovery policy with separate filesystem, selection,
  and extraction outcomes, preserving legacy inventory-presence semantics.

### Fixed

- Mutation-lock open failures identify the resolved native filesystem path,
  errno and Windows error details, and a bounded cause while retaining lock safety.

- Deeply nested advisory sync caches fall back to ordinary regeneration when
  JSON decoding or commitment encoding reaches the runtime recursion limit.

- Sync previews retain the requested analysis-cache commitment without probing
  or writing cache destinations, keeping generated artifact bytes aligned with
  apply when the same source and settings remain available.

- Analysis-input doctor diagnostics honor default/explicit text output while
  preserving structured JSON, readiness exits and classification-only scope.

- Symptom discovery uses section-local relevance and coherent explanatory
  coverage, and can expose an explicitly declared flow from a matching formal
  function description with captured lexical evidence.

- Symptom search weights flow call/data inventories and untouched default
  Behavior placeholders as captured scaffolding, preserving authored behavior,
  searchable trace details, and exact identity precedence.

- Symptom discovery connects nominal word families such as serialization and
  serialized in captured explanatory prose, while keeping exact identities and
  generated identifiers literal.

- Invalid CI report-schema diagnostics list every supported choice, including
  `auto` and `v4`.

- Go, Rust and Haskell discovery-policy impact queries distinguish parser-owned
  file syntax/read failures from unavailable coverage and helper batch failures.
  Qualified diagnostics retain successful selected files without granting
  failed files inventory or retirement authority.

- Surviving empty modules retain parser-qualified module records, source
  commitments and authored context while removed members become history.
  Scoped diagnostics and cache recovery distinguish valid emptiness from
  syntax failures, unavailable coverage and Python module aliases.

- Ordinary sync qualifies removed entities inside surviving source modules,
  retaining historical ownership, evidence and authored context. Exact owner
  revival restores live generation; ambiguous duplicate removal and captured
  sources without documentable inventory stop before page writes.

- Symptom discovery matches approximate English word forms and surfaces
  explicitly linked implementation pages from relevant diagnostic prose,
  preserving exact identity precedence and qualified evidence.

- Generated call overviews show representative resolved continuations and
  boundary examples, keeping deeper stages visible within existing diagram limits.

- Advisory queues retain captured semantic review targets on unadopted native
  wikis after sync, with informational coverage gaps and explicit review limits.

- Ordinary sync repairs source-derived generated member tables and missing
  sections even when source bytes are unchanged. Authored cells and custom
  sections are retained; ambiguous attribution stops before page writes.

- Cached inventory reconstruction retains data-effect and import observations
  when changed detector results require ordinary graph generation.

- Static-analysis cache capture reports destination eligibility, skip reasons
  and payload size. Oversized checks stop at the existing 64 MiB budget without
  retaining the complete encoding; ordinary wiki generation continues.

- Discovery impact queries distinguish Python syntax failures from modules
  without documentable content and report default-excluded Go test files as
  policy exclusions rather than unsupported extensions.

- Expanded maintenance and prompt recipes retain configured wiki paths, and
  helper-recovery instructions distinguish explicit language preparation from
  source-selection planning.

- Explicit relative module suffixes retain their exact identity; ambiguous
  extensionless JavaScript imports no longer produce guessed dependency edges.

### Compatibility

- Python 3.10+ and existing required runtime dependencies remain supported.
  Canonical task-context defaults and public API argument shapes are retained;
  `compact-v2` remains opt-in.
- Ranked discovery keeps exact identity precedence and lexical qualifications.
  Result ordering and scores may change; `ranked-v1` and substring modes retain
  their existing matching contracts.
- Existing native storage formats remain supported. Extraction and captured
  call overviews describe bounded static observations, with unavailable or
  ambiguous coverage kept explicit.

## [2.4.0] - 2026-10-10

This release adds durable ordinary documentation review, compact task views,
and source-backed discovery while retaining explicit adoption and uncertainty.

### Added

- Ordinary maintenance adoption, status, acknowledgment and recovery through
  Python, CLI and MCP. Pending review survives synchronization and restarts;
  acknowledgment binds the exact source, prose and recorded review basis.
- Scoped Python executable syntax evidence, distinguishing implementation
  changes from declaration changes without claiming runtime equivalence.
- Opt-in `compact-v1` task views and session delivery with canonical receipts,
  explicit evidence gaps and guarded reuse, deltas and expansion.
- Bounded source-inclusive search and qualified discovery connecting results
  to exact inspection, task evidence and recorded review qualifications.
- Conservative Python constructor and receiver bindings shared by caller,
  callee, entrypoint and flow queries, with explicit unresolved reasons.
- Bounded static flow overviews with sibling-prioritized detail and exact
  omitted-node accounting, plus source-reading and maintenance guides.

### Changed

- Ranked search now uses lexical-v2 across Python, CLI and MCP, with richer
  identifier matching and deterministic ranking. Use `ranked-v1` to retain
  the previous ranking implementation; result ordering and scores may change.
- Maintenance queue observations include concrete evidence and available
  review custody. An empty queue or unavailable custody does not establish
  completed documentation review.
- Knowledge generation reuses compatible final validation and batches
  immutable reads while preserving concurrent-input and publication checks.

### Fixed

- Python caller inference preserves uncertainty through control flow,
  class-namespace mutation and expression evaluation order, including aliased
  namespace getters. Competing bindings remain unresolved instead of
  producing an unsupported unique caller.
- Repeated bindings and shared candidate graphs no longer cause duplicate
  target growth or excessive traversal during Python extraction.
- Synchronization and read projections preserve durable maintenance authority,
  canonical evidence and explicit gaps across current and legacy snapshots.
- Concept inspection preserves maintenance status through canonical routes,
  durable UIDs and aliases; Python result types expose available maintenance data.
- Legacy migration accounts for its archive ignore rule while retaining guards
  against concurrent source and control-file changes.
- Windows maintenance adoption validates operational locks without reading their
  locked bytes, preserving guarded capture of ordinary wiki content.
- Scoped task contexts bind native Markdown across supported line endings and
  encodings while retaining exact consumed-byte receipts.

### Compatibility

- Python 3.10+ and existing required runtime dependencies remain supported.
  Existing public API arguments and canonical task-context defaults are retained.
- Ordinary review tracking is optional and requires explicit adoption. Adopted
  owners use flat manifest v7 or indexed manifest v8; use compatible readers
  and writers after adoption. Unadopted wikis retain their existing formats.
- Existing knowledge storage formats remain supported. Compact views, source
  inclusion and qualified discovery are opt-in; canonical receipts remain
  authoritative. Agent acknowledgment grants no human governance approval.
- Caller and implementation observations describe supported static syntax.
  Dynamic dispatch, dependencies and runtime behavior may remain unknown.

## [2.3.2] - 2026-10-02

### Added

- Optional extractor preparation during `init`, with automatic source-language
  selection, valid helper reuse, and recovery guidance that preserves the
  source and helper cache for later analysis.
- A dedicated main-branch policy approval workflow that produces reviewed
  activation updates from verified hosted evidence. New records name their
  historical source `proof_source_sha`, while existing records remain readable.

### Fixed

- Updated the TypeScript helper's brace expansion dependency to 5.0.12,
  including upstream denial-of-service fixes.
- Policy approval retries recover matching branches and open PRs after
  interrupted creation requests. Automatic proof replay retains its dispatch
  identity when main advances or a prior manual approval uses the same policy.
- Agent instructions and extractor failures explain authorized helper recovery
  and preserve the original read-only request for a bounded retry. Recovery
  commands support literal POSIX and PowerShell path arguments.

- Sync binds renamed entity pages to their recorded source owner, preserving
  authored descriptions when another module gains a same-named class.
- Entity and module renames are planned before page writes and staged together,
  preserving content through filename reuse, rename chains, and cycles.
  Conflicting destinations and nonregular managed pages are rejected before
  mutation, including pages belonging to removed sources.
- Ordinary sync restores missing managed entity and module pages even when
  sources are unchanged, including missing pages left by earlier syncs.
- Case-only filename changes are repaired without losing authored content, and
  source moves no longer incorrectly mark a live case-renamed page stale.
- Occurrence-specific descriptions, source mappings, evidence, and supported
  governance identities stay associated with their original owners.

### Recovery and compatibility

- Interrupted staged renames retain original content and a recovery journal.
  Resolve the recorded recovery state before retrying sync.
- Existing page naming, storage formats, and `--force`/`--rebuild-cache`
  semantics are unchanged. Restored missing pages use current generated
  content; previously lost or misassigned authored text still requires history
  or backups. Ambiguous ownership and governance identity conflicts are refused.

## [2.3.1] - 2026-09-28

### Fixed

- Indexed and packed knowledge migration accepts legitimate page names such as
  `RuntimeSecretField` and `SecretMaterialError`. Governance review locators also
  accept credential-related page and heading names, while unsafe paths, URI
  credentials and protected governance metadata remain validated.
- Storage identity errors identify the lookup-building field and safely omit
  invalid coordinates from diagnostics.
- Release dependency audits verify the local candidate separately from
  third-party advisory lookups and retry transient service failures while
  continuing to reject incomplete audit results.

### Compatibility

- Existing storage formats, natural keys and stable concept IDs are preserved.
  Use 2.3.1 or newer for every reader and writer of indexed or packed snapshots
  containing the affected credential-related page names.

## [2.3.0] - 2026-09-21

This release adds native task context, reusable context sessions, and indexed
knowledge storage for large repositories.

### Added

- Native task context through Python, CLI and MCP, with explicit evidence
  requirements, workflow profiles, scoped reads, output budgets and reported
  coverage gaps. See the [native coding workflow](docs/native-agent-workflow.md).
- Optional workspace-bound context sessions with validated reuse, portable
  deltas and reconciliation of saved task context against current inputs.
- Indexed JSON (`sharded-v2`) and ZIP knowledge storage (`packed-v3` and
  `packed-v3-deflate`), with bounded objects, direct member reads and optional
  compression. Manifest v6 moves large metadata fields into bounded catalogs.
- Opt-in `packed-v4` and `packed-v4-deflate` storage with smaller data packs
  and finer lookup pages for smaller selected reads and localized rewrites.
  Shared page containers limit the number of metadata files; data pack counts
  can be higher than v3. See [knowledge storage](docs/knowledge-storage.md).
- Knowledge storage migration, verified recovery, v1 export, logical inspection
  and comparison, streaming integrity audits, and explicit outgoing Git range
  checks for oversized blobs, including versions absent from the latest tree.
- Task request v2 with selected storage validation, explicit collection
  selection and compact verification receipts. Python, CLI and MCP preserve
  the same evidence commitments; `api.expand_task_storage_receipt` reconstructs
  compact proof fields for consumers.
- Saved cleanup plans for obsolete storage objects, with bounded inspection
  and verified recovery copies before deletion. `knowledge restore-pruned`
  restores absent objects while preserving differing files and active authority.

### Changed

- Knowledge generation streams canonical hashing and reuses unchanged packs
  and compatible compressed members, reducing temporary memory and compression
  work while retaining complete validation where required.
- Selected storage reads reuse bounded file handles and shared directory
  checks within each read phase, and batch adjacent ranges. Independent final
  validation reopens paths and rereads consumed bytes.
- Context sessions batch Git discovery and share identical immutable input
  buffers within the same session, with retained-memory accounting and current
  input validation preserved.
- Bulk governance lifecycle resolution validates the ledger once and derives
  terminal events in one pass, retaining allocation, alias and history checks.

### Fixed

- Windows guarded storage reads compare pathname and descriptor metadata
  consistently, avoiding false concurrent-change failures while preserving
  missing-file errors and mutation detection.
- Documentation continuation and refresh preserve descriptions stored in
  manifest v6 catalogs.
- Restoring pruned objects verifies the wiki root and storage generation before
  applying recovery, rejecting stale recovery records while preserving backups.
- Graph queries retain the concept anchors needed to resolve selected edges,
  even when concepts are omitted from the output. Incomplete lookups remain
  explicitly incomplete.
- Documentation input inspection recognizes packed-v4 index pages as managed
  storage files.

### Compatibility

- Python 3.10+ remains supported, with unchanged required runtime dependencies.
  MCP and exact token counting remain optional extras.
- Existing storage and task request formats remain supported. New wikis still
  default to v1; adopting indexed or packed storage and manifest v6 is explicit
  and requires compatible readers and writers. Storage migration preserves
  logical knowledge, authored Markdown and review history; subsequent writes
  preserve the selected format.
- Selected validation reports its scope and leaves unread collections
  unverified. Compact receipts preserve those limits; they do not establish
  full-store validity, source freshness or semantic approval.

## [2.2.0] - 2026-09-15

### Added

- Installed inline Python typing for downstream clients and public schema
  constants for native inspection and coverage, with an integration guide for
  workspace boundaries, optional dependencies and reader compatibility.
- Shared Python/MCP native concept inspection with explicit snapshot/live
  scope, bounded graph and section results, and concurrent-input checks.
- Versioned native coverage diagnostics through Python, MCP and
  `knowledge coverage`, separating modeled observations, actual comparisons,
  missing bases and intentionally unmodeled content.
- A downstream native-knowledge tutorial covering source drift, authored
  follow-up, packet intent checks and live reconciliation without agent setup.
- Runnable Python, FastAPI, Go HTTP, and plugin-hook tutorials, with a
  self-contained guide included in the exported documentation-hooks sample.

### Fixed

- Git metadata reads and language extractors no longer inherit a host's input
  stream, preventing Windows MCP requests from stalling on a shared stdin pipe.
- Canonical packet and v3 budgeted CLI output preserve UTF-8 bytes and LF
  line endings on Windows, keeping emitted output consistent with packet
  identities and token accounting.
- Unterminated fences in extracted source prose no longer hide the generated
  wiki sections that follow, including source comments with RST tilde underlines.
- Module and entity page names remain distinct on case-insensitive and
  Unicode-normalizing filesystems, preserving every selected source mapping.
- Native MCP tools declare a consistent JSON object output on Python 3.10
  and newer, preserving direct payloads and structured semantic errors.
- Site and Obsidian native summaries preserve explicit unknown identity for
  ungoverned wikis without requiring a governance ledger or fabricating UIDs.
- Haskell syntax reads apply declared language options and their implied
  extensions per file, including multiline pragmas and explicit disabling.
  Build actions remain inert; CPP input receives explicit preprocessing guidance.
- Native query failures provide safe codes and fields while preserving public
  exception catch points and local debugging causes. Missing live helpers,
  invalid projections and concurrent mutations remain distinguishable.
- Search and maintenance-queue commands reject invalid inputs before reading
  the workspace. Search responses disclose their mode and bounds; queues include
  the requested limit in their report and identity.
- Documentation-hook styles follow the original entry symbol, including its
  capitalization, across initial generation and later source refreshes.
- Request-file context can explicitly deliver a canonical packet, including
  filters, without silently changing the output contract. Conflicting semantic
  options are rejected before source/wiki capture.
- Packet APIs, CLI delivery, and MCP provide structured failure distinctions
  without exposing resolved roots in their failure records. Missing source
  directories are reported as unavailable rather than successful empty packets.
- Static-site exports consistently recognize trusted output-root aliases,
  including macOS `/var` paths, while preserving artifact containment checks.
- TypeScript class and interface properties preserve explicit optionality,
  independently of defaults and unions with `undefined`. Generated attribute
  tables distinguish required properties from optional ones, and incremental
  sync detects question-token edits while preserving authored descriptions.

### Compatibility

- Python 3.10+ remains supported, with unchanged required runtime dependencies.
  MCP and exact token counting remain optional extras.
- Existing context, packet and native knowledge artifact schemas remain
  supported. Inspection and coverage expose their own versioned response
  contracts without changing stored knowledge records.
- Run `llm-wiki sync` to refresh generated signatures, page mappings and native
  projections after upgrading. Review page links when source names differ only
  by case or Unicode normalization.

## [2.1.0] - 2026-09-13

### Added

- Go process and HTTP entrypoint evidence, private callable visibility in deep
  extraction, and bounded body-call traces with package-aware resolution.
- Opt-in `llm-wiki-context/v3` budgeting for complete JSON, Markdown, and packet
  output, including metadata and the final newline. Exact counting uses
  `agent-wiki-cli[tokens]` and an explicitly supplied local tokenizer; estimated
  mode is labeled separately. Requests that cannot fit the required envelope
  exit `3` with a structured diagnostic and no partial output.
- Shared base/head, staged, and supplied-path selection for `context` and
  `review`, with resolved change identities and source-to-page mappings.
  Portable `llm-wiki-impact/v1` JSON, bounded Markdown summaries, and escaped
  GitHub annotations are also available in installed pull-request workflows.
- Deterministic ranked wiki search shared by `llm-wiki search` and MCP
  `search_wiki`, with match reasons, snippets, content hashes, corpus identity,
  and explicit resource limits. No embeddings or model service are required.
- `llm-wiki api-diff` compares local OpenAPI 3.0/3.1 JSON or YAML exports and
  gates supported operation removals, newly required request inputs, and
  removed explicit success responses. Unsupported or malformed evidence stays
  advisory; external references are never fetched.
- Read-only `llm-wiki queue` recommendations prioritize documentation work
  using source changes, semantic-work signals, lint findings, reachability,
  and source fan-in, with reasons and ownership for each recommendation.
- `doctor --capabilities` adds versioned provider diagnostics for missing or
  stale helpers, missing tools, unsupported source languages, and plugin
  metadata. Preparation and recheck commands preserve the selected source,
  wiki, profile, and cache, with literal PowerShell quoting on Windows.
- Structured feature-request fields for blocked workflows and optional pilots.

### Changed

- Wiki search ranks results by default; `--mode substring` and the matching
  MCP option preserve the earlier substring behavior and page ordering.
- The README now focuses on installation and getting started, with detailed
  usage in dedicated wiki, CLI, automation, and security guides.

### Fixed

- Test-origin FastAPI applications and router mounts no longer alter production
  API contracts, including mounts on imported production applications.
- Bootstrap, bump, and release validation errors use stderr. Bootstrap Python
  callers retain control of their diagnostic output stream.
- Go method edits and deletions update cross-file relationships consistently
  through the inventory cache, and distinct executables retain separate workflows.
- Failed trigger preparation, launches, timeouts, and child processes propagate
  nonzero CLI exits while intentional skips remain successful. Timeouts exit
  `124`, and positive child exit codes are preserved.
- Change review handles quoted Unicode paths, renames, deletions, binary and
  mode-only patches, and source-selection changes consistently. Deleted
  sources without retained page provenance keep prior coverage unknown instead
  of suggesting that missing pages should be regenerated.

### Compatibility

- Context v3 remains opt-in; legacy context v1/v2 behavior and qualified-packet
  schemas remain available. Change ranges select changed paths; source details
  describe the current checkout, so check out the intended candidate before
  requesting context.
- Impact reports and maintenance queues are advisory. A successful `api-diff`
  result covers only supported comparisons and is not a complete compatibility
  proof; read-only fields, header-name case, and path-placeholder renames retain
  their wire semantics.

## [2.0.2] - 2026-09-10

### Fixed

- Python call graphs respect lexical bindings, builtins, import aliases, and
  local shadowing instead of linking calls to unrelated same-named symbols.
- Python imports resolve within justified source and package roots, avoiding
  false dependencies and cycles caused by unrelated nested modules with names
  such as `logging` or `json`.
- Workflow sequences use resolved calls from function bodies. Type annotations
  and docstrings no longer create workflow steps or phantom workflow pages.
- Flow diagrams distinguish same-named targets and keep invoked method names
  visible in compact labels such as `ReportBuilder(…).build`, while preserving
  complete call evidence and unresolved-call status.
- TypedDict documentation preserves required and optional key presence across
  inheritance, `total`, `Required`, and `NotRequired` declarations.
- Unresolved HTTP operations retain their uncertainty without adding invalid
  resolved routes that could interrupt bootstrap or sync.
- JavaScript knowledge records identify the actual extractor producer, allowing
  compatible refreshed artifacts to pass provenance comparisons.

### Migration

- Refresh existing knowledge artifacts with `llm-wiki sync
  --rebuild-knowledge --jobs 1`. Historical JavaScript records with unknown
  producer configuration remain `basis-incompatible` until refreshed.
- Sync retires obsolete generated workflow pages. If an obsolete page contains
  authored `Behavior`, sync stops with exit code 2 so that content can be
  explicitly archived before removal. Review the dry-run scope before applying
  a broad refresh; `--force` also authorizes removal of those authored pages.

## [2.0.1] - 2026-09-09

### Fixed

- Full bootstrap records the same validated knowledge-reuse inputs as sync,
  preserving generated artifacts on the first unchanged sync, including
  `--no-cache` and `--rebuild-knowledge` runs.
- Bootstrap and sync consistently apply optional flow, dependency, and
  API-contract settings to generated pages and knowledge observations.

## [2.0.0] - 2026-09-09

### Added

- `ci-check` supports inventory-cache controls, `--no-report`, and an opt-in
  `llm-wiki-ci-check/v2` JSON envelope with cache/report persistence status and
  separate check and command exit codes.
- Sync, lint, and CI provide bounded stderr progress with `--progress` and
  `--progress-format`. `sync --rebuild-knowledge` explicitly runs the full
  knowledge builder independently of source caching.

### Changed

- Knowledge readers reuse immutable validated models and captured artifact
  bytes. Sync can reuse an unchanged validated snapshot after recording its
  generation inputs.
- Python caching retains per-file import and data-effect observations and
  recalculates cross-file model classification after merging inventory.

### Removed

- The public `install-hook` command and automatic Git hook installation are
  removed. Run `llm-wiki upgrade` in each repository after updating the package
  to remove recognized, unmodified legacy `post-commit`, `pre-commit`, and
  `pre-push` hooks. Customized, unrelated, and external hooks are preserved.
  Use explicit `sync`, `lint`, and `generate-prompt` commands for maintenance.

### Fixed

- Python API return types now reflect the selected context format and inventory
  metadata options. Compatibility-module exports are visible to type-aware
  editors, and optional values and platform-specific file attributes are
  handled consistently.
- Team checks enforce the configured wiki directory and contain required paths
  within that wiki. A missing architectural log is reported once.
- Canonical naming accepts generated private-only modules, collision-suffixed
  names, supported infrastructure YAML, and validated retained removal pages.
- Unwritable implicit cache/report destinations no longer discard computed
  findings. Explicit destinations are checked early, and report replacement is
  atomic.
- Git evidence honors the selected local line-ending setting when a global
  `core.autocrlf=input` value is overridden by a boolean value.

## [1.8.1] - 2026-09-06

### Changed

- The repository convergence and strict doctor dashboard workflows now require
  explicit manual dispatch; their weekly schedules were removed to avoid
  redundant checks on unchanged default-branch commits.

### Fixed

- TypeScript extraction now honors `--helper-cache-dir`. The convergence and
  dashboard workflows prepared an explicit helper cache, but the TypeScript
  extractor still looked only in the default `.git` location and failed as
  unprepared.

## [1.8.0] - 2026-08-15

### Added

- Python import records carry a `scope`: `deferred` for an import inside a
  function body, `type_checking` for one under a `TYPE_CHECKING` guard
  (aliased guards included). An import that runs on load omits the field, so
  inventories from extractors that do not classify imports are unchanged.
- `build_dependency_graph` returns `import_time_edges` beside `edges`;
  `detect_cycles` and `topological_order` accept `import_time_only` to select
  it, and `graph_edges(graph, import_time_only=...)` exposes the same choice.
- `analyze_dependencies` returns `deferred_cycles` — groups that are cyclic
  only through imports that never run at load time.
- Dependency reconciliation reports `unscanned_scopes`: manifest roots whose
  sources were never extracted.
- Two `lint` diagnostics: `uncovered_source_files` for a scanned source file
  with no module entry, and `unscanned_manifest_scopes` for a manifest whose
  unused-dependency analysis was skipped for want of extracted sources.

### Fixed

- Import cycles and load order counted imports that never execute. A lazy or
  type-only import was indistinguishable from a real one, so any package that
  deliberately deferred an import was reported as a cycle with an
  "indeterminate" load order — penalizing the exact boundary the code had been
  written to create. Both now use import-time edges only. Fan-in and fan-out
  still count every resolvable import, since a lazy import is real coupling.
- Module-level side effects inside a top-level `try`, `with`, or `if` block
  were missed. They run at import time, so an optional-dependency fallback or
  a platform branch belongs in load-order analysis; only
  `if __name__ == "__main__"` and `if TYPE_CHECKING` are skipped. Assignments
  that mutate external state (`sys.modules[...] = impl`,
  `logging.root.level = ...`) are recorded as side effects, and a call assigned
  to an attribute or subscript keeps its target name.
- A file whose entire body is `sys.modules[__name__] = impl` is recognized as a
  module alias rather than documented as a module of its own. It has no symbols,
  and treating it as one shadowed the implementation it redirects to.
- `lint` measured module coverage against the extracted inventory, so a source
  file the extractor dropped was absent from both sides of the comparison and
  could never be detected: "All modules documented" was reported while files in
  scope had no page. Coverage is now measured against the scanned source tree.
  Languages whose extractor did not run stay with the unsupported-source checks.
- A declared dependency was called unused when no source under its manifest had
  been extracted. A manifest outside project-source discovery — such as the
  bundled Rust, Go, and TypeScript extractor helpers — or one whose toolchain is
  unavailable reported every dependency it declared as unused. Absence of
  imports is no longer treated as evidence of absence, and the skipped roots are
  reported instead of silently suppressed.

## [1.7.0] - 2026-08-12

### Added

- Explicit `knowledge_mode=off|auto|required` context requests use
  `llm-wiki-context/v2` and `llm-wiki-qualified-context-packet/v2` for bounded
  native evidence. Omitting the mode retains the v1 CLI, Python, MCP, and raw
  protocol behavior and is not deprecated in this release; any future default
  change will be announced first with a migration window.
- A shared bounded `llm-wiki-documentation-query/v1` dispatcher through Python
  `query_documentation(...)` and MCP `query_documentation`, with exact
  snapshot-backed concept, surface, and relationship queries plus opt-in
  full-inventory symbol, entrypoint, dependency, and supplied-impact queries.
- Versioned `compact` and `expanded_inline` managed-schema profile markers,
  structured managed-reference verification, and live lifecycle reporting for
  current, disabled, unavailable, legacy, and broken combinations.
- A bounded `upgrade --cleanup-source-agent` recovery option for explicitly
  reconciling an interrupted agent switch without guessing which parallel
  schema is authoritative.
- A one-hop managed `wiki-reference` topic tree for maintenance, canonical
  surfaces, repository handoff, qualified knowledge use, context and query
  selection, governance, extraction, publishing, and resource-aware execution.
  Legacy anchors remain available through a compact compatibility index.
- Exact, fork-safe extractor-helper cache reuse in the reusable full-integrity
  action. The cache identity binds the selected helper plan, runner platform,
  locked toolchains, helper sources and dependency locks, helper-cache contract,
  CLI version, and immutable action revision; helper preparation always
  revalidates restored state before integrity checks run.
- A read-only scheduled/manual convergence workflow that performs one real,
  plugin-disabled sync from a clean default-branch checkout and publishes
  complete wiki status, tracked diff, full-worktree status, sync output, and a
  versioned hash receipt.
- A separately named strict doctor dashboard with locked helper preparation,
  explicit healthy/degraded/unhealthy presentation, bounded summary output,
  and a fixed diagnostic evidence artifact.
- `sync --no-plugins` for trusted automation that must never import or execute
  project-local extractor or generation plugins.

### Changed

- Multi-wiki ownership is now explicit without changing the public Site CLI:
  `doc-hub` owns source aggregation, hub export, and the first mirror check;
  `publish-docs` consumes that checked mirror and owns builder detection,
  built-site validation, and deploy handoff. Existing combined workflows move
  only their hub aggregation stage to `doc-hub`.
- Older unversioned managed instruction blocks in the configured agent's
  current schema path now migrate in place to a versioned profile without
  changing surrounding user prose or separately owned plugin blocks. The
  obsolete generic `.agents.md` path is not relocated: initialization and
  upgrade create or refresh `AGENTS.md` while preserving `.agents.md` unchanged
  as user-owned, manually managed content. `upgrade --no-skills` is the
  supported self-contained rollback through at least the next minor
  compatibility cycle, while `upgrade --skills` refreshes and verifies the
  managed reference before returning to compact delivery. Omitting `--wiki-dir`
  continues to select `docs/llm_wiki`; non-default installations must carry the
  same explicit wiki path through upgrade and status lifecycle commands.
- The `compact` managed-schema profile is now a bounded knowledge-first kernel
  that uses a reusable qualified packet with `--knowledge-mode auto`, concise
  evidence and authority rules, and direct verified-topic routes. The
  `expanded_inline` profile remains self-contained for opt-out and recovery,
  while both profiles carry the same durable repository-content safeguards.
- Initialization and upgrade now provision and verify the managed reference
  before choosing a schema profile. Agent switches commit a usable destination
  schema and config before cleaning an old exact managed path; failures keep an
  expanded inline procedure and preserve prior or locally changed content.
- Explicit source-agent cleanup removes only that agent's managed schema block.
  When managed references are enabled and the target verifies current, it may
  also remove an exact current source reference; opt-out, modified, and
  incomplete reference trees remain preserved for review.
- Agent configuration writes are atomic, preserve compatible extension keys,
  and record user intent separately from the last rendered profile and reason.
  Status derives health from live schema/reference state, while uninstall
  removes only exact current managed-reference trees after schema cleanup.
- Generated and bundled skill routes now open the exact managed reference topic
  they need. Reference installation and upgrade validate the complete nested
  tree, repair managed files deliberately, and fail safely around unexpected or
  linked filesystem entries.
- Generated entity References tables now aggregate exact repeated call
  observations into one logical row with a call-site count, keep call and type
  references distinct, apply the 12-row presentation bound after grouping, and
  disclose exact logical coverage when truncated. Raw and versioned
  relationship interfaces retain their line-specific records.
- Selected skill installs and exports now expand a central, portable dependency
  map transitively in deterministic dependency-first order. Knowledge-consuming
  workflows automatically include and verify `wiki-reference`; reports separate
  requested roots from dependency-included skills, cycles or missing bundled
  dependencies fail before writing, and local reference drift stops its
  consumers. `--force` can refresh differing expected regular files, while
  unexpected or conflicting entries remain preserved and keep consumers
  blocked until reviewed and moved aside.
- `ci-check --format json` now emits the versioned
  `llm-wiki-ci-check/v1` envelope. Its nested `llm-wiki-doctor/v1` health
  projection is composed from the same lint evaluation, so the full-integrity
  action can render broad blocking policy and polished health status without a
  second source scan.
- The repository's full-integrity workflow now delegates to the reusable action
  and uses a measured 15-minute timeout while retaining single-worker source
  evaluation.
- The context-health GitHub Action now rejects invalid evidence identifiers and
  policy switches before provisioning its Python environment, while retaining
  the same public inputs and validation errors.
- Release qualification now reuses a successful candidate-bound Windows core
  execution for identical security and product checks through separately
  labeled, digest-bound evidence. Ubuntu remains the canonical coverage lane,
  while complete Ubuntu, Windows, and macOS verification is retained.

### Fixed

- `sync` now re-establishes legacy module and entity evidence only after
  successful managed-page regeneration, preserving reviewed prose and providing
  one-time recovery for wikis stranded by earlier generator upgrades.
- Windows lifecycle operations now recognize CRLF-managed hooks, report guarded
  filesystem collisions consistently, and safely remove verified hardlinked
  paths without weakening linked-file protections for writes.
- Lifecycle, status, and uninstall diagnostics now render checkout paths with
  stable `/` separators on every platform.
- Context resource gates now enforce deterministic memory, payload-size,
  selection, and work-count bounds without host-speed-sensitive wall-clock
  cutoffs.

## [1.6.0] - 2026-08-09

### Added

- Portable CI adoption for initialized managed wikis through
  `llm-wiki install-ci`, which installs a dedicated full-integrity GitHub
  Actions workflow from an immutable action commit without modifying unrelated
  automation.
- A reusable full-integrity GitHub composite action that installs
  checksum-verified toolchains as needed, prepares detected
  TypeScript/JavaScript, Go, Rust, and Haskell extractor helpers, runs the
  strict integrity check with project-local plugins disabled, preserves the
  original command status, verifies a clean worktree, and uploads a fixed,
  allowlisted set of validation and toolchain evidence.
- Source-selected managed wikis with committed selection profiles, curated task
  guides, architecture notes, module and entity references, workflows,
  entry-point flows, and portable provenance.

### Changed

- Wiki bootstrap and sync now maintain deterministic generated surfaces,
  preserve human-owned semantic sections, retire stale generated flows and
  workflows safely, and keep dependency and runtime-basis projections current.
- Source selection and source-plugin trust are independent, with exact selected
  inputs bound into the managed snapshot and integrity artifacts.
- Repository revision evidence is scoped to the selected source so wiki-only
  commits converge without obscuring selected-source changes.

### Fixed

- Make managed wiki generation portable across fresh checkouts, Windows path
  semantics and line-ending configuration, external source roots, and
  host-specific filesystem layouts.
- Keep generated dependency order, workflow metadata, public log provenance,
  hidden artifact hashes, and semantic ownership mutually consistent across
  repeated synchronization.
- Fail closed on malformed or colliding CI evidence while retaining valid
  diagnostics and the original integrity-check failure status.
- Keep optional MCP installs on the compatible `pydantic-settings` 2.14
  release line so server startup remains warning-free in fresh environments.

## [1.5.1] - 2026-08-04

### Fixed

- Correct the PyPI release metadata for version `1.5.1`.

## [1.5.0] - 2026-07-31

### Added

- Opt-in, allowlisted native-knowledge summaries for static-site and Obsidian
  mirrors, including governed identities, lifecycle, scoped review,
  verification, and freshness. Obsidian mirrors can additionally render native
  typed-relationship metadata.
- Native context, graph, knowledge, and MCP search responses now disclose exact
  response-layer totals, returned counts, and truncation through additive
  `bounds` metadata.
- A protected calibration sibling lifecycle through `llm-wiki docs calibration`
  and matching typed Python APIs. It freezes matching evidence from two
  independent documentation controls, admits a fresh cohort only after
  authority and isolation gates, runs three independent intake roles plus a
  source-cited verifier, and stops at a deterministic pre-labeling intake
  without changing the documentation-run contract or default priority policy.
- A provider-neutral OCI broker for the qualifying local profile. It invokes
  digest-pinned Docker or Podman images with fixed argument vectors, a
  sanitized environment, no network, a read-only root filesystem, dropped
  capabilities, bounded resources, a single size-limited result-file bind, and
  live adversarial denial probes that include over-limit and sibling-output
  attempts. External-broker contracts remain credential-free and require
  separately established host authentication; no provider SDK or adapter is
  included.
- Priority-blind standalone documentation calibration evidence: bootstrap and
  surface artifacts now preserve detector/language provenance, routes, bounded
  call/data-flow details, boundary confidence and gaps, and dependency metrics;
  `docs prepare` records a source-cited complete census and an evidence-only
  shadow without changing the v1 priority rule. Fail-closed preflight and
  mechanical verdict helpers support an external isolated calibration runner,
  while missing labels, holdout custody, or isolation cannot be represented as
  a candidate result.
- Agent-driven standalone documentation workspaces through `llm-wiki docs
  prepare|status|packet|record-result|verify|export` and matching typed Python
  APIs. Runs are explicit, resumable, provider-neutral, and isolated from the
  source project; the core creates deterministic evidence and local publication
  handoffs but invokes no model, installs no target instructions, and never
  deploys.
- Two baseline strategies: deterministic source bootstrap and path-safe
  adoption of an existing canonical wiki, including pages previously enriched
  by LLM-backed `llm-wiki` workflows. Adoption preserves legacy index-only
  inputs, pre-native manifest v4/surface pairs, and manifest v5 inputs while
  validating a marked v5 manifest/surface/knowledge trio as one committed
  projection. Runs record a source content-hash baseline and byte-preserving
  input-wiki snapshot provenance, generated ownership, semantic-page
  classifications, and explicit `require-current`, workspace-only
  `refresh-snapshot`, or limited `allow-unverified` freshness decisions.
- Versioned documentation run, worklist/readiness, agent packet/result, review
  ledger, verification, final-report, and model-routing contracts. Result
  reconciliation independently checks reported wiki paths, source/input hashes,
  and generated ownership; review findings are normalized into a stable ledger,
  while publication evidence is checked during export and verification.
- Credential-free host model routing for both `generic-agent` and `handoff`
  modes. Policies accept OpenAI-compatible, Anthropic, Google Gemini,
  local/self-hosted, and other provider families, including caller labels for
  Mistral, DeepSeek, Alibaba/Qwen, gateways, and cloud backends. Policies
  require low-cost defaults and reserve balanced/capability routes for
  configured escalation signals or explicit user overrides. The routing API
  returns serializable host-owned selection metadata and does not invoke a
  provider. Mistral, DeepSeek, Qwen, gateway, and cloud labels currently use the
  v1 `other` family; first-class backend/publisher/transport bindings are not
  included. Provider families and tiers are caller-maintained labels: the core
  includes no native provider adapter, current-price lookup, or proof of the
  concrete model used.
- Bundled `agent-docs` and `wiki-semantic-enhance` skills plus external-mode
  contracts in the user-doc, onboarding, usage, review, and publication skills.
  Standalone runs export hashed run-local copies rather than installing skills
  into the target project.
- A focused [standalone documentation guide](docs/standalone-documentation.md)
  covering source and enriched-wiki setup, trust/isolation, agent handoffs,
  result schemas, low-cost routing, Python APIs, refresh/resume behavior,
  builders, limitations, and troubleshooting.
- Bounded trigger lock waiting through `LLM_WIKI_LOCK_WAIT`, one-hour circuit
  breaker auto-recovery with `LLM_WIKI_BREAKER_TTL_SECONDS` control, and
  configurable helper runtimes through `LLM_WIKI_EXTRACTOR_TIMEOUT`.
- Typed return contracts for the supported Python API, a shared protocol
  version registry with documented migration rules, and stable
  `InvalidRequestError`, `WorkspaceStateError`, and `ArtifactIntegrityError`
  failure categories across every public API function.

### Changed

- Site and Obsidian enrichment now share a validated snapshot projection. The
  default remains disabled and byte-compatible, while portable enrichment uses
  public redaction unless a caller explicitly selects the internal profile.
- Calibration packet validation now uses one 16 MiB ceiling across the CLI,
  controller, and OCI broker. The broker previously retained a separate,
  unused 64 MiB ceiling even though it receives the direct packet bytes.
- Manifest v5 is the current native wiki format. Standalone adoption retains
  manifest v4/surface compatibility, distinguishes markerless v5 surface-only
  inputs from complete marked v5 trios, and exposes unevaluable inputs as
  unverified snapshot-only evidence instead of claiming current knowledge.
- Standalone result reconciliation refreshes the controller-owned native
  projection after accepted semantic Markdown changes and re-anchors generated
  ownership before later validation or dispatch.

### Deprecated

- Documentation calibration lifecycle APIs now use the canonical
  `prepare_calibration_run`, `get_calibration_run_status`,
  `admit_calibration_run`, `build_calibration_agent_packet`,
  `dispatch_calibration_agent`, `record_calibration_agent_result`,
  `verify_calibration_run`, and
  `use_calibration_host_broker_authenticator` names. The corresponding
  `prepare_p0_calibration_run`, `get_p0_calibration_run_status`,
  `admit_p0_calibration_run`, `build_p0_calibration_agent_packet`,
  `dispatch_p0_calibration_agent`, `record_p0_calibration_agent_result`,
  `verify_p0_calibration_run`, and
  `use_p0_calibration_host_broker_authenticator` compatibility aliases now emit
  `DeprecationWarning`.
- The bundled sample plugin is now `documentation-hooks`. The legacy
  `m4-documentation-hooks` sample ID remains a compatibility alias and emits a
  warning when used.

### Fixed

- Generated Mermaid diagrams now contextually escape bounded Unicode labels,
  validate plugin class names, percent-encode validated relative links,
  deduplicate graph edges, and omit excess visual detail independently of
  separately generated table projections.
- Generated agent prompts, repository instructions, and bundled wiki-mutating
  skills now respect effective Git ignore rules: ignored or indeterminate wiki
  paths remain local-only, while commits require a nonignored path plus
  explicit user and repository authorization.
- Dense module dependency diagrams now prioritize direct and cyclic
  relationships while bounding visualization edges; complete inbound and
  outbound dependency tables remain unchanged.
- Media discovery now ignores Markdown and HTML examples inside backtick code
  spans, while persisted surface asset maps retain only canonical `assets/`
  paths without changing lint warnings or static-site copying for page-local
  media.
- Static-site link rewriting and validation now ignore Markdown-looking links
  inside fenced code blocks and backtick code spans, while continuing to
  rewrite resolvable live links and reject broken or unsafe live links.
- CLI documentation generation once again includes per-command flow pages for
  `bootstrap`, `context`, `extract`, and `lint` when their implementations are
  provided by service modules.
- `sync` now recognizes an untouched `init` scaffold and requires `bootstrap`
  before manifest seeding, preventing generated index links to pages that do
  not exist.
- Public projection output now omits native-only actors, private identities,
  credentials, absolute paths, source snippets, and unapproved extensions.
- Live knowledge freshness now recomputes the effective generation-options
  commitment instead of assuming the recorded snapshot hash is still current.
- MCP knowledge tools reject malformed or noncanonical concept coordinates
  before constructing the source-backed query service.
- Windows guarded reads now hold rename-blocking directory handles throughout
  traversal and compare path/handle metadata using values with stable semantics
  across supported Python versions.
- Windows protected-tree verification now uses fresh, identity-bearing pathname
  metadata instead of incomplete directory-entry metadata while preserving
  strict single-link checks.
- Run-local documentation skill hashes now use platform-independent relative
  path ordering and canonical UTF-8/LF bytes, avoiding false integrity failures
  on Windows, and reject ambiguous NUL-delimited content. Existing affected
  workspaces require an explicit `docs prepare --refresh`; recorded hashes are
  never rewritten silently.
- Case-only protected-artifact collisions consistently preserve the original
  artifact on case-insensitive filesystems.

### Security

- Calibration state uses a dedicated protected root with application-level
  create-once numbered artifacts, guarded no-follow writes, atomic snapshots, a
  cross-platform controller lock, generation/head compare-and-swap checks,
  bounded canonical JSON, replay detection, and fail-closed crash recovery.
  These are same-user content-integrity controls, not authentication against
  the filesystem owner, root, or offline modification. Intake-role packets
  exclude priorities, credentials, host paths, and other-role outputs; the
  verifier receives only the three frozen, sanitized proposals.
- Generated prompt artifacts now apply best-effort credential-pattern
  redaction and report the number of matched values. This pattern matching is
  not secret detection, so generated artifacts still require review before
  sharing.
- External source roots now disclose same-owner and
  system-administrator-owned symlink resolution while rejecting links owned by
  another user. Protected artifact stores also support an optional cumulative
  payload quota, coordinated by the existing root lock.
- Standalone runs treat source trees, adopted wikis, target instructions, and
  live-service responses as untrusted evidence. Source plugins are disabled by
  default, helper/build preparation is explicit, symlink/non-regular/path-escape
  inputs and overlapping roots are rejected, writes are constrained to declared
  roots, live-service flags record permission without making a request or
  capture, and remote publication remains a separately authorized handoff.
- Existing-wiki adoption validates descriptor-pinned manifest, surface, and
  knowledge bytes, their exact marker hashes, cross-artifact commitments, and
  canonical Markdown snapshot before accepting a native projection. Artifact
  metadata never selects or executes source plugins.
- Frozen standalone run contracts now reject coercible trusted-field values,
  inconsistent intake/policy provenance, unsupported imported schemas,
  noncanonical source revisions, and missing or id/path-mismatched run-local
  skills. Compatible resume verifies the anchored baseline evidence before
  comparing current source/input state.
- Source-tree baselines now enforce count, 128 MiB per-file, and 2 GiB aggregate
  limits while streaming. CLI intake/result files are bounded before full
  allocation, and authorized builder output is spooled to workspace-local
  temporary files with only 10,000-byte stdout/stderr tails retained.

## [1.4.0] - 2026-07-12

### Added
- Heavy source scans now report their requested, resolved, and effective
  extractor concurrency before work begins. Lint profile JSON and CI JSON add
  optional execution-plan metadata, and resource-capacity failures receive
  cross-platform recovery guidance without automatic retries.

### Changed
- Generated agent instructions, update prompts, and bundled wiki workflows now
  serialize interactive heavy gates, use `--jobs 1`, distinguish broad context
  discovery from narrow supplied-diff work, and reserve `--jobs auto` for
  isolated terminals or capacity-controlled CI. The reference skill documents
  that context budgets bound output after a full inventory rather than scan
  cost, and that host watcher-limit symptoms do not prove an `llm-wiki`
  watcher leak.

## [1.3.1] - 2026-07-11

### Changed
- Agent instructions for reporting `llm-wiki` tool issues are now opt-in
  instead of enabled by default. Use `init --issue-reporting` to enable them for
  a new project, or `upgrade --issue-reporting` / `--no-issue-reporting` to
  change and persist the preference for an existing project. The guidance only
  creates local report files; it never submits or uploads them automatically.
  Re-running `init` without `--agent` now preserves the stored agent while
  refreshing these preferences.

### Fixed
- Source discovery now follows Git's trailing-space handling for `.gitignore`
  entries: unescaped trailing ASCII spaces are ignored, while `\ ` preserves a
  literal final space.

## [1.3.0] - 2026-07-11

Implements [#10 — Add reconstructable Python/FastAPI API contracts and explicit
surface backfill](https://github.com/Denissvgn/python-wiki-llm/issues/10).

### Added
- Reconstructable Python contracts: deep inventory now preserves every
  parameter kind and normalizes Pydantic field metadata, validators/config,
  enums, literals, and type aliases without importing target code.
- Syntax-only FastAPI contract analysis with composed router prefixes,
  parameter locations and aliases, declared responses/content types, an
  optional canonical `api-contracts.md` surface, and authoritative exported
  OpenAPI 3.0/3.1 JSON/YAML reconciliation.
- Explicit `sync --initialize-surfaces` backfill for flows, dependency
  architecture, and API contracts, including category/test filters, a no-write
  preview, broad-surface guards, and persistent manifest v4 surface policy.
- New bundled `wiki-reference` skill holding contract-level detail
  (extraction contracts including the Haskell helper and inventory schema,
  helper toolchains and caches, dependency reconciliation and lockfile
  `versions` metadata, static-site export profiles, and `llm-wiki context`).
  The install location follows the configured agent: `.claude/skills/` for
  claude (natively indexed), the platform-neutral `.llm-wiki/skills/` for all
  other agents — and the constraint block pointer is rendered per agent.
  `init` installs it (`--no-skills` to opt out; the choice persists in config
  and `upgrade --skills/--no-skills` overrides it), `upgrade` force-refreshes
  it and relocates an unmodified copy when switching agents, `uninstall`
  sweeps every known location but removes only unmodified copies, and
  `skills install` defaults its `--dest` to the configured agent's directory.
  `status` reports whether the installed copy is current, and `init` prints a
  hint about the other bundled skills (`llm-wiki skills list`).
- Agent constraint block now includes a "Report llm-wiki tool issues" rule:
  agents must record CLI misbehavior in per-issue report files under
  `llm-wiki-issues/` at the project root instead of silently working around
  it.

### Changed
- Generated Python signature and model tables now render normalized contract
  metadata, so existing generated pages may change on their next bootstrap or
  sync as a correctness update.
- `PyYAML>=6` is now a required runtime dependency for safely loading
  user-supplied OpenAPI YAML. FastAPI and Pydantic remain unnecessary runtime
  dependencies, and target application code is not imported for extraction.
- The injected agent constraint block (`AGENTS.md`, `CLAUDE.md`, …) was
  deduplicated and slimmed via progressive disclosure: rarely-needed contract
  detail moved to the `wiki-reference` skill and the block now carries
  pointers with explicit trigger conditions, cutting the block by roughly a
  third (~6k to ~4k tokens) with no contract content lost.

## [1.2.0] - 2026-07-08

### Changed
- Minimum supported Python is now 3.10; release automation covers Python 3.10 and 3.13
  across Ubuntu, macOS, and Windows.

### Fixed
- Media parsing now handles parenthesized Markdown targets, same-page
  reference-style images, fenced media examples, and local `srcset`
  candidates consistently across lint, asset indexing, surface indexing, site
  export, and built-site checks.
- `site export` mirrors every referenced media file that resolves inside the
  wiki root, including page-local media outside `assets/`, and stale exported
  media detection now uses one shared reducer for export operations and
  `site check` warnings.
- Internal links with Markdown titles, including safe parenthesized page ids,
  now resolve in the surface index.
- `lint` validates plain markdown links to media targets again: link-style
  references such as `[Download demo](assets/guides/tour/demo.mp4)` are
  existence-checked under `media_link_broken`, count their targets as
  referenced assets for `media_orphan` and the surface-index asset map, and
  are mirrored by `site export`.
- Docusaurus export no longer MDX-escapes the closing `</video>` line of a
  multi-line raw video embed, and opening media tags followed by a tab or
  `/>` are recognized as raw media HTML.

### Added
- Media lint now reports warning-level `media_outside_assets`,
  `asset_unrecognized_type`, and `media_symlink_escape` diagnostics, and the
  surface-index asset counts include an additive `other` media-type bucket for
  non-hidden unrecognized files under `assets/`.
- User documentation usage media support: `lint` now validates local image and
  video references with stable media categories, the wiki surface index records
  `assets/` counts and page-to-asset references, and `site export` mirrors
  referenced assets into static-site output with separate asset operations.
- Built-site checks now validate `<img>`, `<video>`, and `<source>` media
  targets in both `http` and `file` link modes, and user-profile site checks
  warn when primary docs have no usage media.
- Bundled `usage-examples` agent skill plus autonomous-agent schema guidance
  for attaching evidence-linked screenshots or recordings under
  `assets/<surface>/<page-stem>/` and validating the media pipeline before
  publishing.
- Bundled `attack-surface` agent skill (from the 2026-07-04 self-hosted
  workflow review): defensive security-review preparation — prepare extractor
  helpers, run `extract --deep --read-only`, seed required coverage from
  `SECURITY.md`, treat data-flow gaps as unknown surface (never as
  evidence of safety), supplement bounded flow walks with a source-level
  sink scan, and write a prioritized `AS-NNN` exposure report with a
  security-model coverage matrix that hands suspicious paths to deeper
  review. Installable and exportable through the `skills` command group
  and shipped as wheel package data.
- Bundled `wiki-bootstrap` agent skill (from the 2026-07-04 skill spec): the
  first-adoption workflow for an existing codebase — prepare extractor
  helpers through the CLI, run deterministic `bootstrap --depth full
  --format json`, triage the summary, complete P0 pages then a
  centrality-ranked (`fan_in`-weighted) budgeted semantic pass, write an
  explicit `bootstrap-remainder.md` backlog with stable `WB-` item IDs for
  deferred pages, validate with `lint --strict`/`ci-check` to convergence,
  and commit the wiki separately. Installable and exportable through the
  `skills` command group and shipped as wheel package data.
- Bundled `dep-audit` agent skill for dependency-cycle,
  undeclared-dependency, and unused-dependency triage from existing lint,
  ci-check, review JSON, and wiki dependency outputs. The workflow requires
  source verification before source, manifest, or wiki edits and records
  deferred dependency findings explicitly.
- Bundled `doc-review` agent skill for documentation review follow-through
  from review JSON, branch diffs, patch findings, lint, or sync diagnostics.
  The workflow validates findings against source truth, updates semantic wiki
  or source-doc surfaces, runs lint/ci-check, and preserves unresolved
  findings with rationale.
- Bundled agent skills: the package now ships reusable `SKILL.md` workflow
  directories (Claude Code-compatible) under `llm_wiki_cli/skills/`, starting
  with `wiki-sync` — the post-change documentation loop (deterministic `sync`,
  semantic-only prose pass, `lint --strict` validation loop, separate
  `docs(wiki):` commit) with its guardrail reference.
- New `skills` command group: `llm-wiki skills list`, `llm-wiki skills
  install` (into a project's `.claude/skills/`), and `llm-wiki skills export
  --dest <dir>` (any destination, e.g. a personal `~/.claude/skills`).
  Existing identical files are kept, and locally edited skill files are never
  overwritten without `--force`.

## [1.1.0] - 2026-06-28

### Added
- **First-class Haskell source support** — `.hs` and `.lhs` files are now
  discovered as built-in source files, extracted through an explicitly prepared
  helper-backed GHC parser, rendered in generated wiki pages, and included in
  declared-module dependency maps.
- Haskell inventory is syntax-only in this release: it records module names,
  imports, top-level signatures and values, and type-oriented declarations
  without typechecking the target project, starting Haskell Language Server, or
  reconciling Cabal, Stack, or Nix dependency manifests.

### Changed
- Haskell helper preparation now documents GHC 9.6.x as the supported release
  line, treats newer GHC 9.x releases as best-effort, and fails clearly for
  malformed or too-old GHC version output.
- The default CI does not require GHC; real-compiler Haskell validation remains
  opt-in through environments where GHC is present.

## [1.0.0] - 2026-06-23

### Added
- Deep extraction now captures decorated functions defined inside other
  functions (e.g. factory-registered `@app.route`/`@server.tool` handlers) in an
  optional `nested_functions` field, so framework entry points registered inside
  a factory are detected. This surfaces MCP tool/resource handlers and similar
  nested handlers as user-flow entry points.
- Deep extraction now records an optional per-function `calls` list of in-body
  call targets (additive under `llm-wiki-extract/v1`; omitted when empty and
  absent in slim mode). A new internal `resolve_call_edges` resolver maps those
  calls to project symbols, tagging each caller→callee edge `internal`,
  `external`, or `unresolved`. This is the call-edge foundation for
  user-flow documentation.
- Deep extraction now records optional `all_exports` (names listed in `__all__`)
  and `main_block` (presence of an `if __name__ == "__main__"` guard) file-level
  fields (additive under `llm-wiki-extract/v1`; omitted when absent or in slim
  mode). A new internal `entrypoints` service detects user-reachable entry points
  (public API, framework-decorated CLI/HTTP/MCP handlers, and `__main__` /
  console-script processes) and assembles bounded, de-cycled user-flow call paths
  from the resolved call edges.
- `bootstrap` now generates `flows/` pages — one per detected entry point — each
  rendering a Mermaid `sequenceDiagram` of the resolved call path (dashed arrows
  mark external/unresolved calls) plus a semantic `Behavior` placeholder for the
  agent to fill in. `index.md` gains a grouped "User Flows" section, the JSON
  summary reports a `flows` count, and `--skip-flows` opts out. New pure
  `services/diagrams.py` provides reusable Mermaid `sequence_diagram` and
  `flowchart` renderers.
- `lint` (and `ci-check`) now validate `flows/`: a user-flow page whose entry
  point no longer exists is reported as `stale_flows` (existing broken-link and
  orphan checks already cover flow pages). `sync` re-indexes existing flow pages
  into the "User Flows" section without rewriting them. `extract --deep` now
  emits an optional top-level `entrypoints` array. README and generated agent
  instructions document the `flows/` page type.
- `sync` now regenerates flow-page diagrams from the current code when a wiki
  already contains flow pages, preserving any human-edited `## Behavior` section
  (subject to `--no-preserve-semantic`) and only rewriting pages whose generated
  content changed. Projects bootstrapped with `--skip-flows` are left untouched.
- Full `bootstrap` now renders generated entity `## Relationships` sections and
  module `## Local dependency map` sections with bounded Mermaid diagrams,
  compact tables, sanitized links, cycle highlighting, external package counts,
  and concise empty-state notes.
- `lint` now validates generated entity/module Mermaid `click` links as hard
  broken-link issues and emits warning diagnostics for over-large generated
  diagrams without failing old wikis that do not have those sections yet.
- Generated `index.md` is now a registry-backed landing page with a surface
  overview table, counts for every page kind, grouped user-flow links,
  dependency architecture links only when those pages exist, and a log link.
  `sync` preserves custom top-level index sections by default while
  regenerating the landing-page structure.
- Supported public integration surfaces include static-site export and checks,
  documentation graph queries through MCP, Python API context filters,
  deterministic plugin component types, migration and upgrade commands, and
  self-hosted documentation workflows.
- Cross-platform behavior covers Ubuntu, macOS, and Windows. Current Python
  requirements are declared by the package metadata.

## [0.6.2] - 2026-06-23

### Fixed
- Preserve custom top-level `index.md` sections during `sync` by default, so
  extra wiki page categories such as `config_docs/` remain linked and
  `lint --strict` does not report them as orphans after every sync.

## [0.6.1] - 2026-06-14

### Fixed
- Align Go, Rust, and TypeScript extractor inventory loader return annotations
  with their empty-dict fallback behavior, and add contract coverage to prevent
  the optional return type from regressing.

## [0.6.0] - 2026-05-30

### Added
- Preserve user-authored semantic fields during `sync` by default, including metadata-only line-number updates, and add `--no-preserve-semantic` to explicitly disable that preservation. The sync manifest now records semantic hashes and generated semantic snapshots for this merge behavior.

## [0.5.2] - 2026-05-10

### Added
- **Codebase source-adapter support** — `extract` now emits stable
  `llm-wiki-extract/v1` JSON, `extract` and `context` support explicit
  `--output`, `--read-only`, and `--allow-external-src`, bootstrap supports
  `--format json` summaries and `--source-adapter`, and `llm_wiki_cli.api`
  exposes supported extraction/context calls for library consumers.

## [0.5.1] - 2026-05-09

### Changed
- Generated agent instructions and default sync prompts now require a semantic
  enrichment pass after deterministic `sync`, so new or generic wiki pages are
  not considered complete just because structural lint passes.

## [0.5.0] - 2026-05-09

### Added
- **Lint and sync performance runtime** — shared source snapshots, persistent built-in inventory caching, cache diagnostics, and opt-in `--jobs` parallel extraction for `lint`, `sync`, and `ci-check`.
- **Lint profiling** — `llm-wiki lint --profile` emits one JSON object with lint issues, diagnostics, phase timings, and optional cache stats.
- **Prepared extractor helpers** — new `llm-wiki prepare-extractors` command prepares TypeScript, Go, and Rust helpers ahead of time, with helper cache resolution through `--cache-dir`, `LLM_WIKI_CACHE_DIR`, or `.git/llm-wiki-extractors/`.
- **Go toolchain override** — `LLM_WIKI_GO` selects the Go executable used for helper preparation, with clearer diagnostics when Go is found but cannot run.
- **Lint speed analysis** — documented the optimization phases and follow-up performance work.

### Changed
- `sync` now uses the same deep-inventory cache and `--jobs` execution path as `lint`, while preserving normal manifest and page output behavior.
- `lint --profile` now remains valid JSON even when source extraction fails; extractor failures are returned as `extractor_failure` issues and still exit nonzero.
- `ci-check --report` now treats the report path as an explicit output destination, allowing absolute paths and relative paths outside the project root.
- Built-in TypeScript, Go, and Rust extraction no longer installs dependencies or compiles helpers during lint, CI, sync, bootstrap, migrate, or extract runs.
- Relationship generation uses an indexed import resolver and small sync diffs build relationships only for affected entities.
- Generated agent instructions now recommend `sync --jobs auto`, strict lint with jobs, helper preparation, broad-diff handling, and `LLM_WIKI_GO` when needed.

### Fixed
- `sync` repairs manifests with missing or malformed source hashes without modifying wiki pages.
- `sync` stops unusually broad source diffs before page writes unless `--force` is provided.
- `sync` avoids no-op rewrites for unchanged generated pages and summarizes unchanged files instead of printing one line per skipped source.
- Entity name collisions across modules and languages are handled consistently during incremental sync, including index and module links.
- Local metrics writes are best-effort and no longer fail validation commands when the metrics file cannot be written.
- Go helper preparation distinguishes "Go not found" from "Go found but failed to run", uses helper-cache-local `GOCACHE` when needed, and preserves user-provided Go cache settings across platforms.
- Windows CI compatibility improved for helper cache paths, executable casing, and environment variable casing.

## [0.3.41] - 2026-05-07

### Added
- **Obsidian Integration** — `llm-wiki obsidian export|check|install-plugin` mirrors the canonical wiki into an Obsidian vault with frontmatter, wikilinks, related links, sidecar human notes, and a desktop companion plugin
- **MCP Server** — optional `llm-wiki mcp` command exposes read-only wiki tools/resources over stdio or local Streamable HTTP, including wiki search, entity/module fetch, context payloads, lint checks, and status
- **Plugin & Skills Marketplace** — local-only `llm-wiki install` plus `llm-wiki plugins list|remove|validate`; manifest-gated plugins can add extractors, prompt templates, lint rules, and managed agent skill blocks
- **Team Features** — shared `.llm-wiki/team.json` policy, `llm-wiki team init|check|resolve-conflicts`, team prompt-template defaults, required plugin checks, team convention linting, and conservative generated-wiki conflict resolution
- **Wiki-as-Context Protocol v1** — `llm-wiki context --request FILE|-` accepts versioned JSON context requests and returns stable success/error envelopes for agents, IDEs, and CI tools
- **Agent Quality Layer** — strict wiki validation (`lint --strict`), `ci-check` reports, opt-in validation hooks, local metrics, smart prompt change-type guidance, and static `llm-wiki review`

### Changed
- PyPI distribution renamed to `agent-wiki-cli`; the installed `llm-wiki` command and `llm_wiki_cli` import package remain unchanged.
- Generic agent instructions now use `AGENTS.md` for new installs and upgrades; legacy `.agents.md` files are still supported for cleanup but are not automatically migrated.

### Fixed
- Bootstrap workflow pages now link to collision-aware module pages when multiple modules share a stem, such as `models_task.md` and `schemas_task.md`.
- Migrate now repairs legacy workflow links like `../modules/task.md` per workflow using path-aware call graph metadata.
- Lint no longer double-counts broken workflow links already reported by the general markdown link pass.
- Restore CI compatibility for Python 3.9 and Windows, including MCP optional-dependency messaging and Windows path normalization in MCP results.
- Context protocol and MCP callers now receive structured extractor failure errors instead of terminating the process.

## [0.3.28] - 2026-05-02

### Added
- **`llm-wiki upgrade` command** — refreshes all framework-managed artifacts (schema constraint blocks, git hooks, wiki dirs, `.gitignore`) in a single idempotent command; supports agent switching via `--agent`
- **Context-optimized extract** — `--changed` flag restricts extraction to files modified in the last commit; `--summary` produces compact class/function-name-only output; `--paths FILE...` extracts specific files for drill-down
- **Chunked `llm-wiki migrate`** — `--chunk-size`, `--chunk`, and `--plan-chunks` split large legacy migrations into bounded page-operation batches
- **GitHub community health files** — code of conduct, security policy, and issue templates tailored to the CLI's local-agent workflow

### Changed
- Shared schema utilities extracted to `services/schema.py` — constraint block markers, `build_schema_content()`, `strip_wiki_block()`, `replace_schema_block()` now centralised; eliminates duplication across `init_cmd`, `uninstall_cmd`, `bootstrap_cmd`
- Source extraction skips more generated dependency/environment directories, including arbitrary virtualenv `site-packages` layouts, PEP 582 `__pypackages__`, `.nox`, `.direnv`, JS package-manager caches, and Go/Rust `--only-files` paths inside excluded trees

### Fixed
- Prevent wiki auto-sync bot commits from recursively triggering the post-commit hook.
- Preserve Python relative import levels in deep extraction and resolve relative import relationships correctly.
- Avoid wiki page collisions for same-directory multi-language files that share a stem.
- Apply `.gitignore` filtering consistently before TypeScript, Go, and Rust extractor subprocesses run.
- Deprecate qualified entity pages correctly during incremental sync after source deletion.
- Handle local markdown anchors and `mailto:` links correctly during wiki linting.

## [0.1.5] - 2026-04-11

### Added
- **Docker/Compose wiki support** — `bootstrap` now discovers Dockerfiles and docker-compose/compose YAML files, parses them, and generates structured `infrastructure/` wiki pages with build stages, ports, env vars, volumes, services, and cross-references to Python modules for COPY targets
- **Dockerfile parser** — line-based parser extracts FROM (multi-stage), EXPOSE, ENV, VOLUME, COPY/ADD, WORKDIR, ARG, LABEL, ENTRYPOINT, CMD, HEALTHCHECK; handles continuation lines
- **docker-compose parser** — lightweight line-based YAML parser (zero dependencies) extracting services, ports, volumes, environment, depends_on, command, networks, named volumes
- **`infrastructure/` wiki section** — new directory alongside entities, modules, workflows; scaffolded by `init`, populated by `bootstrap`, indexed in `index.md`
- **Infrastructure lint checks** — `lint` now detects undocumented Docker files and stale infrastructure pages
- **Compose parser rewrite** — arbitrary-depth nesting for deploy/healthcheck/depends_on/build, inline YAML list parsing (`["CMD", ...]` and `[infra]`), lazy list-to-dict promotion fixing environment/build/depends_on returning empty lists
- **Recursive Docker file discovery** — `get_docker_inventory()` now searches subdirectories and detects non-standard compose filenames (e.g., `core.yml`, `infra.yml`) via content-based heuristic

### Fixed
- Compose parser flush-list bug — nested key:value blocks (environment, build, depends_on, healthcheck, deploy) were overwritten with `[]` on the next sibling key
- Dockerfile discovery no longer matches `.md` documentation files as Dockerfiles
- **Docker inventory in prompts** — `generate-prompt` and `extract` now include Docker/Compose file inventory for agent context
- **`status` command** — displays wiki directory, configured agent, installed hooks, circuit breaker state, and page counts
- **`config.py` module** — centralized `DEFAULT_WIKI_DIR`, `AGENT_CHOICES`, `CLI_AGENTS`, `IDE_AGENTS` constants and `validate_path()` utility
- **Path validation** — `--wiki-dir` and `--src-dir` arguments are validated to prevent path traversal; rejects paths outside the project root
- **`.gitignore` auto-entries** — `init` appends llm-wiki temp file patterns (`.git/llm-wiki-*.txt`, `.lock`, `.json`, `.log`) to `.gitignore`
- **Global error handler** — `cli.py` catches unhandled exceptions and prints a friendly message instead of a raw traceback
- **`generate-prompt` command** — builds a diff + AST sync prompt and writes it to `.git/llm-wiki-prompt.txt` for pasting into IDE agent chats; supports `--print`, `--no-diff`, `--output`, `--wiki-dir`, `--src-dir`
- **IDE agent hook** — `install-hook` now installs a prompt-generation post-commit hook for `copilot`, `cursor`, and `generic` agents (instead of skipping); prints a reminder box after every commit
- **Agent config persistence** — `init` writes `{wiki_dir}/.llm-wiki-agent` so `install-hook` and `generate-prompt` automatically pick up the chosen agent without requiring `--agent` every time
- **`install-hook --agent` and `--wiki-dir` flags** — explicit override of the persisted agent config and wiki directory path
- **Agent install check** — `init` warns (without blocking) when a CLI agent (`claude`, `aider`, `opencode`) binary is not found on PATH
- **IDE-aware instructions** — `copilot`, `cursor`, and `generic` schema files now include an explicit "How to sync the wiki" section describing the `generate-prompt` workflow
- **`--wiki-dir` flag for `init`** — scaffold the wiki at a custom directory path instead of the default `docs/llm_wiki`

### Changed
- `install-hook` for CLI agents (`claude`, `aider`, `opencode`) now bakes the agent name directly into the post-commit script (`--agent <name>`) rather than relying on the default
- `install-hook` for IDE agents no longer skips installation — it installs the prompt-generation hook instead
- Standardized exit codes: `init`, `hook`, and `trigger-agent` now use `sys.exit(1)` on error paths (matching `lint`)
- `trigger-agent` prompt template now respects `--wiki-dir` instead of hardcoding `docs/llm_wiki`
- Expanded directory exclusions in `extract` — skips `env`, `.tox`, `node_modules`, `__pycache__`, `.eggs`, `build`, `dist`, `.git` in addition to `venv`/`.venv`
- Shell hook scripts now quote `"$CLI"` and shell variables for paths containing spaces

### Fixed
- **Python 3.9 crash** — added `from __future__ import annotations` to `init_cmd.py` and `hook_cmd.py` (used PEP 585/604 syntax without import)
- **Windows lock size** — `msvcrt.locking()` now locks 4096 bytes instead of 1 byte in `lockfile.py`
- **Windows unlock** — prints warning to stderr instead of silently swallowing `OSError` on unlock
- **Circuit breaker** — `trigger-agent` now records failure when `git diff` raises `CalledProcessError` (was silently returning)
- **Version write validation** — `write_version()` raises `ValueError` if the regex doesn't match (was silently writing unchanged content)
- Removed debug comment (`# Debug sync`) from `cli.py`

### Removed
- **`storage.py`** — removed unused `WikiStorage` class and `pydantic` runtime dependency (zero dependencies now)

## [0.1.1] - 2026-04-11

### Added
- New agent targets: `aider` (`.aider.conf.yml`) and `opencode` (`.opencode/instructions.md`)
- Improved agent constraint templates with structured sections and agent-specific preambles
- GitHub Actions CI matrix: Python 3.9 / 3.12 / 3.13 on Ubuntu, macOS, Windows
- PyPI publish workflow via OIDC trusted publisher on `v*` tags

### Fixed
- Python 3.9 compatibility: added `from __future__ import annotations` to source files using PEP 604/585 type hint syntax
- Windows: `os.rename()` → `os.replace()` in circuit breaker for atomic state writes on NTFS
- Windows: lock file opened in `w+` mode so PID can be read back through the lock's own file descriptor
- GitHub Actions: bumped `actions/checkout` to v6 and `actions/setup-python` to v6 (Node.js 24)

## [0.1.0] - 2026-04-11

### Added
- **Core CLI** with 8 subcommands: `init`, `extract`, `lint`, `install-hook`, `trigger-agent`, `bootstrap`, `bump`, `uninstall`
- **AST extraction** via Python `ast` module — deep mode extracts docstrings, attributes with types/defaults, method signatures, decorators, imports
- **Wiki bootstrap** — generates entity, module, and workflow pages from existing codebases with cross-reference relationship graphs
- **Wiki linting** — validates broken links, orphan pages, entity/module/workflow consistency against live AST (CI-compatible exit codes)
- **Post-commit automation** — detached background hook spawns LLM subagent with diff + AST context to autonomously update wiki
- **Agent support** — Claude Code, Aider, OpenCode (headless CLI); Cursor, Copilot, Generic (schema-only)
- **Semantic version bumping** — auto-detects pyproject.toml, setup.cfg, package.json, VERSION; patch on commit, minor on push (opt-in hooks)
- **Safety fuses:**
  - File-based exclusive lock (fcntl/msvcrt) prevents concurrent wiki syncs
  - Circuit breaker auto-disables after 3 consecutive subagent failures
  - Configurable timeout for subagent processes (default 5 min)
  - Diff size guard skips sync on oversized commits (default 1000 lines)
- **Workflow detection** — call-graph analysis identifies cross-module functions touching 3+ internal modules as workflow candidates
- **Clean uninstall** — safely removes hooks, strips constraint blocks from agent schema files, preserves user content
- **Cross-platform locking** — fcntl on POSIX, msvcrt on Windows
- **CI** — GitHub Actions matrix (Python 3.9–3.13, Linux/macOS/Windows) + PyPI publish on tag

[Unreleased]: https://github.com/Denissvgn/python-wiki-llm/compare/v6.5.0...HEAD
[6.5.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v6.4.0...v6.5.0
[6.4.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v6.3.0...v6.4.0
[6.3.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v6.2.0...v6.3.0
[6.2.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v6.1.1...v6.2.0
[6.1.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v6.1.0...v6.1.1
[6.1.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v6.0.0...v6.1.0
[6.0.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v5.0.0...v6.0.0
[5.0.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v4.1.1...v5.0.0
[4.1.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v4.1.0...v4.1.1
[4.1.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v4.0.1...v4.1.0
[4.0.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v4.0.0...v4.0.1
[4.0.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v3.3.0...v4.0.0
[3.3.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v3.2.0...v3.3.0
[3.2.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v3.1.0...v3.2.0
[3.1.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v3.0.0...v3.1.0
[3.0.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.5.0...v3.0.0
[2.5.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.4.0...v2.5.0
[2.4.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.3.2...v2.4.0
[2.3.2]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.3.1...v2.3.2
[2.3.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.3.0...v2.3.1
[2.3.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.0.2...v2.1.0
[2.0.2]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.0.1...v2.0.2
[2.0.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v2.0.0...v2.0.1
[2.0.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.8.1...v2.0.0
[1.8.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.8.0...v1.8.1
[1.8.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.7.0...v1.8.0
[1.7.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.6.0...v1.7.0
[1.6.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.5.1...v1.6.0
[1.5.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.5.0...v1.5.1
[1.5.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.4.0...v1.5.0
[1.4.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.3.1...v1.4.0
[1.3.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.3.0...v1.3.1
[1.3.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.6.2...v1.0.0
[0.6.2]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.6.1...v0.6.2
[0.6.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.6.0...v0.6.1
[0.6.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.5.2...v0.6.0
[0.5.2]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.3.41...v0.5.0
[0.3.41]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.3.28...v0.3.41
[0.3.28]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.1.5...v0.3.28
[0.1.5]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.1.1...v0.1.5
[0.1.1]: https://github.com/Denissvgn/python-wiki-llm/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/Denissvgn/python-wiki-llm/releases/tag/v0.1.0

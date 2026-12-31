# Automation

[Back to README](../README.md) · [Command reference](cli-reference.md)

Keep wiki maintenance explicit and use CI to check the committed result.
Choose the [full integrity gate](#install-the-full-integrity-gate) for blocking
validation or the [doctor dashboard](#strict-doctor-dashboard) for knowledge
health diagnostics. [Manual agent triggers](#manual-agent-triggers) and
[cleanup of retired hooks](#git-hook-retirement) are described separately.

The default [branch ownership mode](cli-reference.md#wiki-ownership) lets each
branch refresh its wiki. With `trunk` ownership, only the trunk and configured
writer branches may write it. Other branches can preview changes and report
pending refreshes. Neither mode grants a CI job permission to publish.
For broad changes, review the dry-run plan and obtain approval before using
`sync --force`. The [broad refresh guide](cli-reference.md#broad-refreshes)
explains the fixed limits and how to verify the result.

For the published 6.5.0 CLI, use
`uvx --from agent-wiki-cli==6.5.0 llm-wiki` in place of `llm-wiki`.
For checkout-only interfaces, install the engine and CLI into the checkout's
virtual environment as described in the [source setup](wiki-guide.md#working-from-source),
then invoke `.venv/bin/llm-wiki`. A package version and an Action commit pin
identify different components.

## Install a GitHub wiki candidate workflow

Start with a reviewed `.llm-wiki/publication.json` in the consumer repository.
Use `architecture.baseline: bootstrap-source` for a new project, or
`existing-wiki` for a managed native wiki. Map the repository's authored
Markdown to public pages and give each topic an owner. The
[source-only example](../examples/sibling-wiki/README.md) includes a complete
configuration, authored pages and a local copy of a manual wiki.

Set `ACTION_COMMIT_SHA` to the full 40-character commit that provides the
candidate action. From the consumer repository, preview and install its
read-only workflow.

```bash
llm-wiki install-ci --profile documentation --action-ref "$ACTION_COMMIT_SHA" --dry-run
llm-wiki install-ci --profile documentation --action-ref "$ACTION_COMMIT_SHA"
```

Commit the generated `.github/workflows/llm-wiki-candidate.yml` with the
publication configuration. For a checked-in copy of an existing public wiki,
add `--target-dir path/to/wiki-copy` to the installer command. Omitting it
requests an artifact-only candidate and requires mappings suitable for an
empty target. Use `--src-dir` for a managed native wiki built from a source
directory below the consumer root.

The workflow uses a pinned provider and the checked-out consumer commit. It
prepares the selected language helpers, checks existing native evidence
against its sources, and retains the candidate, diff and receipt for review.
On a pull request, the action reads accepted baselines and decisions from the
base commit. To recheck a previously reviewed source after its approvals have
landed, select the ref containing the accepted records in the manual workflow
and supply the original source commit in `source-revision`. Follow the
[candidate review guide](sibling-wiki-candidates.md) to resolve a finding at
its declared edit location. See the
[candidate action](../integrations/wiki-candidate/README.md) for direct use,
policy inputs and artifact outputs.

## Install the read-only drift workflow

The optional `drift` profile checks whether a pull request or merge queue run
leaves the committed wiki out of date. It compares a pull request with the
commit where it branched off, and a merge group with its parent in the queue.
Accepted settings come from `main` as it is when the job runs. Findings appear
in the job summary and in annotations. GitHub keeps the full JSON report for
seven days. The job changes no files and posts no comments.

| Result | Job | Meaning |
|---|---|---|
| `clean` | Passes | All required checks completed without unresolved required drift. Review items may remain. |
| `drift` | Passes | The check found required structural drift or a policy violation. |
| `incomplete` | Fails | Required evidence is missing, so the check could not decide. |

The job is advisory and also passes when it finds drift. Leave it out of
required checks and keep the
[full integrity gate](#install-the-full-integrity-gate) for blocking
validation. To run the same comparison locally, use
[`sync --check`](cli-reference.md#sync).

The check compares the structure of the pages with what `sync` would write for
the same commit: which pages exist, and their signatures, tables and links. It
does not compare descriptions, because people can edit them. A pull request
that changes only docstrings therefore ends `clean`.

The summary lists what the wiki does not cover as an advisory gap, without
failing the job:

- files in languages without an extractor, such as shell scripts or Java
- source files that cannot be parsed, and Go or Rust files below `testdata`
  or `vendor`
- submodules, because a plain checkout leaves them empty
- gaps that are older than the pull request, such as a page that somebody
  edited without a `sync`

A gap counts as older if the pull request touches nothing that any page
depends on. Otherwise it must be the same before and after the change, on a
page that the change leaves as it is.

A gap makes the job end `incomplete` only if the change itself causes it.

| Change | What to do |
|---|---|
| It adds or edits a source file that cannot be parsed. | Correct the file. To keep it as it is, first exclude it with a [source selection](wiki-guide.md#source-selection) in a separate pull request. |
| It changes code, and a `sync` would then drop a description that differs from the docstring, usually because somebody edited it. An example is a renamed function. The report names the row. | Move the text to the page's Description section or to a page in `guides/`. Then run `sync` and commit the result. To keep the text in the table, run `sync`, put it in the new row and run `sync` again. |
| It edits or deletes a module, entity, flow or workflow page by hand. | Run `sync` to record the edit and commit the result. Not all text stays, see [What `sync` keeps](#what-sync-keeps). |
| It adds a second script with the name of an existing one, such as another `main.py`. The page of the first one then gets a new name, and a page that you wrote still links to the old one. | Correct the link that the report names. |
| It gives the flow page of a script a new name in this way or by renaming the script, and somebody has written its Behavior section. | The check cannot tell whether the text has moved, so the job stays `incomplete` for this pull request. Compare the two pages yourself. |
| It edits a `.gitignore` file or the source selection, so that other files are selected. | Review which sources it adds or removes. |
| It puts a symbolic link in place of a wiki page, an ignore file or a setting. | Use a regular file. |
| It changes code, but a helper or a page's source is missing for the check, such as a file in a submodule. | Prepare the helper, or generate the wiki from a plain checkout. |
| It changes code in a Rust project with well over 1,000 files. The extractor reads such a project in parts and cannot link all methods. | Run `sync` and review the affected pages yourself. |

A `drift` result can include pages that were already out of date on `main`.
The report marks them as `base-debt` if the pull request did not affect them.
Run `sync --check` without `--diff` to see everything that is out of date,
including descriptions that the next `sync` would drop.

### What `sync` keeps

`sync` keeps hand-written text only in these places:

- the Description section and the descriptions in the tables of a module or
  entity page
- the Behavior section of a flow or workflow page
- the Notes section of an infrastructure, dependency, load-order or API
  contract page
- sections that you add to the index, with a heading that starts with `# ` or
  `## ` and a title that the index does not use itself
- pages in `guides/`

Everything else disappears:

- **Text that you add to a module or entity page**, such as another section,
  stays until `sync` writes the page again. That happens when its source
  changes, when it gets a new name, and with the first `sync` after an upgrade.
  Neither `sync` nor the check warns you.
- **Changes to what `sync` has written**, such as the lines below `## Methods`,
  and text that you add to other pages disappear with the next `sync`. Until
  then, the check reports them. In the sections `## Relationships` and
  `## Local dependency map`, `sync` only does this when a source file changes, so
  undo such a change yourself.

A Description follows the docstring until you edit it. If the docstring has
headings with one or two `#`, each part between them counts separately:

- A part that you edit stays as it is, until its heading leaves the docstring.
- A part that you delete comes back when `sync` writes the page again.
- Headings with one or two `#` that you add disappear when `sync` writes the
  page again, together with the text below them. Use `### ` for your own
  headings, and leave those of the docstring as they are.

In a table, edit only the Description column. `sync` restores all other cells.
If it can no longer tell to which row a description belongs, for example because
you have added a row or changed a name, it stops and names the table. Undo the
change, then run `sync` again. If a type has several methods with one name and
one of them comes or goes, `sync` can also stop without a change of yours. Then
clear the cells of all rows with this name, run `sync`, and put your text into
the right row.

To make an edited page follow the docstring again, delete it and run `sync`.
Its edited table descriptions go as well.

A Behavior or Notes section ends at the next line that starts with `## `. Lines
in a fenced code block are no headings. Close every block, because `sync` can
only guess where an open one ends.

If a flow or workflow page with your Behavior text has to go, because its entry
point has a new name or is gone, `sync` stops and names the page. Move the text
first, then run `sync --force`. A workflow page and its text stay if the function
still makes most of the same calls and its page keeps the name. This is the case
if you move it to another file, or rename `release` to `_release`.

If somebody removes the generated sections of a flow or workflow page, or puts
a page of their own in its place, `sync` leaves the page alone from then on.
Run `sync` before you commit such a change. The check then reports `drift` for
this change only. To generate the page again, delete it and run `sync`.

### When code moves

The page of a class belongs to this class, not to its name. When code moves,
`sync` finds the class again, and your text stays with it:

- A class that moves to another file keeps its page. If no other file has a class
  with this name, the name is enough, unless hardly anything else fits.
- If other files have a class with the same name, `sync` needs one of these
  signs: only the name of the file has changed, the docstring starts with the
  same line or paragraph, or most members are the same and one of the two has no
  docstring. A sign that another one of these classes shares does not count.
- A class that goes away leaves its page as history, with a line at the top that
  says so. When it comes back to its file, it gets this page back. If the file
  was gone as well, it has to come back unchanged, and before you have run `sync`
  with a newer version of Agent Wiki.
- If something else needs the name of such a page, the old page gets a longer
  name, such as `old_Shop.md` or `Shop_2.md`. `sync` lists every new name.
- If a file defines a class more than once, for example once for each operating
  system, each page follows the definition that resembles it most. If a removed
  one comes back in place of another, `sync` recognizes it if several docstrings
  show it, or if the whole file is as it was then. Otherwise the page of the
  other one stays. If you change several of these definitions in one commit, or
  give one of them the docstrings of another one, check that your text is still
  on the right page.

If `sync` is not sure, the class starts with a new page, and the old one stays
as history. If a class moves and leaves another one with its name behind, for
example for old imports, the text stays with that one. If you expected your text
to move, copy it yourself.

The page of a file keeps your text when the file moves to another folder, unless
another file has the same name. If the file itself gets a new name, it starts
with a new page, and the old one stays as history.

A few things remain for you:

- Links in `guides/` still use the old name. `llm-wiki lint` lists those that
  lead nowhere now.
- `sync` never overwrites a page that it has not created. It stops and names it.
- With a governance ledger, a page name stays with its concept, also after this
  has another name. If a class or file elsewhere needs it, `sync` stops before it
  changes anything and says what to do. Usually, you move the old page out of the
  wiki and run `sync` again.
- If only the case of a name changes, such as `Url` and `URL`, Git misses it on
  most computers with macOS or Windows. `sync` prints a command that records the
  new name. Without it, the check reports `drift` for this page.

### When you merge branches

If two branches have both run `sync`, merging them gives conflicts in the index
files of the wiki, and sometimes on pages. Resolve the conflicts in the source
first. Then run these commands:

```bash
llm-wiki team resolve-conflicts --write --src-dir . --wiki-dir docs/llm_wiki
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki
git add docs/llm_wiki
```

The first command resolves every conflict that nobody has to decide. If both
branches have changed the same text, the conflict marks stay around it, and the
command names the page. Edit such a page before you go on. In a table, leave
only one row for each name.

`sync` then combines both branches. It reads their complete versions from Git,
so every class and file gets one page with the text of either branch. Text that
somebody has written wins over a docstring. If only one branch has changed a
text, the changed one stays. At the end, `sync` names every text that has given
way to another one, with a command that shows it.

You can also take the wiki from one branch to resolve the conflicts:

```bash
git checkout HEAD -- docs/llm_wiki
llm-wiki sync --src-dir . --wiki-dir docs/llm_wiki
git add docs/llm_wiki
```

`sync` still combines both versions. Only where both branches have changed the
same text, the version stays that you have taken. The same goes for pictures and
other files next to your guides. A guide that only the other branch has removed
stays as well.

You can edit pages by hand before you run `sync`. What you write stays, and the
other texts of both branches come to the same page.

`sync` reports two things about pages in capital letters:

- `REMOVE`: Both branches had a page for the same class or file. Its text is on
  the other page now.
- `KEEP`: Both branches have changed the same text on two such pages, or one of
  them hardly fits the class any more. The page that stays under this name says
  at the top that it is history. Copy what you need from it to the current page.

Some more things to know:

- You can also commit the merge first and run `sync` later, even after more
  merges or commits. It combines all branches that no `sync` has combined yet.
  If a later merge has dropped a text that you have written in between, `sync`
  names it as well.
  Do not commit conflict marks, though. If you only resolve them after another
  merge, `sync` can miss a text.
- All of this also works for `git merge --squash`, `git cherry-pick` and
  `git rebase`, and if local changes come back with `git stash pop`. During a
  rebase, it is enough to run `sync` once at the end.
- Git has to know which commits you have combined. So run `sync` before you do
  one of these things:
  - commit a squashed branch with a message of your own
  - commit local changes that `git stash pop` has brought back, or drop the stash
  - skip a picked commit, or a commit during a rebase
  - bring a reverted merge back with `git revert`
  - push a rebased branch or a picked commit, because other copies of the
    repository lack the original commits
- `git cherry-pick --no-commit` leaves no trace of the original commit. Pick it
  without this option. If the same commit goes to several branches, add `-x`, so
  that `sync` knows which version you have picked.
- If functions in several files have the same name, their pages get longer names.
  So a page can have another name in each branch. `sync` puts the text of a
  workflow page on the page that the function has after the merge. At the end, it
  names every text of a branch that is not on the page of its function, together
  with this page.
- If one branch has given a function another name, a text of the other branch only
  goes with it if most of the calls are the same and the old function is gone.
  Otherwise, `sync` takes the text off the page and names it.
- `sync` stops with `Review unverified workflow page` or
  `Review uncertain workflow` if it cannot tell to which function a page
  belongs. Then change the page that it names first, and run `sync` again:
  - Give a page of your own another name. If it only exists in the other branch,
    save it under a new name with `git show`.
  - Copy the text that you need from any other page, and delete the page.

  If that does not help, take the wiki from one branch, as shown above.
- Reviews that you have acknowledged stay valid if the source and the text are
  the same as in the branch.
- `sync` never changes a page that a person has created. If a class needs the
  name of such a page, `sync` stops and names it. Then give your page another
  name. It also has to differ in more than upper and lower case, because not
  every system can tell such names apart.
- If one branch has changed the [source selection](wiki-guide.md#source-selection),
  the merged one counts. The pages of files that it leaves out go, and `sync`
  names the texts that the other branch has written there.
- A shallow clone, as many CI jobs use it, lacks the two branches, and so does a
  clone made with `--filter=tree:0`. `sync` then only recognizes the pages of
  classes and files that are new in the other one. Clone the complete history if
  a job has to finish a merge.
- A partial clone, made with `git clone --filter`, lacks files of earlier commits.
  If `sync` needs them, it stops and shows a command that gets them.
- If the merge has mixed up files, there is no `--dry-run` for the first `sync`
  after it. Options such as `--repair-evidence` have to wait for this `sync` as
  well.

To avoid these conflicts, let only one branch
[write the wiki](cli-reference.md#wiki-ownership).

### Prepare and install the workflow

These instructions apply to the installer in the source checkout. The
published 6.5.0 installer pins an earlier preview that always reports
`incomplete`, and the 6.4.0 CLI has no drift profile. Installing again from
the source checkout updates an unedited 6.5.0 workflow. Pass custom
`--src-dir` and `--wiki-dir` values again, because an update without them
resets both roots to their defaults.

If no managed wiki exists, run `bootstrap`, review the result and commit it
before checking a commit range. Then commit an unrelated change, such as an
edit to the README, and check that commit locally. Prepare any
[extractor helpers](cli-reference.md#sync) first.

```bash
llm-wiki sync --check --diff HEAD~1..HEAD --src-dir . --wiki-dir docs/llm_wiki
```

Exit code 2 means that the job would fail on every pull request. The report
describes the gap. Two examples are a wiki without a complete manifest, which
`sync` restores, and a symbolic link in a directory that a source selection
includes, which `sync` does not accept either.

After exit code 0, preview the workflow using the supported provider commit.

```bash
llm-wiki install-ci --profile drift \
  --action-ref 8db8a90f22aa650ca9de72d899d0e7edec822697 --dry-run
```

Use `--src-dir` and `--wiki-dir` for custom project-relative roots. Omit
`--dry-run` to write `.github/workflows/llm-wiki-drift.yml` locally.
Installing the same profile again preserves an unchanged file. If the file
contains local edits or belongs to another workflow, the installer stops.
The drift profile does not accept `--force`.

Give the job only `contents: read`. Protect the workflow definition and target
branch so pull requests cannot choose their own policy.

## Install the full integrity gate

After `bootstrap` has created a managed wiki, install its dedicated workflow:

```bash
llm-wiki install-ci --action-ref "$RELEASE_COMMIT_SHA" --dry-run
llm-wiki install-ci --action-ref "$RELEASE_COMMIT_SHA"
```

Use the full 40-character commit SHA of a release whose integrity Action supports
`report-schema: v4`. The installer validates the SHA spelling locally; it does
not contact GitHub to discover that commit's capabilities. Workflows pinned to
older Actions require a compatible older installer and wiki snapshot.

For the published 6.5.0 release, the immutable action commit is
`15e54f1ee52ec471a2e4106aa85452c70cfffcaa`. For example, from a project
with a managed wiki, preview installation with
`llm-wiki install-ci --action-ref 15e54f1ee52ec471a2e4106aa85452c70cfffcaa --dry-run`.
The installed workflow uses read-only repository permissions.

The command writes only
`.github/workflows/llm-wiki-integrity.yml`. Rerunning it with the same inputs is
an exact no-op, while an older unmodified workflow installed by this command is
updated safely. An unmanaged or locally modified workflow is preserved and
reported as a conflict unless `--force` is supplied; unrelated workflow files
are never modified.

The installed workflow checks out the project without persisted credentials
and calls the release's reusable full-integrity action with read-only
permissions. It explicitly sets `report-schema: v4` and
`comparison-policy: auto`, supporting migrated knowledge while retaining
conservative comparison for legacy knowledge. These inputs also apply when an
older unmodified managed workflow is updated. That action installs the CLI from
its immutable action checkout,
discovers helper languages through default source-selection discovery (using
`.llm-wiki/source-selection.json` when present), installs their
checksum-verified toolchains in runner-temporary storage, and prepares detected
TypeScript/JavaScript, Go, Rust, and Haskell helpers. Python extraction is built
in and needs no external helper. A pinned GitHub cache action restores only an
exact helper-cache key covering the runner platform, release toolchain lock,
selected helper sources and dependency locks, helper-cache contract, CLI
version, and immutable action ref. Helper preparation still runs after every
restore, so a miss or unusable entry rebuilds instead of reducing language
coverage. Pull requests may restore the cache but only a successful push to the
default branch may save a new entry.

The action then runs the strict `ci-check` gate with advisory native-drift
diagnostics, verifies that the project worktree stayed clean, and uploads a
fixed, allowlisted set of validation, cache-measurement, and toolchain evidence
even when validation fails.

When called directly without schema inputs, the full-integrity Action defaults
to `report-schema: v4` and `comparison-policy: auto`. The generated workflow
explicitly selects v4; the CLI's unpinned output instead selects v1 for legacy
knowledge and v4 for migrated knowledge. For migrated knowledge in a custom
workflow, set `report-schema: v4` and `comparison-policy: auto` together.
To retain explicit v2 or v3 output for migrated knowledge, set
`comparison-policy: exact-v1` with the chosen schema.
V3 retains captured health coverage and producer details in its JSON artifact.
The integrity policy and worktree requirement remain unchanged.
The v3 summary separates modeled, comparable, current, incompatible and unmodeled
concepts. It shows captured producer versions, primary causes and a suggested
next action. Unmodeled concepts are a coverage limitation; they are not counted
as current. Legacy reports identify unavailable detail explicitly.

For this CLI repository's own candidate maintenance, the action also accepts
`maintenance-candidate-sha` with `report-schema: v4` and
`comparison-policy: analysis-v1`. The action checks the
installed implementation and committed producer basis, then derives a separate
policy receipt from the existing integrity report. A frozen source invocation
also supplies both `maintenance-identity` and `maintenance-source-archive`.
The receipt binds the candidate, source/wiki scope, selection, snapshot and
original report bytes. These optional diagnostics do not change the ordinary
integrity exit policy. Producer alignment alone does not establish freshness.

Installed pull-request workflows fetch full history and supply the fetched
base and head commits to the same action for advisory change impact. The action
adds a bounded job summary, up to 50 warning/notice annotations, and
`llm-wiki-impact.json` / `llm-wiki-impact.md` artifacts. Reporting failures do
not replace the integrity result. Callers of the action can opt in by setting
both `impact-base` and `impact-head`.

The portable gate disables project-local Python plugins so pull-request content
is never imported or executed. A project that intentionally depends on trusted
extractor, generation, or lint plugins must use a separately reviewed trusted
workflow instead of this pull-request gate.

Installation does not bootstrap or synchronize the wiki, change branch
protection, install hooks, push commits, or add repository secrets. Those
remain explicit maintainer actions.

For knowledge carrying analysis compatibility metadata, select `report-schema: v4`.
Both Actions accept `comparison-policy: auto`, `exact-v1`, or `analysis-v1`.
Use `exact-v1` when retaining an explicitly older report format. The v4 dashboard
shows the captured comparison policy alongside exact producer versions and coverage.

### Repository release maintenance

This repository controls its additional release-health prerequisite through
[`release/knowledge-maintenance.json`](../release/knowledge-maintenance.json):

- `shadow` retains a diagnostic comparison between the derived policy and
  standalone strict doctor on the same candidate. It adds no release blocker.
- `required` requires complete, healthy modeled coverage for the actual
  repository, matching installed implementation and authenticated maintenance
  evidence. Missing, failed or mismatched evidence prevents release completion.
  Activation records the reviewed candidate, hosted run/attempt, comparison
  digest and a composite policy implementation digest. Changes to the classifier,
  compatibility evaluator, registry or admission wrapper require new proof.
- `disabled` explicitly disables only this additional prerequisite. Existing
  integrity and release requirements continue to apply, and the summary records
  the disabled state.

Refresh a stale committed wiki with the intended installed candidate before
qualification. Review the sync preview, commit the coherent result, and qualify
that exact commit. Routine pull-request health remains advisory. The release
workflow retains `evidence-rd-10` with original maintenance inputs and
`knowledge-maintenance-verification` with the separate verification result.

For TypeScript/JavaScript wiki refreshes, use the locked Node/npm toolchain for
the active extraction process as well as helper preparation. A helper prepared
with the lock can still be executed by a different `node` on `PATH`; that records
a different runtime identity and can prevent portable release-health comparison.
On a source checkout, prepare and activate the ignored local toolchain before
refreshing:

Locked Node/npm, Go, Rust and GHC preparation supports Linux x86_64 and ARM64
when the selected lock supplies the matching platform artifact. Each mode
verifies that artifact's checksum before installation. On macOS ARM64, Node/npm
and Go preparation remain supported; Rust and GHC preparation require Linux.
A missing platform entry stops setup before it creates installation or
environment paths. An ARM64 capture does not establish x86_64 execution or
portable comparison.

```bash
bash .github/scripts/setup-llm-wiki-ci-toolchains.sh --mode routine \
  --install-root .git/llm-wiki-ci-toolchains \
  --environment-file .git/llm-wiki-ci-toolchains.env --python .venv/bin/python
source .git/llm-wiki-ci-toolchains.env
.venv/bin/python -m llm_wiki_cli.cli sync --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
.venv/bin/python -m llm_wiki_cli.cli doctor --strict --comparison-policy analysis-v1 \
  --src-dir . --wiki-dir docs/llm_wiki
```

### Local release preparation

This repository provides `release/preflight.py` for explicit local preparation
and release rehearsal. Run it from the source checkout with the project virtual
environment. It keeps source, runtime, dependency and evidence identities bound
to the selected commit, and reports native or hosted requirements that remain
outstanding. It has no publication or promotion authority.

Choose new output paths already covered by the project's ignore rules. The
controller refuses unignored output and occupied, unowned work directories;
existing owned work retains separate attempts. For example:

```bash
PREFLIGHT_DIR=reports/local-preflight
RELEASE_CANDIDATE_SHA="$(git rev-parse HEAD)"
git check-ignore -q -- "$PREFLIGHT_DIR/before-prepare.json"
git check-ignore -q -- "$PREFLIGHT_DIR/work"
.venv/bin/python -I release/preflight.py plan \
  --candidate-sha "$RELEASE_CANDIDATE_SHA" --check-registry \
  --output "$PREFLIGHT_DIR/before-prepare.json"
.venv/bin/python -I release/preflight.py prepare \
  --plan "$PREFLIGHT_DIR/before-prepare.json" --work "$PREFLIGHT_DIR/work"
```

`plan` inspects the checkout and available capabilities without installing
anything. `--check-registry` additionally requests read-only remote tag and
package-registry inspection. An unavailable service stays unavailable; it does
not establish that a version is free. Already published versions, including
3.0.0, and unfinished version or changelog preparation prevent complete release
rehearsal. Version selection, migration review and issue disposition remain
explicit maintainer decisions.

`prepare` explicitly invokes the maintained locked toolchain and helper setup
routes on supported hosts. Review its result, activate the prepared Node/npm
environment as described above, finish authorized source and wiki maintenance,
and commit the coherent result. Preparation may change the captured environment;
a fresh plan is required after those changes. The controller refuses stale
plans instead of silently selecting a different commit or environment.

Preparation also screens an archive of the exact committed HEAD against the
existing hosted source-archive limits before requesting repository health. Its
`archive-budget/report.json` records compressed and expanded bytes, member count
and the archive digest when an archive is created. This measures committed
source scope. An archive above the 64 MiB compressed limit, or another existing
archive bound, stays blocked for reviewed correction. Preparation never prunes
storage automatically, and this local screen cannot authenticate the eventual
hosted archive.

For complete rehearsal, first save the actual issue snapshot, dispositions and
version rationale in an ignored `$PREFLIGHT_DIR/release-review.json`. Its JSON
object has exactly these fields:

- `schema_version`: `agent-wiki-local-release-review/v1`.
- `candidate_sha` and `version`: the final full commit SHA and its package version.
- `observed_at`: a timezone-aware ISO 8601 observation time, no more than 24 hours old.
- `issues`: the observed issue rows, each containing integer `number` and string `title`.
- `dispositions`: one row for every observed issue, each containing its `number`,
  a `decision` of `blocker`, `resolved`, `deferred`, or `not-a-bug`, and a specific
  nonempty `reason`.
- `semver`: `baseline` as the previous three-part release version, `target` matching
  the candidate version, and a nonempty `reason` for the version choice.

Record the review that was actually performed. This local record does not prove
independent approval or a complete authenticated GitHub issue inventory. A
recorded blocker prevents full rehearsal. Omitting `--review-file` leaves review
pending and still permits the early diagnostic invocation described below.

```bash
RELEASE_CANDIDATE_SHA="$(git rev-parse HEAD)"
git check-ignore -q -- "$PREFLIGHT_DIR/release-review.json"
git check-ignore -q -- "$PREFLIGHT_DIR/final-plan.json"
.venv/bin/python -I release/preflight.py plan \
  --candidate-sha "$RELEASE_CANDIDATE_SHA" --check-registry \
  --review-file "$PREFLIGHT_DIR/release-review.json" \
  --output "$PREFLIGHT_DIR/final-plan.json"
.venv/bin/python -I release/preflight.py run \
  --plan "$PREFLIGHT_DIR/final-plan.json" --work "$PREFLIGHT_DIR/work"
.venv/bin/python -I release/preflight.py status --work "$PREFLIGHT_DIR/work"
```

Use the returned `receipt_path` with
`.venv/bin/python -I release/preflight.py verify --receipt RECEIPT_PATH`.
Verification checks retained evidence and its current applicability without
executing recorded commands or repairing anything. `status` shows recorded
attempts; it does not establish their current applicability. Plans expire after
24 hours and require a new inspection.

For an early diagnostic check before version preparation is complete, append
`--stage contracts` to `run`. A partial invocation remains `blocked` for release
readiness even when its checks succeed. Full execution runs the maintained
host-applicable checks, independent builds and installed-artifact verification
serially. It reports `failed`, `blocked`, `target-capture-required`,
`target-runtime-unknown`, or `local-ready-hosted-required`; the last result still requires normal hosted
qualification and all required target environments.

Planning includes `readiness.target_runtime`, derived from the maintained proof
owner and its composite runtime declarations. It reads committed wiki producer
metadata without another application inventory. A known runtime mismatch needs
the authorized target-host capture and review; unresolved declarations remain
unknown. Local stage success cannot conceal either requirement. Advisory policy
does not become a new mandatory gate. The generic installed
[target prerequisite diagnostic](target-runtime-prerequisites.md) can also be
used by other projects with their own declarations. Matching declared metadata
is separate from package identity and fresh target-native proof.

Local macOS success cannot establish Windows or Linux semantics, an unsupported
helper or OCI architecture, an authenticated policy proof, or publication
attestations. A missing capability remains pending. Continue through reviewed
main changes, current native CI and the existing qualification and publication
procedure using its verified artifacts. Local rehearsal distributions and
receipts cannot replace that evidence.

### Reviewed broad release captures

The ordinary convergence observer keeps its normal sync limits. A generator
upgrade that exceeds those limits needs a complete preview and a separately
authorized broad write. **Reviewed release wiki capture** provides that manual
route without changing the observer or publishing repository changes.

Dispatch `reviewed-wiki-capture.yml` from main with `operation=preview` and the
exact current main SHA as `candidate-sha`. Review the full `preview.stdout` and
its source, wiki, installed package, runtime and prepared-helper binding in
`preview.json`. Preview does not produce an owning-sync receipt or a snapshot.
After explicitly approving that complete plan, dispatch `operation=apply` with
the same candidate and `approved-preview-sha256` from the reviewed result.
Apply recomputes the complete preview and refuses a changed binding before
invoking the broad writer. It never automatically retries a failed normal sync
with force.

The workflow retains the drift decision and complete successful writer output
for review. A drift result can fail the run while retaining a valid snapshot;
that snapshot is not policy approval or release qualification. Review and
validate the whole capture before a separate wiki pull request. Neither
operation commits, pushes, tags or publishes anything.

### Qualification after merging

Repository release automation is disabled by default in
[`release/automation.json`](../release/automation.json). When enabled, successful
main CI starts the coordinator. A stale policy binding receives a bounded,
nonpromoting evaluation of the committed repository and standalone doctor
parity. This evaluation can run between releases, including when the current
version is already published.

The coordinator authenticates the original hosted artifacts and creates a bot
pull request containing only the activation update and its audit receipt.
Independent proof verification, complete CI, and up-to-date branch checks must
pass before automatic squash merging. The merge starts fresh CI and normal
qualification for that exact main commit. Normal qualification waits when the
version, release tag, or changelog is not ready; unavailable remote checks are
reported as blocked. Source, health, and integrity failures remain blocking.

The final `qualified-release` ZIP has a dedicated reader. It validates the
repository, source, run attempt and successful assembly job before download,
then requires the API-declared ZIP length and SHA-256 digest exactly. Its
transport is capped by the existing 256 MiB envelope; expanded bytes remain
limited to 256 MiB and members to 10,000. Ordinary source and producer ZIPs
retain their 64 MiB transport limit. Canonical paths, file kinds and portable
collision checks precede extraction. The complete manifest, distribution and
producer-evidence verification still governs qualification. Existing valid
small bundles remain supported; this reader does not enable automation.

Configure the following before setting `enabled` to `true`:

- Enable repository auto-merge and protect main through pull requests, with no
  bypass actors and with force pushes and deletion prohibited.
- Require `CI complete` and `Release activation proof`, with up-to-date checks.
  Retain the existing integrity requirement.
- Set `trusted_bot.login` and `trusted_bot.id` to the bot account, and
  `trusted_bot.check_app_id` to its independent check publisher's GitHub App ID.
- For GitHub App authentication, configure the repository variable
  `RELEASE_AUTOMATION_APP_CLIENT_ID` and secret
  `RELEASE_AUTOMATION_APP_PRIVATE_KEY`. The pinned adapter creates and revokes a
  repository-scoped installation token for each coordinator run. Grant Actions,
  Contents, Pull requests, and Checks write permissions, and Administration read
  permission to inspect branch rules. Do not grant protection bypass.
- Alternatively, provide a suitable bot credential through the
  `RELEASE_AUTOMATION_TOKEN` secret. It must authenticate as the configured bot
  and check publisher; the coordinator never substitutes the ordinary job token.

Missing credentials or protections produce `blocked_setup` without dispatching
qualification or changing the repository. Configure and enable automation
through a normal pull request, then use **Release qualification automation** in
Actions to resume the current main candidate. The optional retry input creates
a new request only when explicitly selected; duplicate completion events reuse
existing work.

Pinned candidate branches and candidate/run/attempt identities prevent main
advancing during dispatch from changing the qualified source. Changed policy
inputs supersede older renewal evidence. Audit receipts remain committed under
`release/policy-activations/` after hosted artifact retention expires.

Automation finishes with verified qualified artifacts and their links. PyPI
publication and release tag creation remain separate explicit operations.

## Manual policy approval and main releases

Use **Renew policy approval** in Actions when the required policy binding is
stale. This workflow works independently of whether the recurring release
coordinator is enabled. It runs from `main` and offers a choice instead of
requiring callers to find the policy-shadow switch among qualification options.

1. Select `evaluate`. The workflow captures current main and dispatches a
   nonpromoting policy proof through **Release qualification**. Its summary
   links to qualification runs. Wait for the proof run to complete successfully.
2. Run **Renew policy approval** again with `prepare`, that proof's run ID, and
   its successful attempt number. The trusted verifier authenticates the
   hosted artifacts, replays the evidence, and checks that the proof source is
   in main history with unchanged policy implementation and configuration.
3. Review the generated approval PR. With the configured GitHub App or
   `RELEASE_AUTOMATION_TOKEN`, the workflow creates an activation-only PR from
   `codex/manual-policy-activation/<implementation-digest>`. The credential
   must belong to a repository maintainer or the configured trusted bot and
   must trigger ordinary PR checks. The default job token is used for proof
   dispatch and reading evidence, not for creating the approval PR.
4. Without a PR credential, download `policy-approval-proposal`. Its generated
   `release/knowledge-maintenance.json` and
   `release/policy-activations/<implementation-digest>.json` are the two files
   for a maintainer approval PR. Create the named branch from current main
   without upstream tracking, commit those files, and push with an explicit
   same-name refspec. If main advances, rerun `prepare` instead of carrying
   other changes into that approval PR.
   Retry an interrupted approval request with the same proof. The helper reuses
   an existing branch only when its commit, tree, and main parent match the
   generated proposal, then returns its matching open PR or creates the missing
   PR. Unrelated, stale, or concurrently changed state is rejected for review;
   existing branch state is never overwritten.
5. Merge only after the independent **Release activation proof** and normal
   required checks succeed and the approval is reviewed. The renewal workflow
   never merges the PR, creates release tags, or publishes distributions.

New activation records use `proof_source_sha`: the historical commit on which
the reviewed policy proof was produced. Existing `candidate_sha` records remain
readable; providing both names is rejected. Existing coordinator proof runs
retain their pinned branch and correlation checks. Manual proofs are accepted
from main only through the explicit manual verification route.

The coordinator identifies automatic proofs through authenticated dispatch
receipts before considering manual approvals. Automatic approval PRs can be
rebased after main advances even when their proposed audit is not yet on main.
A committed manual audit must match the proof source, run, attempt, and
implementation before its original hosted evidence is replayed.

An activation-only merge changes main's commit SHA without changing the policy
implementation digest or evaluated configuration. Keep `proof_source_sha`
pointing to the proof commit; use the new main SHA as `candidate-sha` for normal
**Release qualification**. Run qualification from main with policy shadow off.
After it succeeds, dry-run **Promote qualified artifacts to PyPI** from main
using that qualification run, `refs/heads/main`, and the bundle's distribution
hashes. Create the release tag at the qualified SHA before requesting actual
publication with the same bundle. Further release-source changes require a
new full qualification.

### Manual release sessions

`release/manual_release.py` keeps a durable local session for an exact committed
candidate. It uses the existing GitHub credentials and maintained release
verifiers independently of the optional bot coordinator. It does not enable
automation or change repository protection.

Complete local preparation and obtain its verified receipt first. Use a fresh
ignored directory for each candidate:

```bash
RELEASE_CANDIDATE_SHA="$(git rev-parse HEAD)"
RELEASE_SESSION="reports/manual-release-${RELEASE_CANDIDATE_SHA}"
.venv/bin/python -I release/manual_release.py init \
  --root . --work "$RELEASE_SESSION" \
  --repository Denissvgn/python-wiki-llm \
  --candidate-sha "$RELEASE_CANDIDATE_SHA" \
  --preflight-receipt RECEIPT_PATH \
  --authorize qualify
.venv/bin/python -I release/manual_release.py watch \
  --root . --work "$RELEASE_SESSION"
```

Authorization scopes record the operation already authorized by the operator;
they persist across resume and do not grant account permissions. The example
authorizes qualification only. Its watcher stops with
`authorized-scope-complete` after verified qualification, without tagging or
publishing. `watch` can advance every scope already granted to the session; it
is not a passive status command. For an authorized full publication, the
additional scopes are `dry-run`, `tag`, `publish`, and `github-release`:

```bash
.venv/bin/python -I release/manual_release.py advance \
  --root . --work "$RELEASE_SESSION" \
  --authorize dry-run --authorize tag --authorize publish --authorize github-release
.venv/bin/python -I release/manual_release.py watch \
  --root . --work "$RELEASE_SESSION"
```

The controller retains the exact qualification run, attempt, manifest and
distribution hashes through the promotion dry run, annotated tag, actual upload,
and public download verification. It never rebuilds qualified distributions.
Publication is serialized without cancelling an upload already in progress.

Use `status` for local inspection, or `resume` to reconcile an interrupted
operation. A missing response is not treated as a missing write; an ambiguous
dispatch remains pending rather than being submitted again. Incomplete
prerequisites are reported together before qualification. Each checkout family
has one active session lease; `supersede --reason TEXT` records an explicit
candidate replacement and refuses to abandon unresolved irreversible work.
A session with a verified tag and no publication attempt can be superseded
explicitly. Its tag and qualified evidence remain retained; prepare a new version
instead of recycling that tag for another candidate. Unresolved publication
attempts and published releases must be reconciled.

The watcher defaults to a six-hour observation budget at thirty-second
intervals. `--interval` accepts 5–60 seconds, and `--max-polls` accepts 1–2880.
Budget exhaustion reports a pending operation; the same session can be resumed.
Session records, recovery data and cleanup accounting belong in ignored storage.

## Git hook retirement

Git hook installation has been removed. After updating the package, run the
workspace upgrade from each repository that used LLM Wiki:

```bash
pip install --upgrade agent-wiki-cli
llm-wiki upgrade
```

`upgrade` automatically removes recognized, unmodified LLM Wiki `post-commit`,
`pre-commit`, and `pre-push` hooks, including older background-agent and version
bump hooks. Cleanup runs before agent instruction refresh and does not require
an agent preference. If instruction refresh then needs configuration repair,
the hook cleanup remains complete. Repeating the upgrade is safe.

Cleanup covers the repository's Git hooks directory, the shared Git directory
of a linked worktree, and a repository-local `core.hooksPath`. Customized hooks,
unrelated hooks, and external/global hook directories remain user-managed.
Unsafe or unreadable hook paths stop cleanup with an error; changed files are
rechecked before removal. Package installation itself does not discover or
modify arbitrary repositories. Read-only commands do not remove hooks.

For a reviewed prompt, run `llm-wiki generate-prompt` explicitly. The retired
`install-hook` command is no longer available.

## Manual agent triggers

For advanced trusted workflows, `trigger-agent` remains available as an explicit
manual command:

```bash
llm-wiki trigger-agent --agent <agent>
```

The trigger command:

- takes `git diff HEAD~1..HEAD`;
- skips empty diffs and oversized diffs unless `--force` is used;
- uses a lock file to prevent concurrent syncs;
- opens a circuit breaker after repeated failures;
- builds deep source inventory and call-graph context;
- filters credential-like values from the generated prompt on a best-effort
  basis, then writes `.git/llm-wiki-prompt.txt` with owner-only permissions
  where supported;
- invokes the selected agent with a prompt that asks it to update, lint, and
  follow a repository-aware handoff. A Git-ignored or indeterminate wiki stays
  local and is never force-added or committed.

Useful trigger options:

```bash
llm-wiki trigger-agent --agent claude --timeout 600 --max-diff-lines 2000
llm-wiki trigger-agent --agent claude --max-prompt-bytes 2000000
llm-wiki trigger-agent --agent claude --force
llm-wiki trigger-agent --reset-breaker
```

Failed trigger runs exit nonzero, including preparation and runner launch failures.
Runner timeouts exit `124`; other positive child exit codes are preserved.
Empty or oversized inputs, an occupied lock, and an open breaker remain successful
skips. Each attempted run records its outcome for the circuit breaker and metrics.

Set `LLM_WIKI_LOCK_WAIT` to a non-negative number of seconds when a trusted
automation runner should wait briefly for another sync to release the lock.
The circuit breaker permits one automatic recovery attempt after 3600 seconds
by default; set `LLM_WIKI_BREAKER_TTL_SECONDS` to another non-negative duration,
or to `0` to require `--reset-breaker`.

## Strict doctor dashboard

The context-health composite action publishes a diagnostic knowledge-health
dashboard and applies a configurable failure threshold. It is intentionally
separate from the blocking full-integrity gate: it does not replace general
wiki checks, trusted plugin validation, or team-owned review policy.

```yaml
- uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6.1.0
- uses: Denissvgn/python-wiki-llm/integrations/github-action@<FULL_RELEASE_COMMIT_SHA>
  with:
    wiki-dir: docs/llm_wiki
    src-dir: .
    source-selection: .llm-wiki/source-selection.json
    strict: "true"
    fail-on: unhealthy
    report-schema: v4
    comparison-policy: auto
    evidence-id: default
```

Use `fail-on: unhealthy` to allow degraded-but-usable knowledge while blocking
mixed snapshots, invalid governance, confirmed stale concepts, and invalid
verification receipts. Use `fail-on: degraded` when any degraded result must
block the job. `strict: "true"` also classifies indeterminate or source-byte
drift as unhealthy. Replace `<FULL_RELEASE_COMMIT_SHA>` with the full
40-character SHA of an immutable released commit supporting v4; never use a
branch or tag for a protected workflow.

The action installs `agent-wiki-cli` from the same action checkout, so pinning
the action reference also binds the CLI implementation. Through the same
default source-selection discovery used by the CLI, it plans and prepares any
detected TypeScript/JavaScript, Go, Rust, or Haskell extractor helper with the
release's checksum-verified toolchains; Python extraction needs no helper. It
then invokes `llm-wiki doctor --format json` and reads only the complete,
versioned doctor object (`llm-wiki-doctor/v4` in the example above). The renderer
rejects a report when its strictness or declared exit code does not match the captured request and
process status, and it never scrapes human output. Within the v1 schema major,
required fields and documented state values remain strict while additive
object fields are ignored. A wiki that has not been initialized is reported as
`absent` and fails either threshold.

Without explicit inputs, the dashboard Action defaults to `report-schema: v4`
(the `llm-wiki-doctor/v4` contract) and `comparison-policy: auto`.
For migrated knowledge, use the v4/auto inputs
shown above, or select `comparison-policy: exact-v1` with an older report schema.
Select `report-schema: v3` for
detailed JSON coverage, primary concept reason counts and captured producer
versions. V3 and v4 reject unknown fields in their closed contracts and use a
`llm-wiki-doctor-dashboard/v2` receipt bound to the report bytes. Explicit
`llm-wiki-doctor/v1` reports retain their v1 receipt contract. These versions preserve the
configured strictness and failure threshold.
The v3 dashboard and CLI text show the same captured coverage, old/new producer
versions and remediation guidance. Optional governance and verification absence
remain neutral under the default policy.

The action reserves isolated runner-temporary cache, toolchain, and evidence
paths and uploads only the JSON
report, a hash-bound dashboard receipt, the extractor plan, and the preparation
log. Human disclosure text is escaped and the job summary has fixed size and
line bounds. This repository also provides a separately named, manually
dispatched dashboard workflow; it has read-only permissions and no scheduled,
pull-request, or push trigger. Branch protection should continue to require the
exact `LLM Wiki integrity` context produced by the full gate, not this
diagnostic dashboard.

Omit `source-selection` to use default discovery. Set it to the same
source-root-relative non-default profile used by local maintenance commands
when a repository does not use `.llm-wiki/source-selection.json`.
The default `evidence-id` is sufficient for one invocation in a job. Give each
invocation a unique lowercase identifier when the same action is used more
than once; unsafe identifiers and occupied runner paths fail closed before any
artifact upload.

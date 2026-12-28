# Maintenance and validation

## Contents

- [Establish the starting state](#establish-the-starting-state)
- [Diagnose captured evidence](#diagnose-captured-evidence)
- [Optional ordinary review tracking](#optional-ordinary-review-tracking)
- [Complete owning loop](#complete-owning-loop)
- [Mutation and identity boundaries](#mutation-and-identity-boundaries)
- [Failure and recovery](#failure-and-recovery)

Read this topic after a relevant code change, source revision update, rebase,
or suspected wiki drift. It owns the minimum complete maintenance loop and its
failure ordering. It does not authorize source edits, governance, Git actions,
checker execution, plugins, network access, or a broader source selection than
the repository already configured.

Keep source targets read-only unless the user explicitly asks for source edits.
Follow the user's request and applicable repository instructions before any
wiki mutation. Use the configured wiki directory in place of
`docs/llm_wiki`, and carry one source root and source-selection profile through
the whole run.

## Establish the starting state

Before the first write, confirm the configured wiki path, source root, source
selection, and repository policy. Follow
[Repository handoff](repository-handoff.md) for the fail-closed Git check; it
classifies delivery but never grants write or commit authority.

Classify the wiki rather than guessing a repair:

| Starting state | Maintenance route |
| --- | --- |
| Managed wiki with a valid manifest | Continue with the owning sync below. |
| Ordinary-maintenance adoption marker present, but its owner/state/projections are missing or corrupt | Stop before sync, bootstrap or seeding. Restore a complete matching authority snapshot through `llm-wiki maintenance recover --wiki-dir docs/llm_wiki --recovery-dir <complete-snapshot> --expected-adoption-id <actual-id>`. Preserve the immutable marker and history; never reconstruct them from current pages. |
| Established canonical wiki with `index.md` but no manifest and no maintenance-adoption marker | Let sync **seed a baseline manifest** from the current source state without modifying pages. Inspect that result, then continue with an ordinary owning sync when source changes must be applied. |
| Manifest present but stored source hashes are invalid | Allow sync's bounded repair. If sync repairs only the manifest (its stored hashes were invalid, and no pages were modified), run the same sync command again before linting. |
| Absent, empty, or exact untouched initialization scaffold | Use the installed bootstrap route; incremental maintenance cannot invent its initial semantic baseline. |
| Other partial manifestless layout | Preview the supported migration route and resolve its diagnostics before sync. Do not overwrite it as though it were an empty wiki. |
| Governed snapshot with a missing ledger | Stop before mutation and restore the exact ledger from version control or its authorized backup. Never run `knowledge init` as recovery. |

If generated instructions name `--source-selection <profile>`, append that
exact argument to every source-reading command: sync, extract, lint, ci-check,
team check, context, migration, and automatic source-based helper preparation.
Explicit language-specific preparation uses `--language` and must omit
`--source-selection`; that combination is rejected. Preserve the original source
root and helper cache, then retry the original read with its original selection
and other options. Omit selection on source-reading commands only when the
project has no configured profile. Never replace it with discovery or a
broader scan during the same maintenance run.

A generator upgrade can refresh many managed inputs even when source bytes
match. This differs from a physical storage repack. If the broad-change guard
refuses sync, run its exact dry-run route and review the complete page/artifact
actions, including removals. With explicit authority for that reviewed broad
write, repeat the same invocation with `--force` replacing `--dry-run`; never
apply force automatically as an upgrade step. Matching managed pages are not
rewritten, while current evidence and provenance are committed coherently.
Force also authorizes stale generated surface retirement, including authored
Behavior on those retired pages; ownership and integrity checks remain required.
An ordinary dry-run includes these protected retirements and marks them as
requiring `--force` to apply. Previewing grants no removal authority.
The preview is not a saved approval token: force replans current inputs. Changed
source, helper, selection, provider or wiki inputs require another preview and
review. Follow the owning loop below, then confirm an unchanged second sync is
a no-op. A refused publication follows its explicit recovery route, including
new-page recovery where reported; never reinitialize missing or corrupt authority.

For a trusted source root outside the working directory, pass the same external
`--src-dir` with `--allow-external-src` to `sync`, `lint`, and `ci-check`.
Apply the same pair to `team check` when that policy is configured. The wiki
directory remains inside the current project write boundary.

## Diagnose captured evidence

Read the original failure's source, cause, stored qualification and bounds
before choosing a repair. Preserve its source/wiki roots, source-selection
profile, helper/cache bindings and generation options. The examples below use
source `.`, wiki `docs/llm_wiki` and canonical source `src/orders.py`; replace
them with the actual bindings. Append the original selection and explicit
`--helper-cache-dir` to every applicable command. Otherwise retain the same
environment/default helper lookup; do not substitute a new cache. Native filesystem
and cache arguments retain native spelling; request `source` and extract
`--paths` use canonical POSIX paths relative to the source root.
Snippets use POSIX/Git Bash quoting; preserve the same argument values with
native quoting in PowerShell.

1. Use a permitted request file with this bounded snapshot request:

   ```json
   {"operation":"explain","source":"src/orders.py","limit":5}
   ```

   ```bash
   llm-wiki query --request evidence.json --src-dir . --wiki-dir docs/llm_wiki
   ```

   Several concepts return choices rather than an arbitrary explanation.
   Repeat with one exact locator in `value` instead of `source`. Snapshot
   reads do not extract source or invent historical rejected-record details.
   A fresh explanation needs `live:true` and `allow_full_inventory:true` and
   performs full analysis. Stored/current source and producer bases, installed
   package identity, prepared helper identity and active runtime are separate
   facts. Unavailable or truncated detail remains a gap.
2. Inspect one fresh raw file as JSON without rebuilding the wiki:

   ```bash
   llm-wiki extract --src-dir . --paths src/orders.py --deep --read-only
   ```

   This read does not install dependencies or repair a stored manifest.
   Explicit unresolved imports/calls remain coverage gaps, not resolved targets.
   For missing/stale helpers, follow the exact same-cache preparation/retry
   route in [Extractors and dependencies](extractors-dependencies.md#recover-a-failed-context-or-extraction-command).
   Setup needs its own authority. A current helper with a runtime mismatch
   requires selecting the reported runtime on PATH; preparation does not change
   PATH. Never hand-link dependencies or invoke internal helper scripts.
3. If fresh normalization rejects the record, fix the producer/consumer cause
   before owning repair; invalid structural evidence remains blocking. Valid
   raw output does not clear a captured failure. Preview authorized owning work:

   ```bash
   llm-wiki sync --dry-run --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
   ```

   Review the complete page/artifact actions, including removals. Apply only
   within existing authority. Broad refusal requires explicit authority for
   the reviewed same-binding invocation with `--force` replacing `--dry-run`;
   never force automatically. Changed inputs require another preview/review.
   A source count caused by generator refresh is not a source-file edit.
4. Ordinary sync owns coherent evidence/projection updates. The separately
   authorized `--repair-evidence` writer requires an adopted coherent wiki,
   unchanged source and generation policy, complete current producer/helper/runtime
   commitments and its other scope checks. A producer transition is permitted
   only when full analysis reproduces every retained known observation and the
   complete candidate preserves unselected evidence, graph facts, pages and review
   history. Identical executable observations may acquire the current issuer;
   changed issuer bindings reopen review without creating an acknowledgement.
   Only selected invalid structural evidence is refreshed; unrelated captured failures
   remain blocking. It still performs full analysis. Missing/corrupt authority requires
   its explicit recovery route, never init, re-adoption or generated JSON edits.

   Preview one authorized source repair with the original bindings:

   ```bash
   llm-wiki sync --no-plugins --repair-evidence src/orders.py --dry-run --src-dir . --wiki-dir docs/llm_wiki
   ```

   Review its complete actions, then repeat without `--dry-run` within the
   existing repair authority. Producer changes that alter retained observations,
   graph facts or custody still require the ordinary full owning review route.
5. Review supported semantic sections, re-anchor changed prose with the same
   owning sync, then run strict validation through the complete loop below.
   Keep source selection, caches, strict gates and current defaults unchanged.
   A read or storage upgrade alone does not establish committed repair.

## Optional ordinary review tracking

Current bootstrap and project upgrade establish ordinary maintenance ownership
with pending review by default. Human governance remains separate. The explicit
adoption route below serves older unadopted wikis and compatibility workflows.
Start with a coherent generated wiki and retain an empty recovery directory
outside source/wiki:

```bash
llm-wiki maintenance adopt --src-dir src --wiki-dir wiki --recovery-dir maintenance-recovery
llm-wiki maintenance status --src-dir src --wiki-dir wiki
llm-wiki queue --src-dir src --wiki-dir wiki
```

Use the actual configured roots and source selection. Adoption starts tracked
prose as unreviewed. Sync preserves pending records across refresh and restart;
read-only status, context and queues do not acknowledge them. The queue remains
advisory. Read its JSON `qualification.ordinary_review_custody` availability,
`durable_owner_available` and `live_evaluation_performed` fields. Partial,
unadopted or unavailable custody remains a gap; even a ready status or an empty
queue establishes neither source/prose correctness nor ordinary-review completion.
Inspect exact source and semantic prose before using the status/acknowledgment
route below. Python executable syntax changes are scoped observations, separate
from source-byte and structural freshness; unchanged syntax proves neither
unchanged dependencies nor runtime behavior. Unsupported evidence stays
unavailable. On coherent unadopted native wikis, the queue surfaces captured
source-backed semantic sections as bounded informational coverage gaps. Inspect
those exact targets against source; structural freshness cannot discharge their
untracked review. Corrected prose remains untracked until explicit adoption and
review. Unadopted wikis retain their existing format and review limits.

Review an exact record's source and semantic section, then run the final owning
sync after any prose edit. Capture its current basis before acknowledgment:

```bash
llm-wiki maintenance status --src-dir src --wiki-dir wiki --record-id RECORD_UUID --format json
```

Save the returned JSON to `review.json` outside source/wiki. Substitute the
actual record ID. If `expected_basis` is null or status requires sync, resolve
the reported gap and recapture; do not acknowledge. Save that exact record's
`expected_basis` object as `basis.json`, also outside source/wiki, then use the
returned `state_hash`:

```bash
llm-wiki maintenance acknowledge --src-dir src --wiki-dir wiki --record-id RECORD_UUID --expected-state-hash STATE_HASH --basis-file basis.json --actor-kind agent --actor-id documentation-agent
```

Changed source, prose or state rejects a stale basis. Later relevant edits
reopen review, and an acknowledgment of one section does not cover its siblings.
Deleted or ambiguously moved targets retain pending identity rather than guessing
a new owner. Snapshot status reports historical review without live currentness.

An explicit `agent` identity records operational review of that exact basis. It
does not create human approval, satisfy governance policy or reactivate an
expired human review. Keep stricter existing review requirements separate.
Maintain the immutable adoption marker, owner, projections and recovery bundle
together; the recovery route below preserves history instead of reinitializing
it from current prose.

## Complete owning loop

**Never skip the update** — a stale wiki defeats the purpose of the system.
**After every code change in this session** that adds, removes, or modifies a
class, function, module, or cross-module flow, run the full sync-then-lint
workflow. Use the same loop for a relevant contract, dependency, entry-point,
infrastructure-observation, or source-revision change.

Complete this loop after a coherent edit batch, before relying on its changed
knowledge and before delivery; it is not a request to synchronize after each
keystroke. Source-only evidence does not exempt an existing affected wiki. If no
wiki is within the task's scope, preserve the reason and maintenance status in
the permitted handoff; creating a wiki is a separate explicit choice.

1. Run the deterministic owning pass, serialized for interactive or unknown
   capacity:

   ```bash
   llm-wiki sync --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
   ```

   The pass owns generated pages, tables, diagrams, links, identifiers,
   manifests, the surface index, and the knowledge projection. Do not replace
   it with hand edits. If a prepared extractor is missing, follow
   [Extractors and dependencies](extractors-dependencies.md), then repeat the
   failed command.

   A successful unchanged sync may reuse its validated generation inputs and
   report unchanged artifact actions. The owning command still performs its
   validation. Use `--rebuild-knowledge` when an explicit full-builder comparison
   is needed; `--no-cache` only disables source caching. Keep the same prior
   wiki history when comparing retained pages with the full builder.

   Use `--progress always --progress-format json` for machine-readable progress
   events on stderr. Result JSON stays on stdout. For console-only CI, use
   `ci-check --no-report --format json --report-schema v4`; v4 supports both flat
   and migrated native wikis, preserves native comparison details, and separates
   check outcomes from required report-write failures. `--no-report` disables
   only the Markdown report file; integrity failures still return nonzero. If a
   report file is required, retain its authorized destination instead.

   Automatic schema selection emits v1 for legacy comparison metadata and v4
   for native comparison metadata. Flat storage can already carry native
   metadata, so storage layout alone does not make v2/v3 compatible. Use those
   older schemas only for a compatible legacy consumer; keep the chosen
   comparison policy rather than switching to `exact-v1` just to render an older
   report. Schema selection grants no report/cache write authority. Select an
   explicit writable `--cache-dir` when repository metadata is read-only.

2. Inspect the sync plan and every affected canonical page. Treat its reported
   `CREATE`, `UPDATE`, `METADATA`, `SKIP`, `DEPRECATE`, `RENAME`, `MOVE`, and
   `REMOVE` rows as the change inventory. A source-removal or deprecation row is
   a generated surface observation, not an authored lifecycle decision.

3. Classify each affected page as generated-only or semantically affected.
   Leave generated structures to the CLI. Make surgical changes only in the
   semantic sections listed by
   [Canonical surfaces and naming](surfaces-naming.md). Update descriptions,
   responsibilities, collaborators, important behavior, usage constraints, and
   one concise append-only log summary when the current source supports them.
   Do not improve unrelated pages.

4. Inspect affected `dependencies.md` and `load-order.md` pages when present,
   including intentional cycles, dynamic imports, side effects, and dependency
   rationale. Inspect `api-contracts.md` operations, reconciliation
   diagnostics, and static-analysis unknowns; never treat an unknown contract
   field as a confirmed value. Inspect flow boundary effects and analysis gaps
   before aligning `## Behavior`. Analyzer output is bounded evidence, not
   runtime proof.

5. After the last canonical Markdown edit, run `llm-wiki sync --jobs 1
   --src-dir . --wiki-dir docs/llm_wiki` again. This final owning sync preserves
   supported semantic prose and re-anchors the Markdown, surface, knowledge,
   and manifest snapshot before validation. Skip the second sync only when no
   canonical Markdown changed. If a validation fix later edits Markdown,
   restart at this step.

6. Strict validation follows the final owning sync after any semantic Markdown
   edit. Run one heavy gate at a time and keep the same source root, external
   source permission, helper/test options, and source-selection profile on
   every source-reading gate:

   ```bash
   llm-wiki lint --strict --profile --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
   llm-wiki ci-check --format json --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
   llm-wiki team check --src-dir . --wiki-dir docs/llm_wiki
   ```

   Run `team check` only when team policy is configured. `--profile` exposes
   machine-readable lint `issues[]`, diagnostics, and timings; `ci-check`
   independently verifies the current source/wiki/artifact commitments. Fix
   supported errors without weakening a gate, and repeat the final owning sync
   first whenever a fix changes canonical Markdown. Review warning diagnostics
   even when lint exits zero. Normal lint runs the structural content checks;
   `--strict` additionally requires `index.md`, `log.md`, `entities/`,
   `modules/`, `workflows/`, `infrastructure/`, and a present, valid, fresh
   sync manifest. Dependency cycle, undeclared-dependency, and unused-dependency
   warnings remain diagnostics for the dependency-audit workflow; do not
   silence them or confuse them with strict structural failures. After a merge
   of two branches, resolve the source conflicts, run `team resolve-conflicts
   --write`, and then the owning sync. The command combines the prose of both
   branches; a text that both have changed keeps its conflict marks and remains
   a manual, evidence-backed decision. Never leave the wiki in a state where
   lint reports errors.

7. Inspect ordinary pending review separately when adopted. A semantic review
   may acknowledge an exact current basis with an explicit agent identity using
   the route above; sync alone never acknowledges prose. Report expired
   human-section reviews and stale machine-verification
   receipts with their existing reasons. Do not fabricate replacement human
   reviews or receipts. Then repeat the repository-policy check and follow
   [Repository handoff](repository-handoff.md).

For a trusted external source root, the configured team gate uses the same
explicit boundary:

```bash
llm-wiki team check --src-dir <repo> --allow-external-src --wiki-dir docs/llm_wiki --source-selection <profile>
```

`--wiki-dir` always remains inside the current project root. In an
`external_agent_docs` workspace, a semantic worker returns only the
packet-authorized changed paths and does not run an unassigned refresh. The
supervisor performs the owning sync/re-anchor and assigned validation against
the recorded source revision. A wiki-only snapshot cannot establish live
source freshness.

## Mutation and identity boundaries

Generated blocks and machine artifacts are application-owned. The semantic
sections and naming rules are owned by
[Canonical surfaces and naming](surfaces-naming.md); use that catalog rather
than inferring editability from prose-like formatting. Never hand-edit
`.llm-wiki-manifest.json`, `.llm-wiki-surface.json`,
`.llm-wiki-knowledge.json`, governance state, verification receipts, or a
derived site/vault to make a gate pass.

When governance exists, inspect rename identity before the first mutating
sync. An unambiguous supported one-to-one rename may carry the existing UID and
old aliases through sync or migration. An ambiguous fan-out, merge, target
collision, or manual move belongs to
[Durable knowledge governance](governance.md) and requires the governance
owner's explicit decision. Source disappearance never authors lifecycle. A
missing ledger is restored, not regenerated or reinitialized.

## Failure and recovery

Ordinary maintenance adoption stores a complete `committed` recovery snapshot
after successful publication. Use the actual retained complete directory and
adoption identity, not an invented path or latest projection. Recovery does not
approve prose or establish runtime currentness. Interrupted prepared adoption
and captured dirty-prose recovery require their explicit recovery options;
captured-preimage recovery requires owning sync before current review. Reads
and ordinary sync never implicitly adopt, downgrade or remove the marker.

- Stop on any sync, write, strict-lint, CI, or configured team-policy failure.
  Preserve the prior canonical state and report an unfinished gate as
  inconclusive; do not claim maintenance completed.
- Ordinary sync's broad-diff guard stops a plan affecting more than 50 files or
  more than 30 percent of tracked sources once the manifest contains at least
  10 sources. Inspect the reported paths and cause. Rerun with `--force` only
  when that exact broad change is intentional. Do not use force to conceal a
  stale or corrupt manifest, a governed identity conflict, or an unexpectedly
  broad source selection.
- Page writes and generated commitments are owned as one workflow. When an
  interrupted write leaves the old manifest authoritative, repeat the same
  owning command after capacity is safe rather than patching machine files.
  If sync emits `new_page_recovery` and new unowned pages block that retry,
  retain its exact journal hash and directory. Preview the explicit recovery:

  ```bash
  llm-wiki maintenance recover-new-pages --wiki-dir docs/llm_wiki --recovery-dir RECOVERY_DIR --expected-journal-hash JOURNAL_SHA256 --dry-run
  ```

  Review the returned page list before an authorized call without `--dry-run`.
  Only unchanged pages created by that rejected operation are removed; their
  postimages remain outside the wiki. Existing pages, source and committed
  authority stay untouched. Changed selection/authority, edited or replaced
  pages, unsafe links, wrong roots and altered journals refuse recovery.
  Rerun owning sync afterward; recovery alone establishes no currentness.
  Multi-page recovery is not atomic: on I/O failure preserve its partial result
  and retained postimages for explicit restoration, rather than forcing another
  retry. Readers never repair this state. Adopted authority recovery above
  retains its separate complete-snapshot contract.
- On disk-space, watcher, file-descriptor, swapping, or editor-responsiveness
  pressure, stop launching heavy work. Follow
  [Resource-aware execution](resources-context.md); a later single retry uses
  `--jobs 1`.
- Unsupported or unavailable analyzer coverage stays explicit. Do not claim
  affected files, relationships, contracts, or behavior were documented when
  the configured extractor could not observe them.
- Plain `sync` has no lock. An authorized unattended application uses
  `llm-wiki trigger-agent` with its timeout, diff/prompt bounds, lock, and
  circuit breaker instead of recreating that control loop. `--force` does not
  bypass the lock or breaker. Repository delivery policy still applies.
  LLM Wiki does not install Git hooks; repository updates remain explicit.
- `wiki-sync` may provide a richer changed-page worklist, optional-surface
  initialization, and automation diagnostics when it is separately installed.
  The complete correctness-critical loop is the procedure above and does not
  depend on that optional workflow.

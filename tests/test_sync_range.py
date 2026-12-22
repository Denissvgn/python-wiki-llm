"""Plan against the last landed wiki even when the requested range is narrower."""

from contextlib import contextmanager
from pathlib import Path

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import sync_range, sync_runtime
from llm_wiki_cli.services.sync_service import SyncRequest
from llm_wiki_engine import maintenance_state
from tests.test_change_selection import git
from tests.test_drift_snapshots import _protect, _state
from tests.test_exact_change_ranges import _commit, _write


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q")
    _write(tmp_path, "src/provider.py", "def service(): return 1\n")
    _write(tmp_path, "src/consumer.py", "from provider import service\ndef main(): return service()\n")
    _write(tmp_path, "src/stable.py", "class Stable: pass\n")
    return tmp_path


def _land(repo: Path) -> str:
    api.bootstrap_wiki("src", "wiki")
    return _commit(repo, "land verified wiki")


def _plan(repo, landed, diff="HEAD~..HEAD", **kwargs):
    return sync_range.plan_sync_range(repo, diff, landed_sha=landed, source_root="src", wiki_dir="wiki", **kwargs)


def test_expand_pending_changes_and_match_full_preview(repo, monkeypatch):
    _write(repo, "src/old.py", "class Moved: pass\n")
    _write(repo, "src/gone.py", "class Gone: pass\n")
    landed = _land(repo)
    _write(repo, "src/provider.py", "def service(name='guest'): return name\n")
    (repo / "src/old.py").rename(repo / "src/new.py")
    first = _commit(repo, "pending provider and move")
    (repo / "src/gone.py").unlink()
    current = _commit(repo, "delete a different source")
    # A new owner normally gets a random maintenance ID. Replay the same
    # allocation for exact equality of otherwise distinct packed proposals.
    allocated = []

    def allocate():
        uid = original()
        allocated.append(uid)
        return uid

    original = maintenance_state.uuid4
    monkeypatch.setattr(maintenance_state, "uuid4", allocate)
    ordinary = []
    artifacts = []
    simulate = sync_runtime._simulate_sync_dry_run

    def observe(options, prepared):
        return simulate(
            options, prepared, capture_artifacts=artifacts.append,
            visit_staged=lambda staged: ordinary.extend(sync_range._pages(options.wiki_dir, staged)),
        )

    with monkeypatch.context() as patch:
        patch.setattr(sync_runtime, "_simulate_sync_dry_run", observe)
        preview = sync_runtime.execute_sync(SyncRequest("src", "wiki", dry_run=True, cache=False, plugins=False))
    _protect(monkeypatch)
    before = _state(repo)
    monkeypatch.setattr(maintenance_state, "uuid4", iter(allocated).__next__)
    selection = _plan(repo, landed)
    monkeypatch.setattr(maintenance_state, "uuid4", iter(allocated).__next__)
    full = _plan(repo, landed, f"{landed}..HEAD", full_scope=True)
    assert _state(repo) == before
    assert (selection.requested_base, selection.landed_sha, selection.head_sha) == (first, landed, current)
    assert selection.expanded
    assert selection.complete and full.complete
    assert selection.guards == full.guards
    assert selection.guards == preview.guard_plan
    assert selection.pages == full.pages == tuple(ordinary)
    assert selection.storage == full.storage
    assert selection.storage == sync_range._storage(artifacts[0])
    assert selection.inventory == frozenset({"provider.py", "consumer.py", "new.py", "stable.py"})
    assert selection.pending == frozenset({"provider.py", "old.py", "new.py", "gone.py"})
    assert selection.removed == {"old.py", "gone.py"}
    assert "consumer.py" in selection.affected
    assert "stable.py" not in selection.removed
    assert "modules/stable.md" not in {page.path for page in selection.pages}
    assert "entities/Gone.md" in selection.tombstones
    assert {"index.md", "modules/provider.md", "modules/new.md", "entities/Moved.md"} <= {
        page.path for page in selection.pages
    }
    assert {".llm-wiki-manifest.json", ".llm-wiki-surface.json", ".llm-wiki-knowledge.json"} <= {
        artifact.path for artifact in selection.storage
    }


def _guards(plan):
    return {reason.guard for reason in plan.guards.reasons}


def test_selective_reverse_dependencies_and_complete_recheck(repo, monkeypatch):
    landed = _land(repo)
    _write(repo, "src/provider.py", "def service(value): return value\n")
    _commit(repo, "new required argument")
    _write(repo, "src/stable.py", "def uncommitted(): raise RuntimeError()\n")
    plan = _plan(repo, landed)
    assert plan.complete, plan.guards.reasons
    assert plan.pending == {"provider.py"}
    assert plan.inventory == {"stable.py", "consumer.py", "provider.py"}
    assert plan.affected == {"provider.py", "consumer.py"}, plan.fallbacks
    assert "analysis-cache-miss" in plan.fallbacks
    assert any(item.path == "modules/provider.md" for item in plan.obligations)
    assert "modules/consumer.md" in plan.candidates and "modules/stable.md" not in plan.candidates
    assert any("Functions" in after.heading_path for page in plan.pages if page.path == "modules/provider.md"
               for _, after in page.sections if after)

    original = sync_range.open_drift_snapshots

    @contextmanager
    def missing_record(*args, **kwargs):
        with original(*args, **kwargs) as pair:
            pair.head.accepted.inventory.inventory.pop("stable.py")
            yield pair

    monkeypatch.setattr(sync_range, "open_drift_snapshots", missing_record)
    incomplete = _plan(repo, landed)
    assert not incomplete.complete and not incomplete.removed and not incomplete.storage
    assert incomplete.guards.disposition() == "blocked"


def test_rejects_stale_tip_false_checkpoint_missing_and_shallow_history(repo):
    landed = _land(repo)
    _write(repo, "src/provider.py", "def service(x): return x\n")
    stale = _commit(repo, "not a verified landing")
    _write(repo, "src/other.py", "class Other: pass\n")
    _commit(repo, "newer work")
    assert _guards(_plan(repo, landed, f"{landed}..{stale}")) == {"stale-head"}
    assert _guards(_plan(repo, "a" * 40)) == {"missing-history"}
    assert _guards(_plan(repo, stale)) == {"unverified-landing"}
    (repo / ".git/shallow").write_text(landed + "\n", encoding="ascii")
    assert _guards(_plan(repo, landed)) == {"unverified-history"}


def test_unchanged_landing_has_no_removals_or_new_page_obligations(repo):
    landed = _land(repo)
    plan = _plan(repo, landed, "HEAD..HEAD")
    assert plan.complete and plan.inventory == {"consumer.py", "provider.py", "stable.py"}
    assert not plan.pending and not plan.removed and not plan.obligations
    assert not plan.pages and not plan.tombstones


def test_unlanded_head_wiki_cannot_reset_counts(repo):
    landed = _land(repo)
    _write(repo, "src/provider.py", "def service(x): return x\n")
    api.sync_wiki("src", "wiki")
    _commit(repo, "candidate wiki with no accepted landing")
    _write(repo, "src/second.py", "def new(): pass\n")
    _commit(repo, "last change alone")
    plan = _plan(repo, landed)
    assert plan.pending == {"provider.py", "second.py"}
    assert not plan.complete and "changed-wiki" in _guards(plan)
    assert not plan.storage


def test_guard_uses_all_pending_sources_including_earlier_merges(repo):
    landed = _land(repo)
    for n in range(50):
        _write(repo, f"src/n{n}.py", f"def call_{n}(): return {n}\n")
    _commit(repo, "first fifty")
    fifty = _plan(repo, landed)
    assert fifty.complete and len(fifty.pending) == 50
    assert "sources-count" not in _guards(fifty)
    _write(repo, "src/last.py", "def call_last(): return True\n")
    _write(repo, sync_range.TEAM_CONFIG_PATH.as_posix(), "{}")
    _commit(repo, "one more and an unapproved team policy")
    plan = _plan(repo, landed)
    assert len(plan.pending) == 51 and plan.expanded
    assert {"accepted-policy-change", "sources-count"} <= _guards(plan)
    assert plan.guards.disposition(size_limits={"sources-count": 51}) == "hold"
    assert not plan.guards.size_only


def test_changed_selection_cannot_turn_a_live_module_into_a_deletion(repo):
    from llm_wiki_engine.source_selection import SOURCE_SELECTION_PATH

    _write(repo, f"src/{SOURCE_SELECTION_PATH}",
           '{"schema_version":"llm-wiki-source-selection/v1","include":["stable.py"],"exclude":[]}')
    landed = _land(repo)
    _write(repo, f"src/{SOURCE_SELECTION_PATH}",
           '{"schema_version":"llm-wiki-source-selection/v1","include":["consumer.py"],"exclude":[]}')
    _commit(repo, "proposed source policy")
    plan = _plan(repo, landed)
    assert not plan.complete and "selection-changed" in _guards(plan)
    assert "stable.py" in plan.inventory and not plan.removed
    assert not plan.pages and not plan.storage


def test_recovery_capacity_failure_retains_planned_inputs(repo, monkeypatch):
    from llm_wiki_engine import maintenance_recovery

    landed = _land(repo)
    _write(repo, "src/provider.py", "def service(value): return value\n")
    _commit(repo, "new signature")
    monkeypatch.setattr(maintenance_recovery, "_MAX_CATALOG_BYTES", 200)
    plan = _plan(repo, landed)
    assert not plan.complete and "recovery-invalid" in _guards(plan)
    assert plan.pending == {"provider.py"}
    assert not plan.storage and not plan.pages


def test_first_infrastructure_and_global_input_keep_separate_counts(repo):
    landed = _land(repo)
    _write(repo, "src/Dockerfile", "FROM scratch\n")
    _write(repo, "requirements.txt", "dependency==2\n")
    _commit(repo, "infrastructure and resolver changes")
    plan = _plan(repo, landed)
    assert plan.complete, plan.guards.reasons
    assert "global-input-changed" in plan.fallbacks
    assert not plan.pending and plan.affected == plan.inventory
    assert any(page.path.startswith("infrastructure/") for page in plan.pages)
    assert next(g.numerator for g in plan.guards.checks if g.guard == "infrastructure-count") == 1


def test_ambiguous_moved_symbol_stays_blocked(repo):
    landed = _land(repo)
    (repo / "src/stable.py").unlink()
    _write(repo, "src/new.py", "class Stable: pass\nclass Stable: pass\n")
    _commit(repo, "ambiguous move")
    plan = _plan(repo, landed)
    assert not plan.complete and "unverified-owner" in _guards(plan)
    assert plan.guards.disposition() == "blocked"


def test_pending_work_crosses_ratio_without_authorizing_protected_retirement(tmp_path, monkeypatch):
    from tests.test_sync_protected_retirement import _project

    git(tmp_path, "init", "-q")
    page, _ = _project(tmp_path, monkeypatch, adopted=False, retire=False)
    for n in range(6):
        _write(tmp_path, f"src/n{n}.py", f"def call_{n}(): return {n}\n")
    # Reach a ten-source verified basis using the ordinary, unforced sync.
    api.sync_wiki("src", "wiki")
    landed = _commit(tmp_path, "ten inputs including an authored workflow")
    for n in range(3):
        _write(tmp_path, f"src/n{n}.py", f"def call_{n}(value): return value\n")
    _commit(tmp_path, "exactly thirty percent")
    threshold = _plan(tmp_path, landed)
    assert threshold.complete and "sources-ratio" not in _guards(threshold)
    _write(tmp_path, "src/entry.py", "def pipeline(): pass\n")
    _commit(tmp_path, "one more and a workflow retirement")
    before = page.read_bytes()
    plan = _plan(tmp_path, landed)
    assert len(plan.pending) == 4 and len(plan.inventory) == 10
    assert {"sources-ratio", "surface-retirement", "authored-behavior"} <= _guards(plan)
    assert plan.guards.disposition(size_limits={"sources-ratio": 40}) == "hold"
    assert page.read_bytes() == before

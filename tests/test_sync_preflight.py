"""Verify the publication boundary on local sync and its staged preview."""

from dataclasses import replace
from pathlib import Path

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import sync_runtime as runtime
from llm_wiki_cli.services.sync_service import SyncError, SyncRequest
from llm_wiki_engine import sync_recovery as recovery
from llm_wiki_engine.maintenance_protocol import snapshot_wiki


@pytest.fixture
def request_with_changes(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    src = Path("src")
    src.mkdir()
    (src / "first.py").write_text("def one(): return 1\n")
    api.bootstrap_wiki("src", "wiki", skip_workflows=True, skip_flows=True)
    (src / "first.py").write_text("def one(name): return name\n")
    for number in range(51):
        (src / f"another{number}.py").write_text(f"def extra{number}(): return 2\n")
    return SyncRequest(source_root=src, wiki_root="wiki", cache=False, plugins=False)


@pytest.mark.parametrize("preview", [True, False])
def test_capacity_failure_retains_source_gate_and_cannot_be_authorized_by_size(
    request_with_changes, monkeypatch, preview,
):
    wiki = Path("wiki")
    before = snapshot_wiki(wiki)
    calls = []

    def refuse(live, staged, plan, ledger):
        calls.append(staged)
        assert Path(live).resolve() == wiki.resolve() != staged.resolve()
        assert (staged / "modules/another50.md").is_file()
        assert snapshot_wiki(wiki) == before
        raise recovery.SyncRecoveryError("journal postimages 65 bytes exceed 64 bytes; reduce and retry")

    monkeypatch.setattr(recovery, "check_sync_capacity", refuse, raising=False)
    request = replace(request_with_changes, dry_run=preview, force=not preview)
    with pytest.raises(SyncError, match="journal postimages 65") as stopped:
        runtime.execute_sync(request)
    assert stopped.value.exit_code == 2
    assert len(calls) == 1 and not calls[0].exists()
    assert snapshot_wiki(wiki) == before
    plan = stopped.value.guard_plan
    assert plan is not None
    assert "size" in {reason.category for reason in plan.reasons}
    assert plan.reasons[-1].category == "storage" and not plan.size_only
    assert plan.disposition(size_limits={reason.guard: 1_000_000 for reason in plan.reasons}) == "blocked"


def test_space_failure_precedes_copy_and_live_writes(request_with_changes, monkeypatch):
    before = snapshot_wiki(Path("wiki"))

    def refuse(live, scratch):
        assert Path(live).resolve() == Path("wiki").resolve()
        assert not any(Path(scratch).iterdir())
        raise recovery.SyncRecoveryError("scratch requires 10 bytes, available 9 bytes, free space and retry")

    monkeypatch.setattr(recovery, "check_staging_space", refuse, raising=False)
    with pytest.raises(SyncError, match="scratch requires 10") as stopped:
        runtime.execute_sync(replace(request_with_changes, force=True))
    assert stopped.value.exit_code == 2
    assert snapshot_wiki(Path("wiki")) == before


@pytest.fixture
def git_project(tmp_path, monkeypatch):
    from tests.test_change_selection import git
    from tests.test_exact_change_ranges import _commit

    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "core.autocrlf", "false")
    git(tmp_path, "config", "core.longpaths", "true")
    src = tmp_path / "src"
    src.mkdir()
    (src / "first.py").write_text("def one(): return 1\n")
    _commit(tmp_path, "initial sources")
    api.bootstrap_wiki("src", "wiki", skip_workflows=True, skip_flows=True, knowledge_format="v1")
    return SyncRequest(source_root=src, wiki_root="wiki", cache=False, plugins=False, force=True)


def test_git_exclusion_of_new_native_page_blocks_before_live_write(git_project, tmp_path):
    from tests.test_change_selection import git

    git(tmp_path, "add", "wiki")
    Path(".gitignore").write_text("wiki/modules/late.md\n")
    Path("src/late.py").write_text("def late(): return 42\n")
    before = snapshot_wiki(Path("wiki"))
    index = git(tmp_path, "ls-files", "--stage")
    for preview in (True, False):
        with pytest.raises(SyncError) as stopped:
            runtime.execute_sync(replace(git_project, force=not preview, dry_run=preview))
        assert stopped.value.exit_code == 2
        assert stopped.value.guard_plan is not None
        assert stopped.value.guard_plan.disposition(size_limits={"source-count": 100}) == "blocked"
        assert snapshot_wiki(Path("wiki")) == before
        assert git(tmp_path, "ls-files", "--stage") == index

    Path(".gitignore").write_text("")
    runtime.execute_sync(git_project)
    assert Path("wiki/modules/late.md").is_file()
    assert git(tmp_path, "ls-files", "--stage") == index


def test_explicit_delivery_checks_the_index_even_for_a_noop(git_project, tmp_path):
    from llm_wiki_cli.services.wiki_git_delivery import GitDelivery
    from tests.test_change_selection import git

    runtime.execute_sync(git_project)
    git(tmp_path, "add", "wiki")
    head = git(tmp_path, "rev-parse", "HEAD")
    proof = GitDelivery(base=head, head=head)
    before = snapshot_wiki(Path("wiki"))
    runtime.execute_sync(git_project, delivery=proof)
    assert snapshot_wiki(Path("wiki")) == before
    git(tmp_path, "rm", "--cached", "-q", "wiki/modules/first.md")
    index = git(tmp_path, "ls-files", "--stage")
    with pytest.raises(SyncError) as stopped:
        runtime.execute_sync(git_project, delivery=proof)
    assert stopped.value.exit_code == 2
    assert snapshot_wiki(Path("wiki")) == before
    assert git(tmp_path, "ls-files", "--stage") == index


def test_fresh_trunk_writer_still_needs_complete_staged_delivery(tmp_path, monkeypatch):
    from llm_wiki_cli.services.wiki_git_delivery import GitDelivery
    from tests.test_change_selection import git
    from tests.test_drift_ownership import _BRANCH, _NEW, _OLD, _WIKI, _decide, _exit, _trunk
    from tests.test_exact_change_ranges import _commit, _write

    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q", "-b", _BRANCH)
    git(tmp_path, "config", "core.autocrlf", "false")
    git(tmp_path, "config", "core.longpaths", "true")
    _write(tmp_path, "src/app.py", _OLD)
    api.bootstrap_wiki("src", _WIKI)
    _trunk(tmp_path)
    baseline = _commit(tmp_path, "accepted policy and generated wiki")
    _write(tmp_path, "src/app.py", _NEW)
    target = _commit(tmp_path, "source change awaiting trunk refresh")
    pending = _decide(tmp_path, base=baseline)
    _exit(pending, 0)
    assert pending.pending_refresh and not pending.verified_writer

    request = SyncRequest(source_root=Path("src"), wiki_root=_WIKI, cache=False, plugins=False, force=True)
    runtime.execute_sync(request)
    candidate = _commit(tmp_path, "trunk refresh")
    fresh = _decide(tmp_path, base=target, writer=True)
    _exit(fresh, 0)
    assert fresh.verified_writer and not fresh.pending_refresh
    assert fresh.report["writer"]["disposition"] == "not-evaluated"

    proof = GitDelivery(base=target, head=candidate)
    runtime.execute_sync(replace(request, dry_run=True), delivery=proof)
    before = snapshot_wiki(Path(_WIKI))
    git(tmp_path, "rm", "--cached", "-q", f"{_WIKI}/modules/app.md")
    index = git(tmp_path, "ls-files", "--stage")
    with pytest.raises(SyncError, match="missing staged files") as stopped:
        runtime.execute_sync(request, delivery=proof)
    assert stopped.value.exit_code == 2
    assert stopped.value.guard_plan is not None
    assert stopped.value.guard_plan.disposition(size_limits={"source-count": 100}) == "blocked"
    assert git(tmp_path, "ls-files", "--stage") == index
    assert snapshot_wiki(Path(_WIKI)) == before


def test_explicit_delivery_cannot_prune_after_proving_the_index(tmp_path, monkeypatch):
    from llm_wiki_cli.services.sync_service import SyncRequestError
    from llm_wiki_cli.services.wiki_git_delivery import GitDelivery
    from llm_wiki_engine.knowledge_storage_diagnostics import storage_report
    from tests.test_change_selection import git
    from tests.test_exact_change_ranges import _commit, _write

    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "core.autocrlf", "false")
    git(tmp_path, "config", "core.longpaths", "true")
    wiki = tmp_path / "wiki"
    _write(tmp_path, "src/app.py", "def lookup(n: int) -> int: return n\n")
    api.bootstrap_wiki("src", "wiki", knowledge_format="packed-v4-deflate", skip_flows=True, skip_workflows=True)
    base = _commit(tmp_path, "initial packed wiki")
    request = SyncRequest(source_root=Path("src"), wiki_root="wiki", cache=False, plugins=False, force=True)
    _write(tmp_path, "src/app.py", "def lookup(n: str) -> str: return n\n")
    runtime.execute_sync(request)
    proof = GitDelivery(base=base, head=_commit(tmp_path, "replace packed objects"))
    before = snapshot_wiki(wiki)
    index = (tmp_path / ".git/index").read_bytes()
    orphans = storage_report(wiki, full=True)["unreferenced_objects"]
    assert orphans
    runtime.execute_sync(replace(request, dry_run=True), delivery=proof)

    for preview in (True, False):
        with pytest.raises(SyncRequestError, match="prune-storage") as blocked:
            runtime.execute_sync(replace(request, dry_run=preview, prune_storage=True), delivery=proof)
        assert blocked.value.exit_code == 2
        assert snapshot_wiki(wiki) == before
        assert (tmp_path / ".git/index").read_bytes() == index

    # Cleanup remains an independent, explicit operation. A new stage is
    # required before the resulting snapshot can pass a delivery check.
    outcome = runtime.execute_sync(replace(request, prune_storage=True))
    assert outcome.storage_cleanup is not None
    assert sorted(outcome.storage_cleanup["removed"]) == sorted(orphans)
    with pytest.raises(SyncError, match="unexpected staged files"):
        runtime.execute_sync(replace(request, dry_run=True), delivery=proof)
    git(tmp_path, "add", "-u", "--", "wiki")
    runtime.execute_sync(replace(request, dry_run=True), delivery=proof)

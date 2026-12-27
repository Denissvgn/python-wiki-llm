"""Installed Action provider protocol over checkout-free Git objects."""

import json

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import team
from llm_wiki_cli.services.drift_report import validate_drift_report
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME
from tests.test_change_selection import git
from tests.test_drift_snapshots import _state
from tests.test_exact_change_ranges import _commit, _write


@pytest.fixture
def history(tmp_path, monkeypatch):
    work = tmp_path / "source repo"
    work.mkdir()
    monkeypatch.chdir(work)
    git(work, "init", "-q", "-b", "main")
    _write(work, "src/app.py", "def run(value: int) -> int: return value\n")
    api.bootstrap_wiki("src", "docs/wiki")
    base = _commit(work, "accepted")
    policy = team.default_team_config("docs/wiki", ownership={
        "mode": "trunk", "writer_branches": ["docs/wiki-sync"],
    })
    _write(work, team.TEAM_CONFIG_PATH, json.dumps(policy))
    target = _commit(work, "switch to trunk")
    git(work, "switch", "--detach", base)
    _write(work, "src/app.py", "def run(value: str) -> str: return value\n")
    stale = _commit(work, "change the API")
    api.sync_wiki("src", "docs/wiki")
    repaired = _commit(work, "refresh the wiki")
    bare = tmp_path / "objects"
    git(work, "clone", "--bare", "--no-local", ".", str(bare))
    monkeypatch.chdir(tmp_path)
    return bare, base, target, stale, repaired


def _invoke(capsys, repo, base, policy, head, *, sender="fork/pkg", branch="docs/wiki-sync", kind="fork"):
    from llm_wiki_cli.services import drift_action

    event = dict(
        base_sha=base, head_sha=head, policy_sha=policy, src_dir="src", wiki_dir="docs/wiki",
        repository="org/pkg", base_ref="refs/heads/main", head_repository=sender, head_ref=branch,
        event_kind=kind,
    )
    before = _state(repo)
    capsys.readouterr()
    code = drift_action.main([
        "--repo", str(repo), *(f"--{k.replace('_', '-')}={v}" for k, v in event.items()),
    ])
    result = capsys.readouterr()
    assert _state(repo) == before
    assert result.err == ""
    report = json.loads(result.out)
    validate_drift_report(report)
    assert code == report["exit_code"]
    assert report["runtime"]["delivery_id"] == drift_action.delivery_id(**event)
    assert (report["comparison"]["base_sha"], report["comparison"]["head_sha"]) == (base, head)
    assert report["writer"]["disposition"] in {"not-evaluated", "blocked", "hold"}
    return report


def test_policy_is_bound_to_the_actual_target_even_when_the_range_is_identical(history, capsys):
    bare, base, target, stale, repaired = history
    drift = _invoke(capsys, bare, base, base, stale)
    assert drift["decision"] == "drift"
    assert any(f["kind"] == "structural" for f in drift["findings"])
    clean = _invoke(capsys, bare, base, base, repaired)
    assert clean["decision"] == "clean"
    assert not clean["findings"]

    # A fork can name its branch after the bot. It still cannot edit a trunk-owned wiki.
    pending = _invoke(capsys, bare, base, target, stale)
    assert pending["decision"] == "clean"
    assert any(f["reason"].startswith("Pending trunk") for f in pending["findings"])
    assert pending["runtime"] != drift["runtime"]
    assert pending["comparison"]["policy_digest"] != drift["comparison"]["policy_digest"]
    denied = _invoke(capsys, bare, base, target, repaired)
    assert denied["decision"] == "drift"
    assert any(f["kind"] == "policy" for f in denied["findings"])
    assert denied["writer"]["disposition"] == "blocked"


def test_action_checks_history_and_never_grants_a_writer_by_name(history, capsys):
    bare, base, target, stale, repaired = history
    unverified = _invoke(capsys, bare, base, target, stale, sender="org/pkg")
    assert unverified["decision"] == "drift"
    assert any("Unverified trunk writer" in f["reason"] for f in unverified["findings"])
    wrong_base = _invoke(capsys, bare, stale, target, repaired)
    assert wrong_base["decision"] == "incomplete"
    assert any(c["rule"] == "ownership" and c["status"] == "partial" for c in wrong_base["coverage"])
    assert wrong_base["writer"]["disposition"] == "blocked"
    self_policy = _invoke(capsys, bare, base, repaired, repaired)
    assert self_policy["decision"] == "incomplete"


def test_unsupported_language_is_advisory_for_an_unrelated_change(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q", "-b", "main")
    _write(tmp_path, "src/app.py", "def run(value: int) -> int: return value\n")
    _write(tmp_path, "src/run.sh", "echo ready\n")
    api.bootstrap_wiki("src", "docs/wiki")
    base = _commit(tmp_path, "accepted")
    _write(tmp_path, "README.md", "Notes\n")
    head = _commit(tmp_path, "unrelated")
    report = _invoke(capsys, tmp_path, base, base, head)
    assert report["decision"] == "clean" and not report["findings"]
    gap, = (row for row in report["coverage"] if row["status"] in ("partial", "unavailable"))
    assert gap["rule"] == "source-languages" and "run.sh" in gap["reason"]
    assert not report["rules"]["source-languages"]["required"]


def test_merge_group_reports_its_own_changes_against_a_waiting_parent(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q", "-b", "main")
    _write(tmp_path, "src/app.py", "def run(value: int) -> int: return value\n")
    _write(tmp_path, "src/other.py", "def stop(value: int) -> int: return value\n")
    api.bootstrap_wiki("src", "docs/wiki")
    target = _commit(tmp_path, "accepted")
    _write(tmp_path, "src/app.py", "def run(value: str) -> str: return value\n")
    parent = _commit(tmp_path, "first queued change")
    _write(tmp_path, "src/other.py", "def stop(value: str) -> str: return value\n")
    head = _commit(tmp_path, "second queued change")
    queue = dict(sender="org/pkg", branch=f"refs/heads/gh-readonly-queue/main/pr-2-{parent}", kind="merge-group")

    def pages(report, kind):
        return {f["target"]["path"] for f in report["findings"] if f["kind"] == kind}

    waiting = _invoke(capsys, tmp_path, parent, target, head, **queue)
    assert waiting["decision"] == "drift"
    assert pages(waiting, "structural") == {"modules/other.md"}
    landed = _invoke(capsys, tmp_path, parent, parent, head, **queue)
    assert landed["decision"] == "drift"
    assert pages(landed, "structural") == {"modules/other.md"}

    # Only a merge group can start after the target. A pull request with the
    # same commits would hide its own first commit from the comparison.
    assert _invoke(capsys, tmp_path, parent, target, head)["decision"] == "incomplete"
    direct = _invoke(capsys, tmp_path, target, target, head)
    assert pages(direct, "structural") == {"modules/app.md", "modules/other.md"}
    git(tmp_path, "switch", "-q", "--detach", target)
    _write(tmp_path, "note.txt", "sibling")
    sibling = _commit(tmp_path, "pushed past the queue")
    for base, policy in ((parent, sibling), (sibling, target), (target, parent), (head, target)):
        report = _invoke(capsys, tmp_path, base, policy, head, **queue)
        assert report["decision"] == "incomplete"
        assert any(row["rule"] == "ownership" and row["status"] == "partial" for row in report["coverage"])


def test_provider_does_not_use_ambient_helpers_or_echo_capture_errors(history, capsys, monkeypatch):
    from llm_wiki_cli.services import drift_action, helper_cache
    from llm_wiki_cli.services.drift_snapshots import DriftSnapshotError

    bare, base, _, stale, _ = history
    monkeypatch.setattr(helper_cache, "user_helper_cache_root", lambda: pytest.fail("ambient cache"))
    assert _invoke(capsys, bare, base, base, stale)["decision"] == "drift"

    def unavailable(*args, **kwargs):
        raise DriftSnapshotError("sensitive source data")

    monkeypatch.setattr(drift_action, "open_drift_snapshots", unavailable)
    gap = _invoke(capsys, bare, base, base, stale)
    assert gap["decision"] == "incomplete"
    assert "sensitive source data" not in json.dumps(gap)
    assert gap["writer"]["disposition"] == "blocked"


def test_first_wiki_uses_current_surfaces_without_inventing_a_baseline(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q", "-b", "main")
    _write(tmp_path, "src/app.py", "def run(value: int) -> int: return value\n")
    base = _commit(tmp_path, "no wiki")
    api.bootstrap_wiki("src", "docs/wiki")
    head = _commit(tmp_path, "first wiki")
    first = _invoke(capsys, tmp_path, base, base, head)
    assert first["decision"] == "incomplete"
    assert first["findings"] == []
    assert first["comparison"]["baseline"] == "missing"
    assert first["writer"]["disposition"] == "blocked"

    _write(tmp_path, "src/app.py", "def run(value: str) -> str: return value\n")
    stale = _commit(tmp_path, "stale function")
    report = _invoke(capsys, tmp_path, base, base, stale)
    assert report["decision"] == "incomplete"
    finding, = report["findings"]
    assert finding["target"]["path"] == "modules/app.md"
    assert "Functions" in finding["target"]["section"]
    assert finding["kind"] == "review"


@pytest.mark.parametrize("stale", [False, True])
def test_restoring_only_the_manifest_inspects_unchanged_markdown(tmp_path, monkeypatch, capsys, stale):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q", "-b", "main")
    _write(tmp_path, "src/app.py", "def run(value: int) -> int: return value\n")
    api.bootstrap_wiki("src", "docs/wiki")
    if stale:
        _write(tmp_path, "src/app.py", "def run(value: str) -> str: return value\n")
    manifest = tmp_path / "docs/wiki" / MANIFEST_FILENAME
    saved = manifest.read_bytes()
    manifest.unlink()
    base = _commit(tmp_path, "source and pages without a manifest")
    manifest.write_bytes(saved)
    head = _commit(tmp_path, "supply only the manifest")
    report = _invoke(capsys, tmp_path, base, base, head)
    assert report["decision"] == "incomplete"
    assert report["comparison"]["baseline"] == "missing"
    assert any(row["rule"] == "generated-head" and row["observed"] > 0 for row in report["coverage"])
    assert len(report["findings"]) == int(stale)
    if stale:
        finding, = report["findings"]
        assert finding["target"]["path"] == "modules/app.md"
        assert "Functions" in finding["target"]["section"]
        assert finding["kind"] == "review"

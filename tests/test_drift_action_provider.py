"""Installed Action provider protocol over checkout-free Git objects."""

import json
import os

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


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A repository whose accepted wiki covers two modules, one of them unreadable."""
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q", "-b", "main")
    _write(tmp_path, "src/app.py", 'def run(value: int) -> int:\n    """Run once."""\n    return value\n')
    _write(tmp_path, "src/legacy.py", "print 'an older dialect'\n")
    return tmp_path


def _accept(project):
    api.bootstrap_wiki("src", "docs/wiki")
    return _commit(project, "accepted")


def _gaps(report, *, required):
    return {row["rule"]: row["reason"] for row in report["coverage"]
            if row["status"] in ("partial", "unavailable") and report["rules"][row["rule"]]["required"] is required}


def _change(project, base, files, message="change"):
    git(project, "reset", "-q", "--hard", base)
    for path, text in files.items():
        if text is None:
            (project / path).unlink()
        else:
            _write(project, path, text)
    return _commit(project, message)


def test_unreadable_file_counts_only_for_the_change_that_edits_it(project, capsys):
    base = _accept(project)
    unrelated = _invoke(capsys, project, base, base, _change(project, base, {"README.md": "Notes\n"}))
    assert unrelated["decision"] == "clean" and not _gaps(unrelated, required=True)
    assert _gaps(unrelated, required=False)["source-files"] == "Files without a page: legacy.py (syntax-error)"

    code = {"src/app.py": "import legacy\n\n\ndef start(value): return legacy.x\n"}
    stale = _invoke(capsys, project, base, base, _change(project, base, code))
    assert stale["decision"] == "drift"
    api.sync_wiki("src", "docs/wiki", force=True)
    fresh = _invoke(capsys, project, base, base, _commit(project, "refresh"))
    assert fresh["decision"] == "clean" and not fresh["findings"]

    for path in ("src/legacy.py", "src/another.py"):
        broken = _invoke(capsys, project, base, base, _change(project, base, {path: "print 'still old'\n"}))
        assert broken["decision"] == "incomplete"
        assert path.removeprefix("src/") in _gaps(broken, required=True)["section-owners"]
    for text, decision in (("def works(): pass\n", "drift"), (None, "clean")):
        report = _invoke(capsys, project, base, base, _change(project, base, {"src/legacy.py": text}))
        assert report["decision"] == decision


def test_page_of_a_file_that_no_longer_parses_needs_a_decision(project, capsys):
    base = _accept(project)
    report = _invoke(capsys, project, base, base, _change(project, base, {"src/app.py": "def run(\n"}))
    assert report["decision"] == "incomplete"
    assert "app.py" in _gaps(report, required=True)["section-owners"]
    with pytest.raises(Exception, match="still captured"):
        api.sync_wiki("src", "docs/wiki", force=True)


@pytest.mark.skipif(os.name == "nt", reason="Links need a POSIX file system")
def test_links_and_submodules_leave_the_verdict_to_the_change(project, capsys):
    _write(project, "lib/helper.py", "def aid(): pass\n")
    _write(project, "README.md", "Project\n")
    for path, target in (("CLAUDE.md", "README.md"), ("src/shared", "../lib"), ("etc", "/etc")):
        (project / path).symlink_to(target)
    (project / "src/vendored").mkdir()
    git(project, "update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},src/vendored")
    base = _accept(project)
    report = _invoke(capsys, project, base, base, _change(project, base, {"notes.md": "Notes\n"}))
    assert report["decision"] == "clean"
    named = [row["reason"] for row in report["coverage"] if row["rule"] == "source-files" and row["reason"]]
    assert "Submodules are not read: src/vendored" in named

    stale = _invoke(capsys, project, base, base, _change(project, base, {"src/app.py": "def go(): pass\n"}))
    assert stale["decision"] == "drift"
    git(project, "reset", "-q", "--hard", base)
    (project / "src/shared").unlink()
    (project / "src/shared").symlink_to("../docs")
    assert _invoke(capsys, project, base, base, _commit(project, "retarget"))["decision"] == "clean"
    git(project, "reset", "-q", "--hard", base)
    git(project, "update-index", "--add", "--cacheinfo", f"160000,{'2' * 40},src/vendored")
    git(project, "commit", "-q", "-m", "newer submodule")
    assert _invoke(capsys, project, base, base, git(project, "rev-parse", "HEAD"))["decision"] == "clean"
    git(project, "reset", "-q", "--hard", base)
    page = project / "docs/wiki/modules/app.md"
    page.unlink()
    page.symlink_to("../../../README.md")
    assert _invoke(capsys, project, base, base, _commit(project, "link in the wiki"))["decision"] == "incomplete"


def test_page_of_a_file_inside_a_submodule_cannot_be_checked(project, capsys):
    _write(project, "src/vendored/dep.py", "def dependency(): pass\n")
    api.bootstrap_wiki("src", "docs/wiki")
    git(project, "add", ".")
    git(project, "rm", "-q", "-r", "--cached", "src/vendored")
    git(project, "update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},src/vendored")
    git(project, "commit", "-q", "-m", "wiki from a checkout with submodules")
    base = git(project, "rev-parse", "HEAD")
    _write(project, "README.md", "Notes\n")
    git(project, "add", "README.md")
    git(project, "commit", "-q", "-m", "notes")
    assert _invoke(capsys, project, base, base, git(project, "rev-parse", "HEAD"))["decision"] == "clean"
    _write(project, "src/app.py", "def go(): pass\n")
    git(project, "add", "src/app.py")
    git(project, "commit", "-q", "-m", "code")
    report = _invoke(capsys, project, base, base, git(project, "rev-parse", "HEAD"))
    assert report["decision"] == "incomplete"
    assert "vendored/dep.py" in _gaps(report, required=True)["section-owners"]


def test_hand_edit_without_a_sync_counts_only_for_its_own_change(project, capsys):
    _accept(project)
    page = "docs/wiki/modules/app.md"
    edited = (project / page).read_text(encoding="utf-8").replace("Run once.", "Runs one time.")
    base = git(project, "rev-parse", "HEAD")
    own = _invoke(capsys, project, base, base, _change(project, base, {page: edited}))
    assert own["decision"] == "incomplete"
    assert _gaps(own, required=True)["section-head"] == "storage-markdown-mismatch"

    base = git(project, "rev-parse", "HEAD")
    later = {"src/app.py": 'def run(value: str) -> str:\n    """Run once."""\n    return value\n'}
    stale = _invoke(capsys, project, base, base, _change(project, base, later))
    assert stale["decision"] == "drift" and not _gaps(stale, required=True)
    assert "older-gaps" in _gaps(stale, required=False)
    api.sync_wiki("src", "docs/wiki")
    fresh = _invoke(capsys, project, base, base, _commit(project, "refresh"))
    assert fresh["decision"] == "clean" and not fresh["findings"]
    assert "Runs one time." in (project / page).read_text(encoding="utf-8")


def test_missing_helper_blocks_code_changes_but_no_unrelated_ones(project, capsys):
    _accept(project)
    _write(project, "src/view.ts", "export const view = 1\n")
    base = _commit(project, "a language whose helper is missing here")
    unrelated = _invoke(capsys, project, base, base, _change(project, base, {"README.md": "Notes\n"}))
    assert unrelated["decision"] == "clean"
    assert "typescript helper" in " ".join(
        row["reason"] or "" for row in unrelated["coverage"] if row["rule"] == "older-gaps")
    code = _invoke(capsys, project, base, base, _change(project, base, {"src/app.py": "def go(): pass\n"}))
    assert code["decision"] == "incomplete"


@pytest.mark.parametrize("ignored, decision", [("*.log\n", "clean"), ("legacy.py\nextra.py\n", "incomplete")])
def test_ignore_file_matters_only_if_it_selects_other_sources(project, capsys, ignored, decision):
    _write(project, "src/extra.py", "def extra(): pass\n")
    base = _accept(project)
    head = _change(project, base, {"src/.gitignore": ignored})
    report = _invoke(capsys, project, base, base, head)
    assert report["decision"] == decision
    # The same edit on the target says nothing about a change that branched off before.
    notes = _change(project, base, {"README.md": "Notes\n"})
    assert _invoke(capsys, project, base, head, notes)["decision"] == "clean"


@pytest.mark.skipif(os.name == "nt", reason="Links need a POSIX file system")
def test_refused_snapshot_names_its_reason(project, capsys):
    selection = {"schema_version": "llm-wiki-source-selection/v1", "include": ["app.py"], "exclude": []}
    _write(project, "src/.llm-wiki/source-selection.json", json.dumps(selection))
    base = _accept(project)
    (project / "src/app.py").unlink()
    (project / "src/app.py").symlink_to("legacy.py")
    report = _invoke(capsys, project, base, base, _commit(project, "a link among the selected files"))
    assert report["decision"] == "incomplete"
    reason = _gaps(report, required=True)["snapshot-inputs"]
    assert reason.startswith("The committed comparison could not be verified. source_selection: ")
    assert "'app.py'" in reason and str(project) not in reason


def test_refused_snapshot_never_names_the_private_tree(project, capsys):
    selection = {"schema_version": "llm-wiki-source-selection/v1", "include": ["app.py", "part/tool.py"], "exclude": []}
    _write(project, "src/.llm-wiki/source-selection.json", json.dumps(selection))
    _write(project, "src/part/tool.py", "def tool(): pass\n")
    base = _accept(project)
    (project / "src/part/tool.py").unlink()
    (project / "src/part").rmdir()
    _write(project, "src/part", "now a file\n")
    # The error of the operating system contains the path of the private tree.
    report = _invoke(capsys, project, base, base, _commit(project, "a file in place of a directory"))
    assert report["decision"] == "incomplete"
    assert _gaps(report, required=True)["snapshot-inputs"] == "The committed comparison could not be verified"

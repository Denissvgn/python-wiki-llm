"""Hosted self-test against the isolated installed provider and native POSIX runner.

This explicit suite is invoked by action-selftest.yml on Ubuntu and by native
candidate verification. The platform-independent envelope tests run in ordinary CI.
"""

import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from time import monotonic, sleep

import pytest
import yaml

import llm_wiki_cli
import llm_wiki_engine
from llm_wiki_cli import api
from llm_wiki_cli.services import drift_action
from llm_wiki_cli.services.drift_report import validate_drift_report
from tests.test_change_selection import git
from tests.test_drift_snapshots import _state
from tests.test_exact_change_ranges import _commit, _write
from tests.test_wiki_drift_action import ACTION, QUEUE, REPO
from tests.test_wiki_drift_action import history as history, pr as pr, run_event as run_event
from tests.test_wiki_drift_action_delivery import BINDING, _paths, runner as runner


def test_selftest_process_uses_the_installed_provider():
    installed = os.environ.get("DRIFT_ACTION_TEST_PYTHON")
    assert installed, "Set DRIFT_ACTION_TEST_PYTHON to the isolated installed candidate"
    prefix = Path(installed).parent.parent.resolve()
    assert Path(sys.prefix).resolve() == prefix and sys.prefix != sys.base_prefix
    for module in (llm_wiki_cli, llm_wiki_engine, drift_action):
        assert module.__file__ is not None
        assert Path(module.__file__).resolve().is_relative_to(prefix), module.__file__


@pytest.mark.parametrize("event_kind", ["fork", "merge-group"])
def test_installed_runner_keeps_incomplete_bound_events_and_artifact(history, pr, run_event, event_kind):
    from llm_wiki_cli.services.drift_action import delivery_id

    repo, common, tip, head, merged, _ = history
    if event_kind == "fork":
        pr["pull_request"]["draft"] = False
        pr["pull_request"]["base"]["sha"], pr["pull_request"]["head"]["sha"] = tip, head
        result = run_event(pr, origin=repo, reason="required-evidence-incomplete", kind="fork",
                           GITHUB_SHA=merged, live=True)
        expected = (common, head, "fork/app", "docs/wiki-sync")
    else:
        event = {"action": "checks_requested", "repository": {"full_name": REPO}, "merge_group": {
            "base_ref": "refs/heads/main", "base_sha": tip, "head_ref": QUEUE, "head_sha": merged,
        }}
        result = run_event(event, origin=repo, reason="required-evidence-incomplete", kind=event_kind,
                           GITHUB_EVENT_NAME="merge_group", GITHUB_REF=QUEUE, GITHUB_SHA=merged, live=True)
        expected = (tip, merged, REPO, QUEUE)
    base, head, head_repository, head_ref = expected
    path = Path(result["report-path"])
    assert path.is_file() and not path.is_symlink() and list(path.parent.iterdir()) == [path]
    assert list(path.parent.parent.iterdir()) == [path.parent]
    document = json.loads(path.read_bytes())
    validate_drift_report(document)
    assert document["runtime"]["delivery_id"] == delivery_id(
        base_sha=base, head_sha=head, policy_sha=tip, src_dir=".", wiki_dir="docs/llm_wiki",
        repository=REPO, base_ref="refs/heads/main", head_repository=head_repository, head_ref=head_ref,
        event_kind=event_kind,
    )
    assert document["decision"] == "incomplete" and result["exit-code"] == "2"
    assert document["decision_digest"] == result["decision-digest"]


def test_live_process_capture_checks_bytes_and_status(tmp_path, runner):
    capture = runner["_capture"]
    env = {"PATH": os.defpath}
    result = capture([sys.executable, "-I", "-c", "import sys; sys.stdout.write('1234'); sys.exit(1)"],
                     cwd=tmp_path, env=env, deadline=monotonic() + 10, limit=4)
    assert result == (1, b"1234")
    with pytest.raises(runner["DriftDeliveryError"], match="byte limit"):
        capture([sys.executable, "-I", "-c", "print('x' * 10000)"], cwd=tmp_path, env=env,
                deadline=monotonic() + 10, limit=4)
    with pytest.raises(runner["DriftDeliveryError"], match="time budget"):
        capture([sys.executable, "-I", "-c", "import time; time.sleep(10)"], cwd=tmp_path, env=env,
                deadline=monotonic() + 0.1, limit=10)


@pytest.mark.parametrize("boundary", ["binder", "capture"])
def test_live_timeout_reaps_provider_descendants(tmp_path, runner, boundary):
    marker = tmp_path / "still-running"
    child = f"import time; from pathlib import Path; time.sleep(0.8); Path({str(marker)!r}).touch()"
    command = [sys.executable, "-I", "-c",
               f"import subprocess, sys, time; subprocess.Popen([sys.executable, '-I', '-c', {child!r}]); time.sleep(10)"]
    if boundary == "binder":
        bind = runpy.run_path(str(ACTION / "bind.py"))
        with pytest.raises(subprocess.TimeoutExpired):
            bind["_run"](command, cwd=tmp_path, env={"PATH": os.defpath}, timeout=0.15, check=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        with pytest.raises(runner["DriftDeliveryError"], match="time budget"):
            runner["_capture"](command, cwd=tmp_path, env={"PATH": os.defpath},
                               deadline=monotonic() + 0.15, limit=100)
    sleep(1)
    assert not marker.exists()


def test_summary_link_accepts_only_the_uploaded_artifact_for_the_current_run(tmp_path):
    action = yaml.safe_load((ACTION / "action.yml").read_text())
    script = action["runs"]["steps"][-1]["run"]
    summary = tmp_path / "summary"
    prefix = f"https://github.com/{REPO}/actions/runs/123/artifacts/"
    for url, accepted in ((prefix + "456", True), (prefix + "456)\nspoof", False),
                          (prefix.replace(REPO, "fork/app") + "456", False),
                          (prefix.replace("/123/", "/999/") + "456", False), (prefix + "1" * 500, False)):
        summary.write_text("")
        env = {"PATH": os.defpath, "GITHUB_REPOSITORY": REPO, "GITHUB_RUN_ID": "123",
               "DRIFT_ARTIFACT_URL": url, "GITHUB_STEP_SUMMARY": str(summary)}
        result = subprocess.run(["/bin/bash", "-c", script], cwd=tmp_path, env=env, capture_output=True, check=False)
        assert (result.returncode == 0) == accepted
        assert summary.read_text() == (f"[Download the validated drift JSON]({url})\n" if accepted else "")


def test_helper_provisioning_scans_both_commits_without_executing_or_reading_checkout(tmp_path, runner):
    repo = tmp_path / "origin"
    repo.mkdir()
    git(repo, "init", "-q")
    _write(repo, "src/old.ts", "// removed")
    _write(repo, "unrelated/outside.rs", "// outside selected scope")
    base = _commit(repo, "base")
    (repo / "src/old.ts").unlink()
    _write(repo, "src/new.go", "// introduced")
    head = _commit(repo, "head")
    _write(repo, "src/uncommitted.hs", "-- not committed")
    git(tmp_path, "clone", "--quiet", "--bare", repo.as_uri(), "bare")
    languages = runner["_helper_languages"]({**BINDING, "base_sha": base, "head_sha": head},
                                            tmp_path / "bare", {"PATH": os.defpath}, monotonic() + 15)
    assert languages == ["typescript", "go"]


def test_installed_provider_clean_stale_and_missing_helper(tmp_path, monkeypatch, runner):
    installed = os.environ.get("DRIFT_ACTION_TEST_PYTHON")
    if not installed:
        pytest.fail("Set DRIFT_ACTION_TEST_PYTHON to the isolated installed candidate")
    repo = tmp_path / "target"
    repo.mkdir()
    monkeypatch.chdir(repo)
    git(repo, "init", "-q")
    _write(repo, "src/app.py", "def ready(count: int):\n    return bool(count)\n")
    api.bootstrap_wiki("src", "wiki")
    base = _commit(repo, "accepted")
    _write(repo, "src/app.py", "def ready(count: str):\n    return bool(count)\n")
    stale = _commit(repo, "stale")
    api.sync_wiki("src", "wiki")
    clean = _commit(repo, "repair")
    _write(repo, "src/added.ts", "export function newFact(): number { return 1; }\n")
    missing_helper = _commit(repo, "requires helper")
    _write(repo, "sitecustomize.py", "raise SystemExit(90)\n")
    _write(repo, "setup.py", "raise SystemExit(91)\n")
    state = _state(repo)
    target = tmp_path / "bare"
    git(tmp_path, "clone", "--quiet", "--bare", repo.as_uri(), str(target))
    cache = tmp_path / "empty-cache"
    cache.mkdir()
    home = tmp_path / "home"
    home.mkdir()
    env = {"PATH": os.defpath, "HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""}
    for head, expected in ((stale, 1), (clean, 0), (missing_helper, 2)):
        binding = {**BINDING, "base_sha": base, "head_sha": head, "policy_sha": base}
        command = [installed, "-I", "-B", "-m", "llm_wiki_cli.services.drift_action", f"--repo={target}",
                   f"--helper-cache-dir={cache}", *(f"--{name.replace('_', '-')}={value}"
                                                    for name, value in binding.items())]
        code, raw = runner["_capture"](command, cwd=tmp_path, env=env,
                                       deadline=monotonic() + 120, limit=16 * 1024 * 1024)
        report, _ = runner["_safe_report"](raw, code, binding)
        assert code == expected, report["limitations"]
        if expected == 2:
            assert any(row["status"] in {"partial", "unavailable"} for row in report["coverage"])
            assert report["decision"] == "incomplete"
        case = tmp_path / str(expected)
        case.mkdir()
        directory, output, summary = _paths(case)
        assert runner["_deliver"](raw, code, binding, runner=directory, output=output,
                                  summary=summary) == (2 if code == 2 else 0)
    assert _state(repo) == state

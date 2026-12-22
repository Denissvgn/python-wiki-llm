"""Exercise the protected drift caller without a live GitHub repository."""

import base64
from importlib import resources
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

import pytest
import yaml

from llm_wiki_cli.services.drift_report import validate_drift_report
from tests.test_change_selection import git


ACTION = Path(__file__).resolve().parents[1] / "integrations/wiki-integrity/drift"
PROVIDER = "Denissvgn/python-wiki-llm"
PIN = "a" * 40
QUEUE = "refs/heads/gh-readonly-queue/main/pr-5-abc"
REPO = "example/app"
TOKEN = "fixture-read-token"
BASIC = base64.b64encode(f"x-access-token:{TOKEN}".encode()).decode()


def test_standalone_read_only_caller():
    template = (ACTION / "caller.yml.in").read_text(encoding="utf-8")
    assert template.count("__PROVIDER_SHA__") == 2
    caller = yaml.safe_load(template.replace("__PROVIDER_SHA__", PIN))
    events = caller[True]  # YAML 1.1 reads the workflow's "on" as true.
    assert set(events) == {"pull_request", "merge_group"}
    assert events["merge_group"] == {"branches": ["main"], "types": ["checks_requested"]}
    assert events["pull_request"]["branches"] == ["main"]
    assert set(events["pull_request"]["types"]) == {
        "opened", "reopened", "synchronize", "edited", "ready_for_review", "converted_to_draft",
    }
    assert caller["concurrency"] == {
        "group": "llm-wiki-drift-${{ github.event_name }}-${{ github.event.pull_request.number || github.ref }}",
        "cancel-in-progress": True,
    }
    job, = caller["jobs"].values()
    assert job["name"] == "LLM Wiki drift" and "if" not in job
    assert job["runs-on"] == "ubuntu-24.04" and job["timeout-minutes"] == 45
    assert caller["permissions"] == job["permissions"] == {"contents": "read"}
    assert job["steps"] == [{
        "uses": f"{PROVIDER}/integrations/wiki-integrity/drift@{PIN}",
        "with": {"provider-sha": PIN, "trusted-base-ref": "refs/heads/main",
                 "src-dir": ".", "wiki-dir": "docs/llm_wiki", "enforcement": "advisory"},
    }]
    action = yaml.safe_load((ACTION / "action.yml").read_text(encoding="utf-8"))
    setup, bind, report, link = action["runs"]["steps"]
    assert setup["uses"] == "actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1"
    assert setup["with"] == {"python-version": "3.13.18"}
    assert bind["working-directory"] == "${{ runner.temp }}"
    assert bind["run"].strip() == (
        '"${{ steps.setup-python.outputs.python-path }}" -I -S -B "${GITHUB_ACTION_PATH}/bind.py"'
    )
    assert bind["env"]["FETCH_TOKEN"] == "${{ github.token }}"
    assert bind["env"]["ACTION_REF"] == "${{ github.action_ref }}"
    assert bind["env"]["ACTION_REPOSITORY"] == "${{ github.action_repository }}"
    for key in action["inputs"]:
        assert bind["env"][key.upper().replace("-", "_")] == "${{ inputs." + key + " }}"
    assert report["uses"] == "actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a"
    assert report["if"] == "${{ !cancelled() && steps.bind.outputs.report-path != '' }}"
    assert report["with"] == {"name": "llm-wiki-drift-report", "path": "${{ steps.bind.outputs.report-path }}",
                              "archive": True, "if-no-files-found": "error", "retention-days": 7}
    assert action["outputs"]["artifact-url"]["value"] == "${{ steps.report.outputs.artifact-url }}"
    assert link["if"] == "${{ !cancelled() && steps.report.outputs.artifact-url != '' }}"
    assert link["env"] == {"DRIFT_ARTIFACT_URL": "${{ steps.report.outputs.artifact-url }}"}
    for document in (action, caller):
        for unsafe in ("secrets.", "checkout@", "cache@", "continue-on-error", "pull_request_target"):
            assert unsafe not in str(document)


def test_packaged_conformance_is_separate_from_live_events():
    cases = resources.files("llm_wiki_cli.schemas").joinpath(
        "conformance", "llm-wiki-drift-v1.cases.json"
    )
    decisions = set()
    rejected = set()
    for case in json.loads(cases.read_text(encoding="utf-8"))["cases"]:
        document = case["document"]
        if not case["valid"]:
            with pytest.raises(ValueError):
                validate_drift_report(document)
            rejected.add(case["name"])
            continue
        validate_drift_report(document)
        decisions.add((document["decision"], document["exit_code"]))
    assert decisions == {("clean", 0), ("drift", 1), ("incomplete", 2)}
    assert {"required-gap-hidden-by-drift", "missing-baseline-marked-clean"} <= rejected


@pytest.fixture
def history(tmp_path):
    repo = tmp_path / "origin"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "uploadpack.allowFilter", "true")

    def commit(policy, *parents):
        config = repo / ".llm-wiki"
        config.mkdir(exist_ok=True)
        (config / "team.json").write_text(policy, encoding="utf-8")
        git(repo, "add", ".")
        args = [arg for parent in parents for arg in ("-p", parent)]
        return git(repo, "commit-tree", git(repo, "write-tree"), *args, "-m", policy)

    common = commit("old-policy")
    tip = commit("accepted", common)
    (repo / "sitecustomize.py").write_text("raise SystemExit(90)", encoding="utf-8")
    (repo / "setup.py").write_text("raise SystemExit(91)", encoding="utf-8")
    head = commit("self-authorized", common)
    merged = commit("integration", tip, head)
    for ref, sha in (("refs/heads/main", tip), ("refs/pull/5/head", head),
                     ("refs/pull/5/merge", merged), (QUEUE, merged)):
        git(repo, "update-ref", ref, sha)
    return repo, common, tip, head, merged, commit


@pytest.fixture
def pr():
    return {
        "action": "synchronize", "number": 5, "repository": {"full_name": REPO},
        "pull_request": {
            "draft": True,
            "base": {"ref": "main", "repo": {"full_name": REPO}, "sha": "1" * 40},
            "head": {"ref": "docs/wiki-sync", "repo": {"full_name": "fork/app"}, "sha": "2" * 40},
        },
    }


@pytest.fixture
def run_event(tmp_path, monkeypatch, capfd):
    runner = runpy.run_path(str(ACTION / "bind.py"))
    original_run = subprocess.run
    scratch = tmp_path / "runner"
    scratch.mkdir()
    output = tmp_path / "output"
    summary = tmp_path / "summary"
    event_path = tmp_path / "event"
    monkeypatch.setattr(sys, "path", sys.path.copy())

    def run(event, *, origin=None, reason="invalid-input", kind=None, shallow=False, live=False, **extra):
        event_path.write_text(json.dumps(event), encoding="utf-8")
        output.write_bytes(b"")
        summary.write_bytes(b"")
        env = {
            "GITHUB_EVENT_PATH": str(event_path), "GITHUB_OUTPUT": str(output), "GITHUB_STEP_SUMMARY": str(summary),
            "RUNNER_TEMP": str(scratch), "GITHUB_REPOSITORY": REPO,
            "GITHUB_SERVER_URL": "https://github.com", "GITHUB_EVENT_NAME": "pull_request",
            "GITHUB_REF": "refs/pull/5/merge", "GITHUB_SHA": "3" * 40,
            "ACTION_REPOSITORY": PROVIDER, "ACTION_REF": PIN, "PROVIDER_SHA": PIN,
            "SRC_DIR": ".", "WIKI_DIR": "docs/llm_wiki", "ENFORCEMENT": "advisory",
            "TRUSTED_BASE_REF": "refs/heads/main", "FETCH_TOKEN": TOKEN,
            "GIT_TRACE_CURL": "1", "GIT_CONFIG_COUNT": "1", "GIT_DIR": "wrong",
            "GIT_CONFIG_KEY_0": "core.hooksPath", "GIT_CONFIG_VALUE_0": "wrong",
            "GITHUB_TOKEN": "unused-writer", **extra,
        }

        def local_git(args, **options):
            if args[0] != "/usr/bin/git":
                assert live, "an invalid event reached the provider"
                return original_run(args, **options)
            assert origin is not None, "invalid event reached Git"
            assert args[0] == "/usr/bin/git" and "core.hooksPath=/dev/null" in args
            assert "http.followRedirects=false" in args
            assert TOKEN not in str(args) and BASIC not in str(args)
            child = options["env"]
            assert not {"GIT_TRACE_CURL", "GIT_DIR", "GITHUB_TOKEN", "FETCH_TOKEN"} & child.keys()
            assert child["GIT_NO_LAZY_FETCH"] == "1"
            assert options["cwd"].parent.parent == scratch
            assert options["stderr"] == subprocess.DEVNULL
            args[0] = shutil.which("git")
            if "fetch" in args:
                # Substitute only the transport. Execute the actual fetch and DAG queries.
                assert child["GIT_CONFIG_VALUE_0"] == f"AUTHORIZATION: basic {BASIC}"
                assert child["GIT_ALLOW_PROTOCOL"] == "https" and not any("--filter" in arg for arg in args)
                assert "--no-recurse-submodules" in args and "--no-tags" in args
                assert args[-2] == "refs/heads/main:refs/drift/policy"
                assert args[-1] in {"refs/pull/5/head:refs/drift/candidate", f"{QUEUE}:refs/drift/candidate"}
                args[args.index(f"https://github.com/{REPO}.git")] = origin.as_uri()
                child["GIT_ALLOW_PROTOCOL"] = "file"
                if shallow:
                    args.insert(args.index("fetch") + 1, "--depth=1")
            else:
                assert not child["GIT_ALLOW_PROTOCOL"] and "GIT_CONFIG_VALUE_0" not in child
            result = original_run(args, **options)
            config = (options["cwd"] / "config").read_text(encoding="utf-8")
            assert "bare = true" in config and BASIC not in config and TOKEN not in config
            return result

        def fake_analyze(directory, request, bindings, deadline):
            assert directory.parent == scratch and (directory / "repository" / "objects").is_dir()
            assert "FETCH_TOKEN" not in os.environ
            assert bindings["policy-sha"] == request.policy_sha
            # A01's binding controls retain their original scope; A03 tests the
            # actual installed runner separately below.
            print("LLM Wiki drift incomplete")
            return 2, {"decision": "incomplete", "reason": "analysis-unavailable",
                       "required-coverage-complete": "false"}, "Decision: incomplete.\n"

        with monkeypatch.context() as context:
            for key, value in env.items():
                context.setenv(key, value)
            context.setitem(runner["main"].__globals__, "_run", local_git)
            if live:
                installed = os.environ.get("DRIFT_ACTION_TEST_PYTHON")
                if not installed:
                    pytest.fail("Set DRIFT_ACTION_TEST_PYTHON to the isolated installed candidate")
                context.setitem(runner["main"].__globals__, "_install", lambda *_: Path(installed))
            else:
                context.setitem(runner["main"].__globals__, "_analyze", fake_analyze)
            assert runner["main"]() == 2
        if not live:
            assert not list(scratch.iterdir())
        logs = capfd.readouterr()
        assert not logs.err and "drift" in logs.out.lower()
        assert TOKEN not in logs.out and BASIC not in logs.out
        lines = output.read_text(encoding="utf-8").splitlines()
        assert lines.pop(0) == "decision=incomplete"
        values = dict(line.split("=", 1) for line in lines)
        assert values.pop("reason") == reason
        assert values.pop("event-kind", None) == kind
        assert values.pop("required-coverage-complete") == "false"
        if not live:
            assert not values.pop("report-path", "")
        return values

    return run


def test_fork_draft_rebase_and_moving_policy(history, pr, run_event):
    repo, common, tip, head, merged, commit = history
    pull = pr["pull_request"]
    pull["base"]["sha"], pull["head"]["sha"] = tip, head
    result = run_event(pr, origin=repo, reason="analysis-unavailable", kind="fork-draft", GITHUB_SHA=merged)
    assert result == {
        "base-sha": common, "head-sha": head, "policy-sha": tip,
        "head-tree": git(repo, "rev-parse", f"{head}^{{tree}}"),
        "policy-tree": git(repo, "rev-parse", f"{tip}^{{tree}}"),
    }
    assert git(repo, "show", result["policy-tree"] + ":.llm-wiki/team.json") == "accepted"
    rebased = commit("rebased", tip)
    git(repo, "update-ref", "refs/pull/5/head", rebased)
    assert not run_event(pr, origin=repo, reason="revision-moved", kind="fork-draft")
    pr["action"], pull["draft"], pull["head"]["sha"] = "ready_for_review", False, rebased
    revised = run_event(pr, origin=repo, reason="analysis-unavailable", kind="fork")
    assert (revised["base-sha"], revised["head-sha"]) == (tip, rebased)
    git(repo, "update-ref", "refs/heads/main", commit("new-policy", tip))
    assert not run_event(pr, origin=repo, reason="revision-moved", kind="fork")


def test_queue_binds_integration_commit_and_requires_current_base(history, run_event):
    repo, _, tip, head, merged, _ = history
    group = {"base_ref": "refs/heads/main", "base_sha": tip, "head_ref": QUEUE, "head_sha": merged}
    event = {"action": "checks_requested", "repository": {"full_name": REPO}, "merge_group": group}
    context = {"GITHUB_EVENT_NAME": "merge_group", "GITHUB_REF": QUEUE}
    result = run_event(event, origin=repo, reason="analysis-unavailable", kind="merge-group",
                       GITHUB_SHA=merged, **context)
    assert result["base-sha"] == result["policy-sha"] == tip
    assert result["head-sha"] == merged and result["head-tree"] == git(repo, "rev-parse", f"{merged}^{{tree}}")
    assert not run_event(event, GITHUB_SHA=head, **context)
    git(repo, "update-ref", QUEUE, head)
    group["head_sha"] = head
    assert not run_event(event, origin=repo, reason="invalid-integration", kind="merge-group",
                         GITHUB_SHA=head, **context)


def test_missing_unrelated_and_ambiguous_history(history, pr, run_event):
    repo, _, tip, head, merged, commit = history
    pull = pr["pull_request"]
    pull["base"]["sha"], pull["head"]["sha"] = tip, head
    pull["head"]["repo"]["full_name"] = REPO
    assert not run_event(pr, origin=repo, reason="shallow-history", kind="pr-draft", shallow=True)
    git(repo, "update-ref", "-d", "refs/pull/5/head")
    assert not run_event(pr, origin=repo, reason="history-unavailable", kind="pr-draft")
    unrelated = commit("unrelated")
    git(repo, "update-ref", "refs/pull/5/head", unrelated)
    pull["head"]["sha"] = unrelated
    assert not run_event(pr, origin=repo, reason="history-unavailable", kind="pr-draft")
    other = commit("other", head, tip)
    git(repo, "update-ref", "refs/pull/5/head", other)
    git(repo, "update-ref", "refs/heads/main", merged)
    pull["base"]["sha"], pull["head"]["sha"] = merged, other
    assert set(git(repo, "merge-base", "--all", merged, other).splitlines()) == {head, tip}
    assert not run_event(pr, origin=repo, reason="ambiguous-history", kind="pr-draft")


@pytest.mark.parametrize("changes", [
    {"ACTION_REF": "main", "reason": "untrusted-provider"},
    {"ACTION_REPOSITORY": "fork/app", "reason": "untrusted-provider"},
    {"PROVIDER_SHA": "b" * 40, "reason": "untrusted-provider"},
    {"GITHUB_EVENT_NAME": "pull_request_target"}, {"GITHUB_REF": "refs/pull/6/merge"},
    {"TRUSTED_BASE_REF": "refs/heads/docs/wiki-sync"}, {"GITHUB_SERVER_URL": "https://example.org"},
    {"GITHUB_REPOSITORY": "https://example.org"}, {"SRC_DIR": "../escape"},
    {"WIKI_DIR": ".git/config"}, {"WIKI_DIR": "."}, {"ENFORCEMENT": "required"},
])
def test_untrusted_or_unavailable_caller_is_incomplete(pr, run_event, changes):
    assert not run_event(pr, **changes)


@pytest.mark.parametrize("sha", ["", "0" * 40, "a" * 39, "a" * 40 + "\n", "main", "HEAD~1", None])
def test_invalid_head_is_never_replaced_by_synthetic_merge(pr, run_event, sha):
    pr["pull_request"]["head"]["sha"] = sha
    assert not run_event(pr)

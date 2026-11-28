"""Regression coverage for the non-authoritative execution experiment."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys

import pytest
import yaml

from release import test_impact_hosted as hosted
from release import test_impact_shadow as impact
from tests.test_pr_ci import commit, git


ROOT = Path(__file__).resolve().parents[1]


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


@pytest.fixture
def recorded_change(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q")
    source = "src/llm_wiki_cli/sample.py"
    touched = "tests/test_touched.py"
    untouched = "tests/test_untouched.py"
    subprocess_test = "tests/test_subprocess.py"
    write(root, "pyproject.toml", '[tool.pytest.ini_options]\npythonpath = ["src"]\n')
    write(root, "src/llm_wiki_cli/__init__.py", "")
    write(root, source, "def answer():\n    return 1\n\ndef other():\n    return 2\n")
    write(
        root,
        touched,
        "from llm_wiki_cli.sample import answer\ndef test_value(): assert answer() == 1\n",
    )
    write(
        root,
        untouched,
        "from llm_wiki_cli.sample import other\ndef test_value(): assert other() == 2\n",
    )
    write(
        root,
        subprocess_test,
        "from llm_wiki_cli.sample import other\nimport subprocess, sys\n"
        "def test_value():\n    subprocess.run([sys.executable, '-c', 'pass'], check=True)\n"
        "    assert other() == 2\n",
    )
    base = commit(root, "recorded source")
    test_files = sorted((touched, untouched, subprocess_test))
    evidence = impact.record(root, tmp_path / "map", "dev,tokens", test_files, 2, 30)
    write(root, source, "def answer():\n    return 99\n\ndef other():\n    return 2\n")
    candidate = commit(root, "seed changed value")
    plan = {
        "mode": "pull-request",
        "base_sha": base,
        "candidate_sha": candidate,
        "candidate_tree": git(root, "rev-parse", "HEAD^{tree}"),
        "changes": [{"path": source, "old": source, "status": "M"}],
        "test_ownership": {
            "import_chains": {path: [source, path] for path in test_files}
        },
        "lanes": {"ubuntu": {"selectors": test_files, "profile": "dev,tokens"}},
    }
    return root, evidence, plan, touched, untouched, subprocess_test


def test_recorded_execution_distinguishes_called_function_and_opaque_child(
    recorded_change, tmp_path
):
    root, evidence, plan, touched, untouched, subprocess_test = recorded_change
    source = plan["changes"][0]["path"]
    assert evidence["symbols"][f"{source}:answer"] == format(
        1 << evidence["test_files"].index(touched), "x"
    )
    assert (
        evidence["records"][evidence["test_files"].index(subprocess_test)]["status"]
        == "subprocess"
    )
    # The fixture is portable. The real lane contract is enforced separately.
    evidence["runtime"].update(platform="linux", python="3.13.18")
    report = impact.shadow(root, plan, evidence)
    assert report["would_defer"] == [untouched]
    assert report["would_run"] == sorted((touched, subprocess_test))
    assert (
        sorted(report["would_run"] + report["would_defer"])
        == plan["lanes"]["ubuntu"]["selectors"]
    )
    assert impact.shadow(root, plan, evidence, full_closure=True)["would_defer"] == []
    assert (
        impact.shadow(
            root, plan, evidence, now=evidence["recorded_at"] + impact.MAX_AGE + 1
        )["reason"]
        == "map-age-invalid"
    )

    junit = tmp_path / "seeded.xml"
    observed = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            *plan["lanes"]["ubuntu"]["selectors"],
            "-q",
            "-p",
            "no:cacheprovider",
            "--junitxml",
            str(junit),
        ],
        cwd=root,
        capture_output=True,
        text=True,
    )
    assert observed.returncode == 1, observed.stdout + observed.stderr
    measurements = impact.metrics(report, junit.read_bytes())
    assert measurements["observed_failures"] == 1
    assert measurements["missed_failures"] == []
    assert measurements["measured_ci_savings_seconds"] == 0


def test_missing_and_missed_failures_keep_distinct_counts():
    report = {
        "conservative": ["tests/test_a.py", "tests/test_b.py"],
        "would_defer": ["tests/test_b.py"],
    }
    raw = (
        b'<testsuite><testcase classname="tests.test_a" name="test_a" time="4"/>'
        b'<testcase classname="tests.test_b" name="test_b" time="6"><failure/></testcase>'
        b"</testsuite>"
    )
    result = impact.metrics(
        report,
        raw,
        {
            "workers": 1,
            "ubuntu_test_wall_seconds": 20,
            "ubuntu_finish_seconds": 25,
            "other_finish_seconds": 21,
        },
    )
    assert result["missed_failures"] == [{"file": "tests/test_b.py", "case": "test_b"}]
    assert result["modeled_test_case_savings_percent"] == 60
    assert result["modeled_ubuntu_wall_savings_seconds"] == 12
    assert result["modeled_ci_critical_path_savings_seconds"] == 4
    assert impact.metrics(report, None)["observed_failures"] is None


def test_signature_and_import_time_edits_use_module_level_evidence(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q")
    name = "src/llm_wiki_cli/sample.py"
    write(root, name, "def f():\n    return 1\n")
    base = commit(root, "baseline")
    write(root, name, "def f(value=2):\n    return value\n")
    candidate = commit(root, "signature")
    plan = {
        "base_sha": base,
        "candidate_tree": git(root, "rev-parse", candidate + "^{tree}"),
        "changes": [{"old": name, "path": name, "status": "M"}],
    }
    assert impact.changed_symbols(root, plan) == ({name + ":*"}, "")
    plan["changes"].append(
        {"old": "pyproject.toml", "path": "pyproject.toml", "status": "M"}
    )
    assert impact.changed_symbols(root, plan)[1] == "non-body-execution-input-changed"


def test_shadow_workflow_uses_default_branch_and_read_only_credentials():
    raw = (ROOT / ".github/workflows/test-impact-shadow.yml").read_text()
    workflow = yaml.safe_load(raw)
    assert workflow["on"]["workflow_run"] == {
        "workflows": ["CI"],
        "types": ["completed"],
    }
    assert all(permission == "read" for permission in workflow["permissions"].values())
    checkout = workflow["jobs"]["shadow"]["steps"][0]["with"]
    assert checkout == {
        "ref": "${{ github.sha }}",
        "fetch-depth": 0,
        "persist-credentials": False,
    }
    ci = (ROOT / ".github/workflows/ci.yml").read_text()
    assert "test_impact_hosted.py" not in ci


def test_job_timing_excludes_downstream_aggregate():
    timing = hosted.job_timing(
        [
            {
                "name": "Selected tests (ubuntu)",
                "started_at": "2026-11-28T01:00:01Z",
                "completed_at": "2026-11-28T01:01:31Z",
                "conclusion": "success",
                "steps": [
                    {
                        "name": "Run and account for every selected case",
                        "started_at": "2026-11-28T01:00:11Z",
                        "completed_at": "2026-11-28T01:01:21Z",
                    }
                ],
            },
            {
                "name": "CI complete",
                "started_at": "2026-11-28T01:01:31Z",
                "completed_at": "2026-11-28T01:01:45Z",
                "conclusion": "success",
            },
        ],
        {"lanes": {"ubuntu": {"selectors": ["tests/test_a.py"]}}},
    )
    assert timing == {
        "workers": 1,
        "ubuntu_test_wall_seconds": 70.0,
        "ubuntu_finish_seconds": 90.0,
        "other_finish_seconds": 0,
    }


def test_hosted_artifact_checks_run_binding_and_digest(monkeypatch):
    import io
    import zipfile

    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        archive.writestr("plan.json", b"{}")
    raw = out.getvalue()
    run = {
        "id": 7,
        "head_sha": "a" * 40,
        "repository": {"id": 31},
        "head_repository": {"id": 2},
    }
    artifact = {
        "name": "pr-ci-plan-2",
        "expired": False,
        "id": 90,
        "size_in_bytes": len(raw),
        "digest": "sha256:" + impact.ci.digest(raw),
        "workflow_run": {
            "id": 7,
            "head_sha": "a" * 40,
            "repository_id": 31,
            "head_repository_id": 2,
        },
    }

    class Client:
        def archive(self, artifact_id):
            assert artifact_id == 90
            return raw

    client = Client()
    monkeypatch.setattr(impact.ci, "api_list", lambda *_: [artifact])
    assert hosted.artifact_member(client, run, "pr-ci-plan-2", "plan.json", 2) == b"{}"
    artifact["digest"] = "sha256:" + "0" * 64
    with pytest.raises(impact.ci.SelectionError, match="bytes differ"):
        hosted.artifact_member(client, run, "pr-ci-plan-2", "plan.json", 2)
    artifact["workflow_run"]["head_repository_id"] = 999
    with pytest.raises(impact.ci.SelectionError, match="run identity"):
        hosted.artifact_member(client, run, "pr-ci-plan-2", "plan.json", 2)


def test_junit_refuses_doctype_encoded_in_another_character_set():
    raw = '<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE testsuite><testsuite/>'
    with pytest.raises(ValueError):
        impact.junit_observations(raw.encode("utf-16"), set())


@pytest.mark.parametrize("control", [False, True])
def test_opaque_worker_stops_before_launch_and_controls_finish(tmp_path, control):
    root = tmp_path / "repo"
    root.mkdir()
    test = "tests/test_launch.py"
    write(
        root,
        test,
        "import subprocess, sys\n"
        "def test_launch():\n"
        "    subprocess.run([sys.executable, '-c', "
        "\"from pathlib import Path; Path('child-ran').touch()\"], check=True)\n",
    )
    raw = tmp_path / "report.json"
    command = [
        sys.executable,
        "-I",
        str(ROOT / "release/test_impact_shadow.py"),
        "worker",
        str(root),
        test,
        str(raw),
    ]
    if control:
        command.append("--control")
    run = subprocess.run(command, cwd=root, capture_output=True, timeout=30)
    assert run.returncode == (0 if control else impact.OPAQUE_STOP)
    entry = impact.ci.read_json(raw)
    assert (
        entry["status"] == "subprocess"
        and not entry["files"]
        and not entry["documents"]
    )
    assert entry["early_stopped"] is (not control)
    assert (entry["seconds"] is None) is (not control)
    assert (root / "child-ran").exists() is control
    first = entry["diagnostics"]["first_process"]
    assert first["phase"] == "call" and first["family"] == "python"
    assert set(first) == {"phase", "family", "event", "seconds"}
    assert "child-ran" not in raw.read_text()


def test_recorder_explains_incomplete_module(tmp_path):
    test = write(
        tmp_path,
        "test_gated.py",
        "import pytest\ndef test_gated(): pytest.skip('optional')\n",
    )
    output = tmp_path / "receipt.json"
    run = subprocess.run(
        [
            sys.executable,
            "-I",
            str(ROOT / "release/test_impact_shadow.py"),
            "worker",
            str(tmp_path),
            test.name,
            str(output),
            "--control",
        ],
        cwd=tmp_path,
        capture_output=True,
        timeout=30,
    )
    assert run.returncode == 0
    row = impact.ci.read_json(output)
    assert row["status"] == "incomplete"
    assert row["diagnostics"]["phase_outcomes"]["setup.passed"] == 1
    assert row["diagnostics"]["phase_outcomes"]["call.skipped"] == 1
    assert row["diagnostics"]["product_files"] == 0

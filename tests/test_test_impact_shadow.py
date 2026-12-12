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


def test_process_family_reads_the_command_when_no_executable_is_reported():
    def family(*args):
        return impact.process_family("subprocess.Popen", (*args, None, None))

    assert family("python3.13", ["ignored"]) == "python"
    assert family(None, ["python.exe", "-c", ""]) == "python"
    assert family(None, ["git", "status"]) == "git"
    assert family(None, "python -c pass") == "python"
    assert (
        family(None, r'"C:\Program Files\Python313\python.exe" -I -c pass') == "python"
    )
    assert (
        family(None, r"C:\hostedtoolcache\Python\3.13.17\x64\python.exe -c pass")
        == "python"
    )
    assert family(None, "C:/Git/cmd/git.exe status") == "git"
    assert family(None, "") == "unknown"
    assert family(None, []) == "unknown"
    assert family(None, [None]) == "unknown"
    assert family(None, None) == "unknown"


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


def test_verified_project_fixture_is_scoped_and_preserves_repository(
    tmp_path, monkeypatch
):
    import ast
    import os

    root = tmp_path / "source"
    root.mkdir()
    git(root, "init", "-q")
    text = (ROOT / "tests/conftest.py").read_text()
    function = next(
        item
        for item in ast.parse(text).body
        if isinstance(item, ast.FunctionDef) and item.name == "tmp_project"
    )
    fixture = "".join(
        text.splitlines(keepends=True)[
            function.decorator_list[0].lineno - 1 : function.end_lineno
        ]
    )
    assert impact.ci.digest(fixture.encode()) == impact.TMP_PROJECT_SHA256
    write(
        root,
        "tests/conftest.py",
        "import pytest, os, subprocess, textwrap\n_GIT_AVAILABLE=True\n" + fixture,
    )
    write(root, "pyproject.toml", '[tool.pytest.ini_options]\npythonpath=["src"]\n')
    write(root, "src/llm_wiki_cli/__init__.py", "")
    module = "src/llm_wiki_cli/sample.py"
    write(root, module, "def value(): return 3\n")
    checks = (
        "from llm_wiki_cli.sample import value\nimport subprocess\n"
        "def test_fixture(tmp_project):\n"
        "    assert value() == 3\n"
        "    assert (tmp_project / '.git/hooks').is_dir()\n"
        "    config=(tmp_project / '.git/config').read_text()\n"
        "    assert 'email = test@test.com' in config and 'name = Test' in config\n"
    )
    good = "tests/test_fixture.py"
    mixed = "tests/test_extra_git.py"
    write(root, good, checks)
    write(root, mixed, checks + "    subprocess.run(['git', 'status'], check=True)\n")
    commit(root, "project fixture")
    # Isolate host Git settings; an explicit template override must fall back.
    for name in tuple(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("HOME", str(tmp_path))
    evidence = impact.record(
        root, tmp_path / "normal-map", "dev,tokens", [good, mixed], 1, 40
    )
    rows = dict(zip(evidence["test_files"], evidence["records"], strict=True))
    if (
        sys.platform == "linux"
        and impact._git_defaults(root)
        and impact._stock_git_templates(Path("/usr/share/git-core/templates"))
        is not None
    ):
        assert rows[good]["status"] == "complete", rows[good]["diagnostics"]
        assert rows[good]["diagnostics"]["verified_fixture_git"] == {
            "init": 1,
            "email": 1,
            "name": 1,
        }
        assert len(rows[good]["diagnostics"]["git_sha256"]) == 64
        assert evidence["symbols"][module + ":value"] == format(
            1 << evidence["test_files"].index(good), "x"
        )
        assert rows[mixed]["diagnostics"]["first_process"]["phase"] == "call"
    else:
        assert rows[good]["status"] == "subprocess"
    assert rows[mixed]["status"] == "subprocess"
    monkeypatch.setenv("GIT_TEMPLATE_DIR", str(root))
    fallback = impact.record(
        root, tmp_path / "override-map", "dev,tokens", [good], 1, 40
    )["records"][0]
    assert fallback["status"] == "subprocess"
    assert fallback["diagnostics"]["verified_fixture_git"] == {}


def test_fixture_git_admission_is_exact_and_one_shot(tmp_path):
    gate = impact.FixtureGit(tmp_path, "")
    expected = (
        "/usr/bin/git",
        ["/usr/bin/git", "init"],
        str(tmp_path),
        {"LC_ALL": "C"},
    )
    gate.pending.event = expected
    assert not gate.accepts("os.posix_spawn", expected)
    assert not gate.accepts("subprocess.Popen", (*expected[:3], {}))
    assert not gate.accepts(
        "subprocess.Popen", (expected[0], ["git", "other"], *expected[2:])
    )
    assert gate.accepts("subprocess.Popen", expected)
    assert not gate.accepts("subprocess.Popen", expected)


def test_stock_templates_verify_bytes_on_writable_host(tmp_path, monkeypatch):
    import hashlib
    import os

    if not hasattr(os, "O_NOFOLLOW"):
        assert impact._stock_git_templates(tmp_path) is None
        return
    source = tmp_path / "templates"
    source.mkdir()
    description = source / "description"
    description.write_bytes(b"fixture description")
    description.chmod(0o777)
    digest = hashlib.sha256(
        b"description\0" + hashlib.sha256(description.read_bytes()).digest()
    )
    monkeypatch.setattr(impact, "STOCK_GIT_TEMPLATES", {digest.hexdigest()})
    snapshot = impact._stock_git_templates(source)
    assert snapshot is not None
    assert snapshot["description"] == (description.read_bytes(), 0o755)
    description.write_bytes(b"modified template")
    assert impact._stock_git_templates(source) is None
    description.write_bytes(snapshot["description"][0])
    (source / "hooks").mkdir()
    (source / "hooks/pre-commit").write_text("unexpected hook")
    assert impact._stock_git_templates(source) is None


def test_discovery_worker_qualifies_only_reviewed_calls(tmp_path, monkeypatch):
    import os
    import shutil
    import time

    root = tmp_path / "source"
    for package in ("llm_wiki_cli", "llm_wiki_engine"):
        shutil.copytree(
            ROOT / "src" / package,
            root / "src" / package,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    write(root, "pyproject.toml", '[tool.pytest.ini_options]\npythonpath=["src"]\n')
    source = """from types import SimpleNamespace
import subprocess
from llm_wiki_engine.knowledge_envelope import _run_git_result
from llm_wiki_cli.services.context_session import _git_identity
from llm_wiki_cli.services.extraction_service import _git_changed_files
from llm_wiki_cli.services.documentation_run.refresh import source_identity

def test_probes(tmp_path):
    assert _run_git_result(tmp_path, 'rev-parse', '--is-inside-work-tree').returncode == 128
    assert _git_changed_files(str(tmp_path)) is None
    assert _git_identity(tmp_path) == {'state': 'no-git'}
    assert source_identity(tmp_path, SimpleNamespace(tree_hash='tree'))['revision'] == 'content:tree'
"""
    for key in tuple(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    monkeypatch.setenv("LC_ALL", "C")
    scratch = tmp_path / "test-impact-worker"
    scratch.mkdir(mode=0o700)
    # On a separate mount Git reports the filesystem boundary instead of the
    # reviewed negative result, so the recorder keeps those probes opaque.
    one_filesystem = len({p.stat().st_dev for p in (scratch, *scratch.parents)}) == 1
    monkeypatch.setenv("TMPDIR", str(scratch))
    for name, extra in (
        ("verified", ""),
        ("past_budget", ""),
        ("notice_error", ""),
        ("control", ""),
        (
            "later",
            "    subprocess.run(['git','rev-parse','--is-inside-work-tree'], cwd=tmp_path)\n",
        ),
    ):
        test = write(root, f"test_{name}.py", source + extra)
        output = tmp_path / (name + ".json")
        if name == "notice_error":
            output.with_suffix(".admission").mkdir()
        run = subprocess.run(
            [
                sys.executable,
                "-I",
                impact.__file__,
                "worker",
                str(root),
                test.name,
                str(output),
                "--git-defaults",
                "default",
                "--worker-start",
                str(
                    time.monotonic() - (60 if name in {"past_budget", "control"} else 0)
                ),
                *(["--control"] if name == "control" else []),
            ],
            cwd=root,
            capture_output=True,
            timeout=40,
        )
        if (
            name in {"past_budget", "notice_error"}
            and sys.platform == "linux"
            and shutil.which("git") == "/usr/bin/git"
            and not impact._custom_git_environment()
        ):
            assert not output.exists()
            if name == "notice_error":
                assert run.returncode == 1
                continue
            assert run.returncode == impact.BUDGET_STOP
            assert float(output.with_suffix(".admission").read_text()) >= 60
            continue
        assert run.returncode in (0, impact.OPAQUE_STOP), run.stderr
        row = impact.ci.read_json(output)
        d = row["diagnostics"]
        if (
            sys.platform == "linux"
            and shutil.which("git") == "/usr/bin/git"
            and not impact._custom_git_environment()
            and one_filesystem
        ):
            assert d["verified_git_discovery"] == dict.fromkeys(
                impact.DISCOVERY_CALLERS, 1
            ), d
            assert d["git_discovery_started"] == 4
            assert row["status"] == ("complete" if name != "later" else "subprocess")
            assert bool(row["files"]) == (name != "later")
        else:
            assert row["status"] == "subprocess"


def test_negative_probe_rejects_ambiguous_discovery_and_results(tmp_path):
    target = tmp_path / "tmp" / "nested"
    target.mkdir(parents=True)
    source = tmp_path / "source"
    assert impact._private_nonrepository(target, tmp_path, source)
    assert not impact._private_nonrepository(target, tmp_path, target.parent)
    assert not impact._private_nonrepository(target, tmp_path / "other", source)
    assert not impact._private_nonrepository(target / "missing", tmp_path, source)
    for marker in (".git", "HEAD"):
        path = target.parent / marker
        path.write_text("external repository")
        assert not impact._private_nonrepository(target, tmp_path, source)
        path.unlink()
    result = subprocess.CompletedProcess(
        ["git"],
        128,
        "",
        "fatal: not a git repository (or any of the parent directories): .git\n",
    )
    assert impact.GitDiscovery.negative(result)
    result.stderr += "another diagnostic"
    assert not impact.GitDiscovery.negative(result)
    result.returncode = 0
    assert not impact.GitDiscovery.negative(result)


def test_recording_demand_requires_a_deferrable_file_and_a_missing_map(
    recorded_change, monkeypatch
):
    from datetime import datetime, timezone

    root, evidence, plan, _, untouched, _ = recorded_change
    run = {
        "created_at": datetime.fromtimestamp(
            evidence["recorded_at"], timezone.utc
        ).isoformat(),
        "repository": {"id": 1},
    }
    lookups = []

    def lookup(*args):
        lookups.append(args)
        return None

    monkeypatch.setattr(hosted, "find_map", lookup)

    def check(p, full=False):
        return hosted.compare_or_request(None, root, run, p, full)

    assert "recording_request" not in check(plan, True)
    only_owners = {
        **plan,
        "test_ownership": {
            **plan["test_ownership"],
            "changed_tests": plan["lanes"]["ubuntu"]["selectors"],
        },
    }
    assert check(only_owners)["reason"] == "no-deferrable-tests"
    assert not lookups
    report = check(plan)
    assert report["recording_request"] == {
        "base": plan["base_sha"],
        "profile": "dev,tokens",
    }
    assert report["would_defer"] == [] and report["qualification"] is False
    assert len(lookups) == 1
    evidence["runtime"].update(platform="linux", python="3.13.18")
    monkeypatch.setattr(hosted, "find_map", lambda *_: evidence)
    assert check(plan)["would_defer"] == [untouched]
    assert "recording_request" not in check(plan)


def test_map_reuse_separates_prior_and_late_authenticated_uploads(
    recorded_change, monkeypatch
):
    import shutil
    from datetime import datetime, timezone

    root, evidence, plan, *_ = recorded_change
    shutil.copy(
        ROOT / "release/test_impact_shadow.py",
        write(root, "release/test_impact_shadow.py", ""),
    )
    producer = commit(root, "deploy trusted recorder")
    base = plan["base_sha"]
    at = evidence["recorded_at"]

    def iso(t):
        return datetime.fromtimestamp(t, timezone.utc).isoformat()

    evidence["runtime"].update(platform="linux", machine="x86_64", python="3.13.18")
    monkeypatch.setattr(hosted.platform, "python_version", lambda: "3.13.18")
    run = {
        "id": 1,
        "run_attempt": 1,
        "head_branch": "main",
        "head_sha": producer,
        "repository": {"id": 2},
        "head_repository": {"id": 2},
        "path": hosted.SHADOW_WORKFLOW,
        "event": "workflow_run",
        "status": "completed",
        "conclusion": "success",
        "created_at": iso(at - 1),
        "updated_at": iso(at + 2),
    }
    monkeypatch.setattr(
        hosted.ci,
        "api_list",
        lambda client, path, key: [run] if "test-impact-shadow.yml" in path else [],
    )
    monkeypatch.setattr(
        hosted, "artifact_member", lambda *args: impact.ci.canonical(evidence)
    )

    def lookup(cutoff, reuse=False):
        return hosted.find_map(None, root, 2, base, "dev,tokens", cutoff, reuse=reuse)

    assert lookup(at + 1) is None
    assert lookup(at + 3) == evidence
    run.update(status="in_progress", conclusion=None)
    assert lookup(at + 1) is None and lookup(at + 1, True) == evidence
    run["head_branch"] = "feature"
    assert lookup(at + 1, True) is None


def test_discovery_wait_exempts_controls_and_unarmed_files(tmp_path, monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(impact.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(impact.sys, "platform", "linux")
    marker = tmp_path / "first"

    class Process:
        args = ["worker"]

        def wait(self, timeout):
            if timeout + clock[0] < 31:
                clock[0] += timeout
                raise subprocess.TimeoutExpired(self.args, timeout)
            clock[0] = 31
            return 0

    assert impact.wait_for_file(Process(), marker, 0, 60, False) == 0
    marker.touch()
    clock[0] = 0
    assert impact.wait_for_file(Process(), marker, 0, 60, False) == impact.BUDGET_STOP
    assert clock[0] == 30
    clock[0] = 0
    assert impact.wait_for_file(Process(), marker, 0, 60, True) == 0

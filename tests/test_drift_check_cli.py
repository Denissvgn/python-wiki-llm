"""Local drift checks are immutable and dispatch separately from writing sync."""

import json
from types import SimpleNamespace

import pytest

from llm_wiki_cli import api, cli
from llm_wiki_cli.commands import sync_cmd
from llm_wiki_cli.services import helper_cache, sync_runtime
from llm_wiki_cli.services.drift_report import validate_drift_report
from llm_wiki_engine.sync_manifest import MANIFEST_FILENAME
from tests.test_change_selection import git
from tests.test_drift_snapshots import _protect, _state
from tests.test_exact_change_ranges import _commit, _write


@pytest.fixture
def repository(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q")
    _write(tmp_path, "src/app.py", "def ready():\n    return True\n")
    return tmp_path


def _call(monkeypatch, capsys, *args):
    monkeypatch.setattr("sys.argv", ["llm-wiki", "sync", *args])
    with pytest.raises(SystemExit) as result:
        cli.main()
    return result.value.code, capsys.readouterr()


@pytest.mark.parametrize("options", [
    ("--check", "--force"), ("--check", "--dry-run"),
    ("--check", "--prune-storage"), ("--check", "--helper-preparation", "auto"),
    ("--check", "--verify"), ("--check", "--rebuild-knowledge"),
    ("--check", "--retire-missing-source", "src/app.py"),
    ("--check", "--openapi-file", "openapi.json"),
    ("--check", "--openapi-file", ""),
    ("--check", "--initialize-surfaces", "flows"),
    ("--diff", "HEAD~..HEAD"), ("--diff", "HEAD~..HEAD", "--verify"),
    ("--format", "json"),
])
def test_invalid_options_stop_before_legacy_sync(repository, monkeypatch, capsys, options):
    def forbidden(*args, **kwargs):
        pytest.fail("Legacy writer invoked for read-only check options")

    monkeypatch.setattr(sync_runtime, "run_request", forbidden)
    state = _state(repository)
    code, delivery = _call(monkeypatch, capsys, *options)
    assert code == 2
    assert delivery.err and not delivery.out
    assert _state(repository) == state


def test_check_parser_and_direct_namespace_do_not_write(repository, monkeypatch, capsys):
    monkeypatch.setattr(sync_runtime, "run_request", lambda *_: pytest.fail("writer invoked"))
    args = SimpleNamespace(check=True, force=True)
    with pytest.raises(SystemExit) as result:
        sync_cmd.run(args)
    assert result.value.code == 2
    assert "--force" in capsys.readouterr().err


def test_source_only_preview_of_committed_files(repository, monkeypatch, capsys):
    base = _commit(repository, "base")
    _write(repository, "src/added.py", "def added():\n    return 'new'\n")
    head = _commit(repository, "added module")
    _write(repository, "src/uncommitted.py", "def dirty():\n    return False\n")
    state = _state(repository)
    args = ("--diff", f"{base}..{head}", "--src-dir", "src", "--wiki-dir", "wiki", "--format", "json")
    code, delivery = _call(monkeypatch, capsys, "--check", *args)
    assert code == 2
    document = json.loads(delivery.out)
    validate_drift_report(document)
    assert document["comparison"]["mode"] == "source-only", document["limitations"]
    assert document["comparison"]["baseline"] == "missing"
    assert document["comparison"]["base_sha"] == base
    assert document["comparison"]["head_sha"] == head
    assert any(row["source"] == "added.py" for row in document["findings"])
    assert "uncommitted.py" not in delivery.out
    assert "bootstrap" in delivery.out.lower()
    assert _state(repository) == state
    code, preview = _call(monkeypatch, capsys, "--dry-run", *args)
    assert code == 2
    assert json.loads(preview.out)["comparison"]["mode"] == "source-only"
    assert _state(repository) == state


def test_whole_snapshot_detects_stale_page_and_is_cwd_independent(repository, monkeypatch, capsys):
    api.bootstrap_wiki("src", "wiki")
    _commit(repository, "initialized wiki")
    _write(repository, "src/app.py", "def ready(count: int):\n    return bool(count)\n")
    head = _commit(repository, "stale page")
    args = ("--check", "--src-dir", "src", "--wiki-dir", "wiki", "--format", "json")
    state = _state(repository)
    code, result = _call(monkeypatch, capsys, *args)
    document = json.loads(result.out)
    validate_drift_report(document)
    assert code == 1, document["limitations"]
    assert document["comparison"]["mode"] == "snapshot"
    assert document["comparison"]["base_sha"] is None
    assert document["comparison"]["head_sha"] == head
    assert any(f["kind"] == "structural" for f in document["findings"])
    monkeypatch.chdir(repository / "src")
    repeated_code, repeated = _call(monkeypatch, capsys, *args)
    assert repeated_code == code and repeated.out == result.out
    assert _state(repository) == state


def test_clean_snapshot_uses_no_plugins_or_preparation_and_workers_do_not_change_decision(
    repository, monkeypatch, capsys, tmp_path_factory,
):
    api.bootstrap_wiki("src", "wiki")
    head = _commit(repository, "current wiki")
    _write(repository, "src/ignored.py", "raise RuntimeError('uncommitted source')\n")
    _protect(monkeypatch)
    cache = tmp_path_factory.mktemp("trusted-cache") / "absent"
    monkeypatch.setattr(helper_cache, "user_helper_cache_root", lambda: cache / "helpers")
    monkeypatch.setenv("LLM_WIKI_CACHE_DIR", str(repository / ".git/cache"))
    args = ("--check", "--src-dir", "src", "--wiki-dir", "wiki", "--format", "json",
            "--helper-preparation", "never")
    state = _state(repository)
    code, delivery = _call(monkeypatch, capsys, *args)
    assert code == 0, delivery.out
    document = json.loads(delivery.out)
    validate_drift_report(document)
    assert document["comparison"]["head_sha"] == head
    assert document["writer"]["disposition"] == "not-evaluated"
    for jobs in ("2", "auto"):
        code, repeat = _call(monkeypatch, capsys, *args, "--jobs", jobs)
        assert code == 0 and repeat.out == delivery.out
    assert not cache.exists()
    assert _state(repository) == state


def test_present_invalid_manifest_is_not_source_only(repository, monkeypatch, capsys):
    api.bootstrap_wiki("src", "wiki")
    _write(repository, f"wiki/{MANIFEST_FILENAME}", "{invalid")
    _commit(repository, "invalid manifest")
    code, delivery = _call(monkeypatch, capsys, "--check", "--src-dir", "src", "--wiki-dir", "wiki", "--format", "json")
    assert code == 2
    document = json.loads(delivery.out)
    validate_drift_report(document)
    assert document["comparison"]["mode"] == "snapshot"
    assert document["comparison"]["baseline"] == "unavailable"


def test_no_commit_has_bootstrap_guidance_without_invented_endpoints(repository, monkeypatch, capsys):
    state = _state(repository)
    code, delivery = _call(monkeypatch, capsys, "--check", "--format", "json")
    assert code == 2 and not delivery.out
    assert "commit the source" in delivery.err.lower() and "bootstrap" in delivery.err.lower()
    assert _state(repository) == state


def test_source_only_missing_helper_coverage_and_no_setup(repository, monkeypatch, capsys, tmp_path_factory):
    base = _commit(repository, "base")
    _write(repository, "src/added.ts", "export function added() { return 'new'; }\n")
    head = _commit(repository, "add TypeScript")
    _protect(monkeypatch)
    helper_cache = tmp_path_factory.mktemp("trusted-cache") / "absent"
    args = ("--check", "--diff", f"{base}..{head}", "--src-dir", "src", "--wiki-dir", "wiki", "--format", "json",
            "--helper-cache-dir", str(helper_cache))
    state = _state(repository)
    code, delivery = _call(monkeypatch, capsys, *args)
    assert code == 2
    document = json.loads(delivery.out)
    validate_drift_report(document)
    assert document["comparison"]["mode"] == "source-only"
    assert any("added.ts" in row["source"] and row["status"] == "partial" and "helper" in row["reason"].lower()
               for row in document["coverage"])
    assert any(row["source"] == "added.ts" for row in document["findings"])
    assert not helper_cache.exists() and _state(repository) == state

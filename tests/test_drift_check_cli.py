"""Local drift checks are immutable and dispatch separately from writing sync."""

import json
from types import SimpleNamespace

import pytest

from llm_wiki_cli import api, cli
from llm_wiki_cli.commands import sync_cmd
from llm_wiki_cli.services import drift_check, helper_cache, sync_runtime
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


def test_check_of_a_range_leaves_older_gaps_to_the_whole_snapshot(repository, monkeypatch, capsys):
    api.bootstrap_wiki("src", "wiki")
    page = repository / "wiki/modules/app.md"
    page.write_text(page.read_text(encoding="utf-8") + "\nEdited without a sync.\n", encoding="utf-8")
    _commit(repository, "initialized wiki")
    _write(repository, "src/app.py", "def ready():\n    return True\n# No page mentions this.\n")
    _commit(repository, "comment")
    options = ("--check", "--src-dir", "src", "--wiki-dir", "wiki", "--format", "json")
    code, result = _call(monkeypatch, capsys, *options)
    assert code == 2 and json.loads(result.out)["decision"] == "incomplete"
    code, result = _call(monkeypatch, capsys, *options, "--diff", "HEAD~..HEAD")
    document = json.loads(result.out)
    validate_drift_report(document)
    assert code == 0 and document["decision"] == "clean"
    assert "storage-markdown-mismatch" in str([row for row in document["coverage"] if row["rule"] == "older-gaps"])


def test_check_and_preview_name_sources_without_an_extractor(repository, monkeypatch, capsys):
    _write(repository, "src/run.sh", "echo ready\n")
    api.bootstrap_wiki("src", "wiki")
    _commit(repository, "initialized wiki")
    _write(repository, "README.md", "Notes\n")
    _commit(repository, "unrelated change")
    roots = ("--src-dir", "src", "--wiki-dir", "wiki")
    for options, expected in (((), 0), (("--diff", "HEAD~..HEAD"), 0)):
        code, result = _call(monkeypatch, capsys, "--check", *roots, *options)
        assert code == expected, result.out
        assert "Decision: clean" in result.out and "shell&#61;1 &#40;run&#46;sh&#41;" in result.out
    code, result = _call(monkeypatch, capsys, "--dry-run", *roots, "--diff", "HEAD~..HEAD", "--format", "json")
    assert code == 2
    gaps = {row["rule"]: row["reason"] for row in json.loads(result.out)["coverage"] if row["status"] == "partial"}
    assert "shell=1 (run.sh)" in gaps["source-languages"] and "source-preview" not in gaps


@pytest.mark.parametrize("stale", [False, True], ids=["pristine", "stale-signature"])
def test_first_committed_bootstrap_checks_current_head_without_historical_repairs(
    repository, monkeypatch, capsys, stale,
):
    _write(repository, "src/added.py", "def added() -> str:\n    return 'new'\n")
    base = _commit(repository, "source only")
    monkeypatch.setattr("sys.argv", ["llm-wiki", "bootstrap", "--src-dir", "src", "--wiki-dir", "wiki",
                                     "--source-adapter", "--helper-preparation", "never"])
    cli.main()
    head = _commit(repository, "first generated wiki")
    if stale:
        _write(repository, "src/app.py", "def ready(count: int):\n    return bool(count)\n")
        head = _commit(repository, "stale signature")
    capsys.readouterr()
    state = _state(repository)
    args = ("--check", "--src-dir", "src", "--wiki-dir", "wiki", "--format", "json")
    snapshot_code, snapshot_delivery = _call(monkeypatch, capsys, *args)
    snapshot = json.loads(snapshot_delivery.out)
    validate_drift_report(snapshot)
    assert snapshot_code == int(stale)
    code, delivery = _call(monkeypatch, capsys, *args, "--diff", f"{base}..{head}")
    document = json.loads(delivery.out)
    validate_drift_report(document)
    assert code == 2 and document["comparison"]["baseline"] == "missing"
    assert document["comparison"]["base_sha"] == base and document["comparison"]["head_sha"] == head
    found = [row for row in document["findings"] if row["kind"] == "structural"]
    current = [row for row in snapshot["findings"] if row["kind"] == "structural"]
    assert [row["target"] for row in found] == [row["target"] for row in current]
    assert len(found) == int(stale)
    if stale:
        assert found[0]["target"]["path"] == "modules/app.md"
        assert "Functions" in found[0]["target"]["section"]
        assert found[0]["rule"] == "current-generated-head"
    code, markdown = _call(monkeypatch, capsys, *args[:-2], "--format", "markdown", "--diff", f"{base}..{head}")
    assert code == 2 and "Choose a base commit with a verified wiki baseline" in markdown.out
    assert "Bootstrap the wiki" not in markdown.out
    code, preview = _call(monkeypatch, capsys, "--dry-run", *args[1:], "--diff", f"{base}..{head}")
    preview_document = json.loads(preview.out)
    validate_drift_report(preview_document)
    assert code == 2 and preview_document["comparison"]["mode"] == "source-only"
    assert preview_document["comparison"]["baseline"] == "missing"
    assert not any(row["kind"] == "structural" for row in preview_document["findings"])
    assert "bootstrap" not in preview.out.lower()
    assert "Choose a base commit with a verified wiki baseline" in preview.out
    if not stale:
        code, preview_markdown = _call(monkeypatch, capsys, "--dry-run", *args[1:-2], "--format", "markdown",
                                       "--diff", f"{base}..{head}")
        assert code == 2
        assert "Bootstrap the wiki only if it has not been initialized" in preview_markdown.out
        assert "choose a base commit with a verified wiki baseline" in preview_markdown.out
    assert _state(repository) == state


def test_missing_historical_manifest_retains_original_accepted_selection(repository, monkeypatch, capsys):
    _write(repository, "src/hidden.py", "def hidden() -> str:\n    return 'old'\n")
    base = _commit(repository, "source only")
    _write(repository, "src/.gitignore", "hidden.py\n")
    api.bootstrap_wiki("src", "wiki")
    assert not (repository / "wiki/modules/hidden.md").exists()
    head = _commit(repository, "proposed exclusion and bootstrap")
    capsys.readouterr()
    state = _state(repository)
    code, delivery = _call(monkeypatch, capsys, "--check", "--src-dir", "src", "--wiki-dir", "wiki", "--format", "json",
                           "--diff", f"{base}..{head}")
    assert code == 2
    document = json.loads(delivery.out)
    validate_drift_report(document)
    assert document["comparison"]["baseline"] == "missing"
    assert any("Selection controls changed" in (row["reason"] or "") for row in document["coverage"])
    assert any(row["kind"] == "structural" and row["target"]["path"] == "modules/hidden.md"
               and row["rule"] == "current-generated-head" for row in document["findings"])
    assert _state(repository) == state


def test_missing_historical_manifest_retains_source_preview_when_current_check_fails(
    repository, monkeypatch, capsys,
):
    base = _commit(repository, "source only")
    _write(repository, "src/added.py", "def added() -> str:\n    return 'new'\n")
    api.bootstrap_wiki("src", "wiki")
    head = _commit(repository, "added module and bootstrap")
    capsys.readouterr()

    def failed_current_verification(*args, **kwargs):
        raise ValueError("unavailable current inspection")

    monkeypatch.setattr(drift_check, "verify_generated_content", failed_current_verification)
    state = _state(repository)
    code, delivery = _call(monkeypatch, capsys, "--check", "--src-dir", "src", "--wiki-dir", "wiki", "--format", "json",
                           "--diff", f"{base}..{head}")
    assert code == 2
    document = json.loads(delivery.out)
    validate_drift_report(document)
    assert document["comparison"]["baseline"] == "missing"
    assert any(row["source"] == "added.py" for row in document["findings"])
    assert any(row["rule"] == "current-verification" and row["status"] == "unavailable" for row in document["coverage"])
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

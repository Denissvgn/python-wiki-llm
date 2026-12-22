"""Local read-only comparisons cannot inherit a proposal's write policy."""

import json

import pytest

from llm_wiki_cli import api, cli
from llm_wiki_cli.services.drift_render import render_drift_reports
from llm_wiki_cli.services.drift_report import validate_drift_report
from tests.test_change_selection import git
from tests.test_drift_snapshots import _state
from tests.test_exact_change_ranges import _commit, _write
from tests.test_large_draft_policy import POLICY


def test_divergent_revisions_compare_committed_pages_without_size_authority(
    tmp_path, monkeypatch, capsys,
):
    monkeypatch.chdir(tmp_path)
    git(tmp_path, "init", "-q")
    _write(tmp_path, "src/app.py", "def read(key: int): return key\n")
    api.bootstrap_wiki("src", "wiki")
    _write(tmp_path, "src/app.py", "def read(key: str): return key\n")
    fork = _commit(tmp_path, "source changed before the fork")
    api.sync_wiki("src", "wiki")
    base = _commit(tmp_path, "regenerate on the target")
    git(tmp_path, "switch", "--detach", fork)
    _write(tmp_path, ".llm-wiki/automation.json", json.dumps(POLICY))
    head = _commit(tmp_path, "propose an opt-in without repairing the wiki")
    assert git(tmp_path, "merge-base", base, head) == fork

    # A staged repair and a further worktree edit must both be invisible.
    git(tmp_path, "restore", "--source", base, "--staged", "--worktree", "--", "wiki")
    _write(tmp_path, "src/app.py", "broken(")
    capsys.readouterr()
    before = _state(tmp_path)

    def invoke(endpoints, output_format, status):
        monkeypatch.setattr("sys.argv", [
            "llm-wiki", "sync", "--check", "--diff", endpoints,
            "--src-dir", "src", "--wiki-dir", "wiki", "--format", output_format,
        ])
        with pytest.raises(SystemExit) as result:
            cli.main()
        streams = capsys.readouterr()
        assert _state(tmp_path) == before
        assert result.value.code == status, (streams.err, streams.out[:500])
        return streams.out

    exact = f"{base}..{head}"
    report = json.loads(invoke(exact, "json", 1))
    validate_drift_report(report)
    assert report["comparison"]["base_sha"] == base
    assert report["comparison"]["head_sha"] == head
    assert report["decision"] == "drift"
    assert report["writer"]["disposition"] not in {"eligible", "draft"}
    assert any(
        item["kind"] == "structural" and item["target"]["path"] == "modules/app.md"
        for item in report["findings"]
    )
    assert invoke(exact, "markdown", 1).rstrip() == render_drift_reports(report).markdown.rstrip()

    # Changing the requested head must also work while a different HEAD is checked out.
    repaired = json.loads(invoke(f"{fork}..{base}", "json", 0))
    validate_drift_report(repaired)
    assert repaired["comparison"]["head_sha"] == base
    assert repaired["decision"] == "clean"

"""Read-only retirement previews do not authorize deleting authored content."""

from dataclasses import replace
import json
from pathlib import Path
import sys

import pytest

from llm_wiki_cli import cli
from llm_wiki_cli.services import sync_runtime
from llm_wiki_cli.services.sync_runtime import execute_sync
from llm_wiki_cli.services.sync_service import SyncError, SyncRequest
from llm_wiki_engine.knowledge_storage import KnowledgeStorageError
from llm_wiki_engine.knowledge_storage_lifecycle import _committed_inputs
from llm_wiki_engine.maintenance_protocol import ADOPTION_FILENAME
from llm_wiki_engine.source_selection import SourceSelectionError


def _run(monkeypatch, *arguments):
    monkeypatch.setattr(sys, "argv", ["llm-wiki", *arguments])
    cli.main()


def _snapshot(root):
    locks = {"llm-wiki-governance.lock", "llm-wiki-storage.lock"}
    return {p.relative_to(root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in root.rglob("*") if p.is_file() and p.relative_to(root).as_posix() not in locks}


def _project_state(root):
    return {name: _snapshot(root / name) for name in ("src", "wiki")}


def _project(tmp_path, monkeypatch, *, adopted, authored=True, retire=True):
    monkeypatch.chdir(tmp_path)
    src = tmp_path / "src"
    src.mkdir()
    entry = src / "entry.py"
    entry.write_text(
        "from first import load\nfrom second import transform\nfrom third import emit\n\n"
        "def pipeline():\n    return emit(transform(load()))\n", encoding="utf-8")
    for name, text in {
        "first": "def load():\n    return 1\n",
        "second": "def transform(value):\n    return value + 1\n",
        "third": "def emit(value):\n    return value\n",
    }.items():
        (src / (name + ".py")).write_text(text, encoding="utf-8")
    _run(monkeypatch, "bootstrap", "--src-dir", "src", "--wiki-dir", "wiki",
         *([] if adopted else ["--knowledge-format", "v1"]))
    page = tmp_path / "wiki/workflows/pipeline.md"
    assert "## Behavior" in page.read_text(encoding="utf-8")
    if authored:
        page.write_text(page.read_text(encoding="utf-8").rstrip()
                        + "\n\nPreserve this authored explanation of the workflow.\n", encoding="utf-8")
    common = ["--src-dir", "src", "--wiki-dir", "wiki", "--jobs", "1", "--no-cache", "--no-plugins"]
    _run(monkeypatch, "sync", *common)
    _committed_inputs("wiki")
    assert (tmp_path / "wiki" / ADOPTION_FILENAME).exists() is adopted
    if retire:
        entry.write_text('"""The pipeline entry point was intentionally removed."""\n', encoding="utf-8")
    return page, common


@pytest.mark.parametrize("adopted", [False, True])
def test_cli_protected_workflow_preview_is_complete_and_never_authorizes_apply(
    tmp_path, monkeypatch, capsys, adopted
):
    page, common = _project(tmp_path, monkeypatch, adopted=adopted)
    before = _project_state(tmp_path)
    capsys.readouterr()
    for flags in ([], ["--dry-run"], ["--force", "--dry-run"], []):
        if "--dry-run" in flags:
            _run(monkeypatch, "sync", *common, *flags)
            output = capsys.readouterr().out
            assert "protected generated surface retirement: 1" in output
            assert "workflows/pipeline.md" in output
            assert "human-authored Behavior" in output
            assert "requires --force: yes" in output
            assert "Knowledge index:" in output and "Manifest:" in output
            assert "Preview completed." in output
            assert "this preview is not an approval token" in output
        else:
            with pytest.raises(SystemExit) as stopped:
                _run(monkeypatch, "sync", *common)
            assert stopped.value.code == 2
            error = capsys.readouterr().err
            assert "human-authored Behavior" in error and "--force" in error
        assert _project_state(tmp_path) == before

    _run(monkeypatch, "sync", *common, "--force")
    assert not page.exists()
    _committed_inputs("wiki")
    surface = json.loads(Path("wiki/.llm-wiki-surface.json").read_bytes())
    assert all(p["canonical_path"] != "workflows/pipeline.md" for p in surface["pages"])
    capsys.readouterr()
    after = _project_state(tmp_path)
    _run(monkeypatch, "sync", *common)
    assert "Wiki is up to date." in capsys.readouterr().out
    assert _project_state(tmp_path) == after


@pytest.mark.parametrize("adopted", [False, True])
def test_source_selection_retirement_preview_preserves_the_original_bindings(
    tmp_path, monkeypatch, capsys, adopted
):
    page, common = _project(tmp_path, monkeypatch, adopted=adopted, retire=False)
    profile = tmp_path / "src/selection.json"
    profile.write_text(json.dumps({"schema_version": "llm-wiki-source-selection/v1",
                                   "include": ["first.py", "second.py", "third.py"], "exclude": []}),
                       encoding="utf-8")
    arguments = [*common, "--source-selection", profile.name]
    before = _project_state(tmp_path)
    original_profile = profile.read_bytes(), profile.stat().st_mtime_ns
    capsys.readouterr()
    with pytest.raises(SystemExit) as stopped:
        _run(monkeypatch, "sync", *arguments)
    assert stopped.value.code == 2
    error = capsys.readouterr().err
    assert "--source-selection" in error and profile.name in error

    _run(monkeypatch, "sync", *arguments, "--dry-run")
    output = capsys.readouterr().out
    assert "workflows/pipeline.md" in output
    assert "protected generated surface retirement: 1" in output
    assert "requires --force: yes" in output and "Preview completed." in output
    assert _project_state(tmp_path) == before
    assert (profile.read_bytes(), profile.stat().st_mtime_ns) == original_profile

    _run(monkeypatch, "sync", *arguments, "--force")
    assert not page.exists()
    assert _snapshot(tmp_path / "src") == before["src"]
    assert (profile.read_bytes(), profile.stat().st_mtime_ns) == original_profile
    state, _, _ = _committed_inputs("wiki")
    assert state.manifest_basis is not None and "entry.py" not in state.manifest_basis.sources


@pytest.mark.parametrize("adopted", [False, True])
def test_authored_content_added_after_preview_requires_a_new_protected_plan(
    tmp_path, monkeypatch, capsys, adopted
):
    page, common = _project(tmp_path, monkeypatch, adopted=adopted, authored=False)
    cache = tmp_path / "inventory-cache"
    common = [argument for argument in common if argument != "--no-cache"]
    common.extend(["--cache-dir", str(cache)])
    before = _project_state(tmp_path)
    capsys.readouterr()
    _run(monkeypatch, "sync", *common, "--dry-run")
    assert "requires --force: no" in capsys.readouterr().out
    assert _project_state(tmp_path) == before
    assert not cache.exists()

    page.write_text(page.read_text(encoding="utf-8").rstrip()
                    + "\n\nAuthored after the first preview: preserve this explanation.\n", encoding="utf-8")
    revised = _project_state(tmp_path)
    with pytest.raises(SystemExit) as stopped:
        _run(monkeypatch, "sync", *common)
    assert stopped.value.code == 2
    assert "human-authored Behavior" in capsys.readouterr().err
    assert _project_state(tmp_path) == revised

    cached = _snapshot(cache)
    _run(monkeypatch, "sync", *common, "--dry-run")
    output = capsys.readouterr().out
    assert "protected generated surface retirement: 1" in output
    assert "requires --force: yes" in output and "Preview completed." in output
    assert _project_state(tmp_path) == revised
    assert _snapshot(cache) == cached
    _run(monkeypatch, "sync", *common, "--force")
    assert not page.exists()
    _committed_inputs("wiki")


@pytest.mark.parametrize("damage", ["symlink", "missing-owner", "corrupt-knowledge", "unproved-surface"])
@pytest.mark.parametrize("force", [False, True])
def test_protected_retirement_preview_still_rejects_unsafe_or_corrupt_authority(
    tmp_path, monkeypatch, capsys, damage, force
):
    page, common = _project(tmp_path, monkeypatch, adopted=damage != "unproved-surface")
    if damage == "symlink":
        external = tmp_path / "authored.md"
        external.write_bytes(page.read_bytes())
        page.unlink()
        page.symlink_to(external)
    elif damage == "missing-owner":
        Path("wiki", ADOPTION_FILENAME).unlink()
    elif damage == "corrupt-knowledge":
        Path("wiki/.llm-wiki-knowledge.json").write_text("{}\n", encoding="utf-8")
    else:
        surface = Path("wiki/.llm-wiki-surface.json")
        payload = json.loads(surface.read_bytes())
        row = next(p for p in payload["pages"] if p["canonical_path"] == "workflows/pipeline.md")
        row["canonical_path"] = "../authored.md"
        surface.write_text(json.dumps(payload), encoding="utf-8")
    before = _snapshot(tmp_path)
    capsys.readouterr()
    with pytest.raises(SystemExit) as stopped:
        _run(monkeypatch, "sync", *common, "--dry-run", *(["--force"] if force else []))
    assert stopped.value.code != 0
    assert "Preview completed." not in capsys.readouterr().out
    assert _snapshot(tmp_path) == before


def test_size_exception_cannot_cover_new_authorship_retirement_or_policy(tmp_path, monkeypatch):
    page, _ = _project(tmp_path, monkeypatch, adopted=False, authored=False, retire=False)
    request = SyncRequest(source_root="src", wiki_root="wiki", cache=False, plugins=False)
    src = tmp_path / "src"
    for i in range(51):
        (src / f"extra{i}.py").write_text(f"def extra{i}(): return {i}\n")
    before = _project_state(tmp_path)
    preview = execute_sync(replace(request, dry_run=True))
    assert "guard_plan" not in preview.to_dict()
    initial = preview.guard_plan
    assert initial is not None and initial.size_only and initial.disposition() == "hold"
    assert [r.guard for r in initial.reasons] == ["sources-count"]
    with pytest.raises(SyncError) as refused:
        execute_sync(request)
    assert refused.value.exit_code == 1 and refused.value.guard_plan == initial
    limits = {"sources-count": 51}
    assert not initial.uncovered_reasons(limits)
    assert initial.disposition(size_limits=limits) == "not-evaluated"
    assert _project_state(tmp_path) == before

    # Keep the affected total identical. The previous classification must not be reused.
    (src / "extra50.py").unlink()
    (src / "entry.py").write_text('"""The pipeline has been removed."""\n')
    page.write_text(page.read_text().rstrip() + "\n\nHuman-authored operational notes.\n")
    profile = src / "selection.json"
    profile.write_text(json.dumps({"schema_version": "llm-wiki-source-selection/v1",
                                   "include": sorted(p.name for p in src.glob("*.py")), "exclude": []}))
    request = replace(request, source_selection=profile.name)
    before = _project_state(tmp_path)
    plan = execute_sync(replace(request, dry_run=True)).guard_plan
    with pytest.raises(SyncError) as protected:
        execute_sync(request)
    assert protected.value.exit_code == 2 and protected.value.guard_plan == plan
    assert plan is not None and not plan.size_only and plan.requires_force
    assert plan.surface_creations == 0 and plan.surface_removals == 1
    counts = {r.guard: r.numerator for r in plan.reasons}
    assert counts["sources-count"] == 51 and counts["surface-retirement"] == counts["authored-behavior"] == 1
    assert counts["source-selection"] == 1
    assert {r.guard for r in plan.uncovered_reasons(limits)} == set(counts) - {"sources-count"}
    assert plan.disposition(size_limits=limits) == "hold"
    assert _project_state(tmp_path) == before

    def reject_staged_write(*args, **kwargs):
        raise KnowledgeStorageError("pack", "test storage refusal")

    monkeypatch.setattr(sync_runtime, "_execute_prepared_sync", reject_staged_write)
    with pytest.raises(KnowledgeStorageError) as failed:
        execute_sync(replace(request, dry_run=True))
    blocked = getattr(failed.value, "guard_plan")
    assert blocked.reasons[:-1] == plan.reasons
    assert blocked.reasons[-1].category == "storage" and blocked.reasons[-1].unknown
    assert blocked.disposition(size_limits=limits) == "blocked"
    assert _project_state(tmp_path) == before


def test_incomplete_ownership_and_policy_evidence_block_even_manual_force(tmp_path, monkeypatch):
    _project(tmp_path, monkeypatch, adopted=True)
    request = SyncRequest(source_root="src", wiki_root="wiki", cache=False, plugins=False, force=True)
    with pytest.raises(SourceSelectionError) as selection:
        execute_sync(replace(request, source_selection="missing.json"))
    plan = getattr(selection.value, "guard_plan")
    assert plan.reasons[0].category == "policy" and plan.surface_removals is None
    assert not plan.size_only and plan.disposition(size_limits={"invalid-selection": 100}) == "blocked"
    Path("wiki", ADOPTION_FILENAME).unlink()
    before = _project_state(tmp_path)
    with pytest.raises(SyncError) as refused:
        execute_sync(request)
    plan = refused.value.guard_plan
    assert plan is not None and plan.reasons[0].category == "ownership"
    assert plan.disposition(size_limits={"unverified-owner": 100}) == "blocked"
    assert _project_state(tmp_path) == before


@pytest.mark.parametrize("policy", ["non-writer", "malformed"])
def test_preview_keeps_checkout_refusal_alongside_size(tmp_path, monkeypatch, capsys, policy):
    from llm_wiki_cli import api
    from llm_wiki_cli.services import wiki_git_delivery
    from llm_wiki_cli.services.team import write_default_team_config

    monkeypatch.chdir(tmp_path)
    src = Path("src")
    src.mkdir()
    (src / "seed.py").write_text("def seed(): return 0\n")
    api.bootstrap_wiki("src", "wiki", skip_workflows=True, skip_flows=True)
    request = SyncRequest(source_root="src", wiki_root="wiki", cache=False, plugins=False)
    execute_sync(request)
    config = write_default_team_config("wiki", ownership={"mode": "trunk", "trunk": "main"})
    monkeypatch.setattr(wiki_git_delivery, "current_branch", lambda root: "feature/example")
    if policy == "malformed":
        config.write_text("{}\n")
    for i in range(51):
        (src / f"extra{i}.py").write_text(f"def extra{i}(): return {i}\n")
    before = _snapshot(tmp_path)
    capsys.readouterr()
    preview = execute_sync(replace(request, dry_run=True))
    plan = preview.guard_plan
    assert preview.status == "synced" and plan is not None
    assert {r.guard: r.numerator for r in plan.reasons} == {"sources-count": 51, "unverified-owner": 1}
    limits = {"sources-count": 51}
    assert not plan.size_only and plan.disposition(size_limits=limits) == "blocked"
    output = capsys.readouterr().out
    assert "write blocked" in output and "explicitly authorize the update" not in output
    assert _snapshot(tmp_path) == before

    def forbid_planning(*args):
        pytest.fail("A non-writer must be refused before live source extraction")

    monkeypatch.setattr(sync_runtime, "_prepare_sync_run", forbid_planning)
    for force in (False, True):
        with pytest.raises(SyncError) as refused:
            execute_sync(replace(request, force=force))
        live = refused.value.guard_plan
        assert refused.value.exit_code == 2 and live is not None
        assert live.reasons == plan.uncovered_reasons(limits)
        assert _snapshot(tmp_path) == before


def test_module_discovery_matches_without_authorizing_deletion(tmp_path, monkeypatch):
    from llm_wiki_cli import api

    monkeypatch.chdir(tmp_path)
    src = Path("src")
    src.mkdir()
    for name in ("former", "edited", "current"):
        (src / f"{name}.py").write_text(f"def {name}(): return 1\n")
    api.bootstrap_wiki("src", "wiki", skip_workflows=True, skip_flows=True)
    edited = Path("wiki/modules/edited.md")
    edited.write_text(edited.read_text() + "\nAn authored explanation.\n")
    for name in ("former", "edited"):
        (src / f"{name}.py").unlink()
    request = SyncRequest(source_root="src", wiki_root="wiki", cache=False, plugins=False)
    preview = execute_sync(replace(request, dry_run=True)).guard_plan
    assert preview is not None and preview.requires_force
    assert {r.guard: r.numerator for r in preview.reasons} == {
        "module-retirement": 1, "edited-module": 1, "source-removal": 2,
    }
    ordinary = execute_sync(request)
    assert ordinary.guard_plan == preview
    assert Path("wiki/modules/former.md").is_file() and "An authored explanation." in edited.read_text()
    retry = execute_sync(replace(request, dry_run=True))
    assert retry.guard_plan == execute_sync(request).guard_plan
    execute_sync(replace(request, force=True))
    assert not Path("wiki/modules/former.md").exists()
    assert "An authored explanation." in edited.read_text()


@pytest.fixture
def adopted_request(tmp_path, monkeypatch):
    from llm_wiki_cli import api

    monkeypatch.chdir(tmp_path)
    src = Path("src")
    src.mkdir()
    (src / "widget.py").write_text("def widget(): return 10\n")
    (src / "retained.py").write_text("def retained(): return 1\n")
    api.bootstrap_wiki("src", "wiki", skip_workflows=True, skip_flows=True)
    request = SyncRequest(source_root="src", wiki_root="wiki", cache=False, plugins=False)
    execute_sync(request)
    return request


@pytest.mark.parametrize("damage", ["catalog-limit", "wrong-bytes"])
def test_recovery_failures_remain_storage_guards(adopted_request, tmp_path, monkeypatch, damage):
    from llm_wiki_engine import maintenance_protocol, maintenance_recovery

    Path("src/widget.py").write_text("def widget(): return 20\n")
    if damage == "catalog-limit":
        monkeypatch.setattr(maintenance_recovery, "_MAX_CATALOG_BYTES", 200)
    else:
        root = Path("wiki").resolve()
        marker = maintenance_protocol.load_adoption_marker(root)
        with maintenance_protocol.captured_wiki_files(root) as files:
            directory = maintenance_protocol._recovery_directory(root, files, marker)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / maintenance_recovery.CATALOG_FILENAME).write_bytes(b"{}\n")
    before = _project_state(tmp_path)
    # Preview sizes the proposed catalogs. The live writer also validates
    # pre-existing contents at the destination before saving a recovery copy.
    for dry_run in ((True, False) if damage == "catalog-limit" else (False,)):
        with pytest.raises(SyncError) as stopped:
            execute_sync(replace(adopted_request, dry_run=dry_run))
        plan = stopped.value.guard_plan
        assert plan is not None and plan.disposition() == "blocked"
        assert [(r.category, r.guard) for r in plan.reasons] == [("storage", "recovery-invalid")]
        assert plan.reasons[0].next_action == "restore-storage"
        assert _project_state(tmp_path) == before


def test_incompatible_initialization_keeps_pending_generator_change(adopted_request, tmp_path, monkeypatch):
    Path("src/widget.py").write_text("def widget(): return 20\n")
    monkeypatch.setattr(sync_runtime, "__version__", sync_runtime.__version__ + ".next")
    before = _project_state(tmp_path)
    ordinary = execute_sync(replace(adopted_request, dry_run=True)).guard_plan
    assert ordinary is not None and [r.guard for r in ordinary.reasons] == ["generator-change"]
    for dry_run in (True, False):
        with pytest.raises(SyncError, match="generator transition") as stopped:
            execute_sync(replace(adopted_request, initialize_surfaces=("flows",), dry_run=dry_run))
        plan = stopped.value.guard_plan
        assert plan is not None and plan.disposition() == "blocked"
        assert ordinary.reasons[0] in plan.reasons
        assert plan.surface_creations is None and plan.surface_removals is None
        assert any(r.category == "invalid" for r in plan.reasons)
        assert _project_state(tmp_path) == before


@pytest.mark.parametrize("content", ["generated", "edited", "unverified-entity"])
def test_deselection_checks_authorship_before_discarding_ownership(adopted_request, tmp_path, content):
    page = Path("wiki/modules/widget.md")
    if content == "unverified-entity":
        Path("src/widget.py").write_text("class Widget: pass\n")
        execute_sync(adopted_request)
        page = Path("wiki/entities/Widget.md")
    if content != "generated":
        page.write_text(page.read_text() + "\nManual operational instructions.\n")
    Path("src/scope.json").write_text(json.dumps({
        "schema_version": "llm-wiki-source-selection/v1", "include": ["retained.py"], "exclude": [],
    }))
    request = replace(adopted_request, source_selection="scope.json")
    before = _project_state(tmp_path)
    plan = execute_sync(replace(request, dry_run=True)).guard_plan
    assert plan is not None
    assert plan.disposition() == ("blocked" if content == "unverified-entity" else "hold")
    assert {r.guard for r in plan.reasons} >= {"source-deselection", "page-deselection", "source-selection"}
    protected = [r for r in plan.reasons if r.category == "protected"]
    assert len(protected) == int(content != "generated")
    if protected:
        assert protected[0].numerator == 1
        assert protected[0].unknown == ("generated-body" if content == "unverified-entity" else None)
        assert protected[0] in plan.uncovered_reasons({protected[0].guard: 100})
    assert _project_state(tmp_path) == before
    assert execute_sync(request).guard_plan == plan
    assert not page.exists()  # Explicit local selection retains its deletion semantics.

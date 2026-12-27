"""Git and isolated cold-capture tests. Only synthetic repositories are touched."""

import hashlib
import json
import os
import socket
import stat
import subprocess
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType

import pytest

import llm_wiki_cli
import llm_wiki_engine
from llm_wiki_cli.services import drift_snapshots as drift
from llm_wiki_cli.services import extraction_service, helper_cache
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.domain_pack import CODE_DOCS_PACK, current_pack, using_pack
from llm_wiki_cli.services.helper_runtime import (
    PreparedHelperHandle,
    current_helper_operation,
    helper_operation,
)
from llm_wiki_engine.host import Host, HostCapabilityError, current_host, using_host
from llm_wiki_engine.source_selection import SOURCE_SELECTION_PATH, SOURCE_SELECTION_SCHEMA_VERSION
from tests.test_change_selection import git
from tests.test_exact_change_ranges import _commit, _tree, _write
from tests.test_helper_cache import _native_build, _profile, _typescript_build


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "target repository"
    root.mkdir()
    git(root, "init", "-q")
    return root


def _state(root):
    return {
        path.relative_to(root): (
            path.stat().st_mode, path.stat().st_mtime_ns,
            hashlib.sha256(path.read_bytes()).digest() if path.is_file() else None,
        )
        for path in root.rglob("*")
    }


@contextmanager
def _read_only(root):
    modes = {path: stat.S_IMODE(path.stat().st_mode) for path in [root, *root.rglob("*")]}
    try:
        for path, mode in modes.items():
            path.chmod(mode & ~0o222)
        yield
    finally:
        for path, mode in modes.items():
            path.chmod(mode)


def _forbidden(*args, **kwargs):
    pytest.fail("No plugins, helper setup, persistent cache access or network allowed")


def _protect(monkeypatch):
    for name in ("_load_plugin_extractor", "get_extractor_registry", "InventoryCache"):
        monkeypatch.setattr(extraction_service, name, _forbidden)
    for name in ("ensure_helper", "lookup_helper"):
        monkeypatch.setattr(helper_cache, name, _forbidden)
    monkeypatch.setattr(socket.socket, "connect", _forbidden)


class _StrictHost(Host):
    def __init__(self, scratch):
        super().__init__()
        self.scratch = scratch
        self.calls = []

    def run(self, args, **options):
        assert Path(args[0]).is_absolute()
        assert Path(args[0]).stem == "git"
        assert "cat-file" in args or "rev-parse" in args
        assert Path(options["cwd"]).is_relative_to(self.scratch)
        env = options["env"]
        assert Path(env["HOME"]).is_relative_to(self.scratch)
        assert Path(env["TMPDIR"]).is_relative_to(self.scratch)
        assert not {"LLM_WIKI_CACHE_DIR", "GIT_TRACE", "TOKEN", "NODE_OPTIONS"} & env.keys()
        assert env["GIT_ALLOW_PROTOCOL"] == ""
        assert env["GIT_NO_LAZY_FETCH"] == "1"
        assert env["GIT_OPTIONAL_LOCKS"] == "0"
        self.calls.append(args)
        return super().run(args, **options)


def test_pinned_commits_survive_dirty_read_only_checkout_and_ambient_authority(repo, tmp_path, monkeypatch):
    sentinel = tmp_path / "executed"
    dangerous = f"from pathlib import Path\nPath({str(sentinel)!r}).touch()\n"
    _write(repo, ".llm-wiki/plugins/sentinel/plugin.py", dangerous)
    _write(repo, ".llm-wiki/plugins.lock.json", json.dumps({
        "version": 1, "plugins": {"sentinel": {"id": "sentinel", "components": [
            {"type": "extractor", "language": "sentinel", "entry_point": "plugin:Extractor"},
        ]}},
    }))
    _write(repo, "setup.py", dangerous)
    _write(repo, ".gitattributes", "*.py export-ignore\n")
    _write(repo, "unchanged.py", "class Unchanged: pass\n")
    _write(repo, "new name.py", "def before(): pass\n")
    _write(repo, "wiki/index.md", "old wiki\n")
    base = _commit(repo, "base")
    _write(repo, "new name.py", "def after(): pass\n")
    _write(repo, "wiki/index.md", "new wiki\n")
    head = _commit(repo, "head")
    selected = select_diff_range(repo, "HEAD~..HEAD")
    git(repo, "replace", base, head)
    _write(repo, "new name.py", "staged = True\n")
    git(repo, "add", "new name.py")
    _write(repo, "new name.py", "uncommitted and syntactically invalid !!!\n")
    _write(repo, "untracked.py", dangerous)
    _write(repo, "wiki/index.md", "dirty wiki\n")
    _write(repo, ".llm-wiki/metrics.json", "no metrics")
    _write(repo, ".llm-wiki/sync-recovery.json", "no recovery")
    _write(tmp_path, "user/cache/llm-wiki-extractors/sentinel", "untouched")
    scratch = tmp_path / "private"
    scratch.mkdir()
    monkeypatch.chdir(repo)
    monkeypatch.setenv("HOME", str(tmp_path / "user"))
    monkeypatch.setenv("TMPDIR", str(repo))
    monkeypatch.setenv("LLM_WIKI_CACHE_DIR", str(tmp_path / "user/cache"))
    monkeypatch.setenv("GIT_TRACE", str(sentinel))
    monkeypatch.setenv("TOKEN", "ambient")
    monkeypatch.setenv("NODE_OPTIONS", "ambient")
    _protect(monkeypatch)
    host = _StrictHost(scratch)
    pack = replace(CODE_DOCS_PACK, name="untrusted", extractors={"python": "plugin:Extractor"})
    with (
        _read_only(repo), using_host(host), using_pack(pack),
        helper_operation("auto", cache_dir=repo) as outer,
    ):
        before = _state(repo), _state(tmp_path / "user")
        with drift.open_drift_snapshots(repo, selected, policy_sha=base, scratch_parent=scratch) as pair:
            assert (pair.base.sha, pair.head.sha, pair.policy_sha) == (base, head, base)
            assert pair.provider.startswith("sha256:") and not pair.helpers
            assert pair.base.profile.startswith("sha256:")
            assert pair.head.helpers == pair.base.helpers == pair.helpers
            assert host.calls and current_host().cwd().parent == scratch
            assert current_pack() is CODE_DOCS_PACK
            operation = current_helper_operation()
            assert operation is not None and operation.policy == "never"
            with pytest.raises(HostCapabilityError):
                current_host().run(["git", "status"])
            for endpoint, name, wiki in [(pair.base, "before", "old"), (pair.head, "after", "new")]:
                assert endpoint.root.is_relative_to(scratch)
                assert (endpoint.root / "wiki/index.md").read_text().strip() == wiki + " wiki"
                assert endpoint.accepted is endpoint.proposed
                result = endpoint.accepted.inventory
                assert result.cache_stats is None and not result.plugin_components
                assert result.inventory["new name.py"]["functions"][0]["name"] == name
                assert "unchanged.py" in result.inventory and "untracked.py" not in result.inventory
                if os.name != "nt":
                    assert (endpoint.root / "setup.py").stat().st_mode & 0o333 == 0
                    assert endpoint.root.parent.stat().st_mode & 0o077 == 0
        assert not sentinel.exists() and not list(scratch.iterdir())
        assert before == (_state(repo), _state(tmp_path / "user"))
        assert current_host() is host and current_pack() is pack
        assert current_helper_operation() is outer


def _selection(*paths):
    return json.dumps({"schema_version": SOURCE_SELECTION_SCHEMA_VERSION,
                       "include": list(paths), "exclude": []})


def test_separate_accepted_policy_and_both_selection_views(repo):
    scope = "dir with spaces/src"
    control = scope + "/" + SOURCE_SELECTION_PATH
    _write(repo, scope + "/main/a.py", "class A: pass\n")
    _write(repo, scope + "/main/b.py", "class B: pass\n")
    _write(repo, scope + "/new/c.py", "class C: pass\n")
    _write(repo, control, _selection("main", "new"))
    _write(repo, "outside.md", "old")
    _write(repo, "rules.json", "previous")
    base = _commit(repo, "base")
    _write(repo, control, _selection("main"))
    _write(repo, scope + "/main/.gitignore", "b.py\n")
    _write(repo, "rules.json", "accepted")
    target = _commit(repo, "target policy")
    _write(repo, control, _selection("new"))
    _write(repo, scope + "/main/.gitignore", "a.py\n")
    _write(repo, scope + "/main/a.py", "class Changed: pass\n")
    _write(repo, "outside.md", "new")
    _write(repo, "rules.json", "proposal")
    _commit(repo, "head")
    _write(repo, "rules.json", "uncommitted")
    selected = select_diff_range(repo, f"{base}..HEAD", source_root=scope)
    with drift.open_drift_snapshots(repo, selected, policy_sha=target, policy_paths=("rules.json",)) as pair:
        assert pair.policy_sha == target
        assert pair.policy["rules.json"] == b"accepted"
        assert pair.policy_digest.startswith("sha256:")
        assert (pair.head.root / "rules.json").read_bytes() == b"proposal"
        assert (pair.head.root / "outside.md").read_text() == "new"
        assert pair.base.accepted.snapshot.all_source_paths == ("main/a.py",)
        assert pair.head.accepted.snapshot.all_source_paths == ("main/a.py",)
        assert pair.head.accepted.inventory.inventory["main/a.py"]["classes"][0]["name"] == "Changed"
        assert pair.head.proposed.snapshot.all_source_paths == ("new/c.py",)
        assert set(pair.base.proposed.snapshot.all_source_paths) == {"main/a.py", "main/b.py", "new/c.py"}
        assert set(pair.head.changed_controls) == {control, scope + "/main/.gitignore", "rules.json"}
        profile = pair.base.profile
        assert pair.head.profile == profile
    with drift.open_drift_snapshots(repo, selected, policy_sha=base, policy_paths=("rules.json",)) as pair:
        assert pair.head.profile != profile


def test_complete_deletion_is_distinct_from_unknown_scope(repo):
    _write(repo, "old/src/gone.py", "class Gone: pass\n")
    base = _commit(repo, "base")
    (repo / "old/src/gone.py").unlink()
    _write(repo, "other.md", "new")
    _commit(repo, "head")
    selected = select_diff_range(repo, "HEAD~..HEAD", source_root="old/src")
    with drift.open_drift_snapshots(repo, selected, policy_sha=base) as pair:
        assert pair.base.source_present and not pair.head.source_present
        assert "gone.py" in pair.base.accepted.inventory.inventory
        assert pair.head.accepted.inventory.inventory == {}
    missing = replace(selected, source_root="absent")
    with pytest.raises(drift.DriftSnapshotError, match="absent from both"):
        with drift.open_drift_snapshots(repo, missing, policy_sha=base):
            pytest.fail("Missing root cannot pass")


@pytest.mark.parametrize("selection_path", [None, "custom.json"])
@pytest.mark.parametrize("addition", [False, True])
def test_whole_root_transition_with_accepted_selection(repo, selection_path, addition):
    _write(repo, "other.md", "unrelated")
    absent = _commit(repo, "absent")
    control = "src/" + (selection_path or SOURCE_SELECTION_PATH)
    _write(repo, control, _selection("module.py"))
    _write(repo, "src/.gitignore", "auxiliary.py\n")
    _write(repo, "src/module.py", "class Included: pass\n")
    _write(repo, "src/auxiliary.py", "class Excluded: pass\n")
    present = _commit(repo, "present")
    diff = f"{absent}..{present}" if addition else f"{present}..{absent}"
    selected = select_diff_range(repo, diff, source_root="src")
    with drift.open_drift_snapshots(
        repo, selected, policy_sha=present, source_selection=selection_path,
    ) as pair:
        empty, populated = (pair.base, pair.head) if addition else (pair.head, pair.base)
        assert pair.policy[control] == (populated.root / control).read_bytes()
        assert empty.sha == absent and not empty.source_present
        assert set(empty.changed_controls) == {control, "src/.gitignore"}
        assert populated.sha == present and populated.source_present
        for view in (empty.accepted, empty.proposed):
            assert not view.snapshot.root.exists()
            assert view.snapshot.all_source_paths == ()
            assert view.inventory.inventory == {}
        for view in (populated.accepted, populated.proposed):
            assert view.snapshot.all_source_paths == ("module.py",)
            assert set(view.inventory.inventory) == {"module.py"}


def test_missing_explicit_selection_in_existing_root_is_incomplete(repo):
    _write(repo, "src/module.py", "class Included: pass\n")
    _write(repo, "src/custom.json", _selection("module.py"))
    trusted = _commit(repo, "present")
    (repo / "src/custom.json").unlink()
    _commit(repo, "control removed")
    selected = select_diff_range(repo, "HEAD~..HEAD", source_root="src")
    with pytest.raises(drift.DriftSnapshotError) as error:
        with drift.open_drift_snapshots(
            repo, selected, policy_sha=trusted, source_selection="custom.json",
        ):
            pytest.fail("Missing explicit selection cannot prove absence")
    assert error.value.exit_code == 2


@pytest.mark.parametrize("kind", ["policy", "sha", "commit", "helper", "syntax", "root", "selection"])
def test_missing_or_unusable_inputs_are_incomplete(repo, kind, monkeypatch, tmp_path):
    _write(repo, "a.py", "a = 1\n")
    base = _commit(repo, "base")
    _write(repo, "a.py", "def invalid(:\n" if kind == "syntax" else "a = 2\n")
    if kind == "helper":
        _write(repo, "a.go", "package sample\n")
    _commit(repo, "head")
    selection = select_diff_range(repo, "HEAD~..HEAD")
    if kind == "commit":
        selection = replace(selection, head_sha="1" * len(base))
    elif kind == "root":
        selection = replace(selection, source_root="../escape")
    _protect(monkeypatch)
    before = _state(repo)
    with pytest.raises(drift.DriftSnapshotError) as error:
        with drift.open_drift_snapshots(
            repo, selection, scratch_parent=tmp_path,
            policy_sha="HEAD" if kind == "sha" else base,
            policy_paths=("missing.json",) if kind == "policy" else (),
            source_selection="scope.json" if kind == "selection" else None,
        ):
            pytest.fail("Incomplete input reached the consumer")
    assert error.value.exit_code == 2
    assert _state(repo) == before and not list(tmp_path.glob("wiki-drift-*"))


@pytest.mark.parametrize("mode", ["120000", "160000"])
def test_unmodified_link_or_submodule_in_policy_commit_is_refused(repo, mode):
    _write(repo, "src/a.py", "a = 1\n")
    base = _commit(repo, "base")
    selected = select_diff_range(repo, "HEAD..HEAD", source_root="src")
    oid = base if mode == "160000" else git(repo, "rev-parse", "HEAD:src/a.py")
    kind = "commit" if mode == "160000" else "blob"
    tree = _tree(repo, f"{mode} {kind} {oid}\tpolicy".encode())
    target = git(repo, "commit-tree", tree, "-m", "unsafe policy")
    with pytest.raises(drift.DriftSnapshotError, match="link, submodule"):
        with drift.open_drift_snapshots(repo, selected, policy_sha=target, policy_paths=("policy",)):
            pytest.fail("Untrusted policy entered the comparison")


def _with_entries(repo, *entries):
    """Add links and submodules to the index, without touching the file system."""
    for path, value in entries:
        if value is None:
            entry = f"160000,{'1' * 40},{path}"
        else:
            text = repo / ".git/link-text"
            text.write_text(value, encoding="utf-8")
            entry = "120000," + git(repo, "hash-object", "-w", "--no-filters", str(text)) + f",{path}"
        git(repo, "update-index", "--add", "--cacheinfo", entry)
    tree = git(repo, "write-tree")
    return git(repo, "commit-tree", tree, "-p", "HEAD", "-m", "links")


@contextmanager
def _linked(repo, base, head, **options):
    selected = select_diff_range(repo, f"{base}..{head}")
    with drift.open_drift_snapshots(
        repo, selected, policy_sha=base, allow_partial=True, allow_links=True, **options,
    ) as pair:
        yield pair


@pytest.mark.skipif(os.name == "nt", reason="Links need a POSIX file system")
def test_links_within_the_tree_are_reproduced_and_all_others_lead_nowhere(repo, tmp_path):
    secret = tmp_path / "secret.py"
    secret.write_text("leaked = 1\n")
    _write(repo, "lib/real.py", "real = 1\n")
    _write(repo, "app/main.py", "main = 1\n")
    base = _commit(repo, "base")
    inside = {"app/shared": "../lib", "app/chain": "shared/real.py", "app/dots": ".././lib/../lib/real.py",
              "app/broken.py": "nowhere.py"}
    outside = {"app/up.py": "../../secret.py", "app/absolute.py": str(secret), "app/etc": "/etc",
               "app/loop": "loop", "app/ring": "gnir", "app/gnir": "ring", "app/empty": "", "app/back": "home/../../secret.py",
               "app/home": "..", "app/through": "home/../x", "app/long": "x/" * 3000}
    inside["app/home"] = outside.pop("app/home")
    head = _with_entries(repo, *inside.items(), *outside.items())
    with _linked(repo, base, head) as pair:
        root = pair.head.root
        assert pair.head.links.keys() == inside.keys() | outside.keys() and not pair.base.links
        for path, target in inside.items():
            assert os.readlink(root / path) == target, path
        for path in outside:
            assert (root / path).is_symlink() and not (root / path).exists(), path
        for path in (*inside, *outside):
            assert Path(os.path.realpath(root / path)).is_relative_to(root), path
        assert (root / "app/chain").read_text() == "real = 1\n"
        # A link names an input that is there already. It adds none.
        assert set(pair.head.accepted.inventory.inventory) == {"lib/real.py", "app/main.py"}
        assert pair.changed_paths == inside.keys() | outside.keys()


@pytest.mark.skipif(os.name == "nt", reason="Links need a POSIX file system")
def test_another_spelling_cannot_lead_a_link_out_of_the_tree(repo):
    _write(repo, "deep/a.py", "a = 1\n")
    base = _commit(repo, "base")
    # By exact name, deep/b does not exist. A file system without case finds deep/B.
    head = _with_entries(repo, ("deep/B", ".."), ("deep/way", "b/../../outside.py"))
    with _linked(repo, base, head) as pair:
        assert os.readlink(pair.head.root / "deep/B") == ".."
        assert os.readlink(pair.head.root / "deep/way") == drift._DEAD_LINK


@pytest.mark.skipif(os.name == "nt", reason="Links need a POSIX file system")
def test_dead_link_leads_nowhere_whatever_names_the_tree_contains(repo):
    _write(repo, "a.py", "a = 1\n")
    _write(repo, drift._DEAD_LINK, "planted = 1\n")
    base = _commit(repo, "base")
    with _linked(repo, base, _with_entries(repo, ("out.py", "/etc/hosts"))) as pair:
        assert (pair.head.root / "out.py").is_symlink() and not (pair.head.root / "out.py").exists()


@pytest.mark.skipif(os.name == "nt", reason="Links need a POSIX file system")
def test_ignore_file_goes_with_its_directory(repo):
    _write(repo, "lib/a.py", "a = 1\n")
    _write(repo, "app/.gitignore", "*.log\n")
    _write(repo, "app/b.py", "b = 1\n")
    base = _commit(repo, "base")
    git(repo, "rm", "-q", "-r", "app")
    git(repo, "commit", "-q", "-m", "no directory any more")
    for entry in (("app", "lib"), ("app", None)):
        with _linked(repo, base, _with_entries(repo, entry)) as pair:
            assert set(pair.head.accepted.inventory.inventory) == {"lib/a.py"}
    _write(repo, "app", "now a file\n")
    with _linked(repo, base, _commit(repo, "a file instead")) as pair:
        assert set(pair.head.accepted.inventory.inventory) == {"lib/a.py"}


@pytest.mark.skipif(os.name == "nt", reason="Links need a POSIX file system")
@pytest.mark.parametrize("path", [
    ".llm-wiki", ".llm-wiki/team.json", SOURCE_SELECTION_PATH, ".LLM-WIKI", ".gitignore",
])
def test_link_in_place_of_a_control_is_refused(repo, path):
    _write(repo, "a.py", "a = 1\n")
    _write(repo, "elsewhere/team.json", "{}")
    base = _commit(repo, "base")
    linked = _with_entries(repo, (path, "elsewhere"))
    for ends in ((base, linked), (linked, linked)):
        with pytest.raises(drift.DriftSnapshotError):
            with _linked(repo, *ends):
                pytest.fail("A link replaced a control")


@pytest.mark.skipif(os.name == "nt", reason="Links need a POSIX file system")
def test_changed_link_in_the_private_copy_is_detected(repo):
    _write(repo, "a.py", "a = 1\n")
    _write(repo, "b.py", "b = 1\n")
    base = _commit(repo, "base")
    head = _with_entries(repo, ("c.py", "a.py"))
    with pytest.raises(drift.DriftSnapshotError):
        with _linked(repo, base, head) as pair:
            (pair.head.root / "c.py").unlink()
            (pair.head.root / "c.py").symlink_to("b.py")


def test_submodule_is_an_empty_directory_with_a_known_commit(repo):
    _write(repo, "a.py", "a = 1\n")
    base = _commit(repo, "base")
    head = _with_entries(repo, ("vendor/dep", None))
    with _linked(repo, base, head) as pair:
        assert pair.head.submodules == {"vendor/dep": "1" * 40}
        assert not list((pair.head.root / "vendor/dep").iterdir())
        assert pair.changed_paths == {"vendor/dep"}


def test_portable_collision_in_unchanged_tree_is_refused(repo):
    _write(repo, "file", "a\n")
    base = _commit(repo, "base")
    blob = git(repo, "rev-parse", "HEAD:file")
    tree = _tree(repo, *(f"100644 blob {blob}\t{name}".encode() for name in ("X.py", "x.py")))
    sha = git(repo, "commit-tree", tree, "-m", "collision")
    selected = select_diff_range(repo, f"{sha}..{sha}")
    with pytest.raises(drift.DriftSnapshotError, match="colliding"):
        with drift.open_drift_snapshots(repo, selected, policy_sha=base):
            pytest.fail("Unchanged colliding paths reached discovery")


@pytest.mark.parametrize("stage", ["during-capture", "during-comparison", "corrupt-wiki"])
def test_cleanup_after_interruption_or_integrity_failure(repo, tmp_path, stage, monkeypatch):
    _write(repo, "a.py", "class A: pass\n")
    _write(repo, "wiki/page.md", "kept\n")
    base = _commit(repo, "base")
    selected = select_diff_range(repo, "HEAD..HEAD")
    original_host = current_host()
    if stage == "during-capture":
        def interrupt(request):
            assert request.include_plugins is False
            raise KeyboardInterrupt
        monkeypatch.setattr(drift, "get_inventory_result", interrupt)
    before = _state(repo)
    expected = drift.DriftSnapshotError if stage == "corrupt-wiki" else KeyboardInterrupt
    with pytest.raises(expected):
        with drift.open_drift_snapshots(repo, selected, policy_sha=base, scratch_parent=tmp_path) as pair:
            assert stage != "during-capture"
            if stage == "during-comparison":
                raise KeyboardInterrupt
            wiki = pair.head.root / "wiki/page.md"
            wiki.chmod(0o600)
            wiki.write_text("changed\n")
    assert _state(repo) == before and not list(tmp_path.glob("wiki-drift-*"))
    assert current_host() is original_host


def test_reject_in_tree_scratch_and_helper_even_if_handle_claims_a_receipt(repo):
    _write(repo, "a.go", "package a\n")
    base = _commit(repo, "base")
    selected = select_diff_range(repo, "HEAD..HEAD")
    handle = PreparedHelperHandle("go", repo, "fake", repo, repo / "a.go", {})
    for scratch, handles in ((repo, ()), (None, (handle,))):
        with pytest.raises(drift.DriftSnapshotError, match="outside"):
            with drift.open_drift_snapshots(
                repo, selected, policy_sha=base, scratch_parent=scratch, trusted_helpers=handles,
            ):
                pytest.fail("Trusted resources must be independent")


@pytest.mark.parametrize("provider", [llm_wiki_cli, llm_wiki_engine])
def test_target_provider_is_rejected_before_capture(repo, monkeypatch, provider):
    _write(repo, "module.py", "pass\n")
    base = _commit(repo, "base")
    selected = select_diff_range(repo, "HEAD..HEAD")
    _write(repo, f"{provider.__name__}/__init__.py", "")
    monkeypatch.setattr(provider, "__file__", str(repo / provider.__name__ / "__init__.py"))
    monkeypatch.setattr(drift, "_Objects", _forbidden)
    with pytest.raises(drift.DriftSnapshotError, match="providers must be outside"):
        with drift.open_drift_snapshots(repo, selected, policy_sha=base):
            pytest.fail("An editable target package was trusted")


def test_analysis_capture_must_hash_the_loaded_engine(repo, monkeypatch, tmp_path):
    _write(repo, "module.py", "pass\n")
    base = _commit(repo, "base")
    selected = select_diff_range(repo, "HEAD..HEAD")
    sibling = tmp_path / "another-install" / "llm_wiki_engine"
    sibling.mkdir(parents=True)
    monkeypatch.setattr(drift.analysis_capture, "engine_package_root", lambda root: sibling)
    monkeypatch.setattr(drift, "_Objects", _forbidden)
    with pytest.raises(drift.DriftSnapshotError, match="capture roots"):
        with drift.open_drift_snapshots(repo, selected, policy_sha=base):
            pytest.fail("An unrelated sibling engine cannot attest the loaded engine")


@pytest.mark.parametrize("helper_inside", [False, True])
def test_target_nested_below_cache_must_remain_separate_from_helper(repo, monkeypatch, helper_inside):
    _write(repo, "module.py", "pass\n")
    base = _commit(repo, "base")
    selected = select_diff_range(repo, "HEAD..HEAD")
    cache = repo.parent
    root = repo if helper_inside else cache
    executable = root / "helper"
    executable.write_bytes(b"fixture")
    handle = PreparedHelperHandle("go", cache, "fake", root, executable, {"path": str(executable)})
    monkeypatch.setattr(drift, "validate_handle", _forbidden)
    with pytest.raises(drift.DriftSnapshotError, match="helper outside"):
        with drift.open_drift_snapshots(repo, selected, policy_sha=base, trusted_helpers=(handle,)):
            pytest.fail("Helper and checkout overlap")


def test_sha256_binary_preservation_and_materialization_limits(tmp_path, monkeypatch):
    git(tmp_path, "init", "-q", "--object-format=sha256")
    raw = bytes(range(256)) * 4
    (tmp_path / "asset.bin").write_bytes(raw)
    _write(tmp_path, "app.py", "pass\n")
    sha = _commit(tmp_path, "base")
    selected = select_diff_range(tmp_path, "HEAD..HEAD")
    git(tmp_path, "config", "core.fsyncObjectFiles", "true")
    monkeypatch.setattr(drift, "_MAX_ENTRIES", 2)
    monkeypatch.setattr(drift, "_MAX_OBJECT_BYTES", len(raw))
    monkeypatch.setattr(drift, "_BATCH_BYTES", 16)
    with drift.open_drift_snapshots(tmp_path, selected, policy_sha=sha) as pair:
        assert len(pair.head.sha) == 64
        assert (pair.base.root / "asset.bin").read_bytes() == raw
        assert pair.head.accepted.snapshot.all_source_paths == ("app.py",)
    monkeypatch.setattr(drift, "_MAX_OBJECT_BYTES", len(raw) - 1)
    with pytest.raises(drift.DriftSnapshotError, match="byte budget"):
        with drift.open_drift_snapshots(tmp_path, selected, policy_sha=sha):
            pytest.fail("Oversize object was silently dropped")
    monkeypatch.setattr(drift, "_MAX_ENTRIES", 1)
    with pytest.raises(drift.DriftSnapshotError, match="entry budget"):
        with drift.open_drift_snapshots(tmp_path, selected, policy_sha=sha):
            pytest.fail("Oversize tree was silently truncated")


@pytest.mark.parametrize("entries, size, error", [(4, 12, None), (3, 12, "entry"), (4, 11, "byte")])
def test_accepted_tree_budgets_include_external_context_and_controls(
    tmp_path, monkeypatch, entries, size, error,
):
    root = tmp_path / "source"
    original = {"src/app.py": b"pass", "outside": b"abcdef"}
    policy = {"src/.gitignore": b"#\n"}

    def blobs(contents):
        return {key: hashlib.sha256(f"blob {len(value)}\0".encode() + value).hexdigest()
                for key, value in contents.items()}

    for path, data in original.items():
        drift._write(root, path, data)
    monkeypatch.setattr(drift, "_MAX_ENTRIES", entries)
    monkeypatch.setattr(drift, "_MAX_BYTES", size)
    if error:
        with pytest.raises(drift.DriftSnapshotError, match=error + " budget"):
            drift._accepted_tree(root, blobs(original), set(policy), policy, blobs(policy))
    else:
        overlay, effective = drift._accepted_tree(root, blobs(original), set(policy), policy, blobs(policy))
        assert effective == blobs(original | policy)
        assert (overlay / "outside").read_bytes() == original["outside"]


def test_corrupt_blob_is_rejected_before_source_discovery(repo, monkeypatch):
    _write(repo, "app.py", "unique_value = 10\n")
    sha = _commit(repo, "base")
    selection = select_diff_range(repo, "HEAD..HEAD")
    original = drift._Objects._batch

    def corrupt(self, mode, ids):
        return original(self, mode, ids).replace(b"unique_value = 10", b"unique_value = 20")

    monkeypatch.setattr(drift._Objects, "_batch", corrupt)
    monkeypatch.setattr(drift, "build_source_snapshot", _forbidden)
    with pytest.raises(drift.DriftSnapshotError, match="identity verification"):
        with drift.open_drift_snapshots(repo, selection, policy_sha=sha):
            pytest.fail("Corrupt blob reached analysis")


def _prepared_handles(parent, node):
    """Create fixture receipt bytes using the helper owner's synthetic builders."""
    for language, build in (("go", _native_build), ("typescript", _typescript_build)):
        cache = parent / language / "llm-wiki-extractors"
        stage = cache / language / "fixture"
        stage.mkdir(parents=True)
        manifest = build(language, stage, _profile(language, cache, parent), parent)
        root = stage / "artifact"
        path = helper_cache._artifact_path(language, root)
        manifest.update(path=str(path), root=str(root))
        runtime = {"node": str(node)} if language == "typescript" else {}
        handle = PreparedHelperHandle(language, cache, stage.name, root, path, manifest, runtime)
        assert helper_cache.validate_handle(handle)
        yield handle


class _PreparedHost(_StrictHost):
    """Exercise real adapter and receipt checks without launching synthetic binaries."""

    def __init__(self, scratch, go, ts, node):
        super().__init__(scratch)
        self.go, self.ts, self.node = go, ts, node

    def run(self, args, **options):
        if args[0] not in {str(self.go.path), str(self.node)}:
            return super().run(args, **options)
        assert Path(options["cwd"]).is_relative_to(self.scratch)
        assert "LLM_WIKI_CACHE_DIR" not in options["env"]
        if args == [str(self.node), "--version"]:
            return subprocess.CompletedProcess(args, 0, "v24.18.0\n", "")
        if args[0] == str(self.node):
            source_root = Path(args[args.index("--src-dir") + 1])
            tree = Path(options["cwd"]) / source_root.relative_to(options["cwd"]).parts[0]
            assert args[1:5] == [
                "--permission", f"--allow-fs-read={tree}", f"--allow-fs-read={self.ts.root}",
                str(self.ts.root / "extract.js"),
            ]
            schema, source = "typescript", args[args.index("--only-files") + 1]
        else:
            schema, source = "native", "module.go"
        assert source in args and "--diagnostics-v1" in args
        return subprocess.CompletedProcess(args, 0, json.dumps({
            "schema_version": f"llm-wiki-{schema}-diagnostics/v1",
            "language": "go" if schema == "native" else "typescript",
            "outcomes": {source: {"extraction_state": "extracted", "reason": "inventory-entry",
                                  "failure_scope": "file"}},
            "inventory": {source: {"classes": [], "functions": [{"name": "F"}]}},
        }), "")


def test_accepted_overlay_preserves_sibling_declarations_without_broadening_node_access(repo, tmp_path):
    _write(repo, "packages/api/index.ts", 'export * from "../shared/types";\n')
    _write(repo, "packages/shared/types.ts", "export interface Account {}\n")
    _write(repo, "packages/api/.gitignore", "# original\n")
    sha = _commit(repo, "base")
    _write(repo, "packages/api/.gitignore", "# comment only\n")
    _commit(repo, "comment only")
    _write(repo, "packages/shared/types.ts", "export interface Dirty {}\n")
    selected = select_diff_range(repo, "HEAD~..HEAD", source_root="packages/api")
    node = tmp_path / "node"
    node.write_bytes(b"runtime")
    go, ts = tuple(_prepared_handles(tmp_path / "stores", node))
    scratch = tmp_path / "scratch"
    _write(scratch, "ambient.ts", "export interface Outside {}\n")
    with using_host(_PreparedHost(scratch, go, ts, node)), drift.open_drift_snapshots(
        repo, selected, policy_sha=sha, trusted_helpers=(ts,), scratch_parent=scratch,
    ) as pair:
        for endpoint in (pair.base, pair.head):
            for view in (endpoint.accepted, endpoint.proposed):
                source = view.snapshot.root
                assert view.snapshot.all_source_paths == ("index.ts",)
                assert (source.parent / "shared/types.ts").read_text() == "export interface Account {}\n"
                assert not (scratch / "ambient.ts").is_relative_to(source.parent.parent)
        assert (pair.head.accepted.snapshot.root / ".gitignore").read_text() == "# original\n"
        assert (pair.head.proposed.snapshot.root / ".gitignore").read_text() == "# comment only\n"


def test_mixed_prepared_stores_and_node_binary_are_bound_for_the_entire_comparison(
    repo, tmp_path, monkeypatch,
):
    _write(repo, "app.ts", "export function F() {}\n")
    _write(repo, "module.go", "package demo\nfunc F() {}\n")
    sha = _commit(repo, "base")
    selected = select_diff_range(repo, "HEAD..HEAD")
    node = tmp_path / "node"
    node.write_bytes(b"runtime-one")
    stores = tmp_path / "stores"
    go, ts = tuple(_prepared_handles(stores, node))
    assert go.cache_root.parent != ts.cache_root.parent
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    before = _state(stores)
    _protect(monkeypatch)
    monkeypatch.setenv("LLM_WIKI_CACHE_DIR", str(repo))
    host = _PreparedHost(scratch, go, ts, node)

    def compare():
        return drift.open_drift_snapshots(
            repo, selected, policy_sha=sha, trusted_helpers=(go, ts), scratch_parent=scratch,
        )

    with using_host(host):
        with compare() as pair:
            original_provider = pair.provider
            original_profile = pair.head.profile
            assert pair.helpers == {h.language: h.receipt["artifact_fingerprint"] for h in (go, ts)}
            for endpoint in (pair.base, pair.head):
                assert endpoint.helpers == pair.helpers
                assert isinstance(endpoint.helpers, MappingProxyType)
                result = endpoint.accepted.inventory
                assert set(result.inventory) == {"app.ts", "module.go"}
                assert result.analysis_components is not None
                assert {"llm-wiki/extractor/typescript", "llm-wiki/extractor/go"} <= result.analysis_components.keys()
        with pytest.raises(drift.DriftSnapshotError, match="Node executable changed"):
            with compare() as pair:
                assert pair.provider == original_provider
                assert pair.head.profile == original_profile
                node.write_bytes(b"runtime-two")  # Same length and identical --version response.
        with compare() as pair:
            assert pair.provider != original_provider
            assert pair.head.profile != original_profile
            assert pair.helpers["typescript"] == ts.receipt["artifact_fingerprint"]
    assert _state(stores) == before and not list(scratch.iterdir())

import os
import subprocess
from dataclasses import FrozenInstanceError

import pytest

from llm_wiki_cli.services import change_selection
from llm_wiki_cli.services.change_selection import parse_diff_range, select_diff_range
from tests.test_change_selection import git


def _commit(repository, message):
    git(repository, "add", "-A")
    git(repository, "commit", "-qm", message)
    return git(repository, "rev-parse", "HEAD")


def _write(repository, path, text):
    destination = repository / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Git stores these bytes, so a Windows checkout must not turn them into CRLF.
    destination.write_bytes(text.encode("utf-8"))


def _tree(repository, *entries: bytes) -> str:
    return subprocess.run(
        ["git", "mktree", "-z"],
        cwd=repository,
        input=b"\0".join(entries) + b"\0",
        capture_output=True,
        check=True,
    ).stdout.strip().decode("ascii")


def _entry(change):
    return tuple(
        (side.path, side.source_path) if side else None
        for side in (change.before, change.after)
    )


@pytest.mark.parametrize(
    "diff",
    [None, "", "HEAD", "..HEAD", "HEAD..", "A...B", "A..B..C",
     "A..-B", "^A..B", "A^!..B", "A^@..B", "A^-..B", "A^{tree}..B",
     "A:path..B", "A@{1}..B", "A/.hidden..B", "A//B..HEAD", "A.lock..B",
     "A ..B", "A..B\n", "A\0..B"],
)
def test_invalid_diff_syntax_fails_before_git(tmp_path, monkeypatch, diff):
    def unexpected_git(*args, **kwargs):
        pytest.fail("Malformed range reached Git")

    monkeypatch.setattr(change_selection, "_range_git", unexpected_git)
    with pytest.raises(ValueError, match="explicit"):
        select_diff_range(tmp_path, diff)


def test_divergent_endpoints_and_pinned_symbolic_refs(tmp_path, monkeypatch):
    git(tmp_path, "init", "-q")
    _write(tmp_path, "src/shared.py", "common\n")
    fork = _commit(tmp_path, "common")
    _write(tmp_path, "src/base only.py", "base\n")
    base = _commit(tmp_path, "base")
    git(tmp_path, "tag", "-am", "base", "base-tag", base)
    git(tmp_path, "switch", "--detach", fork)
    _write(tmp_path, "src/head only.py", "head\n")
    head = _commit(tmp_path, "head")
    git(tmp_path, "tag", "head-ref", head)
    assert git(tmp_path, "merge-base", base, head) == fork
    assert git(tmp_path, "diff", "--name-only", f"{base}...{head}") == "src/head only.py"
    assert parse_diff_range("base-tag^{}..HEAD~0") == ("base-tag^{}", "HEAD~0")

    original_git = change_selection._range_git
    calls = []

    def move_head(repository, *arguments, **kwargs):
        calls.append(arguments)
        if arguments[0] == "diff-tree":
            git(tmp_path, "update-ref", "refs/tags/head-ref", fork)
        return original_git(repository, *arguments, **kwargs)

    monkeypatch.setattr(change_selection, "_range_git", move_head)
    selected = select_diff_range(tmp_path, "base-tag^{}..head-ref", source_root="src")
    assert (selected.base_sha, selected.head_sha) == (base, head)
    assert calls[:2] == [
        ("rev-parse", "--verify", "--end-of-options", "base-tag^{}^{commit}"),
        ("rev-parse", "--verify", "--end-of-options", "head-ref^{commit}"),
    ]
    assert len(calls) == 3 and calls[2][-3:] == (base, head, "--")
    assert {change.status: _entry(change) for change in selected.changes} == {
        "A": (None, ("src/head only.py", "head only.py")),
        "D": (("src/base only.py", "base only.py"), None),
    }
    with pytest.raises(FrozenInstanceError):
        setattr(selected, "head_sha", fork)


def test_comparison_from_a_subdirectory_ignores_the_host_null_device_name(tmp_path, monkeypatch):
    git(tmp_path, "init", "-q")
    _write(tmp_path, "src/app.py", "before\n")
    base = _commit(tmp_path, "base")
    _write(tmp_path, "src/app.py", "after\n")
    head = _commit(tmp_path, "head")
    # Windows names the null device with a relative path.
    monkeypatch.setattr(os, "devnull", "nul")
    selected = select_diff_range(tmp_path / "src", f"{base}..{head}", source_root="src")
    assert [change.status for change in selected.changes] == ["M"]


def test_rename_type_and_selection_controls_on_both_sides(tmp_path):
    git(tmp_path, "init", "-q")
    for path, text in {
        "src/out.py": "move out\n",
        "outside/in.py": "move in\n",
        "outside/config.json": "move control\n",
        "src/remove.py": "removed\n",
        "src/mode.sh": "exit 0\n",
        "src/changing.py": "ordinary file\n",
        "src/edit then move.py": "old text\n",
        ".gitignore": "# baseline\n",
        ".llm-wiki/source-selection.json": "{}\n",
    }.items():
        _write(tmp_path, path, text)
    base = _commit(tmp_path, "base")
    for old, new in [
        ("src/out.py", "outside/out.py"),
        ("outside/in.py", "src/moved in.py"),
        ("outside/config.json", "src/.llm-wiki/source-selection.json"),
    ]:
        (tmp_path / new).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / old).rename(tmp_path / new)
    (tmp_path / "src/remove.py").unlink()
    (tmp_path / "src/edit then move.py").unlink()
    (tmp_path / ".llm-wiki/source-selection.json").unlink()
    _write(tmp_path, "src/added.py", "added\n")
    _write(tmp_path, "outside/edited-and-moved.py", "completely different text\n")
    _write(tmp_path, "src-sibling/prefix.py", "outside the scope\n")
    _write(tmp_path, ".gitignore", "# candidate\n")
    _write(tmp_path, "src/nested/.gitignore", "# nested\n")
    # An index entry gives identical fixtures on hosts where user symlinks are disabled.
    blob = git(tmp_path, "rev-parse", f"{base}:src/changing.py")
    git(tmp_path, "add", "-A")
    git(tmp_path, "update-index", "--cacheinfo", f"120000,{blob},src/changing.py")
    git(tmp_path, "update-index", "--chmod=+x", "src/mode.sh")
    git(tmp_path, "commit", "-qm", "head")
    head = git(tmp_path, "rev-parse", "HEAD")
    # A local user preference must not remove renames or make the diff relative.
    git(tmp_path, "config", "diff.renames", "false")
    git(tmp_path, "config", "diff.relative", "true")
    selected = select_diff_range(
        tmp_path / "src", f"{base}..{head}", source_root="src",
        selection_controls=["outside/config.json"],
    )

    by_path = {}
    for change in selected.changes:
        side = change.after or change.before
        assert side is not None
        by_path[side.path] = change
    assert by_path["outside/out.py"].status == by_path["src/moved in.py"].status == "R"
    assert _entry(by_path["outside/out.py"]) == (
        ("src/out.py", "out.py"), ("outside/out.py", None)
    )
    assert _entry(by_path["src/moved in.py"]) == (
        ("outside/in.py", None), ("src/moved in.py", "moved in.py")
    )
    assert _entry(by_path["src-sibling/prefix.py"]) == (None, ("src-sibling/prefix.py", None))
    assert _entry(by_path["src/added.py"]) == (None, ("src/added.py", "added.py"))
    assert _entry(by_path["src/remove.py"]) == (("src/remove.py", "remove.py"), None)
    assert by_path["src/edit then move.py"].status == "D"
    assert by_path["outside/edited-and-moved.py"].status == "A"
    changed_type = by_path["src/changing.py"]
    assert changed_type.status == "T"
    assert changed_type.before is not None and changed_type.after is not None
    assert (changed_type.before.mode, changed_type.after.mode) == ("100644", "120000")
    assert changed_type.before.object_id == changed_type.after.object_id == blob
    changed_mode = by_path["src/mode.sh"]
    assert changed_mode.status == "M"
    assert changed_mode.before is not None and changed_mode.after is not None
    assert (changed_mode.before.mode, changed_mode.after.mode) == ("100644", "100755")
    moved_control = by_path["src/.llm-wiki/source-selection.json"]
    assert moved_control.status == "R"
    assert moved_control.before is not None and moved_control.after is not None
    assert moved_control.before.selection_control and moved_control.after.selection_control
    for side in (
        by_path[".llm-wiki/source-selection.json"].before,
        by_path[".gitignore"].after,
        by_path["src/nested/.gitignore"].after,
    ):
        assert side is not None and side.selection_control
    assert selected.selection_boundary_changed


def test_source_root_can_disappear_from_both_candidate_and_working_tree(tmp_path):
    git(tmp_path, "init", "-q")
    _write(tmp_path, "src/was here.py", "old code\n")
    base = _commit(tmp_path, "base")
    (tmp_path / "src/was here.py").unlink()
    (tmp_path / "src").rmdir()
    _write(tmp_path, "src", "candidate replaced the directory with a file\n")
    _commit(tmp_path, "head")
    selected = select_diff_range(tmp_path, f"{base}..HEAD", source_root="src")
    assert {change.status: _entry(change) for change in selected.changes} == {
        "A": (None, ("src", ".")),
        "D": (("src/was here.py", "was here.py"), None),
    }
    reversed_range = select_diff_range(tmp_path, f"HEAD..{base}", source_root="src")
    assert {change.status: _entry(change) for change in reversed_range.changes} == {
        "A": (None, ("src/was here.py", "was here.py")),
        "D": (("src", "."), None),
    }


def test_missing_and_ambiguous_endpoints_and_shallow_history(tmp_path):
    origin = tmp_path / "fixture"
    local = tmp_path / "shallow"
    for repository in (origin, local):
        repository.mkdir()
        git(repository, "init", "-q")
    _write(origin, "app.py", "base\n")
    base = _commit(origin, "base")
    _write(origin, "app.py", "head\n")
    head = _commit(origin, "head")
    git(origin, "update-ref", "refs/duplicate", base)
    git(origin, "tag", "duplicate", head)
    git(origin, "config", "core.warnAmbiguousRefs", "false")
    with pytest.raises(ValueError, match="base .*unambiguous local commit"):
        select_diff_range(origin, "duplicate..HEAD")
    blob = git(origin, "rev-parse", "HEAD:app.py")
    with pytest.raises(ValueError, match="head .*unambiguous local commit"):
        select_diff_range(origin, f"HEAD..{blob}")

    git(local, "fetch", "--depth=1", "--no-tags", str(origin), head)
    git(local, "switch", "--detach", "FETCH_HEAD")
    assert git(local, "remote") == ""
    assert git(local, "rev-parse", "--is-shallow-repository") == "true"
    for unavailable in (base, "HEAD^", "missing"):
        with pytest.raises(ValueError, match="base .*unambiguous local commit"):
            select_diff_range(local, f"{unavailable}..HEAD")
    assert select_diff_range(local, f"HEAD..{head}").changes == ()


def test_selection_ignores_replace_refs_and_leaves_dirty_state_untouched(tmp_path, monkeypatch):
    git(tmp_path, "init", "-q")
    _write(tmp_path, ".gitattributes", "*.py diff=fixture\n")
    _write(tmp_path, "app.py", "base\n")
    base = _commit(tmp_path, "base")
    _write(tmp_path, "app.py", "head\n")
    head = _commit(tmp_path, "head")
    git(tmp_path, "replace", base, head)
    assert git(tmp_path, "show", f"{base}:app.py") == "head"
    _write(tmp_path, "app.py", "staged\n")
    git(tmp_path, "add", "app.py")
    _write(tmp_path, "app.py", "dirty\n")
    _write(tmp_path, "untracked.py", "not committed\n")
    index = tmp_path / ".git/index"
    initial_index = index.read_bytes()
    sentinel = tmp_path / "called"
    for setting in ("diff.external", "diff.fixture.textconv", "core.fsmonitor"):
        git(tmp_path, "config", setting, "echo called > called")
    monkeypatch.setenv("GIT_INDEX_FILE", str(tmp_path / "untracked-index"))
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "nonexistent-git-directory"))
    selected = select_diff_range(tmp_path, f"{base}..{head}")
    change, = selected.changes
    assert change.status == "M"
    assert change.before is not None and change.after is not None
    assert change.before.object_id != change.after.object_id
    assert not sentinel.exists()
    assert index.read_bytes() == initial_index
    assert (tmp_path / "app.py").read_text() == "dirty\n"
    assert (tmp_path / "untracked.py").read_text() == "not committed\n"
    assert not (tmp_path / "untracked-index").exists()


@pytest.mark.parametrize("filename", [b"unsafe\\path.py", b"unsafe\nname.py", b"invalid-\xff.py"])
def test_unsafe_git_paths_fail_even_outside_requested_source_root(tmp_path, filename):
    git(tmp_path, "init", "-q")
    _write(tmp_path, "app.py", "base\n")
    base = _commit(tmp_path, "base")
    blob = git(tmp_path, "rev-parse", "HEAD:app.py").encode("ascii")
    tree = _tree(tmp_path, b"100644 blob " + blob + b"\t" + filename)
    head = git(tmp_path, "commit-tree", tree, "-p", base, "-m", "unsafe path")
    with pytest.raises(ValueError, match="unsafe repository-relative path|not valid UTF-8"):
        select_diff_range(tmp_path, f"{base}..{head}", source_root="safe")


@pytest.mark.parametrize("component", [".g\u200cit", ".gi\ufefft", "\u206a.G\u202bIT"])
def test_hfs_git_alias_rejected_on_either_rename_side_and_scope_inputs(tmp_path, component):
    git(tmp_path, "init", "-q")
    _write(tmp_path, "app.py", "base\n")
    base = _commit(tmp_path, "base")
    blob = git(tmp_path, "rev-parse", "HEAD:app.py")
    leaf = _tree(tmp_path, f"100644 blob {blob}\tapp.py".encode())
    nested = _tree(tmp_path, f"040000 tree {leaf}\t{component}".encode())
    tree = _tree(tmp_path, f"040000 tree {nested}\toutside".encode())
    head = git(tmp_path, "commit-tree", tree, "-p", base, "-m", "metadata alias")
    assert git(tmp_path, "diff-tree", "-r", "--no-commit-id", "--name-status",
               "--find-renames=100%", base, head).startswith("R100")
    for diff in (f"{base}..{head}", f"{head}..{base}"):
        with pytest.raises(ValueError, match="unsafe repository-relative path"):
            select_diff_range(tmp_path, diff, source_root="safe")
    with pytest.raises(ValueError, match="unsafe repository-relative path"):
        select_diff_range(tmp_path, f"{base}..{base}", source_root=f"outside/{component}")
    with pytest.raises(ValueError, match="unsafe repository-relative path"):
        select_diff_range(
            tmp_path, f"{base}..{base}", selection_controls=[f"outside/{component}/control.json"]
        )


def test_hfs_ignorable_character_in_ordinary_name_is_preserved(tmp_path):
    git(tmp_path, "init", "-q")
    _write(tmp_path, "app.py", "base\n")
    base = _commit(tmp_path, "base")
    blob = git(tmp_path, "rev-parse", "HEAD:app.py")
    filename = "نامه\u200cها.py"
    leaf = _tree(tmp_path, f"100644 blob {blob}\t{filename}".encode())
    tree = _tree(tmp_path, f"040000 tree {leaf}\t資料".encode())
    head = git(tmp_path, "commit-tree", tree, "-p", base, "-m", "ordinary Unicode")
    (change,) = select_diff_range(tmp_path, f"{base}..{head}", source_root="資料").changes
    assert change.status == "R"
    assert _entry(change) == (("app.py", None), (f"資料/{filename}", filename))


def test_git_range_with_tmpdir_absent(tmp_path, monkeypatch):
    git(tmp_path, "init", "-q")
    _write(tmp_path, "app.py", "base\n")
    base = _commit(tmp_path, "base")
    monkeypatch.delenv("TMPDIR", raising=False)
    assert select_diff_range(tmp_path, f"{base}..HEAD").changes == ()


def test_deprecated_fsync_config_still_requires_unambiguous_refs(tmp_path):
    git(tmp_path, "init", "-q")
    _write(tmp_path, "app.py", "base\n")
    base = _commit(tmp_path, "base")
    git(tmp_path, "config", "core.fsyncObjectFiles", "true")
    assert select_diff_range(tmp_path, f"{base}..HEAD").changes == ()
    git(tmp_path, "update-ref", "refs/duplicate", base)
    git(tmp_path, "tag", "duplicate", base)
    with pytest.raises(ValueError, match="base .*unambiguous local commit"):
        select_diff_range(tmp_path, "duplicate..HEAD")


def test_other_git_diagnostics_fail_even_with_deprecated_fsync_warning(tmp_path, monkeypatch):
    git(tmp_path, "init", "-q")
    _write(tmp_path, "app.py", "base\n")
    base = _commit(tmp_path, "base")
    git(tmp_path, "config", "core.fsyncObjectFiles", "true")
    run = subprocess.run

    def report_unexpected_diagnostic(*args, **kwargs):
        result = run(*args, **kwargs)
        result.stderr += b"warning: unexpected diagnostic\n"
        return result

    monkeypatch.setattr(subprocess, "run", report_unexpected_diagnostic)
    with pytest.raises(ValueError, match="unexpected diagnostic"):
        select_diff_range(tmp_path, f"{base}..HEAD")


def test_sha256_range_uses_full_object_ids(tmp_path):
    try:
        git(tmp_path, "init", "-q", "--object-format=sha256")
    except subprocess.CalledProcessError:
        pytest.skip("Git does not support SHA-256 repositories")
    _write(tmp_path, "app.py", "before\n")
    base = _commit(tmp_path, "base")
    _write(tmp_path, "app.py", "after\n")
    head = _commit(tmp_path, "head")
    selected = select_diff_range(tmp_path, f"{base[:12]}..HEAD")
    assert (selected.base_sha, selected.head_sha) == (base, head)
    (change,) = selected.changes
    assert change.before is not None and change.after is not None
    assert len(change.before.object_id) == len(change.after.object_id) == 64

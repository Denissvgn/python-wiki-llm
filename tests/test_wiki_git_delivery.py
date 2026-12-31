"""Git handoff inspects complete required native artifacts without changing policy."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import tracemalloc
import zlib

import pytest

from llm_wiki_cli.cli import main
from llm_wiki_cli.services import wiki_git_delivery as delivery
from llm_wiki_engine.host import Host, using_host
from llm_wiki_engine.knowledge_governance import GOVERNANCE_FILENAME
from llm_wiki_engine.knowledge_loader import (
    KnowledgeStateLoadError,
    load_knowledge_state,
)
from llm_wiki_engine.knowledge_model import KnowledgeLoadState
from llm_wiki_engine.knowledge_storage import GIT_FAILURE_BYTES, GIT_WARNING_BYTES, KnowledgeStorageError
from llm_wiki_engine.maintenance_protocol import ADOPTION_FILENAME
from llm_wiki_engine.paths import shell_quote
from llm_wiki_engine.knowledge_storage_lifecycle import _committed_inputs, migrate_knowledge_storage
from llm_wiki_cli.services.wiki_git_policy import (
    classify_wiki_git_policy,
    WikiGitDisposition,
)
from tests.test_snapshot_query_validation import (
    STORAGE_FORMATS,
    _committed_snapshot,
    _history_snapshot,
)
from tests.knowledge_fixtures import one_module_two_entities_fixture


def git(root, *args, data=None):
    result = subprocess.run(
        ["git", "-C", str(root), *args], input=data, capture_output=True
    )
    assert result.returncode == 0, (
        args, result.returncode, result.stdout[-2048:], result.stderr[-2048:]
    )
    return result.stdout


def project(tmp_path, monkeypatch, storage_format="packed-v4-deflate"):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "-c", "core.longpaths=true", "init", "-q")
    # Packed native object names can exceed Windows Git limits under CI temp roots.
    # This is an isolated fixture prerequisite, not a global or product policy change.
    git(root, "config", "core.longpaths", "true")
    git(root, "config", "core.autocrlf", "false")
    git(root, "config", "user.email", "delivery@example.invalid")
    git(root, "config", "user.name", "Git Delivery")
    wiki = root / "wiki"
    wiki.mkdir()
    _history_snapshot(wiki, storage_format)
    for relative, content in one_module_two_entities_fixture().assets.items():
        target = wiki / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    monkeypatch.chdir(root)
    return root, wiki


def _after_the_objects(monkeypatch, change):
    """Let something change right after the staged objects have been compared."""
    original = delivery._read_blobs

    def read(*args, **kwargs):
        original(*args, **kwargs)
        change()

    monkeypatch.setattr(delivery, "_read_blobs", read)


def hashes(root):
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in root.rglob("*")
        if p.is_file()
    }


@pytest.mark.parametrize("storage_format", STORAGE_FORMATS)
def test_every_native_format_is_git_eligible_and_stages_completely(
    tmp_path, monkeypatch, storage_format
):
    root, wiki = project(tmp_path, monkeypatch, storage_format)
    assert git(root, "config", "--bool", "core.longpaths").strip() == b"true"
    assert git(root, "config", "--bool", "core.autocrlf").strip() == b"false"
    before = hashes(root)
    result = delivery.inspect_wiki_git_delivery(wiki)
    assert result["ok"] and result["delivery_state"] == "git-eligible"
    assert result["required_files"] > 3 and result["ignored_files"] == 0
    assert result["staged"]["status"] == "not-checked"
    assert hashes(root) == before
    missing = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not missing["ok"] and missing["staged"]["status"] == "incomplete"
    assert missing["staged"]["missing"] == result["required_files"]
    assert hashes(root) == before
    git(root, "add", "--", "wiki")
    before = hashes(root)
    staged = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert staged["ok"] and staged["staged"]["status"] == "complete"
    assert hashes(root) == before


@pytest.mark.parametrize(
    "rule",
    (
        "*.zip\n",
        "wiki/.llm-wiki-knowledge/index-pages/\n",
        f"wiki/{GOVERNANCE_FILENAME}\n",
    ),
)
def test_mixed_native_descendants_override_the_incomplete_root_probe(
    tmp_path, monkeypatch, rule
):
    root, wiki = project(tmp_path, monkeypatch)
    (root / ".gitignore").write_text(rule)
    assert classify_wiki_git_policy(wiki).disposition is WikiGitDisposition.INCLUDED
    before = hashes(root)
    result = delivery.inspect_wiki_git_delivery(wiki)
    assert result["ok"] and result["delivery_state"] == "mixed"
    assert result["ignored_files"] > 0 and result["eligible_files"] > 0
    assert result["ignored_samples"]
    assert hashes(root) == before
    git(root, "add", "--", "wiki", ".gitignore")
    staged = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not staged["ok"] and staged["staged"]["missing"] > 0


def test_intentionally_local_only_wiki_remains_valid_without_git_handoff(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    (root / ".gitignore").write_text("wiki/\n")
    result = delivery.inspect_wiki_git_delivery(wiki)
    assert result["ok"] and result["delivery_state"] == "local-only"
    assert result["ignored_files"] == result["required_files"]
    assert not delivery.inspect_wiki_git_delivery(wiki, staged=True)["ok"]


def test_manifest_catalog_objects_are_part_of_delivery(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    migrate_knowledge_storage(wiki, to="indexed-v6", recovery_dir=tmp_path / "recovery")
    (root / ".gitignore").write_text("wiki/.llm-wiki-manifest/objects/\n")
    result = delivery.inspect_wiki_git_delivery(wiki)
    assert result["delivery_state"] == "mixed"
    assert any(".llm-wiki-manifest/objects/" in p for p in result["ignored_samples"])


def test_staged_native_bytes_must_match_the_current_commitments(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    relative = next(wiki.rglob("*.zip")).relative_to(root).as_posix()
    identity = (
        git(root, "hash-object", "-w", "--stdin", data=b"wrong native bytes\n")
        .decode()
        .strip()
    )
    git(root, "update-index", "--cacheinfo", "100644", identity, relative)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["staged"]["mismatched"] == 1
    assert relative in result["staged"]["mismatched_samples"]


def test_markdown_git_newline_normalization_preserves_delivery(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    page = wiki / "entities/User.md"
    page.write_bytes(page.read_bytes().replace(b"\n", b"\r\n"))
    (root / ".gitattributes").write_text("*.md text eol=lf\n")
    git(root, "add", "--", "wiki", ".gitattributes")
    assert delivery.inspect_wiki_git_delivery(wiki, staged=True)["ok"]


@pytest.mark.parametrize("path, delivered", [("wiki/entities/User.md", True), ("wiki/.llm-wiki-knowledge.json", False)])
def test_only_a_page_can_have_other_line_endings_in_git(tmp_path, monkeypatch, path, delivered):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    content = (root / path).read_bytes()
    assert b"\n" in content and b"\r" not in content
    identity = git(root, "hash-object", "-w", "--stdin", data=content.replace(b"\n", b"\r\n"))
    git(root, "update-index", "--cacheinfo", "100644", identity.decode().strip(), path)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert result["ok"] is delivered
    assert result["staged"]["mismatched_samples"] == ([] if delivered else [path])


def test_file_that_a_filter_changed_on_its_way_into_git_is_found(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    asset = "wiki/" + min(one_module_two_entities_fixture().assets)
    (root / ".gitattributes").write_text(f"{asset} filter=probe\n")
    git(root, "config", "filter.probe.clean", "echo changed")
    git(root, "add", "--", "wiki")
    assert git(root, "cat-file", "blob", ":" + asset) == b"changed\n"
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["staged"]["mismatched_samples"] == [asset]


def test_effective_global_excludes_are_honored_and_git_redirection_is_discarded(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    excludes = tmp_path / "excludes"
    excludes.write_text("*.zip\n")
    config = tmp_path / "globalconfig"
    git(root, "config", "--file", str(config), "core.excludesFile", str(excludes))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_INDEX_FILE", str(tmp_path / "other-index"))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "core.excludesFile")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "/dev/null")
    assert delivery.inspect_wiki_git_delivery(wiki)["delivery_state"] == "mixed"


def test_changed_index_during_delivery_is_indeterminate(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    _after_the_objects(monkeypatch, lambda: git(root, "update-index", "--force-remove", "--", "wiki/index.md"))
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["delivery_state"] == "indeterminate"
    assert result["reason"] == "git-delivery-mutation"


def test_command_exposes_advisory_state_and_explicit_staged_gate(
    tmp_path, monkeypatch, capsys
):
    root, wiki = project(tmp_path, monkeypatch)
    (root / ".gitignore").write_text("*.zip\n")
    monkeypatch.setattr(
        sys, "argv", ["llm-wiki", "knowledge", "git-check", "--wiki-dir", "wiki"]
    )
    main()
    assert json.loads(capsys.readouterr().out)["delivery_state"] == "mixed"
    with pytest.raises(SystemExit) as caught:
        monkeypatch.setattr(
            sys,
            "argv",
            ["llm-wiki", "knowledge", "git-check", "--wiki-dir", "wiki", "--staged"],
        )
        main()
    assert caught.value.code == 1
    assert json.loads(capsys.readouterr().out)["staged"]["status"] == "incomplete"


def test_referenced_asset_is_required_but_unreferenced_cache_is_not(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch, "v1")
    cache = wiki / "unused.zip"
    cache.write_bytes(b"not part of the snapshot")
    (root / ".gitignore").write_text("unused.zip\n")
    assert delivery.inspect_wiki_git_delivery(wiki)["delivery_state"] == "git-eligible"
    asset = next(iter(one_module_two_entities_fixture().assets))
    (root / ".gitignore").write_text(f"unused.zip\nwiki/{asset}\n")
    result = delivery.inspect_wiki_git_delivery(wiki)
    assert result["delivery_state"] == "mixed"
    assert result["ignored_samples"] == [f"wiki/{asset}"]
    git(root, "add", "--", "wiki")
    staged = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not staged["ok"] and staged["staged"]["missing_samples"] == [f"wiki/{asset}"]
    (wiki / asset).unlink()
    assert delivery.inspect_wiki_git_delivery(wiki)["delivery_state"] == "indeterminate"


def test_new_ignore_policy_blocks_even_an_already_tracked_complete_snapshot(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    (root / ".gitignore").write_text("*.zip\n")
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert result["delivery_state"] == "mixed"
    assert result["staged"]["status"] == "complete" and not result["ok"]


def test_symlink_index_entry_cannot_deliver_a_native_object(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    path = next(wiki.rglob("*.zip")).relative_to(root).as_posix()
    identity = (
        git(root, "hash-object", "-w", "--stdin", data=b"elsewhere").decode().strip()
    )
    git(root, "update-index", "--cacheinfo", "120000", identity, path)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["staged"]["mismatched_samples"] == [path]


def test_promisor_repository_fails_closed_before_requesting_objects(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    git(root, "config", "remote.origin.promisor", "true")

    def forbidden(*args, **kwargs):
        pytest.fail("partial repository must never request missing Git objects")

    monkeypatch.setattr(delivery, "_read_blobs", forbidden)
    before = hashes(root)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert result["delivery_state"] == "indeterminate" and not result["ok"]
    assert hashes(root) == before


def test_included_promisor_configuration_cannot_trigger_a_lazy_fetch(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    included = tmp_path / "partial-config"
    included.write_text('[remote "origin"]\n promisor = true\n')
    git(root, "config", "include.path", str(included))

    def forbidden(*args, **kwargs):
        pytest.fail(
            "included partial-clone configuration must be checked before object access"
        )

    monkeypatch.setattr(delivery, "_read_blobs", forbidden)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert result["delivery_state"] == "indeterminate"
    assert result["staged"]["status"] == "indeterminate" and not result["ok"]


def test_changed_ignore_policy_during_inspection_is_indeterminate(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    original = delivery._ignored

    def changed(*args):
        result = original(*args)
        (root / ".gitignore").write_text("*.zip\n")
        return result

    monkeypatch.setattr(delivery, "_ignored", changed)
    result = delivery.inspect_wiki_git_delivery(wiki)
    assert result["delivery_state"] == "indeterminate" and not result["ok"]
    assert result["reason"] == "git-delivery-mutation"


def test_missing_git_and_inspection_limits_fail_closed(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    count = delivery.inspect_wiki_git_delivery(wiki)["required_files"]
    monkeypatch.setattr(delivery, "MAX_DELIVERY_FILES", 1)
    result = delivery.inspect_wiki_git_delivery(wiki)
    assert result["reason"] == result["error"]["code"] == "git-delivery-limit"
    assert result["error"]["message"] == f"git: required files {count}, limit 1"
    (root / ".git").rename(tmp_path / "saved-git")
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert result["delivery_state"] == "indeterminate" and not result["ok"]
    assert result["staged"]["status"] == "indeterminate"


def test_linked_worktree_with_spaces_delivers_its_own_index(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    git(root, "commit", "-qm", "Native snapshot")
    linked = tmp_path / "linked worktree"
    git(root, "worktree", "add", "--detach", str(linked), "HEAD")
    monkeypatch.chdir(linked)
    assert delivery.inspect_wiki_git_delivery(linked / "wiki", staged=True)["ok"]


@pytest.mark.parametrize("temporary_prefix", ["", "core-shard-context"])
def test_deep_native_paths_stage_and_checkout_without_global_git_changes(tmp_path, monkeypatch, temporary_prefix):
    if temporary_prefix:
        tmp_path = tmp_path / temporary_prefix
        tmp_path.mkdir()
    global_config = tmp_path / "global.gitconfig"
    global_config.write_text("[core]\n    autocrlf = true\n", encoding="utf-8")
    global_before = global_config.read_bytes()
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(global_config))
    # Exercise long native artifact names while leaving Git's administration
    # directory below its separate Windows worktree limit, even in core shards.
    padding = max(1, 145 - len(str(tmp_path)) - len("/native-"))
    parent = tmp_path / ("native-" + "d" * padding)
    parent.mkdir()
    root, wiki = project(parent, monkeypatch)
    assert max(len(str(path)) + 1 for path in wiki.rglob("*") if path.is_file()) > 260
    native_before = hashes(wiki)
    git(root, "add", "--", "wiki")
    git(root, "commit", "-qm", "Deep native snapshot")
    linked = parent / "linked worktree"
    assert len(str(root / ".git/worktrees/linked worktree/commondir")) + 1 < 260
    git(root, "worktree", "add", "--detach", str(linked), "HEAD")
    monkeypatch.chdir(linked)
    assert git(linked, "config", "--bool", "core.longpaths").strip() == b"true"
    assert git(linked, "config", "--bool", "core.autocrlf").strip() == b"false"
    assert hashes(linked / "wiki") == native_before
    result = delivery.inspect_wiki_git_delivery(linked / "wiki", staged=True)
    assert result["ok"], result
    assert global_config.read_bytes() == global_before


def test_staged_gate_checks_the_active_alternate_index(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    alternate = tmp_path / "commit-index"
    subprocess.run(
        ["git", "-C", str(root), "read-tree", "--empty"],
        env={**os.environ, "GIT_INDEX_FILE": str(alternate)},
        check=True,
    )
    monkeypatch.setenv("GIT_INDEX_FILE", str(alternate))
    before = hashes(root), alternate.read_bytes()
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["staged"]["status"] == "incomplete"
    assert result["staged"]["missing"] == result["required_files"]
    assert (hashes(root), alternate.read_bytes()) == before
    # The inverse must also work: Git's active index is complete while the
    # repository's ordinary index is empty.
    git(root, "add", "--", "wiki")
    canonical = root / ".git" / "index"
    canonical.unlink()
    assert delivery.inspect_wiki_git_delivery(wiki, staged=True)["ok"]
    assert not canonical.exists()


def test_relative_active_index_is_resolved_from_the_callers_directory(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    nested = root / "nested"
    nested.mkdir()
    alternate = nested / "commit-index"
    subprocess.run(
        ["git", "-C", str(root), "read-tree", "--empty"],
        env={**os.environ, "GIT_INDEX_FILE": str(alternate)},
        check=True,
    )
    monkeypatch.chdir(nested)
    monkeypatch.setenv("GIT_INDEX_FILE", "commit-index")
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["staged"]["missing"] == result["required_files"]


def test_partial_commit_hook_snapshot_cannot_borrow_the_normal_index(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    captured = tmp_path / "prospective-index"
    hook = hooks / "pre-commit"
    hook.write_text(
        '#!/bin/sh\ncp -- "$GIT_INDEX_FILE" '
        + shell_quote(str(captured))
        + "\nexit 1\n"
    )
    hook.chmod(0o755)
    git(root, "config", "core.hooksPath", str(hooks))
    commit = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "commit",
            "--only",
            "-qm",
            "Partial",
            "--",
            "wiki/index.md",
        ],
        capture_output=True,
    )
    assert commit.returncode != 0 and captured.is_file()
    # The ordinary index contains a full valid snapshot. Git's prospective
    # partial commit contains only index.md, and must fail the same gate.
    assert delivery.inspect_wiki_git_delivery(wiki, staged=True)["ok"]
    monkeypatch.setenv("GIT_INDEX_FILE", str(captured))
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["staged"]["missing"] > 0


@pytest.mark.parametrize("authority", (ADOPTION_FILENAME, GOVERNANCE_FILENAME))
def test_staged_only_authority_cannot_invalidate_a_complete_export(
    tmp_path, monkeypatch, authority
):
    root, _ = project(tmp_path, monkeypatch)
    wiki = root / "ungoverned"
    _committed_snapshot(wiki, "packed-v4-deflate")
    for relative, content in one_module_two_entities_fixture().assets.items():
        target = wiki / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    assert load_knowledge_state(wiki).status is KnowledgeLoadState.VALID
    assert not (wiki / authority).exists()
    git(root, "add", "--", "ungoverned")
    identity = git(root, "hash-object", "-w", "--stdin", data=b"{}\n").decode().strip()
    relative = "ungoverned/" + authority
    git(root, "update-index", "--add", "--cacheinfo", "100644", identity, relative)
    export = tmp_path / "export"
    export.mkdir()
    git(root, "checkout-index", "--all", "--prefix=" + str(export) + "/")
    if authority == GOVERNANCE_FILENAME:
        with pytest.raises(KnowledgeStateLoadError) as caught:
            load_knowledge_state(export / "ungoverned")
        assert caught.value.status is KnowledgeLoadState.INVALID
    else:
        assert (
            load_knowledge_state(export / "ungoverned").status
            is KnowledgeLoadState.INVALID
        )
    before = hashes(root)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["staged"]["status"] == "incomplete"
    assert result["staged"]["unexpected"] == 1
    assert result["staged"]["unexpected_samples"] == [relative]
    assert hashes(root) == before


def test_authority_appearing_during_the_staged_check_is_indeterminate(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    _after_the_objects(monkeypatch, lambda: (wiki / ADOPTION_FILENAME).write_text("{}\n"))
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["delivery_state"] == "indeterminate"
    assert result["reason"] == "git-delivery-mutation"


def test_unreferenced_staged_cache_is_outside_the_native_snapshot(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    (wiki / "unused.cache").write_bytes(b"not native authority")
    git(root, "add", "--", "wiki")
    assert delivery.inspect_wiki_git_delivery(wiki, staged=True)["ok"]


def test_native_mutation_during_the_final_index_read_is_indeterminate(
    tmp_path, monkeypatch
):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    original = delivery._command
    reads = 0

    def changed(repo, args, **kwargs):
        nonlocal reads
        result = original(repo, args, **kwargs)
        if args == ["ls-files", "--stage", "-z"]:
            reads += 1
            if reads == 2:
                (wiki / ".llm-wiki-knowledge.json").write_text("{}\n")
        return result

    monkeypatch.setattr(delivery, "_command", changed)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["delivery_state"] == "indeterminate"


@pytest.mark.parametrize("ancestor", (False, True), ids=("wiki-root", "ancestor"))
def test_git_path_resolution_cannot_bypass_native_root_guards(
    tmp_path, monkeypatch, ancestor
):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    alias = root / "alias"
    target = root if ancestor else wiki
    if os.name == "nt":
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(alias), str(target)],
            check=True,
            capture_output=True,
        )
    else:
        alias.symlink_to(target, target_is_directory=True)
    unsafe = alias / "wiki" if ancestor else alias
    with pytest.raises(KnowledgeStorageError):
        load_knowledge_state(unsafe)
    result = delivery.inspect_wiki_git_delivery(unsafe, staged=True)
    assert not result["ok"] and result["delivery_state"] == "indeterminate"
    assert result["staged"]["status"] == "indeterminate"


def _proposal(tmp_path, monkeypatch, layout="packed-v4-deflate"):
    root, live = project(tmp_path, monkeypatch, layout)
    staged = shutil.copytree(live, tmp_path / "private")
    monkeypatch.chdir(tmp_path)  # Neither CWD nor the private proposal is the Git target.
    return root, live, staged


def _check(live, staged, handoff=None):
    state, session, _ = _committed_inputs(staged)
    return delivery.check_proposed_delivery(live, state, session, delivery=handoff)


def _commit(root):
    git(root, "commit", "--allow-empty", "-qm", "delivery fixture")
    return git(root, "rev-parse", "HEAD").decode().strip()


def _intent_asset(root, asset):
    git(root, "rm", "--cached", "-q", "--", asset)
    git(root, "add", "-N", "--", asset)


@pytest.mark.parametrize("handoff", [False, True], ids=("staged-diagnostic", "explicit-delivery"))
@pytest.mark.parametrize("tracked", [False, True], ids=("new", "in-head"))
def test_required_empty_asset_needs_real_tree_entry(tmp_path, monkeypatch, handoff, tracked):
    root, wiki = project(tmp_path, monkeypatch, "v1")
    asset = "wiki/" + next(iter(one_module_two_entities_fixture().assets))
    (root / asset).write_bytes(b"")
    if tracked:
        git(root, "add", asset)
    head = _commit(root)
    proof = delivery.GitDelivery(head, head)
    git(root, "add", "wiki")
    staged = git(root, "ls-files", "--stage", "-z")
    _intent_asset(root, asset)
    assert git(root, "ls-files", "--stage", "-z") == staged

    # write-tree is the independent oracle, used only inside this fixture.
    tree = git(root, "write-tree").decode().strip()
    assert not git(root, "ls-tree", "-r", tree, "--", asset)
    before = hashes(root)
    assert _check(wiki, wiki) == ()  # No staged proof for an ordinary sync.
    if handoff:
        with pytest.raises(KnowledgeStorageError, match="missing staged files 1.*0.*retry"):
            _check(wiki, wiki, proof)
    else:
        result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
        assert not result["ok"] and result["staged"]["status"] == "incomplete"
        assert result["staged"]["missing_samples"] == [asset]
    assert hashes(root) == before

    git(root, "add", "--", asset)
    assert git(root, "ls-files", "--stage", "-z") == staged
    tree = git(root, "write-tree").decode().strip()
    assert git(root, "ls-tree", "-r", tree, "--", asset)
    before = hashes(root)
    if handoff:
        assert _check(wiki, wiki, proof) == ()
    else:
        assert delivery.inspect_wiki_git_delivery(wiki, staged=True)["ok"]
    assert hashes(root) == before


@pytest.mark.parametrize("handoff", [False, True], ids=("staged-diagnostic", "explicit-delivery"))
def test_changing_only_intent_during_blob_proof_invalidates_the_result(tmp_path, monkeypatch, handoff):
    root, wiki = project(tmp_path, monkeypatch, "v1")
    head = _commit(root)
    asset = "wiki/" + next(iter(one_module_two_entities_fixture().assets))
    (root / asset).write_bytes(b"")
    git(root, "add", "wiki")
    before = git(root, "ls-files", "--stage", "-z")

    def replace_empty_entry():
        _intent_asset(root, asset)
        assert git(root, "ls-files", "--stage", "-z") == before

    _after_the_objects(monkeypatch, replace_empty_entry)
    if handoff:
        with pytest.raises(KnowledgeStorageError, match="index.*changed.*retry"):
            _check(wiki, wiki, delivery.GitDelivery(head, head))
    else:
        result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
        assert not result["ok"] and result["reason"] == "git-delivery-mutation"
    tree = git(root, "write-tree").decode().strip()
    assert not git(root, "ls-tree", "-r", tree, "--", asset)


def test_staged_proof_uses_active_index_without_running_filters(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch, "v1")
    head = _commit(root)
    proof = delivery.GitDelivery(head, head)
    asset = "wiki/" + next(iter(one_module_two_entities_fixture().assets))
    (root / asset).write_bytes(b"")
    git(root, "add", "wiki")
    (root / "unrelated.txt").write_bytes(b"")
    git(root, "add", "-N", "--", "unrelated.txt")
    alternate = tmp_path / "prospective-index"
    shutil.copyfile(root / ".git/index", alternate)
    monkeypatch.setenv("GIT_INDEX_FILE", str(alternate))
    _intent_asset(root, asset)
    (root / ".gitattributes").write_text("*.svg filter=probe diff=probe\n")
    for key in ("filter.probe.clean", "diff.probe.textconv", "diff.external"):
        git(root, "config", key, "echo called >> filter-ran")
    before = hashes(root), alternate.read_bytes()
    assert delivery.inspect_wiki_git_delivery(wiki, staged=True)["staged"]["missing_samples"] == [asset]
    with pytest.raises(KnowledgeStorageError, match="missing staged files 1"):
        _check(wiki, wiki, proof)
    monkeypatch.delenv("GIT_INDEX_FILE")
    assert delivery.inspect_wiki_git_delivery(wiki, staged=True)["ok"]
    assert _check(wiki, wiki, proof) == ()
    assert not (root / "filter-ran").exists()
    assert (hashes(root), alternate.read_bytes()) == before


def test_unavailable_tree_proof_fails_closed_only_for_staged_delivery(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch, "v1")
    head = _commit(root)
    git(root, "add", "wiki")
    original = delivery._command

    def unsupported(repo, args, **kwargs):
        if "--ita-invisible-in-index" in args:
            return 129, b""
        return original(repo, args, **kwargs)

    monkeypatch.setattr(delivery, "_command", unsupported)
    before = hashes(root)
    assert _check(wiki, wiki) == ()
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and result["staged"]["status"] == "indeterminate"
    with pytest.raises(KnowledgeStorageError, match="staged changes.*retry"):
        _check(wiki, wiki, delivery.GitDelivery(head, head))
    assert hashes(root) == before


@pytest.mark.parametrize("layout", ["v1", "packed-v4-deflate"])
def test_preflight_separates_local_work_from_explicit_handoff(tmp_path, monkeypatch, layout):
    root, live, staged = _proposal(tmp_path, monkeypatch, layout)
    outside = tmp_path / "standalone"
    monkeypatch.chdir(root)
    before = hashes(root)
    assert _check(outside, staged) == ()
    assert _check(live, staged) == ()  # Unborn, unstaged.
    assert not outside.exists() and hashes(root) == before
    (root / ".gitignore").write_text("wiki/\n")
    before = hashes(root)
    assert _check(live, staged) == ()
    for path in (outside, live):
        with pytest.raises(KnowledgeStorageError, match="Git.*retry"):
            _check(path, staged, delivery.GitDelivery("1" * 40, "2" * 40))
    assert hashes(root) == before


def test_preflight_honors_target_rules_for_proposed_files_including_assets(tmp_path, monkeypatch):
    root, live, staged = _proposal(tmp_path, monkeypatch)
    asset = next(iter(one_module_two_entities_fixture().assets))
    for relative in (next(staged.rglob("*.zip")).relative_to(staged).as_posix(), asset):
        (live / relative).unlink()  # Present only in the private proposal.
        (root / ".gitignore").write_text(f"wiki/{relative}\n")
        before = hashes(root)
        with pytest.raises(KnowledgeStorageError, match=r"ignored.*1.*0.*retry"):
            _check(live, staged)
        assert hashes(root) == before
    (root / ".gitignore").write_text("")
    assert _check(live, staged) == ()
    (staged / asset).unlink()
    with pytest.raises(KnowledgeStorageError, match="asset.*retry"):
        _check(live, staged)


@pytest.mark.parametrize("index", ["tracked", "staged-deletion", "missing", "corrupt"])
def test_preflight_refuses_unprovable_or_ignored_tracked_index(tmp_path, monkeypatch, index):
    root, live, staged = _proposal(tmp_path, monkeypatch)
    git(root, "add", "wiki")
    _commit(root)
    if index in {"tracked", "staged-deletion"}:
        (root / ".gitignore").write_text("wiki/\n")
        if index == "staged-deletion":
            git(root, "rm", "--cached", "-rq", "wiki")
    elif index == "missing":
        (root / ".git/index").unlink()
    else:
        (root / ".git/index").write_bytes(b"invalid index")
    before = hashes(root)
    with pytest.raises(KnowledgeStorageError, match="Git.*retry"):
        _check(live, staged)
    assert hashes(root) == before


@pytest.mark.parametrize("size", [GIT_WARNING_BYTES, GIT_WARNING_BYTES + 1, GIT_FAILURE_BYTES - 1, GIT_FAILURE_BYTES])
def test_eligible_proposal_uses_exact_git_blob_thresholds(tmp_path, monkeypatch, size):
    root, live, staged = _proposal(tmp_path, monkeypatch, "v1")
    with (staged / next(iter(one_module_two_entities_fixture().assets))).open("wb") as stream:
        stream.truncate(size)
    before = hashes(root)
    if size >= GIT_FAILURE_BYTES:
        with pytest.raises(KnowledgeStorageError, match=f"blob.*{size}.*{GIT_FAILURE_BYTES}.*retry"):
            _check(live, staged)
    else:
        warnings = _check(live, staged)
        assert len(warnings) == int(size > GIT_WARNING_BYTES)
        if warnings:
            assert str(size) in warnings[0] and str(GIT_WARNING_BYTES) in warnings[0]
    assert hashes(root) == before


def test_candidate_delivery_bounds_include_required_assets(tmp_path, monkeypatch):
    _, live, staged = _proposal(tmp_path, monkeypatch)
    _, session, _ = _committed_inputs(staged)
    size = sum(len(row.content) for row in session.observations.values())
    size += sum(map(len, one_module_two_entities_fixture().assets.values()))
    count = len(session.observations) + len(one_module_two_entities_fixture().assets)
    monkeypatch.setattr(delivery, "MAX_DELIVERY_FILES", count)
    monkeypatch.setattr(delivery, "MAX_DELIVERY_BYTES", size)
    assert _check(live, staged) == ()
    for field, measured in (("MAX_DELIVERY_FILES", count), ("MAX_DELIVERY_BYTES", size)):
        with monkeypatch.context() as patch:
            patch.setattr(delivery, field, measured - 1)
            with pytest.raises(KnowledgeStorageError, match=f"{measured}.*{measured - 1}.*retry"):
                _check(live, staged)


def test_explicit_delivery_checks_real_index_and_retirements(tmp_path, monkeypatch):
    root, live, staged = _proposal(tmp_path, monkeypatch)
    (live / "retired.md").write_text("retired\n")
    git(root, "add", "wiki")
    base = _commit(root)
    request = delivery.GitDelivery(base, _commit(root))
    assert _check(live, staged) == ()  # Ordinary sync plans the deletion.
    with pytest.raises(KnowledgeStorageError, match="unexpected.*1.*0.*retry"):
        _check(live, staged, request)
    git(root, "rm", "--cached", "wiki/retired.md")
    assert _check(live, staged, request) == ()
    alternate = tmp_path / "alternate"
    monkeypatch.setenv("GIT_INDEX_FILE", str(alternate))
    git(root, "read-tree", "--empty")
    before = hashes(root), alternate.read_bytes()
    with pytest.raises(KnowledgeStorageError, match="missing.*retry"):
        _check(live, staged, request)
    assert (hashes(root), alternate.read_bytes()) == before
    git(root, "add", "wiki")
    git(root, "rm", "--cached", "wiki/retired.md")
    (live / "index.md").write_text("# wrong\n")
    git(root, "add", "wiki/index.md")
    with pytest.raises(KnowledgeStorageError, match="mismatched.*1.*0.*retry"):
        _check(live, staged, request)


@pytest.mark.parametrize("failure", ["stale", "partial", "shallow", "invalid", "unknown", "symbolic", "malformed"])
def test_explicit_delivery_requires_complete_pinned_local_evidence(tmp_path, monkeypatch, failure):
    root, live, staged = _proposal(tmp_path, monkeypatch)
    base = _commit(root)
    git(root, "add", "wiki")
    head = _commit(root)
    if failure == "stale":
        _commit(root)
    elif failure == "partial":
        git(root, "config", "remote.origin.promisor", "true")
        monkeypatch.setattr(delivery, "_read_blobs", lambda *_, **__: pytest.fail("partial Git object request"))
    elif failure == "shallow":
        (root / ".git/shallow").write_text(head + "\n")
    elif failure == "invalid":
        base = ""
    elif failure == "unknown":
        base = "0" * len(head)
    elif failure == "symbolic":
        head = "HEAD"
    before = hashes(root)
    with pytest.raises(KnowledgeStorageError, match="Git.*retry"):
        _check(live, staged, object() if failure == "malformed" else delivery.GitDelivery(base, head))
    assert hashes(root) == before


@pytest.mark.parametrize("intermediate", [False, True])
def test_outgoing_oversize_staged_or_deleted_historical_blob(tmp_path, monkeypatch, intermediate):
    root, live, staged = _proposal(tmp_path, monkeypatch)
    git(root, "add", "wiki")
    base = head = _commit(root)
    with (root / "outgoing.bin").open("wb") as stream:
        stream.truncate(GIT_FAILURE_BYTES)
    git(root, "add", "outgoing.bin")
    if intermediate:
        _commit(root)
        git(root, "rm", "outgoing.bin")
        head = _commit(root)
        grafts = tmp_path / "grafts"
        grafts.write_text(f"{head} {base}\n")
        monkeypatch.setenv("GIT_GRAFT_FILE", str(grafts))
    before = hashes(root)
    with pytest.raises(KnowledgeStorageError, match=f"blob.*{GIT_FAILURE_BYTES}.*{GIT_FAILURE_BYTES}.*retry"):
        _check(live, staged, delivery.GitDelivery(base, head))
    assert hashes(root) == before


def test_explicit_delivery_rechecks_head_after_the_range_proof(tmp_path, monkeypatch):
    root, live, staged = _proposal(tmp_path, monkeypatch)
    git(root, "add", "wiki")
    base, head = _commit(root), _commit(root)
    original = delivery.inspect_git_range

    def moved(*args, **kwargs):
        report = original(*args, **kwargs)
        _commit(root)
        return report

    monkeypatch.setattr(delivery, "inspect_git_range", moved)
    with pytest.raises(KnowledgeStorageError, match="HEAD.*retry"):
        _check(live, staged, delivery.GitDelivery(base, head))


def test_local_only_preflight_does_not_apply_delivery_budgets(tmp_path, monkeypatch):
    root, live, staged = _proposal(tmp_path, monkeypatch)
    (root / ".gitignore").write_text("wiki/\n")
    git(root, "add", ".gitignore")
    _commit(root)
    monkeypatch.setattr(delivery, "MAX_DELIVERY_BYTES", 1)
    assert _check(live, staged) == ()


def test_preflight_cannot_treat_broken_git_or_non_file_index_as_local(tmp_path, monkeypatch):
    root, live, staged = _proposal(tmp_path, monkeypatch)
    git(root, "add", "wiki")
    _commit(root)
    oid = git(root, "hash-object", "-w", "--stdin", data=b"target").decode().strip()
    git(root, "update-index", "--cacheinfo", "120000", oid, "wiki/index.md")
    with pytest.raises(KnowledgeStorageError, match="ineligible.*1.*0.*retry"):
        _check(live, staged)
    (root / ".git/HEAD").write_text("broken\n")
    with pytest.raises(KnowledgeStorageError, match="indeterminate.*retry"):
        _check(live, staged)


@pytest.mark.parametrize("changed", ["policy", "index", "asset"])
def test_explicit_delivery_rechecks_policy_index_and_proposal(tmp_path, monkeypatch, changed):
    root, live, staged = _proposal(tmp_path, monkeypatch)
    git(root, "add", "wiki")
    base, head = _commit(root), _commit(root)
    proof = delivery.GitDelivery(base, head)
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "other"))
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path))
    assert _check(live, staged, proof) == ()
    monkeypatch.delenv("GIT_DIR")
    monkeypatch.delenv("GIT_WORK_TREE")

    def race():
        if changed == "policy":
            (root / ".gitignore").write_text("*.zip\n")
        elif changed == "index":
            git(root, "update-index", "--force-remove", "wiki/index.md")
        else:
            (staged / next(iter(one_module_two_entities_fixture().assets))).write_bytes(b"bad")

    _after_the_objects(monkeypatch, race)
    with pytest.raises(KnowledgeStorageError, match="Git.*retry"):
        _check(live, staged, proof)


def _object_format(tmp_path, monkeypatch, name):
    """Return a repository with a complete staged wiki and the given object IDs."""
    monkeypatch.setenv("GIT_DEFAULT_HASH", name)
    root, wiki = project(tmp_path, monkeypatch)
    monkeypatch.delenv("GIT_DEFAULT_HASH", raising=False)
    git(root, "add", "--", "wiki")
    assert len(git(root, "rev-parse", ":wiki/index.md").strip()) == {"sha1": 40, "sha256": 64}[name]
    return root, wiki


@pytest.mark.parametrize("damage", ["missing", "cut short", "other content", "cut pack"])
@pytest.mark.parametrize("object_format", ["sha1", "sha256"])
def test_damaged_staged_object_is_never_delivered(tmp_path, monkeypatch, object_format, damage):
    root, wiki = _object_format(tmp_path, monkeypatch, object_format)
    assert delivery.inspect_wiki_git_delivery(wiki, staged=True)["ok"]
    page = "wiki/entities/User.md"
    identity = git(root, "rev-parse", ":" + page).decode().strip()
    if damage == "cut pack":
        git(root, "repack", "-adq")
        target, = (root / ".git/objects/pack").glob("*.pack")
    else:
        target = root / ".git/objects" / identity[:2] / identity[2:]
    raw = target.read_bytes()
    target.chmod(0o644)
    if damage == "missing":
        target.unlink()
    elif damage == "other content":
        header, _, content = zlib.decompress(raw).partition(b"\0")
        target.write_bytes(zlib.compress(header + b"\0" + content.swapcase()))
    else:
        target.write_bytes(raw[: len(raw) // 2])
    if damage in ("cut short", "other content"):
        # Git calls such an object available, so asking for its ID is not enough.
        listed = git(root, "cat-file", "--batch-check", data=identity.encode() + b"\n")
        assert listed.startswith(identity.encode() + b" blob ")

    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)

    assert not result["ok"] and result["delivery_state"] == "indeterminate"
    assert result["staged"] == {"status": "indeterminate"}
    assert result["error"]["code"] == result["reason"] == "git-delivery-indeterminate"
    assert "staged object" in result["error"]["message"]


def test_each_staged_object_reaches_the_comparison_once(tmp_path):
    """Git answers while it still gets IDs, so neither side may wait for the other."""
    git(tmp_path, "init", "-q")
    contents = [b"object %d\n" % number * (number % 50) for number in range(25_000)]
    git(tmp_path, "fast-import", "--quiet", data=b"".join(
        b"blob\ndata %d\n%s\n" % (len(content), content) for content in contents))
    expected = {
        hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest().encode(): content for content in contents}
    kept = {identity: len(expected[identity]) for identity in sorted(expected)[::100]}
    too_large = sorted(expected)[50]
    seen = {}

    def visit(identity, digest, content):
        assert identity not in seen and digest == hashlib.sha256(expected[identity]).digest()
        assert content == (expected[identity] if identity in kept else None)
        seen[identity] = digest

    delivery._read_blobs(tmp_path, expected.keys(), visit, {**kept, too_large: len(expected[too_large]) - 1})
    assert seen.keys() == expected.keys() and len(seen) > 24_000


def test_large_wiki_is_delivered_without_holding_the_staged_objects(tmp_path, monkeypatch):
    """The former limit was 128 MiB for the whole wiki."""
    root, wiki = project(tmp_path, monkeypatch, "v1")
    for asset in one_module_two_entities_fixture().assets:
        with (wiki / asset).open("wb") as stream:
            stream.truncate(129 * 1024 * 1024)
    git(root, "-c", "core.compression=1", "add", "--", "wiki")
    original = delivery._read_blobs
    peaks = []

    def measured(*args, **kwargs):
        tracemalloc.start()
        try:
            original(*args, **kwargs)
            peaks.append(tracemalloc.get_traced_memory()[1])
        finally:
            tracemalloc.stop()

    monkeypatch.setattr(delivery, "_read_blobs", measured)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert result["ok"], result
    assert peaks and peaks[0] < 8 * 1024 * 1024


class _OtherGit(Host):
    """Answer the request for the staged objects with a program of the test."""

    def __init__(self, program):
        super().__init__()
        self.program, self.started = program, []

    def popen(self, args, **options):
        if args[-2:] != ["cat-file", "--batch"]:
            return super().popen(args, **options)
        process = super().popen([sys.executable, "-c", self.program], **options)
        self.started.append(process)
        return process


@pytest.mark.parametrize("program, message", [
    ("import sys, time; sys.stdin.readline(); time.sleep(60)", "sent nothing for 1 seconds"),
    ("import sys, time; sys.stdout.write(sys.stdin.readline().strip() + ' blob 9\\nhalf'); sys.stdout.flush(); time.sleep(60)",
     "sent nothing for 1 seconds"),
    ("import sys; sys.stdout.write(sys.stdin.readline().strip() + ' blob 9\\nhalf')", "incomplete"),
    ("import sys; sys.stdout.write(sys.stdin.readline().strip() + ' commit 9\\n')", "not an available blob"),
    ("import sys; sys.stdout.write('x' * 100_000)", "not an available blob"),
    ("pass", "not an available blob"),
])
def test_git_that_stops_or_answers_wrongly_leaves_no_process_and_no_thread(tmp_path, monkeypatch, program, message):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    monkeypatch.setattr(delivery, "GIT_SECONDS", 1)
    threads = set(threading.enumerate())
    host = _OtherGit(program)
    with using_host(host):
        result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert not result["ok"] and message in result["error"]["message"]
    process, = host.started
    assert process.poll() is not None
    assert set(threading.enumerate()) <= threads


def test_git_that_sends_more_than_the_staged_objects_is_not_trusted(tmp_path):
    git(tmp_path, "init", "-q")
    identity = git(tmp_path, "hash-object", "-w", "--stdin", data=b"text\n").strip()
    program = "import sys; sys.stdout.buffer.write(sys.stdin.buffer.readline().strip() + b' blob 5\\ntext\\n\\n' + b'more')"
    with using_host(_OtherGit(program)), pytest.raises(KnowledgeStorageError, match="sent more than"):
        delivery._read_blobs(tmp_path, {identity}, lambda *_: None, {})


def test_slow_git_can_go_on_as_long_as_it_sends_something(tmp_path, monkeypatch):
    git(tmp_path, "init", "-q")
    identity = git(tmp_path, "hash-object", "-w", "--stdin", data=b"text\n").strip()
    program = ("import sys, time\n"
               "for part in (sys.stdin.buffer.readline().strip() + b' blob 5\\n', b't', b'e', b'x', b't', b'\\n', b'\\n'):\n"
               "    sys.stdout.buffer.write(part); sys.stdout.flush(); time.sleep(0.4)")
    monkeypatch.setattr(delivery, "GIT_SECONDS", 2)
    seen = []
    with using_host(_OtherGit(program)):
        delivery._read_blobs(tmp_path, {identity}, lambda *row: seen.append(row), {identity: 5})
    assert seen == [(identity, hashlib.sha256(b"text\n").digest(), b"text\n")]


def test_large_object_at_the_path_of_a_page_is_not_held(tmp_path, monkeypatch):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    page = "wiki/entities/User.md"
    identity = git(root, "hash-object", "-w", "--stdin", data=bytes(20 * 1024 * 1024))
    git(root, "update-index", "--cacheinfo", "100644", identity.decode().strip(), page)
    original = delivery._read_blobs
    sizes = []

    def measured(root, identities, visit, keep):
        def seen(identity, digest, content):
            sizes.append(len(content or b""))
            visit(identity, digest, content)
        original(root, identities, seen, keep)

    monkeypatch.setattr(delivery, "_read_blobs", measured)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert result["staged"]["mismatched_samples"] == [page] and max(sizes) < 100_000


@pytest.mark.parametrize("excess", [0, 1])
def test_staged_check_names_the_limit_and_both_numbers(tmp_path, monkeypatch, excess):
    root, wiki = project(tmp_path, monkeypatch)
    git(root, "add", "--", "wiki")
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert result["ok"] and "error" not in result
    _, session, _ = _committed_inputs(wiki)
    size = sum(len(row.content) for row in session.observations.values())
    size += sum(map(len, one_module_two_entities_fixture().assets.values()))
    monkeypatch.setattr(delivery, "MAX_DELIVERY_BYTES", size - excess)
    result = delivery.inspect_wiki_git_delivery(wiki, staged=True)
    assert result["ok"] is not bool(excess)
    if excess:
        assert result["error"]["code"] == "git-delivery-limit"
        assert str(size - excess) in result["error"]["message"] and "range inspection" not in result["error"]["message"]

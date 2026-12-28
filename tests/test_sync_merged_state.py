"""After a merge, the index, the ledger and the confirmations fit the pages, and pages of people stay as they are."""

from __future__ import annotations

import json
from typing import Any

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import sync_runtime
from llm_wiki_cli.services.wiki_commits import WikiCommits
from llm_wiki_engine.historical_sources import STALE_HEADER
from llm_wiki_engine.maintenance_evidence import current_acknowledgments
from llm_wiki_engine.sync_manifest import SyncManifest

from tests.merged_branches import ALL_WAYS, INDEX, MOST_WAYS, PLACES, Project, class_source


@pytest.fixture
def project(tmp_path, monkeypatch):
    return Project(tmp_path / "project", monkeypatch)


def _confirm(*pages: str, actor: str) -> None:
    for page in pages:
        record = next(row for row in api.get_maintenance_status("src", "wiki")["records"] if row["target"]["canonical_path"] == page)
        status: dict[str, Any] = {**api.get_maintenance_status("src", "wiki", record_id=record["record_id"])}
        api.acknowledge_maintenance(
            "src", "wiki", record_id=record["record_id"], expected_state_hash=status["state_hash"],
            expected_basis=status["records"][0]["expected_basis"], actor_kind="agent", actor_id=actor)


def test_a_merged_wiki_is_the_same_as_one_from_a_single_branch(project):
    project.start({"base.py": class_source("Base"), "keep.py": class_source("Keep")})
    project.branch("left", {"left.py": class_source("Base"), "keep.py": None})
    project.branch("line", {"right.py": class_source("Shop")}, start="left")
    expected = {path: text for path, text in project.snapshot().items() if path.name not in ("log.md", INDEX[1])}
    project.branch("right", {"right.py": class_source("Shop")})

    for way in project.ways(*ALL_WAYS):
        project.merge()
        project.resolve(way)
        project.sync(again_later=True)

        assert {path: text for path, text in project.snapshot().items() if path.name not in ("log.md", INDEX[1])} == expected


def test_a_page_index_that_git_has_mixed_is_restored(project):
    """Both branches change other lines of one index file, and Git finds no conflict there."""
    project.start({"base.py": class_source("Base"), **{f"m{number}.py": class_source(f"Item{number}") for number in range(6)}})
    project.branch("left", {"base.py": None})
    project.branch("right", {}, {"entities/Item5.md": "Words on the last class."})

    for way in project.ways():
        conflicts = project.merge()
        assert "wiki/.llm-wiki-surface.json" not in conflicts and "wiki/.llm-wiki-manifest.json" in conflicts
        project.resolve(way)
        project.sync()

        assert project.place("Words on the last class.") == "entities/Item5.md"
        assert project.text("entities/Base.md").startswith(STALE_HEADER)


def test_objects_that_the_other_branch_has_cleaned_up_come_back_only_for_the_sync(project):
    project.start({f"m{number:02}.py": class_source(f"Item{number:02}", "A class with a long description. " * 12) for number in range(24)})
    project.branch("left", {"m00.py": class_source("Item00", "Changed.")})
    project.run("sync", *PLACES, "--prune-storage")
    project.commit()
    project.branch("right", {"m23.py": class_source("Item23", "Changed as well.")}, {"entities/Item12.md": "Words in the middle."})
    needed = {path for path in project.wiki.glob(".llm-wiki-*/**/*") if path.is_file()}

    project.merge()
    project.resolve("ours")
    assert any(not path.exists() for path in needed)
    project.sync()

    assert project.place("Words in the middle.") == "entities/Item12.md"
    assert "Changed." in project.text("entities/Item00.md") and "Changed as well." in project.text("entities/Item23.md")
    assert sum(path.exists() for path in needed) < len(needed)


def test_both_branches_can_have_cleaned_up_their_storage(project):
    """Git takes their new objects for new names of the old ones then, and writes conflict marks into both."""
    project.start({f"m{number:02}.py": class_source(f"Item{number:02}") for number in range(12)})
    project.run("sync", *PLACES, "--prune-storage")
    project.commit()
    for number, side in enumerate(("left", "right")):
        name = f"Item{number:02}"
        project.branch(side, {f"m{number:02}.py": class_source(name, f"Changed on the {side}.")}, {f"entities/{name}.md": f"Words of the {side} branch."})
        project.run("sync", *PLACES, "--prune-storage")
        project.commit()
    assert any("/objects/" in name and "<<<<<<<" in (project.root / name).read_text(encoding="utf-8") for name in project.merge() if (project.root / name).exists())

    for way in project.ways("helper", "checkout"):
        assert project.resolve(way).get("unresolved", []) == []
        project.sync()

        assert project.place("Words of the left branch.") == "entities/Item00.md" and project.place("Words of the right branch.") == "entities/Item01.md"
        assert not any("<<<<<<<" in path.read_text(encoding="utf-8") for path in project.wiki.glob(".llm-wiki-*/**/*.json"))


def test_confirmations_of_both_branches_stay_if_source_and_text_are_the_same(project):
    project.start({"base.py": class_source("Base"), "both.py": class_source("Both")})
    project.branch("left", {"left.py": class_source("Left"), "both.py": class_source("Both", body="return 2")})
    _confirm("entities/Left.md", "entities/Both.md", actor="left-agent")
    project.commit()
    project.branch("right", {"right.py": class_source("Right"), "both.py": "import os\n\n\n" + class_source("Both")})
    _confirm("entities/Right.md", "entities/Base.md", actor="right-agent")
    project.commit()

    for way in project.ways(*MOST_WAYS):
        project.merge()
        project.resolve(way)
        project.sync()

        state = SyncManifest.load(project.wiki).maintenance_state
        assert state is not None
        assert {(row["basis"]["target"]["canonical_path"], row["actor"]["actor_id"]) for row in current_acknowledgments(state)} == {
            ("entities/Left.md", "left-agent"), ("entities/Right.md", "right-agent"), ("entities/Base.md", "right-agent"),
        }


@pytest.mark.parametrize("ends", ["stopped", "interrupted", "killed"])
def test_a_sync_that_stops_leaves_the_wiki_as_it_was(project, ends):
    """Two new classes have the same page name, so one page needs another file before the sync can begin."""
    project.start({"base.py": class_source("Base")})
    for side in ("left", "right"):
        project.branch(side, {f"{side}.py": class_source("New", f"Text of the {side} one.")}, {"entities/New.md": f"Words of the {side} branch."})

    def state() -> dict[str, bytes]:
        return {path.relative_to(project.wiki).as_posix(): path.read_bytes() for path in project.wiki.rglob("*") if path.is_file()}

    written, write = [], WikiCommits._write

    def stop(*_):
        raise RuntimeError("no space left")

    def interrupt(commits, name, data):
        """Somebody presses Ctrl-C while the files come back."""
        written.append(name)
        if len(written) == 2:
            raise KeyboardInterrupt("no space left")
        write(commits, name, data)

    project.merge()
    project.resolve("ours")
    before = state()
    with project.patch.context() as patch:
        if ends == "interrupted":
            patch.setattr(WikiCommits, "_write", interrupt)
        else:
            patch.setattr(sync_runtime, "_run_sync_options", stop)
        if ends == "killed":
            patch.setattr(WikiCommits, "undo", lambda commits: None)
        with pytest.raises((RuntimeError, KeyboardInterrupt), match="no space left"):
            api.sync_wiki("src", "wiki")
    assert (state() == before) is (ends != "killed")

    project.sync()

    assert project.pages() == {"Base", "left_New", "right_New"}
    for side in ("left", "right"):
        assert project.place(f"Words of the {side} branch.") == f"entities/{side}_New.md"


def test_a_sync_names_all_texts_that_have_given_way(project, capsys):
    """Nothing else tells about them later."""
    project.start({f"m{number}.py": class_source(f"Item{number}") for number in range(12)})
    for side in ("left", "right"):
        project.branch(side, {}, {f"entities/Item{number}.md": f"Words of {side} on {number}." for number in range(12)})
    project.merge()
    project.resolve("ours")
    capsys.readouterr()

    project.run("sync", *PLACES, "--force")

    told = capsys.readouterr().err
    assert "Both branches had texts on 12 page(s)" in told and told.count("  git show ") == 12


def test_the_texts_of_an_index_from_a_later_version_are_named(project, capsys):
    """Nobody knows there which texts are generated."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Base.md": "Words of the left branch."})
    manifest = project.wiki / ".llm-wiki-manifest.json"
    manifest.write_text(json.dumps(json.loads(manifest.read_text(encoding="utf-8")) | {"version": 999}), encoding="utf-8")
    left = project.commit()[:12]
    project.branch("right", {"right.py": class_source("Right")})
    project.merge()
    project.resolve("ours")
    capsys.readouterr()
    project.run("sync", *PLACES)

    assert f"git show {left}:wiki/entities/Base.md  # entities/Base.md: Description\n" in capsys.readouterr().err
    assert project.pages() == {"Base", "Left", "Right"}


@pytest.mark.parametrize("merged", [False, True], ids=["ordinary commit", "merge"])
def test_a_shallow_clone_leaves_the_pages_of_people_alone(project, tmp_path, merged):
    project.start({"base.py": class_source("Base")})
    if merged:
        project.branch("left", {"left.py": class_source("Left")})
        project.git("checkout", "-q", "base")
        project.git("merge", "-q", "--no-ff", "-m", "merge", "left")
    project.git("clone", "-q", "--depth", "1", project.root.as_uri(), str(tmp_path / "clone"))
    project.patch.chdir(tmp_path / "clone")
    wiki = tmp_path / "clone/wiki"
    text = (wiki / "entities/Base.md").read_text(encoding="utf-8")
    notes = {"Base_backup.md": text, "Notes.md": text.replace("Base text.", "My own notes."), "Invoice.md": text.replace("Base", "Invoice").replace("base.py", "java/Invoice.java")}
    for name, note in notes.items():
        (wiki / f"entities/{name}").write_text(note, encoding="utf-8", newline="\n")
    (tmp_path / "clone/src/base.py").write_text(class_source("Base", "New text."), encoding="utf-8", newline="\n")

    api.sync_wiki("src", "wiki")

    assert {name: (wiki / f"entities/{name}").read_text(encoding="utf-8") for name in notes} == notes
    assert "New text." in (wiki / "entities/Base.md").read_text(encoding="utf-8")


def test_a_shallow_clone_knows_the_pages_by_their_first_lines(project, tmp_path):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Left.md": "Words of the left branch."})
    project.branch("right", {"right.py": class_source("Right")})
    project.merge()
    project.resolve("ours")
    project.commit()
    project.git("clone", "-q", "--depth", "1", project.root.as_uri(), str(tmp_path / "clone"))
    project.patch.chdir(tmp_path / "clone")
    clone = Project.__new__(Project)
    clone.root, clone.wiki, clone.patch, clone.line_ends = tmp_path / "clone", tmp_path / "clone/wiki", project.patch, "false"

    clone.sync()

    assert clone.pages() == {"Base", "Left", "Right"}
    assert clone.place("Words of the left branch.") == "entities/Left.md"


def test_other_line_ends_in_the_checkout_make_no_difference(project):
    """Git for Windows converts text files by default. The index has to stay as it is, also without a merge."""
    project.line_ends = "true"
    project.git("config", "core.autocrlf", "true")
    (project.root / ".gitattributes").write_text("*.json -text\n*.bin -text\n", encoding="utf-8")
    project.start({"one.py": class_source("Shop", "First."), "two.py": class_source("Shop", "Second."), **{f"m{number}.py": class_source(f"Item{number}") for number in range(5)}})
    project.branch("left", {"one.py": None, "three.py": class_source("Box", "Third.")})
    project.branch("right", {}, {"entities/two_Shop.md": "Words on the second shop.", "entities/one_Shop.md": "Words on the first shop."})

    for way in project.ways():
        project.merge()
        assert b"\r\n" in (project.wiki / "entities/Box.md").read_bytes()
        project.resolve(way)
        project.sync()

        assert "Third." in project.text("entities/Box.md")
        assert "**Location:** `two.py:1`" in project.text(project.place("Words on the second shop."))
        assert "**Location:** `one.py:1`" in project.text(project.place("Words on the first shop."))


def test_a_page_of_a_person_with_a_needed_name_still_stops_the_sync(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Shop")})
    project.branch("right", {"right.py": class_source("Shop")})

    for way in project.ways():
        project.merge()
        project.resolve(way)
        (project.wiki / "entities/left_Shop.md").write_text("# Left\n\nMy own page.\n", encoding="utf-8", newline="\n")

        with pytest.raises(api.WorkspaceStateError, match="Occupied target has no verified outgoing owner: 'entities/left_Shop.md'"):
            api.sync_wiki("src", "wiki")

        assert project.text("entities/left_Shop.md") == "# Left\n\nMy own page.\n"


def test_a_copy_that_a_person_has_made_stays_as_it_is(project):
    """It looks like a page of a sync, but no commit has recorded it."""
    project.start({"base.py": class_source("Base")})
    copy = project.wiki / "entities/Base_backup.md"
    copy.write_text(project.text("entities/Base.md"), encoding="utf-8", newline="\n")
    project.commit()

    project.write({"base.py": class_source("Base", "New text.")})
    project.sync()

    assert "Base text." in copy.read_text(encoding="utf-8")
    assert "New text." in project.text("entities/Base.md")


@pytest.mark.parametrize("squashed", [False, True], ids=["merged", "squashed"])
def test_copies_from_both_branches_stay_as_they_are(project, squashed):
    project.start({"base.py": class_source("Base")})
    page = project.text("entities/Base.md")
    for side in ("left", "right"):
        project.branch(side, {f"{side}.py": class_source(side.title())}, {f"entities/{side.title()}.md": f"Words of the {side} branch."})
        (project.wiki / f"entities/Base_{side}.md").write_text(page, encoding="utf-8", newline="\n")
        if side == "left":
            api.sync_wiki("src", "wiki")  # The other copy has come after the last sync.
        project.commit()

    for way in project.ways():
        project.merge(*(["--squash", "--ff"] if squashed else []))
        project.resolve(way)
        project.sync(again_later=True)

        assert project.pages() == {"Base", "Base_left", "Base_right", "Left", "Right"}
        assert project.text("entities/Base_left.md") == project.text("entities/Base_right.md") == page
        for side in ("left", "right"):
            assert project.place(f"Words of the {side} branch.") == f"entities/{side.title()}.md"


def test_two_new_ledgers_become_one_as_long_as_nobody_has_decided_anything(project):
    project.start({"base.py": class_source("Base")})
    for side in ("left", "right"):
        project.git("checkout", "-q", "-B", side, "base")
        project.run("knowledge", "init", "--wiki-dir", "wiki")
        project.write({f"{side}.py": class_source(side.title())})
        api.sync_wiki("src", "wiki")
        project.commit()
    ledgers = {side: json.loads(project.git("show", f"{side}:wiki/.llm-wiki-governance.json"))["bundle_id"] for side in ("left", "right")}

    for way in project.ways(*MOST_WAYS):
        project.merge()
        project.resolve(way)
        project.sync()

        assert json.loads(project.text(".llm-wiki-governance.json"))["bundle_id"] == ledgers["left" if way == "theirs" else "right"]


def test_two_new_ledgers_with_decisions_do_not_become_one(project, capsys):
    """The index refers to one of them. The sync says where the decisions of the other one are."""
    project.start({"base.py": class_source("Base")})
    for side in ("left", "right"):
        project.git("checkout", "-q", "-B", side, "base")
        project.run("knowledge", "init", "--wiki-dir", "wiki")
        if side == "left":
            uid = next(iter(json.loads(project.text(".llm-wiki-governance.json"))["concepts"]))
            project.run("knowledge", "alias", "--wiki-dir", "wiki", "--uid", uid, "--type", "locator", "--value", "llm-wiki://entities/Former")
        project.write({f"{side}.py": class_source(side.title())})
        api.sync_wiki("src", "wiki")
        project.commit()
    left = project.git("rev-parse", "left").strip()

    for way in project.ways(*ALL_WAYS):
        project.merge()
        result = project.resolve(way)
        if way == "helper":
            assert [item["path"] for item in result["unresolved"]] == [".llm-wiki-governance.json"]
            assert "Take the version of this branch" in result["unresolved"][0]["reason"]
            project.git("checkout", "--ours", "--", "wiki/.llm-wiki-governance.json")
        capsys.readouterr()
        project.run("sync", *PLACES)
        project.sync()

        told = f"git show {left[:12]}:wiki/.llm-wiki-governance.json" in capsys.readouterr().err
        assert ("llm-wiki://entities/Former" in project.text(".llm-wiki-governance.json")) is (way == "theirs") is not told


def test_ledgers_of_both_branches_become_one(project):
    project.start({"base.py": class_source("Base")})
    project.run("knowledge", "init", "--wiki-dir", "wiki")
    api.sync_wiki("src", "wiki")
    project.commit()
    project.branch("left", {"left.py": class_source("Left")}, start="base")
    project.branch("right", {"right.py": class_source("Right")}, start="base")

    for way in project.ways(*MOST_WAYS):
        project.merge()
        project.resolve(way)
        project.sync()

        ledger = json.loads(project.text(".llm-wiki-governance.json"))
        assert {"llm-wiki://entities/Base", "llm-wiki://entities/Left", "llm-wiki://entities/Right"} <= {row["locator"] for row in ledger["concepts"].values()}


def test_a_preview_changes_nothing_and_says_what_a_sync_puts_right_first(project, capsys):
    project.start({"base.py": class_source("Base"), **{f"m{number}.py": class_source(f"Item{number}") for number in range(6)}})
    project.branch("left", {"base.py": None})
    project.branch("right", {}, {"entities/Item5.md": "Words on the last class."})
    project.merge()
    project.resolve("ours")
    before = {path: path.read_bytes() for path in project.wiki.rglob("*") if path.is_file()}

    with pytest.raises(SystemExit):
        project.run("sync", *PLACES, "--dry-run")

    assert "a merge has mixed up 1 index file(s) and 0 other file(s) of the wiki" in capsys.readouterr().err
    assert before == {path: path.read_bytes() for path in project.wiki.rglob("*") if path.is_file()}

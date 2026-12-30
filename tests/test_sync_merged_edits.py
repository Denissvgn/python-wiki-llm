"""Whatever people do between a merge and the next sync, it hides no text of either branch."""

from __future__ import annotations

import re
import shutil

import pytest

from llm_wiki_cli import api

from tests.linked_methods import functions_source, link_methods, method_texts
from tests.merged_branches import PLACES, SHOP, Project, class_source


@pytest.fixture
def project(tmp_path, monkeypatch):
    project = Project(tmp_path / "project", monkeypatch)
    project.start({"shop.py": SHOP, "base.py": class_source("Base")})
    project.put("guides/how.md", "# How\n\nOld words.\n")
    project.finish()
    return project


def _sync(project: Project, capsys) -> str:
    """Run a sync and return which texts it names."""
    capsys.readouterr()
    project.run("sync", *PLACES)
    told = capsys.readouterr().err
    project.sync()
    return told


@pytest.mark.parametrize("committed", [False, True], ids=["open", "committed"])
def test_an_edit_does_not_hide_the_texts_of_the_other_branch(project, capsys, committed):
    """Somebody takes the wiki from one branch, and then writes on the same pages."""
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Shop.md": "Words on the shop."})
    project.edit("entities/Shop.md", ("| Buy. |", "| Words on buying. |"), ("| Sell. |", "| Words on selling. |"))
    project.edit("index.md", more="## Team\n\nWords on the team.")
    project.edit("guides/how.md", ("Old words.", "Words in a guide."))
    left = project.finish()[:12]
    project.branch("right", {"right.py": class_source("Right")})
    project.merge()
    project.resolve("checkout")
    if committed:
        project.commit()

    project.edit("entities/Shop.md", ("| Sell. |", "| By hand on selling. |"))
    project.edit("entities/Right.md", more="## Design\n\nBy hand in a section.")
    project.edit("index.md", more="## Order\n\nBy hand in the index.")
    project.edit("guides/how.md", ("Old words.", "By hand in a guide."))
    told = _sync(project, capsys)

    for words, page in (
        ("Words on the shop.", "entities/Shop.md"), ("Words on buying.", "entities/Shop.md"), ("By hand on selling.", "entities/Shop.md"),
        ("Words on the team.", "index.md"), ("By hand in the index.", "index.md"), ("By hand in a section.", "entities/Right.md"), ("By hand in a guide.", "guides/how.md"),
    ):
        assert project.place(words) == page
    assert re.findall(r"  git show (.*)", told) == [
        f"{left}:wiki/guides/how.md  # guides/how.md: the whole page", f"{left}:wiki/entities/Shop.md  # entities/Shop.md: Methods: sell"]


def test_lines_that_both_versions_have_do_not_hide_the_other_one(project, capsys):
    """Both branches describe a class with a code block. Somebody takes the wiki from one of them, and then adds a remark."""
    commits = {}
    for side, call in (("left", "buy"), ("right", "sell")):
        project.branch(side, {f"{side}.py": class_source(side.title())}, {"entities/Shop.md": f"What {side} thinks.\n\n```python\nshop.{call}()\n```"})
        if side == "left":
            project.edit("entities/Shop.md", ("| Buy. |", "| Words on buying. |"))
        commits[side] = project.finish()[:12]
    project.merge()
    project.resolve("checkout")

    project.edit("entities/Shop.md", more="## Remarks\n\nBy hand.")
    told = _sync(project, capsys)

    assert {project.place(words) for words in ("What right thinks.", "Words on buying.", "By hand.")} == {"entities/Shop.md"}
    assert re.findall(r"  git show (.*)", told) == [f"{commits['left']}:wiki/entities/Shop.md  # entities/Shop.md: Description"]


def test_what_only_one_branch_has_removed_or_moved_stays_like_that(project, capsys):
    """Somebody takes the wiki from the other branch, which still has the old texts."""
    lines = ["The shop is open.", "The shop is large.", "The shop is new."]
    project.note({"entities/Shop.md": "\n\n".join(lines), "entities/Base.md": "\n\n".join(lines), "modules/shop.md": "\n\n".join(lines)})
    project.edit("modules/base.md", more="## Warnings\n\nNot at night.")
    project.finish()
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Shop.md": f"{lines[0]}\n\n{lines[2]}", "entities/Base.md": "\n\n".join(lines[::-1])})
    project.edit("modules/base.md", ("## Warnings\n\nNot at night.\n", ""))
    project.note({"modules/shop.md": "_Auto-generated from `shop.py`._"})
    project.finish()
    project.branch("right", {"right.py": class_source("Right")})
    project.edit("modules/base.md", more="## Hints\n\nBring a bag.")
    project.edit("entities/Shop.md", ("| Buy. |", "| Words on buying. |"))
    project.finish()
    project.merge()
    project.resolve("checkout")

    assert "git show" not in _sync(project, capsys)

    shop, base = project.text("entities/Shop.md"), project.text("entities/Base.md")
    assert lines[1] not in shop and lines[0] in shop and "Words on buying." in shop
    assert [line for line in base.splitlines() if line in lines] == lines[::-1]
    assert "Not at night." not in project.text("modules/base.md") and "Bring a bag." in project.text("modules/base.md")
    assert lines[0] not in project.text("modules/shop.md")


def test_words_from_between_two_merges_follow_their_page_or_are_named(project, capsys):
    """The branch of the second merge has given the page another name, because it has another class with this name."""
    project.branch("left", {"left.py": class_source("Left")})
    project.branch("third", {"two.py": class_source("Shop", "Another shop.")})
    project.branch("right", {"right.py": class_source("Right")})
    project.merge()
    project.resolve("theirs")
    project.commit()
    project.note({"entities/Shop.md": "Words in between."})
    project.put("guides/later.md", "# Later\n\nWritten in between.\n")
    edited = project.commit()[:12]

    for way in project.ways("helper", "whole wiki of the third branch"):
        project.merge(other="third")
        if way == "helper":
            project.resolve(way)
        else:
            shutil.rmtree(project.wiki)
            project.git("checkout", "third", "--", "wiki")
            project.git("add", "-A")
        told = re.findall(r"  git show (.*)", _sync(project, capsys))

        if way == "helper":
            assert project.place("Words in between.") == "entities/shop_Shop.md" and project.place("Written in between.") == "guides/later.md" and told == []
        else:
            assert told == [f"{edited}:wiki/entities/Shop.md  # entities/shop_Shop.md: Description", f"{edited}:wiki/guides/later.md  # guides/later.md: the whole page"]


def test_texts_that_an_option_of_git_drops_come_back(project):
    """With this option, Git takes our version of all neighbouring lines, although each branch has changed another one."""
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Shop.md": "Words on the shop."})
    project.edit("entities/Shop.md", ("| Buy. |", "| Words on buying. |"))
    project.finish()
    project.branch("right", {"right.py": class_source("Right")})
    project.edit("entities/Shop.md", ("| Sell. |", "| Words on selling. |"))
    project.finish()

    project.git("merge", "-q", "--no-edit", "--strategy-option=ours", "left")
    assert "Words on buying." not in project.text("entities/Shop.md")
    project.sync()

    assert {project.place(f"Words on {what}.") for what in ("the shop", "buying", "selling")} == {"entities/Shop.md"}


def test_two_merges_keep_all_texts_and_name_those_that_give_way(project, capsys):
    """Each branch has changed another text of one page, and all of them the same text of another one."""
    commits = {}
    for side, old in (("left", "| Buy. |"), ("third", "| Sell. |"), ("right", "Shop text.")):
        project.branch(side, {f"{side}.py": class_source(side.title())}, {"modules/base.md": f"What {side} thinks."})
        project.edit("entities/Shop.md", (old, old.replace(old.strip("| "), f"Words of {side}.")))
        commits[side] = project.finish()[:12]

    for ways in project.ways("helper checkout", "ours theirs"):
        for other, way in zip(("left", "third"), ways.split()):
            project.merge(other=other)
            for row in project.resolve(way).get("unresolved", ()):
                assert row["path"] == "modules/base.md"
                page = project.text(row["path"])
                project.put(row["path"], re.sub(r"(?s)<<<<<<<[^\n]*\n(.*?)=======\n.*?>>>>>>>[^\n]*\n", r"\1", page))
            project.commit()
        told = _sync(project, capsys)

        assert {project.place(f"Words of {side}.") for side in commits} == {"entities/Shop.md"}
        taken = "third" if ways == "ours theirs" else "right"
        assert project.place(f"What {taken} thinks.") == "modules/base.md"
        assert set(re.findall(r"  git show (.*)", told)) == {
            f"{commit}:wiki/modules/base.md  # modules/base.md: Description" for side, commit in commits.items() if side != taken}


@pytest.mark.parametrize("committed", [False, True], ids=["open", "committed"])
def test_taking_the_wiki_of_a_branch_later_is_no_edit(project, capsys, committed):
    """The merge has combined both branches, and its index is already the one of the other branch."""
    commits = {}
    for side in ("left", "right"):
        project.branch(side, {f"{side}.py": class_source(side.title())}, {"entities/Base.md": f"What {side} thinks.", f"entities/{side.title()}.md": f"Words of {side}."})
        commits[side] = project.git("rev-parse", "HEAD")[:12]
    project.merge()
    project.resolve("theirs")
    project.commit()

    project.git("checkout", "left", "--", "wiki")
    if committed:
        project.commit()
    told = _sync(project, capsys)

    for side in commits:
        assert project.place(f"Words of {side}.") == f"entities/{side.title()}.md"
    assert project.place("What left thinks.") == "entities/Base.md"
    assert f"git show {commits['right']}:wiki/entities/Base.md  # entities/Base.md: Description" in told


@pytest.mark.parametrize("taken", ["HEAD", "MERGE_HEAD"])
def test_a_conflict_on_a_page_with_a_new_name_needs_no_other_command(project, capsys, taken):
    """Git leaves it in the file with the new name, which only one of the branches has."""
    project.branch("left", {"two.py": class_source("Shop", "Another shop.")}, {"entities/shop_Shop.md": "Words of the left branch."})
    project.branch("right", {}, {"entities/Shop.md": "Words of the right branch."})
    mine, other = ("right", "left") if taken == "HEAD" else ("left", "right")
    commit = project.git("rev-parse", other)[:12]
    assert "wiki/entities/shop_Shop.md" in project.merge()

    project.git("checkout", taken, "--", "wiki")
    told = _sync(project, capsys)

    assert project.pages() == {"Base", "shop_Shop", "two_Shop"}
    assert project.place(f"Words of the {mine} branch.") == "entities/shop_Shop.md"
    assert f"git show {commit}:wiki/entities/{'shop_Shop' if other == 'left' else 'Shop'}.md  # entities/shop_Shop.md: Description" in told


def test_a_page_of_a_person_and_one_of_a_class_can_have_the_same_name(project, capsys):
    """One branch has the page, and the other one adds the class."""
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Left.md": "Words on the class."})
    project.branch("right", {"right.py": class_source("Right")})
    project.put("entities/Left.md", "# Left\n\nMy own page.\n")
    right = project.finish()[:12]

    for way in project.ways("ours", "theirs", "helper", "mixed"):
        assert "wiki/entities/Left.md" in project.merge()
        result = project.resolve(way if way != "mixed" else "theirs")
        if way == "mixed":
            # The index of the other branch says that this file belongs to the class.
            project.git("checkout", "right", "--", "wiki/entities/Left.md")
        if way in ("ours", "mixed"):
            with pytest.raises(api.WorkspaceStateError, match="Occupied target has no verified outgoing owner: 'entities/Left.md'"):
                api.sync_wiki("src", "wiki")
            (project.wiki / "entities/Left.md").rename(project.wiki / "guides/left.md")
        elif way == "helper":
            assert [row["path"] for row in result["unresolved"]] == ["entities/Left.md"]
            assert "a person has created a page in one branch" in result["unresolved"][0]["reason"]
            project.git("checkout", "--theirs", "--", "wiki/entities/Left.md")
        told = _sync(project, capsys)

        assert project.place("Words on the class.") == "entities/Left.md"
        if way in ("ours", "mixed"):
            assert project.place("My own page.") == "guides/left.md"
        assert (f"git show {right}:wiki/entities/Left.md  # entities/Left.md: the whole page" in told) is (way in ("theirs", "helper"))


@pytest.mark.parametrize("person", ["left", "right"])
def test_a_page_of_a_person_can_have_a_name_that_only_differs_in_case(project, capsys, person):
    """Then some systems only have one of the two files after the merge, and Git does not ask about it."""
    for branch in ("left", "right"):
        if branch == person:
            project.branch(branch, {f"{branch}.py": class_source(branch.title())})
            project.put("entities/URL.md", "# URL\n\nMy own page.\n")
            commit = project.finish()[:12]
        else:
            project.branch(branch, {f"{branch}.py": class_source("Url")}, {"entities/Url.md": "Words on the class."})

    for way in project.ways("ours", "theirs", "folder"):
        project.merge()
        project.resolve(way)
        own = [file for file in (project.wiki / "entities").iterdir() if "My own page." in file.read_text(encoding="utf-8")]
        for file in own:
            with pytest.raises(api.WorkspaceStateError, match=f"(Occupied target has no verified outgoing owner|Portable page filename collision): 'entities/{file.name}'"):
                api.sync_wiki("src", "wiki")
            file.rename(project.wiki / "guides/address.md")
        told = _sync(project, capsys)

        assert project.place("Words on the class.") == "entities/Url.md"
        if own:
            assert project.place("My own page.") == "guides/address.md"
        assert (f"git show {commit}:wiki/entities/URL.md  # entities/URL.md: the whole page" in told) is not bool(own)


@pytest.mark.parametrize("later", [False, True], ids=["at once", "later"])
def test_methods_in_other_files_of_both_branches_follow_the_source(tmp_path, monkeypatch, later):
    """The file of the class is the same everywhere. Only its methods in other files differ."""
    link_methods(monkeypatch, "box.py", "left.py", "right.py")
    left, right = ({f"{side}_{number}": f"Returns {number}." for number in range(6)} for side in ("left", "right"))
    project = Project(tmp_path / "project", monkeypatch)
    project.start({"box.py": 'class Box:\n    """A box."""\n', "left.py": functions_source(**left), "right.py": functions_source(**right)})
    left["left_0"], right["right_9"] = "Returns nothing.", "Returns 9."
    project.branch("left", {"left.py": functions_source(**left)})
    project.branch("right", {"right.py": functions_source(**right)})
    project.merge()
    if later:
        # Nobody has run a sync for the merge before the next change.
        project.resolve("helper")
        project.commit()
        right["right_8"], left["left_0"] = right.pop("right_9"), "Returns zero."
        project.write({"left.py": functions_source(**left), "right.py": functions_source(**right)})
    for way in project.ways(*(() if not later else ("nothing",))):
        if not later:
            project.resolve(way)
        project.finish()
        assert method_texts(project.text("entities/Box.md")) == {**left, **right}


def test_edited_text_of_one_of_two_methods_with_the_same_name_stays_after_a_merge(tmp_path, monkeypatch):
    link_methods(monkeypatch, "box.py", "left.py", "right.py")
    project = Project(tmp_path / "project", monkeypatch)
    twice = functions_source(open="Opens on Unix.") + "\n" + functions_source(open="Opens on Windows.")
    right = {f"right_{number}": f"Returns {number}." for number in range(6)}
    project.start({"box.py": 'class Box:\n    """A box."""\n', "left.py": twice, "right.py": functions_source(**right)})
    project.branch("left", {})
    project.edit("entities/Box.md", ("Opens on Windows.", "Mine."), ("## Methods", "## Notes\n\nBy hand.\n\n## Methods"))
    project.finish()
    project.branch("right", {"right.py": functions_source(**right, right_9="Returns 9.")})
    project.merge()
    for way in project.ways("helper"):
        project.resolve(way)
        project.finish()
        page = project.text("entities/Box.md")
        assert "Opens on Unix. |\n| `open` | `()` | — | Mine. |\n" in page and "Returns 9." in page
        assert "## Notes\n\nBy hand.\n\n## Methods" in page

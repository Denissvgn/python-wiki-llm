"""After a merge, each text is on the page of its class or file, however the branches have moved and renamed them."""

from __future__ import annotations

import contextlib
import json
import re
import subprocess

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services.wiki_commits import WikiCommits
from llm_wiki_engine.historical_sources import STALE_HEADER
from llm_wiki_engine.source_retirement import SOURCE_MEMBER_REMOVED_HEADER
from llm_wiki_engine.source_selection import SOURCE_SELECTION_SCHEMA_VERSION
from llm_wiki_engine.sync_manifest import SyncManifest

from tests.merged_branches import MOST_WAYS, PLACES, Project, class_source, job_source


@pytest.fixture
def project(tmp_path, monkeypatch):
    return Project(tmp_path / "project", monkeypatch)


def _records(project: Project, page: str) -> set[str]:
    state = SyncManifest.load(project.wiki).maintenance_state
    assert state is not None
    return {record for record, row in state["observations"].items() if row["target"]["canonical_path"] == page}


def test_a_class_that_one_branch_has_moved_and_the_other_one_has_kept_has_two_pages(project):
    """Git removes the page that the first branch has renamed, but the merged source needs it."""
    project.start({"one.py": class_source("Shop", "First."), "two.py": class_source("Box")}, {"entities/Shop.md": "Words from before."})
    project.branch("left", {"one.py": class_source("Shop", "First.", "return 2")})
    project.branch("right", {
        "one.py": "NUMBER = 1\n", "two.py": class_source("Box") + "\n\n" + class_source("Shop", "First."), "three.py": class_source("Shop", "Third.")})

    for way in project.ways():
        assert "src/one.py" in project.merge()
        project.git("checkout", "--theirs", "--", "src/one.py")
        project.git("add", "src/one.py")

        project.resolve(way)
        project.sync()

        assert project.pages() == {"Box", "one_Shop", "two_Shop", "three_Shop"}
        assert "Words from before." in project.text("entities/one_Shop.md")
        assert "Words from before." in project.text("entities/two_Shop.md")
        assert "Third." in project.text("entities/three_Shop.md")


def test_a_docstring_from_a_file_that_one_branch_has_removed_is_no_text_of_a_person(project):
    """The state of that branch does not know the docstring any more, only an earlier one does."""
    project.start({"base.py": class_source("Base", "Text of the base."), "other.py": class_source("Other")})
    project.branch("left", {"base.py": class_source("Base", "Text of the base.", "return 2")})
    project.branch("third", {"third.py": class_source("Third")})
    project.branch("right", {"base.py": class_source("Base", "Text of the right branch.")})
    project.branch("right", {"base.py": None}, start="right")

    for way in project.ways():
        assert "src/base.py" in project.merge()
        project.git("checkout", "--theirs", "--", "src/base.py")
        project.git("add", "src/base.py")

        project.resolve(way)
        if way == "theirs":  # Git leaves this branch out of the history of the page after another merge.
            project.commit()
            project.merge(other="third")
            project.resolve("ours")
        project.sync()

        for page in ("entities/Base.md", "modules/base.md"):
            assert "Text of the base." in project.text(page) and "Text of the right branch." not in project.text(page)


def test_a_class_name_that_both_branches_add_gets_a_page_for_each(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Shop")}, {"entities/Shop.md": "Words of the left shop."})
    project.branch("right", {"right.py": class_source("Shop")}, {"entities/Shop.md": "Words of the right shop."})

    for way in project.ways(*MOST_WAYS):
        assert "wiki/entities/Shop.md" in project.merge()
        project.resolve(way)
        project.sync()

        assert project.pages() == {"Base", "left_Shop", "right_Shop"}
        assert project.place("Words of the left shop.") == "entities/left_Shop.md"
        assert project.place("Words of the right shop.") == "entities/right_Shop.md"


def test_a_page_that_one_branch_has_renamed_keeps_the_text_of_the_other_one(project):
    """A second class with the same name gives both of them a longer name."""
    project.start({"base.py": class_source("Shop")})
    project.branch("left", {"left.py": class_source("Shop", "Another shop.")})
    project.branch("right", {"right.py": class_source("Right")}, {"entities/Shop.md": "Words on the first shop."})
    records = _records(project, "entities/Shop.md")

    for way in project.ways(*MOST_WAYS):
        project.merge()
        project.resolve(way)
        project.sync()

        assert project.pages() == {"Right", "base_Shop", "left_Shop"}
        assert project.place("Words on the first shop.") == "entities/base_Shop.md"
        if way == "ours":  # The index of this branch knows the records of its page.
            assert _records(project, "entities/base_Shop.md") == records


def test_a_text_that_git_has_brought_to_the_new_name_of_its_page_stays_there(project):
    """Each branch gives the page another name, because other classes with the same name come and go."""
    two = class_source("Shop", "First.") + "\n\n" + class_source("Shop", "Second.").replace("go", "run")
    project.start({"lib/one.py": two, "two.py": class_source("Shop", "Third.")})
    project.branch("left", {"two.py": None}, {"entities/Shop_2.md": "Words on the second shop."})
    project.branch("right", {"one.py": class_source("Shop", "Fourth.")})

    for way in project.ways():
        assert {"wiki/entities/Shop_2.md", "wiki/entities/lib_one_Shop_2.md"} <= project.merge()
        project.resolve(way)
        assert "Words on the second shop." in "".join(path.read_text(encoding="utf-8") for path in project.wiki.glob("entities/*.md"))
        project.sync()

        assert "## Methods" in project.text(page := project.place("Words on the second shop.")) and "`run`" in project.text(page)


def test_two_texts_on_a_page_that_one_branch_has_renamed_wait_for_a_person(project):
    """Git follows the page to its new name, and leaves the conflict there."""
    project.start({"one.py": class_source("Shop")}, {"entities/Shop.md": "Words from before."})
    project.branch("left", {"two.py": class_source("Shop", "Second.")}, {"entities/one_Shop.md": "Words of the left branch."})
    project.branch("right", {}, {"entities/Shop.md": "Words of the right branch."})
    assert "wiki/entities/one_Shop.md" in project.merge()

    result = project.resolve("helper")

    assert [row["path"] for row in result["unresolved"]] == ["entities/one_Shop.md"]
    text = project.text("entities/one_Shop.md")
    assert "Words of the left branch." in text and "Words of the right branch." in text
    (project.wiki / "entities/one_Shop.md").write_text(
        re.sub(r"(?s)<<<<<<<.*>>>>>>>[^\n]*", "Words of both branches.", text), encoding="utf-8", newline="\n")
    project.sync()
    assert project.pages() == {"one_Shop", "two_Shop"}
    assert project.place("Words of both branches.") == "entities/one_Shop.md"


def test_the_text_on_a_file_that_is_gone_does_not_get_lost_with_its_page_name(project):
    """One branch gives the name of its page to a new file, and the other one writes on it."""
    project.start({"lib/one.py": class_source("Shop"), "keep.py": class_source("Keep")})
    project.branch("left", {"lib/one.py": None})
    project.branch("left", {"one.py": 'def number():\n    """Return a number."""\n    return 1\n'}, start="left")
    project.branch("right", {}, {"modules/one.md": "Words on the old file."})

    for way in project.ways():
        project.merge()
        project.resolve(way)
        project.sync()

        assert "**Path:** `one.py`" in project.text("modules/one.md") and "Words" not in project.text("modules/one.md")
        assert project.text(project.place("Words on the old file.")).startswith(STALE_HEADER)


def test_a_class_with_a_new_name_and_a_new_page_keeps_the_text_of_the_other_branch(project):
    project.start({"one.py": class_source("_Shop", "First.")})
    project.branch("left", {"one.py": class_source("Shop", "First."), "two.py": class_source("Shop", "Second.")})
    project.branch("right", {}, {"entities/Shop.md": "Words on the first shop."})
    project.branch("right", {"three.py": class_source("Shop", "Third.")}, start="right")

    for way in project.ways():
        project.merge()
        project.resolve(way)
        project.sync()

        assert project.pages() == {"one_Shop", "two_Shop", "three_Shop"}
        assert project.place("Words on the first shop.") == "entities/one_Shop.md"


def test_a_class_that_one_branch_has_moved_keeps_the_text_that_the_other_one_changes(project):
    project.start({"base.py": class_source("Shop"), "keep.py": class_source("Keep")}, {"entities/Shop.md": "First words."})
    project.branch("left", {}, {"entities/Shop.md": "Better words."})
    project.branch("right", {"base.py": class_source("Shop", "Another shop."), "moved.py": class_source("Shop") + class_source("Till")})
    page = project.place("First words.")
    assert page != "entities/Shop.md"

    project.merge()
    project.resolve("helper")
    project.sync()

    assert project.place("Better words.") == page
    assert "First words." not in "".join(project.text(f"entities/{name}.md") for name in project.pages())


@pytest.mark.parametrize("other", [{"two.py": class_source("Shop", "Third.")}, {"right.py": class_source("Right")}], ids=["new name", "same name"])
def test_the_page_of_a_definition_that_stays_does_not_get_the_docstring_of_a_removed_one(project, other):
    """The pages of both have the same first lines, and one takes the name of the other one."""
    first, second = class_source("Shop", "First."), 'class Shop:\n    def run(self):\n        """Run it."""\n        return 2\n'
    project.start({"one.py": f"{first}\n\n{second}"}, {"modules/one.md": "A file."} if "two.py" in other else {"entities/Shop.md": "First. That is what I call it."})
    project.branch("left", {"one.py": second})
    project.branch("right", other)

    for way in project.ways():
        project.merge()
        project.resolve(way)
        project.sync()

        page = project.text("entities/one_Shop.md" if "two.py" in other else "entities/Shop.md")
        assert "`run`" in page and "First." not in page and "`go`" not in page


def test_two_classes_that_share_a_page_name_keep_their_own_texts(project):
    """Both branches add a file with this name. In the merge, only one of the two is left."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"new.py": 'class _Shop:\n    def go(self):\n        return 1\n'}, {"entities/Shop.md": "Words on the private shop."})
    project.branch("right", {"new.py": 'class Shop:\n    """Sells."""\n'})

    for way in project.ways("theirs", "helper"):
        assert {"src/new.py", "wiki/entities/Shop.md"} <= project.merge()
        project.git("checkout", "--ours", "--", "src/new.py")
        project.git("add", "src/new.py")
        project.resolve(way)
        project.sync()

        assert project.text("entities/Shop.md").startswith("# Shop\n") and "Sells." in project.text("entities/Shop.md")
        assert project.text(project.place("Words on the private shop.")).startswith(SOURCE_MEMBER_REMOVED_HEADER)


@pytest.mark.parametrize("words", [None, "Words on the second one."], ids=["same text", "own text"])
def test_a_page_that_both_branches_rename_gets_no_lines_of_another_one(project, words):
    """Git compares the renamed page of one branch with the former page that the other one has under its old name."""
    first, second = class_source("Config", "First."), class_source("Config", "Second.").replace("go", "run")
    project.start({"lib/one.py": f"{first}\n\n{second}", "two.py": class_source("Config", "Third.")})
    project.branch("left", {"two.py": None, "lib/one.py": f"{first.replace('Config:', '_Config:')}\n\n{second}"})
    if words is not None:
        page = next(path for path in project.pages() if "`run`" in project.text(f"entities/{path}.md"))
        project.note({f"entities/{page}.md": words})
        api.sync_wiki("src", "wiki")
        project.commit()
    project.branch("right", {"two.py": None})

    for way in project.ways():
        project.merge()
        project.resolve(way)
        project.sync()

        page = project.text(next(f"entities/{path}.md" for path in project.pages() if project.text(f"entities/{path}.md").startswith("# Config\n")))
        assert "`run`" in page and "`go`" not in page and "First." not in page and (words or "Second.") in page


def test_the_page_of_a_removed_file_stays_history_under_its_new_name(project):
    """One branch removes the file, and the other one gives its page a new name."""
    project.start({"one.py": class_source("Shop", "First.")})
    project.branch("left", {"one.py": None})
    project.branch("right", {"two.py": class_source("Shop", "Second.")})

    for way in project.ways():
        project.merge()
        project.resolve(way)
        project.sync()

        assert "Second." in project.text("entities/Shop.md")
        assert project.text(project.place("**Location:** `one.py:1`")).startswith(STALE_HEADER)
        assert project.text(project.place("**Path:** `one.py`")).startswith(STALE_HEADER)


def test_a_file_that_one_branch_has_removed_and_the_merge_keeps_has_its_texts(project):
    """Its pages are history on one side. The other one has changed the file and has written on them."""
    project.start({"base.py": class_source("Base"), "other.py": class_source("Other")})
    project.branch("left", {"base.py": class_source("Base", body="return 2")}, {"entities/Base.md": "Words on the class.", "modules/base.md": "Words on the file."})
    project.branch("right", {"base.py": None})

    for way in project.ways():
        assert "src/base.py" in project.merge()
        project.git("checkout", "--theirs", "--", "src/base.py")
        project.git("add", "src/base.py")
        project.resolve(way)
        project.sync()

        assert project.pages() == {"Base", "Other"} and project.pages("modules") == {"base", "other"}
        assert project.place("Words on the class.") == "entities/Base.md" and project.text("entities/Base.md").startswith("# Base\n")
        assert project.place("Words on the file.") == "modules/base.md" and project.text("modules/base.md").startswith("# base Module\n")


def test_a_file_that_one_branch_has_removed_and_the_other_one_has_changed_has_one_history_page(project):
    project.start({"base.py": class_source("Base"), "gone.py": class_source("Gone")}, {"entities/Gone.md": "Words on the class.", "modules/gone.md": "Words on the file."})
    project.branch("left", {"gone.py": None})
    project.branch("right", {"gone.py": class_source("Gone", body="return 2")})

    for way in project.ways():
        assert "src/gone.py" in project.merge()
        project.git("rm", "-qf", "src/gone.py")
        project.resolve(way)
        project.sync()

        assert project.pages() == {"Base", "Gone"} and project.pages("modules") == {"base", "gone"}
        assert project.place("Words on the class.") == "entities/Gone.md" and project.place("Words on the file.") == "modules/gone.md"


def test_a_text_on_a_file_that_is_gone_stays_away_from_a_similar_new_file(project):
    """One branch has replaced the file and has seen that the new one is another one. The other branch only knows the old one."""
    functions = "".join(f"def step{number}(a):\n    return a\n\n\n" for number in range(4))
    project.start({"pkg/util.py": functions, "base.py": class_source("Base")})
    project.branch("left", {}, {"modules/util.md": "Words on the old file."})
    project.branch("right", {"pkg/util.py": None})
    project.branch("right", {"util.py": functions + "def another(b):\n    return b\n"}, start="right")

    for way in project.ways(*MOST_WAYS):
        project.merge()
        project.resolve(way)
        project.sync()

        page = project.text(project.place("Words on the old file."))
        assert page.startswith(STALE_HEADER) and "**Path:** `pkg/util.py`" in page
        assert "**Path:** `util.py`" in project.text("modules/util.md")


def test_the_text_on_a_class_that_is_gone_stays_away_from_one_that_has_been_next_to_it(project):
    """One branch has moved the class, and the other one has added another one with this name. The merge drops the first one."""
    project.start({"one.py": class_source("Shop", "First."), "keep.py": class_source("Keep")}, {"entities/Shop.md": "Words on the first shop."})
    project.branch("left", {"two.py": class_source("Shop", "First."), "new.py": class_source("Box")})
    project.branch("right", {"one.py": None, "new.py": class_source("Shop", "First.")})

    for way in project.ways(*MOST_WAYS):
        assert "src/new.py" in project.merge()
        project.write({"new.py": class_source("Box")})
        project.git("add", "src/new.py")
        project.resolve(way)
        project.sync()

        pages = [project.text(f"entities/{name}.md") for name in project.pages()]
        former = [page for page in pages if "Words on the first shop." in page]  # Each branch had it at another place.
        assert former and all(page.startswith((STALE_HEADER, SOURCE_MEMBER_REMOVED_HEADER)) for page in former)
        assert any("`two.py:1`" in page for page in pages if page not in former)


def test_a_class_that_one_branch_has_moved_and_the_other_one_has_copied_keeps_its_text(project):
    project.start({"one.py": class_source("Shop", "First."), "keep.py": class_source("Keep")})
    project.branch("left", {"one.py": None, "two.py": class_source("Shop", "First.")}, {"entities/Shop.md": "Words on the moved shop."})
    project.branch("right", {"two.py": class_source("Shop", "First.")})

    for way in project.ways():
        project.merge()
        project.resolve(way)
        project.sync()

        page = project.text(project.place("Words on the moved shop."))
        assert "**Location:** `two.py:1`" in page and not page.startswith((STALE_HEADER, SOURCE_MEMBER_REMOVED_HEADER))


def test_a_class_that_one_branch_has_moved_and_the_merge_removes_has_one_history_page(project):
    """Git merges the page of the class at its new place with the notice that it is gone from the old one."""
    project.start({"old.py": class_source("Mover"), "other.py": class_source("Other")}, {"entities/Mover.md": "Words on the class."})
    project.branch("left", {"old.py": None, "new.py": class_source("Mover")})
    project.branch("right", {"old.py": None})

    for way in project.ways():
        project.merge()
        (project.root / "src/new.py").unlink()
        project.resolve(way)
        project.sync()

        assert project.place("Words on the class.") == "entities/Mover.md" and project.pages() == {"Mover", "Other"}


def test_a_history_page_brings_no_old_docstring_to_the_page_of_a_new_file(project):
    """One branch has added and removed a file. The other one has added a file with the same name."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"new.py": class_source("Shop", "An old text.").replace("Go Shop.", "An old step.")}, {"modules/new.md": "Words on the old file."})
    project.branch("left", {"new.py": None}, start="left")
    project.branch("right", {"new.py": class_source("Shop", "A new text.")})

    for way in project.ways(*MOST_WAYS):
        project.merge()
        project.resolve(way)
        project.sync()

        pages = [project.text("modules/new.md"), project.text("entities/Shop.md")]
        assert all("A new text." in page for page in pages) and "Go Shop." in pages[1]
        assert not any(text in page for text in ("An old text.", "An old step.") for page in pages)


def test_page_names_that_only_differ_in_case_are_two_pages(project):
    """On some systems, Git can only check out one of the two files."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("URL", "Left.")}, {"entities/URL.md": "Words of the left branch."})
    project.branch("right", {"right.py": class_source("Url", "Right.")}, {"entities/Url.md": "Words of the right branch."})

    for way in project.ways("theirs", "helper"):
        project.merge()
        project.resolve(way)
        project.sync()

        assert "**Location:** `left.py:1`" in project.text(project.place("Words of the left branch."))
        assert "**Location:** `right.py:1`" in project.text(project.place("Words of the right branch."))


@pytest.mark.parametrize("name", ["URL", "Url"])
def test_an_edit_on_a_page_with_such_a_name_stays(project, name):
    project.start({"base.py": class_source("Base")})
    for branch, other in (("left", "URL"), ("right", "Url")):
        project.branch(branch, {f"{branch}.py": class_source(other)}, {f"entities/{other}.md": f"Words of the {branch} branch."})

    project.merge()
    project.resolve("ours")
    page = f"entities/{name}.md"
    location = re.search(r"`(left|right)\.py:1`", project.text(page))  # Some systems have one file for both, with the page of either class.
    project.edit(page, ("Words of the ", "More words. Words of the "))
    project.sync(again_later=True)

    assert location is not None and location[0] in project.text(project.place("More words."))
    assert "**Location:** `left.py:1`" in project.text(project.place("Words of the left branch."))
    assert "**Location:** `right.py:1`" in project.text(project.place("Words of the right branch."))


def test_a_page_of_a_person_that_two_branches_have_moved_is_not_in_the_way(project):
    """The current branch still has it, with a third name that only differs in case."""
    project.start({"base.py": class_source("Base")})
    project.put("entities/url.md", "# url\n\nMy own page.\n")
    project.finish()
    for branch, name in (("left", "URL"), ("right", "Url")):
        project.git("checkout", "-q", "-B", branch, "base")
        (project.wiki / "entities/url.md").rename(project.wiki / "guides/address.md")
        project.commit()  # Otherwise, Git can keep this name for the next page.
        project.branch(branch, {f"{branch}.py": class_source(name)}, {f"entities/{name}.md": f"Words of the {branch} branch."}, start="HEAD")
    project.branch("main", {"main.py": class_source("Main")})

    for branch in ("left", "right"):
        project.merge(other=branch)
        project.resolve("ours")
        project.commit()
    project.sync(again_later=True)

    assert project.place("My own page.") == "guides/address.md"
    assert "**Location:** `left.py:1`" in project.text(project.place("Words of the left branch."))
    assert "**Location:** `right.py:1`" in project.text(project.place("Words of the right branch."))


def test_texts_for_different_methods_come_together_on_the_page_that_stays(project):
    methods = 'class Shop:\n    """Shop text."""\n\n    def buy(self):\n        """Buy."""\n\n    def sell(self):\n        """Sell."""\n'
    project.start({"base.py": methods, "keep.py": class_source("Keep")})
    project.branch("left", {})
    page = project.wiki / "entities/Shop.md"
    page.write_text(project.text("entities/Shop.md").replace("| Buy. |", "| Words on buying. |"), encoding="utf-8", newline="\n")
    api.sync_wiki("src", "wiki")
    project.commit()
    project.branch("right", {"other.py": class_source("Shop", "Another shop.")}, {"entities/base_Shop.md": "Words on the shop."})

    project.merge()
    project.resolve("helper")
    project.sync()

    assert project.pages() == {"Keep", "base_Shop", "other_Shop"}
    assert project.place("Words on buying.") == project.place("Words on the shop.") == "entities/base_Shop.md"


def test_a_class_that_both_branches_add_has_the_texts_of_both(project):
    """The page has another name in each branch, and the docstrings differ a little."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"shop.py": class_source("Shop", "A shop with a till."), "other.py": class_source("Shop", "Another shop.")},
                   {"entities/shop_Shop.md": "Words on the shop."})
    project.branch("right", {"shop.py": class_source("Shop", "A shop.")})
    page = project.wiki / "entities/Shop.md"
    page.write_text(project.text("entities/Shop.md").replace("| Go Shop. |", "| Words on going. |"), encoding="utf-8", newline="\n")
    api.sync_wiki("src", "wiki")
    project.commit()

    assert "src/shop.py" in project.merge()
    project.write({"shop.py": class_source("Shop", "A shop.")})
    project.resolve("helper")
    project.sync()

    assert project.pages() == {"Base", "other_Shop", "shop_Shop"}
    assert project.place("Words on going.") == project.place("Words on the shop.") == "entities/shop_Shop.md"


def test_two_texts_about_one_class_on_two_pages_stay_side_by_side(project, capsys):
    project.start({"base.py": class_source("Shop")})
    project.branch("left", {}, {"entities/Shop.md": "Words of the left branch."})
    project.branch("right", {"other.py": class_source("Shop", "Another shop.")}, {"entities/base_Shop.md": "Words of the right branch."})

    project.merge()
    project.resolve("helper")
    # Without a search for renamed files, Git leaves both pages as they are.
    for side, page in (("left", "Shop"), ("right", "base_Shop")):
        project.git("checkout", side, "--", f"wiki/entities/{page}.md")
    project.run("sync", *PLACES)

    assert "KEEP entities/Shop.md: both branches have changed the same text about Shop in base.py (Description)." in capsys.readouterr().out
    assert project.place("Words of the right branch.") == "entities/base_Shop.md"
    former = project.text(project.place("Words of the left branch."))
    assert former.startswith((STALE_HEADER, SOURCE_MEMBER_REMOVED_HEADER))
    project.sync()


def test_pages_of_two_classes_that_git_has_mixed_are_taken_apart(project):
    """One file name stands for another class in each branch, and both changes fit into one text."""
    project.start({"a.py": class_source("Shop", "First."), "b/a.py": class_source("Shop", "Second.")})
    first, second = (next(name for name in sorted(project.pages()) if f"**Location:** `{source}:1`" in project.text(f"entities/{name}.md"))
                     for source in ("a.py", "b/a.py"))
    project.branch("left", {"a.py": None})
    project.branch("right", {}, {f"entities/{first}.md": "Words on the first shop.", f"entities/{second}.md": "Words on the second shop."})

    project.merge()
    project.resolve("helper")
    project.sync()

    assert "`a.py:1`" in project.text(project.place("Words on the first shop."))
    assert "`b/a.py:1`" in project.text(project.place("Words on the second shop."))


def test_a_page_that_git_takes_for_another_one_gets_its_own_text(project):
    """The pages of small classes look alike, and Git carries a change from a renamed file to the most similar one."""
    project.start({"one.py": class_source("Shop", "First."), "two.py": class_source("Shop", "Second.")})
    project.branch("left", {"one.py": None, "three.py": class_source("Box", "Third.")})
    project.branch("right", {}, {"entities/two_Shop.md": "Words on the second shop.", "entities/one_Shop.md": "Words on the first shop."})

    for way in project.ways():
        project.merge()
        project.resolve(way)
        project.sync(again_later=True)

        assert "Third." in project.text("entities/Box.md")
        assert "**Location:** `two.py:1`" in project.text(project.place("Words on the second shop."))
        assert "**Location:** `one.py:1`" in project.text(project.place("Words on the first shop."))


def test_a_new_docstring_of_the_other_branch_is_no_text_of_a_person(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"base.py": class_source("Base", "Words from the left source.")})
    project.branch("right", {"base.py": class_source("Base", "Words from the right source.")})

    for way in project.ways():
        assert "src/base.py" in project.merge()
        project.write({"base.py": class_source("Base", "What both agree on.")})
        project.resolve(way)
        project.sync()

        assert "What both agree on." in project.text("entities/Base.md")
        assert "Words from" not in project.text("entities/Base.md") + project.text("modules/base.md")


def test_the_text_on_a_workflow_page_follows_a_new_name_or_is_named(project, capsys):
    """If somebody takes the page of the other branch, the sync says where the text is."""
    project.start({**{f"s{step}.py": f"def step{step}(a):\n    return a\n" for step in range(1, 4)}, "job.py": job_source("run_job", 1, 2, 3)})
    project.git("checkout", "-q", "-B", "left", "base")
    page = project.wiki / "workflows/run_job.md"
    page.write_text(re.sub(r"(?s)(## Behavior\n\n).*", r"\1Words on the job.\n", page.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    api.sync_wiki("src", "wiki")
    left = project.commit()
    project.branch("right", {"job.py": job_source("run_task", 1, 2, 3)})

    capsys.readouterr()
    for way in project.ways(*MOST_WAYS):
        project.merge()
        project.resolve(way)
        project.run("sync", *PLACES)
        project.sync()

        assert project.pages("workflows") == {"run_task"}
        told = f"git show {left[:12]}:wiki/workflows/run_job.md  # workflows/run_job.md: Behavior" in capsys.readouterr().err
        assert told is ("Words on the job." not in project.text("workflows/run_task.md")) is (way not in ("theirs", "helper"))


def test_an_index_can_name_a_class_for_the_page_of_a_person(project):
    """One branch has given the class another name, and a person has then used the free one there."""
    project.start({"one.py": class_source("Shop")})
    project.branch("left", {"two.py": class_source("Shop", "Another shop.")})
    project.put("entities/Shop.md", "# Shop\n\nMy own page.\n")
    project.finish()
    project.branch("right", {}, {"entities/Shop.md": "Words on the class."})

    for way in project.ways("ours", "theirs"):
        project.merge()
        project.resolve(way)
        project.git("checkout", "left", "--", "wiki/entities/Shop.md")
        project.sync(again_later=True)

        assert project.text("entities/Shop.md") == "# Shop\n\nMy own page.\n"
        assert project.place("Words on the class.") == "entities/one_Shop.md"
        assert "**Location:** `two.py:1`" in project.text("entities/two_Shop.md")


@pytest.mark.parametrize("page", ["entities/Shop.md", "modules/shop.md"])
def test_an_index_can_name_something_that_is_gone_for_the_page_of_a_person(project, page):
    """Otherwise, this sync or a later one would mark the page as history, or remove it."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"shop.py": class_source("Shop")}, {"entities/Shop.md": "Words on the class."})
    project.edit("modules/shop.md", more="## Notes\n\nWords on the file.")
    project.finish()
    project.branch("right", {"right.py": class_source("Right")})
    project.put(page, "# Shop\n\nMy own page.\n")
    project.finish()

    project.merge()
    project.resolve("theirs")
    project.git("checkout", "right", "--", f"wiki/{page}")
    project.write({"shop.py": None})
    project.sync(again_later=True)

    assert project.text(page) == "# Shop\n\nMy own page.\n"
    for words in ("Words on the class.", "Words on the file."):
        assert project.text(project.place(words)).startswith((STALE_HEADER, SOURCE_MEMBER_REMOVED_HEADER))


@pytest.mark.parametrize("page", ["entities/Shop.md", "modules/shop.md"])
def test_a_page_of_a_person_does_not_leave_with_a_source(project, page):
    """The selection of sources changes before the sync, and the index names a class or file for this page."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"shop.py": class_source("Shop")})
    project.branch("right", {"right.py": class_source("Right")})
    project.put(page, "# Shop\n\nMy own page.\n")
    project.finish()

    project.merge()
    project.resolve("theirs")
    project.git("checkout", "right", "--", f"wiki/{page}")
    selection = project.root / "src/.llm-wiki/source-selection.json"
    selection.parent.mkdir(exist_ok=True)
    selection.write_text(json.dumps({
        "schema_version": SOURCE_SELECTION_SCHEMA_VERSION, "include": ["base.py", "right.py"], "exclude": []}), encoding="utf-8")
    for _ in range(2):
        api.sync_wiki("src", "wiki", source_selection=".llm-wiki/source-selection.json")
        assert project.text(page) == "# Shop\n\nMy own page.\n"
        assert {"Base", "Right"} <= project.pages() <= {"Base", "Right", "Shop"}


def test_a_page_of_a_person_gives_way_if_nobody_can_move_it(project, capsys):
    """Only together, both branches leave a single class, so that its page needs this name."""
    project.start({f"{name}.py": class_source("Shop", f"The {name} one.") for name in ("one", "two", "three")}, {"entities/three_Shop.md": "Words on the class."})
    project.branch("left", {"one.py": None})
    project.put("entities/Shop.md", "# Shop\n\nMy own page.\n")
    left = project.finish()[:12]
    project.branch("right", {"two.py": None})

    for way in project.ways("ours", "folder"):
        project.merge()
        project.resolve(way)
        if way == "ours":
            with pytest.raises(api.WorkspaceStateError, match="Occupied target has no verified outgoing owner: 'entities/Shop.md'"):
                api.sync_wiki("src", "wiki")
            (project.wiki / "entities/Shop.md").rename(project.wiki / "guides/shop.md")
        capsys.readouterr()
        project.run("sync", *PLACES)
        output = capsys.readouterr()
        project.sync()

        assert project.place("Words on the class.") == "entities/Shop.md"
        assert (f"git show {left}:wiki/entities/Shop.md  # entities/Shop.md: the whole page" in output.err) is (way == "folder")
        assert "another page says the same" not in output.out


@pytest.mark.parametrize("current", ["left", "right"])
@pytest.mark.parametrize("page", ["entities/Shop.md", "modules/shop.md"])
def test_git_can_put_the_page_of_a_person_into_the_file_of_a_class(project, capsys, page, current):
    """This file gets its own page back, so the other one is not there any more."""
    body = '"""A shop."""\n\n\ndef sell():\n    """Sell."""\n    return 1\n'
    before, after, second = (
        ({"a.py": class_source("Shop")}, {"a.py": class_source("Store")}, {"b.py": class_source("Shop", "Another shop.")}) if page.startswith("entities")
        else ({"shop.py": body}, {"shop.py": None, "store.py": body}, {"pkg/shop.py": body.replace("A shop", "Another shop")}))
    project.start(before)
    project.branch("left", after)
    (project.wiki / page).unlink(missing_ok=True)
    project.finish()
    project.put(page, "# Shop\n\nMy own page.\n")
    left = project.finish()[:12]
    project.branch("right", second)
    project.git("checkout", "-q", current)

    for way in project.ways("ours", "helper"):
        project.merge(other="right" if current == "left" else "left")
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)

        assert f"git show {left}:wiki/{page}  # {page}: the whole page\n" in capsys.readouterr().err
        project.sync()


def test_a_module_gets_its_page_after_a_person_has_moved_another_one(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")})
    project.edit("modules/left.md", more="## Notes\n\nWords on the file.")
    project.finish()
    project.branch("right", {"right.py": class_source("Right")})
    project.put("modules/left.md", "# Left\n\nMy own page.\n")
    project.finish()

    project.merge()
    project.resolve("ours")
    with pytest.raises(api.WorkspaceStateError, match="Occupied target has no verified outgoing owner: 'modules/left.md'"):
        api.sync_wiki("src", "wiki")
    (project.wiki / "modules/left.md").rename(project.wiki / "guides/left.md")
    project.sync(again_later=True)

    assert project.place("Words on the file.") == "modules/left.md"
    assert project.place("My own page.") == "guides/left.md"


@pytest.mark.parametrize("act", ["move", "remove"])
def test_somebody_who_moves_a_page_has_only_seen_one_version(project, capsys, act):
    """Two people have used the same name."""
    project.start({f"{name}.py": class_source("Shop", f"The {name} one.") for name in ("one", "two", "three")})
    for branch, gone in (("left", "one.py"), ("right", "two.py")):
        project.branch(branch, {gone: None})
        project.put("entities/Shop.md", f"# Shop\n\nWords of the {branch} person.\n")
        project.finish()
    left = project.git("rev-parse", "left")[:12]

    project.merge()
    project.resolve("ours")
    project.commit()
    with pytest.raises(api.WorkspaceStateError, match="Occupied target has no verified outgoing owner: 'entities/Shop.md'"):
        api.sync_wiki("src", "wiki")
    page = project.wiki / "entities/Shop.md"
    page.rename(project.wiki / "guides/shop.md") if act == "move" else page.unlink()
    capsys.readouterr()
    project.run("sync", *PLACES)

    assert [row for row in capsys.readouterr().err.splitlines() if "git show" in row] == [
        f"  git show {left}:wiki/entities/Shop.md  # entities/Shop.md: the whole page"]
    project.sync()


def test_a_guide_that_somebody_moves_after_git_has_merged_it_does_not_come_back(project, capsys):
    text = "# How\n\nFirst line.\n\n" + "\n\n".join(f"Line {number}." for number in range(8)) + "\n\nLast line.\n"
    project.start({"base.py": class_source("Base")})
    project.put("guides/how.md", text)
    project.finish()
    for branch, old in (("left", "First line."), ("right", "Last line.")):
        project.branch(branch, {f"{branch}.py": class_source(branch.title())})
        project.put("guides/how.md", text.replace(old, f"Words of the {branch} branch."))
        project.finish()

    project.merge()
    project.resolve("helper")
    (project.wiki / "guides/how.md").rename(project.wiki / "guides/why.md")
    project.git("add", "-A")
    capsys.readouterr()
    project.run("sync", *PLACES)

    assert "git show" not in capsys.readouterr().err
    assert project.place("Words of the left branch.") == project.place("Words of the right branch.") == "guides/why.md"


def test_an_edited_page_under_a_wrong_name_stays_with_its_class(project):
    """Git can take the page of another class for the new name of a page. Somebody has then edited it there."""
    project.start({"one.py": class_source("Shop"), "two.py": class_source("Shop", "Another shop.")})
    project.branch("left", {}, {"entities/one_Shop.md": "Words of the left branch."})
    page = project.text("entities/one_Shop.md")
    project.branch("right", {"three.py": class_source("Shop", "A third shop.")}, {"entities/three_Shop.md": "Words of the right branch."})

    project.merge()
    project.resolve("theirs")
    project.put("entities/three_Shop.md", page.replace("Words of the left branch.", "Words of the left branch.\n\nMore words."))
    project.sync(again_later=True)

    assert project.place("Words of the right branch.") == "entities/three_Shop.md"
    assert "**Location:** `one.py:1`" in project.text(project.place("More words."))


@pytest.mark.parametrize("edited", [False, True])
def test_a_page_that_git_has_left_between_two_picked_commits_goes(project, edited):
    """It is the page of one class under the name that another one had for a moment."""
    project.start({"a.py": class_source("Shop")})
    shop = class_source("Shop", "Another shop.").replace("def go", "def stop")
    project.branch("left", {"a.py": class_source("Other") + shop, "b.py": class_source("Shop")})
    project.write({"a.py": shop})
    api.sync_wiki("src", "wiki")
    (project.wiki / "entities/Other.md").unlink()
    project.finish()
    project.branch("right", {"a.py": class_source("Shop", "The right shop.")})

    with contextlib.suppress(subprocess.CalledProcessError):
        project.git("cherry-pick", "base..left")
    for _ in range(2):
        project.git("checkout", "--ours", "--", "src")
        project.resolve("ours")
        with contextlib.suppress(subprocess.CalledProcessError):
            project.git("-c", "core.editor=true", "cherry-pick", "--continue")
    assert "**Location:** `a.py:1`" in project.text("entities/Other.md")
    if edited:
        project.edit("entities/Other.md", ("The right shop.", "Words of a person."))
    project.sync(again_later=True)

    assert project.pages() == {"a_Shop", "b_Shop"}
    assert ("Words of a person." if edited else "The right shop.") in project.text("entities/a_Shop.md")


@pytest.mark.parametrize("shops", [["old"], ["old", "one", "two"]], ids=["one other", "several others"])
@pytest.mark.parametrize("name", ["_Shop", "shop"])
def test_a_similar_class_at_the_place_of_one_that_is_gone_is_another_one(project, name, shops):
    """Only one branch has seen the first class go, and the index can come from the other one."""
    project.start({"shop.py": class_source(name, "First."), **{f"{file}.py": class_source("Shop", f"The {file} one.") for file in shops}})
    first, second = (next(page for page in project.pages() if f"`{file}:1`" in project.text(f"entities/{page}.md")) for file in ("shop.py", "old.py"))
    project.note({f"entities/{first}.md": "Words on the first one.", f"entities/{second}.md": "Words on the second one."})
    project.finish()
    project.branch("left", {"old.py": None})
    project.branch("right", {"shop.py": None})
    project.write({"old.py": None, "shop.py": class_source("Shop", "The old one.")})
    project.finish()

    for way in project.ways("ours", "theirs"):
        project.merge()
        project.resolve(way)
        project.sync(again_later=True)

        assert "Words on the second one." in project.text(f"entities/{'Shop' if len(shops) == 1 else 'shop_Shop'}.md")
        assert project.text(project.place("Words on the first one.")).startswith((STALE_HEADER, SOURCE_MEMBER_REMOVED_HEADER))


def _keep_old_name(project: Project, page: str, name: str) -> str:
    """Give a page the name in Git that it keeps on a system that does not tell upper from lower case."""
    if f"wiki/{page}" in project.git("ls-files", "wiki").split():
        project.git("mv", f"wiki/{page}", "wiki/moving.md")
        project.git("mv", "wiki/moving.md", f"wiki/{name}")
        project.commit()
    return project.git("rev-parse", "HEAD")[:12]


@pytest.mark.parametrize("repaired", ["none", "left"])
def test_all_branches_can_have_the_old_name_of_a_page(project, capsys, repaired):
    """The base comes from such a system as well. One of the branches can have corrected the name since then."""
    project.start({"a.py": class_source("Url")})
    project.write({"a.py": class_source("URL")})
    project.finish()
    _keep_old_name(project, "entities/URL.md", "entities/Url.md")
    commits = {}
    for branch in ("left", "right"):
        project.branch(branch, {f"{branch}.py": class_source(branch.title())}, {"entities/URL.md": f"Words of the {branch} branch."})
        commits[branch] = _keep_old_name(project, *(("entities/Url.md", "entities/URL.md") if repaired == branch else ("entities/URL.md", "entities/Url.md")))

    for way in project.ways("ours", "theirs", "folder"):
        project.merge()
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)

        told, texts = capsys.readouterr().err, [path.read_text(encoding="utf-8") for path in project.wiki.rglob("*.md")]
        for branch, commit in commits.items():
            page = "URL" if repaired == branch else "Url"
            assert any(f"Words of the {branch} branch." in text for text in texts) or f"git show {commit}:wiki/entities/{page}.md  # " in told
        assert project.pages() == {"URL", "Left", "Right"}


def test_a_new_page_of_a_branch_gets_the_name_from_its_index(project):
    """Git can have kept the name of a page that somebody has moved away before."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("SHOP")}, {"entities/SHOP.md": "Words of the left branch."})
    _keep_old_name(project, "entities/SHOP.md", "entities/shop.md")
    project.branch("right", {"right.py": class_source("Right")})

    for way in project.ways("ours", "theirs"):
        project.merge()
        project.resolve(way)
        project.sync(again_later=True)

        assert project.pages() == {"Base", "Right", "SHOP"}
        assert "Words of the left branch." in project.text("entities/SHOP.md")


def test_a_link_brings_no_page_back_next_to_a_similar_name(project):
    """The history page of a file links to the page of its class. Another class has a name now that only differs in case."""
    project.start({"base.py": class_source("Base"), "shop.py": class_source("Shop")})
    project.branch("left", {"shop.py": None, "left.py": class_source("Left")})
    project.branch("right", {"shop.py": class_source("SHOP", "Something else.", "return go()")}, {"modules/shop.md": "Words about the file."})
    project.git("checkout", "-q", "left")

    project.merge(other="right")
    project.resolve("folder")
    (project.root / "src/shop.py").unlink(missing_ok=True)
    project.git("add", "-A")
    project.sync(again_later=True)

    assert {"Base", "Left"} <= project.pages()
    assert project.place("Words about the file.") == "modules/shop.md"


@pytest.mark.parametrize("later", ["modules/Net.md", "modules/net.md"])
def test_the_name_with_the_later_text_counts_if_git_has_two_for_one_page(project, later):
    """A system that does not tell them apart only updates one of them."""
    project.start({"Net.py": class_source("Shop")})
    identity = project.git("rev-parse", "HEAD:wiki/modules/Net.md").strip()
    for name, text in (("modules/net.md", None), (later, "Later words.")):
        if text is not None:
            project.note({"modules/Net.md": text})
            identity = project.git("hash-object", "-w", "wiki/modules/Net.md").strip()
        project.git("update-index", "--add", "--cacheinfo", f"100644,{identity},wiki/{name}")
        project.git("commit", "-q", "-m", name)
    commits = WikiCommits(project.wiki)

    assert commits.git_name("HEAD", "modules/Net.md") == later
    assert b"Later words." in (commits.read_page("HEAD", "modules/Net.md") or b"")
    assert commits.recorded_pages("HEAD")["modules/Net.md"] == identity


def test_a_branch_can_have_two_names_in_git_for_one_page(project, capsys):
    """This is what a merge on such a system leaves. Elsewhere, Git has one name here."""
    project.start({"base.py": class_source("Base")})
    project.branch("one", {"Net.py": class_source("Left")})
    project.branch("two", {"pkg/net.py": class_source("Right")})
    project.merge(other="one")
    project.resolve("ours")
    project.finish()
    project.git("branch", "both")
    commits = {}
    for branch in ("left", "right"):
        project.branch(branch, {}, {"modules/Net.md": f"Words of the {branch} branch."}, start="both")
        commits[branch] = project.git("rev-parse", "HEAD")[:12]

    for way in project.ways("ours", "theirs", "folder"):
        project.merge()
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)

        told, text = capsys.readouterr().err, project.text("modules/Net.md")
        for branch, commit in commits.items():
            assert f"Words of the {branch} branch." in text or f"git show {commit}:wiki/modules/" in told
        project.sync(again_later=True)


@pytest.mark.parametrize("current", ["left", "right"])
def test_git_can_keep_the_old_name_of_a_page_if_only_its_case_changes(project, capsys, current):
    """It does so on systems that do not tell both apart. The index has the new name."""
    project.start({"a.py": class_source("Url")})
    project.branch("left", {"a.py": class_source("URL")}, {"entities/URL.md": "Words of the left branch."})
    left = _keep_old_name(project, "entities/URL.md", "entities/Url.md")
    project.branch("right", {"right.py": class_source("Right")}, {"entities/Url.md": "Words of the right branch."})
    right = project.git("rev-parse", "HEAD")[:12]
    project.git("checkout", "-q", current)

    for way in project.ways("ours", "helper", "folder"):
        project.merge(other="right" if current == "left" else "left")
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)

        told = capsys.readouterr().err
        for branch, commit in (("left", left), ("right", right)):
            is_there = any(f"Words of the {branch} branch." in project.text(f"entities/{page}.md") for page in project.pages())
            assert is_there or f"git show {commit}:wiki/entities/Url.md  # " in told
        project.sync()


def test_own_words_on_a_former_page_stay_or_are_named(project, capsys):
    """The sync of this branch has accepted that a person has replaced its whole text."""
    project.start({"a.py": class_source("Shop")})
    project.branch("right", {"b.py": class_source("Shop", "Another shop.")})
    project.branch("left", {"a.py": class_source("Store")})
    project.put("entities/Shop.md", "# Shop\n\nMy own page.\n")
    left = project.finish()[:12]

    for way in project.ways("ours", "folder"):
        project.merge(other="right")
        project.resolve(way)
        if way == "folder":
            with pytest.raises(api.WorkspaceStateError, match="Occupied target has no verified outgoing owner: 'entities/Shop.md'"):
                api.sync_wiki("src", "wiki")
            (project.wiki / "entities/Shop.md").rename(project.wiki / "guides/shop.md")
        capsys.readouterr()
        project.run("sync", *PLACES)

        # Git has put it into the file of the other class, unless somebody has taken the wiki of this branch.
        assert (f"git show {left}:wiki/entities/Shop.md  # entities/Shop.md: the whole page" in capsys.readouterr().err) is (way == "ours")
        if way == "folder":
            assert project.place("My own page.") == "guides/shop.md"
        project.sync()


def test_own_words_on_a_former_page_stay_next_to_those_of_the_other_branch(project):
    project.start({"a.py": class_source("Shop")})
    project.branch("right", {}, {"entities/Shop.md": "Words of the right branch."})
    project.branch("left", {"a.py": class_source("Store")})
    project.put("entities/Shop.md", "# Shop\n\nMy own page.\n")
    project.finish()

    for way in project.ways("ours", "folder"):
        project.merge(other="right")
        project.resolve(way)
        project.sync()

        assert project.place("My own page.") == "entities/Shop.md"
        assert project.text(project.place("Words of the right branch.")).startswith((STALE_HEADER, SOURCE_MEMBER_REMOVED_HEADER))


@pytest.mark.parametrize("folder", ["guides", "entities"])
def test_two_people_can_use_names_that_only_differ_in_case(project, capsys, folder):
    """On some systems, the second merge overwrites the page of the first one."""
    project.start({"base.py": class_source("Base")})
    for branch, name in (("left", "Notes"), ("right", "notes")):
        project.branch(branch, {f"{branch}.py": class_source(branch.title())})
        project.put(f"{folder}/{name}.md", f"# {name}\n\nWords of the {branch} person.\n")
        project.finish()
    project.branch("main", {"main.py": class_source("Main")})

    for way in project.ways("ours", "folder"):
        for branch in ("left", "right"):
            project.merge(other=branch)
            project.resolve(way)
            project.commit()
        capsys.readouterr()
        with contextlib.suppress(SystemExit):  # In this folder, both cannot stay.
            project.run("sync", *PLACES)

        told = capsys.readouterr().err
        texts = [path.read_text(encoding="utf-8") for path in project.wiki.rglob("*.md")]
        for branch, name in (("left", "Notes"), ("right", "notes")):
            assert any(f"Words of the {branch} person." in text for text in texts) or f"wiki/{folder}/{name}.md  # {folder}/{name}.md: the whole page" in told

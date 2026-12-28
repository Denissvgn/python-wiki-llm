"""A branch that somebody rebases several times keeps all texts, also those from between the rebases."""

from __future__ import annotations

import contextlib
from itertools import count
import subprocess

import pytest

from tests.merged_branches import INDEX, PLACES, Project, class_source


@pytest.fixture
def project(tmp_path, monkeypatch):
    return Project(tmp_path / "project", monkeypatch)


@pytest.fixture
def later(monkeypatch):
    """Let some time pass. Commits within one second look like copies of each other."""
    minutes = count(1)

    def step() -> None:
        for name in ("GIT_AUTHOR_DATE", "GIT_COMMITTER_DATE"):
            monkeypatch.setenv(name, f"@{1_900_000_000 + 60 * next(minutes)} +0000")

    return step


@pytest.mark.parametrize("again", ["rebase", "squash"])
@pytest.mark.parametrize("page", ["entities/Base.md", "modules/main.md", "guides/one.md"])
def test_words_from_between_two_rebases_stay_or_are_named(project, later, capsys, page, again):
    """Somebody has committed them without a sync. Git copies this commit, or puts it together with others, and no branch has it."""
    lines = [f"Line {number}.\n" for number in range(9)]
    project.start({"base.py": class_source("Base")})
    project.put("guides/one.md", "".join(lines))
    project.finish()
    later()
    project.branch("main", {"main.py": class_source("Main")})
    later()
    project.branch("feature", {"feature.py": class_source("Feature")})
    later()
    project.rebase("main")
    later()
    if page.startswith("guides/"):
        project.edit(page, ("Line 0.", "Words in between."))
    else:
        project.note({page: "Words in between."})
    between = project.commit()[:12]
    later()
    project.git("checkout", "-q", "main")
    project.write({"more.py": class_source("More")})
    project.edit("guides/one.md", ("Line 8.", "Words of main."))
    project.finish()
    later()

    for way in project.ways("ours", "folder"):
        if again == "rebase":
            project.git("checkout", "-q", "feature")
            project.rebase("main", way)
        else:
            with contextlib.suppress(subprocess.CalledProcessError):
                project.git("merge", "--squash", "feature")
            project.resolve(way)
            message = (project.root / ".git/SQUASH_MSG").read_text(encoding="utf-8")
            project.git("commit", "-q", "--allow-empty", "-m", message)
        capsys.readouterr()
        project.run("sync", *PLACES)

        told = capsys.readouterr().err
        assert "Words in between." in project.text(page) or f"git show {between}:wiki/{page}  # {page}: " in told
        assert "Words of main." in project.text("guides/one.md")
        project.sync(again_later=True)


@pytest.mark.parametrize("last", ["Words in between.", "Base text."], ids=["written again", "taken out"])
def test_only_the_last_words_from_between_two_rebases_count(project, later, capsys, last):
    """Somebody writes a text, takes it out, and can write it again. The other branch has changed the same one, and somebody takes that."""
    page = "entities/Base.md"
    project.start({"base.py": class_source("Base")})
    later()
    project.branch("main", {"main.py": class_source("Main")})
    later()
    project.branch("feature", {"feature.py": class_source("Feature")})
    later()
    project.rebase("main")
    for text in ("Words in between.", "Base text.", *([last] if last != "Base text." else [])):
        later()
        project.note({page: text})
        project.commit()
    later()
    project.git("checkout", "-q", "main")
    project.write({"more.py": class_source("More")})
    project.note({page: "Words of main."})
    project.finish()
    later()
    project.git("checkout", "-q", "feature")
    project.rebase("main")
    capsys.readouterr()
    project.run("sync", *PLACES)

    assert "Words of main." in project.text(page)
    assert (f":wiki/{page}  # {page}: Description\n" in capsys.readouterr().err) is (last == "Words in between.")


def test_an_edited_history_page_does_not_give_way_to_another_branch(project, later):
    """Its file is gone in one branch, whose index is in the wiki, and two others have written on the page."""
    project.start({"base.py": class_source("Base"), "shop.py": class_source("Shop")})
    later()
    project.branch("left", {"shop.py": None, "left.py": class_source("Left")})
    later()
    project.branch("third", {"third.py": class_source("Third")}, {"entities/Shop.md": "Words of the third branch."})
    later()
    project.branch("right", {"right.py": class_source("Right")}, {"entities/Shop.md": "Words of the right branch."})
    for other in ("left", "third"):
        later()
        project.rebase(other)
    later()
    project.edit("entities/Shop.md", more="## Notes\n\nLater words.")
    project.commit()
    later()
    project.git("checkout", "left", "--", *(f"wiki/{name}" for name in INDEX))
    project.commit()

    project.sync(again_later=True)

    assert project.place("Words of the third branch.") == project.place("Later words.")
    assert project.place("Words of the right branch.") != project.place("Later words.")



@pytest.mark.parametrize("way", ["ours", "theirs"])
def test_two_commits_in_a_row_can_take_the_wiki_of_another_branch(project, later, way):
    """The first one takes the index, and the second one the whole folder. The third branch is still not combined."""
    branches = ("left", "third", "right")
    project.start({f"{branch}.py": class_source(branch.title()) for branch in branches})
    for branch in branches:
        later()
        project.branch(branch, {f"new_{branch}.py": class_source(f"New{branch}")}, {f"entities/{branch.title()}.md": f"Words of the {branch} branch."})
    for other in ("left", "third"):
        later()
        project.rebase(other, way)
    later()
    project.git("checkout", "left", "--", *(f"wiki/{name}" for name in INDEX))
    project.commit()
    later()
    project.git("checkout", "third", "--", "wiki")
    project.commit()

    project.sync(again_later=True)

    for branch in branches:
        assert project.place(f"Words of the {branch} branch.") == f"entities/{branch.title()}.md"

"""After a Git merge of two branches that both ran sync, the next sync finishes and keeps the texts of both."""

from __future__ import annotations

import contextlib
import re
import subprocess

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import team

from tests.merged_branches import ALL_WAYS, FOLDER_WAYS, INDEX, MOST_WAYS, PLACES, WAYS, Project, class_source, job_source


@pytest.fixture
def project(tmp_path, monkeypatch):
    return Project(tmp_path / "project", monkeypatch)


def test_new_classes_of_both_branches_keep_their_pages_and_texts(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Left.md": "Words of the left branch.", "modules/left.md": "A left file."})
    project.branch("right", {"right.py": class_source("Right")}, {"entities/Right.md": "Words of the right branch."})

    for way in project.ways(*ALL_WAYS):
        assert {f"wiki/{name}" for name in INDEX} <= project.merge()
        project.resolve(way)
        project.sync(again_later=True)

        assert project.pages() == {"Base", "Left", "Right"}
        assert project.place("Words of the left branch.") == "entities/Left.md"
        assert project.place("A left file.") == "modules/left.md"
        assert project.place("Words of the right branch.") == "entities/Right.md"
        assert "[left](modules/left.md)" in project.text("index.md") and "[right](modules/right.md)" in project.text("index.md")


def test_one_merge_follows_another(project):
    """The current commit is a merge itself then."""
    project.start({"base.py": class_source("Base")})
    for name in ("third", "left", "right"):
        project.branch(name, {f"{name}.py": class_source(name.title())}, {f"entities/{name.title()}.md": f"Words of the {name} branch."})

    for way in project.ways():
        for other in ("left", "third"):
            project.merge(other=other)
            project.resolve(way)
            project.sync()

        assert project.pages() == {"Base", "Left", "Right", "Third"}
        for name in ("third", "left", "right"):
            assert project.place(f"Words of the {name} branch.") == f"entities/{name.title()}.md"


def test_several_merges_can_wait_for_one_sync(project):
    """The third branch has started from the left one, so its text is only a newer version, and not another decision."""
    project.start({"base.py": class_source("Base"), "shared.py": class_source("Shared")})
    project.branch("left", {"left.py": class_source("Left")}, {
        "entities/Left.md": "Words on a class of the left branch.", "entities/Shared.md": "First words on a shared class."})
    project.branch("third", {"third.py": class_source("Third")}, {
        "entities/Third.md": "Words on a class of the third branch.", "entities/Shared.md": "Newer words on a shared class."}, start="left")
    project.branch("right", {"right.py": class_source("Right")}, {
        "entities/Right.md": "Words on a class of the right branch.", "modules/shared.md": "Words on a shared file."})

    for way in project.ways(*MOST_WAYS):
        for other in ("left", "third"):
            project.merge(other=other)
            project.resolve(way)
            if other == "left":
                project.commit()
        project.sync()

        assert project.pages() == {"Base", "Left", "Right", "Shared", "Third"}
        for side in ("left", "third", "right"):
            assert project.place(f"Words on a class of the {side} branch.") == f"entities/{side.title()}.md"
        assert project.place("Newer words on a shared class.") == "entities/Shared.md"
        assert project.place("Words on a shared file.") == "modules/shared.md"
        assert not any("First words" in path.read_text(encoding="utf-8") for path in project.wiki.rglob("*.md"))


def test_branches_that_have_merged_each_other_have_no_single_commit_before_them(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Left.md": "Words of the left branch."})
    project.branch("right", {"right.py": class_source("Right")}, {"entities/Right.md": "Words of the right branch."})
    first = project.git("rev-parse", "right").strip()
    project.merge()
    project.resolve("helper")
    project.sync()
    project.git("checkout", "-q", "left")
    project.merge(other=first)
    project.resolve("helper")
    project.sync()
    project.note({"entities/Left.md": "Better words of the left branch."})
    api.sync_wiki("src", "wiki")
    project.commit()
    project.git("checkout", "-q", "right")
    project.note({"entities/Right.md": "Better words of the right branch."})
    api.sync_wiki("src", "wiki")
    project.commit()

    project.merge()
    project.resolve("helper")
    project.sync()

    assert project.pages() == {"Base", "Left", "Right"}
    assert project.place("Better words of the left branch.") == "entities/Left.md"
    assert project.place("Better words of the right branch.") == "entities/Right.md"
    assert not any(words in project.text(f"entities/{name}.md") for name in project.pages() for words in ("\nWords of the left", "\nWords of the right"))


@pytest.mark.parametrize("way", ["helper", "ours"])
def test_a_reverted_change_of_a_branch_takes_its_page_along(project, way):
    """Reverting a commit gives conflicts in the index like a merge. Git also removes stored files that the later index still needs."""
    project.start({"base.py": class_source("Base")})
    project.branch("right", {"new.py": class_source("New")})
    reverted = project.git("rev-parse", "HEAD").strip()
    project.write({"later.py": class_source("Later")})
    api.sync_wiki("src", "wiki")
    project.note({"entities/Later.md": "Words on the later class."})
    api.sync_wiki("src", "wiki")
    project.commit()

    with contextlib.suppress(subprocess.CalledProcessError):
        project.git("revert", "--no-edit", reverted)
    project.resolve(way)
    if way == "ours":
        project.commit()
    project.sync(again_later=True)

    assert not (project.root / "src/new.py").exists()
    assert project.place("Words on the later class.") == "entities/Later.md"
    assert "[later](modules/later.md)" in project.text("index.md") and "[new](modules/new.md)" not in project.text("index.md")


def test_texts_that_both_branches_have_changed_wait_for_a_person(project, capsys):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {}, {"entities/Base.md": "Words of the left branch."})
    project.branch("right", {}, {"entities/Base.md": "Words of the right branch."})
    project.merge()

    with pytest.raises(api.WorkspaceStateError, match=r"3 file\(s\) of the wiki still have merge conflicts: .*wiki/entities/Base\.md.*team resolve-conflicts --write"):
        api.sync_wiki("src", "wiki")
    with pytest.raises(SystemExit):
        project.run("team", "resolve-conflicts", *PLACES, "--write")

    said = capsys.readouterr().out
    assert "UNRESOLVED entities/Base.md: both branches have changed the same text: Description" in said
    assert "Next: edit the unresolved files, run llm-wiki sync, then stage wiki with git add." in said
    text = project.text("entities/Base.md")
    assert "<<<<<<< ours\nWords of the right branch.\n=======\nWords of the left branch.\n>>>>>>> theirs" in text
    with pytest.raises(api.WorkspaceStateError, match=r"1 file\(s\) of the wiki still have merge conflicts: wiki/entities/Base\.md"):
        api.sync_wiki("src", "wiki")

    (project.wiki / "entities/Base.md").write_text(re.sub(r"(?m)^(<{7} ours|={7}|>{7} theirs)\n", "", text), encoding="utf-8", newline="\n")
    project.sync()
    assert "Words of the right branch.\nWords of the left branch." in project.text("entities/Base.md")


def test_open_conflicts_in_the_source_come_first(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"base.py": class_source("Base", body="return 2")})
    project.branch("right", {"base.py": class_source("Base", body="return 3")})
    project.merge()
    before = {path: path.read_bytes() for path in project.wiki.rglob("*") if path.is_file()}

    with pytest.raises(api.WorkspaceStateError, match=r"1 source file\(s\) still have merge conflicts: src/base\.py"):
        api.sync_wiki("src", "wiki")
    with pytest.raises(team.TeamConflictError, match=r"1 source file\(s\) still have merge conflicts: src/base\.py"):
        project.resolve("helper")

    assert before == {path: path.read_bytes() for path in project.wiki.rglob("*") if path.is_file()}


def test_conflicts_in_another_project_and_in_other_texts_do_not_matter(project):
    project.start({"base.py": class_source("Base")})
    others = {"tools/other.py": "NUMBER = {}\n", "src/README.md": "Number {}.\n", "src/settings.yml": "number: {}\n"}
    for side, number in (("left", 1), ("right", 2)):
        project.branch(side, {f"{side}.py": class_source(side.title())})
        (project.root / "tools").mkdir()
        for name, text in others.items():
            (project.root / name).write_text(text.format(number), encoding="utf-8")
        project.commit()
    assert others.keys() <= project.merge()

    with pytest.raises(team.TeamConflictError, match=r"1 source file\(s\) still have merge conflicts: src/settings\.yml"):
        project.resolve("helper")
    (project.root / "src/settings.yml").write_text("number: 3\n", encoding="utf-8")
    project.resolve("helper")
    api.sync_wiki("src", "wiki")

    assert project.pages() == {"Base", "Left", "Right"}


def test_a_folder_from_one_side_loses_nothing(project, capsys):
    """Somebody takes the generated folder from one branch, to be done with the conflicts."""
    steps = {f"s{step}.py": f"def step{step}(a):\n    return a\n" for step in range(1, 4)}
    project.start({"base.py": class_source("Base"), **steps, "job.py": job_source("run_job", 1, 2, 3)})
    pictures = {"guides/old.png": b"\x89PNG\r\n\x1a\nchanged", "guides/data/new.csv": b"a,b\r\n1,2\r\n"}
    (project.wiki / "guides/data").mkdir(parents=True)
    (project.wiki / "guides/old.png").write_bytes(b"\x89PNG\r\n\x1a\nfirst")
    project.finish()
    project.branch("left", {"left.py": class_source("Left"), "new.py": job_source("run_new", 1, 2, 3)},
                   {"entities/Left.md": "Words on a new class.", "entities/Base.md": "Words on an old class."})
    for name in ("run_job", "run_new"):
        page = project.wiki / f"workflows/{name}.md"
        page.write_text(re.sub(r"(?s)(## Behavior\n\n).*", rf"\1Words on {name}.\n", page.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    for name, data in pictures.items():
        (project.wiki / name).parent.mkdir(exist_ok=True)
        (project.wiki / name).write_bytes(data)
    (project.wiki / "guides/how.md").write_text("# How\n\nLike this.\n", encoding="utf-8", newline="\n")
    with (project.wiki / "index.md").open("a", encoding="utf-8", newline="\n") as index:
        index.write("\n## Start here\n\nWords in the index.\n")
    api.sync_wiki("src", "wiki")
    project.commit()
    project.branch("right", {"right.py": class_source("Right")}, {"modules/base.md": "Words on a file."})

    for way in project.ways(*FOLDER_WAYS):
        project.merge()
        project.resolve(way)
        project.sync(again_later=True)

        for words, page in (("on a new class", "entities/Left.md"), ("on an old class", "entities/Base.md"), ("on a file", "modules/base.md"),
                            ("on run_job", "workflows/run_job.md"), ("on run_new", "workflows/run_new.md"), ("in the index", "index.md")):
            assert project.place(f"Words {words}.") == page
        assert project.text("guides/how.md") == "# How\n\nLike this.\n"
        assert {name: (project.wiki / name).read_bytes() for name in pictures} == pictures


def test_own_sections_of_the_index_are_combined_one_by_one(project, capsys):
    """Some of them have been there before both branches, and a merge always changes the rest of the index."""
    def write(**sections: str | None) -> None:
        index = project.wiki / "index.md"
        text = index.read_text(encoding="utf-8")
        for title, words in sections.items():
            text = re.sub(rf"(?ms)^## {title}\n\n.*?(?=^## |\Z)", "", text).rstrip("\n") + ("\n" if words is None else f"\n\n## {title}\n\n{words}\n")
        index.write_text(text, encoding="utf-8", newline="\n")

    project.start({"base.py": class_source("Base")})
    write(Old="Words of nobody.", Moved="First words.", Gone="Words that go.", Both="Words before.")
    api.sync_wiki("src", "wiki")
    project.commit()
    for side, sections in (("left", {"Moved": "Words of left.", "Left": "Own words of left.", "Both": "Another version of left."}),
                           ("right", {"Gone": None, "Right": "Own words of right.", "Both": "Another version of right."})):
        project.branch(side, {f"{side}.py": class_source(side.title())})
        write(**sections)
        api.sync_wiki("src", "wiki")
        project.commit()
    commits = {side: project.git("rev-parse", side)[:12] for side in ("left", "right")}

    for way in project.ways(*ALL_WAYS):
        project.merge()
        unresolved = project.resolve(way).get("unresolved", [])
        if way == "helper":
            assert unresolved == [{"path": "index.md", "reason": "both branches have changed the same text: Both"}]
            index = project.wiki / "index.md"
            index.write_text(re.sub(r"(?s)<<<<<<<[^\n]*\n(.*?)=======\n.*?>>>>>>>[^\n]*\n", r"\1", index.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        capsys.readouterr()
        project.run("sync", *PLACES)
        told = capsys.readouterr().err
        project.sync()

        found = dict(re.findall(r"(?m)^## (Old|Moved|Gone|Both|Left|Right)\n\n(.*)$", project.text("index.md")))
        taken, other = ("left", "right") if way == "theirs" else ("right", "left")
        assert found == {"Old": "Words of nobody.", "Moved": "Words of left.", "Both": f"Another version of {taken}.",
                         "Left": "Own words of left.", "Right": "Own words of right."}
        assert re.findall(r"  git show (.*)", told) == [f"{commits[other]}:wiki/index.md  # index.md: Both"]


def test_a_guide_that_git_has_merged_stays_as_it_is(project, capsys):
    """Both branches have edited different lines of it. Only somebody who takes the whole wiki from one branch drops one of them."""
    lines = [f"Line {number}." for number in range(12)]
    project.start({"base.py": class_source("Base")})
    (project.wiki / "guides").mkdir(exist_ok=True)
    guide = "guides/how.md"
    (project.wiki / guide).write_text("# How\n\n" + "\n\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    api.sync_wiki("src", "wiki")
    project.commit()
    for side, line in (("left", "Line 1."), ("right", "Line 10.")):
        project.branch(side, {f"{side}.py": class_source(side.title())})
        text = project.text(guide)
        (project.wiki / guide).write_text(text.replace(line, f"Changed on the {side}."), encoding="utf-8", newline="\n")
        api.sync_wiki("src", "wiki")
        project.commit()

    for way in project.ways(*ALL_WAYS):
        project.merge()
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)
        told = "guides/how.md: the whole page" in capsys.readouterr().err
        project.sync()

        assert "Changed on the right." in project.text(guide)
        assert ("Changed on the left." in project.text(guide)) is (way not in FOLDER_WAYS) is not told


def test_history_pages_of_the_other_branch_come_back_with_their_links(project):
    """Only the other branch has ever had the class, so nothing else in the merged wiki tells about it."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"gone.py": class_source("Gone") + "\n\n" + class_source("Plain")}, {"entities/Gone.md": "Words on a class that goes."})
    project.branch("left", {"gone.py": None}, start="left")
    project.branch("right", {"right.py": class_source("Right")})

    for way in project.ways(*MOST_WAYS):
        project.merge()
        project.resolve(way)
        project.sync()

        assert project.place("Words on a class that goes.") == "entities/Gone.md"
        pages = {path.relative_to(project.wiki).as_posix() for path in project.wiki.rglob("*.md")}
        links = re.findall(r"\]\(\.\./((?:entities|modules)/[^)]+)\)", project.text("entities/Gone.md") + project.text("modules/gone.md"))
        assert "entities/Gone.md" in links and {*links} <= pages


def test_a_new_file_that_somebody_leaves_out_of_the_merge_stays_away(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left"), "other.py": class_source("Other")}, {"entities/Left.md": "Words on a class."})
    for name in ("how", "why"):
        project.wiki.joinpath("guides").mkdir(exist_ok=True)
        project.wiki.joinpath(f"guides/{name}.md").write_text(f"# {name}\n\nWords on {name}.\n", encoding="utf-8", newline="\n")
    api.sync_wiki("src", "wiki")
    project.commit()
    project.branch("right", {"right.py": class_source("Right")})

    for way in project.ways():
        project.merge()
        project.resolve(way)
        for path in ("src/left.py", "wiki/entities/Left.md", "wiki/modules/left.md", "wiki/guides/how.md"):
            (project.root / path).unlink()
        project.sync()

        assert project.pages() == {"Base", "Other", "Right"} and project.pages("modules") == {"base", "other", "right"}
        assert project.pages("guides") == {"why"}


def test_a_page_that_both_branches_have_renamed_needs_no_other_command(project):
    """Git puts the lines of both into each new file. Taking the wiki from one branch leaves the file of the other one."""
    project.start({"shop.py": class_source("Shop"), "two.py": class_source("Shop", "Another shop."), "cart.py": class_source("Cart")})
    for side, name in (("left", "market"), ("right", "store")):
        project.branch(side, {"shop.py": None, f"{name}.py": class_source("Shop")}, {f"entities/{name}_Shop.md": f"Words of the {side} branch."})

    for way in project.ways(*FOLDER_WAYS, "helper"):
        project.merge()
        for name, text in (("shop", None), ("market", None), ("store", class_source("Shop"))):
            path = project.root / f"src/{name}.py"
            path.unlink(missing_ok=True) if text is None else path.write_text(text, encoding="utf-8", newline="\n")
        project.git("add", "-A", "src")
        if way == "helper":
            for path in project.resolve(way)["unresolved"]:
                page = project.wiki / path["path"]
                page.write_text(re.sub(r"(?s)<<<<<<<[^\n]*\n(.*?)=======\n.*?>>>>>>>[^\n]*\n", r"\1", page.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        else:
            project.resolve(way)
        project.sync()

        assert project.place("Words of the right branch.") == "entities/store_Shop.md"
        assert not any("<<<<<<<" in path.read_text(encoding="utf-8") for path in project.wiki.rglob("*.md"))
        if way != "helper":  # Nobody has decided about this text.
            assert project.text(project.place("Words of the left branch.")).startswith(">")


@pytest.mark.parametrize("names", [INDEX, INDEX[1:2]], ids=["index", "manifest"])
def test_the_index_comes_back_if_somebody_has_removed_it_to_resolve_a_merge(project, names):
    project.start({"base.py": class_source("Base")})
    for side in ("left", "right"):
        project.branch(side, {f"{side}.py": class_source(side.title())}, {f"entities/{side.title()}.md": f"Words of the {side} branch."})
    project.merge()
    project.resolve("ours")
    for name in names:
        (project.wiki / name).unlink()

    project.sync()

    assert project.pages() == {"Base", "Left", "Right"}
    for side in ("left", "right"):
        assert project.place(f"Words of the {side} branch.") == f"entities/{side.title()}.md"


def test_what_somebody_changes_after_the_merge_stays_even_if_one_branch_has_it(project):
    """The merge has taken the pages over. A later commit has taken one text back and has removed a guide."""
    project.start({"base.py": class_source("Base"), "other.py": class_source("Other")})
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Base.md": "Words that go again.", "entities/Other.md": "Words that stay."})
    (project.wiki / "guides").mkdir(exist_ok=True)
    (project.wiki / "guides/how.md").write_text("# How\n\nA guide.\n", encoding="utf-8", newline="\n")
    api.sync_wiki("src", "wiki")
    project.commit()
    project.branch("right", {"right.py": class_source("Right")})
    before = project.text("entities/Base.md")

    for way in project.ways("ours", "theirs"):
        project.merge()
        project.resolve(way)
        project.commit()
        (project.wiki / "entities/Base.md").write_text(before, encoding="utf-8", newline="\n")
        (project.wiki / "guides/how.md").unlink()
        project.commit()
        project.sync()

        assert "Words that go again." not in project.text("entities/Base.md") and project.pages("guides") == set()
        assert project.place("Words that stay.") == "entities/Other.md"


def test_an_own_section_of_the_other_branch_survives_taking_the_folder(project):
    """The source of the class is the same everywhere, so nothing writes its page again."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")})
    page = project.wiki / "entities/Base.md"
    page.write_text(page.read_text(encoding="utf-8").rstrip() + "\n\n## Design\n\nWords in an own section.\n", encoding="utf-8", newline="\n")
    api.sync_wiki("src", "wiki")
    project.commit()
    project.branch("right", {"right.py": class_source("Right")})

    for way in project.ways(*MOST_WAYS):
        project.merge()
        project.resolve(way)
        project.sync()

        assert project.place("Words in an own section.") == "entities/Base.md"


def test_an_ordinary_pull_request_is_no_unfinished_merge(project, capsys):
    """Only one branch has run a sync. What somebody does afterwards is a decision."""
    first, second = class_source("Shop", "First."), class_source("Shop", "Second.").replace("go", "run")
    project.start({"base.py": f"{first}\n\n{second}", "other.py": class_source("Other")})
    project.branch("left", {"base.py": f"{second}\n\n{first}", "left.py": class_source("Left")})
    project.git("checkout", "-q", "base")
    project.git("merge", "-q", "--no-ff", "-m", "merge", "left")
    project.run("sync", *PLACES, "--dry-run")
    for page in ("Shop", "Shop_2"):
        project.note({f"entities/{page}.md": "Words on the second one." if "`run`" in project.text(f"entities/{page}.md") else "Words on the first one."})
    (project.wiki / "modules/other.md").write_text(project.text("modules/other.md") + "\n## Design\n\nA section.\n", encoding="utf-8", newline="\n")
    capsys.readouterr()

    project.run("sync", *PLACES)

    assert "merge" not in "".join(capsys.readouterr())
    assert "`run`" in project.text(project.place("Words on the second one."))
    assert "`go`" in project.text(project.place("Words on the first one."))
    assert "## Design" in project.text("modules/other.md")
    assert project.pages() == {"Left", "Other", "Shop", "Shop_2"}


@pytest.mark.parametrize("option", [["--repair-evidence", "entities/Base.md", "--no-plugins"], ["--initialize-surfaces", "api-contracts"]], ids=["repair", "surfaces"])
def test_other_kinds_of_sync_wait_until_a_merge_is_finished(project, capsys, option):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")})
    project.branch("right", {"right.py": class_source("Right")})
    project.merge()
    project.resolve("ours")
    before = {path: path.read_bytes() for path in project.wiki.rglob("*") if path.is_file()}

    with pytest.raises(SystemExit):
        project.run("sync", *PLACES, *option)

    assert "no sync has combined them since their merge" in capsys.readouterr().err
    assert before == {path: path.read_bytes() for path in project.wiki.rglob("*") if path.is_file()}


def test_a_decision_and_a_forgotten_mark_survive_the_helper(project):
    """Somebody decides about one of two texts, and runs the helper again."""
    project.start({"base.py": class_source("Base")})
    for side in ("left", "right"):
        project.branch(side, {"new.py": class_source("New")})
        page = project.wiki / "entities/New.md"
        page.write_text(page.read_text(encoding="utf-8").replace("New text.", f"Words of the {side} branch.").replace("Go New.", f"Cell of the {side} branch."), encoding="utf-8", newline="\n")
        api.sync_wiki("src", "wiki")
        project.commit()
    project.merge()
    assert project.resolve("helper")["unresolved"] == [
        {"path": "entities/New.md", "reason": "both branches have changed the same text: Description, Methods: go"}]
    page = project.wiki / "entities/New.md"
    page.write_text(re.sub(r"(?s)<<<<<<<.*?>>>>>>>[^\n]*", "What both agree on.", page.read_text(encoding="utf-8"), count=1), encoding="utf-8", newline="\n")

    assert project.resolve("helper")["unresolved"] == [{"path": "entities/New.md", "reason": "both branches have changed the same text: Methods: go"}]
    assert project.place("What both agree on.") == "entities/New.md"

    page.write_text(re.sub(r"=======\n.*\n>>>>>>>[^\n]*\n", "", page.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    text = page.read_text(encoding="utf-8")
    assert "only a part of the marks" in project.resolve("helper")["unresolved"][0]["reason"]
    assert page.read_text(encoding="utf-8") == text


def test_sync_tells_where_the_version_is_that_nobody_has_chosen(project, capsys):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Base.md": "Words of the left branch."})
    left = project.git("rev-parse", "left").strip()[:12]
    project.branch("right", {"right.py": class_source("Right")}, {"entities/Base.md": "Words of the right branch."})
    assert "wiki/entities/Base.md" in project.merge()
    project.resolve("ours")
    capsys.readouterr()

    project.run("sync", *PLACES)

    assert f"git show {left}:wiki/entities/Base.md  # entities/Base.md: Description" in capsys.readouterr().err
    assert project.place("Words of the right branch.") == "entities/Base.md"
    assert project.pages() == {"Base", "Left", "Right"}
    project.sync()


def test_a_squashed_branch_has_no_merge_and_still_keeps_all_texts(project):
    """Its commits are not in the history of the current branch, but still in the repository."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Left.md": "Words of the left branch."})
    project.branch("right", {"right.py": class_source("Right")}, {"entities/Right.md": "Words of the right branch."})
    with contextlib.suppress(subprocess.CalledProcessError):
        project.git("merge", "--squash", "left")

    for way in project.ways():
        project.resolve(way)
        project.commit()

        project.sync(again_later=True)

        assert project.pages() == {"Base", "Left", "Right"}
        assert project.place("Words of the left branch.") == "entities/Left.md"
        assert project.place("Words of the right branch.") == "entities/Right.md"


@pytest.mark.parametrize("how", ["open", "staged", "with new files"])
def test_local_changes_from_the_stash_keep_their_texts(project, how):
    """The new page of the local changes is in no commit, or in one that only has the new files of the stash."""
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Left.md": "Words of the left branch."})
    project.git("checkout", "-q", "-B", "right", "base")
    project.write({"right.py": class_source("Right")})
    api.sync_wiki("src", "wiki")
    project.note({"entities/Right.md": "Words of the local changes.", "entities/Base.md": "Words on an older page."})
    api.sync_wiki("src", "wiki")
    project.git("stash", *(["--include-untracked"] if how == "with new files" else []))
    project.git("merge", "-q", "--ff-only", "left")
    with pytest.raises(subprocess.CalledProcessError):
        project.git("stash", "pop")

    for way in project.ways(*(["folder"] if how == "with new files" else WAYS)):
        if way in ("helper", "folder"):
            project.resolve(way)
        else:
            project.git("checkout", f"--{way}", "--", *project.git("diff", "--name-only", "--diff-filter=U").splitlines())
        if how == "staged":
            project.git("add", "-A")
        project.sync(again_later=True)

        assert project.pages() == {"Base", "Left", "Right"}
        assert project.place("Words of the left branch.") == "entities/Left.md"
        assert project.place("Words of the local changes.") == "entities/Right.md"
        assert project.place("Words on an older page.") == "entities/Base.md"


def test_a_page_that_somebody_has_edited_since_the_merge_is_still_known(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")})
    project.branch("right", {"right.py": class_source("Right")})
    project.merge()
    project.resolve("ours")
    project.commit()
    project.note({"entities/Left.md": "Words after the merge."})
    project.commit()

    project.sync()

    assert project.pages() == {"Base", "Left", "Right"}
    assert project.place("Words after the merge.") == "entities/Left.md"


def test_a_rebased_branch_has_no_merge_and_still_keeps_all_texts(project):
    project.start({"base.py": class_source("Base")})
    project.branch("left", {"left.py": class_source("Left")}, {"entities/Left.md": "Words of the left branch."})
    project.branch("right", {"right.py": class_source("Right")}, {"entities/Right.md": "Words of the right branch."})
    with contextlib.suppress(subprocess.CalledProcessError):
        project.git("rebase", "left")
    project.git("checkout", "--theirs", "--", "wiki")
    project.git("add", "-A")
    project.git("-c", "core.editor=true", "rebase", "--continue")

    project.sync(again_later=True)

    assert project.place("Words of the left branch.") == "entities/Left.md"
    assert project.place("Words of the right branch.") == "entities/Right.md"

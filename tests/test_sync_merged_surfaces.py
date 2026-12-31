"""The index that stays after a merge only knows the flow and workflow pages of its own branch, and some of them can have other names."""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess

import pytest

from llm_wiki_cli import api
from tests.merged_branches import ALL_WAYS, MOST_WAYS, PLACES, Project, class_source, job_source

STEPS = {f"s{step}.py": f"def step{step}(a):\n    return a\n" for step in range(1, 8)}
JOB, MORE = job_source("run_job", 1, 2, 3), job_source("run_job", 4, 5, 6)
HANDLER = "from fastapi import FastAPI\n" + job_source("run", 1, 2, 3).replace("\n\ndef ", '\napp = FastAPI()\n\n\n@app.get("/run")\ndef ')


@pytest.fixture
def project(tmp_path, monkeypatch):
    return Project(tmp_path / "project", monkeypatch)


def page_of(project: Project, source: str, kind: str = "workflows") -> Path:
    """Return the page of the only function in a file that has one, as the index knows it."""
    rows = json.loads((project.wiki / ".llm-wiki-surface.json").read_text(encoding="utf-8"))["pages"]
    page, = {project.wiki / row["canonical_path"] for row in rows if row["kind"] == kind and row["source_path"] == source}
    return page


def branch(project: Project, name: str, files: dict[str, str | None], texts: dict[str, str] | None = None, kind: str = "workflows") -> str:
    """Change files in a branch, and write about the functions in some of them."""
    project.git("checkout", "-q", "-B", name, "base")
    project.write(files)
    api.sync_wiki("src", "wiki", force=True)
    for source, words in (texts or {}).items():
        page = page_of(project, source, kind)
        text = re.sub(r"(?s)(## Behavior\n\n).*", rf"\1{words}\n", page.read_text(encoding="utf-8"))
        page.write_text(text, encoding="utf-8", newline="\n")
        api.sync_wiki("src", "wiki")
        assert words in page.read_text(encoding="utf-8")
    return project.commit()


def generated(wiki: Path, kind: str) -> dict[str, str]:
    return {page.name: page.read_text(encoding="utf-8").partition("## Behavior")[0] for page in (wiki / kind).glob("*.md")}


def check(project: Project, texts: dict[str, str], told: str = "", kinds: tuple[str, ...] = ("workflows",)) -> None:
    """The pages are those of a new wiki, and each text is on the page of its function, or the sync has named it."""
    fresh = project.root / "fresh"
    api.bootstrap_wiki("src", str(fresh), skip_flows="flows" not in kinds)
    for kind in kinds:
        assert generated(project.wiki, kind) == generated(fresh, kind) != {}
    named = [subprocess.run(["git", "show", name], cwd=project.root, capture_output=True, text=True, check=True).stdout
             for name in re.findall(r"^  git show (\S+)  #", told, re.MULTILINE)]
    for source, words in texts.items():
        if not any(words in text for text in named):
            assert project.place(words) == page_of(project, source, kinds[0]).relative_to(project.wiki).as_posix()


@pytest.mark.parametrize("current", ["left", "right"])
def test_one_branch_adds_a_second_function_with_the_same_name(project, current, capsys):
    """The page of the first function gets a longer name there. The other branch writes on it under the short one."""
    project.start({**STEPS, "job.py": JOB})
    branch(project, "left", {"more.py": MORE}, {"more.py": "Words on more."})
    branch(project, "right", {"other.py": class_source("Other")}, {"job.py": "Words on the job."})
    project.git("checkout", "-q", current)

    for way in project.ways(*ALL_WAYS):
        project.merge(other={"left": "right", "right": "left"}[current])
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)
        told = capsys.readouterr().err
        project.sync(again_later=True)

        check(project, {"job.py": "Words on the job.", "more.py": "Words on more."}, told)


@pytest.mark.parametrize("current", ["left", "right"])
@pytest.mark.parametrize("place, name", [("a/job.py", "_run_job"), ("b/job.py", "run_job"), ("more.py", "run_job")])
@pytest.mark.parametrize("steps, is_same", [((1, 2, 3), True), ((4, 5, 6), False)])
def test_text_only_follows_a_function_to_a_new_name_or_file_if_it_is_still_the_same(project, place, name, steps, is_same, current, capsys):
    """The page keeps its name in all cases, so Git and a sync find the versions of both functions in one file."""
    project.start({**STEPS, "a/job.py": JOB})
    branch(project, "left", {"a/job.py": None, place: job_source(name, *steps)})
    branch(project, "right", {"other.py": class_source("Other")}, {"a/job.py": "Words on the job."})
    project.git("checkout", "-q", current)

    for way in project.ways(*ALL_WAYS):
        project.merge(other={"left": "right", "right": "left"}[current])
        project.resolve(way)
        capsys.readouterr()
        page = project.wiki / "workflows/run_job.md"
        if not is_same and "`s1.step1`" in page.read_text(encoding="utf-8"):
            # The wiki has the page of the function that is gone, so somebody has to move its text first.
            with pytest.raises(SystemExit):
                project.run("sync", *PLACES)
            assert "human-authored Behavior: workflows/run_job.md" in capsys.readouterr().err
            assert "Words on the job." in page.read_text(encoding="utf-8")
            continue
        project.run("sync", *PLACES)
        told = capsys.readouterr().err
        project.sync(again_later=True)

        text = page.read_text(encoding="utf-8")
        assert f"**Entry point:** `{Path(place).stem}.{name}`" in text and ("Words on the job." in text) is is_same
        assert ("git show" in told and "workflows/run_job.md" in told) is not is_same


@pytest.mark.parametrize("words", ["Words on the new job.", ""])
@pytest.mark.parametrize("current", ["left", "right"])
def test_text_about_another_function_is_named_if_somebody_edits_the_page_before_the_sync(project, words, current, capsys):
    project.start({**STEPS, "job.py": JOB})
    branch(project, "left", {"job.py": job_source("_run_job", 4, 5, 6)})
    branch(project, "right", {"other.py": class_source("Other")}, {"job.py": "Words on the job."})
    project.git("checkout", "-q", current)
    project.merge(other={"left": "right", "right": "left"}[current])
    project.resolve({"left": "ours", "right": "theirs"}[current])
    project.commit()
    page = project.wiki / "workflows/run_job.md"
    text = page.read_text(encoding="utf-8")
    page.write_text(re.sub(r"(?s)(## Behavior\n\n).*", rf"\1{words}\n", text) if words else f"{text}\n", encoding="utf-8", newline="\n")
    project.commit()
    capsys.readouterr()

    project.run("sync", *PLACES)
    told = capsys.readouterr().err
    text = page.read_text(encoding="utf-8")
    assert "**Entry point:** `job._run_job`" in text and words in text and "Words on the job." not in text
    assert "git show" in told and "workflows/run_job.md" in told


@pytest.mark.parametrize("comment", ["", "# It was def run_job() before.\n"])
def test_text_goes_with_a_method_whose_class_gets_a_new_name(project, comment):
    def job(name):
        return comment + JOB.replace("def run_job(a):", f"class {name}:\n    @staticmethod\n    def run_job(a):").replace("\n    a = ", "\n        a = ").replace(
            '\n    """', '\n        """').replace("\n    return a", "\n        return a")

    project.start({**STEPS, "job.py": job("Job")})
    branch(project, "left", {"job.py": job("_Job")})
    branch(project, "right", {"other.py": class_source("Other")}, {"job.py": "Words on the job."})

    for way in project.ways(*ALL_WAYS):
        project.merge()
        project.resolve(way)
        project.sync()

        check(project, {"job.py": "Words on the job."})


@pytest.mark.parametrize("current", ["left", "right"])
def test_text_stays_with_its_function_if_another_one_has_the_same_calls(project, current, capsys):
    project.start({**STEPS, "job.py": JOB})
    longer, private = job_source("run_job", 1, 2, 3, 4), job_source("_run_job", 1, 2, 3)
    branch(project, "left", {"job.py": private})
    branch(project, "right", {"job.py": longer}, {"job.py": "Words on the job."})
    project.git("checkout", "-q", current)

    for way in project.ways(*ALL_WAYS):
        project.merge(other={"left": "right", "right": "left"}[current])
        project.write({"job.py": f"{longer}\n\n{private}"})
        project.git("add", "-A", "src")
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)
        told = capsys.readouterr().err

        pages = [page.read_text(encoding="utf-8") for page in (project.wiki / "workflows").glob("*.md")]
        first, second = sorted(pages, key=lambda text: "`job._run_job`" in text)
        assert "**Entry point:** `job.run_job`" in first and "**Entry point:** `job._run_job`" in second
        assert "Words on the job." not in second
        assert "Words on the job." in first or "git show" in told and "workflows/run_job.md" in told


def test_text_from_before_both_branches_stays_with_its_function(project):
    project.start({**STEPS, "job.py": JOB})
    branch(project, "base", {}, {"job.py": "Words from before."})
    branch(project, "left", {"more.py": MORE})
    branch(project, "right", {"other.py": class_source("Other")})

    for way in project.ways(*MOST_WAYS, "theirs", "checkout"):
        project.merge()
        project.resolve(way)
        project.sync()

        check(project, {"job.py": "Words from before."})


@pytest.mark.parametrize("words", ["", "Words on the flow."])
def test_a_page_that_only_one_branch_has_shows_the_merged_source(project, words):
    """No index in the wiki names the flow and the workflow of the other branch. Still, a change of this one reaches them."""
    project.write({**STEPS, "base.py": class_source("Base")})
    api.bootstrap_wiki("src", "wiki")
    project.commit()
    branch(project, "left", {"fresh.py": HANDLER}, {"fresh.py": words} if words else None, kind="flows")
    branch(project, "right", {"s2.py": "from s4 import step4\n\n\ndef step2(a):\n    print(a)\n    return step4(a)\n"})

    for way in project.ways("ours", "helper", "folder"):
        project.merge()
        project.resolve(way)
        project.sync()

        check(project, {"fresh.py": words} if words else {}, kinds=("flows", "workflows"))
        assert "step4" in page_of(project, "fresh.py", "flows").read_text(encoding="utf-8")


def test_a_section_of_a_person_stays_on_a_page_of_the_other_branch(project):
    """A sync would replace such a page by the generated one, so it leaves it as it is."""
    project.start({**STEPS, "base.py": class_source("Base")})
    branch(project, "left", {"job.py": JOB})
    project.edit("workflows/run_job.md", more="## Notes\n\nCall Eva first.")
    project.commit()
    branch(project, "right", {"other.py": class_source("Other")})

    project.merge()
    project.resolve("ours")
    project.sync()

    assert "## Notes\n\nCall Eva first." in project.text("workflows/run_job.md")


@pytest.mark.parametrize("way", ["ours", "folder"])
def test_a_page_of_a_person_with_the_name_of_a_function_stays(project, way):
    """This branch has replaced the function by a page of its own, and the other one adds a second function with this name."""
    project.start({**STEPS, "job.py": JOB})
    branch(project, "left", {"more.py": MORE})
    branch(project, "right", {"job.py": None})
    project.put("workflows/run_job.md", "# How we run jobs\n\nAsk Eva first.\n")
    project.finish()

    project.merge()
    project.git("rm", "-q", "--ignore-unmatch", "--cached", "src/job.py")
    (project.root / "src/job.py").unlink(missing_ok=True)
    project.git("checkout", "HEAD", "--", "wiki/workflows/run_job.md")
    project.resolve(way)
    before = project.text("workflows/run_job.md")
    api.sync_wiki("src", "wiki")

    assert "Ask Eva first." in before
    assert project.text("workflows/run_job.md") == before


def test_a_text_that_can_belong_to_another_file_stops_the_sync(project):
    """Both files have the same name, so the page of the moved function looks like that of the former one.

    Git has put the text into the file of the former one. Nobody can tell the
    sync for sure to which of them it belongs, and it must not hide it.
    """
    project.start({**STEPS, "one/job.py": JOB})
    branch(project, "left", {"one/job.py": None, "two/job.py": JOB}, {"two/job.py": "Words on the moved one."})
    branch(project, "right", {"third/job.py": MORE})

    for way in project.ways("theirs", "helper"):
        project.merge()
        project.resolve(way)
        before = project.snapshot()
        with pytest.raises(api.WorkspaceStateError, match="Review unverified workflow page"):
            api.sync_wiki("src", "wiki")

        assert project.snapshot() == before
        assert "Words on the moved one." in "".join(page.read_text(encoding="utf-8") for page in (project.wiki / "workflows").glob("*.md"))


def test_a_text_under_the_new_name_of_a_function_is_named_if_it_gives_way(project, capsys):
    """Somebody has taken the version of this branch, which still has the former name of the function."""
    project.start({**STEPS, "job.py": JOB})
    branch(project, "base", {}, {"job.py": "Words from before."})
    left = branch(project, "left", {"job.py": job_source("run_task", 1, 2, 3)}, {"job.py": "Words on the task."})
    branch(project, "right", {}, {"job.py": "Words on the job."})

    project.merge()
    project.resolve("ours")
    capsys.readouterr()
    project.run("sync", *PLACES)

    assert "Words on the job." in project.text("workflows/run_task.md")
    assert f"git show {left[:12]}:wiki/workflows/run_task.md  # workflows/run_task.md: Behavior" in capsys.readouterr().err


@pytest.mark.parametrize("writer", ["left", "right", "both"])
def test_two_new_functions_with_the_same_name_keep_their_own_texts(project, writer, capsys):
    """Both branches give the page of their function the same name. The text about one of them must not get to the other."""
    texts = {"job.py": "Words on the job."} if writer != "right" else {}, {"more.py": "Words on more."} if writer != "left" else {}
    project.start({**STEPS, "base.py": class_source("Base")})
    branch(project, "left", {"job.py": JOB}, texts[0])
    branch(project, "right", {"more.py": MORE}, texts[1])

    # Between two texts, the helper lets a person decide.
    for way in project.ways(*(way for way in ALL_WAYS if way != "helper" or writer != "both")):
        project.merge()
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)
        told = capsys.readouterr().err

        check(project, {**texts[0], **texts[1]}, told)
        for name, page in re.findall(r"^  git show (\S+)  # (\S+): Behavior$", told, re.MULTILINE):
            text = subprocess.run(["git", "show", name], cwd=project.root, capture_output=True, text=True, check=True).stdout
            source, = (source for source, words in {**texts[0], **texts[1]}.items() if words in text)
            assert page == page_of(project, source).relative_to(project.wiki).as_posix()


def test_a_text_is_named_if_two_merges_have_removed_its_page(project, capsys):
    """The second branch has renamed the function, and somebody has taken its page. The function itself has stayed, with the steps of the first one."""
    project.start({**STEPS, "job.py": JOB, "more.py": MORE})
    branch(project, "left", {"more.py": job_source("run_job", 4, 5, 7)})
    branch(project, "right", {"more.py": job_source("go_on", 4, 5, 6)})
    writer = branch(project, "third", {}, {"more.py": "Words on more."})
    page = page_of(project, "more.py").relative_to(project.wiki).as_posix()

    for other in ("left", "right"):
        project.merge(other=other)
        project.write({"more.py": job_source("run_job", 4, 5, 7)})
        project.resolve("theirs")
        project.commit()
    assert not (project.wiki / page).exists()
    capsys.readouterr()
    project.run("sync", *PLACES)
    told = capsys.readouterr().err

    check(project, {"more.py": "Words on more."}, told)
    assert f"git show {writer[:12]}:wiki/{page}  # {page}: Behavior" in told


def test_a_text_on_a_flow_page_is_on_the_page_of_its_function_or_named(project, capsys):
    """One branch moves the function, and the other one adds a second one. So the page of the flow has another name in each branch and after the merge."""
    project.write({**STEPS, "one/job.py": HANDLER})
    api.bootstrap_wiki("src", "wiki")
    project.commit()
    branch(project, "left", {"one/job.py": None, "more.py": HANDLER}, {"more.py": "Words on the flow."}, kind="flows")
    branch(project, "right", {"job.py": HANDLER.replace("step1", "step4").replace("s1", "s4")})

    for way in project.ways(*ALL_WAYS):
        project.merge()
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)
        told = capsys.readouterr().err

        page = page_of(project, "more.py", "flows")
        assert "Words on the flow." in page.read_text(encoding="utf-8") or f"  # {page.relative_to(project.wiki).as_posix()}: Behavior\n" in told


@pytest.mark.parametrize("current", ["left", "right"])
def test_one_of_two_texts_about_a_function_gives_way_if_its_page_has_two_names(project, current, capsys):
    """Both branches write about the same function. In one of them, a second function has given its page a longer name."""
    project.start({**STEPS, "job.py": JOB})
    branch(project, "left", {"more.py": MORE}, {"job.py": "Words of the left."})
    branch(project, "right", {"other.py": class_source("Other")}, {"job.py": "Words of the right."})
    project.git("checkout", "-q", current)

    # The other ways leave conflict marks around both texts, and a person has to decide.
    for way in project.ways("ours", "theirs", "folder"):
        project.merge(other={"left": "right", "right": "left"}[current])
        project.resolve(way)
        capsys.readouterr()
        project.run("sync", *PLACES)
        told = capsys.readouterr().err

        page = page_of(project, "job.py")
        stays, goes = sorted(("Words of the left.", "Words of the right."), key=lambda words: words not in page.read_text(encoding="utf-8"))
        check(project, {"job.py": stays})
        name, = re.findall(rf"^  git show (\S+)  # workflows/{page.name}: Behavior$", told, re.MULTILINE)
        assert goes in subprocess.run(["git", "show", name], cwd=project.root, capture_output=True, text=True, check=True).stdout


OWN_PAGE = "# How we run jobs\n\nAsk Eva first.\n\n## Behavior\n\nIt takes a day.\n"


def put_own_page_into_the_file_of_a_function(project: Project, files: dict[str, str | None]) -> None:
    """The current branch has a page of a person in place of a function. In the other one, the page of this function gets a longer name."""
    project.start({**STEPS, "job.py": JOB})
    branch(project, "left", files)
    branch(project, "right", {"job.py": None})
    project.put("workflows/run_job.md", OWN_PAGE)
    project.finish()


def test_a_page_of_a_person_comes_back_if_git_has_put_it_into_the_file_of_a_function(project):
    put_own_page_into_the_file_of_a_function(project, {"more.py": MORE})

    for way in project.ways("ours", "folder"):
        project.merge()
        project.resolve(way)
        project.sync()

        assert project.text("workflows/run_job.md") == OWN_PAGE
        assert project.place("Ask Eva first.") == "workflows/run_job.md"


def test_a_page_of_a_person_with_a_name_that_two_functions_share_stops_the_sync(project, capsys):
    """The same happens without a merge. Nothing changes until somebody has given the page another name."""
    put_own_page_into_the_file_of_a_function(project, {"more.py": MORE, "third.py": job_source("run_job", 1, 5, 7)})

    project.merge()
    project.resolve("ours")
    before = project.snapshot()
    capsys.readouterr()
    with pytest.raises(SystemExit):
        project.run("sync", *PLACES)

    assert "Review unverified workflow page: run_job.md" in capsys.readouterr().err
    assert project.snapshot() == before
    project.place("Ask Eva first.")


def test_a_text_whose_link_follows_its_page_is_not_reported(project, capsys):
    """A second function gives the linked page another name. The text itself stays where it is."""
    project.start({**STEPS, "job.py": JOB, "mail.py": job_source("send", 4, 5, 6)})
    branch(project, "left", {"other.py": class_source("Other")}, {"mail.py": "Runs after [the job](run_job.md)."})
    branch(project, "right", {"more.py": MORE})
    project.git("checkout", "-q", "left")

    project.merge(other="right")
    project.resolve("folder")
    capsys.readouterr()
    project.run("sync", *PLACES)

    assert "git show" not in capsys.readouterr().err
    page = page_of(project, "job.py").name
    assert page != "run_job.md" and f"Runs after [the job]({page})." in page_of(project, "mail.py").read_text(encoding="utf-8")

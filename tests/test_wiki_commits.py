"""What Git knows about both sides of a merge, and which pages it has mixed up."""

from __future__ import annotations

import contextlib
import hashlib
from itertools import count
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from llm_wiki_cli.services import wiki_commits
from llm_wiki_cli.services.wiki_commits import WikiCommits, is_same_text, lost_state_files
from llm_wiki_cli.services.wiki_merge import lay_out
from llm_wiki_engine.knowledge_storage_io import KnowledgeStorageError

MANIFEST = ".llm-wiki-manifest.json"


class Repository:
    """A repository with a folder of pages. Its manifests are only good for comparing them."""

    def __init__(self, root: Path):
        self.root, self.wiki = root, root / "wiki"
        self.git("init", "-q", "-b", "main")

    def git(self, *args: str, **environment: str) -> str:
        return subprocess.run([
            "git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
            "-c", "core.hooksPath=.git/hooks", "-c", "core.autocrlf=false", "-c", "maintenance.auto=false", *args,
        ], cwd=self.root, env={**os.environ, **environment}, check=True, capture_output=True, text=True, encoding="utf-8").stdout.strip()

    def write(self, state: str | None, **pages: str | None) -> None:
        """Write pages, and the state of a sync. ``a__B`` stands for ``a/B.md``."""
        for name, text in pages.items():
            path = self.wiki / f"{name.replace('__', '/')}.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.unlink(missing_ok=True) if text is None else path.write_text(text, encoding="utf-8", newline="\n")
        if state is not None:
            (self.wiki / MANIFEST).write_text(json.dumps({"version": 8, "artifact_hashes": {"state": state}}) + "\n", encoding="utf-8", newline="\n")

    def commit(self, state: str | None = None, year: int | None = None, **pages: str | None) -> str:
        """Commit everything. A ``year`` tells the commit from all others, as the time of its author does otherwise."""
        self.write(state, **pages)
        self.git("add", "-A")
        time = {name: f"{year}-01-01T00:00:00Z" for name in ("GIT_AUTHOR_DATE", "GIT_COMMITTER_DATE")} if year is not None else {}
        self.git("commit", "-q", "--allow-empty", "-m", "change", **time)
        return self.git("rev-parse", "HEAD")

    def attempt(self, *args: str) -> None:
        with contextlib.suppress(subprocess.CalledProcessError):
            self.git(*args)

    def merge(self, other: str, side: str = "ours") -> str:
        """Merge a branch, take the wiki from one side in each conflict, and commit."""
        self.attempt("merge", "--no-ff", "--no-edit", other)
        self.attempt("checkout", f"--{side}", "--", "wiki")
        return self.commit() if (self.root / ".git/MERGE_HEAD").exists() else self.git("rev-parse", "HEAD")

    def write_source(self, name: str) -> None:
        (self.root / f"{name}.py").write_text(f"{name} = 1\n", encoding="utf-8", newline="\n")

    def amend(self, year: int) -> str:
        """Put all changes into the last commit, which keeps the time of its author."""
        self.git("add", "-A")
        self.git("commit", "-q", "--amend", "--no-edit", GIT_COMMITTER_DATE=f"{year}-01-01T00:00:00Z")
        return self.git("rev-parse", "HEAD")

    def go_on(self, command: str) -> None:
        """Finish a rebase or a pick with the wiki of the current branch."""
        while any((self.root / ".git" / name).exists() for name in ("rebase-merge", "CHERRY_PICK_HEAD")):
            self.git("checkout", "HEAD", "--", "wiki")
            self.git("add", "-A")
            self.attempt("-c", "core.editor=true", command, "--continue")

    def pick(self, commit: str, wiki: str = "HEAD", year: int = 2009) -> str:
        """Pick a commit and take the whole wiki from one side."""
        self.attempt("cherry-pick", "--no-commit", commit)
        self.git("rm", "-rqf", "--ignore-unmatch", "wiki")
        self.git("checkout", wiki, "--", "wiki")
        self.git("commit", "-q", "--allow-empty", "-C", commit, GIT_COMMITTER_DATE=f"{year}-01-01T00:00:00Z")
        return self.git("rev-parse", "HEAD")

    @property
    def commits(self) -> WikiCommits:
        return WikiCommits(self.wiki)


@pytest.fixture
def repository(tmp_path):
    return Repository(tmp_path)


def _page(name: str, text: str = "Text.") -> str:
    rows = "\n".join(f"| `m{number}` | `()` | — | Does {number}. |" for number in range(12))
    return f"# {name}\n\n**Location:** `{name.lower()}.py:1`\n\n## Description\n\n{text}\n\n## Methods\n\n{rows}\n"


@pytest.fixture
def branches(repository):
    """Two branches that each have their own state of the wiki."""
    base = repository.commit("base", entities__A=_page("A"), entities__B=_page("B"))
    repository.git("checkout", "-q", "-b", "left")
    left = repository.commit("left", entities__Left=_page("Left"))
    repository.git("checkout", "-q", "-b", "right", base)
    right = repository.commit("right", entities__Right=_page("Right"))
    return repository, base, left, right


def _merges(repository) -> list[tuple[str, ...]]:
    return [(merge.ours, merge.theirs, *merge.earlier) for merge in repository.commits.merges]


def _branches(repository) -> list[tuple[str, ...]]:
    return [(branch.commit, *branch.earlier) for branch in repository.commits.branches]


@pytest.mark.parametrize("side", ["ours", "theirs"])
def test_a_merge_is_unfinished_until_a_sync_has_run(branches, side):
    repository, base, left, right = branches
    assert _merges(repository) == [] and repository.commits.sides == (right,)

    repository.attempt("merge", "--no-edit", "left")
    assert _merges(repository) == [(right, left, base)]  # The manifest has conflict marks.
    repository.git("checkout", f"--{side}", "--", "wiki")
    assert repository.commits.sides == (right, left)
    repository.commit()
    assert _merges(repository) == [(right, left, base)]  # Nobody has run a sync yet.
    repository.commit(guides__later="Later.\n")
    assert _merges(repository) == [(right, left, base)]

    repository.write("after the merge")
    assert _merges(repository) == []
    synced = repository.commit()
    assert _merges(repository) == [] and repository.commits.sides == (synced,)


@pytest.mark.parametrize("synced", ["left", "right"])
def test_a_merge_with_one_new_state_is_complete(repository, synced):
    """As for an ordinary pull request, only one branch has run a sync. The other one can have changed pages."""
    base = repository.commit("base", entities__A=_page("A"))
    repository.git("checkout", "-q", "-b", "left")
    repository.commit("left" if synced == "left" else None, entities__Left=_page("Left"))
    repository.git("checkout", "-q", "-b", "right", base)
    repository.commit("right" if synced == "right" else None, entities__A=_page("A", "Words."))

    repository.attempt("merge", "--no-ff", "--no-commit", "left")
    assert _merges(repository) == [] and repository.commits.operation is not None
    repository.commit()
    assert _merges(repository) == [] and repository.commits.other_states() == []


@pytest.mark.parametrize("command", [["merge", "--no-edit"], ["merge", "--squash"], ["rebase"]], ids=["merge", "squash", "rebase"])
def test_a_branch_without_a_wiki_has_no_state(repository, command):
    """It has started before the repository had a wiki."""
    (repository.root / "code.py").write_text("NUMBER = 1\n", encoding="utf-8")
    base = repository.git("commit", "-q", "--allow-empty", "-m", "start") or repository.git("rev-parse", "HEAD")
    repository.git("checkout", "-q", "-b", "old")
    (repository.root / "old.py").write_text("NUMBER = 2\n", encoding="utf-8")
    repository.git("add", "-A")
    repository.git("commit", "-q", "-m", "old", "--date=2001-01-01T00:00:00Z")
    repository.git("checkout", "-q", "-b", "right", base)
    repository.commit("right", entities__Right=_page("Right"))
    repository.git("checkout", "-q", "old" if command[0] == "rebase" else "right")

    repository.git(*command, "right" if command[0] == "rebase" else "old")
    if "--squash" in command:
        repository.git("-c", "core.editor=true", "commit", "-q")

    assert (repository.root / "old.py").exists() and (repository.wiki / MANIFEST).exists()
    assert _branches(repository) == []


def test_a_merge_that_has_damaged_the_manifest_is_unfinished(branches):
    """A rule in .gitattributes can tell Git to put the lines of both versions together."""
    repository, base, left, right = branches
    repository.attempt("merge", "--no-edit", "left")
    repository.git("checkout", "--ours", "--", "wiki")
    manifest = repository.wiki / MANIFEST
    manifest.write_text(manifest.read_text(encoding="utf-8") * 2, encoding="utf-8", newline="\n")
    repository.commit()
    assert _merges(repository) == [(right, left, base)]
    repository.commit(guides__later="Later.\n")
    assert _merges(repository) == [(right, left, base)]


def test_two_merges_without_a_sync_are_both_unfinished(branches):
    repository, base, left, right = branches
    repository.attempt("merge", "--no-edit", "left")
    repository.git("checkout", "--ours", "--", "wiki")
    first = repository.commit()
    repository.git("checkout", "-q", "-b", "third", base)
    third = repository.commit("third", entities__Third=_page("Third"))
    repository.git("checkout", "-q", "right")

    repository.attempt("merge", "--no-edit", "third")

    assert _merges(repository) == [(first, third, base), (right, left, base)]


@pytest.mark.parametrize("sides", [("ours", "ours"), ("ours", "theirs"), ("theirs", "ours"), ("theirs", "theirs")], ids="-".join)
def test_a_sync_adds_several_branches_in_the_order_of_their_merges(branches, sides):
    """The third branch has started from the left one, so its base is there, whatever index somebody has taken."""
    repository, base, start, right = branches
    repository.git("checkout", "-q", "-b", "third", start)
    third = repository.commit("third", entities__Third=_page("Third"))
    repository.git("checkout", "-q", "left")
    left = repository.commit("left, second", entities__Second=_page("Second"))
    repository.git("checkout", "-q", "right")
    for other, side in zip(("left", "third"), sides):
        repository.attempt("merge", "--no-edit", other)
        repository.git("checkout", f"--{side}", "--", "wiki")
        repository.commit()

    assert [(branch.commit, *branch.earlier) for branch in repository.commits.branches] == [(right,), (left, base), (third, start)]
    repository.write("after the merges")
    assert repository.commits.branches == () and _merges(repository) == []


@pytest.mark.parametrize("committed", [True, False], ids=["committed", "open"])
@pytest.mark.parametrize("words", ["Words.", None], ids=["changed", "removed"])
def test_a_later_change_of_a_single_page_is_an_edit(branches, words, committed):
    """All files of the current branch are as before, but nobody has taken its wiki."""
    repository, _, _, right = branches
    repository.git("checkout", "-q", "left")
    repository.commit("left, second", entities__Second=_page("Second"))
    repository.git("checkout", "-q", "right")
    merged = repository.merge("left")
    name = "entities/Left.md"
    assert not repository.commits.is_changed_later(name)

    repository.write(None, entities__Left=_page("Left", words) if words is not None else None)
    if committed:
        repository.commit()
    assert repository.commits.is_changed_later(name)

    repository.git("reset", "-q", "--hard", merged)
    repository.git("rm", "-rqf", "wiki")
    repository.git("checkout", right, "--", "wiki")
    if committed:
        repository.commit()
    assert not repository.commits.is_changed_later(name)


def test_a_committed_conflict_is_known_whatever_names_its_marks_have(branches):
    """Git repeats the merge with the names of the commits, and not with those of the branches."""
    repository, _, _, _ = branches
    for branch in ("left", "right"):
        repository.git("checkout", "-q", branch)
        repository.commit(f"{branch}, second", entities__A=_page("A", f"Words of {branch}."))
    repository.attempt("merge", "--no-edit", "left")
    repository.git("checkout", "--ours", "--", f"wiki/{MANIFEST}")
    repository.commit()
    commits, name = repository.commits, "entities/A.md"
    text = (repository.wiki / name).read_text(encoding="utf-8")
    automatic = commits.automatic(commits.merges[0])

    assert ">>>>>>> left" in text and automatic.is_open(name, text) and not commits.has_no_question(f"wiki/{name}")
    assert not automatic.is_open(name, text.replace("Words of left.", "Other words."))


@pytest.mark.parametrize("later", ["pull request", "merged back", "whole wiki", "only the index"])
def test_an_unfinished_merge_stays_known_whatever_follows(branches, later):
    """Another merge or commit can bring a state, but no sync has written it since then."""
    repository, base, left, right = branches
    repository.merge("left")
    if later == "pull request":
        repository.git("checkout", "-q", "-b", "topic")
        repository.commit(guides__more="More.\n")
        repository.git("checkout", "-q", "right")
        repository.merge("topic")
    elif later == "merged back":
        repository.git("checkout", "-q", "left")
        left = repository.commit(guides__left="Left.\n")
        repository.merge("right")
    else:
        repository.git("checkout", "left", "--", "wiki" if later == "whole wiki" else f"wiki/{MANIFEST}")
        repository.commit()

    assert _branches(repository) == ([(left,), (right, base)] if later == "merged back" else [(right,), (left, base)])
    repository.write("after the merge")
    assert _branches(repository) == []


def test_a_page_that_somebody_brings_back_from_a_branch_is_no_edit(branches):
    """The first merge has dropped it, and the second one adds the lines of a third branch."""
    repository, base, *_ = branches
    repository.git("checkout", "-q", "left")
    repository.commit("left again", entities__A=_page("A", "Words of the left branch."))
    repository.git("checkout", "-q", "-b", "third", base)
    repository.commit("third", entities__A=_page("A").replace("Does 11.", "Words of the third branch."))
    repository.git("checkout", "-q", "right")
    repository.attempt("merge", "--no-commit", "left")
    repository.git("checkout", "--ours", "--", f"wiki/{MANIFEST}")
    repository.commit(entities__A=None)
    repository.git("checkout", "left", "--", "wiki")
    repository.commit()
    repository.merge("third")

    page = (repository.wiki / "entities/A.md").read_bytes()
    assert b"Words of the left branch." in page and b"Words of the third branch." in page
    assert repository.commits.is_made_by_git("entities/A.md", page)


def test_a_merge_can_take_an_older_state_than_the_branch_has(branches):
    repository, base, left, right = branches
    repository.git("checkout", "-q", "-b", "third", "left")
    third = repository.commit("third", entities__Third=_page("Third"))
    repository.merge("right")
    repository.git("checkout", "-q", "left")
    repository.merge("right")
    repository.git("checkout", "-q", "third")

    repository.merge("left", "theirs")

    assert json.loads((repository.wiki / MANIFEST).read_text(encoding="utf-8"))["artifact_hashes"] == {"state": "left"}
    assert _branches(repository) == [(third,), (right, base)]


def test_a_picked_commit_can_take_the_state_of_a_merged_branch_forward(branches):
    repository, base, left, right = branches
    repository.git("checkout", "-q", "left")
    follow = repository.commit("left, second", 2001, entities__Left=_page("Left", "Words."))
    repository.git("checkout", "-q", "right")
    repository.merge(left, "theirs")

    repository.git("cherry-pick", follow)

    assert _branches(repository) == [(right,), (left, base), (follow, left)]


@pytest.mark.parametrize("command", [["merge", "--squash"], ["cherry-pick"]], ids=["squash", "pick"])
def test_the_wiki_of_a_copied_branch_is_no_new_state(branches, command):
    """Git does not know the branch of these commits. A later commit takes the whole wiki from there."""
    repository, base, left, right = branches
    repository.attempt(*command, "left")
    repository.git("checkout", "--ours", "--", "wiki")
    repository.git("add", "-A")
    repository.git("-c", "core.editor=true", "commit", "-q", "--allow-empty")
    assert _branches(repository) == [(right,), (left, base)]

    repository.git("checkout", "left", "--", "wiki")
    repository.commit()

    assert _branches(repository) == [(right,), (left, base)]
    repository.commit("after the merge")
    assert _branches(repository) == []


def test_branches_with_the_same_state_have_nothing_to_combine(branches):
    """Somebody has picked a commit together with its sync, and has merged its branch later."""
    repository, base, _, _ = branches
    repository.git("checkout", "-q", "-b", "release", base)
    repository.commit(guides__release="Release.\n")
    repository.git("cherry-pick", "left")
    repository.merge("left")

    assert _branches(repository) == [] and len(repository.git("rev-parse", "HEAD^@").split()) == 2


@pytest.mark.parametrize("later", ["amended", "put together"])
def test_a_rebase_is_known_after_a_change_of_its_commits(branches, later):
    """The first commit has only changed the wiki, so nothing is left of it if somebody keeps the wiki of the other branch."""
    repository, base, left, _ = branches
    (repository.root / "code.py").write_text("NUMBER = 1\n", encoding="utf-8")
    right = repository.commit(None, 2001)
    repository.attempt("rebase", "left")
    repository.git("checkout", "--ours", "--", "wiki")
    repository.git("add", "-A")
    repository.git("-c", "core.editor=true", "rebase", "--continue")
    assert _branches(repository) == [(left,), (right, base)]

    if later == "amended":
        repository.git("commit", "--amend", "-q", "-m", "Another message")
    else:
        repository.git("reset", "-q", "--soft", "left")
        repository.commit()
    assert _branches(repository) == [(left,), (right, base)]

    repository.git("reset", "-q", "--hard", "left")
    assert _branches(repository) == []


@pytest.mark.parametrize("change", ["amended", "rebased"])
def test_the_search_does_not_follow_each_of_many_changed_commits(branches, monkeypatch, change):
    """None of them has a state of its own."""
    repository, base, _, _ = branches
    repository.git("checkout", "-q", "-b", "topic", base)
    for year in range(2001, 2011):
        (repository.root / "code.py").write_text(f"NUMBER = {year}\n", encoding="utf-8")
        repository.commit(None, year)
        if change == "amended":
            (repository.root / "code.py").write_text(f"NUMBER = {year} + 1\n", encoding="utf-8")
            repository.git("commit", "-q", "-a", "--amend", "--no-edit")
    if change == "rebased":
        repository.git("rebase", "-q", "left")
    real, calls = wiki_commits._git, []
    monkeypatch.setattr(wiki_commits, "_git", lambda root, arguments, **options: calls.append(arguments) or real(root, arguments, **options))

    assert _branches(repository) == []

    assert len(calls) < 40


def test_a_signed_commit_is_read_like_any_other(branches):
    """With this setting, Git shows what the program for signatures says before each commit."""
    repository, base, left, _ = branches
    head, _, message = repository.git("cat-file", "commit", "HEAD").partition("\n\n")
    signature = "gpgsig -----BEGIN PGP SIGNATURE-----\n \n abc\n -----END PGP SIGNATURE-----"
    signed = subprocess.run(["git", "hash-object", "-t", "commit", "-w", "--stdin"], cwd=repository.root, check=True, capture_output=True, text=True,
                            input=f"{head}\n{signature}\n\n{message}\n").stdout.strip()
    repository.git("reset", "-q", "--soft", signed)
    repository.git("config", "log.showSignature", "true")
    repository.git("config", "gpg.program", sys.executable)
    assert repository.git("log", "--max-count=1", "--format=%H") != signed

    repository.attempt("merge", "--no-edit", "left")

    assert _merges(repository) == [(signed, left, base)]


def test_a_partial_clone_says_how_to_get_earlier_versions(branches, tmp_path_factory):
    """Git leaves out files of earlier commits, and a sync does not use the network to get them."""
    repository, _, left, right = branches
    repository.merge("left")
    repository.git("config", "uploadpack.allowFilter", "true")
    clone = tmp_path_factory.mktemp("clone") / "copy"
    repository.git("clone", "-q", "--filter=blob:none", repository.root.as_uri(), str(clone))
    assert [branch.commit for branch in WikiCommits(clone / "wiki").branches] == [right, left]

    with pytest.raises(KnowledgeStorageError, match="this partial clone lacks earlier versions of the wiki. Get them with 'git log --all --patch -- :/wiki'"):
        lay_out(WikiCommits(clone / "wiki"), clone)
    subprocess.run(["git", "log", "--all", "--patch", "--", ":/wiki"], cwd=clone, check=True, capture_output=True)
    assert lay_out(WikiCommits(clone / "wiki"), clone).contents.keys() == lay_out(repository.commits, repository.root).contents.keys()


def test_a_clone_without_earlier_folders_goes_on_like_a_shallow_one(branches, tmp_path_factory):
    """Nothing in it tells about the states of both branches, and most merges have nothing to combine."""
    repository, _, left, _ = branches
    repository.merge("left")
    repository.git("config", "uploadpack.allowFilter", "true")
    clone = tmp_path_factory.mktemp("clone") / "copy"
    repository.git("clone", "-q", "--filter=tree:0", repository.root.as_uri(), str(clone))

    commits = WikiCommits(clone / "wiki")
    assert commits.branches == () and lost_state_files(commits) == {}
    # As soon as it has the folders, the merge is there again.
    subprocess.run(["git", "log", "--all", "--patch", "--", ":/wiki"], cwd=clone, check=True, capture_output=True)
    assert left in [branch.commit for branch in WikiCommits(clone / "wiki").branches]


@pytest.mark.parametrize("later", ["amended", "on another branch", "merged"])
def test_a_picked_commit_is_known_whatever_follows(longer_branches, later):
    repository, base, commits, right = longer_branches
    if later == "on another branch":  # Somebody has picked the same commit before.
        repository.git("checkout", "-q", "-b", "release", base)
        repository.commit("release", 2010, entities__Release=_page("Release"))
        repository.attempt("cherry-pick", commits[0])
        repository.git("checkout", "--ours", "--", "wiki")
        repository.git("add", "-A")
        repository.git("-c", "core.editor=true", "cherry-pick", "--continue")
        repository.git("checkout", "-q", "right")
    if later == "merged":
        repository.git("checkout", "-q", "-b", "topic")
    repository.attempt("cherry-pick", commits[0])
    repository.git("checkout", "--ours", "--", "wiki")
    repository.git("add", "-A")
    repository.git("-c", "core.editor=true", "cherry-pick", "--continue")
    if later == "amended":
        repository.git("commit", "--amend", "-q", "-m", "Another message")
    if later == "merged":
        repository.git("checkout", "-q", "right")
        right = repository.commit(guides__later="Later.\n")
        repository.git("merge", "-q", "--no-ff", "--no-edit", "topic")

    assert [(branch.commit, *branch.earlier) for branch in repository.commits.branches] == [(right,), (commits[0], base)]


@pytest.mark.parametrize("change", ["amended", "rebased", "copied without the wiki", "wiki taken out"])
def test_the_last_form_of_a_commit_before_somebody_picks_it_counts(branches, change):
    """The first one is still in the repository, although nobody can see it any more."""
    repository, base, _, right = branches
    repository.git("checkout", "-q", "-B", "left", base)
    repository.write_source("left")
    wanted = repository.commit("left", 2001, entities__Left=_page("Left", "A draft."))
    if change == "copied without the wiki":
        repository.git("checkout", "-q", "-b", "release", base)
        repository.commit("release")
        repository.pick(wanted, year=2002)
    elif change == "wiki taken out":
        repository.git("rm", "-rqf", "wiki")
        repository.git("checkout", base, "--", "wiki")
        wanted = repository.amend(2002)
    else:
        if change == "rebased":
            repository.git("checkout", "-q", "main")
            repository.write_source("later")
            repository.commit()
            repository.git("rebase", "-q", "main", "left")
        repository.write("left, second", entities__Left=_page("Left", "Better words."))
        wanted = repository.amend(2002)
    repository.git("checkout", "-q", "right")
    repository.pick(wanted)

    found = [(branch.commit, *branch.earlier) for branch in repository.commits.branches]
    assert found == ([(right,), (wanted, repository.git("rev-parse", f"{wanted}^"))] if change != "wiki taken out" else [])


def test_the_first_of_two_picks_is_not_the_original_of_the_second_one(branches):
    """Two release branches have the same state, and somebody takes the wiki of the picked commit on both."""
    repository, base, *_ = branches
    repository.git("checkout", "-q", "left")
    repository.write_source("fix")
    fix = repository.commit("the fix", 2001, entities__Fix=_page("Fix"))
    for number, release in enumerate(("first", "second"), 2002):
        repository.git("checkout", "-q", "-b", release, base)
        tip = repository.commit(entities__A=_page("A", f"By hand on the {release} branch."))
        repository.pick(fix, wiki=fix, year=number)

    assert _branches(repository) == [(tip,), (fix, repository.git("rev-parse", f"{fix}^"))]


@pytest.mark.parametrize("named", [False, True], ids=["by its state", "by its message"])
def test_another_copy_of_a_picked_commit_does_not_take_its_place(branches, named):
    """Two release branches start from the same commit. The first one has combined the fix with its wiki already."""
    repository, base, *_ = branches
    repository.git("checkout", "-q", "left")
    repository.write_source("fix")
    fix = repository.commit("the fix", 2001, entities__Fix=_page("Fix"))
    repository.git("checkout", "-q", "-b", "first", base)
    if named:
        repository.commit("a state of the first release")
    repository.pick(fix, year=2002)
    repository.write("the fix in the first release")
    repository.amend(2002)
    repository.git("checkout", "-q", "-b", "second", base)
    release = repository.commit("a state of the second release" if named else None)
    repository.pick(fix)
    if named:
        assert _branches(repository) != [(release,), (fix, repository.git("rev-parse", f"{fix}^"))]
        repository.git("commit", "-q", "--amend", "-m", f"change\n\n(cherry picked from commit {fix})")

    assert _branches(repository) == [(release,), (fix, repository.git("rev-parse", f"{fix}^"))]


@pytest.mark.parametrize("place", ["amended", "the same parent"])
def test_a_commit_with_its_own_state_is_no_copy_of_one_on_another_branch(branches, place):
    """Somebody has picked it with its whole wiki to another branch before."""
    repository, base, *_ = branches
    repository.git("checkout", "-q", "-B", "left", base)
    repository.write_source("left")
    first = repository.commit("left", 2001, entities__Left=_page("Left"))
    repository.git("checkout", "-q", "right")
    repository.pick(first, wiki=first, year=2002)
    if place == "amended":
        repository.git("checkout", "-q", "left")
        repository.write_source("more")
        repository.amend(2003)
    else:
        repository.git("checkout", "-q", "-b", "other", base)
        repository.pick(first, wiki=first, year=2003)

    assert repository.commits.branches == ()


@pytest.mark.parametrize("how", ["picked", "squashed", "squashed with texts by hand"])
@pytest.mark.parametrize("left", ["nothing", "source", "texts", "texts by hand"])
def test_a_rebase_brings_nothing_that_the_new_base_has_already(branches, how, left):
    """A pull request has come in, and somebody has improved its texts there. Then the old branch follows, without the commits that are there already."""
    repository, base, *_ = branches
    repository.git("checkout", "-q", "-b", "feature", base)
    first = repository.commit("feature", 2001, entities__New=_page("New", "First words."), guides__draft="A draft.\n")
    if how == "squashed with texts by hand":
        first = repository.commit(None, 2002, entities__A=_page("A", "By hand."))
    repository.git("checkout", "-q", "main")
    repository.write_source("other")
    repository.commit(None, 2001)
    if how == "picked":
        repository.git("cherry-pick", first)
    else:
        repository.git("merge", "-q", "--squash", "feature")
        repository.commit()
    repository.commit("main, second", 2003, entities__New=_page("New", "Better words."), entities__A=_page("A"), guides__draft=None)
    repository.write_source("last")
    main = repository.commit(None, 2003)
    repository.git("checkout", "-q", "feature")
    if left != "nothing":
        repository.write_source("second")
        repository.commit("feature, second" if left == "texts" else None, 2004, **({"entities__Second": _page("Second")} if left.startswith("texts") else {}))
    tip = repository.git("rev-parse", "HEAD")
    # Git does not recognise two commits in a squashed one.
    repository.attempt("rebase", *(["--onto", "main", first] if how == "squashed with texts by hand" else ["main"]))
    repository.go_on("rebase")

    assert _branches(repository) == ([(main,), (tip, first)] if left.startswith("texts") else [])


@pytest.mark.parametrize("known", ["picked by the branch", "picked by the base", "squashed on top of a text"])
def test_a_rebase_starts_from_the_last_commit_that_the_new_base_has_completely(branches, known):
    """A picked commit brings its state, but nothing that its branch has written before. A squashed branch brings everything."""
    repository, base, *_ = branches
    repository.git("checkout", "-q", "-b", "feature", base)
    if known != "squashed on top of a text":
        repository.commit(None, 2001, entities__A=_page("A", "By hand."))
    if known == "picked by the branch":
        repository.git("checkout", "-q", "main")
        fix = repository.commit("main", 2002, entities__Fix=_page("Fix"))
        repository.git("checkout", "-q", "feature")
        repository.git("cherry-pick", fix)
    else:
        first = repository.commit("feature", 2002, entities__New=_page("New"), guides__draft="A draft.\n")
        repository.git("checkout", "-q", "main")
        if known == "picked by the base":
            repository.git("cherry-pick", first)
        else:
            repository.commit(None, 2001, entities__B=_page("B", "By hand."))
            repository.git("merge", "-q", "--squash", "feature")
            repository.commit(guides__draft=None)
    repository.git("checkout", "-q", "main")
    main = repository.commit("main, second", 2004, entities__A=_page("A", "On main."))
    repository.git("checkout", "-q", "feature")
    tip = repository.commit("feature, second", 2005, entities__Second=_page("Second"))
    repository.attempt("rebase", "main")
    repository.go_on("rebase")

    assert _branches(repository) == [(main,), (tip, first if known == "squashed on top of a text" else base)]


def test_a_revert_of_one_commit_does_not_take_back_a_whole_rebase(branches):
    repository, _, left, right = branches
    repository.write_source("second")
    tip = repository.commit("right, second", 2002, entities__Second=_page("Second"))
    repository.attempt("rebase", "left")
    repository.go_on("rebase")
    repository.git("revert", "--no-edit", "HEAD")

    assert [branch.commit for branch in repository.commits.branches] == [left, tip]


@pytest.mark.parametrize("wiki", ["HEAD", "left"])
def test_a_program_can_pick_a_commit_within_one_second(branches, wiki):
    repository, _, left, right = branches
    repository.git("checkout", "-q", "left")
    repository.write_source("left")
    second = repository.commit("left, second", 2001, entities__Second=_page("Second"))
    repository.git("checkout", "-q", "right")
    repository.pick(second, wiki, year=2001)

    assert _merges(repository) == [(right, second, left)]


def test_a_commit_that_removes_a_page_is_no_copy_of_one_that_adds_it(branches):
    """Both have the same time and change the same file."""
    repository, base, *_ = branches
    repository.git("checkout", "-q", "-B", "left", base)
    repository.commit("left", 2001, entities__New=_page("New"))
    repository.git("checkout", "-q", "right")
    repository.commit(None, 2000, entities__New=_page("New"))
    repository.commit(None, 2001, entities__New=None)

    assert repository.commits.branches == ()


def test_two_commits_within_one_second_are_no_copies_of_each_other(branches):
    """The second one has the state of the first one, but it comes after it."""
    repository, *_ = branches
    repository.merge("left")
    repository.commit("after the merge", 2001)
    repository.write_source("later")
    repository.commit(None, 2001)

    assert repository.commits.branches == ()


@pytest.mark.parametrize("commits", [1, 2])
@pytest.mark.parametrize("wiki", ["left", "right"])
@pytest.mark.parametrize("number", range(3))
def test_a_program_can_commit_rebase_and_amend_within_one_second(repository, commits, wiki, number):
    """All three commits look like copies of each other then. The log of Git tells which one somebody has written."""
    def change(*lines: int) -> None:
        text = "".join(f"line{line} = {line in lines}\n" for line in range(30))
        (repository.root / "source.py").write_text(text, encoding="utf-8", newline="\n")

    later = {"GIT_COMMITTER_DATE": "2031-01-01T00:00:00Z"}
    change()
    base = repository.commit("base", year=2030, entities__A=_page("A"))
    repository.git("checkout", "-q", "-b", "left")
    change(0)
    left = repository.commit("left", year=2030, entities__Left=_page("Left"))
    repository.git("checkout", "-q", "-b", "right", base)
    for n in range(commits):
        change(*range(10, 11 + n))
        right = repository.commit(f"right {n}", year=2030 + n if commits > 1 else 2031, entities__Right=_page("Right", f"Text {number}, {n}."))

    command = ["rebase", "left"]
    for _ in range(commits + 1):
        with contextlib.suppress(subprocess.CalledProcessError):
            repository.git(*command, **later)
        if (repository.root / ".git/rebase-merge").exists():
            repository.git("rm", "-rqf", "wiki")
            repository.git("checkout", "left" if wiki == "left" else "ORIG_HEAD", "--", "wiki")
            repository.git("add", "-A")
            command = ["-c", "core.editor=true", "rebase", "--continue"]
    (repository.root / "later.txt").write_text("Later.\n", encoding="utf-8")
    repository.git("add", "-A")
    repository.git("commit", "-q", "--amend", "--no-edit", **later)
    if wiki == "right":
        repository.git("checkout", "left", "--", f"wiki/{MANIFEST}")
        repository.git("commit", "-q", "-m", "index", **later)

    assert _merges(repository) == [(left, right, base)]


def test_a_commit_of_somebody_else_at_the_same_time_is_no_copy(branches):
    """Two agents with one name can work next to each other. One of them then changes the message of a commit."""
    repository, _, left, right = branches
    repository.git("checkout", "-q", "left")
    repository.git("commit", "--amend", "-q", "-m", "left", "--date", "2001-01-01T00:00:00Z")
    repository.git("checkout", "-q", "right")
    repository.git("commit", "--amend", "-q", "-m", "right", "--date", "2001-01-01T00:00:00Z")

    assert repository.commits.branches == ()


@pytest.mark.parametrize("fails", ["timeout", "killed", "failed"])
def test_a_call_of_git_that_does_not_finish_stops_everything(branches, monkeypatch, fails):
    """Otherwise, a sync could take an unfinished merge for a finished one, and texts would get lost."""
    repository, _, _, _ = branches
    repository.attempt("merge", "--no-edit", "left")
    real, calls = wiki_commits._git, []

    def git(root, arguments, **options):
        calls.append(arguments)
        if len(calls) == number:
            if fails == "timeout":
                raise KnowledgeStorageError("git", "timed out")
            return -9 if fails == "killed" else 128, b""
        return real(root, arguments, **options)

    monkeypatch.setattr(wiki_commits, "_git", git)
    for number in range(1 if fails != "failed" else 2, 200):  # The first call fails without a repository.
        calls.clear()
        commits = repository.commits
        try:
            layout = lay_out(commits, repository.root)
        except KnowledgeStorageError as error:
            assert "Run this command again" in str(error)
            continue
        assert len(commits.branches) == 2 and layout.origins == {}
        if len(calls) < number:
            break
    assert number > 20


@pytest.mark.parametrize("command", [["merge", "--no-edit", "left"], ["rebase", "left"], ["cherry-pick", "left"]], ids=["merge", "rebase", "pick"])
def test_a_merge_that_somebody_has_reverted_brings_nothing(branches, command):
    """Nothing of the other branch is left, neither in the source nor in the wiki."""
    repository, base, left, right = branches
    for year, branch in enumerate(("left", "right"), 2001):
        repository.git("checkout", "-q", branch)
        (repository.root / f"{branch}.py").write_text(f"{branch} = 1\n", encoding="utf-8")
        repository.commit(f"{branch}, second", year)
    repository.attempt(*command)
    repository.git("checkout", "--ours", "--", "wiki")
    repository.git("add", "-A")
    while command[0] != "merge" and any((repository.root / ".git" / name).exists() for name in ("rebase-merge", "CHERRY_PICK_HEAD")):
        repository.git("checkout", "--ours", "--", "wiki") if "U" in repository.git("status", "--porcelain")[:2] else None
        repository.git("add", "-A")
        repository.attempt("-c", "core.editor=true", command[0], "--continue")
    if command[0] == "merge":
        repository.commit()
    assert repository.commits.branches != ()

    other = "right" if command[0] == "rebase" else "left"
    (repository.root / f"{other}.py").unlink()
    repository.commit()
    if command[0] != "cherry-pick":  # The picked commit has only changed the source.
        assert repository.commits.branches != ()  # The branch can still have texts about something else.
        repository.commit(**{f"entities__{other.title()}": None})
    assert repository.commits.branches == ()


@pytest.mark.parametrize("committed", [False, True], ids=["open", "committed"])
def test_a_revert_of_a_merge_counts_even_if_somebody_keeps_the_wiki(branches, committed):
    repository, base, left, right = branches
    repository.git("checkout", "-q", "left")
    (repository.root / "left.py").write_text("left = 1\n", encoding="utf-8")
    repository.commit()
    repository.git("checkout", "-q", "right")
    merged = repository.merge("left")
    assert repository.commits.branches != ()

    repository.git("revert", "--no-commit", "--mainline=1", merged)
    repository.git("checkout", merged, "--", "wiki")
    if committed:
        repository.git("-c", "core.editor=true", "revert", "--continue")
    assert (repository.wiki / "entities/Left.md").exists() and not (repository.root / "left.py").exists()
    assert repository.commits.branches == ()


@pytest.mark.parametrize("into", ["right", "left"])
def test_a_picked_commit_brings_nothing_together_with_its_own_branch(longer_branches, into):
    """The branch can have changed or removed its texts since then."""
    repository, base, commits, right = longer_branches
    repository.pick(commits[0])
    if into == "left":
        repository.git("checkout", "-q", "left")
    repository.attempt("merge", "--no-edit", "left" if into == "right" else "right")

    assert _branches(repository) == ([(right,), (commits[-1], base)] if into == "right" else [(commits[-1],), (right, base)])


@pytest.mark.parametrize("sides", [("ours", "ours"), ("theirs", "theirs")], ids="-".join)
def test_a_branch_has_everything_of_the_one_that_it_has_started_from(branches, sides):
    """After both merges, the index of the last branch fits all but the current one."""
    repository, base, left, right = branches
    repository.git("checkout", "-q", "-b", "third", "left")
    third = repository.commit("third", entities__Third=_page("Third"))
    repository.git("checkout", "-q", "right")
    for other, side in zip(("left", "third"), sides):
        repository.attempt("merge", "--no-edit", other)
        repository.attempt("checkout", f"--{side}", "--", "wiki")
        repository.commit()

    assert [(branch.commit, *branch.earlier) for branch in repository.commits.branches] == [(right,), (third, base)]


def test_a_picked_and_a_reverted_commit_only_bring_their_own_change(branches):
    repository, _, left, right = branches
    repository.git("checkout", "-q", "left")
    second = repository.commit("left, second", entities__Second=_page("Second"))
    repository.git("checkout", "-q", "right")

    repository.attempt("cherry-pick", second)
    assert _merges(repository) == [(right, second, left)]
    repository.git("cherry-pick", "--abort")
    last = repository.commit("right, second")
    repository.attempt("revert", "--no-edit", right)
    assert _merges(repository) == [(last, repository.git("rev-parse", f"{right}^"), right)]
    repository.git("revert", "--abort")
    assert _merges(repository) == []


@pytest.mark.parametrize("side", ["ours", "theirs"])
def test_a_picked_commit_is_known_by_its_author_and_time(branches, side):
    repository, _, left, right = branches
    repository.git("commit", "--amend", "-q", "--no-edit", "--date", "2001-01-01T00:00:00Z")
    right = repository.git("rev-parse", "HEAD")
    repository.git("checkout", "-q", "left")
    second = repository.commit("left, second", entities__Second=_page("Second"))
    repository.git("commit", "--amend", "-q", "--no-edit", "--date", "2002-02-02T00:00:00Z")
    second = repository.git("rev-parse", "HEAD")
    repository.git("checkout", "-q", "right")

    repository.attempt("cherry-pick", second)
    repository.git("checkout", f"--{side}", "--", "wiki")
    repository.git("add", "-A")
    repository.git("-c", "core.editor=true", "cherry-pick", "--continue")

    assert _merges(repository) == [(right, second, left)]


@pytest.fixture
def longer_branches(branches):
    """The left branch has three commits. The last one has no state of its own."""
    repository, base, _, right = branches
    repository.git("checkout", "-q", "-B", "left", base)
    commits = [repository.commit("left", 2001, entities__Left=_page("Left")), repository.commit("left, second", 2002, entities__Second=_page("Second")),
               repository.commit(None, 2003, entities__Second=_page("Second", "Words."))]
    repository.git("checkout", "-q", "right")
    return repository, base, commits, right


@pytest.mark.parametrize("sides", [("ours", "ours"), ("theirs", "ours"), ("ours", "theirs"), ("theirs", "theirs")], ids="-".join)
def test_commits_that_somebody_has_picked_together_are_one_merge(longer_branches, sides):
    """The index can come from each side of each step, also from a commit in the middle of the other branch."""
    repository, base, commits, right = longer_branches
    repository.attempt("cherry-pick", *commits)
    stops = 0
    for side in sides:
        if not (repository.root / ".git/CHERRY_PICK_HEAD").exists():
            break
        stops += 1
        merges = repository.commits.merges
        assert [(merge.ours, merge.theirs, *merge.earlier) for merge in merges] == [(right, commits[stops - 1], base)]
        assert len(merges[0].steps) == (stops if stops > 1 else 0)
        repository.git("checkout", f"--{side}", "--", "wiki")
        repository.git("add", "-A")
        repository.attempt("-c", "core.editor=true", "cherry-pick", "--continue")

    assert stops and _merges(repository) == [(right, commits[-1], base)]
    assert [step.theirs for step in repository.commits.merges[0].steps] == commits[::-1]
    repository.write("after the merge")
    assert _merges(repository) == []


@pytest.mark.parametrize("side", ["ours", "theirs"])
def test_a_rebase_is_unfinished_at_each_stop_and_afterwards(branches, side):
    repository, base, left, right = branches

    repository.attempt("rebase", "left")
    assert _merges(repository) == [(left, right, base)]
    repository.git("checkout", f"--{side}", "--", "wiki")
    repository.git("add", "-A")
    repository.git("-c", "core.editor=true", "rebase", "--continue")

    assert _merges(repository) == [(left, right, base)]
    repository.commit("after the rebase")
    assert _merges(repository) == []


def _rebase(repository, onto: str) -> str:
    """Rebase the current branch, and take the whole wiki from the other one at each stop."""
    command = ["rebase", onto]
    for _ in range(9):
        repository.attempt(*command)
        if not (repository.root / ".git/rebase-merge").exists():
            return repository.git("rev-parse", "HEAD")
        repository.git("rm", "-rqf", "wiki")
        repository.git("checkout", "HEAD", "--", "wiki")
        repository.git("add", "-A")
        command = ["-c", "core.editor=true", "rebase", "--continue" if repository.git("diff", "--cached", "--name-only", "HEAD") else "--skip"]
    raise AssertionError("The rebase does not end.")


def _change(repository, *lines: int) -> None:
    """Change some lines of a source file. Git asks if two branches have changed the same one."""
    (repository.root / "source.py").write_text("".join(f"line{line} = {line in lines}\n" for line in range(30)), encoding="utf-8", newline="\n")


def test_a_branch_that_only_moves_forward_brings_nothing(branches):
    """The log has a finished rebase then, although Git has copied no commit."""
    repository, base, left, _ = branches
    repository.write_source("right")
    right = repository.commit()
    repository.git("checkout", "-q", "-b", "new", base)
    repository.git("rebase", "left")
    assert repository.git("rev-parse", "HEAD") == left and _merges(repository) == []

    repository.git("checkout", "-q", "right")
    _rebase(repository, "left")

    assert _merges(repository) == [(left, right, base)]


@pytest.mark.parametrize("has_log", [True, False])
def test_a_branch_that_somebody_rebases_twice_keeps_its_texts(branches, has_log):
    """The commit in between has the wiki of the other branch. The log can be too short for both."""
    repository, _, left, right = branches
    repository.write_source("right")
    first = repository.commit("right, second", 2001, entities__Right=_page("Right", "More."))
    _rebase(repository, "left")
    repository.git("checkout", "-q", "left")
    repository.write_source("left")
    repository.commit()
    repository.git("checkout", "-q", "right")
    _rebase(repository, "left")
    if not has_log:
        (repository.root / ".git/logs/HEAD").unlink()

    assert [branch[0] for branch in _branches(repository)][1:] == [first]


def test_an_amended_commit_does_not_hide_the_ones_that_a_rebase_has_skipped(repository):
    _change(repository)
    base = repository.commit("base", entities__A=_page("A"))
    repository.git("checkout", "-q", "-b", "left")
    _change(repository, 1)
    left = repository.commit("left", entities__Left=_page("Left"))
    repository.git("checkout", "-q", "-b", "right", base)
    repository.commit("right", entities__Right=_page("Right"))
    _change(repository, 20)
    right = repository.commit()

    _rebase(repository, "left")
    (repository.root / "later.txt").write_text("Later.\n", encoding="utf-8")
    repository.amend(2031)

    assert _merges(repository) == [(left, right, base)]


def test_each_step_of_a_rebase_knows_its_original(repository):
    """A program has made all commits within one second, and some of them have the same title."""
    time = {name: "2031-01-01T00:00:00Z" for name in ("GIT_AUTHOR_DATE", "GIT_COMMITTER_DATE")}
    base = repository.commit("base", 2001, entities__A=_page("A"))
    repository.git("checkout", "-q", "-b", "left")
    repository.commit("left", 2002, entities__Left=_page("Left"))
    repository.git("checkout", "-q", "-b", "right", base)
    for number, title in enumerate(("sync", "edit", "edit", "later")):
        repository.write("right" if number == 0 else None, **{f"guides__g{number}": f"Guide {number}.\n"})
        repository.git("add", "-A")
        repository.git("commit", "-q", "-m", title, **time)
    _rebase(repository, "left")

    def changed(commit: str) -> str:
        return repository.git("diff-tree", "--no-commit-id", "--name-only", "-r", commit, "--", "wiki/guides")

    steps = repository.commits.merges[0].steps
    assert [changed(step.result) for step in steps] == [f"wiki/guides/g{number}.md" for number in (3, 2, 1)]
    assert [changed(step.theirs) for step in steps] == [changed(step.result) for step in steps]


def test_a_page_can_switch_between_two_versions(repository):
    """Each of the copied commits has one that the page has had before, and none of the branches has it like this."""
    page = _page("A")
    base = repository.commit("base", 2001, entities__A=page)
    repository.git("checkout", "-q", "-b", "left")
    repository.commit("left", 2002, entities__A=page.replace("Does 9.", "Does nine."))
    repository.git("checkout", "-q", "-b", "right", base)
    for number, text in enumerate(("One.", "Two.", "One.", "Two.")):
        repository.commit("right" if number == 0 else None, 2003 + number, entities__A=_page("A", text))

    repository.attempt("rebase", "left")
    repository.git("checkout", "--ours", "--", f"wiki/{MANIFEST}")
    repository.git("add", "-A")
    repository.git("-c", "core.editor=true", "rebase", "--continue")

    now = (repository.wiki / "entities/A.md").read_bytes()
    assert b"Two." in now and b"Does nine." in now
    assert repository.commits.is_made_by_git("entities/A.md", now) is True


def test_a_sync_on_a_rebased_branch_counts_after_the_next_rebase(branches):
    """It has only changed the wiki, and its copy has the same index."""
    repository, _, left, _ = branches
    repository.write_source("right")
    repository.commit()
    _rebase(repository, "left")
    repository.commit("both", 2002, entities__Right=_page("Right", "After the sync."))
    repository.write_source("more")
    synced = repository.commit(None, 2003)
    repository.git("checkout", "-q", "left")
    repository.write_source("left")
    later = repository.commit("left, second", 2004, entities__Left=_page("Left", "More."))
    repository.git("checkout", "-q", "right")
    repository.attempt("rebase", "left")
    repository.git("checkout", "--theirs", "--", "wiki")
    repository.git("add", "-A")
    repository.git("-c", "core.editor=true", "rebase", "--continue")

    assert _branches(repository) == [(later,), (synced, left)]


def test_a_sync_after_a_rebase_counts_when_another_branch_comes(branches):
    """The commits from before the rebase are still in the repository."""
    repository, base, left, right = branches
    repository.git("checkout", "-q", "-b", "third", base)
    third = repository.commit("third", entities__Third=_page("Third"))
    repository.git("checkout", "-q", "right")
    repository.git("commit", "--amend", "-q", "--no-edit", "--date", "2001-01-01T00:00:00Z")
    repository.attempt("rebase", "left")
    repository.git("checkout", "--ours", "--", "wiki")
    repository.write("after the rebase")
    repository.git("add", "-A")
    repository.git("-c", "core.editor=true", "rebase", "--continue")
    rebased = repository.git("rev-parse", "HEAD")
    assert repository.commits.branches == ()

    repository.attempt("merge", "--no-edit", "third")

    assert [(branch.commit, *branch.earlier) for branch in repository.commits.branches] == [(rebased,), (third, base)]


@pytest.mark.parametrize("command", [["rebase", "--abort"], ["reset", "-q", "--hard", "ORIG_HEAD"]], ids=["abort", "reset"])
def test_a_rebase_that_somebody_has_given_up_brings_nothing(branches, command):
    repository, _, _, right = branches
    repository.attempt("rebase", "left")
    if command[0] == "reset":
        repository.git("checkout", "--ours", "--", "wiki")
        repository.git("add", "-A")
        repository.git("-c", "core.editor=true", "rebase", "--continue")
        assert _merges(repository) != []
    repository.git(*command)

    assert repository.git("rev-parse", "HEAD") == right
    assert _merges(repository) == []


def test_another_rebase_does_not_hide_an_unfinished_one(branches):
    repository, base, left, right = branches
    repository.attempt("rebase", "left")
    repository.git("checkout", "--ours", "--", "wiki")
    repository.git("add", "-A")
    repository.git("-c", "core.editor=true", "rebase", "--continue")

    repository.git("-c", "core.editor=true", "-c", "sequence.editor=true", "rebase", "-q", "--interactive", "--force-rebase", "left")

    assert [(branch.commit, *branch.earlier) for branch in repository.commits.branches] == [(left,), (right, base)]


@pytest.mark.parametrize("committed", [False, True])
def test_a_squashed_branch_is_known_by_the_message_of_git(branches, committed):
    repository, base, left, right = branches
    repository.attempt("merge", "--squash", "left")
    repository.git("checkout", "--ours", "--", "wiki")
    repository.git("add", "-A")
    assert _merges(repository) == [(right, left, base)]
    if committed:
        repository.git("-c", "core.editor=true", "commit", "-q")
        assert _merges(repository) == [(right, left, base)]
        repository.commit(guides__later="Later.\n")
        assert _merges(repository) == [(right, left, base)]


def test_an_open_squash_is_known_if_nothing_of_the_branch_is_left(branches):
    """The branch has only changed the wiki, and somebody keeps the wiki of the current one."""
    repository, base, left, right = branches
    repository.attempt("merge", "--squash", "left")
    repository.git("rm", "-rqf", "--ignore-unmatch", "wiki")
    repository.git("checkout", "HEAD", "--", "wiki")

    assert repository.git("status", "--porcelain") == ""
    assert _merges(repository) == [(right, left, base)]
    repository.git("reset", "-q", "--hard")
    assert _merges(repository) == []


def test_a_squash_that_somebody_has_given_up_brings_nothing(branches):
    repository, _, _, _ = branches
    repository.attempt("merge", "--squash", "left")
    message = repository.root / ".git/SQUASH_MSG"
    text = message.read_bytes()
    repository.git("reset", "-q", "--hard")
    message.write_bytes(text)  # An older version of Git leaves it there.

    assert _merges(repository) == []


def test_changes_from_the_stash_count_once_somebody_has_taken_them_back(branches):
    repository, base, left, _ = branches
    repository.git("checkout", "-q", "main")
    repository.commit("unrelated")
    repository.write("left, not committed", entities__A=_page("A", "Words."))
    repository.git("stash")
    repository.git("reset", "-q", "--hard", base)
    repository.write("not committed", entities__B=_page("B", "Words."), entities__New=_page("New"))
    repository.git("stash", "--include-untracked")
    kept = repository.git("rev-parse", "refs/stash")
    repository.git("merge", "-q", "--ff-only", "left")
    assert _merges(repository) == []

    # Another entry can lie on top of it.
    repository.write("on top", entities__B=_page("B", "More words."))
    repository.git("stash")
    repository.attempt("stash", "pop", "stash@{1}")
    assert _merges(repository) == [(left, kept, base)]
    repository.git("checkout", "HEAD", "--", "wiki")
    repository.git("add", "-A")
    assert _merges(repository) == [(left, kept, base)]
    repository.write("after the merge")
    assert _merges(repository) == []
    repository.commit()

    # Another merge has nothing to do with what is still in the stash.
    repository.git("checkout", "-q", "right")
    assert _merges(repository) == []


def test_new_files_from_the_stash_belong_to_it_until_a_commit_has_them(branches):
    """Git keeps them in a commit of their own, and after a conflict it also keeps the stash."""
    repository, base, left, _ = branches
    repository.git("checkout", "-q", "main")
    repository.write("not committed", entities__New=_page("New"))
    repository.write_source("new")
    repository.git("stash", "--include-untracked")
    kept = repository.git("rev-parse", "refs/stash")
    repository.git("merge", "-q", "--ff-only", "left")
    repository.attempt("stash", "pop")
    repository.git("checkout", "HEAD", "--", "wiki")

    commits = repository.commits
    assert [(merge.ours, merge.theirs) for merge in commits.merges] == [(left, kept)]
    assert "entities/New.md" in commits.files(kept) and commits.read(kept, "entities/New.md") == _page("New").encode()

    repository.commit("after the merge")
    assert repository.git("rev-parse", "refs/stash") == kept
    repository.commit(entities__A=_page("A", "Words."))
    assert repository.commits.branches == ()


def _stored(text: str, folder: str = "") -> tuple[str, str]:
    """Return a stored object with its name, which can belong into a certain ``folder``."""
    for number in count():
        data = f"{text}{number}\n"
        name = hashlib.sha256(data.encode()).hexdigest()
        if name.startswith(folder):
            return f".llm-wiki-manifest/objects/{name[:2]}/{name}.json", data
    raise AssertionError


def test_objects_that_git_has_mixed_or_moved_need_no_decision(repository):
    """Both branches have cleaned up. Then Git takes new objects for new names of the old one, and their folders as well."""
    rows = "".join(f"A row with number {number}.\n" for number in range(40))
    stored = ".llm-wiki-manifest/objects/*/*.json"

    def replace(state: str, *objects: tuple[str, str]) -> str:
        for path in repository.wiki.glob(stored):
            path.unlink()
        for name, data in objects:
            (repository.wiki / name).parent.mkdir(parents=True, exist_ok=True)
            (repository.wiki / name).write_text(data, encoding="utf-8", newline="\n")
        return repository.commit(state)

    old, mine, other = (_stored(f"{name}.\n{rows}") for name in ("Old", "Mine", "Other"))
    base = replace("base", old)
    repository.git("checkout", "-q", "-b", "left")
    replace("left", other)
    repository.git("checkout", "-q", "-b", "right", base)
    replace("right", mine, _stored("Something else.\n" * 9, old[0].split("/")[-2]))
    repository.attempt("merge", "--no-edit", "left")
    repository.git("checkout", "HEAD", "--", "wiki")
    moved = [path for path in repository.wiki.glob(stored) if path.parent.name != path.name[:2]]
    assert "<<<<<<<" in (repository.wiki / other[0]).read_text(encoding="utf-8") and len(moved) == 1

    commits = repository.commits
    assert commits.open_conflicts() == ([], [])
    lost = lost_state_files(commits)
    assert lost == {other[0]: other[1].encode(), moved[0].relative_to(repository.wiki).as_posix(): None}
    commits.write(lost)
    assert not moved[0].exists() and (repository.wiki / other[0]).read_text(encoding="utf-8") == other[1]
    commits.undo()
    assert moved[0].exists() and "<<<<<<<" in (repository.wiki / other[0]).read_text(encoding="utf-8")


@pytest.mark.parametrize("reference", ["empty branch", "missing commit", "stash"])
def test_a_broken_reference_hides_no_commit(branches, reference):
    """After a crash, Git refuses to look at all branches together. Everything else still works."""
    repository, base, left, right = branches
    repository.git("checkout", "-q", "left")
    repository.write_source("left")
    second = repository.commit("left, second", 2001, entities__Second=_page("Second"))
    repository.git("checkout", "-q", "right")
    repository.pick(second)
    path = repository.root / ".git/refs" / ("stash" if reference == "stash" else "heads/broken")
    path.write_text("" if reference == "empty branch" else f"{'1' * 40}\n", encoding="utf-8")
    with pytest.raises(subprocess.CalledProcessError):
        repository.git("log", "--all")

    assert _merges(repository) == [(right, second, left)]


def test_a_missing_commit_on_another_branch_stops_nothing(branches):
    repository, base, left, right = branches
    repository.git("checkout", "-q", "-b", "other")
    gone = repository.commit()
    repository.commit()
    repository.git("checkout", "-q", "right")
    repository.merge("left")
    (repository.root / ".git/objects" / gone[:2] / gone[2:]).unlink()

    commits = repository.commits
    assert [branch.commit for branch in commits.branches] == [right, left] and commits.has_missing_commits
    assert not WikiCommits(repository.wiki).has_missing_commits


def test_a_commit_without_a_time_is_read_like_any_other(branches):
    """Old tools have written such commits, and Git shows them without a complaint."""
    repository, _, left, right = branches
    raw = repository.root / ".git/raw"
    raw.write_text(f"tree {repository.git('rev-parse', 'HEAD^{tree}')}\nparent {right}\nauthor Somebody <old@example.invalid>\n"
                   "committer Somebody <old@example.invalid> 1100000000 +0000\n\nAn old commit\n", encoding="utf-8", newline="\n")
    repository.git("reset", "-q", "--hard", repository.git("hash-object", "-t", "commit", "-w", "--literally", str(raw)))
    repository.merge("left")

    assert [branch.commit for branch in repository.commits.branches][1:] == [left]


@pytest.mark.parametrize("setting", ["diff.relative=true", "grep.patternType=fixed", "GIT_LITERAL_PATHSPECS=1"])
def test_settings_of_git_make_no_difference(branches, monkeypatch, setting):
    repository, _, left, right = branches
    name, _, value = setting.partition("=")
    repository.attempt("merge", "--squash", "left")
    repository.git("checkout", "HEAD", "--", "wiki")
    repository.git("commit", "-q", "--no-edit")
    repository.commit(entities__A=_page("A", "An edit."))
    if name.startswith("GIT_"):
        monkeypatch.setenv(name, value)
    else:
        repository.git("config", name, value)

    commits = repository.commits
    assert [branch.commit for branch in commits.branches] == [right, left]
    assert commits.is_changed_later("entities/A.md") and not commits.is_changed_later("entities/B.md")


def test_files_without_a_class_come_back_from_the_side_that_has_changed_them(branches):
    repository, _, left, right = branches
    repository.git("checkout", "-q", "left")
    repository.commit(guides__how="How.\n", log="## 2026-01-01\n\nLeft.\n")
    repository.git("checkout", "-q", "right")
    repository.commit(guides__why="Why.\n", log="## 2026-01-02\n\nRight.\n")
    repository.attempt("merge", "--no-edit", "left")
    repository.git("rm", "-rqf", "--ignore-unmatch", "wiki")
    repository.git("checkout", "right", "--", "wiki")

    layout = lay_out(repository.commits, repository.root)

    assert layout.contents["guides/how.md"] == b"How.\n" and "guides/why.md" not in layout.contents
    assert layout.contents["log.md"] == b"## 2026-01-01\n\nLeft.\n\n## 2026-01-02\n\nRight.\n"
    # No state has recorded these pages, so they belong to a person.
    assert layout.contents["entities/Left.md"] == _page("Left").encode() and layout.aside == set()


@pytest.mark.parametrize("command", ["merge", "cherry-pick"])
def test_the_wiki_of_an_earlier_part_of_a_branch_drops_nothing_of_the_rest(branches, command):
    """Somebody has merged a branch, and then the one that it has started from, with its whole wiki."""
    repository, base, left, right = branches
    repository.git("checkout", "-q", "left")
    repository.commit("left, second", guides__left="Left.\n")
    repository.git("checkout", "-q", "-b", "upper")
    repository.commit("upper", guides__upper="Upper.\n")
    repository.git("checkout", "-q", "left")
    repository.write_source("left")
    repository.commit("left, third", 2001, entities__A=_page("A", "Words."))
    repository.git("checkout", "-q", "right")
    repository.merge("upper")
    repository.attempt(command, "left")
    repository.git("rm", "-rqf", "--ignore-unmatch", "wiki")
    repository.git("checkout", "left", "--", "wiki")

    assert lay_out(repository.commits, repository.root).contents["guides/upper.md"] == b"Upper.\n"


@pytest.mark.parametrize("taken", [None, "guides/one", "entities/Left"])
def test_new_files_that_go_with_the_wiki_of_a_branch_come_back_or_are_named(branches, taken):
    """After taking a single file of the other branch, nothing shows whether the others have gone on purpose."""
    repository, _, left, right = branches
    repository.git("checkout", "-q", "left")
    (repository.wiki / "guides").mkdir()
    (repository.wiki / "guides/plan.png").write_bytes(b"\x89PNG")
    left = repository.commit(guides__one="One.\n", guides__two="Two.\n")
    repository.git("checkout", "-q", "right")
    repository.attempt("merge", "--no-edit", "left")
    repository.git("rm", "-rqf", "--ignore-unmatch", "wiki")
    repository.git("checkout", "HEAD", "--", "wiki")
    if taken is not None:
        repository.git("checkout", "left", "--", f"wiki/{taken}.md")

    layout = lay_out(repository.commits, repository.root)

    missing = {"guides/one.md", "guides/two.md", "guides/plan.png"} - {f"{taken}.md"}
    if taken is None:
        assert missing <= layout.contents.keys() and not layout.dropped
    else:
        assert missing <= {row.path for row in layout.dropped if row.commit == left}


def test_many_files_are_read_at_once(repository):
    texts = {"a": "", "b": "One line.\n", "c": "No end", "größe": "Ü\n\n", "blob 3": "<<<<<<< x\n"}
    commit = repository.commit("base", **{f"guides__{name}": text for name, text in texts.items()})
    commits = repository.commits
    commits.prepare((commit, f"guides/{name}.md") for name in (*texts, "missing"))
    commits.output = lambda *arguments, **_: pytest.fail(f"another call: {arguments}")

    assert {name: commits.read(commit, f"guides/{name}.md") for name in texts} == {name: text.encode("utf-8") for name, text in texts.items()}
    assert commits.read(commit, "guides/missing.md") is None


def test_other_line_ends_are_the_same_text():
    assert is_same_text(b"a\r\nb\r\n", b"a\nb\n") and is_same_text(None, None)
    assert not is_same_text(b"a\n", None) and not is_same_text(b"a\n", b"b\n")
    text = b"a\nb\n"
    identity = "422c2b7ab3b3c668038da977e4e93a5fc623169c"
    assert WikiCommits.is_stored_as(text, {identity}) and WikiCommits.is_stored_as(b"a\r\nb\r\n", {identity})
    assert not WikiCommits.is_stored_as(b"a\n", {identity})


def test_a_folder_without_a_repository_has_no_merge(tmp_path):
    (tmp_path / "wiki").mkdir()
    commits = WikiCommits(tmp_path / "wiki")

    assert (commits.sides, commits.merges, commits.operation, commits.other_states()) == ((), (), None, [])
    assert lay_out(commits, tmp_path).contents == {}
    assert commits.open_conflicts() == ([], [])

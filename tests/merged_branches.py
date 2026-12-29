"""A repository whose branches each have their own state of the wiki."""

from __future__ import annotations

from collections.abc import Iterator
import contextlib
import json
from pathlib import Path
import shutil
import subprocess
from typing import Any

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.cli import main
from llm_wiki_cli.services import team
from llm_wiki_engine.sync_manifest import SyncManifest

INDEX = (".llm-wiki-knowledge.json", ".llm-wiki-manifest.json", ".llm-wiki-surface.json")
# To resolve the conflicts of a merge. The commits decide about most things, so few tests need all ways.
WAYS = ("theirs", "helper")
MOST_WAYS = ("ours", "helper", "folder")
# These two take the whole wiki from the current branch. The last one leaves new files of the other one.
FOLDER_WAYS = ("folder", "checkout")
ALL_WAYS = ("ours", *WAYS, *FOLDER_WAYS)
PLACES = ("--src-dir", "src", "--wiki-dir", "wiki")
SHOP = 'class Shop:\n    """Shop text."""\n\n    def buy(self):\n        """Buy."""\n\n    def sell(self):\n        """Sell."""\n'


def class_source(name: str, text: str = "", body: str = "return 1") -> str:
    return f'class {name}:\n    """{text or name + " text."}"""\n\n    def go(self):\n        """Go {name}."""\n        {body}\n'


def job_source(name: str, *steps: int) -> str:
    imports = "".join(f"from s{step} import step{step}\n" for step in steps)
    calls = "".join(f"    a = step{step}(a)\n" for step in steps)
    return f'{imports}\n\ndef {name}(a):\n    """Run {name}."""\n{calls}    return a\n'


class Project:
    """A repository whose branches each have their own state of the wiki."""

    def __init__(self, root: Path, patch: pytest.MonkeyPatch):
        self.root, self.wiki, self.patch = root, root / "wiki", patch
        self.line_ends = "false"  # Whether Git converts them, as on Windows.
        root.mkdir()
        patch.chdir(root)
        self.git("init", "-q", "-b", "base")

    def git(self, *args: str) -> str:
        return subprocess.run([
            "git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
            "-c", "core.hooksPath=.git/hooks", "-c", f"core.autocrlf={self.line_ends}", "-c", "maintenance.auto=false", *args,
        ], cwd=self.root, check=True, capture_output=True, text=True, encoding="utf-8").stdout

    def write(self, files: dict[str, str | None]) -> None:
        for name, text in files.items():
            path = self.root / "src" / name
            if text is None:
                path.unlink()
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8", newline="\n")

    def commit(self) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "change")
        return self.git("rev-parse", "HEAD").strip()

    def start(self, files: dict[str, str | None], notes: dict[str, str] | None = None) -> None:
        self.write(files)
        api.bootstrap_wiki("src", "wiki", skip_flows=True)
        self.note(notes or {})
        api.sync_wiki("src", "wiki")
        self.commit()

    def branch(self, name: str, files: dict[str, str | None], notes: dict[str, str] | None = None, start: str = "base") -> None:
        self.git("checkout", "-q", "-B", name, start)
        self.write(files)
        api.sync_wiki("src", "wiki")
        if notes:
            self.note(notes)
            api.sync_wiki("src", "wiki")
        self.commit()

    def note(self, notes: dict[str, str]) -> None:
        for page, text in notes.items():
            path = self.wiki / page
            before, _, after = path.read_text(encoding="utf-8").partition("## Description\n\n")
            path.write_text(f"{before}## Description\n\n{text}\n\n## " + after.partition("\n## ")[2], encoding="utf-8", newline="\n")

    def put(self, page: str, text: str) -> None:
        """Write a page of a person."""
        path = self.wiki / page
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def edit(self, page: str, *changes: tuple[str, str], more: str = "") -> None:
        """Change texts on a page by hand, and add ``more`` at the end."""
        text = self.text(page)
        for old, new in changes:
            assert text.count(old) == 1, (page, old)
            text = text.replace(old, new)
        self.put(page, f"{text.rstrip()}\n\n{more}\n" if more else text)

    def finish(self) -> str:
        """Run a sync and commit everything."""
        api.sync_wiki("src", "wiki")
        return self.commit()

    def merge(self, *options: str, other: str = "left") -> set[str]:
        """Merge a branch without a commit, and return what is in conflict."""
        with contextlib.suppress(subprocess.CalledProcessError):
            self.git("merge", "--no-commit", "--no-ff", *options, other)
        return {row[3:] for row in self.git("status", "--porcelain").splitlines() if "U" in row[:2] or row[:2] in ("AA", "DD")}

    def ways(self, *names: str) -> Iterator[str]:
        """Yield each way to resolve the conflicts, each time with a fresh copy of the repository."""
        prepared = self.root
        for way in names or WAYS:
            print(f"The conflicts are resolved with: {way}")
            self.root = prepared.with_name(f"{prepared.name}-{way}")
            shutil.copytree(prepared, self.root, symlinks=True)
            self.wiki = self.root / "wiki"
            self.patch.chdir(self.root)
            yield way

    def resolve(self, way: str) -> dict:
        if way == "helper":
            return team.resolve_conflicts("wiki", "src", write=True)
        if way in FOLDER_WAYS:
            if way == "folder":
                shutil.rmtree(self.wiki)
            self.git("checkout", "HEAD", "--", "wiki")
            self.git("add", "-A")
            return {}
        for path in self.git("diff", "--name-only", "--diff-filter=U", "--", "wiki").splitlines():
            stages = {row.split()[2] for row in self.git("ls-files", "--unmerged", "--", path).splitlines()}
            if {"ours": "2", "theirs": "3"}[way] in stages:
                self.git("checkout", f"--{way}", "--", path)
            else:  # This side does not have the file.
                (self.root / path).unlink(missing_ok=True)
        self.git("add", "-A")
        return {}

    def rebase(self, onto: str, way: str = "ours") -> None:
        """Rebase the current branch, and resolve the conflicts at each stop. The other branch is ours then."""
        command = ["rebase", onto]
        for _ in range(9):
            with contextlib.suppress(subprocess.CalledProcessError):
                self.git("-c", "core.editor=true", *command)
            if not (self.root / ".git/rebase-merge").exists():
                return
            self.resolve(way)
            command = ["rebase", "--continue" if self.git("diff", "--cached", "--name-only", "HEAD") else "--skip"]
        raise AssertionError("The rebase does not end.")

    def sync(self, *, again_later: bool = False) -> None:
        """Another sync must have nothing left to do, and neither has a later one after the commit of the merge."""
        api.sync_wiki("src", "wiki", force=True)
        done = self.snapshot()
        api.sync_wiki("src", "wiki")
        assert done == self.snapshot()
        self.commit()
        if again_later:
            api.sync_wiki("src", "wiki")
            assert done == self.snapshot()

    def run(self, *args: str) -> None:
        """Run a command as in a shell, to see what it says."""
        self.patch.setattr("sys.argv", ["llm-wiki", *args])
        main()

    def snapshot(self) -> dict[Path, bytes]:
        return {path.relative_to(self.wiki): path.read_bytes() for path in self.wiki.rglob("*.md")} | {Path(INDEX[1]): self._facts()}

    def _facts(self) -> bytes:
        payload: dict[str, Any] = SyncManifest.load(self.wiki).to_payload()
        payload.pop("artifact_hashes")  # They cover a note about uncommitted files.
        payload["generation_inputs"].pop("knowledge_reuse", None)
        return json.dumps(payload, sort_keys=True).encode()

    def text(self, page: str) -> str:
        return (self.wiki / page).read_text(encoding="utf-8")

    def pages(self, kind: str = "entities") -> set[str]:
        return {path.stem for path in (self.wiki / kind).glob("*.md")}

    def place(self, words: str) -> str:
        """Return the only page with these words, and check that no other one has them."""
        found = [path.relative_to(self.wiki).as_posix() for path in self.wiki.rglob("*.md") if words in path.read_text(encoding="utf-8")]
        assert len(found) == 1, (words, found)
        return found[0]

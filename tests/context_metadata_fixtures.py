"""Generated repositories and independent classification facts for packet tests."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess
from typing import Any

from llm_wiki_cli import api


METADATA_BUDGET = 8_000
OVERSIZED_GROUP_BUDGET = 1_500
_FILTER_PREFIX = "application/components/area00/"
_NEIGHBOR = "application/components/area01/module_00001.py"
_NEIGHBOR_IMPORT = "from application.components.area01.module_00001 import Record00001\n\n"
REQUIRED_SYMBOL = "Record00000_" + "LongRequiredName" * 12


@dataclass(frozen=True)
class MetadataFixture:
    source_root: Path
    wiki_root: Path
    source_paths: tuple[str, ...]
    changed_paths: tuple[str, ...]

    def expected_priorities(self, *, filtered: bool = False) -> dict[str, str]:
        """Use the authored import and changed path as the tier oracle."""
        priorities = {
            path: "medium" if path == _NEIGHBOR else "low"
            for path in self.source_paths
            if not filtered or path.startswith(_FILTER_PREFIX)
        }
        for path in self.changed_paths:
            if path in priorities:
                priorities[path] = "high"
        return priorities

    def request(self, *, filtered: bool = False, **overrides: Any) -> dict[str, Any]:
        request = {
            "protocol": "llm-wiki-context/v3",
            "budget_tokens": METADATA_BUDGET,
            "budget_mode": "estimated",
            "format": "packet",
            "focus": ["changed", "neighbors"],
            "knowledge_mode": "auto",
            "changes": {"mode": "paths", "paths": list(self.changed_paths)},
        }
        if filtered:
            request["filters"] = {"module": _FILTER_PREFIX + "*"}
        return {**request, **overrides}


def build_metadata_fixture(
    root: Path,
    source_files: int,
    *,
    ready: bool = False,
    unicode: bool = False,
    oversized: bool = False,
    git_history: bool = False,
) -> MetadataFixture:
    """Create isolated source and wiki roots; opt into real wiki generation.

    Run API and CLI reads from ``root``. With Git history, the first module is
    the sole last-commit change, matching the explicit path request.
    """
    source_root = root / "src"
    source_root.mkdir(parents=True)
    wiki_root = root / "wiki"
    paths = []
    for index in range(source_files):
        directory = f"application/components/area{index % 20:02}"
        if unicode and index == 2:
            directory += "/雪"
        path = f"{directory}/module_{index:05}.py"
        paths.append(path)
        target = source_root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        symbol = f"Record{index:05}"
        if index == 0 and oversized:
            symbol = REQUIRED_SYMBOL
        imports = _NEIGHBOR_IMPORT if index == 0 and source_files > 1 else ""
        body = "    def read(self):\n        return 0\n" if index == 0 else "    pass\n"
        target.write_text(f"{imports}class {symbol}:\n{body}", encoding="utf-8")

    if git_history:
        _git(source_root, "init", "-q", "--template=")
        _commit(source_root, "Synthetic inventory")
    changed_paths = tuple(paths[:1])
    if changed_paths:
        target = source_root / changed_paths[0]
        content = target.read_text(encoding="utf-8")
        target.write_text(content.replace("return 0", "return 1"), encoding="utf-8")
        if git_history:
            _commit(source_root, "Change one source")
    if ready:
        api.bootstrap_wiki(
            str(source_root),
            str(wiki_root),
            skip_workflows=True,
            skip_flows=True,
            skip_dependencies=True,
            skip_data_flow=True,
        )
    return MetadataFixture(source_root, wiki_root, tuple(paths), changed_paths)


def _git(source_root: Path, *args: str) -> None:
    subprocess.run(
        [
            "git",
            "-c", "user.name=Fixture",
            "-c", "user.email=fixture@example.invalid",
            "-c", "commit.gpgsign=false",
            "-c", "core.hooksPath=.git/hooks",
            *args,
        ],
        cwd=source_root,
        check=True,
        stdout=subprocess.DEVNULL,
    )


def _commit(source_root: Path, message: str) -> None:
    _git(source_root, "add", "--all")
    _git(source_root, "commit", "-qm", message, "--allow-empty")

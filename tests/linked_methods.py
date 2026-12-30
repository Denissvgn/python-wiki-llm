"""A class whose methods are in other files, as Go and Rust allow."""

from __future__ import annotations

from collections.abc import Callable

import pytest

from llm_wiki_cli.services import bootstrap_runtime, sync_runtime
from llm_wiki_engine.markdown_sections import description_table_cells, section_body


def link_methods(monkeypatch: pytest.MonkeyPatch, owner: str, *files: str) -> None:
    """Let the functions of some files be the methods of a class in another one. Without this class, they stay functions."""

    def linked(extract: Callable) -> Callable:
        def extracted(*args, **kwargs):
            result = extract(*args, **kwargs)
            for cls in result.inventory.get(owner, {}).get("classes", ()):
                sources = [result.inventory[path] for path in files if path in result.inventory]
                cls["methods"] = [function for source in sources for function in source.get("functions", ())]
                for source in sources:
                    source["functions"] = []
            return result
        return extracted

    for runtime in (bootstrap_runtime, sync_runtime):
        monkeypatch.setattr(runtime, "get_inventory_result", linked(runtime.get_inventory_result))


def functions_source(**texts: str) -> str:
    """Return a file with these functions and their docstrings."""
    return "\n".join(f'def {name}():\n    """{text}"""\n' for name, text in texts.items()) or "X = 1\n"


def method_texts(page: str) -> dict[str, str]:
    """Return the descriptions in the table of methods on the page of a class."""
    return {cell.key: cell.description for cell in description_table_cells(section_body(page, "Methods") or "")}

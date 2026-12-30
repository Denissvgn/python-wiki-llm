"""Owning generated repairs retain source and authored data or fail before writes."""

from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

import pytest

from llm_wiki_cli.commands import bootstrap_cmd, sync_cmd
from llm_wiki_cli.services.bootstrap_runtime import _generate_entity_md, _generate_module_md
from llm_wiki_cli.services.described_pages import recorded_rows, rows_of_former_page
from llm_wiki_cli.services.drift_comparison import compare_page
from llm_wiki_cli.services.sync_generated_sections import repair_source_sections
from llm_wiki_cli.services.sync_transitions import PageTransitionError
from llm_wiki_engine.markdown_sections import description_table_cells, normalize_markdown, section_body
from llm_wiki_engine.sync_manifest import ManifestPageSource, SyncManifest, generated_semantics_for_file
from llm_wiki_engine.knowledge_loader import load_knowledge_state
from llm_wiki_engine.wiki_surface import PageKind
from llm_wiki_cli.services.lint_service import build_report

from tests.linked_methods import functions_source, link_methods, method_texts

SOURCE = """import math

class Item:
    count: int = 1
    def compute(self, value: int = 3) -> int:
        return self.count + value

def compute(value: int = 3) -> int:
    return value + 1
"""


def sync(**kwargs):
    return sync_cmd.run(
        NS(src_dir="src", wiki_dir="wiki", no_plugins=True, cache_dir="cache", **kwargs)
    )


@pytest.fixture(params=("v1", "packed-v4-deflate"))
def project(tmp_path, monkeypatch, request):
    monkeypatch.chdir(tmp_path)
    Path("src").mkdir()
    Path("src/app.py").write_text(SOURCE)
    Path("src/keeper.py").write_text("class Keeper:\n    pass\n")
    bootstrap_cmd.run(
        NS(
            src_dir="src",
            wiki_dir="wiki",
            depth="full",
            overwrite=False,
            source_adapter=True,
            knowledge_format=request.param,
        )
    )
    # Establish the native history/cache with actual authored prose.
    p = Path("wiki/modules/app.md")
    p.write_text(
        p.read_text().replace(
            "_Auto-generated from `app.py`._", "AUTHORED module description."
        )
        + "\n\n## Operator notes\n\nAUTHORED custom section.\n"
    )
    sync()
    return tmp_path


def snapshots():
    return {
        p: (p.read_bytes(), p.stat().st_mtime_ns)
        for p in Path("wiki").rglob("*")
        if p.is_file()
    }


@pytest.mark.parametrize(
    "path,heading,change",
    [
        ("modules/app.md", "Functions", "name"),
        ("modules/app.md", "Functions", "signature"),
        ("modules/app.md", "Classes", "name"),
        ("entities/Item.md", "Methods", "signature"),
        ("entities/Item.md", "Attributes", "type"),
        ("modules/app.md", "Functions", "missing"),
        ("entities/Item.md", "Methods", "missing"),
        ("modules/app.md", "Imports", "missing"),
    ],
)
def test_repairs_current_source_projection_and_preserves_other_content(
    project, path, heading, change
):
    page = Path("wiki") / path
    original = page.read_text()
    expected = section_body(original, heading)
    assert expected is not None
    if change == "name":
        damaged = (
            original.replace("| `compute` |", "| `invented` |")
            if heading == "Functions"
            else original.replace(
                "[Item](../entities/Item.md)", "[Invented](../entities/Item.md)"
            )
        )
    elif change == "signature":
        damaged = original.replace("value: int = 3", "value: str = 99")
    elif change == "type":
        damaged = original.replace("`int`", "`str`")
    else:
        from llm_wiki_engine.markdown_sections import parse_markdown_document

        section = next(
            s
            for s in parse_markdown_document(original, "llm-wiki://test").sections
            if s.level == 2 and s.title == heading
        )
        damaged = original[: section.start] + original[section.end :]
    assert damaged != original
    page.write_text(damaged)
    source = Path("src/app.py").read_bytes()
    old_hash = SyncManifest.load(Path("wiki")).sources["app.py"]["hash"]
    keeper = {
        p: (p.read_bytes(), p.stat().st_mtime_ns)
        for p in [Path("wiki/modules/keeper.md"), Path("wiki/entities/Keeper.md")]
    }
    sync()
    restored = section_body(page.read_text(), heading)
    assert restored is not None
    assert restored.strip() == expected.strip()
    if path.startswith("modules"):
        assert "AUTHORED module description." in page.read_text()
        assert "AUTHORED custom section." in page.read_text()
    assert Path("src/app.py").read_bytes() == source
    assert SyncManifest.load(Path("wiki")).sources["app.py"]["hash"] == old_hash
    assert all((p.read_bytes(), p.stat().st_mtime_ns) == v for p, v in keeper.items())
    assert build_report("wiki", "src", strict=True).passed
    stable = snapshots()
    sync()
    assert snapshots() == stable


def test_signature_repair_keeps_authored_table_cell_and_notes(project):
    page = Path("wiki/entities/Item.md")
    page.write_text(
        page.read_text()
        .replace("| — |\n", "| AUTHORED method rationale. |\n")
        .replace("value: int = 3", "value: str = 99")
        + "\n\n## Notes\n\nAUTHORED entity note.\n"
    )
    sync()
    assert "value: int = 3" in page.read_text()
    assert "AUTHORED method rationale." in page.read_text()
    assert "AUTHORED entity note." in page.read_text()


@pytest.mark.parametrize("case", ["orphan", "duplicate"])
def test_ambiguous_semantics_fail_before_any_wiki_write(project, case):
    page = Path("wiki/modules/app.md")
    text = page.read_text()
    line = next(row for row in text.splitlines() if row.startswith("| `compute` |"))
    authored = line.replace("— |", "AUTHORED cell. |")
    if case == "orphan":
        text = text.replace(line, authored.replace("`compute`", "`invented`"))
    else:
        text = text.replace(line, authored + "\n" + authored)
    page.write_text(text)
    before = snapshots()
    with pytest.raises(SystemExit) as error:
        sync()
    assert error.value.code == 2
    assert snapshots() == before


@pytest.mark.parametrize("text", ["AUTHORED text.", "- **compute**: AUTHORED.", "| Function | Purpose |\n|---|---|\n| `compute` | AUTHORED. |"])
def test_section_of_a_person_can_have_a_generated_title_anywhere(project, text):
    page = Path("wiki/modules/app.md")
    good = page.read_text()
    own = f"## Functions\n\n{text}\n\n"
    for before in ("## Imports", "## Functions", "## Operator notes"):
        edited = good.replace(before, own + before, 1)
        page.write_text(edited.replace("value: int = 3", "value: str = 99"))
        sync()
        assert page.read_text() == edited
    page.write_text(good)
    sync()


def test_dry_run_and_failed_finalization_keep_recovery_contract(project, monkeypatch):
    page = Path("wiki/modules/app.md")
    page.write_text(page.read_text().replace("`compute`", "`invented`"))
    before = snapshots()
    sync(dry_run=True)
    assert snapshots() == before
    marker = Path("wiki/.llm-wiki-manifest.json").read_bytes()
    finalize = sync_cmd.finalize_runtime_knowledge

    def interrupt_live_commit(*args, **kwargs):
        if kwargs["dry_run"]:
            assert snapshots() == before
            return finalize(*args, **kwargs)
        assert page.read_bytes() != before[page][0]
        raise RuntimeError("interrupted")

    with monkeypatch.context() as m:
        m.setattr(sync_cmd, "finalize_runtime_knowledge", interrupt_live_commit)
        with pytest.raises(RuntimeError, match="interrupted"):
            sync()
    assert Path("wiki/.llm-wiki-manifest.json").read_bytes() == marker
    from tests.test_sync_transition_execution import _assert_originals

    recovery, _ = _assert_originals(
        Path("wiki"), {p.relative_to("wiki").as_posix(): value for p, value in before.items()}
    )
    after = snapshots()
    with pytest.raises(SystemExit):
        sync()
    assert snapshots() == after
    # Resolve this fixture's retained recovery only after checking its exact
    # originals, mirroring the existing explicit recovery contract.
    page.write_bytes(before[page][0])
    import shutil

    shutil.rmtree(recovery)
    sync()
    assert "| `compute` |" in page.read_text()
    assert "AUTHORED module description." in page.read_text()
    assert load_knowledge_state("wiki").knowledge is not None
    assert build_report("wiki", "src", strict=True).passed


def test_repair_does_not_trust_previously_committed_drift(project):
    page = Path("wiki/modules/app.md")
    page.write_text(page.read_text().replace("| `compute` |", "| `invented` |"))
    # Reproduce the predecessor's valid but stale generated projection through
    # ordinary native publication, without editing machine artifacts.
    with patch.object(
        sync_cmd,
        "plan_generated_source_repairs",
        lambda root, plan, *a, **kw: (plan, {}),
    ):
        sync()
    assert "| `invented` |" in page.read_text()
    sync()
    assert "| `compute` |" in page.read_text()
    assert "AUTHORED custom section." in page.read_text()


def test_semantic_cell_only_edit_keeps_the_canonical_page_bytes(project):
    page = Path("wiki/modules/app.md")
    text = page.read_text().replace("| `compute` |", "| `compute` |")
    lines = text.splitlines()
    index = next(i for i, row in enumerate(lines) if row.startswith("| `compute` |"))
    lines[index] = lines[index].rsplit("—", 1)[0] + "AUTHORED cell. |"
    page.write_text("\n".join(lines))
    before = page.read_bytes(), page.stat().st_mtime_ns
    sync()
    assert (page.read_bytes(), page.stat().st_mtime_ns) == before


def test_post_plan_page_mutation_cannot_publish_a_repair(project, monkeypatch):
    page = Path("wiki/modules/app.md")
    page.write_text(page.read_text().replace("| `compute` |", "| `invented` |"))
    marker = Path("wiki/.llm-wiki-manifest.json").read_bytes()
    original = sync_cmd._apply_prepared_sync

    def raced(*args):
        page.write_text(page.read_text() + "\nConcurrent authored change.\n")
        return original(*args)

    monkeypatch.setattr(sync_cmd, "_apply_prepared_sync", raced)
    with pytest.raises((SystemExit, ValueError)):
        sync()
    assert Path("wiki/.llm-wiki-manifest.json").read_bytes() == marker
    assert "| `invented` |" in page.read_text()
    assert "Concurrent authored change." in page.read_text()


def test_unowned_and_excluded_page_is_not_repaired(project):
    page = Path("wiki/modules/unowned.md")
    text = "# Unowned\n\n## Functions\n\n| Function | Signature | Description |\n|---|---|---|\n| `invented` | `()` | AUTHORED |\n"
    page.write_text(text)
    target = Path("wiki/modules/app.md")
    target.write_text(target.read_text().replace("| `compute` |", "| `invented` |"))
    sync()
    assert page.read_text() == text
    assert "| `compute` |" in target.read_text()


def _shop(description):
    text = description.replace("\n", "\n    ")
    return f'''class Shop:
    """{text}"""

    size: int = 1

    def open(self):
        """Open."""
        return self.size


def run():
    """Run."""
    return Shop().open()


if __name__ == "__main__":
    run()
'''


_CODE = "Intro.\n\n```python\nx = 1\n# comment\ny = 2\n```"


def _shop_page(monkeypatch, tmp_path, description):
    monkeypatch.chdir(tmp_path)
    Path("src").mkdir()
    Path("src/app.py").write_text(_shop(description))
    bootstrap_cmd.run(NS(src_dir="src", wiki_dir="wiki", depth="full", overwrite=False, source_adapter=True))
    assert list(Path("wiki/flows").glob("*.md"))
    return Path("wiki/entities/Shop.md")


@pytest.mark.parametrize("by_hand", [False, True])
def test_docstring_with_a_comment_in_code_can_change(tmp_path, monkeypatch, by_hand):
    page = _shop_page(monkeypatch, tmp_path, _CODE)
    original = page.read_text()
    kept = _CODE.replace("Intro.", "By hand.")
    if by_hand:
        page.write_text(original.replace(_CODE, kept))
        sync()
    Path("src/app.py").write_text(_shop("New text."))
    # The first half of the code block used to stay, and the sync stopped.
    sync()
    header, description, generated = original.partition(_CODE)
    assert description and page.read_text() == header + (kept if by_hand else "New text.") + generated
    assert build_report("wiki", "src", strict=True).passed
    stable = snapshots()
    sync()
    assert snapshots() == stable


@pytest.mark.parametrize("copies", [0, 2])
@pytest.mark.parametrize("damaged", [
    "By hand.\n\n```python\nx = 1", "By hand.\n\n# comment\ny = 2\n```", "By hand.\n\n## comment\ny = 2\n```",
])
def test_page_with_an_open_code_block_gets_its_sections_back(tmp_path, monkeypatch, damaged, copies):
    page = _shop_page(monkeypatch, tmp_path, "New text.")
    original = page.read_text()
    generated = original[original.index("## Attributes"):original.index("## Relationships")].rstrip()
    page.write_text(original.replace("New text.", damaged).rstrip() + f"\n\n{generated}" * copies + "\n")
    sync()
    assert page.read_text() == original.replace("New text.", damaged + "\n```")
    stable = snapshots()
    sync()
    assert snapshots() == stable


def _module_page(docstring):
    functions = [{"name": "run", "args": [], "docstring": "Run."}]
    return normalize_markdown(_generate_module_md("app.py", {"module_docstring": docstring, "functions": functions}))


def test_repair_leaves_an_edited_text_below_a_docstring_heading_alone():
    docstring = "Intro.\n\n## Functions\n\nCall `run`."
    generated = _module_page(docstring)
    page = generated.replace("Call `run`.", "By hand.").replace("| Run. |", "| By hand. |")
    assert repair_source_sections(page, generated, PageKind.MODULES, "modules/app.md", docstring) == page
    # A section of somebody's own in front of it changes nothing.
    page = page.replace("## Functions", "## Mine\n\nText.\n\n## Functions", 1)
    assert repair_source_sections(page, generated, PageKind.MODULES, "modules/app.md", docstring) == page
    outdated = page.replace("`()`", "`(old)`")
    assert outdated != page
    assert repair_source_sections(outdated, generated, PageKind.MODULES, "modules/app.md", docstring) == page


def test_rows_with_one_name_belong_together_in_their_order():
    functions = [{"name": "size", "args": [], "docstring": text} for text in ("Get it.", "Set it.")]
    generated = normalize_markdown(_generate_module_md("app.py", {"functions": functions}))
    page = generated.replace("Set it.", "By hand.")
    # A formatter has aligned the table, or somebody has added a line above it.
    aligned = page.replace("|----------|-----------|------------|-------------|", "| -------- | --------- | ---------- | ----------- |")
    assert aligned != page
    for changed in (aligned, page.replace("## Functions", "## Functions\n\nTwo.")):
        assert repair_source_sections(changed, generated, PageKind.MODULES, "modules/app.md") == page
    fewer = page.replace("| `size` | `()` | — | Get it. |\n", "")
    with pytest.raises(PageTransitionError, match="ambiguous Description cell for 'size'"):
        repair_source_sections(fewer, generated, PageKind.MODULES, "modules/app.md")


_TITLES = {PageKind.MODULES: ("Imports", "Classes", "Functions"), PageKind.ENTITIES: ("Attributes", "Methods")}


@pytest.mark.parametrize("change", ["deleted", "other column", "column removed", "prose", "other title"])
@pytest.mark.parametrize("kind, title", [(kind, title) for kind in _TITLES for title in _TITLES[kind]])
def test_changed_section_is_repaired_in_its_place(kind, title, change):
    methods = [{"name": "run", "args": [], "docstring": "Run."}]
    item = {"name": "Item", "line": 5, "bases": [], "docstring": "Text.", "methods": methods, "attributes": [
        {"name": "size", "type": "int", "line": 6, "description": "Size."},
    ]}
    generated = normalize_markdown(_generate_entity_md(item, "app.py", {}, "app") if kind is PageKind.ENTITIES else (
        _generate_module_md("app.py", {
            "module_docstring": "Text.", "imports": [{"module": "os", "name": "path"}], "classes": [item], "functions": methods,
        }, {"Item": "Item"})
    ))
    start = generated.index(f"## {title}\n")
    section = generated[start:(generated + "\n## ").index("\n## ", start) + 1]
    rows = [line.strip("| ").split(" | ") if " | " in line else line.strip("|").split("|") for line in section.splitlines()[2:] if line]
    changed = {
        "deleted": "", "prose": f"## {title}\n\nWe wrote this.\n\n", "other title": section.replace(title, f"Our {title.lower()}"),
        "other column": section.replace(f"| {rows[0][1]} |", "| Mine |", 1),
        "column removed": f"## {title}\n\n" + "\n".join(f"| {' | '.join([*row[:1], *row[2:]])} |" for row in rows) + "\n\n",
    }[change]
    assert changed != section
    path = "entities/Item.md" if kind is PageKind.ENTITIES else "modules/app.md"
    page = generated.replace(section, changed)
    repaired = repair_source_sections(page, generated, kind, path, "Text.")
    assert repair_source_sections(repaired, generated, kind, path, "Text.") == repaired
    if change in ("deleted", "other column", "column removed"):
        assert repaired.rstrip() == generated.rstrip()
    result = compare_page(kind=kind, locator="llm-wiki://page", expected=generated, actual=repaired)
    assert not result.differences and not result.limitations


def test_unchanged_docstring_can_contain_a_generated_table():
    docstring = "Intro.\n\n## Functions\n\n| Function | Signature | Decorators | Description |\n|---|---|---|---|\n| `old` | `()` | — | Old. |"
    generated = _module_page(docstring)
    assert repair_source_sections(generated, generated, PageKind.MODULES, "modules/app.md", docstring) == generated
    outdated = generated.replace("| `run` | `()` |", "| `run` | `(old)` |")
    assert repair_source_sections(outdated, generated, PageKind.MODULES, "modules/app.md", docstring) == generated


def test_section_of_somebody_with_an_unused_title_stays():
    generated = _module_page("Intro.")
    for title in ("Module Signals", "Classes", "Mine"):
        page = f"{generated}\n## {title}\n\nWe wrote this.\n"
        assert repair_source_sections(page, generated, PageKind.MODULES, "modules/app.md") == page
    page = f"{generated}\n## Module Signals\n\n| Signal | Values |\n|---|---|\n| Exports | `run` |\n"
    assert repair_source_sections(page, generated, PageKind.MODULES, "modules/app.md").rstrip() == generated.rstrip()


def test_repair_restores_changed_lines_above_the_description():
    generated = _module_page("Intro.")
    mine = generated.replace("Intro.", "Mine.")
    note = "Ask team A.\n\n```sh\nmake\n```\n\n"
    noted = mine.replace("**Path:**", f"{note}**Path:**")
    assert repair_source_sections(noted, generated, PageKind.MODULES, "modules/app.md") == noted
    for page in (noted.replace("# app Module", "# Shop"), *(noted.replace("**Path:** `app.py`", changed) for changed in (
        "**Path:** `old.py`", "**Path:** `app.py` moved", "", "**Path:** `app.py`\n**Kind:** Class",
    ))):
        # Lines of somebody stay, but below the others, except front matter.
        for top in ("", "---\ntags: [shop]\n---\n\n"):
            repaired = repair_source_sections(top + page, generated, PageKind.MODULES, "modules/app.md")
            assert repaired == top + mine.replace("## Description", f"{note}## Description")
        assert repair_source_sections(page.replace(note, ""), generated, PageKind.MODULES, "modules/app.md") == mine


def test_definition_of_a_type_is_repaired_and_a_note_below_it_stays():
    generated = normalize_markdown(_generate_entity_md({
        "name": "Key", "line": 3, "kind": "type_alias", "target": "| A\n\n| B", "bases": [], "methods": [], "attributes": [],
    }, "app.ts", {}, "app"))
    noted = generated.replace("## Description", "Use Name instead.\n\n## Description")
    assert repair_source_sections(noted, generated, PageKind.ENTITIES, "entities/Key.md") == noted
    assert repair_source_sections(noted.replace("| B", "| C"), generated, PageKind.ENTITIES, "entities/Key.md") == noted


def test_repair_leaves_a_section_above_the_description_there():
    generated = _module_page("Intro.")
    head, description, table = generated.partition("## Description\n\nIntro.\n\n")
    page = f"{head}{table}\n{description.rstrip()}\n"
    assert repair_source_sections(page, generated, PageKind.MODULES, "modules/app.md") == page
    outdated = page.replace("`()`", "`(old)`")
    assert repair_source_sections(outdated, generated, PageKind.MODULES, "modules/app.md") == page


def test_open_code_block_between_generated_sections_hides_none_of_them():
    data = {"imports": [{"module": "os", "name": "path"}], "functions": [{"name": "run", "args": [], "docstring": "Run."}]}
    generated = normalize_markdown(_generate_module_md("app.py", data))
    page = generated.replace("## Functions", "## Mine\n\n```sh\n# build\nmake\n\n## Functions")
    healed = page.replace("make\n", "make\n```\n")
    assert page.count("## Functions") == 1 and healed != page
    for existing in (page, healed):
        assert repair_source_sections(existing, generated, PageKind.MODULES, "modules/app.md") == healed


def test_section_of_somebody_is_no_copy_of_a_generated_one():
    generated = normalize_markdown(_generate_module_md("app.py", {
        "module_docstring": "Intro.", "functions": [{"name": "run", "args": [], "docstring": "Run."}],
        "classes": [{"name": "Item", "line": 3, "bases": [], "methods": [], "attributes": []}],
    }, {"Item": "Item"}))
    table = generated[generated.index("## Functions"):].rstrip()
    page = generated.replace("Intro.", "```sh\nmake").replace("## Functions", "## Functions\n\nMine.\n\n## Functions")
    healed = page.replace("make", "make\n```")
    assert repair_source_sections(f"{page}\n{table}\n", generated, PageKind.MODULES, "modules/app.md") == healed


def test_formatted_note_is_restored_in_its_place():
    generated = normalize_markdown(_generate_entity_md({"name": "Item", "line": 3, "bases": [], "methods": [], "attributes": []}, "app.py", {}, "app"))
    page = generated.replace("*No annotated attributes found.*", "_No annotated attributes found._")
    assert page != generated and repair_source_sections(page, generated, PageKind.ENTITIES, "entities/Item.md") == generated


def test_repeated_table_with_an_edited_cell_is_never_removed():
    generated = _module_page("Intro.")
    table = generated[generated.index("## Functions"):].rstrip()
    page = generated.replace("Intro.", "```sh\nmake")
    healed = generated.replace("Intro.", "```sh\nmake\n```")
    assert repair_source_sections(f"{page}\n{table}\n", generated, PageKind.MODULES, "modules/app.md") == healed
    edited = table.replace("| Run. |", "| By hand. |")
    for first in (page, page.replace("`()`", "`(old)`")):
        kept = repair_source_sections(f"{first}\n{edited}\n", generated, PageKind.MODULES, "modules/app.md")
        assert kept == f"{first.replace('make', f'make{chr(10)}```')}\n{edited}\n"
    with pytest.raises(PageTransitionError, match="ambiguous repeated heading"):
        old = page.replace("`()`", "`(old)`")
        repair_source_sections(f"{old}\n{old[old.index('## Functions'):]}", generated, PageKind.MODULES, "modules/app.md")


def _type(*methods):
    return {"name": "Foo", "line": 3, "bases": [], "docstring": "A box.", "attributes": [], "methods": [
        {"name": name, "params": [{"name": "x", "type": kind}], "docstring": text} for name, kind, text in methods]}


def _type_page(*methods):
    return normalize_markdown(_generate_entity_md(_type(*methods), "a.go", {}, "a"))


def _written(*methods):
    """Return what the last sync has recorded about the rows of a type."""
    semantics = generated_semantics_for_file("a.go", {"classes": [_type(*methods)]})
    manifest = SyncManifest(sources={"a.go": {"entities": ["Foo"], "generated_semantics": semantics}})
    return recorded_rows(manifest, ManifestPageSource("entity", "a.go", "Foo", 1))


def _repaired(before, after, edits=None, written=None):
    """Return the methods on the page of a type, after other files have changed them. ``edits`` has new texts by row."""
    rows = [(name, kind, (edits or {}).get(number, text)) for number, (name, kind, text) in enumerate(before)]
    page = repair_source_sections(
        _type_page(*rows), _type_page(*after), PageKind.ENTITIES, "entities/Foo.md", "A box.", written or _written(*before))
    return [(cell.key, cell.cells[1][5:-2], cell.description) for cell in description_table_cells(section_body(page, "Methods") or "")]


_ONE, _TWO = ("one", "A", "Returns one."), ("two", "A", "Returns two.")
_BYTE, _WORD = ("from", "u8", "From a byte."), ("from", "u16", "From a word.")
_UNIX, _LINUX, _WINDOWS = (("open", "A", f"Opens on {system}.") for system in ("Unix", "Linux", "Windows"))
_CLOSE = ("close", "A", "Closes it.")


@pytest.mark.parametrize("before, after", [
    ([_ONE, _TWO], [_TWO]),
    ([_ONE, _TWO], [("first", *_ONE[1:]), _TWO]),
    ([_ONE, _TWO], [("one", "A", "Returns the first."), _TWO]),
    ([_ONE, _TWO], [("one", "B", "Returns the first."), _TWO]),
    ([_ONE, _TWO], [("one", "A", ""), _TWO]),
    ([_ONE], []),
    # Several methods can have one name, and even the same signature.
    ([_BYTE, _WORD], [_BYTE]),
    ([_BYTE, _WORD], [_WORD]),
    ([_BYTE], [_BYTE, _WORD]),
    ([_BYTE, _WORD], [_WORD, _BYTE]),
    ([_BYTE, _WORD], [("from", "u32", "From a word.")]),
    ([_UNIX, _WINDOWS], [_UNIX]),
    ([_UNIX, _WINDOWS], [_WINDOWS]),
    ([_UNIX, _WINDOWS], [("open", "A", "Opens on macOS."), _UNIX, _WINDOWS]),
    ([_UNIX, _WINDOWS], [("open", "A", "Opens a file."), _WINDOWS]),
    ([_UNIX, _LINUX, _WINDOWS], [("open", "A", "Opens a file.")]),
    ([_UNIX, ("open", "A", ""), _WINDOWS], [("open", "A", ""), _WINDOWS]),
    ([_CLOSE, _CLOSE], [_CLOSE]),
])
def test_type_shows_what_other_files_say_about_its_methods(before, after):
    assert _repaired(before, after) == [(name, kind, text or "—") for name, kind, text in after]


@pytest.mark.parametrize("before, edits, after, expected", [
    ([_ONE, _TWO], {1: "Mine."}, [_TWO], ["Mine."]),
    ([_ONE, _TWO], {0: "Mine."}, [("one", "B", "Returns the first."), _TWO], ["Mine.", "Returns two."]),
    # It goes with its row, like in a file that has changed itself.
    ([_ONE, _TWO], {0: "Mine."}, [("first", *_ONE[1:]), _TWO], ["Returns one.", "Returns two."]),
    ([_BYTE, _WORD], {0: "Mine."}, [_BYTE], ["Mine."]),
    ([_BYTE, _WORD], {0: "Mine."}, [_WORD], ["From a word."]),
    ([_BYTE, _WORD], {0: "Mine."}, [_WORD, _BYTE], ["From a word.", "Mine."]),
    ([_BYTE, _WORD], {0: "Mine.", 1: "Yours."}, [_WORD, _BYTE], ["Yours.", "Mine."]),
    ([_BYTE, _WORD], {1: "Mine."}, [("from", "u16", _BYTE[2]), _WORD], ["From a byte.", "Mine."]),
    # The same signature: only the text of the sync tells the rows apart.
    ([_UNIX, _LINUX, _WINDOWS], {0: "Mine."}, [_UNIX, _WINDOWS], ["Mine.", "Opens on Windows."]),
    ([_UNIX, _LINUX, _WINDOWS], {1: "Mine."}, [_UNIX, _WINDOWS], ["Opens on Unix.", "Opens on Windows."]),
    ([_UNIX, _WINDOWS], {0: "Mine."}, [("open", "A", "Opens on AIX."), _UNIX, _WINDOWS], ["Opens on AIX.", "Mine.", "Opens on Windows."]),
    ([_UNIX, _WINDOWS], {1: "Mine."}, [_WINDOWS, _UNIX], ["Mine.", "Opens on Unix."]),
    ([("open", "A", ""), _WINDOWS], {0: "Mine."}, [("open", "A", "")], ["Mine."]),
    ([("from", "u8", ""), _WORD], {1: "Mine."}, [("from", "u16", "")], ["Mine."]),
    # Not even that. But their number is the same.
    ([_CLOSE, _CLOSE, _ONE], {0: "Mine."}, [_CLOSE, _CLOSE, _TWO], ["Mine.", "Closes it.", "Returns two."]),
])
def test_edited_description_stays_with_its_method_in_another_file(before, edits, after, expected):
    assert [text for _, _, text in _repaired(before, after, edits)] == expected


@pytest.mark.parametrize("before, edits, after", [
    ([_CLOSE, _CLOSE], {0: "Mine."}, [_CLOSE]),
    ([_CLOSE], {0: "Mine."}, [_CLOSE, _CLOSE]),
    ([_UNIX, _WINDOWS], {0: "Mine."}, [("open", "A", "Opens a file.")]),
    ([_BYTE, _WORD], {1: "Mine."}, [("from", "u32", "From a number.")]),
])
def test_edited_description_that_could_belong_to_several_methods_stops_the_repair(before, edits, after):
    with pytest.raises(PageTransitionError, match="ambiguous Description cell for"):
        _repaired(before, after, edits)
    # Clearing the cell helps, as the guide says.
    assert _repaired(before, after, dict.fromkeys(edits, "")) == _repaired(before, after) == after


@pytest.mark.parametrize("row", ["mine", "two"])
@pytest.mark.parametrize("after", [[_TWO], []])
def test_row_of_a_person_still_stops_the_repair(after, row):
    page = _type_page(_ONE, _TWO).replace("| `two` |", f"| `{row}` | x | — | By hand. |\n| `two` |")
    with pytest.raises(PageTransitionError, match=f"ambiguous Description cell for '{row}'|cannot attribute retained content"):
        repair_source_sections(page, _type_page(*after), PageKind.ENTITIES, "entities/Foo.md", "A box.", _written(_ONE, _TWO))
    # Without a change in other files, nothing else can explain a missing row either.
    with pytest.raises(PageTransitionError, match="ambiguous Description cell for 'one'|cannot attribute retained content"):
        repair_source_sections(_type_page(_ONE, _TWO), _type_page(*after), PageKind.ENTITIES, "entities/Foo.md", "A box.")


def test_record_of_an_earlier_version_does_not_tell_rows_with_one_name_apart():
    semantics = generated_semantics_for_file("a.go", {"classes": [_type(_BYTE, _WORD, _ONE)]})
    assert [row["texts"] for row in semantics.pop("repeated_rows")] == [["From a byte.", "From a word."]]
    manifest = SyncManifest(sources={"a.go": {"entities": ["Foo"], "generated_semantics": semantics}})
    written = recorded_rows(manifest, ManifestPageSource("entity", "a.go", "Foo", 1))
    assert _repaired([_BYTE, _WORD, _ONE], [_BYTE, _WORD], {0: "Mine."}, written) == [("from", "u8", "Mine."), _WORD]
    with pytest.raises(PageTransitionError, match="ambiguous Description cell for 'from'"):
        _repaired([_BYTE, _WORD, _ONE], [_BYTE, _ONE], None, written)


def test_former_page_keeps_every_text_that_still_has_a_row():
    after = [("from", "u8", "From an octet."), _TWO]
    assert _repaired([_ONE, _BYTE, _WORD, _TWO], after, {3: "Mine."}, rows_of_former_page) == [_BYTE, ("two", "A", "Mine.")]


@pytest.fixture
def box(tmp_path, monkeypatch):
    """The page of a class whose methods are in another file."""
    link_methods(monkeypatch, "box.py", "work.py")
    monkeypatch.chdir(tmp_path)
    Path("src").mkdir()
    Path("src/box.py").write_text('class Box:\n    """A box."""\n')
    Path("src/work.py").write_text(functions_source(one="Returns one.", two="Returns two."))
    bootstrap_cmd.run(NS(src_dir="src", wiki_dir="wiki", depth="full", overwrite=False, source_adapter=True))
    return Path("wiki/entities/Box.md")


@pytest.mark.parametrize("now, expected", [
    ({"two": "Returns two."}, {"two": "Mine."}),
    ({"first": "Returns one.", "two": "Returns two."}, {"first": "Returns one.", "two": "Mine."}),
    ({"one": "Returns the first.", "two": "Returns a second."}, {"one": "Returns the first.", "two": "Mine."}),
    ({}, {}),
])
def test_sync_follows_methods_in_another_file(box, now, expected):
    box.write_text(box.read_text().replace("Returns two.", "Mine.").replace("## Methods", "## Notes\n\nBy hand.\n\n## Methods"))
    Path("src/work.py").write_text(functions_source(**now))
    sync()
    assert method_texts(box.read_text()) == expected
    assert "## Notes\n\nBy hand.\n" in box.read_text()


def test_sync_follows_one_change_in_another_file_after_the_other(box):
    for text in ("Returns the first.", "Returns 1."):
        Path("src/work.py").write_text(functions_source(one=text))
        sync()
        assert method_texts(box.read_text()) == {"one": text}
    stable = snapshots()
    sync()
    assert snapshots() == stable


@pytest.mark.parametrize("left", [{"one": "Returns one.", "two": "Returns two."}, {"two": "Returns two."}])
def test_sync_continues_when_a_type_is_back(box, left):
    before = Path("wiki/modules/work.md").read_text()
    box.write_text(box.read_text().replace("## Methods", "## Notes\n\nBy hand.\n\n## Methods"))
    source = Path("src/box.py").read_text()
    Path("src/box.py").unlink()
    sync()
    assert box.read_text().startswith("> ")
    assert "| `one` |" in Path("wiki/modules/work.md").read_text()
    Path("src/box.py").write_text(source)
    Path("src/work.py").write_text(functions_source(**left))
    sync()
    assert box.read_text().startswith("# Box\n") and "## Notes\n\nBy hand.\n\n## Methods" in box.read_text()
    assert method_texts(box.read_text()) == left
    assert Path("wiki/modules/work.md").read_text() == before

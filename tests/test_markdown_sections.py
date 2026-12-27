from __future__ import annotations

import pytest

from llm_wiki_engine.knowledge_evidence import sha256_bytes
from llm_wiki_engine.markdown_sections import (
    GENERATED_INDEX_INTRO_WITH_GUIDES,
    close_open_block,
    describe_new_page,
    describe_page,
    description_parts,
    description_table_cells,
    mixed_table_projection,
    parse_markdown_document,
    parse_markdown_sections,
    preserve_index_custom_sections,
    preserve_level_two_section_exact,
    preserve_table_description_cells,
    replace_section_body,
    section_body,
    section_bounds,
    split_table_row,
    table_description_cells,
    uncover_sections,
)


@pytest.mark.parametrize("separator", ["\x85", "\u2028", "\u2029"])
def test_unicode_content_survives_section_and_table_rewrites(separator):
    # These are source characters inside a rendered code value, not CommonMark
    # line endings. A following heading-like substring must stay inline too.
    value = f"<pre><code>first{separator}## inline</code></pre>"
    markdown = (
        f"# Entity\n\n**Type parameters:** {value}\n\n"
        "## Methods\n\n| Method | Signature | Description |\n|---|---|---|\n"
        f"| `read` | {value} | — |\n\n"
        "## Relationships\n\nold\n"
    )
    document = parse_markdown_document(markdown, "llm-wiki://entities/example")
    assert [section.title for section in document] == ["Entity", "Methods", "Relationships"]
    cells = description_table_cells(document[1].exact_text)
    assert len(cells) == 1 and cells[0].cells[1] == value
    rewritten, count = preserve_table_description_cells(markdown, "Methods", {"read": "Authored description."})
    assert count == 1 and rewritten.count(value) == 2
    assert table_description_cells(rewritten, "Methods") == {"read": "Authored description."}
    rewritten = replace_section_body(rewritten, "Relationships", f"new {value}")
    assert rewritten.count(value) == 3
    assert f"new {value}" in rewritten
    projection = mixed_table_projection(document[1].exact_text)
    structural_lines = projection.structural_projection["lines"]
    assert isinstance(structural_lines, list)
    assert any(value in line for line in structural_lines)


def test_hierarchy_normalizes_line_endings_and_commits_exact_section_bytes():
    crlf = (
        "# Café\r\n"
        "\r\n"
        "## Empty\r\n"
        "## Parent\r\n"
        "\r\n"
        "### Niño\r\n"
        "body\r\n"
    )
    lf = crlf.replace("\r\n", "\n")

    first = parse_markdown_document(crlf, "llm-wiki://guides/cafe")
    second = parse_markdown_document(lf, "llm-wiki://guides/cafe")

    assert first.normalized_markdown == lf
    assert first.exact_hash == second.exact_hash == sha256_bytes(lf.encode())
    assert first.ordering_hash == second.ordering_hash
    assert [section.title for section in first.sections] == [
        "Café",
        "Empty",
        "Parent",
        "Niño",
    ]
    empty = first.sections[1]
    assert empty.body == ""
    assert empty.exact_bytes == b"## Empty\n"
    assert empty.exact_hash == sha256_bytes(b"## Empty\n")
    nested = first.sections[-1]
    assert nested.parent_locator == first.sections[2].locator
    assert nested.start_byte > nested.start


def test_duplicate_nested_locators_include_each_sibling_occurrence_path():
    markdown = """# Root
## Repeat
### Child
one
## Repeat
### Child
two
## Δ / space
"""
    sections = parse_markdown_sections(markdown, "llm-wiki://modules/example")

    assert sections[1].occurrence_path == (1, 1)
    assert sections[3].occurrence_path == (1, 2)
    assert sections[2].occurrence_path == (1, 1, 1)
    assert sections[4].occurrence_path == (1, 2, 1)
    assert len({section.locator for section in sections}) == len(sections)
    assert sections[2].locator != sections[4].locator
    assert "%CE%94%20%2F%20space~1" in sections[-1].locator


def test_frontmatter_fences_and_indented_code_do_not_create_sections():
    markdown = """---
title: Example
fake: "## Frontmatter"
---
# Real

```python
## Backtick
```

~~~text
### Tilde
~~~

    ## Four-space code

## Visible
"""
    sections = parse_markdown_sections(markdown, "llm-wiki://guides/example")
    assert [section.title for section in sections] == ["Real", "Visible"]

    unclosed = """# Before
## Kept
```text
## Hidden forever
### Also hidden
"""
    sections = parse_markdown_sections(unclosed, "llm-wiki://guides/unclosed")
    assert [section.title for section in sections] == ["Before", "Kept"]


def test_unclosed_frontmatter_is_conservatively_ignored():
    markdown = """---
title: broken
## Not a section
"""
    document = parse_markdown_document(markdown, "llm-wiki://guides/broken")
    assert document.sections == ()
    assert document.exact_hash == sha256_bytes(markdown.encode())


def test_heading_rename_and_reorder_change_locator_or_order_commitment():
    original = "# Root\n## Alpha\nA\n## Beta\nB\n"
    renamed = "# Root\n## Gamma\nA\n## Beta\nB\n"
    reordered = "# Root\n## Beta\nB\n## Alpha\nA\n"

    before = parse_markdown_document(original, "llm-wiki://guides/example")
    after_rename = parse_markdown_document(renamed, "llm-wiki://guides/example")
    after_reorder = parse_markdown_document(reordered, "llm-wiki://guides/example")

    assert before.sections[1].locator != after_rename.sections[1].locator
    assert before.ordering_hash != after_rename.ordering_hash
    assert before.ordering_hash != after_reorder.ordering_hash


def test_pipe_table_parser_supports_escaped_and_inline_code_pipes():
    row = r"| `a|b` | escaped \| value | ``x|`|y`` | prose |"
    assert split_table_row(row) == [
        "`a|b`",
        r"escaped \| value",
        "``x|`|y``",
        "prose",
    ]


def test_mixed_projection_separates_structure_and_duplicate_semantics():
    before = r"""## Methods

| Method | Signature | Description |
|---|---|---|
| `a|b` | `a(x\|y)` | First \| description |
| `a|b` | ``a(`x|y`)`` | Second description |
| `new` | `new()` | — |
"""
    structural_change = before.replace("`a(x\\|y)`", "`a(x\\|y, z)`")
    semantic_change = before.replace(
        "Second description",
        "Human-edited description",
    )

    first = mixed_table_projection(before)
    structural = mixed_table_projection(structural_change)
    semantic = mixed_table_projection(semantic_change)

    assert [(cell.key, cell.occurrence) for cell in first.description_cells] == [
        ("a|b", 1),
        ("a|b", 2),
        ("new", 1),
    ]
    assert first.semantic_hash == structural.semantic_hash
    assert first.structural_hash != structural.structural_hash
    assert first.structural_hash == semantic.structural_hash
    assert first.semantic_hash != semantic.semantic_hash
    assert first.semantic_projection["description_cells"] == [
        {"key": "a|b", "description": "Second description"}
    ]


def test_projection_observes_duplicates_without_changing_legacy_collapse():
    markdown = """## Methods

| Method | Description |
|---|---|
| `same` | First |
| `same` | Second |
"""
    occurrences = description_table_cells(markdown)
    assert [(cell.key, cell.occurrence) for cell in occurrences] == [
        ("same", 1),
        ("same", 2),
    ]
    # Sync compatibility remains the historical last-duplicate-wins mapping.
    assert table_description_cells(markdown, "Methods") == {"same": "Second"}


def test_exact_level_two_preservation_does_not_end_in_a_code_block():
    notes = "## Notes\n\n```sh\n## a comment\nmake\n```\n\nBy hand.\n"
    generated = "# Page\n\n## Notes\n\nGenerated.\n"
    assert preserve_level_two_section_exact("# Old\n\n" + notes, generated, "Notes") == "# Page\n\n" + notes


def test_exact_level_two_preservation_keeps_first_duplicate_verbatim():
    existing = "## Notes\r\n\r\nFirst.\r\n## Notes\r\n\r\nSecond.\r\n"
    generated = "## Notes\n\nGenerated.\n## Notes\n\nGenerated two.\n"
    assert preserve_level_two_section_exact(existing, generated, "Notes") == (
        "## Notes\r\n\r\nFirst.\r\n"
        "## Notes\n\nGenerated two.\n"
    )


@pytest.mark.parametrize("block", [
    "```sh\n# build\n## all\nmake\n```", "~~~\n## Next\n~~~", "````md\n```\n# title\n```\n````", "    # indented code",
])
def test_line_in_a_code_block_is_no_heading(block):
    markdown = f"# Page\n\n## Setup\n\n{block}\n\nAfter it.\n\n## Next\n\nOther.\n"
    assert section_body(markdown, "Setup") == f"{block}\n\nAfter it.".strip()
    assert section_body(markdown, "Next") == "Other."
    replaced = replace_section_body(markdown, "Setup", "New.")
    assert replaced == "# Page\n\n## Setup\n\nNew.\n\n## Next\n\nOther."


@pytest.mark.parametrize("later", ["", "```mermaid\nflowchart LR\n```\n"])
def test_open_code_block_ends_where_a_known_section_starts(later):
    code = "```sh\n# build\n## all\nmake"
    markdown = f"# Page\n\n## Setup\n\n{code}\n\n## Next\n\n{later}\n## Last\n\nOther.\n"
    assert section_body(markdown, "Setup", ("next", "last")) == code
    # The section that somebody looks for is never hidden.
    assert section_body(markdown, "Next") == later.strip()
    assert section_body(markdown, "Last") == "Other."
    # At the end of a page, the block simply reaches to the end.
    assert section_body(f"## Setup\n\n{code}\n", "Setup") == code


@pytest.mark.parametrize("code", [
    "```md\n## Next\n\ntext\n```", "````md\n## Next\n\n```mermaid\nflowchart LR\n```\n````",
])
def test_closed_code_block_can_show_a_known_heading(code):
    markdown = f"## Setup\n\n{code}\n\nAfter it.\n\n## Next\n\nOther.\n"
    assert section_body(markdown, "Setup", ("next",)) == f"{code}\n\nAfter it."


def test_heading_in_a_comment_is_none():
    comment = "<!--\n# To do\n\n```\n## More\n-->"
    text = f"Mine.\n\n{comment}\n\nAfter it."
    assert section_body(f"## Setup\n\n{text}\n\n## Next\n", "Setup") == text
    assert description_parts(text) == {(0, "", 1): text}
    assert close_open_block(text) == text and close_open_block("A.\n\n<!-- to\ndo") == "A.\n\n<!-- to\ndo\n-->"
    # Nobody has closed this one. It ends where the first comment of a sync ends.
    page = "## Description\n\nMine.\n\n<!-- to do\n\n## Methods\n\n*No declared methods.*\n\n" + (
        "## Relationships\n\n<!-- Auto-generated relationship summary. Do not edit by hand. -->\n"
    )
    found = describe_page(page, "Text.")
    assert found is not None and found.parts == {(0, "", 1): "Mine.\n\n<!-- to do\n-->"}


def test_line_of_code_that_looks_like_a_heading_of_the_docstring_stays_code():
    docstring = "Text.\n\n# Usage\n\nCall it."
    code = "Mine.\n\n```sh\n# Usage\nmake\n\n# Usage\n\nCall them all"
    found = describe_page(f"## Description\n\n{code}\n\n{_GENERATED}", docstring)
    assert found is not None and (found.parts, found.after) == ({(0, "", 1): f"{code}\n```"}, _GENERATED)
    # Here, only the text below the heading shows that somebody has left the block open.
    found = describe_page(f"## Description\n\n{code.replace(' them all', ' it.')}\n\n{_GENERATED}", docstring)
    assert found is not None and found.parts == {
        (0, "", 1): "Mine.\n\n```sh\n# Usage\nmake\n```", (1, "usage", 1): "# Usage\n\nCall it.",
    }


def test_comment_that_hides_a_heading_of_the_docstring_stays_whole():
    own = "Text.\n\n<!--\n# Usage\n\nCall it.\n-->"
    found = describe_page(f"## Description\n\n{own}\n\n{_GENERATED}", "Text.\n\n# Usage\n\nCall it.")
    assert found is not None and found.parts == {(0, "", 1): own}
    assert close_open_block("```html\n<!--\n```") == "```html\n<!--\n```"


def test_heading_that_the_page_shows_does_not_open_a_code_block():
    odd = "# A\n\n```python\nopen\n\n# A\n\n```sh\nmake\n```"
    found = describe_page(f"## Description\n\nMine.\n\n{odd}\n\n{_GENERATED}", f"Text.\n\n{odd}")
    assert found is not None and found.parts == {(0, "", 1): "Mine.", (1, "a", 1): odd}


def test_closed_example_of_a_generated_section_stays_whole():
    example = f"```md\n{_GENERATED}```"
    found = describe_page(f"## Description\n\nMine.\n\n{example}\n\n{_GENERATED}", "Text.")
    assert found is not None and (found.description, found.after) == (f"Mine.\n\n{example}", _GENERATED)


@pytest.mark.parametrize("description", ["", "Text.\n\n", "Text.\n\n## Methods\n\n"])
def test_bare_heading_at_the_end_of_a_docstring_takes_no_generated_section(description):
    docstring = "Text.\n\n## Methods" if description else "## Methods"
    found = describe_page(f"## Description\n\n{description}{_GENERATED}", docstring)
    assert found is not None and (found.description, found.after) == (description.strip(), _GENERATED)


def test_section_is_found_in_lines_with_their_ends():
    lines = "## Setup\r\n\r\n```sh\r\n# build\r\n```\r\n## Next\r\n".splitlines(keepends=True)
    assert section_bounds([*lines], "Setup") == (0, 1, 5)


@pytest.mark.parametrize("text, missing", [
    ("Text.", ""), ("```\na\n```", ""), ("```sh\na", "```"), ("Title\n~~~~~\n\nText.", "~~~~~"),
    ("````md\n```\n````", ""), ("````md\n```\na", "````"), ("```sh\n```sh\n```", ""), ("```a`b\ntext", ""),
])
def test_open_code_block_gets_its_end(text, missing):
    closed = close_open_block(text)
    assert closed == (f"{text}\n{missing}" if missing else text)
    assert close_open_block(closed) == closed


def test_open_code_block_is_closed_before_the_section_that_it_hides():
    table = "## Functions\n\n| Function | Signature | Decorators | Description |\n|---|---|---|---|\n"
    hidden = f"## Notes\n\n```sh\nmake\n## Functions\n\n{table}\n## Notes\n\n```sh\nopen\n"
    shown = uncover_sections(hidden, {})
    assert shown == f"## Notes\n\n```sh\nmake\n## Functions\n```\n\n{table}\n## Notes\n\n```sh\nopen\n"
    titles = [section.title for section in parse_markdown_sections(shown, "llm-wiki://x")]
    assert titles == ["Notes", "Functions", "Notes"]
    assert uncover_sections(shown, {}) == shown


_DOCSTRING = "Text.\n\n# Examples\n\nUse it.\n\n## Methods\n\nCall `run`."
_GENERATED = (
    "## Methods\n\n| Method | Signature | Decorators | Description |\n|---|---|---|---|\n| `run` | `()` | — | Run. |\n\n"
    "## Relationships\n\n*No cross-module references detected.*\n"
)


@pytest.mark.parametrize("docstring", [
    _DOCSTRING, "Text.", "## Methods", "Text.\n\n## Relationships", "    make\n\n## Usage\n\nText.",
    # These blocks have an end only because a later one has it.
    "```python\nopen\n\n## Methods\n\n```sh\nmake\n```\n\n## Relationships\n\nText.",
])
def test_new_page_is_divided_behind_its_docstring(docstring):
    page = f"# Item\n\n## Description\n\n{docstring}\n\n{_GENERATED}"
    found = describe_new_page(page, docstring)
    assert found is not None and (found.description, found.after) == (docstring, _GENERATED)
    assert found.parts == description_parts(docstring)
    assert found.following_sections() == {
        "methods": "| Method | Signature | Decorators | Description |", "relationships": "*No cross-module references detected.*",
    }
    assert describe_new_page("# Item\n\n## Methods\n", docstring) is None
    # A caller can name another text. Then the next heading ends the description.
    assert describe_new_page(f"## Description\n\nMine.\n\n{_GENERATED}", docstring) == describe_new_page(
        f"## Description\n\nMine.\n\n{_GENERATED}"
    )


@pytest.mark.parametrize("description", [
    _DOCSTRING, "",
    # A person can change the text, and remove the heading that a generated section has, too.
    _DOCSTRING.replace("Text.", "Mine.\n\n```sh\n## Relationships\n```"),
    _DOCSTRING.replace("Call `run`.", "Call it twice."),
    "Mine.\n\n# Examples\n\nUse it.",
    # Headings of somebody's own do not end it, wherever they stand and whatever title they have.
    "# Mine\n\n" + _DOCSTRING,
    _DOCSTRING.replace("# Examples", "## Mine\n\nText.\n\n# Examples"),
    _DOCSTRING + "\n\n## Mine\n\nText.",
    "Mine.\n\n## Methods\n\nCall `run` first.", "Mine.\n\n## Methods\n\n- **run**: starts it.", "Mine.\n\n## Methods",
    "Mine.\n\n## Methods\n\n| Method | Purpose |\n|---|---|\n| `run` | Start. |",
    "Mine.\n\n## Functions\n\nNone.\n\n## Relationships\n\nIt needs a shop.\n\n## Methods\n\n### run\n\nStart.",
    # Neither does a code block or a comment without an end.
    _DOCSTRING + "\n\n```sh\n# build\nmake\n## Methods", _DOCSTRING + "\n\n<!-- to do", "```\nmake\n\n" + _DOCSTRING,
    "Mine.\n\n```md\n## Methods\n```\n\n```sh\n# build\nmake",
])
def test_description_reaches_to_the_first_generated_section(description):
    page = f"# Item\n\n## Description\n\n{description}\n\n{_GENERATED}"
    old = describe_page(page, _DOCSTRING)
    assert old is not None and old.description == description and old.after == _GENERATED
    assert old.front(old.description) + old.after == page
    assert [page[start:].partition("\n")[0].casefold() for start in old.headings] == [
        "#" * level + " " + title for level, title, _ in old.parts if level
    ]
    assert describe_page("# Item\n\n## Methods\n") is None


@pytest.mark.parametrize("section, ends", [
    ("*No annotated attributes found.*", True),
    # A formatter has changed it, or somebody has added a line above it.
    ("_No annotated attributes found._", True),
    ("| Name   | Type |  Default | Description |\n| ------ | ---- | -------- | ----------- |", True),
    ("Only one.\n\n| Name | Type | Presence | Description |\n|---|---|---|---|", True),
    ("Only one.", False), ("| Name | Purpose |\n|---|---|", False), ("| Method | Signature | Decorators | Description |", False),
    # The new page can have a form that no other version has.
    ("| Field | Text |\n|---|---|", True),
])
def test_generated_section_is_known_by_its_first_line(section, ends):
    page = f"## Description\n\nMine.\n\n## Attributes\n\n{section}\n"
    found = describe_page(page, "Text.\n\n## Attributes\n\nSee below.", {"attributes": "| Field | Text |"})
    assert found is not None and (found.description == "Mine.") is ends


def test_only_one_section_with_a_title_can_be_a_changed_table():
    starts = {"methods": "| Method | Signature | Decorators | Description |", "relationships": "*No cross-module references detected.*"}
    rest = _GENERATED[_GENERATED.index("## Relationships"):]
    for section, changed in (("| Method | Purpose |\n|---|---|", True), ("*None.*", False), ("None.", False)):
        page = f"## Description\n\nMine.\n\n## Methods\n\n{section}\n\n"
        single, both = describe_page(page + rest, "Text.", starts), describe_page(page + _GENERATED, "Text.", starts)
        assert single is not None and both is not None and both.after == _GENERATED
        assert single.after == (f"## Methods\n\n{section}\n\n" if changed else "") + rest


_COLUMNS = "| Name | Type | Default | Description |\n|---|---|---|---|\n"


def test_docstring_can_contain_a_table_with_the_usual_columns():
    table = f"## Attributes\n\n{_COLUMNS}| size | int | 1 | Size. |"
    for docstring in (f"Text.\n\n{table}", f"Text.\n\n{table}\n\n## Notes\n\nMore."):
        page = f"## Description\n\n{docstring.replace('Text.', 'Mine.')}\n\n{_GENERATED}"
        found = describe_page(page, docstring)
        assert found is not None and found.after == _GENERATED
    # The first other one ends the text. It can be an outdated copy that an earlier version has left.
    for docstring in ("Text.", f"Text.\n\n{table.replace('Size', 'Area')}"):
        found = describe_page(f"## Description\n\nMine.\n\n{table}\n\n{_GENERATED}", docstring)
        assert found is not None and found.after == f"{table}\n\n{_GENERATED}"


def test_older_list_of_relationships_is_a_generated_section():
    rest = "## Relationships\n\n- **used_by**: `run()` in [app](../modules/app.md)\n"
    found = describe_page(f"## Description\n\n## Relationships\n\n- **Uses**: [app](../modules/app.md)\n\n{rest}")
    assert found is not None and found.after == rest


@pytest.mark.parametrize("docstring, ends", [("Text.", True), ("Text.\n\n## Overloads\n\nThree.", False)])
def test_guidance_about_overloads_is_no_part_of_the_description(docstring, ends):
    found = describe_page(f"## Description\n\nMine.\n\n## Overloads\n\nUse the first.\n\n{_GENERATED}", docstring)
    assert found is not None and found.after == ("## Overloads\n\nUse the first.\n\n" if ends else "") + _GENERATED


def test_description_parts_follow_its_headings():
    assert description_parts("Text.\n\n```\n# code\n```\n\n# A\n\none\n\n### sub\n\n## B\n# A\n\ntwo") == {
        (0, "", 1): "Text.\n\n```\n# code\n```", (1, "a", 1): "# A\n\none\n\n### sub",
        (2, "b", 1): "## B", (1, "a", 2): "# A\n\ntwo",
    }
    assert description_parts("# A\n\n```\ncode") == {(0, "", 1): "", (1, "a", 1): "# A\n\n```\ncode\n```"}


def test_open_code_block_does_not_hide_a_heading_of_the_docstring():
    rest = "# A\n\n```sh\n# code\n```"
    page = f"## Description\n\nMine.\n\n```sh\nmake\n\n{rest}\n\n{_GENERATED}"
    found = describe_page(page, f"Text.\n\n{rest}")
    assert found is not None and found.after == _GENERATED
    assert found.parts == {(0, "", 1): "Mine.\n\n```sh\nmake\n```", (1, "a", 1): rest}
    # Anything can follow the last heading of a docstring.
    found = describe_page(f"## Description\n\nMine.\n\n```sh\nmake\n\n# A\n\n{_GENERATED}", "Text.\n\n# A")
    assert found is not None and found.parts == {(0, "", 1): "Mine.\n\n```sh\nmake\n```", (1, "a", 1): "# A"}


def test_code_block_can_show_a_heading_of_the_docstring():
    # The second opening line belongs to the first block. Only a lacking heading would end that block.
    example = "Mine.\n\n```md\n# A\n\none\n\n```sh\nmake\n```"
    rest = "# A\n\none"
    found = describe_page(f"## Description\n\n{example}\n\n{rest}\n\n{_GENERATED}", f"Text.\n\n{rest}")
    assert found is not None and found.parts == {(0, "", 1): example, (1, "a", 1): rest}


def test_index_keeps_code_with_comments_in_custom_sections():
    generated = "# Wiki Index\n\n## Modules\n\n- [app](modules/app.md)\n"
    setup = "## Setup\n\n```sh\n# build\nmake\n## all\nmake all\n```\n\nThen open it.\n"
    contact = "\n## Contact\n\nBy mail.\n"
    kept = preserve_index_custom_sections(generated + "\n" + setup + contact, generated)
    assert kept == generated + "\n" + setup + contact
    # A heading of level one starts a section, too, and an open code block gets its end.
    rest = "\n# Team\n\nTwo people.\n\n## Build\n\n```sh\n# all\n## tests\nmake\n"
    kept = preserve_index_custom_sections(generated + rest, generated)
    assert kept == generated + rest + "```\n" and preserve_index_custom_sections(kept, generated) == kept


@pytest.mark.parametrize("fence", ["```", "~~~", "```sh", "~~~ sh"])
def test_open_code_block_in_the_index_hides_no_section(fence):
    modules, end = "## Modules\n\n- [app](modules/app.md)\n", fence[:3]
    setup, team = "## Setup\n\n~~~\nmake\n", f"## Team\n\n{fence}\n## Log\nTwo people.\n{end}\n\nBye.\n"
    for old in (f"{setup}\n{modules}\n{team}", f"{modules}\n{setup}~~~\n\n{team}"):
        kept = preserve_index_custom_sections(f"# Wiki Index\n\n{old}", f"# Wiki Index\n\n{modules}")
        assert kept == f"# Wiki Index\n\n{modules}\n{setup}~~~\n\n{team}"


@pytest.mark.parametrize("own", ["# Team\n\nTwo people.", "# Team\n\n```sh\n# all\nmake\n```\n\n# Again\n\nBye."])
def test_heading_of_level_one_starts_a_section_of_the_index(own):
    title, intro, modules = "# Wiki Index", GENERATED_INDEX_INTRO_WITH_GUIDES, "## Modules\n\n- [app](modules/app.md)"
    new = f"{title}\n\n{intro}\n\n{modules}\n"
    for old in (f"{title}\n\n{intro}\n\n{own}\n\n{modules}\n", f"{new}\n{own}\n"):
        kept = preserve_index_custom_sections(old, new)
        assert kept == f"{new}\n{own}\n" and preserve_index_custom_sections(kept, new) == kept


@pytest.mark.parametrize("intro", ["", GENERATED_INDEX_INTRO_WITH_GUIDES, "Mine."])
def test_text_above_the_title_of_the_index_becomes_a_note(intro):
    new = f"# Wiki Index\n\n{GENERATED_INDEX_INTRO_WITH_GUIDES}\n\n## Modules\n\n- [app](modules/app.md)\n"
    kept = preserve_index_custom_sections(f"Read this.\n\n# Wiki Index\n\n{intro}\n\n## Modules\n", new)
    note = "Read this.\n\nMine." if intro == "Mine." else "Read this."
    assert kept == f"{new}\n## Notes\n\n{note}\n" and preserve_index_custom_sections(kept, new) == kept


_OLD_INDEX_SECTIONS = [
    "## Architecture\n\n- [Dependencies](dependencies.md)\n- [Load order](load-order.md)",
    "## API Contracts\n\n- [API contracts](api-contracts.md)",
    "## User Flows\n\n**api**\n\n- [run](flows/run.md) - entry: `run`", "## Infrastructure\n\n- [Dockerfile](infrastructure/x.md)",
]


@pytest.mark.parametrize("section", _OLD_INDEX_SECTIONS)
@pytest.mark.parametrize("line", ["We wrote this.", "- [Layers](guides/layers.md): how it fits together", "- [Site](https://example.org)"])
def test_section_that_the_index_does_not_have_is_generated_if_it_lists_its_pages(section, line):
    new = "# Wiki Index\n\n## Modules\n\n- [app](modules/app.md)\n"
    title = section.partition("\n")[0]
    for old in (section, title):
        assert preserve_index_custom_sections(f"{new}\n{old}\n", new) == new
    for body in (f"{section}\n\n{line}", f"{title}\n\n{line}", f"{title}\n\n**Mine**", f"{title}\n\n| a | b |\n|---|---|"):
        own = f"{new}\n{body}\n"
        assert preserve_index_custom_sections(own, new) == own
        # The index needs this title now.
        assert preserve_index_custom_sections(own, f"{new}\n{section}\n") == f"{new}\n{section}\n"


def test_only_the_text_of_somebody_moves_from_the_introduction_to_the_notes():
    modules = "## Modules\n\n- [app](modules/app.md)\n"
    new = f"# Wiki Index\n\n{GENERATED_INDEX_INTRO_WITH_GUIDES}\n\n{modules}"
    old = f"# Wiki Index\n\nRead this.\n\n{GENERATED_INDEX_INTRO_WITH_GUIDES}\n\nAnd that.\n\n{modules}"
    assert preserve_index_custom_sections(old, new) == f"{new}\n## Notes\n\nRead this.\n\n\nAnd that.\n"


def test_title_in_an_open_code_block_of_the_index_is_no_section():
    new = "# Wiki Index\n\n## Log\n\n- [Architectural log](log.md)\n"
    assert preserve_index_custom_sections(f"{new}\n## Setup\n\n```md\n## Log\n", new) == f"{new}\n## Setup\n\n```md\n## Log\n```\n"


def test_another_title_of_the_index_goes_and_the_text_below_it_becomes_a_note():
    new = "# Wiki Index\n\n## Modules\n\n- [app](modules/app.md)\n"
    kept = preserve_index_custom_sections(new.replace("# Wiki Index", "# Shop\n\nMine."), new)
    assert kept == f"{new}\n## Notes\n\nMine.\n"


def test_table_of_somebody_is_no_copy_of_a_generated_one():
    page = (
        "## Methods\n\n| Method | Signature | Description |\n|---|---|---|\n| `run` | `()` | Run. |\n\n"
        "## Methods\n\n| Method | Description |\n|---|---|\n| `run` | Other. |\n"
    )
    assert table_description_cells(page, "Methods", {"run": "Run."}) == {"run": "Run."}
    copy = page.replace("| Method | Description |", "| Method | Signature | Description |").replace("| Other. |", "| `()` | Other. |")
    assert table_description_cells(copy, "Methods", {"run": "Run."}) == {"run": "Other."}


def test_index_introduction_keeps_code_with_comments():
    generated = "# Wiki Index\n\n## Modules\n\n- [app](modules/app.md)\n"
    intro = "Read this.\n\n```sh\n## first\nmake\n```\n\nThen the rest."
    assert intro in preserve_index_custom_sections(generated.replace("\n\n", f"\n\n{intro}\n\n", 1), generated)

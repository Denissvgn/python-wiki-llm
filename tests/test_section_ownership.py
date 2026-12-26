from __future__ import annotations

from copy import deepcopy

import pytest

from llm_wiki_engine.contracts import (
    SECTION_OWNERSHIP_EXTENSION_KEY,
    SECTION_OWNERSHIP_SCHEMA_VERSION,
)
from llm_wiki_engine.markdown_sections import normalize_markdown, table_description_cells
from llm_wiki_engine.section_ownership import (
    SectionOwnership,
    SectionOwnershipError,
    merge_entity_semantics,
    merge_module_semantics,
    observe_page_sections,
    replace_generated_section,
    section_ownership_extension,
    validate_section_ownership,
)
from llm_wiki_engine.markdown_sections import (
    GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING,
    GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING,
)
from llm_wiki_engine.wiki_surface import PageKind


def _by_title(markdown: str, kind: PageKind):
    page = observe_page_sections(
        markdown,
        f"llm-wiki://{kind.value}/example",
        kind,
    )
    return page, [(section.title, section.ownership) for section in page.sections]


def test_section_ownership_has_all_four_conservative_states():
    assert {ownership.value for ownership in SectionOwnership} == {
        "generated",
        "semantic",
        "mixed",
        "unknown",
    }


def test_entity_policy_limits_canonical_sections_and_inherits_nested_ownership():
    markdown = """# Entity
## Description
Human prose.
### Details
More prose.
## Description
Duplicate prose.
## Attributes
| Name | Type | Description |
|---|---|---|
| `value` | `str` | Human meaning |
### Attribute caveat
Nested.
## Relationships
generated
### Incoming
generated nested
## Custom
unknown
"""
    page, pairs = _by_title(markdown, PageKind.ENTITIES)
    assert pairs == [
        ("Entity", SectionOwnership.UNKNOWN),
        ("Description", SectionOwnership.SEMANTIC),
        ("Details", SectionOwnership.SEMANTIC),
        ("Description", SectionOwnership.UNKNOWN),
        ("Attributes", SectionOwnership.MIXED),
        ("Attribute caveat", SectionOwnership.MIXED),
        ("Relationships", SectionOwnership.GENERATED),
        ("Incoming", SectionOwnership.GENERATED),
        ("Custom", SectionOwnership.UNKNOWN),
    ]
    observations = page.sections
    assert observations[1].semantic_hash == observations[1].exact_hash
    assert observations[1].structural_hash is None
    assert observations[4].structural_hash is not None
    assert observations[4].semantic_hash is not None
    assert observations[6].structural_hash == observations[6].exact_hash
    assert observations[6].semantic_hash is None
    assert observations[-1].structural_hash is None
    assert observations[-1].semantic_hash is None


def test_module_mixed_tables_and_generated_local_dependencies():
    markdown = """# Module
## Description
Semantic.
## Classes
| Class | Line | Description |
|---|---:|---|
| A | 1 | Meaning |
## Functions
| Function | Signature | Description |
|---|---|---|
| f | `f()` | Meaning |
## Local dependency map
generated
## Imports
generated
## Custom
unknown
"""
    _, pairs = _by_title(markdown, PageKind.MODULES)
    assert pairs == [
        ("Module", SectionOwnership.UNKNOWN),
        ("Description", SectionOwnership.SEMANTIC),
        ("Classes", SectionOwnership.MIXED),
        ("Functions", SectionOwnership.MIXED),
        ("Local dependency map", SectionOwnership.GENERATED),
        ("Imports", SectionOwnership.GENERATED),
        ("Custom", SectionOwnership.UNKNOWN),
    ]


def test_guides_are_semantic_and_index_custom_is_semantic_only_when_preserved():
    guide, guide_pairs = _by_title(
        "# Guide\n## Anything\n### Nested\n",
        PageKind.GUIDES,
    )
    assert all(
        ownership is SectionOwnership.SEMANTIC for _, ownership in guide_pairs
    )
    assert all(
        section.semantic_hash == section.exact_hash for section in guide.sections
    )

    markdown = (
        "# Index\n"
        "## Modules\ngenerated\n"
        f"## {GENERATED_INDEX_ENTRY_POINT_FLOWS_HEADING}\ngenerated\n"
        f"## {GENERATED_INDEX_HTTP_API_CONTRACTS_HEADING}\ngenerated\n"
        "## Entry-point flows\nhuman routing\n"
        "## HTTP API contracts\nhuman contract notes\n"
        "## Team notes\nhuman\n"
    )
    preserved = observe_page_sections(
        markdown,
        "llm-wiki://index",
        PageKind.INDEX,
    )
    unpreserved = observe_page_sections(
        markdown,
        "llm-wiki://index",
        PageKind.INDEX,
        index_preserved=False,
    )
    assert [section.ownership for section in preserved.sections] == [
        SectionOwnership.UNKNOWN,
        SectionOwnership.GENERATED,
        SectionOwnership.GENERATED,
        SectionOwnership.GENERATED,
        SectionOwnership.SEMANTIC,
        SectionOwnership.SEMANTIC,
        SectionOwnership.SEMANTIC,
    ]
    assert all(
        section.ownership is SectionOwnership.UNKNOWN
        for section in unpreserved.sections[-3:]
    )


def test_only_first_behavior_and_notes_sections_are_semantic():
    fixtures = (
        (PageKind.WORKFLOWS, "Behavior", "Sequence"),
        (PageKind.FLOWS, "Behavior", "Call sequence"),
        (PageKind.API_CONTRACTS, "Notes", "Applications"),
        (PageKind.DEPENDENCIES, "Notes", "Module graph"),
        (PageKind.LOAD_ORDER, "Notes", "Load order"),
    )
    for kind, semantic_heading, generated_heading in fixtures:
        markdown = (
            f"# Page\n"
            f"## {generated_heading}\n"
            "generated\n"
            f"## {semantic_heading}\n"
            "first\n"
            f"## {semantic_heading}\n"
            "second\n"
        )
        page = observe_page_sections(
            markdown,
            f"llm-wiki://{kind.value}",
            kind,
        )
        matching = [
            section
            for section in page.sections
            if section.title == semantic_heading
        ]
        assert [section.ownership for section in matching] == [
            SectionOwnership.SEMANTIC,
            SectionOwnership.UNKNOWN,
        ]
        assert page.sections[1].ownership is SectionOwnership.GENERATED


def test_workflow_behavior_semantics_are_stable_across_generated_churn():
    before = """# Workflow
## Sequence
1. `start`
## Touches
- [service](../modules/service.md)
## Behavior
Runs the reviewed primary path.
"""
    after = before.replace("1. `start`", "1. `start`\n2. `finish`")

    first = observe_page_sections(
        before,
        "llm-wiki://workflows/example",
        PageKind.WORKFLOWS,
    )
    changed = observe_page_sections(
        after,
        "llm-wiki://workflows/example",
        PageKind.WORKFLOWS,
    )
    first_sequence, first_touches, first_behavior = first.sections[1:]
    changed_sequence, changed_touches, changed_behavior = changed.sections[1:]

    assert first_sequence.structural_hash != changed_sequence.structural_hash
    assert first_sequence.semantic_hash is None
    assert first_touches.structural_hash == changed_touches.structural_hash
    assert first_touches.semantic_hash is None
    assert first_behavior.semantic_hash == changed_behavior.semantic_hash
    assert first_behavior.structural_hash is None


def test_policy_is_explicit_for_every_page_kind_and_custom_never_optimistic():
    canonical = {
        PageKind.INDEX: "Modules",
        PageKind.LOG: "2026-07-27",
        PageKind.ENTITIES: "Relationships",
        PageKind.MODULES: "Imports",
        PageKind.WORKFLOWS: "Sequence",
        PageKind.GUIDES: "Overview",
        PageKind.FLOWS: "Call sequence",
        PageKind.INFRASTRUCTURE: "Services",
        PageKind.API_CONTRACTS: "Applications",
        PageKind.DEPENDENCIES: "Module graph",
        PageKind.LOAD_ORDER: "Load order",
    }
    for kind in PageKind:
        markdown = f"# Page\n## {canonical[kind]}\nbody\n## Bespoke\ncustom\n"
        page = observe_page_sections(
            markdown,
            f"llm-wiki://{kind.value}",
            kind,
            index_preserved=False,
        )
        assert page.sections[1].ownership is not SectionOwnership.UNKNOWN
        expected_custom = (
            SectionOwnership.SEMANTIC
            if kind is PageKind.GUIDES
            else SectionOwnership.UNKNOWN
        )
        assert page.sections[-1].ownership is expected_custom


def test_mixed_hashes_change_only_for_their_modeled_scope():
    before = """# Entity
## Attributes
| Name | Type | Description |
|---|---|---|
| `value` | `str` | Human meaning |
"""
    structure = before.replace("`str`", "`int`")
    semantics = before.replace("Human meaning", "Reviewed meaning")

    first = observe_page_sections(
        before,
        "llm-wiki://entities/Entity",
        PageKind.ENTITIES,
    ).sections[1]
    structural_change = observe_page_sections(
        structure,
        "llm-wiki://entities/Entity",
        PageKind.ENTITIES,
    ).sections[1]
    semantic_change = observe_page_sections(
        semantics,
        "llm-wiki://entities/Entity",
        PageKind.ENTITIES,
    ).sections[1]

    assert first.exact_hash != structural_change.exact_hash
    assert first.structural_hash != structural_change.structural_hash
    assert first.semantic_hash == structural_change.semantic_hash
    assert first.structural_hash == semantic_change.structural_hash
    assert first.semantic_hash != semantic_change.semantic_hash


def test_mixed_semantic_hash_ignores_generated_duplicate_row_churn():
    before = """# Entity
## Methods
| Method | Signature | Description |
|---|---|---|
| `same` | `same(a)` | Human meaning |
| `other` | `other()` | Other meaning |
"""
    generated_churn = """# Entity
## Methods
| Method | Signature | Description |
|---|---|---|
| `other` | `other()` | Other meaning |
| `same` | `same(b)` | Human meaning |
| `same` | `same(a)` | Human meaning |
"""

    assert table_description_cells(before, "Methods") == (
        table_description_cells(generated_churn, "Methods")
    )
    first = observe_page_sections(
        before,
        "llm-wiki://entities/Entity",
        PageKind.ENTITIES,
    ).sections[1]
    changed = observe_page_sections(
        generated_churn,
        "llm-wiki://entities/Entity",
        PageKind.ENTITIES,
    ).sections[1]

    assert first.semantic_hash == changed.semantic_hash
    assert first.structural_hash != changed.structural_hash


def test_generated_and_semantic_hashes_do_not_cross_domains():
    markdown = """# Flow
## Call sequence
generated
## Behavior
human
## Custom
unknown
"""
    page = observe_page_sections(
        markdown,
        "llm-wiki://flows/example",
        PageKind.FLOWS,
    )
    generated, semantic, unknown = page.sections[1:]
    assert (generated.structural_hash, generated.semantic_hash) == (
        generated.exact_hash,
        None,
    )
    assert (semantic.structural_hash, semantic.semantic_hash) == (
        None,
        semantic.exact_hash,
    )
    assert (unknown.structural_hash, unknown.semantic_hash) == (None, None)


def test_section_extension_sorts_pages_and_preserves_section_order():
    second = observe_page_sections(
        "# B\n## Description\nB\n",
        "llm-wiki://modules/b",
        PageKind.MODULES,
    )
    first = observe_page_sections(
        "# A\n## Description\nA\n",
        "llm-wiki://modules/a",
        PageKind.MODULES,
    )
    extension = section_ownership_extension([second, first])
    payload = extension[SECTION_OWNERSHIP_EXTENSION_KEY]

    assert isinstance(payload, dict)
    assert payload["schema_version"] == SECTION_OWNERSHIP_SCHEMA_VERSION
    assert [page["page_locator"] for page in payload["pages"]] == [
        "llm-wiki://modules/a",
        "llm-wiki://modules/b",
    ]
    assert [section["ordinal"] for section in payload["pages"][0]["sections"]] == [
        0,
        1,
    ]
    assert payload["pages"][0]["sections"][1]["parent_locator"] == (
        payload["pages"][0]["sections"][0]["locator"]
    )


def test_sectionless_page_gets_a_preamble_observation():
    page = observe_page_sections(
        "Semantic guide without headings.\r\n",
        "llm-wiki://guides/plain",
        PageKind.GUIDES,
    )
    assert len(page.sections) == 1
    assert page.sections[0].title is None
    assert page.sections[0].level == 0
    assert page.sections[0].ownership is SectionOwnership.SEMANTIC
    assert page.sections[0].semantic_hash == page.sections[0].exact_hash


def test_persisted_section_contract_rejects_reorder_scope_and_snapshot_mismatch():
    observed = observe_page_sections(
        "# Module\n## Description\nHuman\n## Imports\nGenerated\n",
        "llm-wiki://modules/a",
        PageKind.MODULES,
    )
    payload = section_ownership_extension([observed])[
        SECTION_OWNERSHIP_EXTENSION_KEY
    ]
    concepts = {
        observed.page_locator: (
            PageKind.MODULES,
            observed.source_hash,
        )
    }
    assert validate_section_ownership(payload, concepts=concepts) == payload

    reordered = deepcopy(payload)
    assert isinstance(reordered, dict)
    reordered["pages"][0]["sections"][1:] = reversed(
        reordered["pages"][0]["sections"][1:]
    )
    for index, section in enumerate(reordered["pages"][0]["sections"]):
        section["ordinal"] = index
    with pytest.raises(SectionOwnershipError, match="ordering_hash"):
        validate_section_ownership(reordered, concepts=concepts)

    wrong_scope = deepcopy(payload)
    assert isinstance(wrong_scope, dict)
    semantic = wrong_scope["pages"][0]["sections"][1]
    semantic["structural_hash"] = semantic["exact_hash"]
    with pytest.raises(SectionOwnershipError, match="hash scopes"):
        validate_section_ownership(wrong_scope, concepts=concepts)

    with pytest.raises(SectionOwnershipError, match="concept page hash"):
        validate_section_ownership(
            payload,
            concepts={
                observed.page_locator: (
                    PageKind.MODULES,
                    "sha256:" + ("f" * 64),
                )
            },
        )


def test_persisted_section_contract_enforces_conservative_page_policy():
    observed = observe_page_sections(
        "# Module\n## Custom\nHuman text\n",
        "llm-wiki://modules/a",
        PageKind.MODULES,
    )
    payload = section_ownership_extension([observed])[
        SECTION_OWNERSHIP_EXTENSION_KEY
    ]
    assert isinstance(payload, dict)
    custom = payload["pages"][0]["sections"][1]
    assert custom["ownership"] == "unknown"

    custom["ownership"] = "semantic"
    custom["semantic_hash"] = custom["exact_hash"]

    with pytest.raises(SectionOwnershipError, match="conservative section policy"):
        validate_section_ownership(
            payload,
            concepts={
                observed.page_locator: (
                    PageKind.MODULES,
                    observed.source_hash,
                )
            },
        )


def test_service_merge_preserves_current_duplicate_row_behavior():
    existing = """# Entity
## Description
Human description.
## Methods
| Method | Signature | Description |
|---|---|---|
| `same` | `same(a)` | First human |
| `same` | `same(b)` | Second human |
"""
    generated = """# Entity
## Description
Generated description.
## Methods
| Method | Signature | Description |
|---|---|---|
| `same` | `same(x)` | Generated first |
| `same` | `same(y)` | Generated second |
"""
    merged = merge_entity_semantics(existing, generated)

    assert merged.preserved == 3
    assert merged.text.count("Second human") == 2
    assert "First human" not in merged.text
    assert "Human description." in merged.text


def test_rows_with_one_name_keep_their_own_descriptions():
    page = (
        "# Value\n\n## Description\n\nA value.\n\n## Methods\n\n| Method | Signature | Description |\n|---|---|---|\n"
        "| `from` | `(a)` | From a. |\n| `from` | `(b)` | From b. |\n| `from` | `(c)` | — |\n"
    )
    # Version 6.5.0 recorded nothing for a name whose last row has no description.
    recorded = {"description": "A value.", "methods": {}}
    assert merge_entity_semantics(page, page, recorded).text == page
    edited = page.replace("From b.", "By hand.")
    assert merge_entity_semantics(edited, page, recorded).text.count("By hand.") == 3


def test_generated_section_replacement_is_surgical_and_newline_compatible():
    existing = "# Entity\n\n## Relationships\n\nOld.\n\n## Custom\n\nKeep.\n"
    generated = "# Entity\n\n## Relationships\n\nNew.\n"
    assert replace_generated_section(existing, generated, "Relationships") == (
        "# Entity\n\n## Relationships\n\nNew.\n\n## Custom\n\nKeep.\n"
    )


@pytest.mark.parametrize('kind', [PageKind.ENTITIES, PageKind.MODULES])
def test_only_explicitly_marked_overload_sections_are_generated(kind):
    text = '''# Example

## Overloads

Authored guidance belongs to the user.

## Overloads <!-- llm-wiki-generated:overloads -->

| Method | Line | Signature |
|---|---|---|
| read | 2 | `(value?: string)` |
'''
    _, pairs = _by_title(text, kind)
    assert ('Overloads', SectionOwnership.UNKNOWN) in pairs
    assert ('Overloads <!-- llm-wiki-generated:overloads -->', SectionOwnership.GENERATED) in pairs


def test_adding_overloads_keeps_authored_implementation_description():
    from llm_wiki_cli.services.bootstrap_runtime import _generate_module_md
    before = {'name': 'read', 'line': 3, 'params': [{'name': 'value', 'type': 'unknown'}]}
    old = _generate_module_md('types.ts', {'classes': [], 'functions': [before]})
    old = old.replace('| `read` | `(value: unknown)` | — | — |', '| `read` | `(value: unknown)` | — | AUTHORED meaning |')
    current = deepcopy(before)
    current['overloads'] = [{'name': 'read', 'line': 2, 'params': [{'name': 'value', 'type': 'string'}]}]
    generated = _generate_module_md('types.ts', {'classes': [], 'functions': [current]})
    merged = merge_module_semantics(old, generated)
    assert '| `read` | 3 | `(value: unknown)` | — | AUTHORED meaning |' in merged.text
    assert '| `read` | 2 | `(value: string)` |' in merged.text


@pytest.mark.parametrize('merge', ['entity', 'module'])
def test_unmarked_overload_guidance_survives_regeneration_and_removal(merge):
    apply = merge_entity_semantics if merge == 'entity' else merge_module_semantics
    authored = '## Overloads\n\nAUTHORED guidance.\n\n### Details\n\nKeep exact context.\n'
    current = '# Example\n\n## Description\n\nHuman meaning.\n\n' + authored
    generated = '# Example\n\n## Description\n\n_Auto-generated from `Example`._\n\n## Overloads <!-- llm-wiki-generated:overloads -->\n\nGenerated signatures.\n'
    first = apply(current, generated)
    assert authored in first.text and first.text.count('AUTHORED guidance.') == 1
    second = apply(first.text, generated)
    assert second.text == first.text
    assert apply(first.text, first.text).text == first.text
    removed = apply(first.text, '# Example\n\n## Description\n\n_Auto-generated from `Example`._\n')
    assert authored in removed.text
    assert 'llm-wiki-generated:overloads' not in removed.text


def test_semantic_merge_keeps_the_final_newline_after_a_preserved_description() -> None:
    from llm_wiki_engine.section_ownership import merge_entity_semantics

    generated = "# Box\n\n## Description\n\n_Auto-generated._\n\n## Owner\n\nTeam\n"
    existing = generated.replace("_Auto-generated._", "Holds one item.")

    merged = merge_entity_semantics(existing, generated)

    assert merged.preserved == 1
    assert merged.text == existing


_CODE = "Intro.\n\n```python\nx = 1\n# comment\ny = 2\n```\n\nLast words."
_DOCSTRINGS = {
    "heading": "Intro.\n\n# Examples\n\nUse it.",
    "comment in code": _CODE,
    "generated heading": "Intro.\n\n## Functions\n\n| Function | Description |\n|---|---|\n| `run` | In the docstring. |",
    "link": "Intro, see [the guide](guide.md).",
    "title with tildes": "Library\n~~~~~~~\n\nIntro.",
    "indented code": "    # comment\n    code\n\nIntro.",
}


def _module_page(docstring, summary="Run.", **data):
    from llm_wiki_cli.services.bootstrap_runtime import _generate_module_md
    from llm_wiki_engine.sync_manifest import generated_semantics_for_file

    data = {"module_docstring": docstring, "functions": [
        {"name": "run", "args": [], "docstring": summary}, {"name": "stop", "args": [], "docstring": "Stop."},
    ], **data}
    record = generated_semantics_for_file("app.py", data)["module"]
    return normalize_markdown(_generate_module_md("app.py", data)), record


def _merged(existing, before, after, summary="Run.", new_summary="Run."):
    from llm_wiki_cli.services.sync_runtime import _merge_module_semantics

    generated, _ = _module_page(after, new_summary)
    _, record = _module_page(before, summary)
    merged = _merge_module_semantics(existing, generated, record, docstring=after).text
    again = _merge_module_semantics(merged, generated, _module_page(after, new_summary)[1], docstring=after).text
    assert again == merged
    return merged, generated


@pytest.mark.parametrize("before", _DOCSTRINGS)
@pytest.mark.parametrize("after", [*_DOCSTRINGS, "new intro"])
def test_text_from_a_docstring_is_no_hand_edit(before, after):
    old = _DOCSTRINGS[before]
    new = _DOCSTRINGS.get(after, old.replace("Intro", "New text"))
    merged, generated = _merged(_module_page(old)[0], old, new)
    assert merged == generated


@pytest.mark.parametrize("summary", [
    "Get a|b.", "Read [the guide](guide.md).", "Use `a|b` | c.", "Read [the\nguide](guide.md) | x.",
    "Read [the guide](guide\n.md).", "Read [the\nguide](https://example.org).", "An open [bracket | here.",
])
def test_table_cell_from_a_docstring_is_no_hand_edit(summary):
    merged, generated = _merged(_module_page("Shop.", summary)[0], "Shop.", "Shop.", summary, "New summary.")
    assert merged == generated and "New summary." in merged


@pytest.mark.parametrize("before", _DOCSTRINGS)
def test_edited_cell_stays_with_any_docstring(before):
    docstring = _DOCSTRINGS[before]
    page = _module_page(docstring)[0].replace("| Run. |", "| By hand. |")
    merged, _ = _merged(page, docstring, docstring.replace("Intro", "New text"))
    assert merged.count("| By hand. |") == 1 and "New text" in merged


@pytest.mark.parametrize("mine", [
    "By hand.\n\n```sh\n# build\nmake\n## all\nmake all\n```\n\nThe end.", "    # by hand\n    code\n\nThe end.",
])
def test_hand_written_description_keeps_its_code_and_what_follows(mine):
    page = _module_page("Shop.")[0].replace("Shop.", mine)
    merged, generated = _merged(page, "Shop.", "New shop.")
    assert merged == generated.replace("New shop.", mine)


def test_hand_written_text_stays_with_the_heading_of_the_docstring():
    docstring = "Intro.\n\n# Examples\n\nUse it.\n\n# Errors\n\nNone."
    page = _module_page(docstring)[0].replace("Use it.", "Use it by hand.")
    new = docstring.replace("Intro.", "New intro.").replace("None.", "One.")
    assert _merged(page, docstring, new)[0] == _module_page(new)[0].replace("Use it.", "Use it by hand.")
    # The docstring decides which headings the text has.
    gone = new.replace("# Examples", "# Usage")
    assert _merged(page, docstring, gone)[0] == _module_page(gone)[0]
    edited = _module_page(docstring)[0].replace("Intro.", "Mine.")
    assert _merged(edited, docstring, new)[0] == _module_page(new)[0].replace("New intro.", "Mine.")


@pytest.mark.parametrize("mine", [
    "# Shop\n\nIntro.\n\n# Examples\n\nUse it.", "# Examples\n\nUse it.", "# Shop\n\nIntro.", "## Mine\n\nText.",
])
@pytest.mark.parametrize("new", ["New intro.\n\n# Examples\n\nUse it.", "New intro."])
def test_headings_of_somebody_leave_no_gap(mine, new):
    docstring = "Intro.\n\n# Examples\n\nUse it."
    page = _module_page(docstring)[0].replace(docstring, mine)
    assert _merged(page, docstring, new)[0] == _module_page(new)[0]


@pytest.mark.parametrize("own", ["# Mine\n\nText.", "## Mine\n\nText.", "## Mine\n\n```sh\n# build\nmake\n```"])
def test_text_below_a_docstring_heading_stays_behind_a_section_of_somebody(own):
    docstring = "Intro.\n\n# Examples\n\nUse it.\n\n## Functions\n\nCall `run`."
    page = _module_page(docstring)[0].replace("# Examples\n\nUse it.", f"{own}\n\n# Examples\n\nBy hand.")
    page = page.replace("| Run. |", "| By hand. |")
    new = docstring.replace("Intro.", "New intro.")
    assert _merged(page, docstring, new)[0] == (
        _module_page(new)[0].replace("Use it.", "By hand.").replace("| Run. |", "| By hand. |")
    )


@pytest.mark.parametrize("heading", ["## Details", "# Mine\n\nText.", "## Methods\n\nCall `run`."])
@pytest.mark.parametrize("docstring, below", [
    ("First.\n\nSecond.", "Second."), ("First.\n\n# Usage\n\nCall it.\n\nThen stop.", "Then stop."),
    ("First.\n\n# Usage\n\nCall it.\n\nThen stop.\n\n# End\n\nBye.", "Then stop."),
])
def test_heading_in_the_text_of_a_docstring_is_no_edit_of_the_text_above_it(heading, docstring, below):
    page = _module_page(docstring)[0].replace(f"\n{below}\n", f"\n{heading}\n\n{below}\n", 1)
    new = docstring.replace("First.", "New.").replace(below, f"{below} More.")
    assert _merged(page, docstring, new)[0] == _module_page(new)[0]
    # An edit above the heading stays, and the docstring no longer changes this part.
    upper = docstring.partition(f"\n\n{below}")[0].split("\n\n")[-1]
    edited = page.replace(f"\n{upper}\n", "\nMine.\n", 1)
    assert "\nMine.\n" in _merged(edited, docstring, new)[0] and below not in _merged(edited, docstring, new)[0]


def test_text_without_its_end_is_an_edit():
    docstring = "First.\n\nSecond.\n\n# Usage\n\nCall it.\n\nThen stop."
    page = _module_page(docstring)[0].replace("\n\nSecond.", "").replace("\n\nThen stop.", "")
    new = docstring.replace("First.", "New.").replace("Call it.", "Call it now.")
    assert _merged(page, docstring, new)[0] == _module_page("First.\n\n# Usage\n\nCall it.")[0]


def test_table_in_a_docstring_describes_no_generated_row():
    docstring = "Shop.\n\n## Functions\n\n| Function | Description |\n|---|---|\n| `run` | Not this. |"
    page, record = _module_page(docstring, functions=[])
    generated, _ = _module_page(docstring)
    assert merge_module_semantics(page, generated, {"description": docstring}, description=docstring).text == generated


def test_docstring_can_change_the_capitals_of_a_heading():
    old, new = "Text.\n\n# Usage\n\nCall it.", "New.\n\n# USAGE\n\nCall it now."
    page = _module_page(old)[0].replace("Call it.", "By hand.")
    assert _merged(page, old, new)[0] == _module_page(new)[0].replace("# USAGE\n\nCall it now.", "# Usage\n\nBy hand.")


def test_description_can_stand_below_the_tables():
    page, _ = _module_page("Shop.")
    head, description, table = page.partition("## Description\n\nShop.\n\n")
    moved = f"{head}{table.replace('| Run. |', '| By hand. |')}\n{description.rstrip()}\n"
    merged, generated = _merged(moved, "Shop.", "New shop.")
    assert merged == generated.replace("| Run. |", "| By hand. |")


@pytest.mark.parametrize("own", ["## Relationships\n\nIt belongs to a shop.", "## Relationships\n\n- **owner**: the shop"])
def test_new_relationships_do_not_replace_a_section_of_somebody(own):
    comment = "<!-- Auto-generated relationship summary. Do not edit by hand. -->"
    page = f"# Item\n\n## Description\n\nText.\n\n{own}\n\n## Relationships\n\n{comment}\nOld.\n"
    new = f"# Item\n\n## Description\n\nText.\n\n## Relationships\n\n{comment}\nNew.\n"
    assert replace_generated_section(page, new, "Relationships") == page.replace("Old.", "New.")


@pytest.mark.parametrize("before, after", [("Intro.\n\nMore.", "Intro.\n\n\nMore."), ("Intro.", "Intro.  "), ("## A", "\n## A\n")])
def test_spaces_and_blank_lines_are_no_edit(before, after):
    docstring = "Intro.\n\nMore.\n\n## A\n\nText."
    page = _module_page(docstring)[0]
    assert before in page
    assert _merged(page.replace(before, after, 1), docstring, "New.\n\n## A\n\nOther.")[0] == (
        _module_page("New.\n\n## A\n\nOther.")[0]
    )


def test_edit_in_a_repeated_table_stays():
    page, _ = _module_page("Shop.")
    table = page[page.index("## Functions"):].rstrip()
    copies = page.replace("| Stop. |", "| First. |") + f"\n{table}\n\n" + table.replace("| Run. |", "| Mine. |") + "\n"
    merged, generated = _merged(copies, "Shop.", "New shop.")
    assert merged == generated.replace("| Run. |", "| Mine. |").replace("| Stop. |", "| First. |")


def test_text_below_a_docstring_heading_stays_when_a_section_with_its_name_appears():
    docstring = "Intro.\n\n## Imports\n\nLoads nothing."
    page = _module_page(docstring)[0].replace("Loads nothing.", "By hand.")
    generated, _ = _module_page(docstring, imports=[{"module": "os", "name": "path"}])
    assert generated.count("## Imports") == 2
    merged = merge_module_semantics(page, generated, {"description": docstring}, description=docstring).text
    assert merged == generated.replace("Loads nothing.", "By hand.")


def test_docstring_that_an_early_release_wrote_with_its_links_is_no_hand_edit():
    docstring = _DOCSTRINGS["link"]
    page, _ = _module_page(docstring)
    early = page.replace("Intro, see the guide (`guide.md`).", docstring)
    assert early != page
    merged, generated = _merged(early, docstring, "New text.")
    assert merged == generated


@pytest.mark.parametrize("block", ["```sh\nmake", "```sh\n# build\nmake\n## all\nmake all", "~~~\n## Functions x"])
def test_open_code_block_in_a_hand_written_description_hides_no_section(block):
    page = _module_page("Shop.")[0].replace("Shop.", f"By hand.\n\n{block}")
    merged, generated = _merged(page, "Shop.", "New shop.")
    assert merged == generated.replace("New shop.", f"By hand.\n\n{block}\n{block[:3]}")


@pytest.mark.parametrize("recorded, named", [(False, False), (True, False), (False, True)])
def test_caller_that_names_no_docstring_or_record_keeps_only_the_first_text(recorded, named):
    before, after = "Shop.\n\n# Examples\n\nUse it.", "New shop.\n\n# Examples\n\nUse it twice."
    page = _module_page(before)[0].replace("Use it.", "By hand.")
    generated = _module_page(after)[0]
    merged = merge_module_semantics(
        page, generated, {"description": before} if recorded else None, description=after if named else None,
    )
    assert merged.text == (generated if recorded else generated.replace("New shop.", "Shop."))


def _class_page(docstring, *attributes, **data):
    from llm_wiki_cli.services.bootstrap_runtime import _generate_entity_md
    from llm_wiki_engine.sync_manifest import generated_semantics_for_file

    data = {"name": "Shop", "line": 1, "bases": [], "docstring": docstring, "attributes": [
        {"name": name, "type": "int", "line": 2, "description": text} for name, text in attributes
    ], "methods": [{"name": "run", "args": [], "docstring": "Run."}], **data}
    record = generated_semantics_for_file("app.py", {"classes": [data]})["entities"]["Shop"]
    return normalize_markdown(_generate_entity_md(data, "app.py", {}, "app")), record


def _merged_class(existing, before, after, *attributes):
    from llm_wiki_cli.services.sync_runtime import _merge_entity_semantics

    generated, _ = _class_page(after, *attributes)
    return _merge_entity_semantics(existing, generated, before[1], docstring=after).text, generated


@pytest.mark.parametrize("text", ["Left | right.", "Left or right."])
def test_attribute_description_from_the_source_is_no_hand_edit(text):
    before = _class_page("Shop.", ("size", text))
    merged, generated = _merged_class(before[0], before, "Shop.", ("size", "New."))
    assert merged == generated and "| New. |" in merged


def test_section_of_a_class_changes_its_form_below_a_replaced_docstring():
    docstring = "Shop.\n\n## Attributes\n\nSee below."
    before = _class_page(docstring)
    assert "\n*No annotated attributes found.*\n" in before[0]
    merged, generated = _merged_class(before[0].replace(docstring, "Mine."), before, docstring, ("size", "Size."))
    assert merged == generated.replace("Shop.\n\n", "Mine.\n\n", 1)


@pytest.mark.parametrize("own", ["## Functions", "## Imports", "## Local dependency map"])
def test_section_of_the_other_page_kind_does_not_end_a_description(own):
    docstring = "Shop.\n\n## Usage\n\nRun it."
    before = _class_page(docstring)
    page = before[0].replace("## Usage\n\nRun it.", f"{own}\n\nMine.\n\n## Usage\n\nBy hand.")
    merged, generated = _merged_class(page, before, docstring.replace("Shop.", "New shop."))
    assert merged == generated.replace("Run it.", "By hand.")


def test_page_that_already_shows_the_new_docstring_keeps_its_table_out_of_the_generated_one():
    # After a Git merge, the pages can be newer than the record.
    new = "New.\n\n## Functions\n\n| Function | Description |\n|---|---|\n| `run` | Not this. |"
    merged, generated = _merged(_module_page(new)[0], "Shop.", new)
    assert merged == generated


def test_generated_section_is_replaced_below_a_docstring_with_its_heading():
    docstring = "Text.\n\n## Relationships\n\nWritten in the source."
    page = "# Item\n\n## Description\n\n{}\n\n## Relationships\n\n{}\n"
    assert replace_generated_section(
        page.format(docstring, "Old."), page.format(docstring, "New."), "Relationships",
    ) == page.format(docstring, "New.")
    # A person has removed the text from the docstring.
    assert replace_generated_section(
        page.format("Mine.", "Old."), page.format(docstring, "New."), "Relationships",
    ) == page.format("Mine.", "New.")
    assert replace_generated_section("# Item\n", page.format("Text.", "New."), "Relationships") == "# Item\n"

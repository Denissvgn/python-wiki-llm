"""Structural comparisons use the rendered projection, never a sync receipt."""

import pytest
from markdown_it import MarkdownIt

from llm_wiki_cli.services.bootstrap_runtime import _generate_entity_md, _generate_index_md, _generate_module_md
from llm_wiki_cli.services.domain_pack import CODE_DOCS_PACK, using_pack
from llm_wiki_cli.services.drift_comparison import PageComparison, compare_page, described_row
from llm_wiki_cli.services.sync_generated_sections import repair_source_sections
from llm_wiki_engine.markdown_sections import GENERATED_OVERLOADS_HEADING, normalize_markdown
from llm_wiki_engine.section_ownership import merge_entity_semantics
from llm_wiki_engine.wiki_surface import PageKind, mcp_uri

_LOCATOR = mcp_uri(PageKind.MODULES, "app")
_INTRO = "# app Module\n\n**Path:** `app.py`\n\n## Description\n\nOverview\n\n"
_IMPORTS = "## Imports\n\n| Source | Symbols |\n|---|---|\n| `models` | `Item` |\n\n"
_CLASS = ("## Classes\n\n| Class | Line | Bases | Description |\n|---|---|---|---|\n"
          "| [Item](../entities/Item.md) | 9 | `Base` | — |\n\n")
_MODULE = _INTRO + _IMPORTS + _CLASS
_CLEAN = PageComparison((), ())


def _compared(actual: str | None, expected: str = _MODULE) -> PageComparison:
    return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=expected, actual=actual)


def test_touched_but_stale_signature_survives_prose_edits_and_clears_after_sync_repair():
    with using_pack(CODE_DOCS_PACK):
        expected = _generate_module_md("app.py", {
            "functions": [{"name": "find", "return_type": "int", "docstring": "Default."}],
        })
    stale = expected.replace("-> int", "-> str")
    edited = stale.replace("Default.", r"Human \| `a|b`").replace(
        "_Auto-generated from `app.py`._", "Human description.\n\n### Examples\n\n```\n## Functions\n```",
    ) + "\n## Additional notes\n\nEdited.\n"
    result = _compared(stale, expected)
    assert result == _compared(edited, expected)
    assert not result.limitations
    difference, = result.differences
    assert difference.heading_path == ("app Module", "Functions")
    assert difference.locator.startswith(_LOCATOR + "#section/")
    assert difference.reason == "stale-section"
    assert difference.expected_hash != difference.actual_hash

    repaired = repair_source_sections(edited, expected, PageKind.MODULES, "modules/app.md")
    assert r"Human \| `a|b`" in repaired and "Human description." in repaired and "Edited." in repaired
    assert _compared(repaired, expected) == _CLEAN


def test_missing_page_digest_ignores_only_authored_content_and_source_coordinates():
    changed = _MODULE.replace("Overview", "Custom").replace("| 9 |", "| 77 |").replace("—", "Personal")
    changed = changed.replace("\n", "\r\n")
    assert _compared(changed) == _CLEAN
    missing = _compared(None)
    assert missing == _compared(None, changed)
    item, = missing.differences
    assert item.reason == "missing-page" and item.locator == _LOCATOR
    assert not item.heading_path and item.actual_hash is None and item.expected_hash
    for target in ("app.py", "Base", "Item.md", "models"):
        assert missing != _compared(None, _MODULE.replace(target, "other"))


@pytest.mark.parametrize(("actual", "reason"), [
    (_MODULE.replace("app.py", "other.py"), "stale-header"),
    (_MODULE.replace("Item.md", "old.md"), "stale-section"),
    (_MODULE.replace("Classes", "CLASSES"), "stale-section"),
    (_MODULE.replace("Classes", "Old classes"), "missing-section"),
    (_MODULE.replace("## Classes", "### Classes"), "missing-section"),
    (_MODULE + "## Module Signals\n\nLegacy.", "obsolete-section"),
    (_INTRO + _CLASS + _IMPORTS, "reordered-sections"),
    (_MODULE.replace(" 9 ", " `other` "), "stale-section"),
    (_MODULE.replace("| `Base` |", "| `Base:99` |"), "stale-section"),
])
def test_unfulfilled_obligations(actual, reason):
    assert reason in {difference.reason for difference in _compared(actual).differences}


@pytest.mark.parametrize("extra", [
    "## classes\n\nOther\n", "## Classes\n\nOther\n", "# Second title\n\n" + _CLASS,
])
def test_ambiguous_repeated_ownership_keeps_an_independent_discrepancy(extra):
    result = _compared(_MODULE.replace("models", "wrong") + extra)
    assert result.limitations
    assert {s.reason for s in result.differences} == {"duplicate-section", "stale-section"}


@pytest.mark.parametrize("actual", [
    _MODULE.replace("— |", "— | extra |"),
    _MODULE.replace("Bases", "Description"),
    _MODULE.replace("[Item]", "[Old]").replace("—", "Authored"),
])
def test_mixed_ambiguity_is_explicit_and_never_masks_structural_changes(actual):
    result = _compared(actual)
    assert result.limitations and result.differences


@pytest.mark.parametrize("row", [
    "| [Item](../entities/Item.md) | 9 | `Base` | authored |", "| [Item](../entities/Other.md) | 9 | `Base` | — |",
])
def test_repeated_row_is_a_plain_difference_while_its_name_keeps_a_row(row):
    result = _compared(_MODULE.rstrip() + f"\n{row}\n")
    assert result.differences and not result.limitations


def test_only_a_description_that_nobody_generated_needs_a_person():
    documented = _MODULE.replace("— |", "Holds one item. |")
    without = _INTRO + _IMPORTS
    unknown = _compared(documented, without)
    assert unknown.differences and unknown.limitations == ("A sync would drop the edited Description cell of a row: Item",)

    def check(**basis) -> PageComparison:
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=without, actual=documented, **basis)

    # The accepted source or an earlier sync wrote the same text.
    for basis in ({"previous": documented}, {"recorded": {described_row("`Item`", "Holds one  item.")}}):
        assert check(**basis).differences == unknown.differences and not check(**basis).limitations
    assert check(previous=documented.replace("one", "an")).limitations == unknown.limitations
    renamed = compare_page(kind=PageKind.MODULES, locator=_LOCATOR, previous=documented, expected=without,
                           actual=without + "\n## My classes\n\n" + documented.split("## Classes\n\n")[1])
    assert renamed.differences and not renamed.limitations


def test_description_section_can_keep_a_retired_row():
    documented = _MODULE.replace("— |", "Holds one item. |")
    table = documented.split("## Classes\n\n")[1]
    without = _INTRO + _IMPORTS

    def check(actual):
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=without, previous=documented, actual=actual)

    assert check(without.replace("Overview", "Former classes:\n\n" + table)) == _CLEAN
    assert check(without + "## Former classes\n\n" + table).differences
    # A sync keeps only the first section with this heading.
    assert check(without + "## Description\n\n" + table).differences


@pytest.mark.parametrize("prose", ["# Examples\n\nText.", "## Classes\n\n| Class | Description |\n|---|---|\n| x | y |",
                                   "# Notes\n\n## Classes\n\n- item"])
def test_headings_in_a_docstring_do_not_hide_the_generated_sections(prose):
    expected = _MODULE.replace("Overview\n", "Overview\n\n" + prose + "\n")
    assert _compared(expected, expected) == _CLEAN
    stale = _compared(expected.replace("[Item]", "[Old]"), expected)
    assert stale.differences and not stale.limitations
    assert _compared(expected.replace("## Imports", "## Other"), expected).differences
    # After an edit of the docstring, the page still contains the old heading.
    edited = compare_page(kind=PageKind.MODULES, locator=_LOCATOR, previous=expected, expected=_MODULE, actual=expected)
    assert not edited.limitations and bool(edited.differences) == ("## Classes" in prose)


def test_retired_row_below_a_second_title_is_still_found():
    previous = _INTRO + "## Functions\n\n" + _TABLE_HEADER + _ESCAPED_ROW
    moved = _INTRO + _IMPORTS + "\n# Appendix\n\n" + _TABLE_HEADER + _ESCAPED_ROW
    result = compare_page(kind=PageKind.MODULES, locator=_LOCATOR, previous=previous, previous_actual=previous,
                          expected=_INTRO + _IMPORTS, actual=moved)
    item, = result.differences
    assert item.reason == "obsolete-section" and item.heading_path[-1] == "Functions"


def test_retired_section_with_unmatched_authored_cells():
    result = _compared(_MODULE.replace("—", "Keep this"), _INTRO + _IMPORTS)
    assert result.limitations
    retired, = result.differences
    assert retired.reason == "obsolete-section" and retired.expected_hash is None
    assert retired.actual_hash
    assert not _compared(_MODULE, _INTRO + _IMPORTS).limitations


def test_forged_markers_and_comment_hidden_headings_are_untrusted():
    expected = _MODULE + f"## {GENERATED_OVERLOADS_HEADING}\n\nSignatures.\n"
    altered = expected.replace("generated:overloads", "generated:fake")
    result = _compared(altered, expected)
    assert result.limitations and result.differences[0].reason == "missing-section"
    hidden = _MODULE.replace("Overview", "Overview\n<!--")
    assert _compared(hidden).limitations
    assert _compared(_MODULE + "## Imports <!-- other -->\n").limitations
    assert _compared(_MODULE + "## Overloads\n\nAuthor's guidance.\n") == _CLEAN


def test_only_index_headings_can_be_excluded():
    ignored = frozenset({"guides", "imports"})
    with using_pack(CODE_DOCS_PACK):
        expected = _generate_index_md([], [{"name": "app", "path": "app.py"}])
    actual = expected.replace("`app.py`", "Updated summary") + "## Guides\n\n- Example\n"

    def check(index: str) -> PageComparison:
        return compare_page(kind=PageKind.INDEX, locator=mcp_uri(PageKind.INDEX),
                            expected=expected, actual=index, excluded_headings=ignored)

    assert check(actual) == _CLEAN
    assert check(actual.replace("app.md", "stale.md")).differences
    assert compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=_MODULE,
                        actual=_INTRO + _CLASS, excluded_headings=ignored).differences


@pytest.mark.parametrize(("kind", "header", "section", "semantic", "literal"), [
    (PageKind.ENTITIES, "**Location:** `app.py:11`\n**Module:** [app](../modules/app.md)",
     "## Relationships\n\n### Bases\n\n- [Base](Base.md)", "Description", "Base.md"),
    (PageKind.FLOWS, "**Entry point:** `app` (`api`)\n**Source:** [app](../modules/app.md)",
     "## Data flow\n\n### Call data\n\n| Line | Call |\n|---|---|\n| 11 | `http:45` |", "Behavior", "http:45"),
    (PageKind.WORKFLOWS, "**Entry point:** `app.start`\n**Modules involved:** [app](../modules/app.md)",
     "## Sequence\n\n1. `app.run`", "Behavior", "app.run"),
    (PageKind.API_CONTRACTS, "**Authority:** OpenAPI 3 from `app.yaml`",
     "## Applications\n\n| Binding | Source |\n|---|---|\n| `api` | `app.py:11` |\n\n"
     "## GET /items:45\n\n### Parameters\n\nRequired", "Notes", "items:45"),
    (PageKind.LOAD_ORDER, "Generated", "## Load order\n\n1. [app](modules/app.md)", "Notes", "app.md"),
    (PageKind.DEPENDENCIES, "Generated", "## Cycles\n\n- [app](modules/app.md)", "Notes", "app.md"),
])
def test_generated_views_check_header_descendants_and_links(kind, header, section, semantic, literal):
    expected = f"# Title\n\n{header}\n\n{section}\n\n## {semantic}\n\nNotes\n"
    locator = mcp_uri(kind, "Title" if kind in (PageKind.ENTITIES, PageKind.FLOWS, PageKind.WORKFLOWS) else None)

    def check(actual):
        return compare_page(kind=kind, locator=locator, expected=expected, actual=actual)

    edited = expected.replace("11", "99").replace("\nNotes\n", "\nHuman\n\n### Detail\n")
    assert check(edited) == _CLEAN
    assert check(edited.replace(literal, "wrong")).differences
    assert check(edited.replace(header.split(":")[0], "Other", 1)).differences[0].reason == "stale-header"


def test_source_proven_repeated_names_keep_all_rows_and_any_description():
    overloaded = _INTRO + (
        "## Functions\n\n| Function | Signature | Description |\n|---|---|---|\n"
        "| `get` | `(x: int)` | — |\n| `get` | `(x: str)` | — |\n"
    )
    assert _compared(overloaded, overloaded) == _CLEAN
    changed = _compared(overloaded.replace("x: str", "x: float"), overloaded)
    assert changed.differences and not changed.limitations
    # A sync merges descriptions by name, so this one keeps its row.
    assert _compared(overloaded.replace("—", "Personal", 1), overloaded) == _CLEAN


def test_indented_rows_cannot_be_treated_as_an_intact_description_table():
    edited = _MODULE.replace("| [Item]", "    | [Item]")
    assert _compared(edited).limitations


def test_openapi_spec_hash_is_not_a_structural_obligation_but_the_authority_path_is():
    rendered = ("# API contracts\n\n**Authority:** OpenAPI 3 from `openapi.json`\n"
                f"**Source hash:** `{'a' * 64}`\n\n## Operations\n\nNo routes.\n")
    moved = rendered.replace("a" * 64, "b" * 64)

    def check(actual):
        return compare_page(kind=PageKind.API_CONTRACTS, locator=mcp_uri(PageKind.API_CONTRACTS),
                            expected=rendered, actual=actual)

    assert check(moved) == _CLEAN
    assert check(moved.replace("openapi.json", "other.json")).differences


def test_unresolved_import_line_shift_preserves_reason_and_scope():
    unresolved = _MODULE.replace("`models` | `Item`", "Unresolved `dynamic` | — (line 42; deferred)")
    moved = unresolved.replace("line 42", "line 45")
    assert _compared(moved, unresolved) == _CLEAN
    assert _compared(moved.replace("; deferred", ""), unresolved).differences
    assert _compared(moved.replace("dynamic", "invalid"), unresolved).differences


def test_module_with_only_a_path_still_requires_the_header_and_checks_retired_entries():
    assert _compared(_INTRO.replace("Overview", "Authored"), _INTRO) == _CLEAN
    changed = _compared(_INTRO.replace("app.py", "other.py"), _INTRO)
    assert changed.differences[0].reason == "stale-header"
    assert _compared(_MODULE, _INTRO).differences[0].reason == "obsolete-section"


def test_unique_edit_does_not_invalidate_unrelated_source_proven_repeated_names():
    mixed = _INTRO + (
        "## Functions\n\n| Function | Signature | Description |\n|---|---|---|\n"
        "| `get` | `(x: int)` | Integer |\n| `get` | `(x: str)` | String |\n"
        "| `put` | `()` | Default |\n"
    )
    assert _compared(mixed.replace("Default", "Hand-written"), mixed) == _CLEAN


def test_generated_index_aliases_stay_with_their_targets_across_excluded_sections():
    with using_pack(CODE_DOCS_PACK):
        def index(**options):
            return _generate_index_md([], [{"name": "app"}], flow_entries=[{"id": "api-run"}],
                                      api_contracts_present=True, **options)
        expected = index()
        actual = index(guide_entries=[{"name": "guide"}], infra_entries=[{"name": "config"}])

    def check(text: str):
        return compare_page(kind=PageKind.INDEX, locator=mcp_uri(PageKind.INDEX),
                            expected=expected, actual=text,
                            excluded_headings=frozenset({"Surface Overview", "Guides", "Infrastructure"}))

    assert check(actual) == _CLEAN
    for anchor in ("user-flows", "api-contracts"):
        assert check(actual.replace(f'id="{anchor}"', 'id="forged"')).differences


def test_retired_function_table_cannot_be_hidden_by_renaming_its_heading():
    with using_pack(CODE_DOCS_PACK):
        previous = _generate_module_md("app.py", {
            "functions": [{"name": "weight", "return_type": "int"}],
        })
        expected = _generate_module_md("app.py", {})

    def check(actual):
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=expected,
                            previous=previous, actual=actual)

    renamed = previous.replace("## Functions", "## Available functions")
    retired = check(previous)
    assert retired == check(renamed)
    item, = retired.differences
    assert item.reason == "obsolete-section" and item.heading_path[-1] == "Functions"
    assert not retired.limitations
    assert check(expected) == _CLEAN
    assert check(expected + "\n## Available functions\n\nSee the release notes.") == _CLEAN
    assert check(renamed.replace("weight", "unrelated")) == _CLEAN


def test_retired_body_masks_line_numbers_and_descriptions_without_claiming_unrelated_prose():
    expected = _INTRO + _IMPORTS

    def check(actual):
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=expected,
                            previous=_MODULE, actual=actual)

    renamed = _MODULE.replace("## Classes", "## Our classes").replace("| 9 |", "| 93 |")
    assert check(renamed) == check(_MODULE)
    edited = check(renamed.replace("—", "Keep my notes"))
    assert edited.differences == check(_MODULE).differences
    assert edited.limitations
    assert check(renamed.replace("Item.md", "Example.md")) == _CLEAN
    assert check(expected + "\n## Guidance\n\n```md\n" + _CLASS + "```\n") == _CLEAN
    assert check(_MODULE + "## Secondary\n\n" + _CLASS.partition("\n\n")[2]).limitations


def test_unattributable_renamed_retirement_keeps_independent_drift():
    expected = "# Dependencies\n\n## Module graph\n\nGraph\n\n"
    links = "- [app](modules/app.md)\n\n"
    result = compare_page(kind=PageKind.DEPENDENCIES, locator=mcp_uri(PageKind.DEPENDENCIES),
                          previous=expected + "## Cycles\n\n" + links + "## Fan-in / Fan-out\n\n" + links,
                          expected=expected, actual=expected.replace("Graph", "Old") + "## History\n\n" + links)
    # A sync keeps nothing of this page but its notes, whoever wrote the history.
    assert not result.limitations
    assert [(row.heading_path[-1], row.reason) for row in result.differences] == [
        ("History", "obsolete-section"), ("Module graph", "stale-section"),
    ]


@pytest.mark.parametrize("fence", ["```", "~~~~", " ````"])
def test_html_examples_in_authored_fences_do_not_hide_generated_headings(fence):
    example = f"An example.\n\n{fence}html\n<!--\n## Imports\n{fence}\n"
    assert _compared(_MODULE.replace("Overview", example)) == _CLEAN
    hidden = _MODULE.replace("Overview", example + "\n<!--\n")
    assert "Generated heading inside an HTML comment" in _compared(hidden).limitations
    assert "Generated heading inside an HTML comment" in _compared(hidden + "-->\n").limitations


def test_inline_code_example_is_not_a_comment_but_a_real_hidden_heading_remains_unsafe():
    edited = _MODULE.replace("Overview", "The template uses `<!--` to start a comment.")
    assert _compared(edited) == _CLEAN
    assert _compared(edited.replace("comment.", "comment.\n\n<!--")).limitations


@pytest.mark.parametrize("prior_source", [_MODULE, _INTRO + _IMPORTS])
def test_renamed_obsolete_table_retains_canonical_debt_amid_new_prose(prior_source):
    expected = _INTRO + _IMPORTS
    retired = _compared(_MODULE, expected)
    alias = _CLASS.replace("## Classes", "## Earlier classes\n\nRead below.").replace(" 9 ", " 92 ")
    alias += "An editorial note.\n\n| Human | Notes |\n|---|---|\n| A | B |\n"

    def check(text: str):
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=expected,
                            previous=prior_source, previous_actual=_MODULE, actual=text)

    assert check(expected + alias) == retired
    assert check(expected + alias.replace("—", "Personal")).limitations
    assert check(expected + alias.replace("Item.md", "Example.md")) == _CLEAN
    assert check(expected) == _CLEAN


def test_preexisting_example_is_not_a_retained_generated_table_or_a_waiver_for_new_copies():
    expected = _INTRO + _IMPORTS
    example = _CLASS.replace("## Classes", "## Legacy format example")
    original = _MODULE + example

    def check(text: str):
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=expected,
                            previous=_MODULE, previous_actual=original, actual=text)

    assert check(expected + example) == _CLEAN
    assert check(expected + example.replace("—", "My example") + "New note.\n") == _CLEAN
    assert check(original) == _compared(_MODULE, expected)
    assert check(expected + example + _CLASS.partition("\n\n")[2]) == _compared(_MODULE, expected)
    assert check(expected + example + example) == _compared(_MODULE, expected)


def test_matching_only_part_of_a_multitable_retirement_is_incomplete():
    expected = _INTRO + _IMPORTS
    first = "| Name | Version |\n|---|---|\n| One | 1 |\n\n"
    second = first.replace("One", "Two")
    previous = expected + "## Module Signals\n\n### Python\n\n" + first + "### Node\n\n" + second

    def check(text: str):
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR,
                            previous=previous, previous_actual=previous, expected=expected, actual=text)

    assert check(expected + "## History\n\n" + first).limitations
    assert check(expected + "## History\n\n" + first + second) == check(previous)


@pytest.mark.parametrize("keep_one", [False, True])
def test_retired_row_survives_partial_table_and_live_heading_with_updated_metadata(keep_one):
    columns = "| Function | Line | Signature | Description |\n|---|---|---|---|\n"
    active = "| `net` | 11 | `(x: float)` | — |\n"
    removed = "| `gross` | 20 | `(x: int)` | — |\n"
    previous = _INTRO + "## Functions\n\n" + columns + active + removed
    expected = _INTRO + ("## Functions\n\n" + columns + active if keep_one else "")
    custom = "\n## Available functions\n\n" + columns
    stale = expected + custom + (active if keep_one else "") + removed

    def check(actual, prior=previous, baseline=previous):
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=expected,
                            previous=prior, previous_actual=baseline, actual=actual)

    assert check(expected) == _CLEAN
    if keep_one:
        assert check(expected + custom + active) == _CLEAN
        missing, = check(_INTRO + custom + active + removed).differences
        assert missing.reason == "missing-section" and missing.heading_path[-1] == "Functions"
    result = check(stale)
    assert not result.limitations
    item, = result.differences
    assert item.reason == "obsolete-row" and item.heading_path == ("app Module", "Functions")
    assert item.actual_hash and item.expected_hash is None
    assert check(stale, prior=expected) == result
    assert check(stale.replace("20", "52") + "\nOperator notes.\n") == result
    assert check(stale.replace("`(x: int)`", "`(x: str)`")) == _CLEAN
    assert check(stale.replace("Available functions\n\n| Function", "Available functions\n\n| Example")) == _CLEAN
    assert check(expected + "\n## Available functions\n\n```md\n" + columns + removed + "```\n") == _CLEAN
    edited = check(stale.replace(removed, removed.replace("—", "Personal note")))
    assert edited.differences == result.differences and edited.limitations

    documented = previous + custom + removed
    example = expected + custom.replace("Available functions", "Older interface") + removed
    assert check(example.replace("—", "Old example"), baseline=documented) == _CLEAN
    assert check(example + removed, baseline=documented) == result


def test_retired_workflow_link_with_surrounding_editorial_prose_and_accepted_example():
    with using_pack(CODE_DOCS_PACK):
        previous = _generate_index_md([], [], workflow_entries=[{"name": "launch", "entry": "app.launch"}])
        expected = _generate_index_md([], [])
    link = next(line for line in previous.splitlines() if "(workflows/launch.md)" in line)
    alias = f"\n## Available workflows\n\nNotes.\n\n{link}\n\nAn editorial note.\n"

    def check(actual, baseline=previous):
        return compare_page(kind=PageKind.INDEX, locator=mcp_uri(PageKind.INDEX), expected=expected,
                            previous=previous, previous_actual=baseline, actual=actual)

    assert check(expected) == _CLEAN
    retired = check(expected + alias)
    item, = retired.differences
    assert item.heading_path[-1] == "Workflows" and item.reason == "obsolete-section"
    assert not retired.limitations
    assert check(expected + alias.replace("Available workflows", "Workflows").replace(
        "Notes.\n\n", "").replace("\nAn editorial note.\n", "")) == retired
    assert check(expected + alias.replace("launch.md", "other.md")) == _CLEAN
    assert check(expected + alias, baseline=previous + alias) == _CLEAN
    assert check(expected + alias + alias, baseline=previous + alias) == retired


def test_retired_workflow_row_without_other_obsolete_rows_has_its_own_digest():
    header = "# Index\n\n## Workflows\n\n"
    keep = "- [active](workflows/active.md) - entry: `app.active`\n"
    old = "- [old](workflows/old.md) - entry: `app.old`\n"
    expected = header + keep
    previous = expected + old

    def check(text):
        return compare_page(kind=PageKind.INDEX, locator=mcp_uri(PageKind.INDEX),
                            expected=expected, previous=previous, previous_actual=previous,
                            actual=expected + "\n## Prior tasks\n\n" + text)

    assert check(keep) == _CLEAN
    assert check(keep + old) == check(old + "\nEditor's note.\n")
    item, = check(old).differences
    assert item.reason == "obsolete-row" and item.heading_path[-1] == "Workflows"


def test_retired_row_with_two_prior_occurrences_cannot_hide_a_distinct_withdrawal():
    columns = "| Function | Line | Signature | Description |\n|---|---|---|---|\n"
    duplicate = "| `one` | 1 | `()` | — |\n"
    unique = "| `two` | 2 | `()` | — |\n"
    previous = _INTRO + "## Functions\n\n" + columns + duplicate + duplicate.replace(" 1 ", " 3 ") + unique

    def check(rows):
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=_INTRO, previous=previous,
                            actual=_INTRO + "## Historical calls\n\n" + columns + rows)

    result = check(duplicate + unique)
    assert result.limitations
    assert result.differences == check(unique).differences
    assert result.differences[0].reason == "obsolete-row"


def test_conflicting_mixed_and_generated_policies_for_same_columns_are_incomplete():
    shared = "| Symbol | Description |\n|---|---|\n| `app` | Old |\n\n"
    previous = _INTRO + "## Declarations\n\n" + shared + "## Classes\n\n" + shared
    result = compare_page(kind=PageKind.MODULES, locator=_LOCATOR, expected=_INTRO, previous=previous,
                          actual=_INTRO + "## Archived\n\n" + shared)
    assert result.limitations and not result.differences


_TABLE_HEADER = "| Function | Signature | Description |\n|---|---|---|\n"
_ESCAPED_ROW = r"| `weight` | `(x: int \| str)` | — |" + "\n"
_KEPT_ROW = "| `scale` | `()` | — |\n"


def _table_layout(table: str, layout: str) -> str:
    lines = table.splitlines()
    if layout == "one space":
        lines = [" " + line for line in lines]
    elif layout == "three spaces":
        lines = ["   " + line for line in lines]
    elif layout == "no leading pipe":
        lines = [line[1:] for line in lines]
    elif layout == "no trailing pipe":
        lines = [line[:-1] for line in lines]
    elif layout == "no outer pipes":
        lines = [line[1:-1] for line in lines]
    elif layout == "row only":
        lines[-1] = lines[-1][1:-1]
    elif layout == "mixed":
        lines[0] = lines[0][1:]
        lines[1] = lines[1][:-1]
        lines[-1] = "   " + lines[-1]
    else:
        raise AssertionError(layout)
    return "\n".join(lines) + "\n"


@pytest.mark.parametrize("layout", [
    "one space", "three spaces", "no leading pipe", "no trailing pipe", "no outer pipes", "row only", "mixed",
])
@pytest.mark.parametrize("partial", [False, True])
def test_gfm_retired_tables_and_rows_preserve_the_same_evidence(layout, partial):
    previous = _INTRO + "## Functions\n\n" + _TABLE_HEADER + (_KEPT_ROW if partial else "") + _ESCAPED_ROW
    expected = _INTRO + ("## Functions\n\n" + _TABLE_HEADER + _KEPT_ROW if partial else "")
    table = _TABLE_HEADER + _ESCAPED_ROW
    variant = _table_layout(table, layout)
    parser = MarkdownIt("commonmark").enable("table")
    html = parser.render(variant)
    assert "<table>" in html and "int | str" in html and html == parser.render(table)

    def check(fragment, accepted=previous):
        return compare_page(kind=PageKind.MODULES, locator=_LOCATOR, previous=previous,
                            previous_actual=accepted, expected=expected,
                            actual=expected + "\n## Available functions\n\n" + fragment)

    control = check(table)
    item, = control.differences
    assert item.reason == ("obsolete-row" if partial else "obsolete-section")
    assert not control.limitations
    assert check(variant) == control
    assert check(variant.replace("int", "bool")) == _CLEAN
    authored = check(variant.replace("—", r"Keep \| this"))
    assert authored.differences == control.differences and authored.limitations
    accepted = previous + "\n## Prior example\n\n" + table
    assert check(variant.replace("—", r"Keep \| this"), accepted) == _CLEAN
    assert check(variant + "\n" + table, accepted) == control


@pytest.mark.parametrize("prefix", ["    ", "\t", "```md\n", "~~~\n"])
def test_non_table_code_examples_cannot_create_a_renamed_retirement(prefix):
    table = _TABLE_HEADER + _ESCAPED_ROW
    previous = _INTRO + "## Functions\n\n" + table
    if prefix.endswith("\n"):
        fragment = prefix + table + prefix[:3] + "\n"
    else:
        fragment = "".join(prefix + line for line in table.splitlines(keepends=True))
    assert "<table>" not in MarkdownIt("commonmark").enable("table").render(fragment)
    assert compare_page(kind=PageKind.MODULES, locator=_LOCATOR, previous=previous,
                        previous_actual=previous, expected=_INTRO,
                        actual=_INTRO + "\n## Example\n\n" + fragment) == _CLEAN


@pytest.mark.parametrize("indent", range(4))
@pytest.mark.parametrize("marker", ["-", "+", "*", "1.", "12)"])
@pytest.mark.parametrize("intro", [False, True])
def test_rendered_retired_link_tracks_destination_and_existing_examples(indent, marker, intro):
    title = "# Index\n\n"
    modules = "## Modules\n\n- [app](modules/app.md)\n"
    expected = title + modules
    old = "- [launch](workflows/launch.md) - entry: `app.launch`\n"
    workflows = "\n## Workflows\n\n" + old
    previous = expected + workflows
    custom = "### Notes\n\n#### Available workflows\n\n" if intro else "\n## Available workflows\n\n"

    def page(fragment):
        return title + fragment + "\n" + modules if intro else expected + fragment

    def check(content, example=""):
        return compare_page(kind=PageKind.INDEX, locator=mcp_uri(PageKind.INDEX),
                            expected=expected, previous=previous, previous_actual=page(example) + workflows,
                            actual=page(custom + content))

    retired = check(old)
    assert retired.differences[0].reason == "obsolete-section"
    line = " " * indent + marker + " " + old[2:]
    assert check(line) == retired
    assert check(line.replace("[launch]", "[**Launch**]")) == retired
    assert check(line.replace("launch.md", "other.md")) == _CLEAN
    assert check(line, custom + old) == _CLEAN
    assert check(line + "\n" + old, custom + old) == retired
    assert check("```markdown\n" + line + "```\n") == _CLEAN
    assert check("    " + line) == _CLEAN
    assert check("`" + line.rstrip() + "`\n") == _CLEAN
    assert check("See " + old[2:]) == _CLEAN


def test_retired_intro_entries_do_not_require_any_section_heading():
    title = "# Index\n\n"
    modules = "## Modules\n\n- [app](modules/app.md)\n"
    previous = title + modules + "\n## Workflows\n\n- [ship](workflows/ship.md)\n"
    result = compare_page(kind=PageKind.INDEX, locator=mcp_uri(PageKind.INDEX),
                          expected=title + modules, previous=previous, previous_actual=previous,
                          actual=title + "1. [Continue][ref]\n\n[ref]: workflows/ship.md\n")
    assert [(row.heading_path[-1], row.reason) for row in result.differences] == [
        ("Modules", "missing-section"), ("Workflows", "obsolete-section"),
    ]
    assert not result.limitations


def test_retired_index_table_in_intro_preserves_accepted_examples_and_code():
    title = "# Index\n\n"
    modules = "## Modules\n\n- [app](modules/app.md)\n"
    table = "| Surface | Pages |\n|---|---|\n| Workflows | 3 |\n"
    overview = "\n## Surface Overview\n\n" + table

    def check(fragment, accepted=""):
        return compare_page(kind=PageKind.INDEX, locator=mcp_uri(PageKind.INDEX),
                            expected=title + modules, previous=title + modules + overview,
                            previous_actual=title + accepted + modules + overview,
                            actual=title + fragment + "\n" + modules)

    moved = "### Catalog\n\n" + _table_layout(table, "no outer pipes")
    result = check(moved)
    item, = result.differences
    assert item.reason == "obsolete-section" and item.heading_path[-1] == "Surface Overview"
    assert not result.limitations and check(table) == result
    assert check(moved, table + "\n") == _CLEAN
    assert check(moved + "\n" + table, table + "\n") == result
    assert check("```md\n" + moved + "```\n") == _CLEAN
    assert check("".join("    " + line for line in table.splitlines(keepends=True))) == _CLEAN


@pytest.mark.parametrize("name", ["github_action", "circle_ci", "kustomize"])
@pytest.mark.parametrize("heading", ["Inputs", "Runtime", "Patch files"])
def test_all_sections_of_an_infrastructure_page_are_structural_except_notes(name, heading):
    template = (f"# {name}: action.yml\n\n**Path:** `action.yml`\n**Format:** `{name}`\n\n"
                "## Outputs\n\nValue\n\n## " + heading + "\n\nOld\n\n## Notes\n\nMine\n")
    def check(page):
        return compare_page(kind=PageKind.INFRASTRUCTURE, locator=mcp_uri(PageKind.INFRASTRUCTURE, "action"),
                            expected=page, actual=page.replace("Old", "New").replace("Mine", "Ours"))
    assert check(template.replace("Old", "Same")) == _CLEAN
    item, = check(template).differences
    assert item.heading_path[-1] == heading and item.reason == "stale-section"


@pytest.mark.parametrize("kind, kept", [
    (PageKind.INFRASTRUCTURE, "Notes"), (PageKind.DEPENDENCIES, "Notes"), (PageKind.LOAD_ORDER, "Notes"),
    (PageKind.API_CONTRACTS, "Notes"), (PageKind.FLOWS, "Behavior"), (PageKind.WORKFLOWS, "Behavior"),
])
def test_sync_keeps_one_section_of_a_page_that_it_writes_anew(kind, kept):
    page = f"# Page\n\n**Path:** `x`\n\n## Generated\n\nText\n\n## {kept}\n\nDefault\n"

    def check(text):
        result = compare_page(kind=kind, locator=mcp_uri(kind, "x") if kind not in (
            PageKind.DEPENDENCIES, PageKind.LOAD_ORDER, PageKind.API_CONTRACTS) else mcp_uri(kind), expected=page, actual=text)
        assert not result.limitations
        return [(row.heading_path[-1:], row.reason) for row in result.differences]

    assert not check(page.replace("Default", "By hand.\n\n```sh\n## a comment\n```\n\nMore."))
    assert check(page + "\n## Runbook\n\nBy hand.\n") == [(("Runbook",), "obsolete-section")]
    assert check(page.partition(f"## {kept}")[0]) == [((kept,), "missing-section")]
    first, _, second = page.partition("## Generated")
    moved = first + f"## {kept}\n\nDefault\n\n## Generated" + second.partition(f"## {kept}")[0]
    assert check(moved) == [((), "reordered-sections")]


def test_retired_reference_links_use_the_whole_documents_definitions():
    target = "# Index\n\n## Modules\n\n- [app](modules/app.md)\n"
    old = target + "\n## Workflows\n\n- [ship](workflows/ship.md) - entry: `app.ship`\n"
    alias = "\n## Options\n\n  2) [Ship][catalog]\n"
    definitions = "\n## References\n\n[catalog]: workflows/ship.md\n"

    def check(sample, accepted=""):
        return compare_page(kind=PageKind.INDEX, locator=mcp_uri(PageKind.INDEX),
                            expected=target, previous=old, previous_actual=old + accepted,
                            actual=target + sample)

    retired = check(alias + definitions)
    assert [r.reason for r in retired.differences] == ["obsolete-section"]
    assert check(definitions + alias) == retired
    assert check(alias + definitions, definitions + alias) == _CLEAN
    assert check(alias + definitions, alias + definitions.replace("ship.md", "other.md")) == retired
    assert check(alias + definitions.replace("ship.md", "else.md")) == _CLEAN
    assert check(alias + "\n```\n[catalog]: workflows/ship.md\n```\n") == _CLEAN


_DOCSTRINGS = {
    "plain": "Text.",
    "same-table": "Text.\n\n## Methods\n\n| Method | Signature | Decorators | Description |\n|---|---|---|---|\n"
                  "| `run` | `()` | — | from the docstring |",
    "other-table": "Text.\n\n## Methods\n\n| Name | Meaning |\n|---|---|\n| run | starts |",
    "attributes": "Text.\n\n## Attributes\n\nNone of them matter.",
    "title": "Text.\n\n# Title\n\n| Method | Signature | Decorators | Description |\n|---|---|---|---|\n"
             "| `run` | `()` | — | from the docstring |",
}


@pytest.mark.parametrize("before", _DOCSTRINGS)
@pytest.mark.parametrize("after", _DOCSTRINGS)
def test_headings_in_docstrings_follow_the_merge_of_a_sync(before, after):
    def render(docstring, method):
        with using_pack(CODE_DOCS_PACK):
            return normalize_markdown(_generate_entity_md({
                "name": "Item", "docstring": _DOCSTRINGS[docstring],
                "methods": [{"name": method, "docstring": "Generated."}, {"name": "stay", "docstring": "Generated."}],
            }, "app.py", {}, "app"))

    recorded = {described_row(name, "Generated.") for name in ("run", "walk", "stay")}
    options = {"kind": PageKind.ENTITIES, "locator": mcp_uri(PageKind.ENTITIES, "Item"), "recorded": recorded}
    old = render(before, "run")
    by_hand = old[::-1].replace("Generated."[::-1], "By hand."[::-1], 1)[::-1]  # The row that stays.
    assert compare_page(expected=old, actual=by_hand, previous=old, **options) == _CLEAN
    for method, page in ((method, page) for method in ("run", "walk") for page in (old, by_hand)):
        new = render(after, method)
        if new == old:
            continue
        # The recorded description lets the merge replace the generated prose.
        prose = old.partition("## Description\n")[2].partition("\n## ")[0].partition("\n# ")[0].strip()
        merged = normalize_markdown(merge_entity_semantics(page, new, {
            "description": prose, "methods": {"run": "Generated.", "stay": "Generated."},
        }).text)
        common = {"expected": new, "previous": old, "previous_actual": page, "rewritten": True, **options}
        assert compare_page(actual=merged, **common) == _CLEAN
        stale = compare_page(actual=page, **common)
        lost = page is by_hand and "By hand." not in merged
        assert stale.limitations == (("A sync would drop the edited Description cell of a row: stay",) if lost else ())
        assert bool(stale.differences) == (method != "run" or {before, after} & {"same-table", "other-table", "attributes"} != set())


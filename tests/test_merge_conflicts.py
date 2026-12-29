"""Two versions of a page become one without losing what a person has written."""

from __future__ import annotations

import pytest

from llm_wiki_cli.services.merge_conflicts import (
    Losses, Versions, combine_described, combine_index, combine_log, combine_section, combine_whole, has_open_conflict, has_own_line, has_own_text,
    has_text, is_choice, known_texts, own_texts, versions,
)

HEADINGS = ("Attributes", "Methods")
KNOWN = known_texts([
    {"description": "A shop.", "methods": {"buy": "Buy it.", "sell": "Sell it."}},
    {"description": "An old shop.", "methods": {"buy": "Buy."}},
])


def _page(description: str, **methods: str) -> str:
    rows = "\n".join(f"| `{name}` | `()` | — | {text} |" for name, text in methods.items())
    return (
        "# Shop\n\n**Location:** `shop.py:1`\n**Kind:** Class\n**Bases:** —\n**Module:** [shop](../modules/shop.md)\n\n"
        f"## Description\n\n{description}\n\n## Attributes\n\n*No annotated attributes found.*\n\n## Methods\n\n"
        f"| Method | Signature | Decorators | Description |\n|--------|-----------|------------|-------------|\n{rows}\n\n"
        "## Relationships\n\n<!-- Auto-generated relationship summary. Do not edit by hand. -->\n*No generated relationships detected.*\n"
    )


BASE = _page("An old shop.", buy="Buy.")
NOW = _page("A shop.", buy="Buy it.", sell="Sell it.")


def _combine(ours: str, theirs: str, base: str | None = BASE) -> tuple[str, tuple[str, ...]]:
    result = combine_described(Versions(ours, theirs, base), ours, NOW, HEADINGS, KNOWN)
    assert result is not None
    return result.text, result.undecided


def _description(text: str) -> str:
    return text.partition("## Description\n\n")[2].partition("\n\n## Attributes")[0]


def test_texts_of_both_branches_end_up_on_one_page():
    text, undecided = _combine(_page("My words.", buy="Buy."), _page("An old shop.", buy="Their words."))

    assert _description(text) == "My words."
    assert "| `buy` | `()` | — | Their words. |" in text
    assert undecided == ()


def test_a_text_for_a_new_method_brings_the_table_of_the_current_source():
    text, undecided = _combine(_page("An old shop.", buy="Buy."), _page("An old shop.", buy="Buy.", sell="Their words."))

    assert "| `sell` | `()` | — | Their words. |" in text
    assert undecided == ()


def test_words_of_a_person_win_over_a_new_docstring():
    text, undecided = _combine(_page("A shop.", buy="Buy it."), _page("Their words.", buy="Buy."))

    assert _description(text) == "Their words."
    assert undecided == ()


def test_a_text_that_one_branch_has_removed_stays_removed():
    noted = _page("An old note.", buy="Buy.")

    text, undecided = _combine(_page("A shop.", buy="Buy it."), noted, noted)

    assert "An old note." not in text
    assert undecided == ()


@pytest.mark.parametrize("base", [BASE, None])
def test_only_the_text_that_both_branches_have_changed_stays_in_conflict(base):
    text, undecided = _combine(_page("My words.", buy="Mine."), _page("Their words.", buy="Theirs."), base)

    assert undecided == ("Description", "Methods: buy")
    assert _description(text) == "<<<<<<< ours\nMy words.\n=======\nTheir words.\n>>>>>>> theirs"
    assert text.count("<<<<<<< ours") == 2
    assert has_open_conflict(text)
    assert _combine(text.replace("<<<<<<< ours\nMy words.\n=======\nTheir words.\n>>>>>>> theirs", "Our words."), NOW)[1] == ()


def test_a_page_after_the_merge_shows_what_somebody_has_chosen():
    """Each text counts for itself. An older one is no decision, and neither is one that a sync has written."""
    ours, theirs = _page("My words.", buy="Mine.", sell="Sell it."), _page("Their words.", buy="Theirs.", sell="Their words on selling.")
    after = [_page("An old shop.", buy="Theirs."), _page("What both agree on.", buy="Mine.")]

    result = combine_described(Versions(ours, theirs, BASE), ours, NOW, HEADINGS, KNOWN, after)

    assert result is not None and result.undecided == ()
    assert _description(result.text) == "What both agree on."
    assert "| Theirs. |" in result.text and "| Their words on selling. |" in result.text
    assert [(name, version) for (name, _), version in result.lost] == [("Description", 0), ("Description", 1), ("Methods: buy", 0)]


def test_every_branch_whose_text_has_given_way_is_known():
    """The second branch has changed another text than the others. The page shows the version of the last one."""
    pages = [_page("First.", buy="Buy."), _page("An old shop.", buy="Second."), _page("Third.", buy="Third.")]
    text, losses = pages[0], Losses(0)
    for number, page in enumerate(pages[1:], 1):
        result = combine_described(Versions(text, page, BASE), text, NOW, HEADINGS, KNOWN, pages[-1:])
        assert result is not None and result.undecided == ()
        text = result.text
        losses.follow(result, number)

    assert text == pages[-1] and losses.rows() == [(0, ("Description",)), (1, ("Methods: buy",))]


def test_a_text_that_has_all_lines_of_both_versions_loses_nothing():
    """Git merges a guide line by line."""
    lines = ["# How", "", "One.", "", "Two.", ""]
    base, ours, theirs, both = ("\n".join(lines).replace("One.", one).replace("Two.", two) for one, two in (
        ("One.", "Two."), ("Mine.", "Two."), ("One.", "Theirs."), ("Mine.", "Theirs.")))

    assert combine_whole(Versions(ours, theirs, base), [both]).lost == ()
    taken = combine_whole(Versions(ours, theirs, base), [theirs])
    assert taken.text == theirs and taken.lost == ((("the whole page", ""), 0),)


@pytest.mark.parametrize("page, version, expected", [
    ("One.\nTwo.\nThree.", "One.\nThree.", False), ("One.\nThree.\nMore.", "One.\nThree.", True), ("One.\nTwo.\nThree.", "Three.\nTwo.\nOne.", False),
], ids=["not removed", "removed", "another order"])
def test_a_version_can_have_only_removed_or_moved_lines(page, version, expected):
    assert has_text(page, version, "One.\nTwo.\nThree.") is expected


def test_a_line_that_other_versions_have_as_well_proves_nothing():
    """Two texts often have the end of a code block in common."""
    ours, theirs = "Ours.\n\n```\nshop.buy()\n```", "Theirs.\n\n```\nshop.sell()\n```"

    assert not has_own_line(f"{ours}\n\nA remark.", theirs, "Shop text.", [ours])
    assert has_own_line(f"{ours}\n\nTheirs.", theirs, "Shop text.", [ours])


def test_taking_one_version_of_each_conflict_is_a_choice_and_no_edit():
    conflicts = "a\n<<<<<<< x\nb\nc\n=======\nd\n>>>>>>> y\ne\n<<<<<<< x\n||||||| z\nold\n=======\nf\n>>>>>>> y\n"

    assert all(is_choice(text, conflicts) for text in ("a\nb\nc\ne\n", "a\nd\ne\nf\n", "a\nb\nc\ne\nf", "a\r\nd\r\nb\r\nc\r\ne\r\n"))
    assert not any(is_choice(text, conflicts) for text in ("a\ne\n", "a\nb\ne\n", "a\nd\ne\nf\ng\n", "a\nd\ne\nold\n"))


def test_an_own_section_is_a_text_of_a_person():
    page = _page("A shop.", buy="Buy it.") + "\n## Design\n\nWhy it is like this.\n"

    assert own_texts(page, HEADINGS, KNOWN) == {("Design", ""): "## Design\n\nWhy it is like this."}
    assert has_own_text(page, HEADINGS, KNOWN) and not has_own_text(NOW, HEADINGS, KNOWN)


def test_a_page_without_a_place_for_a_text_is_left_to_a_person():
    ours = _page("My words.", buy="Buy.")

    assert combine_described(Versions(ours, _page("An old shop.", rent="Their words.")), ours, None, HEADINGS, KNOWN) is None


def test_parts_below_docstring_headings_are_decided_one_by_one():
    docstring = "A shop.\n\n## Hours\n\nNine to five.\n\n## Rooms\n\nTwo."
    known = known_texts([{"description": docstring}])
    base = _page(docstring, buy="Buy it.")
    ours, theirs = base.replace("Nine to five.", "Closed on Monday."), base.replace("Two.", "Three, since May.")

    result = combine_described(Versions(ours, theirs, base), ours, base, HEADINGS, known)

    assert result is not None and result.undecided == ()
    assert "Closed on Monday." in result.text and "Three, since May." in result.text


@pytest.mark.parametrize(("ours", "theirs", "expected", "undecided"), [
    ("Default.", "Their notes.", "Their notes.", ()),
    ("My notes.", "Default.", "My notes.", ()),
    ("My notes.", "Their notes.", "<<<<<<< ours\nMy notes.\n=======\nTheir notes.\n>>>>>>> theirs", ("Notes",)),
    ("Default.", "Default.", "Default.", ()),
])
def test_the_notes_of_a_page_follow_the_same_rules(ours, theirs, expected, undecided):
    page = "# Dependencies\n\n## Module graph\n\n{0}\n\n## Notes\n\n{1}\n"

    result = combine_section(
        Versions(page.format("left", ours), page.format("right", theirs)), page.format("left", ours), "Notes", lambda text: text == "Default.")

    assert result.text == page.format("left", expected)
    assert result.undecided == undecided


def test_notes_survive_on_a_page_that_has_none_yet():
    result = combine_section(Versions("# A\n", "# A\n\n## Notes\n\nTheirs.\n"), "# A\n\n## Services\n\nOne.\n", "Notes", lambda text: False)

    assert result.text == "# A\n\n## Services\n\nOne.\n\n## Notes\n\nTheirs.\n"


def test_the_index_keeps_the_sections_that_people_of_both_branches_have_added():
    index = "# LLM Wiki Index\n\n## Modules\n\n- [a](modules/a.md)\n"
    ours, theirs = f"{index}\n## Start here\n\nRead a.\n", f"{index}\n## Contacts\n\nAsk us.\n"

    result = combine_index(Versions(ours, theirs, index), index)

    assert "Read a." in result.text and "Ask us." in result.text
    assert result.undecided == ()
    assert combine_index(Versions(ours, index, ours), index).text == index  # Theirs has removed the section.
    assert combine_index(Versions(ours, ours.replace("Read a.", "Read b.")), index).undecided == ("Start here",)


def _entry(day: str, title: str) -> str:
    return f"## {day}\n\n### {title}\n- Pages created: 0\n- Pages updated: 3"


@pytest.mark.parametrize("known", [True, False])
def test_the_log_keeps_all_entries_of_both_branches_whole(known):
    """Most lines are the same in every entry."""
    top, first = "# Architectural Log\n\nAppend-only chronological log.", _entry("2026-12-01", "Wiki sync")
    ours, theirs = [_entry("2026-12-03", "Ours"), _entry("2026-12-05", "Ours")], [_entry("2026-12-04", "Theirs"), _entry("2026-12-05", "Theirs")]

    def log(*entries: str) -> str:
        return "\n\n".join((top, first, *entries)) + "\n"

    result = combine_log(Versions(log(*ours), log(*theirs), log() if known else None))

    assert result == log(ours[0], theirs[0], ours[1], theirs[1])


def test_an_entry_that_one_branch_has_corrected_is_there_once():
    old, new, later = _entry("2026-12-01", "Decison"), _entry("2026-12-01", "Decision"), _entry("2026-12-02", "Wiki sync")

    result = combine_log(Versions(f"# Log\n\n{old}\n", f"# Log\n\n{new}\n\n{later}\n", f"# Log\n\n{old}\n"))

    assert result == f"# Log\n\n{new}\n\n{later}\n"


def test_a_conflict_is_taken_apart_whatever_marks_git_has_used():
    text = "a\n<<<<<<< HEAD\nx\n||||||| 1a2b\nold\n=======\ny\n>>>>>>> topic\nTitle\n=======\n"

    assert versions(text) == Versions("a\nx\nTitle\n=======\n", "a\ny\nTitle\n=======\n")
    assert has_open_conflict(text)
    assert not has_open_conflict("Title\n=======\n")
    assert not has_open_conflict(f"An example:\n\n```\n{text}```\n")
    assert has_open_conflict(f"An example:\n\n```\n{text}```\n", everywhere=True)
    # A merge of renamed files can leave another conflict in one of the sides.
    nested = "<<<<<<< HEAD\n<<<<<<<< HEAD:a.md\nx\n========\ny\n>>>>>>>> topic:b.md\n=======\nz\n>>>>>>> topic\n"
    assert versions(nested) == Versions("<<<<<<<< HEAD:a.md\nx\n========\ny\n>>>>>>>> topic:b.md\n", "z\n")
    assert versions("<<<<<<< HEAD\nx\n=======\ny\n") is None


def test_own_texts_are_told_from_all_generated_ones():
    assert not has_own_text(NOW, HEADINGS, KNOWN)
    assert not has_own_text(BASE, HEADINGS, KNOWN)
    assert has_own_text(_page("My words.", buy="Buy."), HEADINGS, KNOWN)
    assert has_own_text(_page("A shop.", buy="My words."), HEADINGS, KNOWN)

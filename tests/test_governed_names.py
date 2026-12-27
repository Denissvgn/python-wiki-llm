"""A name in a governance ledger stays with its concept, and nobody gets it by accident."""

from types import SimpleNamespace
from typing import Any

import pytest

from llm_wiki_cli.services.governed_names import identity_moves
from llm_wiki_engine.sync_manifest import ManifestPageSource
from llm_wiki_engine.sync_ownership import PageTransitionError


def _owner(place):
    source, _, number = place.partition("#")
    return ManifestPageSource("entity", source, "Shop", int(number or 1))


def _plan(transitions, retained=()) -> Any:
    """Build a plan from the place in the source, the earlier page and the new page of each class."""
    return SimpleNamespace(
        transitions=[SimpleNamespace(
            owner=_owner(new), previous_owner=_owner(old) if old else None, old_path=page and f"entities/{page}.md",
            final_path=f"entities/{final}.md") for new, old, page, final in transitions],
        retained=[SimpleNamespace(recorded=_owner(place), old_path=f"entities/{page}.md", final_path=f"entities/{final}.md")
                  for place, page, final in retained],
    )


def _ledger(names, earlier=()) -> Any:
    return SimpleNamespace(
        concepts={uid: SimpleNamespace(locator=f"llm-wiki://entities/{name}") for name, uid in names.items()},
        aliases={name: SimpleNamespace(alias_type="locator", value=f"llm-wiki://entities/{name}", uid=uid)
                 for name, uid in dict(earlier).items()},
    )


def _moves(plan, ledger):
    return {old.rpartition("/")[2]: new.rpartition("/")[2] for old, new in identity_moves(plan, ledger).items()}


@pytest.mark.parametrize("transitions, retained, names, earlier, expected", [
    # An identity follows its page to a free name.
    ([("a.py", "a.py", "Shop", "a_Shop")], [], {"Shop": 1}, {}, {"Shop": "a_Shop"}),
    ([("a.py", "a.py", "Shop", "a_Shop")], [], {}, {}, {}),
    # If the class moves to another file, the identity stays with a name of the old one. A later class there can have it.
    ([("b.py", "a.py", "a_Shop", "b_Shop")], [], {"a_Shop": 1}, {}, {}),
    ([("b.py", "a.py", "a_Shop", "b_Shop"), ("a.py", None, None, "a_Shop")], [], {"a_Shop": 1}, {}, {}),
    ([("b.py", "b.py", "b_Shop", "b_Shop"), ("a.py", None, None, "a_Shop")], [], {"a_Shop": 1, "b_Shop": 2}, {}, {}),
    ([("b.py", None, None, "Shop"), ("b.py#2", "a.py", "Shop", "Shop_2")], [], {"Shop": 1}, {}, {}),
    # Somebody has said before which of the names an identity has. That counts.
    ([("b.py", "a.py", "a_Shop", "b_Shop")], [], {"b_Shop": 1}, {"a_Shop": 1}, {}),
    ([("b.py", None, None, "Shop"), ("a.py", "a.py", "a_Shop", "lib_a_Shop")], [], {"Shop": 1}, {"a_Shop": 1}, {}),
    ([("b.py", "a.py", "Shop", "Shop")], [], {"Shop": 1}, {}, {}),
    ([("a.py", None, None, "Shop")], [], {}, {}, {}),
    # It goes back to its own earlier name.
    ([("a.py", "a.py", "a_Shop", "Shop")], [], {"a_Shop": 1}, {"Shop": 1}, {"a_Shop": "Shop"}),
    # Two definitions of one class trade places, one comes in front of it, or the first one goes.
    ([("a.py", "a.py#2", "Shop_2", "Shop"), ("a.py#2", "a.py", "Shop", "Shop_2")], [], {"Shop": 1, "Shop_2": 2}, {}, {}),
    ([("a.py", None, None, "Shop"), ("a.py#2", "a.py", "Shop", "Shop_2")], [], {"Shop": 1}, {}, {}),
    ([("a.py", "a.py#2", "Shop_2", "Shop")], [("a.py", "Shop", "Shop_2")], {"Shop": 1, "Shop_2": 2}, {}, {}),
    # They trade places, and all their names change at once. They have had these names before.
    ([("a.py", "a.py#2", "a_Shop_2", "Shop"), ("a.py#2", "a.py", "a_Shop", "Shop_2")], [], {"a_Shop": 1, "a_Shop_2": 2},
     {"Shop": 1, "Shop_2": 2}, {"a_Shop": "Shop", "a_Shop_2": "Shop_2"}),
    # Both move to another file, but only the second one stays there. Its page describes the same class as before.
    ([("b.py", "a.py#2", "Shop_2", "Shop")], [("a.py", "Shop", "Shop_2")], {"Shop": 1, "Shop_2": 2}, {}, {}),
    # A second one comes in front. The first page name was that of the class before, and stays the first one.
    ([("a.py", None, None, "a_Shop"), ("a.py#2", "a.py", "Shop", "a_Shop_2"), ("b.py", None, None, "b_Shop")], [],
     {"Shop": 1, "b_Shop": 2}, {"a_Shop": 1}, {"Shop": "a_Shop"}),
    # Another file takes the path of one that is gone.
    ([("a.py", "b.py", "b_Shop", "a_Shop")], [("a.py", "a_Shop", "Shop_2")], {"a_Shop": 1, "b_Shop": 2}, {}, {}),
    # Somebody has taken the page of the first concept out of the wiki.
    ([("b.py", None, None, "Shop")], [], {"Shop": 1}, {}, {}),
    ([("b.py", "b.py", "b_Shop", "Shop")], [], {"Shop": 1, "b_Shop": 2}, {}, {}),
    ([("b.py", None, None, "Shop")], [], {"a_Shop": 1}, {"Shop": 1}, {"a_Shop": "Shop"}),
    # A class has had the identity of another one that was gone. Both get back what they had before.
    ([("a.py", None, None, "a_Shop"), ("b.py", "b.py", "Shop", "b_Shop")], [], {"Shop": 1, "b_Shop": 2}, {"a_Shop": 1}, {"Shop": "a_Shop"}),
])
def test_identity_stays_with_its_name_or_follows_its_page(transitions, retained, names, earlier, expected):
    assert _moves(_plan(transitions, retained), _ledger(names, earlier)) == expected


@pytest.mark.parametrize("transitions, retained, names, earlier, message", [
    ([("b.py", None, None, "Shop")], [("a.py", "Shop", "a_Shop")], {"Shop": 1}, {},
     "keeps the name of 'entities/Shop.md' for 'Shop' from 'a.py', which is gone.* Move the former page to a tracked"),
    ([("b.py", None, None, "Shop")], [("a.py", "a_Shop", "a_Shop")], {"a_Shop": 1}, {"Shop": 1},
     "'entities/Shop.md' for 'Shop' from 'a.py', which is gone.* Move its former page 'entities/a_Shop.md' to"),
    # The same applies if the former page gets a name that the ledger knows.
    ([("b.py", None, None, "Shop")], [("a.py", "Shop", "a_Shop")], {"Shop": 1, "a_Shop": 2}, {},
     "'entities/Shop.md' for 'Shop' from 'a.py', which is gone.* Move the former page to"),
    ([("a.py", "a.py", "a_Shop", "a_Shop"), ("b.py", None, None, "Shop")], [], {"a_Shop": 1}, {"Shop": 1},
     r"the names of 'entities/a_Shop.md' and 'entities/Shop.md' for one concept, .* Give one of the two another name in the source, then"),
    ([("a.py", "a.py", "Shop", "a_Shop"), ("b.py", None, None, "Shop")], [], {"Shop": 1}, {}, "which has another page now"),
    # A page gets another name, and another class needs an earlier name of the same concept.
    ([("b.py", None, None, "Store"), ("a.py", "a.py", "Shop", "a_Shop")], [], {"Shop": 1}, {"Store": 1}, "keeps the name of 'entities/Store.md'"),
    # A class once had the second page name of its file. Now it would need both names for two definitions.
    ([("a.py", None, None, "Shop"), ("a.py#2", "a.py", "Shop", "Shop_2")], [], {"Shop": 1}, {"Shop_2": 1},
     "the names of 'entities/Shop.md' and 'entities/Shop_2.md' for one concept, and two declarations map to them"),
    # Only one of two classes can get the identity of a page that is gone.
    ([("a.py", None, None, "a_Shop"), ("b.py", None, None, "Shop")], [], {"a_Shop": 1}, {"Shop": 1},
     "the names of 'entities/a_Shop.md' and 'entities/Shop.md' for one concept"),
    ([("b.py", None, None, "Shop"), ("c.py", None, None, "b_Shop")], [], {"a_Shop": 1}, {"Shop": 1, "b_Shop": 1},
     "the names of 'entities/Shop.md' and 'entities/b_Shop.md' for one concept"),
])
def test_name_of_another_concept_is_refused_with_advice(transitions, retained, names, earlier, message):
    with pytest.raises(PageTransitionError, match=message):
        identity_moves(_plan(transitions, retained), _ledger(names, earlier))


def test_two_spellings_of_a_class_name_in_one_file_can_trade_their_page_names():
    owners = [ManifestPageSource("entity", "a.py", name, 1) for name in ("Shop", "_Shop")]
    plan: Any = SimpleNamespace(retained=[], transitions=[
        SimpleNamespace(owner=owner, previous_owner=owner, old_path=f"entities/{old}.md", final_path=f"entities/{new}.md")
        for owner, old, new in zip(owners, ("Shop", "Shop_2"), ("Shop_2", "Shop"))])
    assert _moves(plan, _ledger({"Shop": 1, "Shop_2": 2})) == {}
    # One of them is gone, and its page makes room.
    plan.retained = [SimpleNamespace(recorded=owners[0], old_path="entities/Shop.md", final_path="entities/Shop_2.md")]
    del plan.transitions[0]
    assert _moves(plan, _ledger({"Shop": 1, "Shop_2": 2})) == {}


def test_module_is_named_by_its_file():
    plan: Any = SimpleNamespace(
        transitions=[SimpleNamespace(owner=ManifestPageSource("module", "web/app.py"), previous_owner=None, old_path=None,
                                     final_path="modules/app.md")],
        retained=[SimpleNamespace(recorded=ManifestPageSource("module", "app.py"), old_path="modules/app.md",
                                  final_path="modules/app_py.md")])
    ledger: Any = SimpleNamespace(concepts={"1": SimpleNamespace(locator="llm-wiki://modules/app")}, aliases={})
    with pytest.raises(PageTransitionError, match="keeps the name of 'modules/app.md' for 'app.py', which is gone"):
        identity_moves(plan, ledger)

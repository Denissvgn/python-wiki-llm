"""Pages follow their class or module, and text never passes to another one unnoticed."""

from __future__ import annotations

from collections import Counter
from itertools import permutations
import random

import pytest

from llm_wiki_cli.services.bootstrap_runtime import (
    build_entity_occurrence_page_map, build_entity_page_map, build_module_page_map,
)
from llm_wiki_cli.services.page_custody import _as_numbers, _cheapest, moved_classes
from llm_wiki_cli.services.sync_transitions import plan_page_transitions
from llm_wiki_engine.knowledge_evidence import (
    build_entity_observation_basis, build_module_observation_basis, hash_json,
)
from llm_wiki_engine.source_retirement import (
    SourceRetirementError, historical_entity_semantics, with_entity_retirement_state,
)
from llm_wiki_engine.sync_manifest import SyncManifest

LANGUAGES = {"py": "python", "ts": "typescript", "js": "javascript", "rs": "rust"}


def cls(name, *methods, doc="", bases=(), **texts):
    """Describe a class. Methods with a docstring follow by keyword."""
    return {"name": name, "kind": "class", "line": 1, "bases": list(bases), "docstring": doc, "attributes": [],
            "methods": [{"name": method, "signature": "()", "docstring": text}
                        for method, text in {**dict.fromkeys(methods, ""), **texts}.items()]}


class Pages:
    """Plan several syncs in a row and move the text of the pages as each plan says."""

    def __init__(self, root, files):
        self.root, self.texts = root, {}
        self.manifest: SyncManifest | None = None
        self.current: dict[str, tuple[str, str | None, int | None]] = {}
        for name in ("entities", "modules"):
            (root / name).mkdir()
        self.apply(files)
        self.write({path: f"text of {path}" for path in self.texts})

    def write(self, texts):
        self.texts.update({path.removesuffix(".md") + ".md": text for path, text in texts.items()})

    def sync(self, files, *, reverse=False):
        plan = self.apply(files, reverse=reverse)
        assert plan is not None
        return plan

    def apply(self, files, *, reverse=False):
        inventory = {path: {"language": LANGUAGES[path.rpartition(".")[2]], "module_docstring": "", "imports": [],
                            "functions": [], **(data if isinstance(data, dict) else {"classes": data})}
                     for path, data in files.items()}
        if reverse:
            inventory = dict(reversed(list(inventory.items())))
        modules = build_module_page_map(inventory)
        entities = build_entity_occurrence_page_map(inventory, modules)
        hashes = {path: hash_json(data) for path, data in inventory.items()}
        owners: dict[str, tuple[str, str | None, int | None]] = {
            f"modules/{page}.md": (source, None, None) for source, page in modules.items()}
        owners.update({f"entities/{page}.md": (source, name, number) for (name, source, number), page in entities.items()})
        previous, plan, inputs = self.manifest, None, {}
        if previous is not None:
            self.reported = moved_classes(previous, inventory, hashes)
            plan = plan_page_transitions(
                self.root, previous, inventory, module_page_map=modules, entity_occurrence_page_map=entities,
                source_content_hashes=hashes,
            )
            moved = {move.source_path: move.final_path for move in plan.staged_moves}
            texts = {path: text for path, text in self.texts.items() if path not in moved}
            for old, new in moved.items():
                assert new not in texts, f"{old} overwrites {new}"
                texts[new] = self.texts[old]
            assert Counter(texts.values()) == Counter(self.texts.values())
            self.texts = texts
            inputs = with_entity_retirement_state(
                previous.generation_inputs, {page.final_path: page.owner for page in plan.retained if page.retired},
                generated_semantics={
                    page.final_path: semantics for page in plan.retained
                    if page.retired and (semantics := historical_entity_semantics(previous, page.recorded))
                },
            )
            previous = previous.with_retained_pages({
                page.old_path: (page.final_path, page.owner) for page in plan.retained
                if page.moved or page.owner != page.recorded
            })
        self.current = owners
        for path in owners:
            self.texts.setdefault(path, "")
        for directory in ("entities", "modules"):
            for path in (self.root / directory).iterdir():
                path.unlink()
        for path in self.texts:
            (self.root / path).write_text("page")
        baselines = {}
        for path, (source, name, number) in owners.items():
            facts = {"source_path": source, "file_data": inventory[source], "source_content_hash": hashes[source],
                     "extractor_ref": "test", "inventory_complete": True}
            baselines[path] = (build_module_observation_basis(**facts) if name is None else
                               build_entity_observation_basis(**facts, entity_name=name, occurrence=number or 1))
        manifest = SyncManifest.build_from_inventory(
            inventory, "", build_entity_page_map(inventory), modules, entity_occurrence_page_cache=entities,
            previous_manifest=previous, evidence_baselines=baselines, source_content_hashes=hashes,
            retained_page_paths=list(self.texts), generation_inputs=inputs,
        )
        self.manifest = SyncManifest.from_payload(manifest.to_payload())
        return plan

    def entities(self):
        """Return the text of each class page, with a mark at former ones."""
        return {path.removeprefix("entities/").removesuffix(".md"): text if path in self.current else f"former: {text}"
                for path, text in sorted(self.texts.items()) if path.startswith("entities/")}


def _folder(tmp_path):
    folder = tmp_path / "second"
    folder.mkdir()
    return folder


NEW, OLD = cls("Box", "new"), cls("Box", "old")
SHOP = cls("Shop", "sell", "lend", doc="A shop.")


@pytest.mark.parametrize("documented", [False, True])
def test_remaining_definition_keeps_its_own_page(tmp_path, documented):
    first, second = (cls("Box", "run", doc=doc) for doc in ("First.", "Second.")) if documented else (NEW, OLD)
    pages = Pages(tmp_path, {"app.py": [first, second]})
    pages.sync({"app.py": [second]})
    assert pages.entities() == {"Box": "text of entities/Box_2.md", "Box_2": "former: text of entities/Box.md"}
    assert pages.manifest is not None
    assert {path: owner.occurrence for path, owner in pages.manifest.page_source_mappings.items()
            if owner.scope == "entity"} == {"entities/Box.md": 1, "entities/Box_2.md": 2}


def test_changed_definition_is_recognised_by_its_members(tmp_path):
    pages = Pages(tmp_path, {"app.py": [NEW, cls("Box", "old", "close", bases=["Base"])]})
    pages.sync({"app.py": [cls("Box", "old", "close", "drain", doc="Now with a text.")]})
    assert pages.entities()["Box"] == "text of entities/Box_2.md"


@pytest.mark.parametrize(("before", "after", "expected"), [
    ([NEW, OLD], [OLD, NEW], {"Box": "text of entities/Box_2.md", "Box_2": "text of entities/Box.md"}),
    ([OLD], [NEW, OLD], {"Box": "", "Box_2": "text of entities/Box.md"}),
    ([NEW, cls("Box", "mid"), OLD], [NEW, OLD], {
        "Box": "text of entities/Box.md", "Box_2": "text of entities/Box_3.md",
        "Box_3": "former: text of entities/Box_2.md"}),
    # Nobody can tell two equal definitions apart, so the text on the first page applies to both.
    ([NEW, NEW], [NEW], {"Box": "text of entities/Box.md", "Box_2": "former: text of entities/Box_2.md"}),
    # The only definition of a name continues its page, whatever has changed.
    ([NEW], [OLD], {"Box": "text of entities/Box.md"}),
    ([NEW, OLD], [cls("Box", "other")], {
        "Box": "text of entities/Box.md", "Box_2": "former: text of entities/Box_2.md"}),
    # The same applies to one of several definitions. In another place, it has to be somewhat like the one before.
    ([cls("Box", "a", doc="A.")], [cls("Box", "b", doc="B.")], {"Box": "text of entities/Box.md"}),
    ([cls("Box", "a", doc="A."), OLD], [cls("Box", "b", doc="B."), OLD], {
        "Box": "text of entities/Box.md", "Box_2": "text of entities/Box_2.md"}),
    ([cls("Box", "a", doc="A."), OLD], [OLD, cls("Box", "b", doc="B.")], {
        "Box": "text of entities/Box_2.md", "Box_2": "", "Box_3": "former: text of entities/Box.md"}),
    # A further version comes in front of two that look the same.
    ([OLD, OLD], [NEW, OLD, OLD], {"Box": "", "Box_2": "text of entities/Box.md", "Box_3": "text of entities/Box_2.md"}),
    ([NEW, OLD, OLD], [OLD, OLD], {
        "Box": "text of entities/Box_2.md", "Box_2": "text of entities/Box_3.md", "Box_3": "former: text of entities/Box.md"}),
])
def test_definitions_that_change_their_order_keep_their_pages(tmp_path, before, after, expected):
    pages = Pages(tmp_path, {"app.py": before})
    pages.sync({"app.py": after})
    assert pages.entities() == expected


@pytest.mark.parametrize("empty", [False, True])
def test_former_definition_returns_to_its_text(tmp_path, empty):
    first, second = (cls("Box", bases=["Left"]), cls("Box", bases=["Right"])) if empty else (NEW, OLD)
    pages = Pages(tmp_path, {"app.py": [first, second]})
    pages.sync({"app.py": [second]})
    pages.sync({"app.py": [first, second]})
    assert pages.entities() == {"Box": "text of entities/Box.md", "Box_2": "text of entities/Box_2.md"}
    # Another definition does not take the place of the one that is gone.
    pages.sync({"app.py": [second]})
    pages.sync({"app.py": [second, cls("Box", "third")]})
    assert pages.entities() == {
        "Box": "text of entities/Box_2.md", "Box_2": "", "Box_3": "former: text of entities/Box.md"}


@pytest.mark.parametrize(("old", "new"), [("Shop", "_Shop"), ("_Shop", "Shop"), ("HTTPShop", "HttpShop")])
def test_new_spelling_of_a_class_keeps_the_page(tmp_path, old, new):
    pages = Pages(tmp_path, {"app.py": [cls(old, "run")]})
    pages.sync({"app.py": [cls(new, "run", doc="Another text.")]})
    assert list(pages.entities().values()) == [f"text of entities/{old.strip('_')}.md"]


def test_names_in_another_alphabet_share_a_page_but_not_its_text(tmp_path):
    pages = Pages(tmp_path, {"app.py": [cls("Магазин", "sell")]})
    assert pages.entities() == {"entity": "text of entities/entity.md"}
    pages.sync({"app.py": [cls("Письмо", "send")]})
    assert pages.entities() == {"entity": "", "app_entity": "former: text of entities/entity.md"}
    pages = Pages(_folder(tmp_path), {"app.py": [cls("Магазин", "sell")]})
    pages.sync({"app.py": [cls("_магазин", "sell")]})
    assert pages.entities() == {"entity": "text of entities/entity.md"}


def test_new_spelling_in_another_file_is_another_class(tmp_path):
    pages = Pages(tmp_path, {"app.py": [cls("Shop", "run")], "lib.py": []})
    pages.sync({"app.py": [], "lib.py": [cls("_Shop", "run")]})
    assert pages.entities() == {"Shop": "", "app_Shop": "former: text of entities/Shop.md"}


def test_classes_follow_their_file(tmp_path):
    pages = Pages(tmp_path, {"app.py": [NEW, OLD], "other.py": []})
    pages.sync({"lib/store.py": [OLD, NEW], "other.py": []})
    assert pages.entities() == {"Box": "text of entities/Box_2.md", "Box_2": "text of entities/Box.md"}


def test_shared_name_follows_only_a_similar_class(tmp_path):
    shared = {"a.py": [cls("Config", "load", "save")], "b.py": [cls("Config", "parse")]}
    pages = Pages(tmp_path, shared)
    pages.sync({"b.py": shared["b.py"], "c.py": [cls("Config", "load", "save", "reset")]})
    assert pages.entities() == {
        "b_Config": "text of entities/b_Config.md", "c_Config": "text of entities/a_Config.md"}
    pages.sync({"b.py": shared["b.py"], "d.py": [cls("Config", "draw")]})
    assert pages.entities() == {"b_Config": "text of entities/b_Config.md", "c_Config": "former: text of entities/a_Config.md",
                                "d_Config": ""}


def test_several_files_with_a_shared_name_move_at_once(tmp_path):
    first, second, third = [cls("Meta", "size", "color")], [cls("Meta", "left", "right")], [cls("Meta")]
    pages = Pages(tmp_path, {"a.py": first, "b.py": second, "c.py": third})
    pages.sync({"x.py": second, "y.py": [cls("Meta", "size", "color", "weight")], "z.py": third})
    assert pages.entities() == {
        "x_Meta": "text of entities/b_Meta.md", "y_Meta": "text of entities/a_Meta.md", "z_Meta": "text of entities/c_Meta.md"}
    # Two equal classes in two files: nobody can tell which one went where.
    pages.sync({"x.py": third, "y.py": third})
    pages.write({f"entities/{name}_Meta": f"text of {name}" for name in "xy"})
    pages.sync({"v.py": third, "w.py": third})
    assert {pages.entities()[name] for name in ("v_Meta", "w_Meta")} == {""}


@pytest.mark.parametrize(("old", "new", "same"), [
    ("unit.py", "src/unit.rs", False), ("unit.js", "src/unit.ts", True), ("unit.py", "src/unit.py", True),
])
def test_other_language_means_another_declaration(tmp_path, old, new, same):
    pages = Pages(tmp_path, {old: [cls("Unit", "factor")]})
    pages.sync({new: [cls("Unit", "factor")]})
    if same:
        assert pages.texts == {path: f"text of {path}" for path in ("entities/Unit.md", "modules/unit.md")}
    else:
        assert pages.texts == {
            "entities/Unit.md": "", "entities/unit_Unit.md": "text of entities/Unit.md",
            "modules/unit.md": "", "modules/unit_py.md": "text of modules/unit.md",
        }


def test_returning_file_continues_its_pages(tmp_path):
    files = {"app.py": [NEW, cls("Shop", "run")], "other.py": []}
    pages = Pages(tmp_path, files)
    texts = dict(pages.texts)
    pages.sync({"other.py": []})
    assert pages.entities() == {"Box": "former: text of entities/Box.md", "Shop": "former: text of entities/Shop.md"}
    plan = pages.sync(files)
    assert pages.texts == texts and not plan.retained


def test_another_file_with_the_same_path_gets_pages_of_its_own(tmp_path):
    """A file takes its record with it, so nobody can tell which of the old texts are still true."""
    pages = Pages(tmp_path, {"app.py": [NEW, cls("Shop", "run")], "other.py": []})
    pages.sync({"other.py": []})
    changed = {"app.py": [cls("Shop", "run", "stop")], "other.py": []}
    plan = pages.sync(changed)
    assert pages.entities() == {"Box": "former: text of entities/Box.md", "Shop": "",
                                "Shop_2": "former: text of entities/Shop.md"}
    assert pages.texts["modules/app.md"] == "" and pages.texts["modules/app_py.md"] == "text of modules/app.md"
    # The file exists again, so its missing classes are former members and no longer pages of a missing file.
    assert {page.final_path: page.retired for page in plan.retained} == {
        "entities/Box.md": True, "entities/Shop_2.md": True, "modules/app_py.md": False}
    # The same can happen again. No page is in the way, and none loses its text.
    pages.write({"modules/app": "second text"})
    assert not pages.sync(changed).staged_moves
    pages.sync({"other.py": []})
    pages.sync({"app.py": [cls("Shop", "third")], "other.py": []})
    assert {path: text for path, text in pages.texts.items() if path.startswith("modules/app")} == {
        "modules/app.md": "", "modules/app_py.md": "text of modules/app.md", "modules/app_2.md": "second text"}


def test_file_returns_after_another_one_has_had_its_path(tmp_path):
    pages = Pages(tmp_path, {"app.py": [NEW], "other.py": []})
    pages.sync({"other.py": []})
    pages.sync({"app.py": [OLD], "other.py": []})
    pages.write({"modules/app": "text on the second one"})
    pages.sync({"other.py": []})
    pages.sync({"app.py": [NEW], "other.py": []})
    assert pages.texts["modules/app.md"] == "text of modules/app.md" and pages.entities()["Box"] == "text of entities/Box.md"
    assert "text on the second one" in pages.texts.values()


def test_page_of_a_replaced_file_can_make_room_once_more(tmp_path):
    pages = Pages(tmp_path, {"app.py": [NEW], "other.py": []})
    pages.sync({"other.py": []})
    pages.sync({"app.py": [OLD], "other.py": []})
    assert pages.texts["modules/app_py.md"] == "text of modules/app.md"
    # The name that it has now is the one of another file. The current app.py has its own page.
    pages.write({"modules/app": "current text"})
    pages.sync({"app.py": [OLD], "app_py.py": [], "other.py": []})
    assert {path: text for path, text in pages.texts.items() if path.startswith("modules/app")} == {
        "modules/app.md": "current text", "modules/app_py.md": "", "modules/app_2.md": "text of modules/app.md"}


def test_file_that_takes_the_path_of_another_one_brings_its_own_text(tmp_path):
    config, helpers = [cls("Parser", "parse", "load")], [cls("Slug", "make", "check")]
    pages = Pages(tmp_path, {"utils.py": config, "helpers.py": helpers})
    pages.sync({"config.py": config, "helpers.py": helpers})
    pages.sync({"config.py": config, "utils.py": helpers})
    assert pages.texts["modules/utils.md"] == "" and pages.texts["modules/utils_py.md"] == "text of modules/utils.md"
    assert pages.entities() == {"Parser": "text of entities/Parser.md", "Slug": "text of entities/Slug.md"}


def test_former_page_makes_room_under_a_telling_name(tmp_path):
    pages = Pages(tmp_path, {"app.py": [cls("Shop", "run"), cls("app_Shop")], "other.py": []})
    pages.sync({"app.py": [cls("app_Shop")], "other.py": []})
    assert pages.entities()["Shop"] == "former: text of entities/Shop.md"
    plan = pages.sync({"app.py": [cls("app_Shop")], "other.py": [], "new.py": [cls("Shop", "sell")]})
    assert pages.entities() == {"Shop": "", "app_Shop": "text of entities/app_Shop.md",
                                "app_Shop_2": "former: text of entities/Shop.md"}
    assert plan.retained_moves == {"entities/Shop.md": "entities/app_Shop_2.md"}
    assert {"entities/Shop.md", "entities/app_Shop_2.md"} <= plan.affected_paths
    again = pages.sync({"app.py": [cls("app_Shop")], "other.py": [], "new.py": [cls("Shop", "sell")]})
    assert not again.staged_moves and not again.retained_moves


def test_former_module_makes_room(tmp_path):
    pages = Pages(tmp_path, {"app.py": [], "app_py.py": [], "other.py": []})
    pages.sync({"app_py.py": [], "other.py": []})
    pages.sync({"app_py.py": [], "other.py": [], "lib/app.py": []})
    assert pages.texts["modules/app.md"] == "" and pages.texts["modules/app_py.md"] == "text of modules/app_py.md"
    assert pages.texts["modules/app_2.md"] == "text of modules/app.md"


def test_page_of_somebody_else_is_never_moved(tmp_path):
    from llm_wiki_cli.services.sync_transitions import PageTransitionError

    pages = Pages(tmp_path, {"app.py": []})
    pages.write({"entities/Shop": "a page without a record"})
    (tmp_path / "entities/Shop.md").write_text("page")
    with pytest.raises(PageTransitionError, match="no verified outgoing owner"):
        pages.sync({"app.py": [cls("Shop")]})


FILES = ("app.py", "lib/app.py", "shop.py", "a/util.py", "web/ui.ts", "web/ui.js", "core.rs")
NAMES = ("Shop", "_Shop", "Box", "box", "Unit")


def _change(rng, files, count):
    """Move, copy, rename, add and remove classes and files. Every class has members of its own."""
    files = {path: list(classes) for path, classes in files.items()}
    for _ in range(rng.randint(1, 3)):
        filled = [path for path, classes in files.items() if classes]
        kind = rng.choice(("add", "drop", "move", "file", "delete", "rename", "shuffle", "copy"))
        path = rng.choice(filled or list(files))
        if kind == "add":
            files[path].insert(rng.randint(0, 1), cls(rng.choice(NAMES), f"m{next(count)}"))
        elif kind in ("drop", "copy") and filled:
            index = rng.randrange(len(files[path]))
            files[path].insert(index, dict(files[path][index])) if kind == "copy" else files[path].pop(index)
        elif kind == "move" and filled:
            files[rng.choice(list(files))].append(files[path].pop(rng.randrange(len(files[path]))))
        elif kind == "file" and (new := rng.choice(FILES)) not in files:
            files[new] = files.pop(path)
        elif kind == "delete" and len(files) > 1:
            files.pop(path)
        elif kind == "rename" and filled:
            index = rng.randrange(len(files[path]))
            files[path][index] = {**files[path][index], "name": rng.choice(NAMES)}
        elif kind == "shuffle":
            rng.shuffle(files[path])
    return files


def _classes(files):
    """Return the file and name of every class that has no copy."""
    found = {}
    for path, classes in files.items():
        for item in classes:
            found.setdefault(item["methods"][0]["name"], []).append((path, item["name"]))
    return {member: places[0] for member, places in found.items() if len(places) == 1}


@pytest.mark.parametrize("old, new, moves", [
    (SHOP, cls("Shop", "sell", doc="A workshop."), True), (SHOP, cls("Shop", "repair", doc="A shop.\n\nIt has changed."), True),
    (SHOP, cls("Shop", "repair", doc="A workshop."), False), (SHOP, cls("Shop", "sell", "a", "b"), True),
    # Without two descriptions, only members can tell. If one has none, the name is all there is.
    (SHOP, cls("Shop", "repair"), False), (cls("Shop", "sell"), cls("Shop", "repair"), False),
    (SHOP, cls("Shop"), True), (cls("Shop"), cls("Shop", "repair"), True), (cls("Shop"), cls("Shop"), True),
    # Many exceptions have only a docstring, and people change its wording.
    (cls("Shop", doc="Raised if a shop fails."), cls("Shop", doc="Raised when the shop fails."), True),
    (cls("Shop", doc="Shop Failure."), cls("Shop", doc="A shop failure."), True), (SHOP, cls("Shop", doc="A workshop."), False),
    # As soon as one of them has members, the words alone do not count.
    (cls("Shop", doc="Raised if a shop fails."), cls("Shop", "code", doc="Raised when the shop fails."), False),
])
def test_name_that_nobody_else_uses_is_enough_unless_nothing_else_fits(tmp_path, old, new, moves):
    pages = Pages(tmp_path, {"app.py": [old], "main.py": []})
    pages.sync({"app.py": [], "main.py": [new]})
    assert pages.entities() == ({"Shop": "text of entities/Shop.md"} if moves else
                                {"Shop": "", "app_Shop": "former: text of entities/Shop.md"})
    # A file that stays knows what its class was like. The class can return in the same way.
    pages = Pages(_folder(tmp_path), {"app.py": [old]})
    pages.sync({"app.py": []})
    pages.sync({"app.py": [new]})
    assert pages.entities() == ({"Shop": "text of entities/Shop.md"} if moves else
                                {"Shop": "", "Shop_2": "former: text of entities/Shop.md"})


def test_words_tell_two_exceptions_in_different_files_apart(tmp_path):
    pages = Pages(tmp_path, {"shop.py": [cls("NotFound", doc="The article is sold out.")], "mail.py": []})
    pages.sync({"shop.py": [], "mail.py": [cls("NotFound", doc="No mail server answers.")]})
    assert pages.entities() == {"NotFound": "", "shop_NotFound": "former: text of entities/NotFound.md"}


@pytest.mark.parametrize("new, moves", [(cls("Shop", "sell"), True), (cls("Shop", "repair", doc="A workshop."), False)])
def test_class_in_a_file_with_the_same_name_can_be_another_one(tmp_path, new, moves):
    """The page has the name of its module, which only the folder tells from the new one."""
    other = cls("Shop", "lend", doc="A library.")
    pages = Pages(tmp_path, {"a/store.py": [cls("Shop", "sell", doc="A shop.")], "b/other.py": [other]})
    pages.sync({"c/store.py": [new], "b/other.py": [other]})
    assert pages.entities()["store_Shop"] == ("text of entities/store_Shop.md" if moves else "")
    assert moves or "former: text of entities/store_Shop.md" in pages.entities().values()


_COMMAND = ("help", "add_arguments", "handle")


@pytest.mark.parametrize("old, new, others, moves", [
    # The summary line tells a class from all others, whatever else has changed.
    (cls("Box", "a", doc="A box.\n\nMore."), cls("Box", "z", doc="A box.\n\nLess."), [cls("Box", "b", doc="B.")], True),
    (cls("Box", "a", doc="A box."), cls("Box", "z", doc="A box."), [cls("Box", "b", doc="A box.")], False),
    # Somebody has wrapped the text anew. In the second case, the end of the sentence has changed.
    (cls("Box", "a", doc="A box that holds\nthings of any kind.\n\nMore."), cls("Box", "z", doc="A box that\nholds things of any kind."),
     [cls("Box", "b", doc="A box that has a lid.")], True),
    (cls("Box", "a", doc="A box that holds\nthings of any kind."), cls("Box", "z", doc="A box that holds\nletters."),
     [cls("Box", "b", doc="A box that has a lid.")], True),
    (cls("Box", "a", "b", doc="A box."), cls("Box", "a", "b", doc="Another box."), [cls("Box", "x", doc="B.")], False),
    # Two members that no other class with this name has can tell as well, if they are not only a small part.
    (cls("Box", "a", "b"), cls("Box", "a", "b", "c", doc="Now with a text."), [cls("Box", "x")], True),
    (cls("Box", "a", "b", "c"), cls("Box", "a", "b", "d"), [cls("Box", "x")], True),
    (cls("Box", "a", "b", "c", "d"), cls("Box", "a", "b", "e"), [cls("Box", "x")], False),
    (cls("Box", "a"), cls("Box", "a"), [cls("Box", "x")], False),
    (cls("Box", "a", "b", "x"), cls("Box", "a", "b", "y"), [cls("Box", "x", "y")], True),
    (cls("Box", "__init__", "__repr__", "a"), cls("Box", "__init__", "__repr__", "b"), [cls("Box", "x")], False),
    (cls("Box", "constructor", "new", "a"), cls("Box", "constructor", "new", "b"), [cls("Box", "x")], False),
    # What other classes have as well does not count against it either.
    (cls("Box", "a", "b", "x", "y", "z"), cls("Box", "a", "b"), [cls("Box", "x", "y", "z")], True),
    # Frameworks prescribe names. They say nothing if other classes have them, too.
    (cls("Command", *_COMMAND, doc="Delete old sessions."), cls("Command", *_COMMAND, doc="Send invoices."),
     [cls("Command", *_COMMAND, doc="Load data.")], False),
    (cls("Command", *_COMMAND), cls("Command", *_COMMAND), [cls("Command", *_COMMAND)], False),
    (cls("Props", "className", "user", "avatar", "onSelect"), cls("Props", "className", "invoices"),
     [cls("Props", "label", "onClick")], False),
])
def test_shared_name_needs_evidence_that_no_other_class_has(tmp_path, old, new, others, moves):
    rest = {f"o{number}.py": [item] for number, item in enumerate(others)}
    name = old["name"]
    pages = Pages(tmp_path, {"a.py": [old], **rest})
    # The new file has something else, so it is not the old one with another name.
    pages.sync({"n.py": [new, cls("Extra")], **rest})
    text = f"text of entities/a_{name}.md"
    assert pages.entities()[f"n_{name}"] == (text if moves else "")
    assert moves or pages.entities()[f"a_{name}"] == f"former: {text}"


@pytest.mark.parametrize("new", [cls("Box", "c", doc="C."), cls("Box", "c")])
def test_new_class_does_not_continue_another_one_that_was_beside_a_moved_one(tmp_path, new):
    first, second = cls("Box", "a", doc="A."), cls("Box", "b", doc="B.")
    pages = Pages(tmp_path, {"old.py": [first, second]})
    pages.sync({"new.py": [new, second]})
    assert pages.entities() == {
        "Box": "", "Box_2": "text of entities/Box_2.md", "old_Box": "former: text of entities/Box.md"}


def test_same_description_is_a_better_sign_than_the_same_members(tmp_path):
    pages = Pages(tmp_path, {"a.py": [cls("Box", "a", "b", doc="A box.")], "o.py": [cls("Box", "x")]})
    pages.sync({"m.py": [cls("Box", "a", "b")], "n.py": [cls("Box", "c", "d", doc="A box.")], "o.py": [cls("Box", "x")]})
    assert pages.entities() == {
        "m_Box": "", "n_Box": "text of entities/a_Box.md", "o_Box": "text of entities/o_Box.md"}


def test_former_definition_does_not_return_for_a_single_common_member(tmp_path):
    pages = Pages(tmp_path, {"app.py": [cls("Box", "a", "b", "c", "d"), OLD]})
    pages.sync({"app.py": [OLD]})
    pages.sync({"app.py": [OLD, cls("Box", "a", "x", "y", "z")]})
    assert pages.entities() == {
        "Box": "text of entities/Box_2.md", "Box_2": "", "Box_3": "former: text of entities/Box.md"}


def test_one_class_does_not_move_to_two_files(tmp_path):
    old, other = cls("Box", "a", "b", "c", "d"), cls("Box", "x")
    pages = Pages(tmp_path, {"a.py": [old], "o.py": [other]})
    pages.sync({"b.py": [cls("Box", "a", "b")], "c.py": [cls("Box", "c", "d")], "o.py": [other]})
    assert {name: text for name, text in pages.entities().items() if name != "o_Box"} == {
        "a_Box": "former: text of entities/a_Box.md", "b_Box": "", "c_Box": ""}


def test_file_that_only_gets_another_name_keeps_the_text_of_an_ordinary_class(tmp_path):
    command = cls("Command", *_COMMAND)
    pages = Pages(tmp_path, {"clean.py": [command, cls("Old")], "load.py": [command]})
    pages.sync({"purge.py": [command, cls("Old")], "load.py": [command]})
    assert pages.entities()["purge_Command"] == "text of entities/clean_Command.md"
    # Two files with this content came, and nobody can tell which one it is.
    pages.sync({"p.py": [command, cls("Old")], "q.py": [command, cls("Old")], "load.py": [command]})
    assert pages.entities()["p_Command"] == pages.entities()["q_Command"] == ""


def test_report_names_a_class_only_if_a_single_one_has_moved(tmp_path):
    first, second = cls("Box", "a", doc="A."), cls("Box", "b", doc="B.")
    pages = Pages(tmp_path, {"a.py": [first], "b.py": [second], "keep.py": [cls("Shop")]})
    pages.sync({"c.py": [first], "d.py": [second], "main.py": [cls("Shop")]})
    assert pages.entities()["c_Box"] == "text of entities/a_Box.md" and pages.entities()["d_Box"] == "text of entities/b_Box.md"
    assert pages.reported == {"Shop": ("keep.py", "main.py")}


def test_equal_former_definition_does_not_return_before_a_live_one(tmp_path):
    twin = cls("Box", "open", doc="A box.")
    pages = Pages(tmp_path, {"app.py": [twin, twin]})
    pages.sync({"app.py": [twin]})
    pages.sync({"app.py": [cls("Box", "other"), twin]})
    assert pages.entities() == {
        "Box": "", "Box_2": "text of entities/Box.md", "Box_3": "former: text of entities/Box_2.md"}


def test_module_page_stays_with_a_file_that_is_still_there(tmp_path):
    pages = Pages(tmp_path, {"app.ts": []})
    pages.sync({"app.js": [], "app.ts": []})
    texts = {pages.current[path][0]: text for path, text in pages.texts.items()}
    assert texts == {"app.js": "", "app.ts": "text of modules/app.md"}


@pytest.mark.parametrize("classes, moves", [
    (("Shop", "Till"), True), (("Shop", "Till", "Safe"), True), ((), True), (("Letter",), False),
])
def test_module_that_moves_to_another_folder_keeps_its_page(tmp_path, classes, moves):
    pages = Pages(tmp_path, {"a/store.py": [cls("Shop"), cls("Till")]})
    pages.sync({"b/store.py": [cls(name) for name in classes]})
    # Nothing but the name connects a file with entirely other contents.
    assert pages.texts["modules/store.md"] == ("text of modules/store.md" if moves else "")
    assert moves or pages.texts["modules/a_store.md"] == "text of modules/store.md"


@pytest.mark.parametrize("doc, moves", [("All limits of the shop.", True), ("Colors of the user interface.", False)])
def test_file_without_classes_keeps_its_page_if_only_the_wording_is_new(tmp_path, doc, moves):
    pages = Pages(tmp_path, {"db/limits.py": {"module_docstring": "Limits of the shop.", "classes": []}})
    pages.sync({"core/limits.py": {"module_docstring": doc, "classes": []}})
    assert pages.texts["modules/limits.md"] == ("text of modules/limits.md" if moves else "")
    assert moves or pages.texts["modules/db_limits.md"] == "text of modules/limits.md"


def test_module_name_can_be_that_of_another_file(tmp_path):
    pages = Pages(tmp_path, {"a_b.py": [], "c.py": []})
    pages.sync({"a_b.py": [], "c.py": [], "a/b.py": [], "x/b.py": []})
    texts = {pages.current[path][0]: text for path, text in pages.texts.items()}
    assert texts == {"a_b.py": "text of modules/a_b.md", "c.py": "text of modules/c.md", "a/b.py": "", "x/b.py": ""}


def test_former_definition_gives_its_number_only_to_a_current_one(tmp_path):
    first, second = cls("Box", "a", doc="A."), cls("Box", "b", doc="B.")
    pages = Pages(tmp_path, {"app.py": [first, second], "tool.py": [cls("Box", "c", doc="C.")]})
    pages.sync({"tool.py": [cls("Box", "c", doc="C.")]})
    plan = pages.sync({"app.py": [cls("Box", "c", doc="C.")]})
    assert {page.recorded.occurrence: page.owner.occurrence for page in plan.retained if page.owner.scope == "entity"} == {1: 3, 2: 2}
    assert sorted(pages.entities().values()) == [
        "former: text of entities/app_Box.md", "former: text of entities/app_Box_2.md", "text of entities/tool_Box.md"]


def test_two_owners_of_one_page_are_an_error(tmp_path):
    pages = Pages(tmp_path, {"app.py": [cls("Box")], "main.py": [cls("Shop")]})
    assert pages.manifest is not None
    pages.manifest.sources["main.py"]["entity_pages"] = {"Shop": "Box"}
    with pytest.raises(SourceRetirementError, match="ambiguous ownership: 'entities/Box.md'"):
        pages.sync({"app.py": [], "main.py": [cls("Shop")]})


def test_changed_definition_continues_if_nothing_speaks_against_it(tmp_path):
    pages = Pages(tmp_path, {"app.py": [cls("Box", "a"), cls("Box", "b")]})
    pages.sync({"app.py": [cls("Box", "c"), cls("Box", "b")]})
    assert pages.entities() == {"Box": "text of entities/Box.md", "Box_2": "text of entities/Box_2.md"}


def test_class_that_has_moved_is_not_continued_by_another_one_with_its_page_name(tmp_path):
    shop = cls("Shop", "sell", "lend", doc="A shop.")
    pages = Pages(tmp_path, {"a/unit.py": [shop], "other.py": [cls("Shop", "paint")]})
    pages.sync({"c.py": [shop], "b/unit.py": [cls("Shop", "sell")], "other.py": [cls("Shop", "paint")]})
    assert pages.entities() == {
        "c_Shop": "text of entities/unit_Shop.md", "other_Shop": "text of entities/other_Shop.md", "unit_Shop": ""}


def test_former_page_does_not_take_the_name_of_a_deleted_one(tmp_path):
    pages = Pages(tmp_path, {"app.py": [cls("Box", "a"), cls("Box", "b"), cls("Box", "c")]})
    pages.sync({"app.py": []})
    del pages.texts["entities/Box_3.md"]
    (tmp_path / "entities/Box_3.md").unlink()
    pages.sync({"app.py": [cls("Box", "x", doc="Another one.")]})
    assert pages.entities() == {
        "Box": "", "Box_2": "former: text of entities/Box_2.md", "app_Box_3": "former: text of entities/Box.md"}


@pytest.mark.parametrize("before, after", [
    # A sign has to be unique among the earlier files as well as among the present ones.
    ({"a.py": "A shop.", "b.py": "A shop."}, {"c.py": "A shop."}), ({"a.py": "A shop."}, {"b.py": "A shop.", "c.py": "A shop."}),
])
def test_description_that_several_classes_share_is_no_sign(tmp_path, before, after):
    other = {"other.py": [cls("Shop", "paint", doc="Another one.")]}
    pages = Pages(tmp_path, {**other, **{path: [cls("Shop", doc=doc)] for path, doc in before.items()}})
    pages.sync({**other, **{path: [cls("Shop", doc=doc)] for path, doc in after.items()}})
    assert [text for name, text in pages.entities().items() if name[0] in "abc" and not text.startswith("former")] == [""] * len(after)


def test_only_one_file_continues_the_classes_of_another(tmp_path):
    shops = [cls("Shop", "sell", "lend"), cls("Shop", "repair")]
    pages = Pages(tmp_path, {"core/shop.py": shops, "util.py": [cls("Shop", "paint")]})
    # The new file gets the page name of the moved class, but the moved class resembles it.
    pages.sync({"main.py": shops, "shop.py": [cls("Shop", "other")], "util.py": [cls("Shop", "paint")]})
    assert pages.entities() == {
        "main_Shop": "text of entities/shop_Shop.md", "main_Shop_2": "text of entities/shop_Shop_2.md",
        "shop_Shop": "", "util_Shop": "text of entities/util_Shop.md",
    }


@pytest.mark.parametrize("first", [0, 1])
def test_only_definition_that_looks_like_the_former_one_is_this_one(tmp_path, first):
    twins = [cls("Lock", "handle", doc="On Windows.", acquire="Asks msvcrt."), cls("Lock", "fileno", doc="On Unix.", acquire="Calls flock.")]
    pages = Pages(tmp_path, {"app.py": twins})
    texts = [pages.texts["entities/Lock.md"], pages.texts["entities/Lock_2.md"]]
    pages.sync({"app.py": [twins[first]]})
    pages.sync({"app.py": [twins[1 - first]]})
    assert pages.texts["entities/Lock.md"] == texts[1 - first]
    assert pages.entities()["Lock_2"] == f"former: {texts[first]}"
    pages.sync({"app.py": twins})
    assert pages.entities() == {"Lock": texts[0], "Lock_2": texts[1]}


# Versions of a class for two systems often have the same methods, the same description or both.
VERSIONS = [
    (cls("Lock", "acquire", doc="On Windows."), cls("Lock", "acquire", doc="On Unix.")),
    (cls("Lock", doc="A lock.", acquire="Asks msvcrt.", handle="The handle."), cls("Lock", doc="A lock.", acquire="Calls flock.", fileno="The number.")),
    (cls("Lock", doc="A lock.", acquire="Asks msvcrt."), cls("Lock", doc="A lock.", acquire="Calls flock.")),
    (cls("Lock", "close", acquire="Asks msvcrt."), cls("Lock", "close", acquire="Calls flock.")),
    (cls("Lock", doc="A lock.", acquire="Asks msvcrt.", release="Gives it back."), cls("Lock", doc="A lock.", acquire="Calls flock.", release="Gives it back.")),
]
LOCK, LOCK_2, LOCK_3 = (f"text of entities/{page}.md" for page in ("Lock", "Lock_2", "Lock_3"))
TOOL = cls("Lock", "drill", doc="Something else.")  # Another class with the same name stays in the file all the time.


@pytest.mark.parametrize("last, former", [
    VERSIONS[1], (cls("Lock", acquire="Asks msvcrt.", release="Tells msvcrt."), cls("Lock", acquire="Calls flock.", release="Unlocks it."))])
@pytest.mark.parametrize("changed", [False, True])
@pytest.mark.parametrize("beside", [[], [TOOL]])
def test_former_version_of_a_class_is_back(tmp_path, last, former, changed, beside):
    pages = Pages(tmp_path, {"app.py": [last, former, *beside]})
    pages.sync({"app.py": [last, *beside]})
    now = {**former, "methods": [*former["methods"], *cls("", "drain")["methods"]]} if changed else former
    pages.sync({"app.py": [now, *beside]})
    assert pages.entities()["Lock"] == LOCK_2 and f"former: {LOCK}" in pages.entities().values()
    pages.sync({"app.py": [last, now, *beside]})
    assert pages.entities() == {"Lock": LOCK, "Lock_2": LOCK_2, **({"Lock_3": LOCK_3} if beside else {})}


@pytest.mark.parametrize("last, former, now", [
    # One text is all that speaks for the former version. An edit can also make it the same.
    *((last, former, now) for last, former in (VERSIONS[0], *VERSIONS[2:])
      for now in (former, {**former, "methods": [*former["methods"], *cls("", "drain")["methods"]]})),
    (cls("Lock", "acquire", doc="A lock, for Windows."), cls("Lock", "acquire", doc="A lock."), cls("Lock", "acquire", doc="A lock.")),
    (cls("Lock", "acquire"), cls("Lock", "acquire", doc="A lock."), cls("Lock", "acquire", doc="A lock.")),
    (cls("Lock", acquire="Asks msvcrt."), cls("Lock", acquire="Takes it."), cls("Lock", acquire="Takes it.")),
    # It gets a method that the former version had, or some of them, also if somebody has copied the text.
    *((last, former, {**last, "methods": [*last["methods"], method]}) for last, former in VERSIONS[1:2]
      for method in (former["methods"][1], {**former["methods"][1], "docstring": "Another text."})),
    (cls("Lock", acquire="Asks msvcrt."), cls("Lock", acquire="Calls flock.", fileno="The number.", block="Waits.", share="Shares it."),
     cls("Lock", acquire="Asks msvcrt.", fileno="The number.", block="Waits.")),
    (cls("Lock", "acquire", doc="A lock."), cls("Lock", "acquire", "fileno", doc="A lock."), cls("Lock", "acquire", "fileno", doc="A lock.")),
    (cls("Lock", "acquire"), cls("Lock", "acquire", "fileno"), cls("Lock", "acquire", "fileno")),
    # It loses a method that the former version never had, or it gets another name or base.
    (cls("Lock", "acquire", "handle", doc="A lock."), cls("Lock", "acquire", doc="A lock."), cls("Lock", "acquire", doc="A lock.")),
    (cls("Lock", "acquire", "handle", doc="A lock."), cls("Lock", "acquire", "fileno", doc="A lock."), cls("Lock", "acquire", "fileno", doc="A lock.")),
    (cls("Lock", doc="A lock.", bases=["Windows"]), cls("Lock", doc="A lock.", bases=["Unix"]), cls("Lock", doc="A lock.", bases=["Unix"])),
    # It has something from both. It is an edited version then.
    (cls("Lock", doc="Last.", acquire="Asks msvcrt.", handle="The handle."), cls("Lock", doc="Former.", acquire="Calls flock.", fileno="The number."),
     cls("Lock", doc="Former.", acquire="Asks msvcrt.", fileno="The number.")),
    (cls("Lock", "a", "b", doc="Last."), cls("Lock", "a", doc="Former."), cls("Lock", "a", doc="Last.")),
    (cls("Lock", "a", "b", doc="Last."), cls("Lock", "a", "c", doc="Former."), cls("Lock", "a", "b", doc="Former.")),
    # Nothing but the names of some methods has changed, or of all.
    (cls("Lock", "x", "y", "z"), cls("Lock", "a", "b", "c"), cls("Lock", "a", "b", "c")),
    (cls("Lock", "x", "y", "z"), cls("Lock", "a", "b", "c"), cls("Lock", "a", "b", "x")),
])
@pytest.mark.parametrize("beside", [[], [TOOL]])
def test_edited_class_keeps_its_page_whatever_a_former_version_had(tmp_path, last, former, now, beside):
    pages = Pages(tmp_path, {"app.py": [last, former, *beside]})
    pages.sync({"app.py": [last, *beside]})
    pages.sync({"app.py": [now, *beside]})
    assert pages.entities()["Lock"] == LOCK and f"former: {LOCK_2}" in pages.entities().values()
    pages.sync({"app.py": [last, former, *beside]})  # Somebody takes everything back.
    assert pages.entities() == {"Lock": LOCK, "Lock_2": LOCK_2, **({"Lock_3": LOCK_3} if beside else {})}


@pytest.mark.parametrize("stays, goes", [*VERSIONS, *((second, first) for first, second in VERSIONS)])
def test_version_gets_a_method_of_another_one_that_goes_at_the_same_time(tmp_path, stays, goes):
    pages = Pages(tmp_path, {"app.py": [stays, goes]})
    now = {**stays, "methods": [*stays["methods"], {"name": "drain", "signature": "()", "docstring": "Waits."}]}
    pages.sync({"app.py": [now, {**goes, "methods": [*goes["methods"], {"name": "drain", "signature": "()", "docstring": ""}]}]})
    pages.sync({"app.py": [{**now, "methods": [*now["methods"], *(m for m in goes["methods"] if m["name"] not in str(now))]}]})
    assert pages.entities() == {"Lock": LOCK, "Lock_2": f"former: {LOCK_2}"}


@pytest.mark.parametrize("seed", range(60))
def test_one_edit_at_a_time_never_mixes_up_versions_of_a_class(tmp_path, seed):
    """Every page has the name of its version as its text, so it is always known which one belongs where."""
    rng, number = random.Random(seed), iter(range(10**6))
    documented, same = rng.random() < .6, rng.random() < .5

    def text(kind):
        return f"{kind} {next(number)}" if documented or kind == "description" and not same else ""

    versions = {name: {"description": text("description") if not same else "The same.", "methods": {
        **{method: text(method) for method in ("acquire", "release")},
        **{method: text(method) for method in rng.sample(("handle", "fileno", "close"), rng.randint(0, 2))}}} for name in ("windows", "unix", "mac")}
    here = list(versions)

    def source():
        return {"app.py": [cls("Lock", doc=versions[name]["description"], **versions[name]["methods"]) for name in here]}

    pages = Pages(tmp_path, source())
    pages.write({f"entities/Lock{'' if place == 1 else f'_{place}'}": name for place, name in enumerate(here, 1)})
    for _ in range(8):
        name = rng.choice(here)
        methods, others = versions[name]["methods"], [m for other in versions for m in versions[other]["methods"]]
        change = rng.choice(("remove", "back", "description", "text", "add", "add", "lose", "rename"))
        if change == "remove" and len(here) > 1:
            here.remove(name)
        elif change == "back" and len(here) < len(versions):  # It comes back as it was, in any place.
            here.insert(rng.randint(0, len(here)), rng.choice([other for other in versions if other not in here]))
        elif change == "description" and not same:
            versions[name]["description"] = text("description")
        elif change == "text":
            methods[rng.choice(list(methods))] = text("text")
        elif change == "lose" and len(methods) > 1:
            del methods[rng.choice(list(methods))]
        else:  # A new method, or a new name for one. Another version can have it as well.
            if change == "rename":
                del methods[rng.choice(list(methods))]
            method = rng.choice((*others, f"method_{next(number)}"))
            methods[method] = methods.get(method) or text(method)
        known = [[*versions[other]["methods"].items(), versions[other]["description"]] for other in versions]
        if any(known.count(row) > 1 for row in known):
            break  # Two versions look the same now. Nobody can tell them apart from here on.
        pages.sync(source())
        assert [pages.entities()[f"Lock{'' if place == 1 else f'_{place}'}"] for place in range(1, len(here) + 1)] == here, (change, name)


W, U, M, B = "about windows", "about unix", "about mac", "about bsd"  # The text of each page says which version it belongs to.


def lock(*methods, doc="A lock."):
    return cls("Lock", "acquire", "release", *methods, doc=doc)


def told(*methods, doc="A lock.", acquire="Takes it.", release="Gives it back."):
    """All versions say the same about what they have in common."""
    return cls("Lock", *methods, doc=doc, acquire=acquire, release=release)


FLOCK = cls("Lock", doc="A lock.", acquire="Calls flock.", release="Unlocks with flock.", fileno="The number.")


@pytest.mark.parametrize("history", [
    # Each one gets a method. The first one gets it from the other one.
    [{W: lock(), U: lock("fileno")}, {W: lock("fileno"), U: lock("fileno", "close")}],
    [{W: lock(), U: lock("fileno", "close")}, {W: lock("fileno", "close"), U: lock("fileno", "close", "wait", "owner")}],
    [{W: lock(doc="Uses msvcrt."), U: lock("fileno", "close", doc="Uses flock.")},
     {W: lock("fileno", "close", doc="Uses msvcrt."), U: lock("fileno", "close", "wait", "owner", doc="Uses flock.")}],
    [{W: lock(), U: lock(*"abc")}, {W: lock(*"abc"), U: lock(*"abcdef")}],
    [{W: told(), U: cls("Lock", doc="A lock.", acquire="Takes it.", release="Gives it back.", fileno="The number.")},
     {W: cls("Lock", doc="A lock.", acquire="Takes it.", release="Gives it back.", fileno="The number."),
      U: cls("Lock", "close", doc="A lock.", acquire="Takes it.", release="Gives it back.", fileno="The number.")}],
    [{W: told(), U: told("fileno")}, {W: told("fileno"), U: told("fileno", acquire="Takes the lock and waits for it.")}],
    # The first one gets a method of the other one, and that one gets many.
    [{W: lock(), U: lock("fileno")}, {W: lock("fileno"), U: lock("fileno", *"abcd")}],
    # Both look the same, and only one of them is edited. Two methods get other names, or many new ones come.
    [{W: lock(), U: lock()}, {W: lock(), U: cls("Lock", "lock", "unlock", doc="A lock.")}],
    [{W: lock(), U: lock()}, {W: cls("Lock", "lock", "unlock", doc="A lock."), U: lock()}],
    [{W: told(), U: told()}, {W: told(), U: told(*"abcdef", doc="Another text.")}],
    [{W: cls("Lock", "acquire", "release"), U: cls("Lock", "acquire", "release")}, {W: cls("Lock", "acquire", "release"), U: cls("Lock", *"abcd")}],
    # An edit makes one the same as the other one.
    [{W: lock("fileno"), U: lock()}, {W: lock(), U: lock()}],
    [{W: lock(), U: lock("fileno")}, {W: lock(), U: lock()}],
    [{W: lock(doc="A lock, for Windows."), U: lock()}, {W: lock(), U: lock()}],
    [{W: lock("a", "b", "c", "d", doc="A lock, for Windows."), U: lock()}, {W: lock(), U: lock()}],
    # One comes back as it was, and the other one is edited in the same commit.
    [{W: lock(), U: lock("fileno")}, {W: lock()}, {W: lock("close", "wait"), U: lock("fileno")}],
    [{W: lock("handle"), U: lock()}, {U: lock()}, {W: lock("handle"), U: lock("close", "wait")}],
    # One is gone, and an edit of the other one is taken back.
    [{W: lock(), U: lock("fileno")}, {U: lock("fileno")}, {U: lock("fileno", "close", doc="A lock for a file.")}, {U: lock("fileno")}],
    [{W: lock("handle"), U: lock()}, {W: lock("handle")}, {W: lock("handle", "close", doc="A lock for a file.")}, {W: lock("handle")}],
    # One goes, and the other one is edited in the same commit.
    [{W: lock(doc="Uses msvcrt."), U: lock("fileno", "close", doc="Uses flock.")}, {W: lock("fileno", "close", doc="Uses msvcrt.")}],
    [{W: lock(doc="Uses msvcrt."), U: lock(doc="Uses flock.")}, {U: lock(doc="Uses flock on Unix.")}],
    [{W: lock(doc="Uses msvcrt."), U: lock(doc="Uses flock.")}, {W: lock(doc="Uses msvcrt on Windows.")}],
    # The text of a method says more than the names of two others.
    [{W: cls("Lock", "a", "b", acquire="Asks msvcrt."), U: cls("Lock", "c", acquire="Calls flock.")}, {U: cls("Lock", "a", "b", acquire="Calls flock.")}],
    # One is written anew. The only one is back with many more methods.
    [{W: lock("handle"), U: lock("fileno")}, {W: cls("Lock", *"abcde", doc="Something new."), U: lock("fileno")}],
    [{W: cls("Lock", "acquire")}, {}, {W: cls("Lock", "acquire", *"abcdef")}],
    # The one that is left becomes equal to the other one. Then the file is as it was before.
    [{W: cls("Lock", *"abcd"), U: cls("Lock", "a")}, {U: cls("Lock", "a")}, {U: cls("Lock", *"abcd")}, {W: cls("Lock", *"abcd"), U: cls("Lock", "a")}],
    # One goes while another one comes back. Only the names of the methods tell which one it is.
    [{W: cls("Lock", *"abc"), U: cls("Lock", *"def"), M: cls("Lock", *"xyz")}, {W: cls("Lock", *"abc"), U: cls("Lock", *"def")},
     {U: cls("Lock", *"def"), M: cls("Lock", *"xyz")}],
    [{W: cls("Lock", *"abc"), U: cls("Lock", *"def"), M: cls("Lock", *"xyz"), B: cls("Lock", *"xyw")}, {W: cls("Lock", *"abc"), U: cls("Lock", *"def")},
     {U: cls("Lock", *"def"), B: cls("Lock", *"xyw")}],
    # One goes, another one stays as it is, and a new one comes that has little in common with them.
    [{W: cls("Lock", "acquire", "release"), U: cls("Lock", "acquire", "release", "fileno")},
     {U: cls("Lock", "acquire", "release", "fileno"), M: cls("Lock", "enabled", "reason", "warn", "ignore")}],
    [{W: lock(), U: lock("fileno")}, {U: lock("fileno"), M: cls("Lock", *"abcdef", doc="A lock.")}],
    [{W: cls("Lock", "acquire", doc="Uses msvcrt."), U: lock("fileno")}, {U: lock("fileno"), M: cls("Lock", "draw", "paint")}],
    # A near copy of one goes, and a new one comes in front. The one that stays as it is keeps its page.
    [{W: told(), "old windows": told("lock"), U: FLOCK}, {B: cls("Lock", "enabled", "reason", "warn", doc="A lock."), W: told(), U: FLOCK}],
    [{W: lock(), "old windows": lock("lock"), U: FLOCK}, {B: cls("Lock", "enabled", "reason", "warn", doc="A lock."), W: lock(), U: FLOCK}],
    [{W: told(), "old windows": told("lock"), U: FLOCK},
     {M: {**FLOCK, "methods": [*FLOCK["methods"], *cls("", sync="Writes everything.")["methods"]]}, W: told(), U: FLOCK}],
    # A new one has some methods of one that is gone, now or earlier. That is not enough.
    [{W: cls("Lock", *"abc"), U: cls("Lock", *"def")}, {U: cls("Lock", *"def"), M: cls("Lock", *"axyz")}],
    [{W: cls("Lock", *"ab"), U: cls("Lock", *"ac")}, {W: cls("Lock", *"ab")}, {W: cls("Lock", *"ab"), M: cls("Lock", *"acde")}],
    # One comes back with one more method.
    [{W: cls("Lock", *"abc"), U: cls("Lock", *"xyz")}, {W: cls("Lock", *"abc")}, {W: cls("Lock", *"abc"), U: cls("Lock", *"uxyz")}],
    # A copy of one comes in front, and another one is edited in the same commit.
    [{W: told("handle"), U: told("fileno")}, {B: told("handle", "kqueue"), W: told("handle"), U: told("fileno", acquire="Takes the lock and waits for it.")}],
    [{W: lock(), U: lock("fileno")}, {B: lock("kqueue"), W: lock(), U: cls("Lock", "lock", "release", "fileno", doc="A lock.")}],
    [{W: lock(), U: lock("fileno")}, {W: lock(), B: lock(), U: lock("fileno", "close")}],
    # The copy is as close to an edited one as to the one that it was made from.
    [{W: cls("Lock", *"abcdefgh"), U: cls("Lock", *"bcdef")}, {W: cls("Lock", *"abcdefghi"), M: cls("Lock", *"bcdefgh"), U: cls("Lock", *"bcdef")}],
    # One goes, another one stays as it is, and a copy of that one comes. The note on the one that is gone is not for the copy.
    [{W: cls("Lock", doc="A lock.", acquire="Asks msvcrt.", release="Tells msvcrt.", handle="The handle."), U: FLOCK},
     {U: FLOCK, M: {**FLOCK, "methods": [*FLOCK["methods"], *cls("", sync="Writes everything.")["methods"]]}}],
    [{W: cls("Lock", "open", "close"), U: cls("Lock", "acquire", "release")},
     {U: cls("Lock", "acquire", "release"), M: cls("Lock", "acquire", "release", "sync")}],
    [{W: cls("Lock", acquire="Asks msvcrt.", release="Tells msvcrt."), U: cls("Lock", acquire="Calls flock.", release="Unlocks it.")},
     {U: cls("Lock", acquire="Calls flock.", release="Unlocks it."), M: cls("Lock", "sync", acquire="Calls flock.", release="Unlocks it.")}],
    [{U: cls("Lock", doc="A lock.", acquire="Calls flock."), W: cls("Lock", doc="A lock.", acquire="Asks msvcrt.")},
     {M: cls("Lock", "sync", doc="A lock.", acquire="Calls flock."), U: cls("Lock", doc="A lock.", acquire="Calls flock.")}],
    [{W: cls("Lock", "open"), U: cls("Lock", "acquire", "release")},
     {U: cls("Lock", "acquire", "release"), M: cls("Lock", "acquire", "release", "sync")}],
    [{U: lock(), W: cls("Lock", "open", "close", "handle", doc="A lock.")}, {M: lock("sync"), U: lock()}],
    [{W: cls("Lock", "acquire", "open"), U: lock("fileno", "close", doc="")}, {U: lock("fileno", "close", doc=""), M: lock("fileno", "close", "sync", doc="")}],
    # One is gone, and the docstring of the other one gets simpler. Now it is the same as that of the former one.
    [{W: lock(doc="A lock on a file, for Windows."), U: lock(doc="A lock on a file.")}, {W: lock(doc="A lock on a file, for Windows.")},
     {W: lock(doc="A lock on a file.")}],
    # Two that only differ in their code. One is gone, and new words for the other one are taken back.
    [{W: lock(), U: lock()}, {W: lock()}, {W: lock(doc="A lock on a file.")}, {W: lock()}],
    # One is gone, and new words for two texts that both had are taken back.
    [{W: told("handle"), U: told()}, {W: told("handle")}, {W: told("handle", doc="A lock until its release.", acquire="Takes the lock.")}, {W: told("handle")}],
    # One goes, and two methods of the other one get new names. The third name tells which one it is.
    [{W: lock(), U: lock("fileno")}, {U: cls("Lock", "lock", "unlock", "fileno", doc="A lock.")}],
])
def test_commit_can_touch_several_versions_of_a_class(tmp_path, history):
    pages = Pages(tmp_path, {"app.py": [*history[0].values()]})
    known = {name: f"entities/Lock{'' if place == 1 else f'_{place}'}" for place, name in enumerate(history[0], 1)}
    pages.write({page: name for name, page in known.items()})
    for step in history[1:]:
        pages.sync({"app.py": [*step.values()]})
        texts = dict(pages.entities())
        assert [texts.pop(f"Lock{'' if place == 1 else f'_{place}'}") for place in range(1, len(step) + 1)] == [
            name if name in known else "" for name in step]
        assert {*texts.values()} == {f"former: {name}" for name in known if name not in step}


@pytest.mark.parametrize("versions", [1, 2])
def test_versions_move_to_another_file_and_change_a_lot(tmp_path, versions):
    """The other file had a class with this name before, and that one stays a former one."""
    before = [cls("Lock", "acquire", "handle"), cls("Lock", "acquire", "fileno")][:versions]
    after = [cls("Lock", "acquire", "handle", *"abcdef"), cls("Lock", "acquire", "fileno", *"ghijkl")][:versions]
    pages = Pages(tmp_path, {"old.py": before, "new.py": [cls("Lock", "x", "y")], "stays.py": [cls("Tool")]})
    texts = {place: text for path, text in pages.texts.items()
             for source, name, place in [pages.current[path]] if (source, name) == ("old.py", "Lock")}
    pages.sync({"old.py": before, "new.py": [], "stays.py": [cls("Tool")]})
    pages.sync({"old.py": [], "new.py": after, "stays.py": [cls("Tool")]})
    assert {place: pages.texts[path] for path, (source, name, place) in pages.current.items()
            if (source, name) == ("new.py", "Lock")} == texts


def test_versions_move_to_another_file_and_each_gets_a_method(tmp_path):
    """The first one looks like the second one did before."""
    pages = Pages(tmp_path, {"old.py": [lock(), lock("fileno")]})
    pages.sync({"new.py": [lock("fileno"), lock("fileno", "close")]})
    assert pages.entities() == {"Lock": "text of entities/Lock.md", "Lock_2": "text of entities/Lock_2.md"}


@pytest.mark.parametrize("seed", range(60))
def test_best_choice_for_all_definitions_together_is_found(seed):
    rng = random.Random(seed)
    rows, columns = rng.randint(1, 4), rng.randint(0, 3)
    costs = [[*(rng.choice((None, (rng.randint(-90, 9) / 2, rng.randint(0, 3), rng.randint(0, 3)))) for _ in range(columns)),
              *((5, 0, 0) if row == place else None for place in range(rows))] for row in range(rows)]

    def total(choice):
        found = [costs[row][column] for row, column in enumerate(choice)]
        return None if None in found else tuple(map(sum, zip(*found)))

    totals = [total(choice) for choice in permutations(range(columns + rows), rows)]
    assert total(_cheapest(_as_numbers(costs))) == min(found for found in totals if found is not None)


def test_nearest_of_several_former_versions_is_back(tmp_path):
    last, other, nearest = (cls("Lock", doc=doc, **texts) for doc, texts in (
        ("On Windows.", {"acquire": "Asks msvcrt."}), ("On Unix.", {"acquire": "Calls lockf."}), ("On Unix.", {"acquire": "Calls flock."})))
    pages = Pages(tmp_path, {"app.py": [last, other, nearest]})
    pages.sync({"app.py": [last]})
    pages.sync({"app.py": [nearest]})
    assert pages.entities()["Lock"] == "text of entities/Lock_3.md"


@pytest.mark.parametrize("changed", [False, True])
def test_page_from_another_file_does_not_go_to_a_class_that_it_does_not_fit(tmp_path, changed):
    """A class is back in its file with two others. It has had a page in another file, and its own one is there as well."""
    rental, shop, hours = (cls("Shop", "open", doc=doc) for doc in ("Rental.", "A shop.", "Rental with hours."))
    pages = Pages(tmp_path, {"b.py": [rental, shop, hours], "z.py": []})
    pages.sync({"b.py": [cls("Shop", "close", "lock", doc="Rental with hours.")], "z.py": []})
    pages.sync({"a.py": [cls("Shop", "sell", doc="A shop.") if changed else shop], "z.py": []})
    pages.write({"entities/Shop": "text on the shop in a.py"})
    pages.sync({"b.py": [rental, shop, hours], "z.py": []})
    second = "text of entities/Shop_2.md" if changed else "text on the shop in a.py"
    assert [pages.entities()[page] for page in ("Shop", "Shop_2", "Shop_3")] == ["text of entities/Shop.md", second, ""]


def test_former_version_replaces_one_of_two_that_are_left(tmp_path):
    """The third one has the same text as the former one. It stays, so that says nothing."""
    windows, unix = (cls("Lock", acquire=one, release=two) for one, two in (("Asks msvcrt.", "Tells msvcrt."), ("Calls flock.", "Unlocks it.")))
    mac = {**unix, "methods": [*unix["methods"], *cls("", beep="Beeps.")["methods"]]}
    pages = Pages(tmp_path, {"app.py": [windows, mac, unix]})
    pages.sync({"app.py": [windows, mac]})
    pages.sync({"app.py": [unix, mac]})
    assert pages.entities() == {"Lock": "text of entities/Lock_3.md", "Lock_2": LOCK_2, "Lock_3": f"former: {LOCK}"}


def test_later_page_of_a_class_does_not_go_to_another_one_when_both_are_back(tmp_path):
    """The file came back changed once, so one of its classes has a second page. Somebody has deleted that of the other one."""
    shop, tool, keep = cls("Lock", "open", "sell"), cls("Lock", "open", "drill"), {"functions": [{"name": "keep", "docstring": ""}]}
    pages = Pages(tmp_path, {"app.py": [shop, tool], "z.py": []})
    pages.sync({"z.py": []})
    pages.sync({"app.py": {"classes": [tool], **keep}, "z.py": []})
    pages.write({"entities/Lock": "later text on the tool"})
    (shop_page,) = (path for path, text in pages.texts.items() if text == LOCK)
    del pages.texts[shop_page]
    (tmp_path / shop_page).unlink()
    pages.sync({"app.py": {"classes": [tool], **keep}, "z.py": []})
    pages.sync({"app.py": [shop, tool], "z.py": []})
    assert pages.entities()["Lock"] == "" and pages.entities()["Lock_2"] == "later text on the tool"


@pytest.mark.parametrize("windows, unix", [VERSIONS[1], VERSIONS[4]])
def test_copy_of_a_version_gets_a_page_of_its_own(tmp_path, windows, unix):
    pages = Pages(tmp_path, {"app.py": [windows, unix]})
    pages.sync({"app.py": [windows]})
    pages.sync({"app.py": [windows, {**windows, "docstring": "A lock on a Mac."}]})
    assert pages.entities() == {"Lock": LOCK, "Lock_2": "", "Lock_3": f"former: {LOCK_2}"}


@pytest.mark.parametrize("last, former", [*VERSIONS, (cls("Lock", "acquire", "handle"), cls("Lock", "acquire", "fileno"))])
def test_class_that_is_back_with_its_unchanged_file_has_its_first_page(tmp_path, last, former):
    """Another version was there in the meantime. Nobody knows the texts of the first one any more."""
    pages = Pages(tmp_path, {"app.py": [former], "z.py": []})
    pages.sync({"z.py": []})
    pages.sync({"app.py": [last], "z.py": []})
    pages.write({"entities/Lock": "text on the other version"})
    pages.sync({"app.py": [former], "z.py": []})
    assert pages.entities() == {"Lock": LOCK, "Lock_2": "former: text on the other version"}
    pages.sync({"app.py": [former], "z.py": [cls("Till", "count")]})
    assert pages.entities()["Lock"] == LOCK


def test_class_keeps_its_second_page_when_only_the_rest_of_its_file_is_as_before(tmp_path):
    """The file came back with a further function, so the class got a new page. Later, this function goes."""
    lock, keep = VERSIONS[1][1], {"functions": [{"name": "keep", "docstring": ""}]}
    pages = Pages(tmp_path, {"app.py": [lock], "z.py": []})
    pages.sync({"z.py": []})
    pages.sync({"app.py": {"classes": [lock], **keep}, "z.py": []})
    pages.write({"entities/Lock": "later text"})
    pages.sync({"app.py": [lock], "z.py": []})
    assert pages.entities() == {"Lock": "later text", "Lock_2": f"former: {LOCK}"}


def test_file_that_is_back_unchanged_gives_each_page_to_its_own_class(tmp_path):
    """Nobody knows the texts of the pages any more, because their file was gone in the meantime."""
    windows, unix = VERSIONS[0]
    pages = Pages(tmp_path, {"app.py": [windows, unix], "z.py": []})
    pages.sync({"app.py": [unix], "z.py": []})
    pages.sync({"z.py": []})
    pages.sync({"app.py": [unix], "z.py": []})
    pages.sync({"app.py": [windows, unix], "z.py": []})
    assert pages.entities() == {"Lock": LOCK, "Lock_2": LOCK_2}


def test_second_page_of_a_class_does_not_go_to_another_one_in_the_same_file(tmp_path):
    """A class has two former pages, because its file came back changed once. Somebody has deleted that of the other class."""
    shop, tool, later = cls("Lock", "sell", doc="A shop."), cls("Lock", "drill", doc="A tool."), cls("Lock", "lend", doc="A library.")
    pages = Pages(tmp_path, {"app.py": [shop, tool], "z.py": []})
    pages.sync({"z.py": []})
    pages.sync({"app.py": [shop, later], "z.py": []})
    pages.sync({"app.py": [shop, tool], "z.py": []})
    pages.sync({"z.py": []})
    (tool_page,) = (path for path, text in pages.texts.items() if text == "text of entities/Lock_2.md")
    del pages.texts[tool_page]
    (tmp_path / tool_page).unlink()
    pages.sync({"z.py": []})
    pages.sync({"app.py": [shop, tool], "z.py": []})
    assert pages.entities()["Lock_2"] == ""


def test_class_from_another_file_brings_its_newer_text(tmp_path):
    shop = cls("Shop", "sell", doc="A shop.")
    pages = Pages(tmp_path, {"a.ts": [shop, cls("Till", "open")], "b.ts": []})
    pages.sync({"a.ts": [cls("Till", "open")], "b.ts": []})
    pages.sync({"a.ts": [cls("Till", "open")], "b.ts": [shop]})
    pages.write({"entities/Shop": "newer text"})
    pages.sync({"a.ts": [cls("Till", "open"), shop], "b.ts": []})
    assert pages.entities()["Shop"] == "newer text"


@pytest.mark.parametrize("seed", range(120))
def test_random_changes_lose_no_text_and_move_none_from_its_class(tmp_path, seed):
    from itertools import count

    rng, number = random.Random(seed), count()
    files = {path: [cls(rng.choice(NAMES), f"m{next(number)}") for _ in range(rng.randint(0, 3))]
             for path in rng.sample(FILES, 3)}
    pages, texts = Pages(tmp_path, files), count()
    for _ in range(4):
        about = {}
        for path, (source, name, occurrence) in pages.current.items():
            text = f"text {next(texts)}"
            pages.write({path: text})
            if name is not None and occurrence is not None:
                member = [item for item in files[source] if item["name"] == name][occurrence - 1]["methods"][0]["name"]
                about[member] = text
        before, files = files, _change(rng, files, number)
        pages.sync(files, reverse=rng.random() < .5)
        old, new = _classes(before), _classes(files)
        for path, (source, name, occurrence) in pages.current.items():
            if name is None or occurrence is None:
                continue
            member = [item for item in files[source] if item["name"] == name][occurrence - 1]["methods"][0]["name"]
            if new.get(member) == old.get(member) == (source, name):
                assert pages.texts[path] == about[member], (path, "a class that stayed in its place lost its text")
        assert not pages.sync(files).staged_moves

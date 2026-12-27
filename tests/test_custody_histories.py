"""Random histories of moved, changed and removed code: a sync never stops, and its records match the pages.

The real planning, merging and reconciling run in one process, without the storage around them. This allows many
more histories than a complete sync, in which two or three changes in a row can be the ones that do not fit together.
"""

from __future__ import annotations

from collections.abc import Iterator
from functools import cache
import json
from pathlib import Path
import random
from typing import Any

import pytest

from llm_wiki_cli.extractors.python_extractor import PythonExtractor
from llm_wiki_cli.services import sync_runtime
from llm_wiki_cli.services.bootstrap_runtime import (
    build_entity_occurrence_page_map, build_entity_page_map, build_module_page_map,
)
from llm_wiki_cli.services.sync_analysis import compute_sync_diff
from llm_wiki_engine.knowledge_evidence import (
    build_entity_observation_basis, build_module_observation_basis, sha256_bytes,
)
from llm_wiki_engine.maintenance_evidence import (
    captured_observations_from_knowledge, captured_semantic_sections, follow_retained_pages,
    maintenance_transfers_from_page_plan, reconcile_pending_maintenance,
)
from llm_wiki_engine.maintenance_projection import validate_maintenance_prose
from llm_wiki_engine.maintenance_state import new_identity
from llm_wiki_engine.source_retirement import historical_entity_semantics, with_entity_retirement_state
from llm_wiki_engine.sync_manifest import SyncManifest

ANALYSIS = sha256_bytes(b"analysis")
GUARD = {
    "schema_version": "llm-wiki-maintenance-adoption/v1", "adoption_id": new_identity(), "min_manifest_version": 7,
    "features": {"implementation_evidence": 1, "maintenance_state": 1, "ordinary_acknowledgment": 1},
}
# Some of these share a description, a heading or nothing at all. One has another spelling of the name.
SHOPS = {
    "plain": "", "rental": "Rental.", "shop": "A shop.\n\n    ### Hours\n\n    Nine to five.",
    "later": "A shop.\n\n    ### Opening hours\n\n    Nine to five.",
    "rooms": "A shop.\n\n    ### Hours\n\n    Nine to five.\n\n    ### Rooms\n\n    Two.", "_shop": "A shop.",
    "tool": "A tool.", "bare": "",
}
# Versions of a class for two systems share their methods or their description. Every kind above has a method of its own.
TWINS = {
    "windows": ("Locks on Windows.", {"acquire": "Asks msvcrt."}), "unix": ("Locks with flock.", {"acquire": "Calls flock."}),
    "handle": ("Locks a file.", {"acquire": "Asks msvcrt.", "handle": "The handle."}),
    "number": ("Locks a file.", {"acquire": "Calls flock.", "number": "The number."}),
}
KINDS = {**{kind: (text, {kind.strip("_"): ""}) for kind, text in SHOPS.items()}, **TWINS}
FILES = ("a.py", "b.py", "lib/a.py")
# The file itself can also change: its description, and the name of its only function.
WORDS = {"new words": '"""Another file."""', "no words": ""}


def _source(facts: tuple[str, ...]) -> str:
    parts = [next((WORDS[fact] for fact in facts if fact in WORDS), '"""File."""')]
    for description, methods in (KINDS[fact] for fact in facts if fact in KINDS):
        text = f'    """{description}\n    """\n\n' if description else ""
        body = "\n".join(f"    def {name}(self):\n" + (f'        """{words}"""\n' if words else "") + "        return 1\n"
                         for name, words in methods.items())
        parts.append(f"class {'_Shop' if 'shop' in methods and description == SHOPS['_shop'] else 'Shop'}:\n{text}{body}")
    return "\n\n".join([*filter(None, parts), f"def {'other' if 'other function' in facts else 'keep'}():\n    return 1\n"])


@cache
def _extracted(root: Path, path: str, text: str) -> str:
    """Extract one file once. It has the same facts in every history."""
    source = root / path
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text(text, encoding="utf-8", newline="\n")
    extractor = PythonExtractor()
    inventory = extractor.extract(
        str(root), deep=True, source_files=[path], capture_implementation_observations=True,
        implementation_analysis_hash=ANALYSIS, retain_empty_paths=(path,), include_empty=True,
    )
    observations = extractor.last_implementation_observations
    assert observations is not None
    return json.dumps([inventory[path], observations["files"][path]])


class History:
    """A wiki with its manifest and review records, and the text that a person has added."""

    def __init__(self, root: Path, extracted: Path):
        self.source, self.wiki, self.extracted = root / "src", root / "wiki", extracted
        self.manifest, self.state = SyncManifest(), None
        self.inventory: dict[str, Any] = {}
        self.described: dict[str, tuple[str, int]] = {}  # What a page said about its class, and the number of that then.
        self.recorded: set[str] = set()  # Pages of former classes whose texts did not go with their file.
        self.swapped: list[str] = []  # Pages that did not go to exactly the class that they describe.
        self.left_behind: list[str] = []  # Records that did not go where their page went.
        self.unclear: set[str] = set()  # Records whose section once had several possible places.
        self.notes: set[str] = set()
        for folder in (self.source, self.wiki / "entities", self.wiki / "modules"):
            folder.mkdir(parents=True)

    def pages(self) -> dict[str, bytes]:
        return {f"{kind}/{page.name}": page.read_bytes()
                for kind in ("entities", "modules") for page in (self.wiki / kind).glob("*.md")}

    def note(self, page: str, title: str) -> None:
        path = self.wiki / page
        before, _, after = path.read_text(encoding="utf-8").partition("## Description\n")
        own, _, rest = after.partition("\n## ")
        path.write_text(f"{before}## Description\n{own.rstrip()}\n\n### {title}\n\nWords on {title}.\n\n## {rest}", encoding="utf-8", newline="\n")
        self.notes.add(title)

    def delete(self, page: str) -> None:
        text = (self.wiki / page).read_text(encoding="utf-8")
        self.notes = {title for title in self.notes if f"Words on {title}." not in text}
        (self.wiki / page).unlink()

    def sync(self, files: dict[str, str]) -> None:
        for path in self.source.rglob("*.py"):
            path.unlink()
        inventory: dict[str, Any] = {}
        self.inventory = inventory
        captures: dict[str, Any] = {}
        for path, text in sorted(files.items()):
            (self.source / path).parent.mkdir(parents=True, exist_ok=True)
            (self.source / path).write_text(text, encoding="utf-8", newline="\n")
            data, captures[path] = json.loads(_extracted(self.extracted, path, text))
            inventory[path] = {**data, "language": "python"}
        hashes = {path: sha256_bytes(text.encode()) for path, text in files.items()}
        modules = build_module_page_map(inventory)
        entities = build_entity_occurrence_page_map(inventory, modules)
        first, previous = build_entity_page_map(inventory), self.manifest
        diff = compute_sync_diff(previous, inventory, str(self.source), entity_page_cache=first,
                                 module_page_map=modules, source_content_hashes=hashes)
        plan = sync_runtime._plan_source_page_transitions(
            self.wiki, previous, inventory, diff, modules, entities, source_content_hashes=hashes)
        self.swapped = [*self._swapped(plan, inventory, hashes)]
        former = [page for page in plan.retained if page.retired]
        inputs = with_entity_retirement_state(
            previous.generation_inputs, {page.final_path: page.owner for page in former}, generated_semantics={
                page.final_path: known for page in former
                if (known := historical_entity_semantics(previous, page.recorded)) is not None})
        before = self.pages()
        if diff.has_changes or plan.retained_page_repairs or any(item.action != "retain" for item in plan.transitions):
            sync_runtime._apply_diff(
                diff, self.wiki, inventory, str(self.source), previous, entity_page_cache=first,
                entity_occurrence_page_cache=entities, module_page_map=modules, source_content_hashes=hashes)
        after = self.pages()
        facts = {path: {"source_path": path, "file_data": data, "source_content_hash": hashes[path],
                        "extractor_ref": "test", "inventory_complete": True} for path, data in inventory.items()}
        baselines = {f"entities/{page}.md": build_entity_observation_basis(**facts[path], entity_name=name, occurrence=number)
                     for (name, path, number), page in entities.items()}
        baselines |= {f"modules/{page}.md": build_module_observation_basis(**facts[path]) for path, page in modules.items()}
        manifest = SyncManifest.build_from_inventory(
            inventory, "", first, modules, entity_occurrence_page_cache=entities, evidence_baselines=baselines,
            previous_manifest=previous.with_retained_pages({
                page.old_path: (page.final_path, page.owner) for page in plan.retained if page.moved or page.owner != page.recorded}),
            source_content_hashes=hashes, retained_page_paths=list(after), generation_inputs=inputs)
        manifest = SyncManifest.from_payload(manifest.to_payload())

        earlier = self.state
        state = follow_retained_pages(earlier, plan) if earlier is not None else None
        known = earlier["observations"].values() if earlier is not None else ()
        missing = {row["coordinate"]["source_path"] for row in known} - files.keys()
        concepts = [{"document": {"canonical_path": page, "page_kind": page.partition("/")[0]},
                     "locator": f"llm-wiki://{page[:-3]}", "extensions": {}} for page in sorted(after)]
        capture = captured_observations_from_knowledge(
            concepts, content_by_page={page: text.decode() for page, text in after.items()}, raw_content_by_page=after,
            page_source_mappings=manifest.page_source_mappings, former_pages=manifest.tombstones,
            captures={"schema_version": "llm-wiki-implementation-observations/v1", "files": captures},
            source_content_hashes=hashes, captured_paths=files.keys() | missing, missing_source_paths=missing,
            analysis_compatibility_hash=ANALYSIS, previous_state=state,
            known_absent_pages={row["target"]["canonical_path"] for row in known} - after.keys())
        if state is None:
            self.state = reconcile_pending_maintenance(None, GUARD, capture)
        else:
            transfers = maintenance_transfers_from_page_plan(state, capture, plan, previous_raw_content_by_page=before)
            assert not transfers.issues
            self.state = reconcile_pending_maintenance(
                state, GUARD, capture, confirmed_transfers=transfers.confirmed, ambiguous_transfers=transfers.ambiguous)
        validate_maintenance_prose(self.state, {"concepts": concepts}, after)
        self.left_behind = [*_left_behind(plan, earlier, self.state)] if earlier is not None else []
        self.manifest = manifest.with_maintenance_state(self.state)
        self.unclear.update(record for record, row in self.state["observations"].items() if row["presence"] == "ambiguous")

    def problems(self) -> Iterator[str]:
        """Compare the pages with the source, and the records with the sections of all pages, one by one."""
        assert self.state is not None
        yield from self.left_behind
        pages = self.pages()
        yield from self._outdated(pages)
        yield from self.swapped
        everything = "\n".join(text.decode() for text in pages.values())
        yield from (f"{title}: {count} times" for title in self.notes if (count := everything.count(f"Words on {title}.")) != 1)
        sections = {}
        for page, owner in self.manifest.page_source_mappings.items():
            place = owner.source_path, owner.entity_name or "__module__", owner.occurrence or 1
            found = captured_semantic_sections(
                pages[page].decode(), f"llm-wiki://{page[:-3]}", page.partition("/")[0], raw_content=pages[page])
            sections.update({(*place, row["locator"]): (page, row["prose_hash"]) for row in found.values()})
        possible = {
            (*_place(row["coordinate"]), row["target"]["section_locator"])
            for record in self.state["records"].values() for row in record["mapping"]["candidates"]}
        records = {(*_place(row["coordinate"]), row["target"]["section_locator"]): (record, row)
                   for record, row in self.state["observations"].items()}
        for key, (page, text) in sections.items():
            record, row = records.get(key, (None, None))
            living = page not in self.manifest.tombstones
            if row is None:
                if living and key not in possible:
                    yield f"{key}: no record"
            elif living and (row["presence"], row["target_presence"]) != ("present", "present"):
                yield f"{key}: {row['presence']}, {row['target_presence']}"
            elif not living and row["presence"] == "present":
                yield f"{key}: its class is gone"
            elif row["presence"] != "ambiguous" and row["basis"]["prose_hash"] != text:
                yield f"{key}: another text"
        current = {(owner.source_path, owner.entity_name or "__module__", owner.occurrence or 1): page
                   for page, owner in self.manifest.page_source_mappings.items() if page not in self.manifest.tombstones}
        for key, (record, row) in records.items():
            if row["presence"] == "present" and row["target"]["canonical_path"] != current.get(key[:3]):
                yield f"{key}: the page of something else"
            if key not in sections and (row["presence"], row["target_presence"]) == ("present", "present"):
                yield f"{key}: no such section"


    def _swapped(self, plan: Any, inventory: dict[str, Any], hashes: dict[str, str]) -> Iterator[str]:
        """A page that describes exactly a class of its file goes to this class, unless that has an equal one.

        If the class had less than two texts of its own, nobody can tell whether another version was only
        edited, unless the whole file is as it was then. Then that one keeps its page, but a new page is always wrong.
        """
        now = {}  # The place of each class, with the page that it continues and what it says.
        for item in plan.transitions:
            owner = item.owner
            if owner.scope == "entity":
                rows = [row for row in inventory[owner.source_path]["classes"] if row["name"] == owner.entity_name]
                now[owner] = item.old_path if item.previous_owner else None, _content(rows[(owner.occurrence or 1) - 1])
        for page, owner in self.manifest.page_source_mappings.items():
            if owner.scope != "entity":
                continue
            tombstone, (content, number) = self.manifest.tombstones.get(page), self.described[page]
            basis = tombstone.last_valid_basis if tombstone is not None else None
            same_file = basis is not None and basis.source_content_hash == hashes.get(owner.source_path)
            if tombstone is not None and not same_file and page not in self.recorded:
                continue  # Nobody knows any more what a person has written there.
            alike = [old for place, (old, text) in now.items()
                     if (place.source_path, place.entity_name, text) == (owner.source_path, owner.entity_name, content)
                     and (not same_file or place.occurrence == number)]
            others = [_says(self.described[other][0]) for other, place in self.manifest.page_source_mappings.items()
                      if (place.source_path, place.entity_name) == (owner.source_path, owner.entity_name)
                      and other not in self.manifest.tombstones]
            sure = same_file or (tombstone is None or page in self.recorded) and len(_says(content).difference(*others)) > 1
            if page not in alike and any(old is None or sure and self.described[old][0] != content for old in alike):
                yield f"{page}: a class of {owner.source_path} is exactly this one and gets another page"
        self.described = {
            **{page.final_path: self.described[page.old_path] for page in plan.retained if page.recorded.scope == "entity"},
            **{item.final_path: (now[item.owner][1], item.owner.occurrence) for item in plan.transitions if item.owner in now}}
        self.recorded = {page.final_path for page in plan.retained
                         if page.retired and historical_entity_semantics(self.manifest, page.recorded) is not None}

    def _outdated(self, pages: dict[str, bytes]) -> Iterator[str]:
        """The page of a class shows the line, the description and the methods of its own definition."""
        for page, owner in self.manifest.page_source_mappings.items():
            if owner.scope != "entity" or page in self.manifest.tombstones:
                continue
            text = pages[page].decode()
            records = [row for row in self.inventory[owner.source_path]["classes"] if row["name"] == owner.entity_name]
            record = records[(owner.occurrence or 1) - 1]
            if f"`{owner.source_path}:{record['line']}`" not in text:
                yield f"{page}: another line than {owner.source_path}:{record['line']}"
            shown, edited = text.partition("## Description\n")[2].partition("\n## ")[0].strip(), "Words on Note" in text
            if not edited and shown != record["docstring"].strip() and (record["docstring"] or not shown.startswith("_Auto-generated")):
                yield f"{page}: describes {shown!r} instead of {record['docstring']!r}"
            rows = {row.split("|")[1].strip(" `"): row.split("|")[-2].strip() for row in text.splitlines() if row.startswith("| `")}
            methods = {method["name"]: method["docstring"] or "—" for method in record["methods"]}
            if rows != methods:
                yield f"{page}: has the methods {rows} instead of {methods}"


def _content(record: dict[str, Any]) -> str:
    return json.dumps([record["docstring"], [(method["name"], method["docstring"]) for method in record["methods"]]])


def _says(content: str) -> set[tuple[str, str]]:
    description, methods = json.loads(content)
    return {(name, text) for name, text in (("", description), *methods) if text}


def _place(coordinate: dict[str, Any]) -> tuple[str, str, int]:
    return coordinate["source_path"], coordinate["qualified_owner"], coordinate["occurrence"]


def _left_behind(plan: Any, before: dict[str, Any], after: dict[str, Any]) -> Iterator[str]:
    """Every record goes where its page goes, if this describes the same file or class name.

    If the records of a class only trade places, they stay with their number.
    A module has no number, so only the page counts for it.
    """
    moves: dict[tuple[str, str, int | None, str], tuple[int | None, str]] = {}
    for old, new, page, target in (
        *((item.previous_owner, item.owner, item.old_path, item.final_path) for item in plan.transitions if item.previous_owner),
        *((page.recorded, page.owner, page.old_path, page.final_path) for page in plan.retained),
    ):
        if (old.source_path, old.entity_name) == (new.source_path, new.entity_name) and page is not None:
            moves[old.source_path, old.entity_name or "__module__", old.occurrence, page] = new.occurrence, target
    places: dict[tuple[str, str, int | None, str], int] = {}  # The records of a page that is gone can name it as well.
    for row in before["observations"].values():
        source, name, number = _place(row["coordinate"])
        key = source, name, None if name == "__module__" else number, row["target"]["canonical_path"]
        places[key] = min(number, places.get(key, number))
    numbers = {key[:3]: moves[key][0] for key in places if key in moves}
    pages = {(*key[:2], target[0]): target[1] for key, target in moves.items()}
    for record, row in before["observations"].items():
        source, name, number = _place(row["coordinate"])
        key = source, name, None if name == "__module__" else number, row["target"]["canonical_path"]
        if key not in moves or places[key] != number:
            continue
        step = numbers.get(key[:3])
        while step not in (None, number) and (source, name, step) in numbers:
            step = numbers[source, name, step]
        target = (number, pages[key[:3]]) if step == number and key[2] is not None else moves[key]
        found = after["observations"][record]
        place = None if key[2] is None else _place(found["coordinate"])[2], found["target"]["canonical_path"]
        if place != target:
            yield f"{source}, {name}, {number}, {row['target']['section_locator']}: at {place} instead of {target}"


_Layout = dict[str, tuple[str, ...]]


def _layout(rng: random.Random, kinds: list[str]) -> _Layout:
    return {path: (*rng.choices(kinds, k=rng.choice((0, 1, 1, 1, 2, 2, 3))), rng.choice(("", "", *WORDS)),
                   rng.choice(("", "other function")))
            for path in rng.sample(FILES, rng.choice((1, 1, 2, 2, 3)))}


def _sync_twice(history: History, layout: _Layout) -> None:
    files = {path: _source(facts) for path, facts in {**layout, "z.py": ()}.items()}
    history.sync(files)
    problems = list(history.problems())
    assert not problems, problems
    state, pages = history.state, history.pages()
    history.sync(files)
    assert (history.state, history.pages()) == (state, pages), "a second sync changes something"


@pytest.fixture(scope="module")
def extracted(tmp_path_factory):
    return tmp_path_factory.mktemp("extracted")


def play(root: Path, extracted: Path, seed: int, steps: int = 5) -> None:
    """Change files at random, in odd histories with edits by a person."""
    rng, history, past = random.Random(seed), History(root, extracted), []
    kinds = list(TWINS if seed % 3 == 2 else KINDS)
    for step in range(steps):
        # Every now and then, everything is as it was before.
        layout = rng.choice(past[:-1]) if len(past) > 1 and rng.random() < .4 else _layout(rng, kinds)
        past.append(layout)
        if step and seed % 2:
            page = rng.choice(sorted(history.pages()))
            if rng.random() < .5:
                history.note(page, f"Note {step}")
            elif page in history.manifest.tombstones:
                history.delete(page)
        try:
            _sync_twice(history, layout)
        except Exception as error:
            raise AssertionError(f"seed {seed}: {past}") from error


@pytest.mark.parametrize("seed", range(40))
def test_random_history_never_stops_and_its_records_match_the_pages(tmp_path, extracted, capsys, seed):
    play(tmp_path, extracted, seed)
    capsys.readouterr()


@pytest.mark.parametrize("steps", [
    # Each of these histories broke a rule for the review records once, or shows what one rule is good for.
    # A person deletes a page wherever only its name stands. The last step shows the mistake.
    # Two of three definitions become one. The third one moves up, and a former one gets its number.
    [{"a.py": ("later", "rooms", "bare")}, {"a.py": ("tool", "bare")}],
    [{"a.py": ("later", "rental"), "b.py": ("rooms",)}, {"a.py": ("tool", "bare"), "lib/a.py": ("shop",)}],
    # The first of two definitions goes, and both page names change.
    [{"a.py": ("bare", "shop")}, {"a.py": ("shop",), "b.py": ("later",)}],
    # Two files get a class while another one with this name goes. Its records cannot tell where it is.
    # Then a new class takes its place, or its file comes back with other classes.
    [{"b.py": ("rental",)}, {"lib/a.py": ("plain", "bare")}, {"b.py": ("tool",)}],
    [{"a.py": ("plain",)}, {"lib/a.py": ("rental", "rental", "_shop")}, {"lib/a.py": ("later",), "a.py": ("shop",)}, {}],
    [{"lib/a.py": ("plain", "rental")}, {"b.py": ("shop",), "a.py": ("shop",)},
     {"b.py": ("rooms",), "lib/a.py": ("rental", "rooms")}, {}],
    [{"b.py": ("bare", "tool")}, {"a.py": ("rooms", "plain")}, {"b.py": ("bare", "tool")},
     {"a.py": ("_shop", "tool"), "b.py": ("_shop", "later")}],
    # A file goes, another one has its path for a while, and then it comes back. Both keep their pages.
    [{"a.py": ()}, {}, {"a.py": ("bare",), "lib/a.py": ()}, {"lib/a.py": ()}],
    [{"a.py": ("no words", "later", "bare")}, {"b.py": ("rooms",)}, {"a.py": ("rental",)}, {"a.py": ("no words", "later", "bare")}],
    [{"a.py": ("plain", "shop")}, {}, {"a.py": ()}, {}, {"a.py": ("plain", "shop"), "lib/a.py": ()}],
    [{"lib/a.py": ("other function",)}, {}, {"lib/a.py": ()}, {}, {"a.py": ()}, {"lib/a.py": ("other function",)}],
    # Two versions of a class share their methods or their description. Each keeps its own page.
    [{"a.py": ("windows", "unix")}, {"a.py": ("windows",)}, {"a.py": ("unix",)}, {"a.py": ("windows", "unix")}],
    [{"a.py": ("handle", "number")}, {"a.py": ("handle",)}, {"a.py": ("number",)}, {"a.py": ("handle", "number")}],
    # Two definitions are the same, and their file is back. The page of the first one does not go to the second one.
    [{"a.py": ("unix", "unix")}, {}, {"a.py": ("unix", "other function")}, {"a.py": ("unix", "unix")}],
    [{"a.py": ("unix", "unix", "unix")}, {"a.py": ("unix",)}, {"a.py": ("unix", "unix")}],
    # The classes were in another file in the meantime. Both of the first ones are back, and each has its own page.
    [{"b.py": ("later", "tool")}, {"a.py": ("bare", "tool")}, {"b.py": ("later", "tool")}],
    # One of two equal definitions was in another file in the meantime. The other one also gets its page back.
    [{"b.py": ("windows", "windows", "new words")}, {"lib/a.py": ("windows",)}, {"b.py": ("windows", "windows", "new words")}],
    # A class is back in its file with the same docstring. Another one that was elsewhere meanwhile resembles it less.
    [{"lib/a.py": ("unix",)}, {"lib/a.py": ()}, {"a.py": ("number",)}, {"lib/a.py": ("unix", "new words")}],
    # Two equal definitions. One continues the page from the other file, and the other one has a former page here.
    [{"a.py": ("windows",)}, {"a.py": ()}, {"b.py": ("windows", "number")}, {"a.py": ("windows", "windows")}],
    # A former page gets the name of another one. It does not get the recorded texts of that one.
    [{"b.py": ("plain", "unix")}, {"b.py": ("windows",)}, {}, {"b.py": ("plain", "other function")}, {"b.py": ("plain", "unix")}],
    # A person deletes a former page. Its records make room for others, also if a page gets this name again.
    [{"lib/a.py": ("rental", "later")}, {"a.py": (), "b.py": ("_shop",), "lib/a.py": ("tool",)},
     "entities/lib_a_Shop.md", {"a.py": ("later",), "lib/a.py": ("later",)}],
    [{"a.py": ("tool",), "b.py": ("shop",)}, {}, "entities/a_Shop.md", {"a.py": ("rooms", "rental")}],
    [{"a.py": ()}, "modules/a.md", {}, {"a.py": (), "lib/a.py": ()}, {"a.py": ()}, {}],
    [{"a.py": (), "lib/a.py": ()}, "modules/_a.md", {}, {"a.py": (), "lib/a.py": ()}, {"a.py": ()}, {}],
])
def test_small_history_with_a_trap(tmp_path, extracted, capsys, steps):
    history = History(tmp_path, extracted)
    for step in steps:
        if isinstance(step, str):
            history.delete(step)
        else:
            _sync_twice(history, step)
    capsys.readouterr()


def test_records_of_a_deleted_page_return_with_the_file_if_the_page_has_its_name_again(tmp_path, extracted, capsys):
    history = History(tmp_path, extracted)
    _sync_twice(history, {"a.py": ("shop",)})
    assert history.state is not None
    first = history.state["observations"].keys()
    for page in ("modules/a.md", "entities/Shop.md"):
        history.delete(page)
    _sync_twice(history, {})
    _sync_twice(history, {"a.py": ("shop",)})
    assert history.state["observations"].keys() == first
    capsys.readouterr()

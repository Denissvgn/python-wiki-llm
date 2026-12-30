"""Which earlier page each class and module continues.

The source alone decides the name of a page, so a name can pass to another
declaration when code moves. The text that somebody wrote belongs to the
declaration. A page therefore follows its class or module, and the page of one
that is gone makes room as soon as a current one needs its name.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator, Mapping, Set
from dataclasses import dataclass, field
from functools import cached_property
from itertools import count, product
from math import inf
from pathlib import Path
import re
from typing import TYPE_CHECKING

from llm_wiki_engine.knowledge_evidence import hash_json, normalize_entity_observation
from llm_wiki_engine.markdown_sections import WrittenTexts
from llm_wiki_engine.pack_interfaces import _page_name_from_source_path, _page_name_with_extension
from llm_wiki_engine.source_retirement import (
    SourceRetirementError, historical_entity_semantics, retired_entity_semantics,
)
from llm_wiki_engine.sync_manifest import ManifestPageSource, SyncManifest, generated_semantics_for_file
from llm_wiki_engine.validation import portable_page_component, portable_path_key
from llm_wiki_engine.wiki_surface import PageKind, canonical_path

from .governed_names import page_uri

if TYPE_CHECKING:
    from .sync_transitions import _Ownership

# A file can change between these two and still hold the same class.
_SAME_LANGUAGE = {"typescript": "javascript"}
_Group = tuple[str, str]  # source path and class name
_NUMBERS_LIMIT = 64  # Earlier numbers tried for a definition that is gone.
# Prices for the versions of a class in one file. One edit costs one.
_NEW_PAGE = 5
_COMES_BACK = 3.5  # For a former page, in addition to the edits.
_REPLACES = 5.5  # The same if all definitions have a place without it.
_FEW_EDITS = 3  # At most so many make one version equal to what another one was.


@dataclass(frozen=True)
class RetainedPage:
    """The page of a declaration that is gone, under the name it has from now on.

    An occurrence counts the definitions of a class in one file. The number of
    a retained definition is always higher than those of the current ones.
    """

    recorded: ManifestPageSource
    owner: ManifestPageSource
    old_path: str
    source_path: str  # The actual file, including its casing.
    final_path: str
    retired: bool  # A member of a file that still exists, or was retired earlier.

    @property
    def moved(self) -> bool:
        # After a merge, the file can have another name than its record.
        return any(portable_path_key(path) != portable_path_key(self.final_path) for path in (self.old_path, self.source_path))


@dataclass(frozen=True)
class PageCustody:
    """Current owners with the recorded owners they continue, and all other pages."""

    origins: Mapping[ManifestPageSource, ManifestPageSource]
    revived: Mapping[ManifestPageSource, str]
    retained: tuple[RetainedPage, ...]


@dataclass(frozen=True)
class MergedPages:
    """What a merge has done to the pages since the last sync."""

    files: Mapping[str, str] = field(default_factory=dict)  # The file of each recorded page that has another name now.
    origins: Mapping[ManifestPageSource, ManifestPageSource] = field(default_factory=dict)  # Like those of the custody.
    # Pages that go, because the current declaration has another page that says the same.
    repeated: Mapping[str, ManifestPageSource] = field(default_factory=dict)
    combined: Mapping[str, str] = field(default_factory=dict)  # Pages with the texts of both branches, by their recorded names.
    acknowledgments: tuple[Mapping, ...] = field(default=(), repr=False)  # Those of merged branches that we do not have.
    # What merged branches have generated for a class or module, by its recorded page. The page can show it.
    texts: Mapping[str, tuple[Mapping, ...]] = field(default_factory=dict, repr=False)
    rows: Mapping[str, tuple[WrittenTexts, ...]] = field(default_factory=dict, repr=False)  # The same for each row of a table.
    refresh: frozenset[str] = frozenset()  # Files whose pages can show such a text, although they are unchanged.
    aside: frozenset[str] = frozenset()  # Pages that only this sync has written, to combine them.
    # The names that merged branches use in their links, with what these stand for now: a class or module, or a recorded page.
    names: Mapping[str, ManifestPageSource | str] = field(default_factory=dict, repr=False)
    of_persons: frozenset[str] = frozenset()  # The keys of files with a page that a person has created, even if the index says something else.
    given_way: frozenset[str] = frozenset()  # Such files that only this sync has written, and that go again.


def _page_component(name: str) -> str:
    return portable_page_component(name, fallback="entity")


def _language(value: object) -> object:
    return _SAME_LANGUAGE.get(str(value), value)


def _members(semantics: Mapping) -> frozenset[str]:
    """Names that can tell two classes apart. Nearly every class has a constructor."""
    names = (name for group in ("attributes", "methods") for name in semantics.get(group) or ())
    return frozenset(n for n in names if n not in ("constructor", "new") and not (n.startswith("__") and n.endswith("__")))


def _texts(semantics: Mapping) -> dict[str, str]:
    """Return what a class says about each member. A dash stands for nothing."""
    return {name: str(text) for group in ("attributes", "methods") for name, text in (semantics.get(group) or {}).items()}


@dataclass(frozen=True)
class _Definition:
    """What is known about one class, from the source or from the last sync."""

    owner: ManifestPageSource
    description: str = ""
    members: frozenset[str] = frozenset()
    texts: Mapping[str, str] = field(default_factory=dict)
    record: Mapping | None = field(default=None, repr=False)  # Current definitions only.
    language: object = None
    # Recorded definitions only. The file can be as it was when the page was
    # current. If it was gone in the meantime, nobody knows the texts any more.
    structure: str | None = None
    unchanged: bool = False
    forgotten: bool = False

    @property
    def traits(self) -> _Traits:
        return _Traits(_summaries([self.description]), self.members)

    @property
    def number(self) -> int:
        return int(self.owner.occurrence or 1)

    @cached_property
    def says(self) -> frozenset[tuple[str, str]]:
        """All texts of the class. They tell its versions apart better than the names of its members."""
        texts = {"": self.description, **self.texts}
        return frozenset((name, text) for name, text in texts.items() if text.strip(" —"))

    def rewords(self, earlier: _Definition) -> bool:
        """Whether both say something about the same thing, but not the same. Nobody does that by copying a method."""
        return not {name for name, _ in self.says - earlier.says}.isdisjoint(name for name, _ in earlier.says)

    def extends(self, earlier: _Definition) -> bool:
        """Whether everything is still there, and only more has come."""
        return earlier.members <= self.members and earlier.says <= self.says

    @cached_property
    def words(self) -> frozenset[str]:
        return frozenset(word for _, text in self.says for word in re.findall(r"\w+", text.casefold()))

    @cached_property
    def observation(self) -> dict | None:
        return normalize_entity_observation(
            {"language": self.language, "classes": [self.record]}, str(self.owner.entity_name),
        ) if self.record is not None else None

    @cached_property
    def _structures(self) -> dict[int, str]:
        return {}

    def _has_structure(self, structure: str | None, numbers: Iterable[int]) -> bool:
        """The recorded hash covers the name and position of a class, but no documentation."""
        if structure is None or self.observation is None:
            return False
        for number in numbers:
            if number not in self._structures:
                self._structures[number] = hash_json({**self.observation, "occurrence": number})
            if self._structures[number] == structure:
                return True
        return False

    def same_structure(self, earlier: _Definition) -> bool:
        """A definition that is gone can have moved to a higher number since then. Two recorded ones only have texts."""
        return self.record is None or self._has_structure(earlier.structure, (earlier.number, *range(1, min(earlier.number, _NUMBERS_LIMIT))))

    def is_back(self, earlier: _Definition) -> bool:
        """Whether ``earlier`` was exactly this definition in exactly this file."""
        return earlier.unchanged and self._has_structure(earlier.structure, [self.number])

    def changes(self, earlier: _Definition) -> int:
        """Count the edits that lead from an earlier definition to this one."""
        now, before = self.texts, earlier.texts
        edits = len(now.keys() ^ before.keys()) + sum(now[name] != before[name] for name in now.keys() & before.keys())
        edits += self.description != earlier.description
        return edits or int(not self.same_structure(earlier))


def _described(semantics: Mapping) -> str:
    text = str(semantics.get("description") or "")
    return "" if text.startswith("_Auto-generated from `") else text


def _current_definitions(source: str, data: Mapping, records: list[Mapping]) -> list[_Definition]:
    """Describe all classes of a file that share one name."""
    definitions = []
    for number, record in enumerate(records, 1):
        name = str(record["name"])
        semantics = generated_semantics_for_file(source, {"classes": [record]})["entities"][name]
        definitions.append(_Definition(
            ManifestPageSource("entity", source, name, number), _described(semantics), _members(semantics), _texts(semantics),
            record=record, language=data.get("language"),
        ))
    return definitions


def _recorded_definition(
    manifest: SyncManifest, owner: ManifestPageSource, path: str | None, retired: Mapping[ManifestPageSource, Mapping],
    content: str | None,
) -> _Definition:
    known = historical_entity_semantics(manifest, owner, retired=retired)
    semantics = known or {}
    state = manifest.evidence_baselines.get(path or "")
    basis = state.basis if state is not None else None
    if basis is None and path in manifest.tombstones:
        basis = manifest.tombstones[path].last_valid_basis
    structure = basis.concept_observation_hash if basis is not None else None
    return _Definition(owner, _described(semantics), _members(semantics), _texts(semantics), structure=structure,
                       unchanged=structure is not None and basis is not None and basis.source_content_hash == content,
                       forgotten=known is None)


def _records_by_name(data: Mapping) -> dict[str, list[Mapping]]:
    records: dict[str, list[Mapping]] = defaultdict(list)
    for record in data.get("classes", ()):
        records[str(record["name"])].append(record)
    return records


@dataclass(frozen=True)
class _Traits:
    """What tells the classes with one name in a file, or the file itself, from others."""

    summaries: frozenset[str]
    members: frozenset[str]

    @classmethod
    def of(cls, semantics: Mapping, name: str) -> _Traits:
        rows = (semantics.get("entity_occurrences") or {}).get(name) or [(semantics.get("entities") or {}).get(name) or {}]
        return cls(_summaries(map(_described, rows)), frozenset[str]().union(*map(_members, rows)))

    @classmethod
    def of_module(cls, semantics: Mapping) -> _Traits:
        row = semantics.get("module") or {}
        return cls(_summaries([_described(row)]), frozenset((*row.get("classes", ()), *row.get("functions", ()))))

    def differs(self, other: _Traits) -> bool:
        return bool(self.summaries and other.summaries) and not self.summaries & other.summaries

    @property
    def words(self) -> frozenset[str]:
        return frozenset(word for text in self.summaries for word in re.findall(r"\w{4,}", text.casefold()))

    def contradicts(self, other: _Traits) -> bool:
        """Whether both are described, but not alike, and hardly share a member.

        Many exceptions and lists of constants have no members at all. Then the
        longer words of the description have to tell a new wording from
        something else.
        """
        mine, theirs = (self.members, other.members) if self.members or other.members else (self.words, other.words)
        return self.differs(other) and 2 * len(mine & theirs) < max(1, min(len(mine), len(theirs)))

    def unrelated(self, other: _Traits) -> bool:
        """Whether only the name speaks for a declaration at another place, and everything else against it."""
        apart = self.members and other.members and not self.members & other.members
        return self.contradicts(other) or bool(apart) and not self.summaries & other.summaries


def _summaries(descriptions: Iterable[str]) -> frozenset[str]:
    """Return the first line and the first paragraph of each description.

    People edit the rest of a paragraph, and they wrap it anew.
    """
    paragraphs = [text.strip().partition("\n\n")[0] for text in descriptions if text.strip()]
    return frozenset(form for text in paragraphs for form in (text.partition("\n")[0].strip(), " ".join(text.split())))


def are_unrelated(left: Mapping, right: Mapping) -> bool:
    """Whether two recorded descriptions of a class or module hardly have anything in common but the name."""
    before, after = (_Traits(_summaries([_described(texts)]), _members(texts) | frozenset((*texts.get("classes", ()), *texts.get("functions", ()))))
                     for texts in (left, right))
    return before.unrelated(after)


def _moved_groups(
    manifest: SyncManifest, inventory: Mapping[str, Mapping], hashes: Mapping[str, str] | None = None,
) -> dict[_Group, _Group]:
    """Map each class name that is new in a file to the file that had it before.

    A name that only one file had, and only one has now, is enough unless the
    two classes are clearly unrelated. If more files use it, something has to
    tell the class from all others. ``hashes`` are those of the current files.
    """
    def current_traits(path: str, name: str) -> _Traits:
        return _Traits.of(generated_semantics_for_file(
            path, {"classes": _records_by_name(inventory[path])[name]}), name)

    def earlier_traits(path: str, name: str) -> _Traits:
        return _Traits.of(manifest.sources[path].get("generated_semantics") or {}, name)

    before: dict[tuple[object, str], set[str]] = defaultdict(set)
    after: dict[tuple[object, str], set[str]] = defaultdict(set)
    for path, info in manifest.sources.items():
        for name in info.get("entities", ()):
            before[_language(info.get("language")), str(name)].add(path)
    for path, data in inventory.items():
        for record in data.get("classes", ()):
            after[_language(data.get("language")), str(record["name"])].add(path)
    moves: dict[_Group, _Group] = {}
    for key in before.keys() & after.keys():
        (_, name), earlier, current = key, before[key], after[key]
        lost, gained = earlier - current, current - earlier
        if not lost or not gained:
            continue
        if len(earlier) == len(current) == 1:
            (old,), (new,) = lost, gained
            found = {} if earlier_traits(old, name).unrelated(current_traits(new, name)) else {new: old}
        else:
            found = _moved_files(
                {path: earlier_traits(path, name) for path in earlier},
                {path: current_traits(path, name) for path in current},
                {path: str(manifest.sources[path].get("hash") or "") for path in lost},
                {path: (hashes or {}).get(path, "") for path in gained},
            )
        moves.update({(new, name): (old, name) for new, old in found.items()})
    return moves


def _moved_files(
    before: Mapping[str, _Traits], after: Mapping[str, _Traits], lost: Mapping[str, str], gained: Mapping[str, str],
) -> dict[str, str]:
    """Map files that gained a class to files that lost one, if it is surely the same class.

    In this order, one of these has to be true for no other file:

    - Both files have the same content.
    - Both descriptions start with the same line or paragraph.
    - They share at least two members, and at least half of those that no other
      class with this name has. Their descriptions may not start differently.

    Many frameworks prescribe a class name and most of its members. What only
    follows such a convention says nothing.
    """
    moves: dict[str, str] = {}

    def settle(pairs: Iterable[tuple[str, str]]) -> None:
        taken = set(moves.values())
        free = {(old, new) for old, new in pairs
                if old in lost and new in gained and old not in taken and new not in moves}
        earlier, later = Counter(old for old, _ in free), Counter(new for _, new in free)
        moves.update({new: old for old, new in free if earlier[old] == later[new] == 1})

    def traits(rows: Mapping[str, _Traits], kind: str) -> dict[str, frozenset[str]]:
        return {path: getattr(row, kind) for path, row in rows.items()}

    settle(pair for pair, _ in _exclusive(
        *({path: {value} for path, value in files.items() if value} for files in (lost, gained)),
    ))
    settle(pair for pair, _ in _exclusive(traits(before, "summaries"), traits(after, "summaries")))
    shared: dict[tuple[str, str], set[str]] = defaultdict(set)
    for pair, member in _exclusive(traits(before, "members"), traits(after, "members")):
        shared[pair].add(member)
    uses = Counter(member for rows in (before, after) for row in rows.values() for member in row.members)

    def alike(old: _Traits, new: _Traits, common: set[str]) -> bool:
        own = [name for name in old.members | new.members if uses[name] == (name in old.members) + (name in new.members)]
        return len(common) >= 2 and 2 * len(common) >= len(own) and not old.differs(new)

    settle((old, new) for (old, new), common in shared.items() if alike(before[old], after[new], common))
    return moves


def _exclusive(
    before: Mapping[str, Set[str]], after: Mapping[str, Set[str]],
) -> Iterator[tuple[tuple[str, str], str]]:
    """Yield every value that exactly one file had and exactly one has, after these two files."""
    earlier: dict[str, list[str]] = defaultdict(list)
    later: dict[str, list[str]] = defaultdict(list)
    for files, holders in ((before, earlier), (after, later)):
        for path, values in files.items():
            for value in values:
                holders[value].append(path)
    for value in earlier.keys() & later.keys():
        if len(earlier[value]) == len(later[value]) == 1:
            yield (earlier[value][0], later[value][0]), value


def moved_classes(
    manifest: SyncManifest, inventory: Mapping[str, Mapping], source_content_hashes: Mapping[str, str] | None = None,
) -> dict[str, tuple[str, str]]:
    """Return the class names that moved from one file to another one, as reports name them."""
    moves = _moved_groups(manifest, inventory, source_content_hashes)
    counts = Counter(name for _, name in moves)
    return {name: (old, new) for (new, name), (old, _) in sorted(moves.items(), key=lambda item: item[0][::-1])
            if counts[name] == 1}


def _cheapest(costs: list[list[int]]) -> list[int]:
    """Give each row a column of its own, so that the sum is as small as possible (Hungarian method)."""
    rows, columns = len(costs), len(costs[0]) if costs else 0
    row_price, column_price = [0] * (rows + 1), [0] * (columns + 1)
    owner, came_from = [0] * (columns + 1), [0] * (columns + 1)
    for new_row in range(1, rows + 1):
        owner[0], column = new_row, 0
        least: list[float] = [inf] * (columns + 1)
        seen = [False] * (columns + 1)
        while owner[column]:
            seen[column] = True
            row, step, following = owner[column], inf, 0
            for other in range(1, columns + 1):
                if not seen[other]:
                    value = costs[row - 1][other - 1] - row_price[row] - column_price[other]
                    if value < least[other]:
                        least[other], came_from[other] = value, column
                    if least[other] < step:
                        step, following = least[other], other
            for other in range(columns + 1):
                if seen[other]:
                    row_price[owner[other]] += int(step)
                    column_price[other] -= int(step)
                else:
                    least[other] -= step
            column = following
        while column:
            owner[column] = owner[came_from[column]]
            column = came_from[column]
    result = [0] * rows
    for column in range(1, columns + 1):
        if owner[column]:
            result[owner[column] - 1] = column - 1
    return result


def _match(
    current: list[_Definition], recorded: list[_Definition], revivable: list[_Definition], *, moved: bool = False,
) -> dict[ManifestPageSource, ManifestPageSource]:
    """Give each current definition the recorded one that it continues. All of a file are decided at once.

    Each edit costs one, and each text that stays saves two. A new page costs
    five, or more if the definition is close to a recorded one. In its place, a
    definition always costs less than that, so it keeps its page whatever has
    changed. A former page costs more, because an edit can also make a
    definition equal to one that is gone. If several choices cost the same, the
    words of the texts decide, and then the order of the file.
    """
    changes = {(item.owner, known.owner): item.changes(known) for item in current for known in (*recorded, *revivable)}
    nearest = {item.owner: min((changes[item.owner, last.owner] for last in recorded), default=None) for item in current}
    back = {known.owner: item.owner for known in revivable for item in current if item.is_back(known)}
    # Pages of definitions that are still there unchanged, one for each of them. Not for those whose former page
    # is certain, unless the class or the whole file has been elsewhere since then. An equal page is newer then.
    elsewhere = bool(back) and moved or any(known.forgotten for known in revivable)
    kept: dict[ManifestPageSource, _Definition] = {}
    unchanged: set[ManifestPageSource] = set()
    for item, last in sorted(product(current, recorded), key=lambda pair: pair[0].number != pair[1].number):
        if not (changes[item.owner, last.owner] or last.owner in kept or item.owner in unchanged) and (
                elsewhere or item.owner not in back.values()):
            kept[last.owner] = item
            unchanged.add(item.owner)
    # How many edits lead to each definition from another one that is still there unchanged.
    copied = {item.owner: min((changes[item.owner, owner] for owner, holder in kept.items() if holder is not item), default=inf)
              for item in current}

    def new_page(item: _Definition) -> float:
        """A definition that is close to a recorded one is seldom new, unless it is a copy of another one."""
        edits = nearest[item.owner]
        return _NEW_PAGE if edits is None or copied[item.owner] == edits else max(_NEW_PAGE, 2 * _NEW_PAGE - 1 - edits)

    def cost(item: _Definition, known: _Definition, former: bool) -> tuple[float, int, int] | None:
        """Return the costs, followed by what decides between equal ones."""
        edits, last = changes[item.owner, known.owner], nearest[item.owner]
        stay = 2 * len(item.says & known.says)
        order = len(item.words ^ known.words), (item.number - known.number) ** 2
        if known.owner in back:  # The file is as it was then. That is certain for one definition and excludes all others.
            if back[known.owner] != item.owner:
                return None
            # An equal page from elsewhere is newer. It is given up only if another definition needs it.
            return int(elsewhere and last == 0) - 2 * len(item.says), *order
        # A few edits can make a version equal to what another one was. Otherwise it is that one, and has its page.
        if edits and item.owner in unchanged and (edits > _FEW_EDITS or item.rewords(known)):
            return None
        if edits and known.owner in kept and (elsewhere or edits > _FEW_EDITS and not item.extends(known)):
            return None
        in_place = item.number == known.number and not (edits and item.owner in unchanged)
        if (former or moved or not in_place) and known.traits.unrelated(item.traits):
            return None
        if not former or last is None:
            if item.number != known.number and copied[item.owner] < edits:
                return None  # It is rather a copy of another definition.
            return (min(edits, _NEW_PAGE - .5) if in_place else edits) - stay, *order
        if edits and last <= edits:
            return None  # The same here.
        if len(current) > len(recorded) or moved:
            return edits - stay + _COMES_BACK, *order
        # Every definition has a place already. It takes two texts to show that a former one is there again.
        price = edits - stay + _REPLACES
        return (price, *order) if price < new_page(item) - .25 else (new_page(item) - .25, edits, 0)

    pages = [*((last, False) for last in recorded), *((known, True) for known in revivable)]
    costs = [[*(cost(item, known, former) for known, former in pages),
              *((new_page(item), 0, 0) if row == place else None for place in range(len(current)))]
             for row, item in enumerate(current)]
    return {item.owner: pages[column][0].owner for item, column in zip(current, _cheapest(_as_numbers(costs)))
            if column < len(pages)}


def _as_numbers(costs: list[list[tuple[float, int, int] | None]]) -> list[list[int]]:
    """Let a sum of numbers say the same as the sums of the tuples. ``None`` costs more than a new page."""
    known = [found for row in costs for found in row if found is not None]
    second = 1 + len(costs) * max((found[2] for found in known), default=0)
    first = second * (1 + len(costs) * max((found[1] for found in known), default=0))
    return [[8 * _NEW_PAGE * first if found is None else int(4 * found[0]) * first + found[1] * second + found[2]
             for found in row] for row in costs]


def continued_definitions(
    earlier: SyncManifest, later: SyncManifest, source: str, name: str,
) -> Mapping[ManifestPageSource, ManifestPageSource]:
    """Return which earlier definition each one of a file continues, for a class that the file defines several times."""
    def definitions(manifest: SyncManifest) -> list[_Definition]:
        number = Counter(map(str, manifest.sources.get(source, {}).get("entities", ())))[name]
        owners = (ManifestPageSource("entity", source, name, n + 1) for n in range(number))
        return [_recorded_definition(manifest, owner, None, {}, None) for owner in owners]

    return _match(definitions(later), definitions(earlier), [])


class _Recorded:
    """The definitions and pages that the previous sync left behind."""

    def __init__(self, manifest: SyncManifest, prior: _Ownership, reserved: Set[str], hashes: Mapping[str, str]):
        self.manifest = manifest
        self.live: dict[_Group, list[ManifestPageSource]] = {}
        for source, info in manifest.sources.items():
            for name, number in Counter(map(str, info.get("entities", ()))).items():
                self.live[source, name] = [ManifestPageSource("entity", source, name, n + 1) for n in range(number)]
        living = {owner for owners in self.live.values() for owner in owners}
        living.update(ManifestPageSource("module", source) for source in manifest.sources)
        self.pages = {owner: next(iter(paths)) for owner, paths in prior.candidates.items()
                      if owner in living and len(paths) == 1}
        # Another file can have the path of one that is gone. Both have a page then.
        self.gone = {
            path: owner for path, owner in sorted(manifest.page_source_mappings.items())
            if path in manifest.tombstones and (owner.scope == "module" or owner not in living)
        }
        self.reserved = reserved
        self.hashes = hashes
        self.retired = retired_entity_semantics(manifest)
        # Pages of a merged branch. That it has followed them itself settles where they go.
        settled = set(manifest.merged.origins.values()) if manifest.merged is not None else set()
        self.former: dict[ManifestPageSource, str] = {owner: path for path, owner in self.gone.items() if owner in settled}
        self.former_groups: dict[_Group, list[ManifestPageSource]] = defaultdict(list)
        for path, owner in self.gone.items():
            if owner in living or owner in self.former or path in reserved or not self._can_return(path, owner):
                continue
            self.former[owner] = path
            if owner.scope == "entity":
                self.former_groups[owner.source_path, str(owner.entity_name)].append(owner)

    def _can_return(self, path: str, owner: ManifestPageSource) -> bool:
        """Whether a declaration with the same coordinate can be the one that is gone.

        A class that has left a file has a record of its own. The record of a
        file goes with it. Only the same content shows that this file is back.
        """
        basis = self.manifest.tombstones[path].last_valid_basis
        return owner in self.retired or (
            basis is not None and basis.source_content_hash == self.hashes.get(owner.source_path))

    def page(self, owner: ManifestPageSource) -> str | None:
        """Return the page that continues with a declaration."""
        return self.pages.get(owner) or self.former.get(owner)

    def definitions(self, owners: list[ManifestPageSource]) -> list[_Definition]:
        return [_recorded_definition(self.manifest, owner, self.page(owner), self.retired, self.hashes.get(owner.source_path))
                for owner in sorted(owners, key=lambda owner: int(owner.occurrence or 0))]

    def language(self, source: str) -> object:
        return _language(self.manifest.sources.get(source, {}).get("language"))


def _same_page_claimant(
    prior: _Ownership, target: str, source: str, inventory: Mapping[str, Mapping], recorded: _Recorded,
) -> ManifestPageSource | None:
    """Return the owner of a page if ``source`` can be its file under another path.

    A module that moves to another directory keeps its page name, and so do its
    classes if their pages carry the module's name.
    """
    owners = prior.claims.get(portable_path_key(target), set())
    if len(owners) != 1:
        return None
    (owner,) = owners
    if (owner.source_path in inventory or owner not in recorded.pages
            or recorded.language(owner.source_path) != _language(inventory[source].get("language"))):
        return None
    earlier = recorded.manifest.sources[owner.source_path].get("generated_semantics") or {}
    current = generated_semantics_for_file(source, inventory[source])
    name = owner.entity_name
    before, after = ((_Traits.of_module(row) if name is None else _Traits.of(row, name)) for row in (earlier, current))
    return None if before.unrelated(after) else owner


def _entity_origins(
    recorded: _Recorded, prior: _Ownership, inventory: Mapping[str, Mapping],
    pages: Mapping[ManifestPageSource, str], moves: Mapping[_Group, _Group],
) -> dict[ManifestPageSource, ManifestPageSource]:
    origins: dict[ManifestPageSource, ManifestPageSource] = {}
    unknown: list[_Group] = []
    used: set[_Group] = set()
    moved = set(moves.values())
    current = {(source, name): records for source, data in sorted(inventory.items())
               for name, records in _records_by_name(data).items()}

    def definitions(group: _Group) -> list[_Definition]:
        return _current_definitions(group[0], inventory[group[0]], current[group])

    for (source, name), records in current.items():
        group = source, name
        first = ManifestPageSource("entity", source, name, 1)
        if group not in recorded.live:
            claimant = _same_page_claimant(prior, pages[first], source, inventory, recorded)
            if group in moves:
                group = moves[group]
            elif (claimant is not None and claimant.entity_name == name and claimant.occurrence == 1
                    and (claimant.source_path, name) not in moved):
                group = claimant.source_path, name
        live, gone = recorded.live.get(group, []), recorded.former_groups.get((source, name), [])
        used.add(group)
        if not live and not gone:
            unknown.append((source, name))
        elif len(live) == len(records) == 1 and not gone:
            origins[first] = live[0]
        else:
            origins.update(_match(
                definitions((source, name)), recorded.definitions(live), recorded.definitions(gone),
                moved=group != (source, name),
            ))
    # A name with other underscores or case has the same page. In one file, it
    # is the same class with a new name, such as a class that becomes private.
    # Names in other alphabets can share a page as well, without being alike.
    def page_name(group: _Group) -> tuple[str, str, str]:
        source, name = group
        return source, portable_path_key(_page_component(name)), re.sub(r"[\W_]", "", name).casefold()

    renamed: dict[tuple[str, str, str], list[ManifestPageSource]] = {page_name(group): [] for group in unknown}
    for group, owners in recorded.live.items():
        if page_name(group) in renamed and group not in used:
            renamed[page_name(group)].extend(owners)
    for key, owners in renamed.items():
        if owners:
            origins.update(_match(
                [item for group in unknown if page_name(group) == key for item in definitions(group)],
                recorded.definitions(owners), [],
            ))
    return origins


def _other_names(owner: ManifestPageSource, module_page: str) -> Iterator[str]:
    """Names for a page that cannot keep its own, the most telling one first."""
    if owner.scope == "module":
        base = _page_name_from_source_path(owner.source_path)
        kind, names = PageKind.MODULES, (base, _page_name_with_extension(owner.source_path))
    else:
        name = _page_component(str(owner.entity_name))
        kind, base = PageKind.ENTITIES, _page_component(f"{module_page}_{name}")
        names = (f"{name}_{owner.occurrence}", f"{base}_{owner.occurrence}") if (owner.occurrence or 1) > 1 else (base,)
    for stem in names:
        yield canonical_path(kind, stem)
    for number in count(2):
        yield canonical_path(kind, f"{base}_{number}")


def _retained_pages(
    recorded: _Recorded, prior: _Ownership, inventory: Mapping[str, Mapping],
    pages: Mapping[ManifestPageSource, str], origins: Mapping[ManifestPageSource, ManifestPageSource],
    existing: Mapping[str, tuple[str, bool]], marked: Set[str], governed: Set[str],
) -> tuple[RetainedPage, ...]:
    continued = {recorded.page(origin) for origin in origins.values()}
    left: dict[str, ManifestPageSource] = {}
    for path, owner in (*recorded.gone.items(), *((path, owner) for owner, path in recorded.pages.items())):
        if path in continued or portable_path_key(path) not in existing or path in recorded.reserved and owner in pages:
            continue
        if prior.claims.get(portable_path_key(path)) == {owner}:
            left[path] = owner
        elif path not in recorded.gone:
            raise SourceRetirementError(f"Removed page has ambiguous ownership: {path!r}")
    modules = {owner: path for path, owner in recorded.gone.items() if owner.scope == "module"} | recorded.pages
    targets = {portable_path_key(path) for path in pages.values()}
    # Another sync can have moved the file of a page. Then it is not where its record says.
    places = {path: file if portable_path_key(file) != portable_path_key(path) else path
              for path in (*recorded.gone, *recorded.pages.values()) if portable_path_key(path) in existing
              for file in (existing[portable_path_key(path)][0],)}
    # A definition that is gone keeps its number unless a current one has it.
    numbers: dict[_Group, set[int]] = defaultdict(set)
    for owner in (*pages, *left.values()):
        if owner.scope == "entity":
            numbers[owner.source_path, str(owner.entity_name)].add(int(owner.occurrence or 0))
    # Pages that move away leave their names. A name that stays is taken.
    successors = {portable_path_key(path): pages[owner] for owner, origin in origins.items()
                  if (path := recorded.page(origin)) is not None and path != pages[owner]}
    leaving = set(successors)
    leaving.update(portable_path_key(places[path]) for origin in origins.values()
                   if (path := recorded.page(origin)) in places)
    leaving.update(portable_path_key(path) for path in left if places[path] != path)
    leaving.update(portable_path_key(places[path]) for path in left
                   if portable_path_key(places[path]) in targets and path not in recorded.reserved)
    held = {portable_path_key(file) for file, _ in existing.values()}
    # After a merge, the file of a page that stays can have the recorded name of one that has moved.
    staying = {key for path in left if (key := portable_path_key(places[path])) not in targets or path in recorded.reserved}
    taken = targets | staying | ((held | existing.keys() | prior.claims.keys()) - leaving)

    def available(path: str, owner: ManifestPageSource) -> bool:
        """Names in a governance ledger have an identity, which goes along with a page to a new name.

        So one of them is free only if a page of the same class leaves it for
        another name from the ledger. All identities stay where they are then.
        """
        key = portable_path_key(path)
        return key not in taken and (page_uri(path).casefold() not in governed or (
            key in successors and page_uri(successors[key]).casefold() in governed and any(
                (other.source_path, other.entity_name) == (owner.source_path, owner.entity_name) for other in prior.claims[key])))

    result = []
    for path, owner in sorted(left.items(), key=lambda item: (
        item[1].source_path, str(item[1].entity_name or ""), int(item[1].occurrence or 0), item[0],
    )):
        place = owner
        if owner.scope == "entity" and owner in pages:
            used = numbers[owner.source_path, str(owner.entity_name)]
            used.add(max(used) + 1)
            place = ManifestPageSource("entity", owner.source_path, owner.entity_name, max(used))
        final = places[path]
        if portable_path_key(final) in targets and path not in recorded.reserved:
            stem = Path(modules.get(ManifestPageSource("module", owner.source_path), owner.source_path)).stem
            final = next(name for name in _other_names(place, stem) if available(name, owner))
            taken.add(portable_path_key(final))
        result.append(RetainedPage(owner, place, path, existing[portable_path_key(path)][0], final, retired=(
            owner.scope == "entity" and (owner.source_path in inventory or path in marked)
        )))
    return tuple(result)


def trace_page_custody(
    manifest: SyncManifest, inventory: Mapping[str, Mapping], *, prior: _Ownership,
    pages: Mapping[ManifestPageSource, str], existing: Mapping[str, tuple[str, bool]],
    source_content_hashes: Mapping[str, str] | None = None,
    reserved: Set[str] = frozenset(), marked: Set[str] = frozenset(), governed: Set[str] = frozenset(),
) -> PageCustody:
    """Follow every recorded page into the current source without writing anything.

    ``pages`` names the page of each current declaration, and ``existing`` the
    files of the wiki. ``reserved`` pages have custody rules of their own.
    ``governed`` are all names that a governance ledger knows.
    """
    recorded = _Recorded(manifest, prior, reserved, source_content_hashes or {})
    origins = _entity_origins(
        recorded, prior, inventory, pages, _moved_groups(manifest, inventory, source_content_hashes),
    )
    for owner, target in pages.items():
        if owner.scope != "module":
            continue
        if owner.source_path in manifest.sources or owner in recorded.former:
            origins[owner] = owner
            continue
        claimant = _same_page_claimant(prior, target, owner.source_path, inventory, recorded)
        if claimant is not None and claimant.scope == "module":
            origins[owner] = claimant
    if manifest.merged is not None:
        origins.update(manifest.merged.origins)
    revived = {origin: recorded.former[origin] for origin in origins.values() if origin in recorded.former}
    return PageCustody(origins, revived, _retained_pages(
        recorded, prior, inventory, pages, origins, existing, marked, governed,
    ))


__all__ = ["MergedPages", "PageCustody", "RetainedPage", "are_unrelated", "continued_definitions", "moved_classes", "trace_page_custody"]

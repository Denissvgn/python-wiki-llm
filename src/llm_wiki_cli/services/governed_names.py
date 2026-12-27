"""Which page each stable identity of a governance ledger has after a sync.

The ledger keeps every name for one identity, also after the identity has
another one, because reviews and links can refer to it. Page names come from
the source alone, though, so something else can need such a name later.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from llm_wiki_engine.knowledge_governance import ALIAS_LOCATOR, GovernanceLedger
from llm_wiki_engine.sync_manifest import ManifestPageSource
from llm_wiki_engine.sync_ownership import PageTransitionError
from llm_wiki_engine.validation import portable_page_component, portable_path_key
from llm_wiki_engine.wiki_surface import mcp_uri

if TYPE_CHECKING:
    from .sync_transitions import PageTransitionPlan

_Place = tuple[str, str, str]  # Kind, source path, and what a page name has of a class name.
_RENAME = "Give one of the two another name in the source"


def page_uri(path: str) -> str:
    return mcp_uri(Path(path).parent.name, Path(path).stem)


def names_by_identity(ledger: GovernanceLedger) -> dict[str, set[str]]:
    """Return the present name of each identity and all earlier ones. Case makes no difference."""
    names = {uid: {concept.locator.casefold()} for uid, concept in ledger.concepts.items()}
    for alias in ledger.aliases.values():
        if alias.alias_type == ALIAS_LOCATOR:
            names[alias.uid].add(alias.value.casefold())
    return names


def governed_names(ledger: GovernanceLedger | None) -> dict[str, str]:
    """Map every name in the ledger to its identity."""
    return {name: uid for uid, group in names_by_identity(ledger).items() for name in group} if ledger is not None else {}


@dataclass(frozen=True)
class _Page:
    """A page after the sync, with what it describes now and before."""

    path: str
    old_path: str | None
    owner: ManifestPageSource
    earlier_owner: ManifestPageSource | None
    former: bool

    @property
    def name(self) -> str:
        return page_uri(self.path)

    @property
    def before(self) -> str:
        return page_uri(self.old_path).casefold() if self.old_path is not None else ""

    @property
    def places(self) -> set[_Place]:
        return {_place(owner) for owner in (self.owner, self.earlier_owner) if owner is not None}

    @property
    def stays(self) -> bool:
        """Whether its class or module is, or was, in the same file as before."""
        return self.earlier_owner is not None and self.earlier_owner.source_path == self.owner.source_path


def _place(owner: ManifestPageSource) -> _Place:
    """Name a file, or all definitions in a file that share a page name, such as ``Shop`` and ``_Shop``."""
    name = portable_page_component(owner.entity_name, fallback="entity") if owner.entity_name else ""
    return owner.scope, owner.source_path, portable_path_key(name)


def _pages(plan: PageTransitionPlan) -> list[_Page]:
    return [
        *(_Page(item.final_path, item.old_path, item.owner, item.previous_owner, former=False) for item in plan.transitions),
        *(_Page(page.final_path, page.old_path, page.recorded, page.recorded, former=True) for page in plan.retained),
    ]


def identity_moves(plan: PageTransitionPlan, ledger: GovernanceLedger | None) -> dict[str, str]:
    """Return the identities that get another name, or raise if two pages need the same one.

    - A page gets the identity that owns its name.
    - If the ledger does not know this name, the page brings its identity along,
      as long as it is about the same file. If a class or module has moved to
      another file, the identity stays with the old name. Otherwise, nothing
      could have this name in the old place again.
    - If a file defines a class more than once, its pages can trade their names,
      and all identities stay where they are.
    - The identity of a former class or module passes on only after somebody
      has moved its page away.
    """
    pages, names = _pages(plan), governed_names(ledger)
    concepts = ledger.concepts if ledger is not None else {}
    owners: dict[str, _Page] = {}
    for page in pages:
        uid = names.get(page.name.casefold())
        if uid is not None and owners.setdefault(uid, page) is not page:
            both = owners[uid], page
            former = next((item for item in both if item.former), None)
            raise _taken(both[former is both[0]], former) if former is not None else PageTransitionError(
                f"The governance ledger keeps the names of {both[0].path!r} and {page.path!r} for one concept, and two "
                f"declarations map to them. {_RENAME}, then preview again."
            )
    moves = {concepts[uid].locator: page.name for uid, page in owners.items() if page.name != concepts[uid].locator}
    present_names = {concept.locator.casefold(): uid for uid, concept in concepts.items()}
    for page in pages:
        uid = present_names.get(page.before)
        if uid is None or not page.stays or page.name.casefold() in names and not page.former:
            continue
        other = owners.get(uid)
        if other is None:
            moves[concepts[uid].locator] = page.name
        elif not other.places & page.places:  # A former page has left its name because something else needs it.
            raise _taken(other, page)
    return moves


def _taken(page: _Page, holder: _Page) -> PageTransitionError:
    """Say who keeps the name of a page, and how it can become free."""
    who = f"{holder.owner.entity_name!r} from " if holder.owner.entity_name else ""
    message = f"The governance ledger keeps the name of {page.path!r} for {who}{holder.owner.source_path!r}"
    if holder.former:
        which = "the former page" if holder.old_path == page.path else f"its former page {holder.old_path!r}"
        return PageTransitionError(
            f"{message}, which is gone, and another declaration maps to the same page now. Move {which} to a tracked "
            "history path outside the generated wiki, then preview again; sync then creates a new page."
        )
    return PageTransitionError(
        f"{message}, which has another page now, and another declaration maps to this one. A name does not pass on "
        f"while its concept has a page. {_RENAME}, then preview again."
    )


__all__ = ["governed_names", "identity_moves", "names_by_identity", "page_uri"]

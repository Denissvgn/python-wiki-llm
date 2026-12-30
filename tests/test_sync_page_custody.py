"""Ordinary moves of code never stop a sync, and hand-written text stays with its class."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from llm_wiki_cli import api
from llm_wiki_engine.historical_sources import STALE_HEADER
from llm_wiki_engine.source_retirement import SOURCE_MEMBER_REMOVED_HEADER
from llm_wiki_engine.sync_manifest import SyncManifest
from tests.test_sync_page_transitions import _assert_consistent

SHOP = '"""Shops."""\n\n\nclass Shop:\n    """A shop."""\n\n    def sell(self):\n        """Sell it."""\n        return 1\n'
OTHER = "def other():\n    return 1\n"
KEEP = "\n\ndef keep():\n    return 1\n"


def _branches(first: str, second: str) -> str:
    return "import sys\n\nif sys.version_info > (3, 12):\n" + "else:\n".join(
        f"    class Box:\n        def {name}(self):\n            return 1\n" for name in (first, second)
    )


@pytest.fixture
def project(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    class Project:
        wiki = tmp_path / "wiki"

        def write(self, files):
            for name, text in files.items():
                path = tmp_path / "src" / name
                if text is None:
                    path.unlink()
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(text, encoding="utf-8")

        def start(self, files, texts=()):
            self.write({"other.py": OTHER, **files})
            api.bootstrap_wiki("src", "wiki", skip_flows=True)
            for name, text in dict(texts).items():
                page = self.wiki / name
                before, _, after = page.read_text(encoding="utf-8").partition("## Description\n\n")
                page.write_text(f"{before}## Description\n\n{text}\n\n## " + after.partition("\n## ")[2], encoding="utf-8")
            api.sync_wiki("src", "wiki")

        def sync(self, files):
            """Apply a change. A second sync must have nothing left to do."""
            self.write(files)
            api.sync_wiki("src", "wiki", force=True)
            done = self.snapshot()
            api.sync_wiki("src", "wiki")
            again = self.snapshot()
            assert not {path.name for path in done.keys() | again.keys() if done.get(path) != again.get(path)}

        def snapshot(self):
            return {path: path.read_bytes() for path in self.wiki.rglob("*") if path.is_file()}

        def note(self, name, title):
            """Add a section of a person to a Description. It has a review record of its own."""
            before, _, after = self.text(name).partition("## Description\n")
            own, _, rest = after.partition("\n## ")
            (self.wiki / name).write_text(
                f"{before}## Description\n{own.rstrip()}\n\n### {title}\n\nWords on {title}.\n\n## {rest}", encoding="utf-8")

        def state(self):
            """Return the presence of each recorded section by source, class, number and place."""
            state = SyncManifest.load(self.wiki).maintenance_state
            assert state is not None
            return {
                (*(row["coordinate"][field] for field in ("source_path", "qualified_owner", "occurrence")),
                 row["target"]["section_locator"].removeprefix("llm-wiki://entities/")): (row["presence"], row["target_presence"])
                for row in state["observations"].values() if row["target"]["canonical_path"].startswith("entities/")
            }

        def text(self, name):
            return (self.wiki / name).read_text(encoding="utf-8")

        def pages(self, kind="entities"):
            return {path.stem for path in (self.wiki / kind).glob("*.md")}

        def records(self, name):
            state = SyncManifest.load(self.wiki).maintenance_state
            assert state is not None
            return {record: (state["observations"][record], state["records"][record])
                    for record, row in state["observations"].items() if row["target"]["canonical_path"] == name}

        def lint(self):
            monkeypatch.chdir(tmp_path / "src")
            _assert_consistent(self.wiki)
            monkeypatch.chdir(tmp_path)

    return Project()


def test_returning_file_continues_its_pages(project):
    project.start({"app.py": SHOP}, {"entities/Shop.md": "By hand."})
    page = project.wiki / "entities/Shop.md"
    page.write_text(project.text("entities/Shop.md") + "\n## Mine\n\nText.\n", encoding="utf-8")
    api.sync_wiki("src", "wiki")
    records = project.records("entities/Shop.md").keys()
    project.sync({"app.py": None})
    assert project.text("entities/Shop.md").startswith(STALE_HEADER)
    assert {row["presence"] for row, _ in project.records("entities/Shop.md").values()} == {"deleted"}

    project.sync({"app.py": SHOP})
    text = project.text("entities/Shop.md")
    assert text.startswith("# Shop\n") and "## Description\n\nBy hand.\n" in text and text.endswith("## Mine\n\nText.\n")
    assert project.text("modules/app.md").startswith("# app Module\n")
    returned = project.records("entities/Shop.md")
    assert returned.keys() == records
    assert {(row["presence"], record["mapping"]["state"]) for row, record in returned.values()} == {("present", "resolved")}
    project.lint()


def test_changed_file_with_an_earlier_path_gets_pages_of_its_own(project):
    project.start({"app.py": SHOP}, {"entities/Shop.md": "By hand.", "modules/app.md": "About the file."})
    project.sync({"app.py": None})
    project.sync({"app.py": SHOP.replace("A shop.", "One shop.").replace("Shops.", "New shops.").replace("def sell", "def lend")})
    for current, former, own, old, header in (
        ("entities/Shop.md", "entities/Shop_2.md", "One shop.", "By hand.", SOURCE_MEMBER_REMOVED_HEADER),
        ("modules/app.md", "modules/app_py.md", "New shops.", "About the file.", STALE_HEADER),
    ):
        text, history = project.text(current), project.text(former)
        assert f"## Description\n\n{own}\n" in text and old not in text
        assert history.startswith(header) and f"## Description\n\n{old}\n" in history
        assert {row["presence"] for row, _ in project.records(current).values()} == {"present"}
        assert {row["presence"] for row, _ in project.records(former).values()} == {"deleted"}
    assert "**Module:** [app](../modules/app_py.md)" in project.text("entities/Shop_2.md")
    # The new descriptions are not those of a person. They follow the docstrings.
    project.sync({"app.py": SHOP.replace("A shop.", "Two shops.").replace("def sell", "def lend")})
    assert "## Description\n\nTwo shops.\n" in project.text("entities/Shop.md")
    assert "## Description\n\nShops.\n" in project.text("modules/app.md")
    # The earlier class can still come back, now that its file has stayed.
    project.sync({"app.py": SHOP})
    (former,) = project.pages() - {"Shop"}
    assert "By hand." in project.text("entities/Shop.md") and "Two shops." in project.text(f"entities/{former}.md")
    assert project.pages("modules") == {"app", "app_py", "other"}


def test_text_about_a_file_does_not_go_to_the_next_one_with_its_path(project):
    config, helpers = SHOP.replace("Shops.", "Reads settings."), WORKSHOP.replace("class Shop", '"""Tools."""\n\n\nclass Tool')
    project.start({"utils.py": config, "helpers.py": helpers}, {"modules/utils.md": "On settings.", "entities/Shop.md": "On shops."})
    project.sync({"utils.py": None, "config.py": config})
    project.sync({"helpers.py": None, "utils.py": helpers})
    assert "On settings." in project.text("modules/utils_py.md") and "On shops." in project.text("entities/Shop.md")
    assert "## Description\n\nTools.\n" in project.text("modules/utils.md")


def test_text_of_the_docstring_follows_a_file_that_moves_or_returns(project):
    project.start({"app.py": SHOP})
    project.sync({"app.py": None, "lib/app.py": SHOP.replace("Shops.", "All shops.").replace("A shop.", "One shop.")})
    assert "## Description\n\nAll shops.\n" in project.text("modules/app.md")
    assert "## Description\n\nOne shop.\n" in project.text("entities/Shop.md")
    project.sync({"lib/app.py": None})
    project.sync({"lib/app.py": SHOP.replace("Shops.", "All shops.").replace("A shop.", "One shop.")})
    project.sync({"lib/app.py": SHOP})
    assert "## Description\n\nShops.\n" in project.text("modules/app.md")
    assert "## Description\n\nA shop.\n" in project.text("entities/Shop.md")


def test_class_that_becomes_private_keeps_its_page(project):
    project.start({"app.py": SHOP}, {"entities/Shop.md": "By hand."})
    records = project.records("entities/Shop.md").keys()
    project.sync({"app.py": SHOP.replace("class Shop", "class _Shop")})
    text = project.text("entities/Shop.md")
    assert text.startswith("# _Shop\n") and "By hand." in text
    assert project.records("entities/Shop.md").keys() == records
    project.lint()


@pytest.mark.parametrize("moved", [False, True])
def test_remaining_definition_keeps_its_text(project, moved):
    place = "lib/app.py" if moved else "app.py"
    project.start({"app.py": _branches("fresh", "old")}, {"entities/Box.md": "The fresh one.", "entities/Box_2.md": "The old one."})
    project.sync({"app.py": None, place: "class Box:\n    def old(self):\n        return 1\n"})
    assert "The old one." in project.text("entities/Box.md")
    former = project.text("entities/app_Box.md" if moved else "entities/Box_2.md")
    assert "The fresh one." in former and former.startswith(STALE_HEADER if moved else SOURCE_MEMBER_REMOVED_HEADER)
    if not moved:
        project.lint()
        project.sync({"app.py": _branches("fresh", "old")})
        assert "The fresh one." in project.text("entities/Box.md") and "The old one." in project.text("entities/Box_2.md")
        assert project.text("entities/Box.md").startswith("# Box\n")
        project.lint()


@pytest.mark.parametrize("gone", ["class", "file"])
@pytest.mark.parametrize("later", [False, True])
def test_former_page_makes_room_for_another_class(project, gone, later):
    project.start({"app.py": SHOP, "old.py": "class Old:\n    pass\n"}, {"entities/Shop.md": "By hand."})
    # A person links from one former page to the other one.
    link = project.wiki / "entities/Old.md"
    link.write_text(link.read_text(encoding="utf-8").replace("## Attributes", "[Shop](../entities/Shop.md)\n\n## Attributes"),
                    encoding="utf-8")
    api.sync_wiki("src", "wiki")
    records = project.records("entities/Shop.md").keys()
    removal = {"app.py": None if gone == "file" else OTHER, "old.py": OTHER}
    addition = {"games/new.py": "class _Shop:\n    def play(self):\n        return 1\n"}
    if later:
        project.sync(removal)
        project.sync(addition)
    else:
        project.sync(removal | addition)
    text = project.text("entities/Shop.md")
    assert text.startswith("# _Shop\n") and "By hand." not in text and "`play`" in text
    former = project.text("entities/app_Shop.md")
    assert former.startswith(STALE_HEADER if gone == "file" else SOURCE_MEMBER_REMOVED_HEADER) and "By hand." in former
    assert records <= project.records("entities/app_Shop.md").keys()
    assert project.records("entities/Shop.md").keys().isdisjoint(records)
    if gone == "class":
        assert "- [app_Shop](entities/app_Shop.md)" in project.text("index.md")
        project.lint()


def test_renamed_file_keeps_the_text_of_a_shared_class_name(project):
    project.start({"a.py": SHOP, "b.py": "class Shop:\n    pass\n"}, {"entities/a_Shop.md": "By hand."})
    project.sync({"a.py": None, "c.py": SHOP})
    assert "By hand." in project.text("entities/c_Shop.md") and project.pages() == {"b_Shop", "c_Shop"}


def test_page_gets_another_name_while_a_long_file_changes(project):
    """Only the first declarations of a long file have evidence for a review."""
    long = "".join(f"def f{number}():\n    return {number}\n\n\n" for number in range(140))
    project.start({"long.py": long + SHOP.partition("\n\n\n")[2]}, {"entities/Shop.md": "By hand."})
    records = project.records("entities/Shop.md")
    assert {row["implementation"]["status"] for row, _ in records.values()} == {"unavailable"}
    project.sync({"long.py": "X = 1\n" + long + SHOP.partition("\n\n\n")[2], "b.py": "class Shop:\n    pass\n"})
    assert "By hand." in project.text("entities/long_Shop.md")
    followed = project.records("entities/long_Shop.md")
    assert followed.keys() == records.keys()
    for _, record in followed.values():
        assert record["status"] == "pending" and "source-basis-changed" in record["reasons"]


def test_new_spelling_of_a_name_can_need_a_step_in_git(project, capsys):
    from llm_wiki_cli import cli
    from llm_wiki_cli.commands import sync_cmd
    from llm_wiki_engine.sync_transition_execution import PageTransitionExecution

    def sync(*options):
        sync_cmd.run(cli._build_parser().parse_args(["sync", "--src-dir", "src", "--wiki-dir", "wiki", *options]))
        return capsys.readouterr().out

    project.start({"shop.py": SHOP}, {"entities/Shop.md": "By hand."})
    note = "Record it with: git mv --force wiki/entities/Shop.md wiki/entities/SHOP.md\n"
    project.write({"shop.py": SHOP.replace("class Shop", "class SHOP")})
    preview = sync("--dry-run")
    assert "RENAME entity: Shop -> SHOP" in preview and "git mv" not in preview
    done = sync()
    ignores_case = (project.wiki / "entities/shop.MD").exists()
    assert (note in done) == ignores_case
    assert [path.name for path in (project.wiki / "entities").glob("*.md")] == ["SHOP.md"]
    assert "By hand." in project.text("entities/SHOP.md")

    # The former page of one class can leave its name to another one.
    project.write({"shop.py": OTHER, "tool.py": WORKSHOP})
    done = sync()
    assert "RENAME former entity: SHOP -> shop_SHOP" in done and "CREATE entity: Shop" in done
    assert ("Record it with: git mv --force wiki/entities/SHOP.md wiki/entities/Shop.md\n" in done) == ignores_case

    # Both names find a file, as on most computers with macOS or Windows.
    (project.wiki / "entities/SHOP.md").write_text(project.text("entities/Shop.md"), encoding="utf-8")
    execution: Any = SimpleNamespace(root=project.wiki, preview=False, plan=SimpleNamespace(
        staged_moves=[SimpleNamespace(source_path="entities/Shop.md")]))
    PageTransitionExecution._note_spelling(execution, "entities/SHOP.md")
    assert capsys.readouterr().out.endswith(note)
    for name in ("entities/Shop.md", "entities/Tool.md"):
        PageTransitionExecution._note_spelling(execution, name)
    assert not capsys.readouterr().out


SECTIONS = 'class Shop:\n    """A shop.\n\n    ### Hours\n\n    Nine to five.\n    """\n\n    def sell(self):\n        return 1\n'
WORKSHOP = 'class Shop:\n    """A workshop."""\n\n    def repair(self):\n        return 2\n'
ALIAS = "from typing import Literal\n\nShop = Literal['open']\n"


@pytest.mark.parametrize("before, after, rest", [
    (SECTIONS, SECTIONS, ""), (ALIAS, ALIAS, ""),
    (SECTIONS, SHOP, KEEP), (SHOP, SECTIONS, KEEP), (ALIAS, ALIAS.replace("open", "closed"), KEEP),
])
def test_all_sections_of_a_page_return_with_their_class(project, before, after, rest):
    project.start({"shop.py": before + rest})
    project.note("entities/Shop.md", "Prices")
    project.sync({})
    known = {key for key in project.state()}
    assert len(known) == (3 if before is SECTIONS else 2)
    project.sync({"shop.py": rest or None})
    assert set(project.state().values()) == {("deleted", "present")}
    project.note("entities/Shop.md", "Later")
    project.sync({"shop.py": after + rest})
    state = project.state()
    # Nothing can tell whether somebody wrote a text that the source no longer has.
    assert known < state.keys() and set(state.values()) == {("present", "present")}
    assert "Words on Prices." in project.text("entities/Shop.md") and "Words on Later." in project.text("entities/Shop.md")


def test_section_that_left_a_former_page_is_gone_when_the_class_returns(project):
    project.start({"shop.py": SHOP})
    project.note("entities/Shop.md", "Prices")
    project.sync({})
    project.sync({"shop.py": None})
    page = project.wiki / "entities/Shop.md"
    page.write_text(page.read_text(encoding="utf-8").replace("### Prices\n\nWords on Prices.\n\n", ""), encoding="utf-8")
    project.sync({"shop.py": SHOP})
    assert sorted(project.state().values()) == [("present", "deleted"), ("present", "present")]


@pytest.mark.parametrize("other", [None, WORKSHOP])
def test_page_with_sections_gets_another_name_while_its_class_changes(project, other):
    project.start({"shop.py": SECTIONS} if other else {"shop.py": SECTIONS, "tool.py": WORKSHOP})
    old, new = ("Shop", "shop_Shop") if other else ("shop_Shop", "Shop")
    project.note(f"entities/{old}.md", "Prices")
    project.sync({})
    before = project.records(f"entities/{old}.md")
    project.sync({"shop.py": SECTIONS.replace("sell", "lend"), "tool.py": other})
    after = project.records(f"entities/{new}.md")
    assert before.keys() == after.keys() and len(after) == 3
    assert "`lend`" in project.text(f"entities/{new}.md") and "Words on Prices." in project.text(f"entities/{new}.md")
    for _, record in after.values():
        assert {"confirmed-move-basis-changed", "source-basis-changed"} <= set(record["reasons"])


@pytest.mark.parametrize("deleted", [False, True])
def test_class_moves_to_where_another_one_has_been(project, deleted):
    project.start({"shop.py": SECTIONS, "tool.py": WORKSHOP}, {"entities/tool_Shop.md": "A workshop, by hand."})
    project.sync({"shop.py": None})
    if deleted:
        (project.wiki / "entities/shop_Shop.md").unlink()
    project.sync({"tool.py": None, "shop.py": WORKSHOP})
    assert "A workshop, by hand." in project.text("entities/Shop.md")
    assert deleted or project.text("entities/shop_Shop.md").startswith(SOURCE_MEMBER_REMOVED_HEADER)
    # The records of the former class give up the number that the current one needs.
    page = "deleted" if deleted else "present"
    assert project.state() == {
        ("shop.py", "Shop", 1, "Shop#section/Shop~1/Description~1"): ("present", "present"),
        ("shop.py", "Shop", 2, "shop_Shop#section/Shop~1/Description~1"): ("deleted", page),
        ("shop.py", "Shop", 2, "shop_Shop#section/Shop~1/Description~1/Hours~1"): ("deleted", page),
    }


@pytest.mark.parametrize("first", [0, 1])
def test_definitions_that_replace_each_other_find_their_pages_again(project, first):
    """One version of a class goes, the other one replaces it, and a revert brings both back."""
    def lock(place, member):
        return (f'class Lock:\n    """Locks a file on {place}."""\n\n    def acquire(self):\n        """Ask {place}."""\n'
                f'        return 1\n\n    def {member}(self):\n        """Of {place}."""\n        return 1\n')

    locks = [lock("Windows", "handle"), lock("Unix", "fileno")]
    names = ["Lock", "Lock_2"]
    project.start({"lock.py": "\n\n".join(locks)}, {"entities/Lock.md": "Text on Windows.", "entities/Lock_2.md": "Text on Unix."})
    page = project.wiki / f"entities/{names[1 - first]}.md"
    place = ("Unix", "Windows")[first]
    page.write_text(page.read_text(encoding="utf-8").replace(f"| Of {place}. |", f"| Edited for {place}. |"), encoding="utf-8")
    project.sync({})
    pages = {name: project.text(f"entities/{name}.md") for name in names}
    project.sync({"lock.py": locks[first]})
    project.sync({"lock.py": locks[1 - first]})
    text = project.text("entities/Lock.md")
    assert f"Text on {place}." in text and f"| Edited for {place}. |" in text
    project.sync({"lock.py": "\n\n".join(locks)})
    assert {name: project.text(f"entities/{name}.md") for name in names} == pages


@pytest.mark.parametrize("windows, unix, clear", [
    (("Locks on Windows.", "acquire", "Asks msvcrt."), ("Locks with flock.", "acquire", "Calls flock."), True),
    # Only one text tells them apart. That can also be an edit, so the page stays in its place.
    (("Locks a file.", "handle", "Returns the handle."), ("Locks a file.", "fileno", "Returns the number."), False),
])
def test_versions_of_a_class_for_two_systems_find_their_pages_again(project, windows, unix, clear):
    def lock(*versions):
        text = "import sys\n\n"
        for number, (description, method, words) in enumerate(versions):
            text += ("if sys.platform == 'win32':\n" if number == 0 else "else:\n") + (
                f'    class Lock:\n        """{description}"""\n\n        def {method}(self):\n            """{words}"""\n            return 1\n\n')
        return text

    project.start({"lock.py": lock(windows, unix)})
    for page, title in (("entities/Lock.md", "Windows"), ("entities/Lock_2.md", "Unix")):
        project.note(page, title)
    api.sync_wiki("src", "wiki")
    before = {page: project.text(f"entities/{page}.md") for page in ("Lock", "Lock_2")}
    project.sync({"lock.py": lock(windows)})
    project.sync({"lock.py": lock(unix)})
    here, former = ("Unix", "Windows") if clear else ("Windows", "Unix")
    assert f"Words on {here}." in project.text("entities/Lock.md") and unix[2] in project.text("entities/Lock.md")
    assert f"Words on {former}." in project.text("entities/Lock_2.md")
    project.sync({"lock.py": lock(windows, unix)})
    assert {page: project.text(f"entities/{page}.md") for page in before} == before


@pytest.mark.parametrize("file_goes", [False, True])
def test_note_on_a_former_page_does_not_stop_the_next_change(project, file_goes):
    project.start({"shop.py": SHOP + KEEP})
    project.sync({"shop.py": None if file_goes else KEEP})
    project.note("entities/Shop.md", "Why it is gone")
    project.sync({})
    project.sync({"shop.py": KEEP + "\n\nclass Till:\n    def open(self): pass\n"})
    assert "Words on Why it is gone." in project.text("entities/Shop.md")
    project.sync({"tool.py": WORKSHOP})
    assert "Words on Why it is gone." in project.text("entities/shop_Shop.md") and "A workshop." in project.text("entities/Shop.md")


def test_class_moves_to_the_place_of_a_former_member(project):
    project.start({"shop.py": SHOP + KEEP, "tool.py": WORKSHOP})
    project.note("entities/tool_Shop.md", "Prices")
    project.sync({})
    project.sync({"shop.py": KEEP})
    project.sync({"tool.py": KEEP, "shop.py": WORKSHOP})
    assert "Words on Prices." in project.text("entities/Shop.md") and "A shop." in project.text("entities/shop_Shop.md")
    assert {key[2]: value[0] for key, value in project.state().items() if key[0] == "shop.py"} == {1: "present", 2: "deleted"}


def test_class_that_was_split_can_come_back_and_move_on(project):
    shop = SHOP.partition("\n\n\n")[2]
    project.start({"a.py": shop}, {"entities/Shop.md": "By hand."})
    lender = shop.replace("A shop.", "Lends.").replace("sell", "lend")
    project.sync({"a.py": None, "b.py": WORKSHOP, "c.py": lender})
    assert project.state()["a.py", "Shop", 1, "Shop#section/Shop~1/Description~1"] == ("ambiguous", "present")
    project.sync({"a.py": shop, "b.py": None, "c.py": None})
    assert project.state()["a.py", "Shop", 1, "Shop#section/Shop~1/Description~1"] == ("present", "present")
    project.sync({"a.py": None, "d.py": shop})
    assert "By hand." in project.text("entities/Shop.md") and "`d.py:1`" in project.text("entities/Shop.md")


def test_record_of_a_page_that_somebody_deleted_makes_room(project):
    classes = "\n\n\n".join(f"class Shop:\n    def {name}(self): pass" for name in ("first", "second", "third")) + "\n"
    project.start({"shop.py": classes, "tool.py": WORKSHOP})
    project.sync({"shop.py": None})
    (project.wiki / "entities/shop_Shop_3.md").unlink()
    project.sync({})
    project.sync({"tool.py": None, "shop.py": WORKSHOP})
    assert project.state() == {
        ("shop.py", "Shop", 1, "Shop#section/Shop~1/Description~1"): ("present", "present"),
        ("shop.py", "Shop", 2, "shop_Shop_2#section/Shop~1/Description~1"): ("deleted", "present"),
        ("shop.py", "Shop", 3, "shop_Shop#section/Shop~1/Description~1"): ("deleted", "present"),
        ("shop.py", "Shop", 4, "shop_Shop_3#section/Shop~1/Description~1"): ("deleted", "deleted"),
    }


def test_records_stay_with_their_position_when_a_page_gets_another_name(project):
    second = "class Shop:\n    def paint(self): pass\n"
    project.start({"shop.py": SHOP, "tool.py": WORKSHOP + "\n\n" + second},
                  {"entities/tool_Shop.md": "A workshop.", "entities/tool_Shop_2.md": "A painter."})
    before = {place["target"]["canonical_path"]: record for name in ("tool_Shop", "tool_Shop_2")
              for record, (place, _) in project.records(f"entities/{name}.md").items()}
    project.sync({"tool.py": WORKSHOP.replace("class Shop", "class _Shop") + "\n\n" + second})
    # The painter is the first Shop of its file now. The page of the workshop is the second one.
    assert "A painter." in project.text("entities/tool_Shop.md") and "A workshop." in project.text("entities/Shop_2.md")
    for old, new in (("tool_Shop", "tool_Shop"), ("tool_Shop_2", "Shop_2")):
        ((record, (_, row)),) = project.records(f"entities/{new}.md").items()
        assert record == before[f"entities/{old}.md"] and row["status"] == "pending" and "prose-changed" in row["reasons"]


def test_class_that_went_earlier_is_not_ambiguous_later(project):
    project.start({"shop.py": SHOP})
    project.sync({"shop.py": None})
    project.sync({"one.py": WORKSHOP, "two.py": "class Shop:\n    def paint(self): pass\n"})
    state = {key[0]: value for key, value in project.state().items()}
    assert state == {"shop.py": ("deleted", "present"), "one.py": ("present", "present"), "two.py": ("present", "present")}


def test_section_without_a_clear_new_place_can_return(project):
    project.start({"shop.py": SECTIONS})
    # The new page has two other sections, and so the record of this one stays behind.
    project.sync({"shop.py": None, "tool.py": SECTIONS.replace("### Hours", "### Rooms")})
    hours = "Shop#section/Shop~1/Description~1/Hours~1"
    assert project.state()["shop.py", "Shop", 1, hours] == ("ambiguous", "deleted")
    project.sync({"tool.py": SECTIONS})
    assert project.state()["shop.py", "Shop", 1, hours] == ("ambiguous", "present")
    project.sync({"tool.py": SHOP})
    assert project.state()["shop.py", "Shop", 1, hours] == ("ambiguous", "deleted")


def test_two_definitions_part_while_one_has_more_sections(project):
    project.start({"shop.py": SHOP + "\n\n" + WORKSHOP})
    project.note("entities/Shop_2.md", "Prices")
    project.sync({})
    project.sync({"shop.py": None, "one.py": SHOP, "two.py": WORKSHOP})
    # Two files share the definitions of one, so neither continues them, and the text stays.
    assert "Words on Prices." in project.text("entities/Shop_2.md")
    state = {key[2:]: value for key, value in project.state().items() if key[0] == "shop.py"}
    assert {key: value[0] for key, value in state.items()} == {
        (1, "Shop#section/Shop~1/Description~1"): "ambiguous",
        (2, "Shop_2#section/Shop~1/Description~1"): "deleted",
        (2, "Shop_2#section/Shop~1/Description~1/Prices~1"): "deleted",
    }


def test_class_that_leaves_together_with_its_page_is_gone(project):
    project.start({"shop.py": SHOP + "\n\ndef keep(): pass\n"})
    (project.wiki / "entities/Shop.md").unlink()
    project.sync({"shop.py": "def keep(): pass\n"})
    assert set(project.state().values()) == {("deleted", "deleted")} and not project.pages()


def test_generated_page_of_a_former_module_can_go_under_its_new_name(project):
    project.start({"shop.py": OTHER})
    api.sync_wiki("src", "wiki")
    (Path("src") / "shop.py").unlink()
    api.sync_wiki("src", "wiki")
    project.write({"web/shop.py": "def web():\n    return 1\n"})
    api.sync_wiki("src", "wiki")
    assert project.pages("modules") == {"other", "shop", "shop_py"} and "`web/shop.py`" in project.text("modules/shop.md")
    # Nobody has edited the former page, so a forced sync removes it.
    api.sync_wiki("src", "wiki", force=True)
    assert project.pages("modules") == {"other", "shop"}


def test_former_class_is_no_candidate_when_others_with_its_name_appear(project):
    two = "class Shop:\n    def first(self): pass\n\n\nclass Shop:\n    def second(self): pass\n"
    project.start({"gone.py": SHOP, "shop.py": two}, {"entities/shop_Shop.md": "The first.", "entities/shop_Shop_2.md": "The second."})
    project.sync({"gone.py": None})
    # The second definition becomes the first one, and a new class has the other name.
    project.sync({"shop.py": two.replace("class Shop", "class _Shop", 1)})
    state = project.state()
    assert {key[:3]: value for key, value in state.items() if key[0] == "gone.py"} == {("gone.py", "Shop", 1): ("deleted", "present")}
    (page,) = [text for name in project.pages() if "`second`" in (text := project.text(f"entities/{name}.md"))]
    assert "The second." in page


def test_several_classes_retire_while_one_page_makes_room(project):
    boxes = "class Box:\n    def first(self): pass\n\n\nclass Box:\n    def second(self): pass\n"
    project.start({"jobs/run.py": boxes, "shop.py": SHOP + "\n\nclass Unit:\n    def go(self): pass\n"},
                  {"entities/Box.md": "The first.", "entities/Unit.md": "A unit."})
    project.sync({"jobs/run.py": boxes.partition("\n\n\n")[2], "shop.py": SHOP, "run.py": WORKSHOP})
    for name, text in (("Box_2", "The first."), ("Unit", "A unit.")):
        page = project.text(f"entities/{name}.md")
        assert page.startswith(SOURCE_MEMBER_REMOVED_HEADER) and text in page
    # The module page has a longer name now, which the former page follows.
    assert "**Module:** [run](../modules/jobs_run.md)" in project.text("entities/Box_2.md")
    project.lint()


def test_file_that_returns_unchanged_finds_its_pages_as_they_were(project):
    project.start({"shop.py": SHOP})
    headings = {"entities/Shop.md": "## Methods\n", "modules/shop.md": "## Classes\n"}
    for name, heading in headings.items():
        before, _, after = project.text(name).partition(heading)
        text = f"{before}## Own notes\n\nBetween the others.\n\n{heading}{after}"
        (project.wiki / name).write_text(text, encoding="utf-8")
    project.sync({})
    pages = {name: project.text(name) for name in headings}
    assert all("Between the others." in text for text in pages.values())
    project.sync({"shop.py": None})
    project.sync({"shop.py": SHOP})
    assert {name: project.text(name) for name in headings} == pages


def test_file_that_returns_without_its_class_has_no_table_of_it(project):
    keep = "def keep():\n    return 1\n"
    project.start({"shop.py": SHOP + "\n\n" + keep}, {"entities/Shop.md": "By hand."})
    project.sync({"shop.py": None})
    assert project.text("entities/Shop.md").startswith(STALE_HEADER)
    project.sync({"shop.py": keep})
    assert "## Classes" not in project.text("modules/shop.md") and "`keep`" in project.text("modules/shop.md")
    page = project.text("entities/Shop.md")
    assert page.startswith(SOURCE_MEMBER_REMOVED_HEADER) and STALE_HEADER not in page and "By hand." in page


def test_former_class_stays_in_the_index_when_its_file_goes_too(project):
    project.start({"shop.py": SHOP + "\n\ndef keep(): pass\n"})
    project.sync({"shop.py": "def keep(): pass\n"})
    page = project.text("entities/Shop.md")
    listed = project.text("index.md").partition("Retired source members")[2].partition("\n## ")[0]
    assert page.startswith(SOURCE_MEMBER_REMOVED_HEADER) and "entities/Shop.md" in listed
    project.sync({"shop.py": None})
    assert project.text("entities/Shop.md") == page
    assert project.text("index.md").partition("Retired source members")[2].partition("\n## ")[0] == listed


def test_page_that_went_earlier_keeps_its_notice_under_the_name_of_a_later_one(project):
    project.start({"b.py": "class Shop:\n    def rent(self): pass\n\n\n" + SHOP, "lib/a.py": SHOP})
    project.sync({"b.py": SHOP, "lib/a.py": None})
    project.sync({"b.py": None, "lib/a.py": SHOP.replace("class Shop", "class _Shop") + "\n\n" + SHOP.partition("\n\n\n")[2]})
    (page,) = [text for name in project.pages() if "`rent`" in (text := project.text(f"entities/{name}.md"))]
    assert page.startswith(SOURCE_MEMBER_REMOVED_HEADER)


def test_removed_file_does_not_mark_the_page_of_another_one(project):
    project.start({"shop.py": SHOP + "\n\ndef keep(): pass\n", "tool.py": WORKSHOP})
    project.sync({"shop.py": "def keep(): pass\n"})
    former = project.text("entities/shop_Shop.md")
    # Somebody has already deleted the page of the second class.
    (project.wiki / "entities/Shop.md").unlink()
    project.sync({"tool.py": None})
    assert project.pages() == {"shop_Shop"} and project.text("entities/shop_Shop.md") == former


def test_page_of_another_class_is_not_taken_for_a_longer_name(project):
    project.start({"shop.py": "class tool_Shop:\n    def rent(self): pass\n\n\n" + KEEP, "tool.py": WORKSHOP})
    # Somebody has deleted the page of the workshop. The other class is called like a longer name for this page.
    (project.wiki / "entities/Shop.md").unlink()
    project.sync({"shop.py": KEEP, "tool.py": None})
    assert project.pages() == {"tool_Shop"}
    assert project.text("entities/tool_Shop.md").startswith(SOURCE_MEMBER_REMOVED_HEADER)


def test_generated_section_of_a_former_class_does_not_return_as_somebodys_own(project):
    setting = '    model_config = ConfigDict(extra="forbid")\n\n'
    model = ("from pydantic import BaseModel, ConfigDict\n\n\nclass Shop(BaseModel):\n    \"\"\"A shop.\"\"\"\n\n"
             + setting + "    name: str = ''\n" + KEEP)
    project.start({"shop.py": model})
    assert "\n## Model Configuration\n" in project.text("entities/Shop.md")
    project.sync({"shop.py": KEEP})
    project.sync({"shop.py": model.replace(setting, "")})
    assert "\n## Model Configuration\n" not in project.text("entities/Shop.md")


@pytest.mark.parametrize("changed", [False, True])
def test_own_sections_return_with_their_class_and_module(project, changed):
    # A class can return with changes to a file that has stayed.
    rest, names = (KEEP, ["entities/Shop.md"]) if changed else ("", ["entities/Shop.md", "modules/shop.md"])
    project.start({"shop.py": SHOP + rest})
    for name in names:
        with (project.wiki / name).open("a", encoding="utf-8") as page:
            page.write("\n## Own notes\n\nWritten by hand.\n")
    project.sync({})
    project.sync({"shop.py": rest or None})
    project.sync({"shop.py": SHOP.replace("def sell", "def lend") + rest if changed else SHOP})
    for name in names:
        text = project.text(name)
        assert "\n## Own notes\n\nWritten by hand.\n" in text and not text.startswith(">")
        assert text.count("## Own notes") == text.count("## Description") == 1
    assert ("`lend`" in project.text("entities/Shop.md")) == changed


def test_interrupted_sync_leaves_the_original_of_a_former_page(project, monkeypatch):
    from llm_wiki_engine.sync_transition_execution import PageTransitionExecution

    project.start({"old.py": SHOP}, {"entities/Shop.md": "By hand."})
    project.sync({"old.py": None})
    original = project.text("entities/Shop.md")
    project.write({"new.py": WORKSHOP})
    write = PageTransitionExecution.write

    def fail(self, relative, text):
        if self.preview or relative != "entities/Shop.md":
            return write(self, relative, text)
        raise OSError("disk full")

    monkeypatch.setattr(PageTransitionExecution, "write", fail)
    with pytest.raises(Exception, match="disk full"):
        api.sync_wiki("src", "wiki")
    monkeypatch.undo()
    monkeypatch.chdir(project.wiki.parent)
    (recovery,) = project.wiki.glob(".llm-wiki-page-moves-*")
    moves = json.loads((recovery / "recovery.json").read_text(encoding="utf-8"))["moves"]
    (move,) = [row for row in moves if row["source"] == "entities/Shop.md"]
    assert move["destination"] == "entities/old_Shop.md"
    assert (recovery / move["backup"]).read_text(encoding="utf-8") == original
    assert project.text("entities/old_Shop.md") == original
    # Nothing goes on before somebody has looked at it.
    with pytest.raises(api.WorkspaceStateError, match="recovery"):
        api.sync_wiki("src", "wiki")


@pytest.fixture
def ledger(project):
    """Start with stable identities, and return the page that each of them has."""
    from llm_wiki_cli import cli
    from llm_wiki_cli.commands import knowledge_cmd
    from llm_wiki_engine.knowledge_governance import load_governance

    def start(files, texts=()):
        project.start(files, texts)
        knowledge_cmd.run(cli._build_parser().parse_args([
            "knowledge", "init", "--wiki-dir", "wiki", "--bundle-id", "kb_former_page"]))
        project.sync({})
        return governed()

    def governed():
        return {item.locator.removeprefix("llm-wiki://entities/"): uid
                for uid, item in load_governance(project.wiki).ledger.concepts.items() if "entities" in item.locator}

    return SimpleNamespace(start=start, names=governed)


def test_governed_name_of_a_former_page_does_not_pass_on(project, ledger):
    names = ledger.start({"old.py": SHOP, "keep.py": OTHER})
    project.sync({"old.py": None})
    before = project.snapshot()
    project.write({"new.py": "class Shop:\n    def repair(self): pass\n"})
    with pytest.raises(api.WorkspaceStateError, match="keeps the name of 'entities/Shop.md' for 'Shop' from 'old.py'"):
        api.sync_wiki("src", "wiki")
    assert project.snapshot() == before
    # The advice works, and the ledger keeps its one owner of the name.
    (project.wiki / "entities/Shop.md").rename(project.wiki.parent / "Shop.md")
    project.sync({})
    assert "`new.py:1`" in project.text("entities/Shop.md")
    assert ledger.names() == names


def test_advice_on_a_governed_name_works_for_a_class_that_has_a_page(project, ledger):
    names = ledger.start({"old.py": SHOP + KEEP})
    project.sync({"old.py": KEEP})
    project.sync({"a.py": WORKSHOP, "c.py": "class Shop:\n    def lend(self): pass\n"})
    project.write({"c.py": None})
    with pytest.raises(api.WorkspaceStateError, match="keeps the name of 'entities/Shop.md'"):
        api.sync_wiki("src", "wiki")
    (project.wiki / "entities/Shop.md").rename(project.wiki.parent / "Shop.md")
    project.sync({})
    assert "`a.py:1`" in project.text("entities/Shop.md") and ledger.names().items() >= names.items()


def _file(name):
    return f'"""{name}."""\n\n\ndef {name.lower()}():\n    return 1\n'


@pytest.mark.parametrize("files, text, changes", [
    # Two files have one name. One goes, and another one has its path later. The ledger knows both short names.
    ({"config.py": _file("First"), "app/config.py": _file("Second")}, "modules/_config.md",
     [{"config.py": None}, {"config.py": _file("Third")}]),
    ({"api/config.py": _file("First"), "web/config.py": _file("Second")}, "modules/api_config.md",
     [{"api/config.py": None}, {"web/config.py": None}, {"api/config.py": _file("Third")}]),
    # Another file has shared the class name for a while. It comes back, with a second definition in front.
    ({"a.py": SHOP}, "entities/Shop.md",
     [{"b.py": WORKSHOP}, {"b.py": None}, {"b.py": WORKSHOP, "a.py": "class Shop:\n    def rent(self): pass\n\n\n" + SHOP}]),
    # Two files take turns.
    ({"b.py": SHOP}, "entities/Shop.md", [{"lib/b.py": WORKSHOP}, {"lib/b.py": None}, {"lib/b.py": WORKSHOP}]),
])
def test_every_page_finds_a_name_that_the_ledger_does_not_keep_for_another_one(project, ledger, files, text, changes):
    from llm_wiki_engine.knowledge_governance import load_governance

    ledger.start(files, {text: "By hand."})
    known = load_governance(project.wiki).ledger.concepts.keys()
    for change in changes:
        project.sync(change)
    names = {f"{kind}/{name}" for kind in ("entities", "modules") for name in project.pages(kind)}
    assert sum("By hand." in project.text(f"{name}.md") for name in names) == 1
    # Every identity is still there, and each page has one of its own.
    concepts = load_governance(project.wiki).ledger.concepts
    assert known <= concepts.keys()
    assert names <= {item.locator.removeprefix("llm-wiki://") for item in concepts.values()}


def test_file_that_comes_back_gets_its_governed_name_again(project, ledger):
    """The advice about its page was followed in the meantime, and another file had the short name."""
    names = ledger.start({"utils.py": _file("First")})
    project.sync({"lib/utils.py": _file("Second")})
    project.write({"utils.py": None})
    with pytest.raises(api.WorkspaceStateError, match="Move its former page 'modules/_utils.md'"):
        api.sync_wiki("src", "wiki")
    (project.wiki / "modules/_utils.md").rename(project.wiki.parent / "utils.md")
    project.sync({})
    assert "Second." in project.text("modules/utils.md")
    # The second file has had the identity of the first one. It goes back to its own.
    project.sync({"utils.py": _file("First")})
    assert "First." in project.text("modules/_utils.md") and "Second." in project.text("modules/lib_utils.md")
    assert ledger.names().items() >= names.items()


@pytest.mark.parametrize("carried", [False, True])
def test_class_leaves_its_governed_name_behind_when_it_moves_to_another_file(project, ledger, carried):
    from llm_wiki_cli import cli
    from llm_wiki_cli.commands import knowledge_cmd

    names = ledger.start({"a.py": SHOP, "c.py": "class Shop:\n    def lend(self): pass\n"}, {"entities/a_Shop.md": "By hand."})
    project.write({"a.py": None, "b.py": SHOP})
    if carried:  # Somebody wants the identity to go along, and says so.
        knowledge_cmd.run(cli._build_parser().parse_args([
            "knowledge", "move", "--wiki-dir", "wiki", "--uid", names["a_Shop"],
            "--locator", "llm-wiki://entities/b_Shop", "--natural-key", "code-entity:entities/b_Shop.md"]))
    project.sync({})
    assert "By hand." in project.text("entities/b_Shop.md") and "a_Shop" not in project.pages()
    assert (ledger.names()["b_Shop"] == names["a_Shop"]) is carried
    if carried:
        return
    # Another class can come where it was, such as a new command with the file name of an earlier one.
    known = ledger.names()
    project.sync({"a.py": "class Shop:\n    def repair(self): pass\n"})
    assert "By hand." in project.text("entities/b_Shop.md") and "`repair`" in project.text("entities/a_Shop.md")
    assert ledger.names() == known and known["a_Shop"] == names["a_Shop"]


def test_governed_name_stays_with_the_place_of_a_file_that_another_one_takes(project, ledger):
    names = ledger.start({"a/one.py": SHOP, "a/two.py": WORKSHOP, "c/three.py": "class Shop:\n    def lend(self): pass\n"},
                         {"entities/two_Shop.md": "By hand."})
    project.sync({"a/one.py": None})
    project.sync({"a/two.py": None, "a/one.py": WORKSHOP})
    assert "By hand." in project.text("entities/one_Shop.md") and "`a/one.py:1`" in project.text("entities/one_Shop.md")
    assert ledger.names().items() >= names.items()


def test_earlier_name_of_a_concept_passes_on_after_its_page_has_left(project, ledger):
    names = ledger.start({"a.py": SHOP})
    project.sync({"b.py": WORKSHOP})
    assert ledger.names()["a_Shop"] == names["Shop"]
    # The names have changed once. Now both classes are gone, and a third one needs the first name again.
    project.sync({"a.py": None, "b.py": None})
    project.write({"d.py": "class Shop:\n    def lend(self): pass\n"})
    before = project.snapshot()
    with pytest.raises(api.WorkspaceStateError, match="'Shop' from 'a.py', which is gone.*its former page 'entities/a_Shop.md'"):
        api.sync_wiki("src", "wiki")
    assert project.snapshot() == before
    (project.wiki / "entities/a_Shop.md").rename(project.wiki.parent / "a_Shop.md")
    project.sync({})
    assert "`d.py:1`" in project.text("entities/Shop.md") and ledger.names()["Shop"] == names["Shop"]


@pytest.mark.parametrize("before, after, pages", [
    (("sell", "lend"), ("lend", "sell"), {"Shop": "lend", "Shop_2": "sell"}),
    (("sell",), ("lend", "sell"), {"Shop": "lend", "Shop_2": "sell"}),
    (("sell", "lend"), ("lend",), {"Shop": "lend", "Shop_2": "sell"}),
    (("sell", "lend"), ("open", "sell", "lend"), {"Shop": "open", "Shop_2": "sell", "Shop_3": "lend"}),
])
def test_governed_names_stay_when_the_definitions_of_a_class_change(project, ledger, before, after, pages):
    def shops(names):
        return "\n\n".join(f'class Shop:\n    """To {name}."""\n\n    def {name}(self):\n        return 1\n' for name in names)

    paths = [f"entities/Shop{'' if number == 1 else f'_{number}'}.md" for number in range(1, len(before) + 1)]
    names = ledger.start({"app.py": shops(before)}, {path: f"Text on {name}." for path, name in zip(paths, before)})
    project.sync({"app.py": shops(after)})
    for page, name in pages.items():
        text = project.text(f"entities/{page}.md")
        assert f"`{name}`" in text and (f"Text on {name}." if name in before else f"To {name}.") in text
    assert ledger.names().items() >= names.items()


LIBRARY = {f"lib/{name}.py": f"def {name}():\n    return 1\n" for name in ("load", "check", "store", "send", "draw", "fade")}


def _process(*calls):
    return "".join(f"from lib.{name} import {name}\n" for name in calls) + "\n\ndef process():\n" + "".join(
        f"    {name}()\n" for name in calls)


def _write_behavior(project):
    page = project.wiki / "workflows/process.md"
    page.write_text(project.text("workflows/process.md").partition("## Behavior")[0] + "## Behavior\n\nBy hand.\n",
                    encoding="utf-8")
    api.sync_wiki("src", "wiki")


@pytest.mark.parametrize("stays", [False, True])
def test_workflow_page_follows_a_function_into_another_file(project, stays):
    project.start({**LIBRARY, "run.py": _process("load", "check", "store") + OTHER})
    _write_behavior(project)
    # The moved function also calls something new.
    project.sync({"run.py": OTHER if stays else None, "jobs/go.py": _process("load", "check", "store", "send")})
    text = project.text("workflows/process.md")
    assert "**Entry point:** `go.process`" in text and "`send.send`" in text and text.endswith("## Behavior\n\nBy hand.\n")


def test_private_function_takes_over_the_page_name_of_a_former_workflow(project):
    """Without the underscore, both functions have the same page name. The first one has become too short for a page."""
    project.start({**LIBRARY, "release.py": _process("load", "check", "store")})
    assert "**Entry point:** `release.process`" in project.text("workflows/process.md")
    project.sync({
        "release.py": _process("load", "check"),
        "delivery.py": _process("load", "check", "store").replace("def process", "def _process"),
    })
    assert "**Entry point:** `delivery._process`" in project.text("workflows/process.md")
    assert project.pages("workflows") == {"process"}
    project.lint()


@pytest.mark.parametrize("renamed", [False, True])
def test_private_function_takes_over_a_workflow_page_in_its_file(project, renamed):
    project.start({**LIBRARY, "release.py": _process("load", "check", "store")})
    _write_behavior(project)
    private = _process("load", "check", "store").replace("def process", "def _process")
    project.sync({"release.py": private if renamed else _process("load", "check") + "\n\n" + private})
    text = project.text("workflows/process.md")
    assert "**Entry point:** `release._process`" in text and text.endswith("## Behavior\n\nBy hand.\n")
    assert project.pages("workflows") == {"process"}
    project.lint()


def test_workflow_page_that_does_not_name_its_function_stays(project):
    project.start({**LIBRARY, "release.py": _process("load", "check", "store")})
    page = project.wiki / "workflows/process.md"
    page.write_text(page.read_text(encoding="utf-8").replace("`release.process`", "`release.process`, at night", 1), encoding="utf-8")
    before = project.text("workflows/process.md")
    project.write({"release.py": _process("load", "check", "store").replace("def process", "def _process")})
    with pytest.raises(api.WorkspaceStateError, match="Review uncertain workflow owner: workflows/process.md"):
        api.sync_wiki("src", "wiki")
    assert project.text("workflows/process.md") == before


@pytest.mark.parametrize("calls, same", [
    (("load", "check", "store"), True), (("load", "check", "store", "send"), True), (("load", "check"), True),
    # Many scripts begin with the same calls.
    (("load", "check", "send"), False), (("load", "check", "store", "send", "draw"), False), (("load",), False), ((), False),
])
def test_workflow_page_needs_most_of_its_calls(calls, same):
    from llm_wiki_cli.services.workflow_migration import continues_workflow

    page = "# main\n\n## Sequence\n\n1. `load`\n2. `lib.check`\n3. `store`\n\n## Behavior\n\nBy hand.\n"
    assert continues_workflow(page, {"call_sites": [{"symbol": f"tools.{name}"} for name in calls]}) == same


def test_one_call_is_not_enough_for_a_workflow_page():
    from llm_wiki_cli.services.workflow_migration import continues_workflow

    assert not continues_workflow("# main\n\n## Sequence\n\n1. `a.run`\n2. `b.run`\n", {"call_sites": [{"symbol": "c.run"}]})


def test_workflow_text_does_not_pass_to_another_function(project):
    project.start({**LIBRARY, "run.py": _process("load", "check", "store")})
    _write_behavior(project)
    before = project.text("workflows/process.md")
    project.write({"run.py": None, "go.py": _process("send", "draw", "fade")})
    with pytest.raises(api.WorkspaceStateError, match="human-authored Behavior: workflows/process.md"):
        api.sync_wiki("src", "wiki")
    assert project.text("workflows/process.md") == before
    project.sync({})
    text = project.text("workflows/process.md")
    assert "**Entry point:** `go.process`" in text and "By hand." not in text


@pytest.mark.parametrize("changed", [False, True])
@pytest.mark.parametrize("later", [False, True])
def test_infrastructure_files_with_one_page_name_share_the_page(project, changed, later):
    project.start({"a/b/Dockerfile": "FROM python:3.12\n"})
    page = project.wiki / "infrastructure/a_b_Dockerfile.md"
    page.write_text(project.text("infrastructure/a_b_Dockerfile.md").partition("## Notes")[0] + "## Notes\n\nBy hand.\n",
                    encoding="utf-8")
    api.sync_wiki("src", "wiki")
    new = {"a_b/Dockerfile": "FROM python:3.13\n" if changed else "FROM python:3.12\n"}
    if later:
        project.sync({"a/b/Dockerfile": None})
        assert project.text("infrastructure/a_b_Dockerfile.md").startswith("# Removed infrastructure: a/b/Dockerfile")
        project.sync(new)
    else:
        project.sync({"a/b/Dockerfile": None, **new})
    text = project.text("infrastructure/a_b_Dockerfile.md")
    assert text.startswith("# a_b/Dockerfile\n") and text.endswith("## Notes\n\nBy hand.\n")
    assert project.pages("infrastructure") == {"a_b_Dockerfile"}
    project.lint()


def test_class_moves_into_a_long_file(project):
    long = "".join(f"def f{number}():\n    return {number}\n\n\n" for number in range(140))
    project.start({"app.py": SHOP, "long.py": long}, {"entities/Shop.md": "By hand."})
    project.sync({"app.py": OTHER, "long.py": long + SHOP.partition("\n\n\n")[2]})
    assert "By hand." in project.text("entities/Shop.md")
    records = project.records("entities/Shop.md").values()
    # Without evidence for the new place, the class starts with a record of its own.
    assert sorted((row["coordinate"]["source_path"], row["presence"]) for row, _ in records) == [
        ("app.py", "deleted"), ("long.py", "present")]
    project.lint()

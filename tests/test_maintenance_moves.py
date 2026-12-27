"""Stable IDs transfer only through real verified page plans and exact sections."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace

from pathlib import Path
from types import SimpleNamespace

import pytest

from llm_wiki_cli.services.extraction_service import get_inventory_result
from llm_wiki_engine.knowledge_loader import load_knowledge_state
from llm_wiki_engine.maintenance_evidence import (
    MaintenanceCapture,
    _unavailable,
    canonical_hash,
    captured_observations_from_knowledge,
    follow_retained_pages,
    maintenance_transfers_from_page_plan,
    owner_key,
    reconcile_pending_maintenance,
)
from llm_wiki_cli.services.python_implementation import analysis_identity
from llm_wiki_engine.maintenance_state import maintenance_core, new_identity
from llm_wiki_engine.maintenance_status import build_maintenance_status
from llm_wiki_cli.services.sync_transitions import plan_page_transitions
from llm_wiki_engine.sync_manifest import ManifestPageSource
from tests.test_maintenance_reconciliation import (
    MARKDOWN,
    SOURCE,
    adopted,
    acknowledged,
    marker,
    project as project,
)
from tests.test_maintenance_state import event, evidence, target


def moved(project, *, markdown=MARKDOWN):
    knowledge, _ = project
    loaded = load_knowledge_state(Path("wiki"))
    assert loaded.manifest_basis is not None
    manifest = loaded.manifest_basis
    Path("wiki/entities/Batch.md").write_text(MARKDOWN)
    Path("src/policy.py").unlink()
    Path("src/moved.py").write_text(SOURCE)
    collected = get_inventory_result(
        "src", deep=True, capture_implementation_observations=True
    )
    assert collected.source_snapshot is not None
    plan = plan_page_transitions(
        Path("wiki"),
        manifest,
        collected.inventory,
        module_page_map={"moved.py": "moved"},
        entity_occurrence_page_map={("Batch", "moved.py", 1): "Moved"},
    )
    entity = next(t for t in plan.transitions if t.owner.scope == "entity")
    assert entity.previous_owner is not None and entity.old_path == "entities/Batch.md"
    updated = replace(
        knowledge,
        concepts=(
            replace(
                knowledge.concepts[0],
                locator="llm-wiki://entities/Moved",
                document=replace(
                    knowledge.concepts[0].document,
                    page_id="Moved",
                    canonical_path="entities/Moved.md",
                ),
            ),
        ),
    )
    return updated, collected, plan, {"entities/Moved.md": markdown}


def current_capture(updated, collected, plan, pages, previous):
    return captured_observations_from_knowledge(
        updated,
        content_by_page=pages,
        raw_content_by_page={path: text.encode() for path, text in pages.items()},
        page_source_mappings={t.final_path: t.owner for t in plan.transitions},
        captures=collected.implementation_observations,
        source_content_hashes=collected.source_snapshot.captured_content_hashes,
        analysis_compatibility_hash=analysis_identity(collected.analysis_components),
        previous_state=previous,
        missing_source_paths={"policy.py"},
        known_absent_pages={"entities/Batch.md"},
    )


def test_verified_source_and_page_move_preserves_every_section_id_and_history(project):
    guard, state = adopted(project)
    state = acknowledged(state)
    updated, collected, plan, pages = moved(project)
    capture = current_capture(updated, collected, plan, pages, state)
    transfers = maintenance_transfers_from_page_plan(
        state,
        capture,
        plan,
        previous_raw_content_by_page={"entities/Batch.md": MARKDOWN.encode()},
    )
    assert len(transfers.confirmed) == len(state["records"]) == 3
    assert transfers.ambiguous == ()
    result = reconcile_pending_maintenance(
        state, guard, capture, confirmed_transfers=transfers.confirmed
    )
    assert set(result["records"]) == set(state["records"])
    for record_id, row in result["records"].items():
        assert row["status"] == "pending" and row["current_acknowledgment_id"] is None
        assert (
            row["acknowledgment_history"]
            == state["records"][record_id]["acknowledgment_history"]
        )
        assert len(row["coordinate_history"]) == len(row["target_history"]) == 2
        assert (
            result["observations"][record_id]["coordinate"]["source_path"] == "moved.py"
        )
    assert reconcile_pending_maintenance(result, guard, capture) == result


def _registered(state, observed):
    """Return the state with one more record, as an earlier run could have left it."""
    record = new_identity()
    event = {"schema_version": "llm-wiki-maintenance-event/v1", "kind": "register", "record_id": record,
             "expected_state_hash": canonical_hash(state), "observation": deepcopy(observed)}
    return maintenance_core().transition(state, event, deepcopy(observed["basis"])), record


def test_section_with_a_record_of_its_own_gets_no_second_one(project):
    guard, state = adopted(project)
    updated, collected, plan, pages = moved(project)
    capture = current_capture(updated, collected, plan, pages, state)
    taken = next(row for row in capture.by_owner.values() if row["target"]["canonical_path"] == "entities/Moved.md")
    state, other = _registered(state, taken)
    capture = current_capture(updated, collected, plan, pages, state)
    transfers = maintenance_transfers_from_page_plan(
        state, capture, plan, previous_raw_content_by_page={"entities/Batch.md": MARKDOWN.encode()})
    assert len(transfers.confirmed) == len(state["records"]) - 2
    result = reconcile_pending_maintenance(state, guard, capture, confirmed_transfers=transfers.confirmed)
    assert result["records"].keys() == state["records"].keys()
    assert result["observations"][other]["target"] == taken["target"]


def test_possible_place_of_another_record_is_still_observed(project):
    guard, state = adopted(project)
    updated, collected, plan, pages = moved(project)
    capture = current_capture(updated, collected, plan, pages, state)
    place, second = [row for row in capture.by_owner.values() if row["target"]["canonical_path"] == "entities/Moved.md"][:2]
    unsure = next(iter(state["records"]))
    state, known = _registered(state, place)
    old = state["observations"][unsure]
    observed = maintenance_core().observation(
        _unavailable(old["implementation"], reason="ambiguous-owner", source_hash=None), None,
        presence="ambiguous", target=old["target"], target_presence="present")
    candidates = [{"coordinate": deepcopy(row["coordinate"]), "target": deepcopy(row["target"])} for row in (place, second)]
    state = maintenance_core().transition(state, {
        "schema_version": "llm-wiki-maintenance-event/v1", "kind": "ambiguous-move", "record_id": unsure,
        "expected_state_hash": canonical_hash(state), "observation": observed, "candidates": candidates}, observed["basis"])
    # Somebody edits this section. Its own record has to notice.
    changed = {"entities/Moved.md": pages["entities/Moved.md"].replace("\n\n## ", "\n\nEdited.\n\n## ").rstrip() + "\n\nEdited.\n"}
    result = reconcile_pending_maintenance(state, guard, current_capture(updated, collected, plan, changed, state))
    before, after = (value["observations"][known]["basis"]["prose_hash"] for value in (state, result))
    assert before != after and result["records"][known]["status"] == "pending"


def test_missing_prior_capture_never_guesses_section_transfer_from_names_or_hashes(
    project,
):
    _, state = adopted(project)
    updated, collected, plan, pages = moved(project)
    capture = current_capture(updated, collected, plan, pages, state)
    result = maintenance_transfers_from_page_plan(
        state, capture, plan, previous_raw_content_by_page=None
    )
    assert result.confirmed == () and result.ambiguous == ()
    entity_issues = [issue for issue in result.issues if issue["canonical_path"] == "entities/Batch.md"]
    assert {issue["record_id"] for issue in entity_issues} == state["records"].keys()
    for issue in entity_issues:
        assert issue["source_path"] == "policy.py" and issue["planned_path"] == "entities/Moved.md"
        assert issue["section_locator"] == state["observations"][issue["record_id"]]["target"]["section_locator"]


def test_retained_destination_cannot_verify_a_section_transfer(project):
    guard, state = adopted(project)
    updated, collected, plan, pages = moved(project)
    capture = current_capture(updated, collected, plan, pages, state)
    historical = replace(capture, retained_owner_keys=frozenset(capture.by_owner))
    result = maintenance_transfers_from_page_plan(
        state, historical, plan, previous_raw_content_by_page={"entities/Batch.md": MARKDOWN.encode()}
    )
    assert result.confirmed == result.ambiguous == ()
    assert not [issue for issue in result.issues if "record_id" in issue]
    # The records keep their history at the former place, whose source is gone.
    after = reconcile_pending_maintenance(state, guard, historical)
    assert after["records"].keys() == state["records"].keys()
    assert {row["mapping"]["state"] for row in after["records"].values()} == {"deleted"}


def test_retained_owner_observations_cannot_allocate_after_verified_transfer(project):
    guard, previous = adopted(project)
    updated, collected, plan, pages = moved(project)
    current = current_capture(updated, collected, plan, pages, previous)
    retained = {owner_key(row["coordinate"], row["target"]): row for row in previous["observations"].values()}
    assert retained.keys() <= current.retained_owner_keys
    # Historical facts can have both hashes; only freshly joined section owners can register.
    replay = replace(current, by_owner={**current.by_owner, **retained})
    transfers = maintenance_transfers_from_page_plan(
        previous, replay, plan, previous_raw_content_by_page={"entities/Batch.md": MARKDOWN.encode()})
    result = reconcile_pending_maintenance(previous, guard, replay, confirmed_transfers=transfers.confirmed)
    assert set(result["records"]) == set(previous["records"])
    assert all(row["target"]["canonical_path"] == "entities/Moved.md" for row in result["observations"].values())
    assert reconcile_pending_maintenance(result, guard, replay) == result
    report = build_maintenance_status(result, guard, replay, analysis_scope="selected-source").to_payload()
    assert report["coverage"]["untracked_targets"] == []


def test_changed_heading_ancestry_keeps_explicit_unresolved_candidates(project):
    guard, state = adopted(project)
    state = acknowledged(state)
    updated, collected, plan, pages = moved(
        project, markdown=MARKDOWN.replace("# Batch\n", "# Renamed title\n")
    )
    capture = current_capture(updated, collected, plan, pages, state)
    transfers = maintenance_transfers_from_page_plan(
        state,
        capture,
        plan,
        previous_raw_content_by_page={"entities/Batch.md": MARKDOWN.encode()},
    )
    assert transfers.confirmed == ()
    assert len(transfers.ambiguous) == 3
    result = reconcile_pending_maintenance(
        state, guard, capture, ambiguous_transfers=transfers.ambiguous
    )
    assert set(result["records"]) == set(state["records"])
    assert all(
        row["status"] == "pending"
        and row["mapping"]["state"] == "ambiguous"
        and row["mapping"]["candidates"]
        for row in result["records"].values()
    )
    assert all(
        o["presence"] == "ambiguous" and o["implementation"]["status"] == "unavailable"
        for o in result["observations"].values()
    )


def test_no_plan_is_no_implicit_move_proof():
    assert (
        maintenance_transfers_from_page_plan(
            None, MaintenanceCapture({}), None, previous_raw_content_by_page=None
        ).confirmed
        == ()
    )


def _real_adopted(tmp_path, monkeypatch, capsys):
    from llm_wiki_cli import api
    from llm_wiki_cli.services.maintenance_service import adopt_maintenance_authority
    from llm_wiki_engine.sync_manifest import SyncManifest

    monkeypatch.chdir(tmp_path)
    Path("src").mkdir()
    Path("src/policy.py").write_text(SOURCE)
    api.bootstrap_wiki("src", "wiki")
    adopt_maintenance_authority("src", "wiki", recovery_dir="recovery")
    capsys.readouterr()
    state = SyncManifest.load(Path("wiki")).maintenance_state
    assert state is not None
    return state


def test_real_sync_verified_source_move_retains_class_record_id_and_history(
    tmp_path, monkeypatch, capsys
):
    from llm_wiki_cli import cli
    from llm_wiki_engine.sync_manifest import SyncManifest
    import sys

    state = _real_adopted(tmp_path, monkeypatch, capsys)
    ids = {
        record_id
        for record_id, value in state["observations"].items()
        if value["implementation"]["scope"] == "class"
    }
    assert ids
    Path("src/policy.py").rename("src/moved.py")
    monkeypatch.setattr(
        sys,
        "argv",
        ["llm-wiki", "sync", "--src-dir", "src", "--wiki-dir", "wiki", "--no-plugins"],
    )
    cli.main()
    after = SyncManifest.load(Path("wiki")).maintenance_state
    assert after is not None
    for record_id in ids:
        assert record_id in after["records"]
        assert (
            after["observations"][record_id]["coordinate"]["source_path"] == "moved.py"
        )
        assert len(after["records"][record_id]["coordinate_history"]) == 2
        assert "confirmed-move-basis-changed" in after["records"][record_id]["reasons"]
    before = deepcopy(after)
    cli.main()
    assert SyncManifest.load(Path("wiki")).maintenance_state == before


def test_real_ambiguous_source_move_cannot_guess_or_clear_durable_history(
    tmp_path, monkeypatch, capsys
):
    from llm_wiki_cli import cli
    from llm_wiki_engine.sync_manifest import SyncManifest
    import sys

    state = _real_adopted(tmp_path, monkeypatch, capsys)
    Path("src/policy.py").unlink()
    Path("src/one.py").write_text(SOURCE)
    Path("src/two.py").write_text(SOURCE)
    monkeypatch.setattr(
        sys,
        "argv",
        ["llm-wiki", "sync", "--src-dir", "src", "--wiki-dir", "wiki", "--no-plugins"],
    )
    cli.main()
    after = SyncManifest.load(Path("wiki")).maintenance_state
    assert after is not None
    class_ids = {
        record_id
        for record_id, value in state["observations"].items()
        if value["implementation"]["scope"] == "class"
    }
    for record_id in class_ids:
        assert after["records"][record_id]["status"] == "pending"
        assert after["records"][record_id]["mapping"]["state"] == "ambiguous"
        assert len(after["records"][record_id]["mapping"]["candidates"]) == 2
        assert (
            after["records"][record_id]["acknowledgment_history"]
            == state["records"][record_id]["acknowledgment_history"]
        )
        assert after["observations"][record_id]["presence"] == "ambiguous"

    before_repeat = deepcopy(after)
    cli.main()
    assert SyncManifest.load(Path("wiki")).maintenance_state == before_repeat


@pytest.mark.parametrize("unclear", ["Description", "Details"])
@pytest.mark.parametrize("change", ["source changed", "file gone", "class gone"])
def test_unclear_section_is_settled_together_with_a_clear_one(unclear, change):
    """Earlier versions could leave such a pair for one class. The order of the two does not matter."""
    core, guard = maintenance_core(), marker()
    records = {heading: new_identity() for heading in ("Description", "Details")}
    state = core.initial_state(guard, {
        record: core.observation(evidence(), canonical_hash(heading), target=target(heading))
        for heading, record in records.items()})
    lost = core.observation(evidence(reason="ambiguous-owner"), None, presence="ambiguous", target=target(unclear))
    state = core.transition(state, event(state, records[unclear], "ambiguous-move", observation=lost, candidates=[
        {"coordinate": evidence(path=f"{name}.py")["coordinate"], "target": target(unclear, page=f"entities/{name}.md")}
        for name in ("first", "second")]), lost["basis"])

    def seen(heading, presence):
        implementation = {"present": evidence("changed", "changed"), "deleted": evidence(reason="missing-source"),
                          "ambiguous": evidence(reason="ambiguous-owner")}[presence]
        return core.observation(implementation, canonical_hash(heading), presence=presence, target=target(heading))

    present = change == "source changed"
    rows = {heading: seen(heading, "present" if present else
                          "ambiguous" if change == "class gone" and heading == unclear else "deleted") for heading in records}
    by_owner = {owner_key(row["coordinate"], row["target"]): row for row in rows.values()}
    result = reconcile_pending_maintenance(state, guard, MaintenanceCapture(
        by_owner, retained_owner_keys=frozenset() if present else frozenset(by_owner)))
    expected = {record: seen(heading, "present" if present else "deleted") for heading, record in records.items()}
    assert result["observations"] == expected


def test_record_stays_if_another_one_already_describes_its_section_under_the_new_name():
    core = maintenance_core()
    current, left = new_identity(), new_identity()
    state = core.initial_state(marker(), {
        current: core.observation(evidence(), canonical_hash("prose"), target=target()),
        # An earlier version did not take this one along when the page got its present name.
        left: core.observation(evidence(), None, target=target(page="entities/Old.md"), target_presence="deleted"),
    })
    owner = ManifestPageSource("entity", "policy.py", "Batch", 1)
    plan = SimpleNamespace(retained=(), transitions=(SimpleNamespace(
        owner=owner, previous_owner=owner, old_path="entities/Batch.md", final_path="entities/Old.md"),))
    assert follow_retained_pages(state, plan) == state

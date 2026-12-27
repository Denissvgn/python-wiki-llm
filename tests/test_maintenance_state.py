"""Durable authority transitions using the installed implementation validator."""

from copy import deepcopy
import ast
from functools import lru_cache

import pytest

from llm_wiki_engine.maintenance_state import (
    MaintenanceCore,
    MaintenanceError,
    new_identity,
    canonical_hash as hash_json,
)
from llm_wiki_cli.services.implementation_evidence import (
    validate_implementation_evidence,
)
from llm_wiki_cli.services.analysis_capture import capture_analysis
from llm_wiki_cli.services import python_implementation as pi


@lru_cache(maxsize=1)
def _analysis_hash():
    captured = capture_analysis(
        {"python": "llm_wiki_cli.extractors.python_extractor:PythonExtractor"}
    )
    result = pi.analysis_identity(captured)
    assert result is not None
    return result


def evidence(
    source="original",
    execution="original",
    *,
    reason=None,
    parser=None,
    path="policy.py",
    owner="Batch",
):
    descriptor = pi.producer(_analysis_hash())
    assert descriptor is not None
    text = f"# source {source!r}\nclass {owner}:\n    def run(self):\n        return {execution!r}\n"
    rows = pi.capture(
        ast.parse(text), text.encode(), path, configured=descriptor, parsed_source=text
    )["observations"]
    value = next(row["evidence"] for row in rows if row["evidence"]["scope"] == "class")
    if parser is not None:
        value["producer"]["parser_version"] = parser
        value["comparison_id"] = pi.comparison_id(value["producer"])
    if source == "original" and execution != "original":
        original = f"# source {source!r}\nclass {owner}:\n    def run(self):\n        return 'original'\n"
        from llm_wiki_engine.knowledge_storage import digest

        value["source_hash"] = digest(original.encode())
    if reason:
        value.update(
            status="unavailable",
            unavailable_reason=reason,
            executable_hash=None,
            documentation_hash=None,
        )
        value["aggregation"]["complete_scope"] = False
        if reason == "missing-source":
            value["source_hash"] = None
    return value


def target(section="Description", page="entities/Batch.md"):
    return {
        "canonical_path": page,
        "section_locator": "llm-wiki://" + page[:-3] + "#section/" + section + "~1",
        "ownership": "semantic",
    }


@pytest.fixture
def core():
    return MaintenanceCore(validate_implementation_evidence)


def adopt(core, multiple=False):
    guard = {
        "schema_version": "llm-wiki-maintenance-adoption/v1",
        "adoption_id": new_identity(),
        "min_manifest_version": 7,
        "features": {
            "implementation_evidence": 1,
            "maintenance_state": 1,
            "ordinary_acknowledgment": 1,
        },
    }
    first, second = new_identity(), new_identity()
    observations = {
        first: core.observation(evidence(), hash_json("prose"), target=target())
    }
    if multiple:
        observations[second] = core.observation(
            evidence(), hash_json("other prose"), target=target("Details")
        )
    return core.initial_state(guard, observations), first, second


def event(state, record, kind, **fields):
    return {
        "schema_version": "llm-wiki-maintenance-event/v1",
        "kind": kind,
        "record_id": record,
        "expected_state_hash": hash_json(state),
        **fields,
    }


def acknowledge(core, state, record):
    basis = state["observations"][record]["basis"]
    return core.transition(
        state,
        event(
            state,
            record,
            "acknowledge",
            basis=deepcopy(basis),
            actor={
                "kind": "agent",
                "actor_id": "implementation-agent",
                "authority": "ordinary-maintenance",
            },
        ),
        basis,
    )


def test_initial_unreviewed_and_sync_idempotent(core):
    state, first, _ = adopt(core)
    assert state["records"][first]["status"] == "pending"
    assert state["records"][first]["reasons"] == ["unreviewed"]
    assert (
        core.transition(
            state, event(state, first, "sync"), state["observations"][first]["basis"]
        )
        == state
    )


def test_acknowledgment_replay_and_actor_separation(core):
    state, first, _ = adopt(core)
    basis = state["observations"][first]["basis"]
    original_event = event(
        state,
        first,
        "acknowledge",
        basis=basis,
        actor={
            "kind": "agent",
            "actor_id": "agent",
            "authority": "ordinary-maintenance",
        },
    )
    changed = core.transition(state, original_event, basis)
    assert core.transition(changed, original_event, basis) == changed
    ack = changed["records"][first]["acknowledgment_history"][0]
    assert ack["governance_effect"] == "none"
    assert ack["actor"]["kind"] == "agent"


def test_stale_acknowledgment_and_state_rejected(core):
    state, first, _ = adopt(core)
    ack = event(
        state,
        first,
        "acknowledge",
        basis=state["observations"][first]["basis"],
        actor={"kind": "agent", "actor_id": "a", "authority": "ordinary-maintenance"},
    )
    changed = deepcopy(state["observations"][first]["basis"])
    changed["prose_hash"] = hash_json("edited")
    with pytest.raises(MaintenanceError, match="stale-acknowledgment"):
        core.transition(state, ack, changed)
    bad_event = event(state, first, "sync")
    bad_event["expected_state_hash"] = hash_json("stale state")
    with pytest.raises(MaintenanceError, match="state-changed"):
        core.transition(state, bad_event, state["observations"][first]["basis"])


@pytest.mark.parametrize(
    "parser,reason,expected",
    [
        (None, None, "executable-syntax-changed"),
        ("3.14.999", None, "producer-incompatible"),
        (None, "unsupported-syntax", "implementation-unavailable"),
    ],
)
def test_observation_comparison_is_qualified(core, parser, reason, expected):
    state, first, _ = adopt(core)
    state = acknowledge(core, state, first)
    incoming = core.observation(
        evidence("edited", "edited", parser=parser, reason=reason),
        hash_json("prose"),
        target=target(),
    )
    result = core.transition(
        state, event(state, first, "observe", observation=incoming), incoming["basis"]
    )
    reasons = result["records"][first]["reasons"]
    assert expected in reasons
    assert ("executable-syntax-changed" in reasons) is (
        parser is None and reason is None
    )
    assert len(result["records"][first]["acknowledgment_history"]) == 1


def test_identical_source_digest_contradiction_rejected(core):
    state, first, _ = adopt(core)
    incoming = core.observation(
        evidence(execution="contradiction"), hash_json("prose"), target=target()
    )
    with pytest.raises(MaintenanceError, match="identical-source-observation-mismatch"):
        core.transition(
            state,
            event(state, first, "observe", observation=incoming),
            incoming["basis"],
        )


def test_multiple_sections_source_update_and_delete_cascade(core):
    state, first, second = adopt(core, True)
    state = acknowledge(core, acknowledge(core, state, first), second)
    incoming = core.observation(
        evidence("edited", "edited"), hash_json("prose"), target=target()
    )
    changed = core.transition(
        state, event(state, first, "observe", observation=incoming), incoming["basis"]
    )
    assert all(r["status"] == "pending" for r in changed["records"].values())
    assert changed["observations"][second]["basis"]["prose_hash"] == hash_json(
        "other prose"
    )
    deleted = core.observation(
        evidence(reason="missing-source"),
        hash_json("prose"),
        presence="deleted",
        target=target(),
    )
    removed = core.transition(
        changed, event(changed, first, "delete", observation=deleted), deleted["basis"]
    )
    assert all(o["presence"] == "deleted" for o in removed["observations"].values())
    assert all(
        len(r["acknowledgment_history"]) == 1 for r in removed["records"].values()
    )
    assert all("source-deleted" in r["reasons"] for r in removed["records"].values())


def test_target_deletion_restoration_does_not_erase_peer_ack(core):
    state, first, second = adopt(core, True)
    state = acknowledge(core, acknowledge(core, state, first), second)
    removed = core.observation(
        evidence(), None, target=target(), target_presence="deleted"
    )
    changed = core.transition(
        state,
        event(state, first, "delete-target", observation=removed),
        removed["basis"],
    )
    assert changed["records"][second] == state["records"][second]
    restored = core.observation(evidence(), hash_json("prose"), target=target())
    result = core.transition(
        changed,
        event(changed, first, "observe", observation=restored),
        restored["basis"],
    )
    assert "target-restored" in result["records"][first]["reasons"]
    assert result["records"][first]["status"] == "pending"


def test_registration_cas_collision_and_history_preservation(core):
    state, first, second = adopt(core)
    state = acknowledge(core, state, first)
    incoming = core.observation(
        evidence(), hash_json("details"), target=target("Details")
    )
    result = core.transition(
        state, event(state, second, "register", observation=incoming), incoming["basis"]
    )
    assert result["records"][first] == state["records"][first]
    assert result["records"][second]["reasons"] == ["unreviewed"]
    with pytest.raises(MaintenanceError, match="record-collision"):
        core.transition(
            result,
            event(result, second, "register", observation=incoming),
            incoming["basis"],
        )


def _confirm_move(core, state, first, incoming):
    current = state["observations"][first]
    confirmation = {
        "actor": {
            "kind": "agent",
            "actor_id": "move-resolver",
            "authority": "ordinary-maintenance",
        },
        "from_basis_hash": hash_json(state["records"][first]["last_present_basis"]),
        "to_basis_hash": hash_json(incoming["basis"]),
        "from_coordinate": current["coordinate"],
        "to_coordinate": incoming["coordinate"],
        "from_target": current["target"],
        "to_target": incoming["target"],
        "governance_effect": "none",
    }
    return core.transition(
        state,
        event(
            state,
            first,
            "confirm-move",
            observation=incoming,
            confirmation=confirmation,
        ),
        incoming["basis"],
    )


@pytest.mark.parametrize("page_only", [False, True])
def test_confirmed_move_retains_identity_targets_and_ack_history(core, page_only):
    state, first, _ = adopt(core)
    state = acknowledge(core, state, first)
    implementation = evidence(reason="ambiguous-owner") if page_only else evidence(path="moved.py")
    incoming = core.observation(implementation, hash_json("prose"), target=target(page="entities/Moved.md"))
    result = _confirm_move(core, state, first, incoming)
    row = result["records"][first]
    assert row["status"] == "pending" and row["current_acknowledgment_id"] is None
    assert row["acknowledgment_history"] == state["records"][first]["acknowledgment_history"]
    if page_only:
        assert row["coordinate_history"] == state["records"][first]["coordinate_history"]
        assert "implementation-unavailable" in row["reasons"]
        assert result["observations"][first]["implementation"]["executable_hash"] is None
    assert result["records"][first]["record_id"] == first
    assert len(result["records"][first]["target_history"]) == 2
    assert len(result["records"][first]["acknowledgment_history"]) == 1


@pytest.mark.parametrize(("evidence_changes", "prose", "section"), [
    ({"source": "changed"}, "prose", "Description"),
    ({"path": "different.py"}, "prose", "Description"),
    ({"reason": "missing-source"}, "prose", "Description"),
    ({}, "edited", "Description"),
    ({}, "prose", "Details"),
])
def test_unavailable_implementation_requires_exact_page_only_move(core, evidence_changes, prose, section):
    state, first, _ = adopt(core)
    implementation = evidence(**({"reason": "ambiguous-owner"} | evidence_changes))
    incoming = core.observation(implementation, hash_json(prose), target=target(section, page="entities/Moved.md"))
    with pytest.raises(MaintenanceError, match="move-unconfirmed"):
        _confirm_move(core, state, first, incoming)


def test_move_cannot_hide_that_the_text_of_a_section_is_unknown(core):
    state, first, _ = adopt(core)
    unknown = core.observation(evidence(), None, target=target())
    state = core.transition(state, event(state, first, "observe", observation=unknown), unknown["basis"])
    gone = core.observation(evidence(reason="ambiguous-owner"), None, target=target(page="entities/Moved.md"), target_presence="deleted")
    with pytest.raises(MaintenanceError, match="move-unconfirmed"):
        _confirm_move(core, state, first, gone)


@pytest.mark.parametrize("change", ["none", "section left", "other place"])
def test_unclear_section_returns_only_to_its_own_place(core, change):
    state, first, second = adopt(core, True)
    state = acknowledge(core, state, second)
    lost = core.observation(evidence(reason="ambiguous-owner"), None, presence="ambiguous", target=target())
    state = core.transition(state, event(state, first, "ambiguous-move", observation=lost, candidates=[
        {"coordinate": evidence(path=f"{name}.py")["coordinate"], "target": target(page=f"entities/{name}.md")}
        for name in ("first", "second")]), lost["basis"])
    source = evidence()
    source.update(status="unavailable", unavailable_reason="unsupported-producer", executable_hash=None, documentation_hash=None,
                  aggregation=evidence(reason="missing-source")["aggregation"])
    incoming = core.observation(
        source if change != "none" else evidence(), None if change == "section left" else hash_json("prose"),
        target=target(page="entities/Moved.md") if change == "other place" else target(),
        target_presence="deleted" if change == "section left" else "present")
    if change != "none":
        with pytest.raises(MaintenanceError, match="move-unconfirmed"):
            _confirm_move(core, state, first, incoming)
        return
    result = _confirm_move(core, state, first, incoming)
    # The other section of the class was never unclear, so it stays confirmed.
    assert result["observations"][first] == incoming and result["records"][second] == state["records"][second]


def _delete(core, state, record):
    gone = core.observation(evidence(reason="missing-source"), hash_json("prose"), presence="deleted", target=target())
    return core.transition(state, event(state, record, "delete", observation=gone), gone["basis"])


@pytest.mark.parametrize("change, allowed", [
    ("page", True), ("number", True), ("nothing", False), ("prose", False), ("path", False), ("class", False),
    ("section", False), ("kind", False), ("present", False),
])
def test_former_section_can_only_change_its_page_and_number(core, change, allowed):
    state, first, _ = adopt(core)
    state = _delete(core, state, first)
    source = evidence(
        reason="missing-source", path="other.py" if change == "path" else "policy.py",
        owner="Other" if change == "class" else "Batch",
    )
    if change == "number":
        source["coordinate"]["occurrence"] = 2
    place = {
        "page": target(page="entities/Moved.md"), "section": target("Details", page="entities/Moved.md"),
        "prose": target(page="entities/Moved.md"),
        "kind": target(page="modules/Moved.md"),
    }.get(change, target())
    incoming = core.observation(
        source, hash_json("edited" if change == "prose" else "prose"), target=place,
        presence="present" if change == "present" else "deleted",
    )
    if not allowed:
        with pytest.raises(MaintenanceError, match="move-unconfirmed"):
            _confirm_move(core, state, first, incoming)
        return
    result = _confirm_move(core, state, first, incoming)
    assert result["records"][first]["mapping"]["state"] == "deleted"
    assert result["records"][first]["last_present_basis"] == state["records"][first]["last_present_basis"]
    assert result["observations"][first] == incoming


@pytest.mark.parametrize("known", ["evidence", "source", "nothing"])
def test_all_sections_know_that_their_class_is_back(core, known):
    state, first, second = adopt(core, True)
    state = _delete(core, acknowledge(core, state, second), first)
    assert {row["presence"] for row in state["observations"].values()} == {"deleted"}
    source = evidence("restored")
    if known != "evidence":
        # Not every language has evidence for a single class.
        source = evidence(reason="missing-source")
        source.update(unavailable_reason="unsupported-producer",
                      source_hash=evidence("restored")["source_hash"] if known == "source" else None)
    incoming = core.observation(source, hash_json("prose"), target=target())
    if known == "nothing":
        with pytest.raises(MaintenanceError, match="move-unconfirmed"):
            _confirm_move(core, state, first, incoming)
        return
    result = _confirm_move(core, state, first, incoming)
    for record, row in result["observations"].items():
        assert row["presence"] == "present" and row["implementation"] == source
        assert result["records"][record]["mapping"]["state"] == "resolved"
        assert result["records"][record]["status"] == "pending"
        assert "confirmed-move-basis-changed" in result["records"][record]["reasons"]
    assert result["observations"][second]["basis"]["prose_hash"] == hash_json("other prose")
    assert len(result["records"][second]["acknowledgment_history"]) == 1
    core.validate_state(result)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda s, r: s.update(extra=True),
        lambda s, r: s.__setitem__("generation", True),
        lambda s, r: s["records"][r]["reasons"].append(float("nan")),
        lambda s, r: s["records"][r].__setitem__(
            "current_acknowledgment_id", hash_json("invented")
        ),
        lambda s, r: s["observations"][r]["target"].__setitem__(
            "section_locator", "llm-wiki://entities/Batch#section/Description~01"
        ),
    ],
)
def test_malformed_and_contradictory_state_rejected(core, mutate):
    state, first, _ = adopt(core)
    mutate(state, first)
    with pytest.raises(MaintenanceError):
        core.validate_state(state)


def test_history_limit_never_prunes_silently(core):
    state, first, _ = adopt(core)
    state["records"][first]["target_history"] *= 1025
    with pytest.raises(MaintenanceError, match="schema-invalid"):
        core.validate_state(state)


def test_ambiguous_mapping_retains_pending_candidates_and_rejects_ack(core):
    state, first, _ = adopt(core)
    state = acknowledge(core, state, first)
    incoming = core.observation(
        evidence(reason="ambiguous-owner"),
        hash_json("prose"),
        presence="ambiguous",
        target=target(),
    )
    candidates = [
        {"coordinate": evidence(path=path)["coordinate"], "target": target(page=page)}
        for path, page in (("a.py", "entities/A.md"), ("b.py", "entities/B.md"))
    ]
    result = core.transition(
        state,
        event(
            state, first, "ambiguous-move", observation=incoming, candidates=candidates
        ),
        incoming["basis"],
    )
    assert result["records"][first]["mapping"]["candidates"] == candidates
    assert result["records"][first]["status"] == "pending"
    assert len(result["records"][first]["acknowledgment_history"]) == 1
    with pytest.raises(MaintenanceError, match="stale-acknowledgment"):
        acknowledge(core, result, first)


def test_partial_source_deletion_cannot_enter_committed_state(core):
    state, first, _ = adopt(core, True)
    state["observations"][first] = core.observation(
        evidence(reason="missing-source"),
        hash_json("prose"),
        presence="deleted",
        target=target(),
    )
    state["records"][first]["mapping"]["state"] = "deleted"
    with pytest.raises(MaintenanceError, match="partial-source-deletion"):
        core.validate_state(state)


def test_new_target_required_and_normalized_identity_enforced(core):
    with pytest.raises(TypeError):
        core.observation(evidence(), hash_json("prose"))
    state, first, _ = adopt(core)
    state["adoption_id"] = "adoption-local-label"
    with pytest.raises(MaintenanceError, match="identity-invalid"):
        core.validate_state(state)

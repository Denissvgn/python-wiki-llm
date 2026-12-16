"""Normalized changes and collector responses share the drift report contract."""

import pytest

from llm_wiki_cli.services.drift_evidence import Collector
from llm_wiki_cli.services.drift_facts import FactChange, RuleFacts, SourceFact
from llm_wiki_cli.services.drift_report import build_drift_report, validate_drift_report
from tests.test_drift_report import _example, _inputs


def test_moves_and_removals_retain_evidence_when_one_input_is_missing():
    base = Collector("symbols", "base")
    head = Collector("symbols", "head")
    observed = base.row("public", observed=2, emitted=2)
    old = SourceFact("previous.py", "Service")
    move = FactChange("class", "Service", old, SourceFact("new.py", old.value))
    removed = FactChange("member", "Service.start", SourceFact("previous.py", "start()"), None)
    facts = RuleFacts("public", "1", (head, base), (observed,), (removed, move))
    observed["emitted"] = 0
    assert facts.changes == (move, removed)
    assert facts.collectors == (base, head)
    assert facts.coverage[0]["emitted"] == 2
    assert facts.coverage[1] == head.unavailable(
        "public", "Missing collector response", "Repeat collection for this source"
    )
    assert not facts.complete
    for required, expected in ((True, 2), (False, 0)):
        inputs = _inputs(_example("clean-with-size-hold"))
        inputs.update(rules={facts.rule: facts.definition(required=required)},
                      coverage=list(facts.coverage), findings=[])
        report = build_drift_report(**inputs)
        validate_drift_report(report, trusted_rules=inputs["rules"])
        assert report["exit_code"] == expected


def test_rule_observations_cannot_change_the_selected_inputs():
    first = Collector("symbols", "base")
    second = Collector("symbols", "head")
    known = first.row("public", observed=1, emitted=1)
    other = second.row("public", observed=0, emitted=0)
    assert RuleFacts("public", "1", (first, second), (other, known)).complete
    with pytest.raises(ValueError, match="Unexpected collector"):
        RuleFacts("public", "1", (first,), (other,))
    with pytest.raises(ValueError, match="Duplicate collector"):
        RuleFacts("public", "1", (first, first), (known,))
    with pytest.raises(ValueError, match="nonempty collectors"):
        RuleFacts("public", "1", (), ())


def test_invalid_locations_and_unexplained_advisories_are_rejected():
    with pytest.raises(ValueError):
        SourceFact("../outside", "Service")
    with pytest.raises(ValueError):
        SourceFact("lib.py", " ")
    value = SourceFact("lib.py", "Service")
    with pytest.raises(ValueError, match="distinct facts"):
        FactChange("class", "Service", value, value)
    with pytest.raises(ValueError, match="require a reason"):
        FactChange("class", "Service", None, value, review_only=True)

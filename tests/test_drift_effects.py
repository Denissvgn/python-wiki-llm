"""Static observations survive presentation truncation only on a verified declaration."""

from dataclasses import replace

import pytest

from llm_wiki_cli.services import drift_effects
from llm_wiki_cli.services.drift_admission import Admission, PathOutcome
from llm_wiki_cli.services.drift_snapshots import DriftEndpoint, DriftSource
from llm_wiki_cli.services.extraction_service import InventoryRequest, get_inventory_result
from llm_wiki_cli.services.source_snapshot import build_source_snapshot


def _capture(root, text):
    (root / "app.py").write_text(text, encoding="utf-8")
    snapshot = build_source_snapshot(root, coherent=True)
    capture = get_inventory_result(InventoryRequest(
        root, source_snapshot=snapshot, include_plugins=False, deep=True,
        include_empty=True, capture_data_effect_observations=True,
    ))
    source = DriftSource(snapshot, capture, Admission({"app.py": PathOutcome("python", "extracted")}))
    return DriftEndpoint("a" * 40, root, True, source, source, (), {}, "standard", {})


def _index(endpoint, **options):
    return drift_effects.build_effect_evidence(
        endpoint, endpoint.accepted.inventory.inventory, **options,
    )


def _source(size):
    args = ", ".join(f"arg{i}" for i in range(size))
    return f"class Worker:\n    async def run(self, {args}):\n" + "".join(
        f"        self.x{i} = self.y{i}\n        print({i})\n        if arg{i}: return arg{i}\n"
        for i in range(size)
    )


_OWNER = ("app.py", "Worker.run")


def _worker(index):
    owner = index.get(_OWNER)
    assert owner is not None and owner.complete
    return owner


@pytest.mark.parametrize("size", [7, 8, 9, 20])
def test_full_collector_verifies_each_kind_once_with_bounded_display(tmp_path, size):
    endpoint = _capture(tmp_path, _source(size))
    legacy = endpoint.accepted.inventory
    display = legacy.inventory["app.py"]["classes"][0]["methods"][0]["data_effects"]
    assert legacy.data_effect_observations is not None
    coverage = legacy.data_effect_observations["callables"][0]["coverage"]
    index = _index(endpoint)
    owner = _worker(index)
    assert owner is index.get(_OWNER, line=2) and owner.complete
    assert set(owner.kinds) == {"inputs", "reads", "writes", "returns", "boundary_effects"}
    for kind, details in owner.kinds.items():
        assert coverage[kind]["omitted"] == max(0, size - 8)
        assert len(display[kind]) == min(8, size)
        assert (details.observed, details.emitted, details.omitted) == (size, size, 0)
        page = details.page()
        records = list(page.records)
        assert records == display[kind]
        while page.cursor:
            page = details.page(page.cursor)
            assert 0 < len(page.records) <= 8
            records.extend(page.records)
        assert len(records) == size
        if kind == "inputs":
            assert [r["name"] for r in records] == [f"arg{i}" for i in range(size)]
        else:
            assert len({r["line"] for r in records}) == size
        records[0].clear()
        assert list(details.page().records) == display[kind]


def test_ninth_boundary_mutation_and_stale_continuations(tmp_path, monkeypatch):
    endpoint = _capture(tmp_path, _source(9))
    original = _worker(_index(endpoint)).kinds["boundary_effects"]
    cursor = original.page().cursor
    assert cursor and original.page(cursor).records[0]["kind"] == "output"
    assert _worker(_index(endpoint)).kinds["boundary_effects"].page(cursor).records
    for other in (
        _index(replace(endpoint, sha="b" * 40)),
        _index(replace(endpoint, profile="extra")),
        _index(replace(endpoint, helpers={"typescript": "digest"})),
    ):
        with pytest.raises(ValueError):
            _worker(other).kinds["boundary_effects"].page(cursor)
    with pytest.raises(ValueError):
        _worker(_index(endpoint)).kinds["inputs"].page(cursor)
    with monkeypatch.context() as context:
        context.setattr(drift_effects, "_SCHEMA", "changed")
        with pytest.raises(ValueError):
            _worker(_index(endpoint)).kinds["boundary_effects"].page(cursor)
    changed = _capture(tmp_path, _source(9).replace("print(8)", "arg8.read_text()"))
    assert not _index(endpoint).get(_OWNER)
    new = _worker(_index(changed)).kinds["boundary_effects"]
    assert original.page().records == new.page().records
    assert original.digest != new.digest
    assert new.page(new.page().cursor).records[0]["kind"] == "filesystem_read"
    with pytest.raises(ValueError):
        new.page(cursor)


@pytest.mark.parametrize("loss", ["value", "total", "line", "record", "kind", "duplicate"])
def test_mismatched_declaration_is_never_complete(tmp_path, loss):
    endpoint = _capture(tmp_path, _source(9))
    legacy = endpoint.accepted.inventory
    assert legacy.data_effect_observations is not None
    row, = legacy.data_effect_observations["callables"]
    if loss == "value":
        legacy.inventory["app.py"]["classes"][0]["methods"][0]["data_effects"]["reads"].clear()
    elif loss == "total":
        row["coverage"]["inputs"]["omitted"] = 0
    elif loss == "line":
        row["line"] += 1
    elif loss == "record":
        legacy.data_effect_observations["callables"].clear()
    elif loss == "kind":
        del row["coverage"]["inputs"]
    else:
        legacy.data_effect_observations["callables"].append(row)
    assert _index(endpoint).get(_OWNER) is None


def test_identical_symbol_requires_exact_declaration_and_cannot_share_cursor(tmp_path):
    endpoint = _capture(tmp_path, _source(9) * 2)
    index = _index(endpoint)
    assert index.get(_OWNER) is None
    first = index.get(_OWNER, line=2)
    second = index.get(_OWNER, line=31)
    assert first is not None and second is not None
    assert first.complete and second.complete
    assert first.digest != second.digest
    with pytest.raises(ValueError):
        second.kinds["inputs"].page(first.kinds["inputs"].page().cursor)


def test_partial_capture_has_exact_counts_and_no_unbounded_pages(tmp_path):
    endpoint = _capture(tmp_path, "def run():\n" + "    print(1)\n" * 20)
    for limits, emitted, reason in [
        (drift_effects.EffectLimits(records=9), 9, "records"),
        (drift_effects.EffectLimits(bytes=1), 0, "bytes"),
    ]:
        effects = _index(endpoint, limits=limits).get(("app.py", "run"))
        assert effects is not None
        assert not effects.complete and reason in effects.reason
        outputs = effects.kinds["boundary_effects"]
        assert (outputs.observed, outputs.emitted, outputs.omitted) == (20, emitted, 20 - emitted)
        assert outputs.page(limit=20).cursor is None
        for limit in (0, -1, True, 10_000):
            with pytest.raises(ValueError):
                outputs.page(limit=limit)


def test_untrusted_limits_profile_and_exhausted_source_budget(tmp_path):
    endpoint = _capture(tmp_path, _source(9))
    for options in ({"profile": "other"}, {"helpers": {"typescript": "other"}}):
        with pytest.raises(ValueError):
            _index(endpoint, **options)
    for value in (0, True, 10**12):
        with pytest.raises(ValueError):
            drift_effects.EffectLimits(records=value)
    index = _index(endpoint, limits=drift_effects.EffectLimits(source_bytes=1))
    assert index.get(_OWNER) is None
    assert "source bytes" in index.issues["app.py"]


def test_nested_function_overflow_and_empty_function(tmp_path):
    endpoint = _capture(tmp_path, (
        "def empty(): pass\ndef run():\n    def nested():\n"
        + "        print(1)\n" * 20 + "    nested()\n"
    ))
    index = _index(endpoint)
    nested = index.get(("app.py", "run.<locals>.nested"))
    assert nested is not None and nested.complete
    assert nested.kinds["boundary_effects"].emitted == 20
    empty = index.get(("app.py", "empty"))
    assert empty is not None and empty.complete
    assert all(kind.observed == 0 for kind in empty.kinds.values())


def test_endpoint_budget_spans_owners_and_cursors_do_not_hide_partial_capture(tmp_path):
    endpoint = _capture(tmp_path, (
        "def first():\n" + "    print(1)\n" * 7
        + "def second():\n" + "    print(2)\n" * 20
    ))
    limited = _index(endpoint, limits=drift_effects.EffectLimits(records=16))
    first = limited.get(("app.py", "first"))
    second = limited.get(("app.py", "second"))
    assert first is not None and first.complete
    assert second is not None and not second.complete
    kind = second.kinds["boundary_effects"]
    page = kind.page()
    assert page.cursor and len(kind.page(page.cursor).records) == 1
    assert kind.omitted == 11
    full = _index(endpoint).get(("app.py", "second"))
    assert full is not None and full.complete
    with pytest.raises(ValueError):
        full.kinds["boundary_effects"].page(page.cursor)
    limited = _index(endpoint, limits=drift_effects.EffectLimits(declarations=1))
    assert "declaration budget" in limited.issues["app.py"] and not limited.declarations


def test_reject_stale_source_even_when_observations_are_identical(tmp_path):
    original = _worker(_index(_capture(tmp_path, _source(9)))).kinds["inputs"]
    changed = _worker(_index(_capture(tmp_path, _source(9) + "# comment\n"))).kinds["inputs"]
    assert original.digest == changed.digest
    with pytest.raises(ValueError):
        changed.page(original.page().cursor)

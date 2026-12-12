"""Source classification, bounded projection and offline detail verification."""

from copy import deepcopy

import pytest

from llm_wiki_engine.canonical_json import compact_bytes, compact_line_bytes
from llm_wiki_engine.contracts import QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION
from llm_wiki_engine.source_metadata import (
    SOURCE_METADATA_MAX_BYTES,
    SourceMetadataError,
    SourceMetadataProjection,
    changes_digest,
    recover_source_metadata,
    validate_source_metadata,
    validate_source_metadata_details,
    verify_source_metadata_details,
)


def digest(n):
    return "sha256:" + str(n) * 64


BASIS = {
    "source_snapshot": {"identity": digest(1), "input_count": 50},
    "budget": {"request_id": digest(2), "changes_digest": digest(3)},
    "generator": {"policy_digest": digest(4)},
}
PRIORITIES = {"é.py": "high", "文.py": "medium", "a.py": "low", "b.py": "medium"}


def selection(concepts=(), pages=()):
    return {"selection": {
        "concepts": [{"source_path": path} for path in concepts],
        "pages": [{"source_path": path} for path in pages],
    }}


def packet_for(priorities=PRIORITIES, returned=("é.py",), knowledge=None):
    files = {path: {"priority": priorities[path]} for path in returned}
    truncated = len(priorities) > len(files)
    knowledge = knowledge or {}
    return {
        "schema_version": QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION,
        "packet_id": digest(5),
        "basis": deepcopy(BASIS),
        "response": {
            "files": files, "knowledge": knowledge,
            "bounds": {"files": {
                "total": len(priorities), "returned": len(files), "truncated": truncated,
            }},
            "downgraded_files": {}, "truncated": truncated,
            "source_metadata": SourceMetadataProjection(priorities, BASIS).project(files, knowledge),
        },
    }


@pytest.mark.parametrize(("priorities", "returned", "omitted", "expected"), [
    ({}, (), [], "dbde446751e7697ece3bb946f9e5a8c9dc27d2edd058225819185a2d180243c1"),
    (PRIORITIES, ("é.py",), ["a.py", "b.py", "文.py"],
     "a952bda37aa7688b578d740a6073389afc4cd5b4025062e7e7bb02ccd3051647"),
])
def test_digest_vectors_and_canonical_recovery(priorities, returned, omitted, expected):
    packet = packet_for(priorities, returned)
    data = recover_source_metadata(packet, dict(reversed(priorities.items())))
    assert data["omitted_files"] == omitted
    assert data["source_priorities"] == priorities
    assert data["details_digest"] == "sha256:" + expected
    assert data["packet_id"] == packet["packet_id"]
    assert data["source_snapshot"] == BASIS["source_snapshot"]["identity"]
    for form in (data, compact_line_bytes(data)):
        validate_source_metadata_details(form)
        verify_source_metadata_details(packet, form)


def test_native_vector_is_distinct_sorted_and_independent_of_selection_order():
    knowledge = selection(["é.py", "文.py", "文.py"], ["文.py", "a.py"])
    packet = packet_for(knowledge=knowledge)
    response = packet["response"]
    metadata = response["source_metadata"]
    assert metadata["native_only_priorities"] == ["low", "medium"]
    assert metadata["omitted_priority_counts"] == {"high": 0, "medium": 2, "low": 1}
    assert metadata["priority_counts"] == {"high": 1, "medium": 2, "low": 1}
    assert validate_source_metadata(response, basis=BASIS) == {
        "é.py": "high", "a.py": "low", "文.py": "medium",
    }
    knowledge["selection"]["pages"].reverse()
    assert SourceMetadataProjection(PRIORITIES, BASIS).project(response["files"], knowledge) == metadata


def test_max_native_vector_and_64_bit_total_fit_byte_limit():
    paths = [f"文/{'é' * 50}/{n}.py" for n in range(40)]
    priorities = dict.fromkeys(paths, "medium")
    response = packet_for(priorities, (), selection(paths[:20], paths[20:]))["response"]
    metadata = response["source_metadata"]
    assert validate_source_metadata(response, basis=BASIS) == priorities
    assert metadata["native_only_priorities"] == ["medium"] * 40
    maximum = 2**64 - 1
    response["bounds"]["files"]["total"] = metadata["omitted_count"] = maximum
    for field in ("priority_counts", "omitted_priority_counts"):
        metadata[field] = dict.fromkeys(("high", "medium", "low"), maximum // 3)
    assert validate_source_metadata(response, basis=BASIS) == priorities
    assert len(compact_bytes(metadata)) <= SOURCE_METADATA_MAX_BYTES == 1024
    # Even the independent per-field maxima stay bounded before cross-checking sums.
    for field in ("priority_counts", "omitted_priority_counts"):
        metadata[field] = dict.fromkeys(("high", "medium", "low"), maximum)
    assert len(compact_bytes(metadata)) <= 1024
    with pytest.raises(SourceMetadataError):
        validate_source_metadata(response)


def test_changes_bind_implicit_status_and_explicit_evidence():
    implicit = {"request": {"mode": "legacy-last-commit"}}
    absent = {**implicit, "status": "unavailable", "paths_id": None}
    empty = {**implicit, "status": "available", "paths_id": digest(0)}
    assert changes_digest(absent) != changes_digest(empty)
    assert changes_digest(empty) == changes_digest(dict(reversed(empty.items())))
    assert changes_digest({"request": {"index_id": digest(1)}}) != changes_digest(
        {"request": {"index_id": digest(2)}}
    )


@pytest.mark.parametrize(("section", "key"), [
    ("source_snapshot", "identity"), ("budget", "request_id"),
    ("budget", "changes_digest"), ("generator", "policy_digest"),
])
def test_each_binding_changes_digest(section, key):
    packet = packet_for()
    packet["basis"][section][key] = digest(6)
    with pytest.raises(SourceMetadataError):
        recover_source_metadata(packet, PRIORITIES)


def test_projection_copies_input_and_binds_hidden_tiers_paths_and_complement():
    priorities = PRIORITIES.copy()
    projection = SourceMetadataProjection(priorities, BASIS)
    packet = packet_for()
    metadata = packet["response"]["source_metadata"]
    files = packet["response"]["files"]
    priorities.update({"b.py": "low", "a.py": "medium"})
    assert projection.project(files, {}) == metadata
    assert projection.project({}, {})["details_digest"] != metadata["details_digest"]
    renamed = PRIORITIES.copy()
    renamed["z.py"] = renamed.pop("b.py")
    for changed in (priorities, renamed):
        projected = SourceMetadataProjection(changed, BASIS).project(files, {})
        assert projected["priority_counts"] == metadata["priority_counts"]
        assert projected["details_digest"] != metadata["details_digest"]
        with pytest.raises(SourceMetadataError):
            recover_source_metadata(packet, changed)


@pytest.mark.parametrize("paths", [
    ["A.py", "a.py"], ["ß.py", "ss.py"], ["A/b", "a/c"], ["a", "a/b"],
    ["e\u0301.py"], ["./a.py"], ["a//b"], [".."], ["a/../b"], ["~/a"], ["/a"],
    [r"C:\a"], ["file:///tmp/x"], ["a\\b"], ["NUL.py"], ["a."], ["a\x7f"], ["\ud800"],
])
def test_rejects_noncanonical_colliding_and_nonportable_inventory(paths):
    with pytest.raises(SourceMetadataError):
        SourceMetadataProjection(dict.fromkeys(paths, "low"), BASIS)


@pytest.mark.parametrize(("files", "knowledge"), [
    ({"é.py": {"priority": "low"}}, {}), ({"a.py": {}}, {}), ({"x": []}, {}),
    ({}, selection(["x"])), ({}, selection(["a.py"] * 21)), ({}, {"selection": {}}),
])
def test_projection_rejects_invalid_or_unclassified_evidence(files, knowledge):
    with pytest.raises(SourceMetadataError):
        SourceMetadataProjection(PRIORITIES, BASIS).project(files, knowledge)


@pytest.mark.parametrize(("path", "value"), [
    ("mode", "full"), ("unexpected", {}), ("omitted_count", True),
    ("details_truncated", 1), ("details_truncated", False), ("omitted_count", 2**64),
    ("details_digest", digest("A")), ("omitted_priority_counts.low", -1),
    ("priority_counts.medium", 2.0), ("priority_counts.high", True),
    ("priority_counts.extra", 0), ("priority_counts.low", 0),
    ("native_only_priorities", []), ("native_only_priorities", ["unknown"]),
    ("native_only_priorities", ["high"]), ("native_only_priorities", [[]]),
])
def test_rejects_malformed_metadata(path, value):
    response = packet_for(knowledge=selection(["a.py"]))["response"]
    target = response["source_metadata"]
    *prefix, name = path.split(".")
    for key in prefix:
        target = target[key]
    target[name] = value
    with pytest.raises(SourceMetadataError):
        validate_source_metadata(response, basis=BASIS)


def test_visible_commitment_and_downgrade_disclosures():
    response = packet_for(PRIORITIES, tuple(PRIORITIES))["response"]
    response["files"]["é.py"]["detail"] = "slim"
    response["downgraded_files"]["é.py"] = "slim"
    response["truncated"] = True
    assert validate_source_metadata(response, basis=BASIS) == PRIORITIES
    assert response["source_metadata"]["details_truncated"] is False
    for key, value in (
        ("truncated", False), ("downgraded_files", {"x": "deep"}),
        ("downgraded_files", {"é.py": "summary"}),
        ("bounds", {"files": {"total": 5, "returned": 4, "truncated": True}}),
        ("source_metadata", {**response["source_metadata"], "details_digest": digest(9)}),
    ):
        with pytest.raises(SourceMetadataError):
            validate_source_metadata({**response, key: value}, basis=BASIS)


@pytest.mark.parametrize("omitted", [
    ["a.py"], ["b.py", "a.py", "文.py"], ["a.py", "a.py", "文.py"],
    ["a.py", "b.py", "é.py", "文.py"], ["x.py"], [{}],
])
def test_rejects_incomplete_overlapping_or_noncanonical_detail(omitted):
    packet = packet_for()
    record = recover_source_metadata(packet, PRIORITIES)
    record["omitted_files"] = omitted
    with pytest.raises(SourceMetadataError):
        verify_source_metadata_details(packet, record)
    with pytest.raises(SourceMetadataError):
        validate_source_metadata_details(record)


def test_rejects_cross_packet_details_and_noncanonical_bytes():
    packet = packet_for()
    record = recover_source_metadata(packet, PRIORITIES)
    other = {**record, "packet_id": digest(8)}
    validate_source_metadata_details(other)
    with pytest.raises(SourceMetadataError):
        verify_source_metadata_details(packet, other)
    raw = compact_line_bytes(record)
    duplicate = raw.replace(b'"a.py":"low"', b'"a.py":"low","a.py":"low"')
    for malformed in (raw[:-1], raw + b"\n", duplicate, b"\xff", {**record, "extra": 0}):
        with pytest.raises(SourceMetadataError):
            validate_source_metadata_details(malformed)
        with pytest.raises(SourceMetadataError):
            verify_source_metadata_details(packet, malformed)

"""Request normalization and identity boundaries for compact context packets."""

import pytest

from llm_wiki_engine.context_request_format import (
    ProtocolRequestError,
    _validate_protocol_request,
    budget_request_identity,
    validate_budget_request,
)
from llm_wiki_engine.contracts import (
    CONTEXT_BUDGET_PROTOCOL_VERSION,
    CONTEXT_COMPACT_PROTOCOL_VERSION,
    CONTEXT_COMPACT_REFUSAL_SCHEMA_VERSION,
    CONTEXT_METADATA_DETAILS_SCHEMA_VERSION,
    QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION,
)


REQUEST = {
    "protocol": "llm-wiki-context/v4",
    "budget_tokens": 8000,
    "budget_mode": "estimated",
    "format": "packet",
    "source_metadata": "compact",
}


def test_compact_contract_identifiers():
    assert CONTEXT_COMPACT_PROTOCOL_VERSION == REQUEST["protocol"]
    assert QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION == "llm-wiki-qualified-context-packet/v3"
    assert CONTEXT_COMPACT_REFUSAL_SCHEMA_VERSION == "llm-wiki-context-budget-refusal/v2"
    assert CONTEXT_METADATA_DETAILS_SCHEMA_VERSION == "llm-wiki-context-metadata-details/v1"


@pytest.mark.parametrize("mode", ["estimated", "exact"])
def test_compact_request_has_canonical_defaults(mode):
    raw = {**REQUEST, "budget_mode": mode}
    expected = {
        **raw,
        "knowledge_mode": "off",
        "prefer_fresh": False,
        "focus": ["changed", "neighbors"],
        "filters": {},
        "counter_id": None,
    }
    assert validate_budget_request(raw) == _validate_protocol_request(raw) == expected
    assert _validate_protocol_request(expected) == expected
    assert budget_request_identity(expected) == budget_request_identity(raw)


def test_request_identity_vectors_preserve_v3_and_bind_normalized_unicode():
    changes = {"mode": "paths", "paths": ["./z/é.py", "a.py", "z\\é.py"]}
    compact = {**REQUEST, "changes": changes, "focus": ["neighbors", "changed"]}
    normalized = validate_budget_request(compact)
    assert normalized["changes"]["paths"] == ["a.py", "z/é.py"]
    assert validate_budget_request(normalized) == normalized
    legacy = {**compact, "protocol": CONTEXT_BUDGET_PROTOCOL_VERSION}
    del legacy["source_metadata"]
    assert budget_request_identity(compact) == budget_request_identity(normalized) == (
        "sha256:4766acc30347b5224aa36c8d7dfd2ced6b8be59492d141ed273a53ba489a780c"
    )
    assert budget_request_identity(legacy) == (
        "sha256:5a63bff342296e206c1504b5ca1d712c4c79dc81f2a271090051e0289628ef2e"
    )
    assert budget_request_identity(REQUEST) == (
        "sha256:2ed0719b9381ca082c13e5f31f4e1123ddc4662ac62278058cc0fa3882a6e808"
    )
    assert budget_request_identity({"budget_tokens": 8000}) == (
        "sha256:7e4dd2b135ba9bd0a4d489b5bf527caeed778580beb6efb50735b9bf9e18eed2"
    )


@pytest.mark.parametrize("field", REQUEST)
def test_compact_request_requires_explicit_opt_in(field):
    incomplete = {key: value for key, value in REQUEST.items() if key != field}
    with pytest.raises(ProtocolRequestError) as error:
        _validate_protocol_request(incomplete)
    assert error.value.field == field
    with pytest.raises(ProtocolRequestError):
        validate_budget_request(incomplete)


@pytest.mark.parametrize(("field", "value"), [
    ("source_metadata", "full"), ("source_metadata", None), ("source_metadata", []),
    ("budget_mode", None), ("budget_mode", "auto"), ("budget_tokens", True),
    ("format", "markdown"), ("format", "json"), ("format", None),
    ("counter_id", ""), ("knowledge_mode", "unknown"), ("unexpected", True),
    ("changes", {"mode": "staged", "paths": []}),
    ("changes", {"mode": "paths", "paths": ["../outside.py"]}),
])
def test_invalid_compact_fields_rejected_before_capture(field, value):
    for validate in (_validate_protocol_request, validate_budget_request, budget_request_identity):
        with pytest.raises(ProtocolRequestError) as error:
            validate({**REQUEST, field: value})
        assert error.value.field == field
        assert error.value.protocol == CONTEXT_COMPACT_PROTOCOL_VERSION


@pytest.mark.parametrize("version", [1, 2, 3, 5])
def test_source_metadata_cannot_upgrade_other_protocols(version):
    request = {
        "protocol": f"llm-wiki-context/v{version}",
        "source_metadata": "compact",
        "budget_tokens": 8000,
    }
    with pytest.raises(ProtocolRequestError) as error:
        _validate_protocol_request(request)
    assert error.value.field == ("protocol" if version == 5 else "source_metadata")
    with pytest.raises(ProtocolRequestError):
        validate_budget_request(request)

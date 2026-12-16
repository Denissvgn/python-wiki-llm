"""Compare committed OpenAPI exports and their actual generated Markdown."""

import json

import pytest

from llm_wiki_cli.services.api_contracts import build_api_contracts, render_api_contracts_markdown
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_openapi import compare_openapi
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from tests.test_change_selection import git
from tests.test_drift_snapshots import _protect
from tests.test_exact_change_ranges import _commit, _write

_SPEC = "spec/api.json"


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    return root


def _document(paths):
    return {
        "openapi": "3.1.0", "info": {"title": "Items", "version": "1"}, "paths": paths,
    }


def _spec(repo, paths, name=_SPEC):
    _write(repo, name, json.dumps(_document(paths)))


def _operation(**fields):
    return {"responses": {"200": {"description": "OK"}}, **fields}


def _query(name, required=False):
    return {"in": "query", "name": name, "required": required, "schema": {"type": "string"}}


def _path_parameter(name):
    return {"in": "path", "name": name, "required": True, "schema": {"type": "string"}}


def _body(*, required=False, nested=False):
    return {
        "required": required,
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "payload": {
                            "type": "object",
                            "properties": {"value": {"type": "string"}},
                            "required": ["value"] if nested else [],
                        },
                    },
                },
            },
        },
    }


def _capture(repo, *paths):
    selection = select_diff_range(repo, "HEAD~..HEAD")
    return open_drift_snapshots(
        repo, selection, policy_sha=selection.base_sha, required_specs=paths, allow_partial=True,
    )


def _render(endpoint):
    return render_api_contracts_markdown(build_api_contracts(
        {}, openapi_file=_SPEC, source_root=endpoint.root,
    ))


def _section(markdown, label):
    return markdown.split(f"\n## {label}\n", 1)[1].split("\n<a id=", 1)[0].split("\n## Diagnostics", 1)[0]


def test_committed_facts_match_markdown_rendering(repo, monkeypatch):
    def paths(slot, *, candidate):
        routes = {
            f"/items/{{{slot}}}": {"get": _operation(operationId="items", parameters=[
                _path_parameter(slot),
                _query("filter", required=candidate),
            ])},
            "/upload": {"post": _operation(requestBody=_body(required=candidate))},
            "/nested": {"post": _operation(requestBody=_body(nested=candidate))},
        }
        if not candidate:
            routes["/retired"] = {"get": _operation()}
        return routes

    _spec(repo, paths("item_id", candidate=False))
    _commit(repo, "base")
    _spec(repo, paths("slug", candidate=True))
    _commit(repo, "head")
    # A dirty spec is not part of either comparison endpoint.
    _spec(repo, {"/dirty": {"get": _operation()}})
    _protect(monkeypatch)
    with _capture(repo, _SPEC) as pair:
        before, after = _render(pair.base), _render(pair.head)
        facts = compare_openapi(pair)
    assert facts.complete
    assert len(facts.collectors) == 2
    assert [(row["observed"], row["emitted"]) for row in facts.coverage] == [(4, 4), (3, 3)]
    moves, removals = [item for item in facts.changes if item.category == "openapi-operation"]
    assert moves.before and moves.after and not moves.review_only
    assert json.loads(moves.before.value) == {"method": "GET", "path": "/items/{item_id}"}
    assert json.loads(moves.after.value) == {"method": "GET", "path": "/items/{slug}"}
    assert removals.before and removals.after is None and not removals.review_only
    assert "## GET /retired" in before and "## GET /retired" not in after
    previous, current = _section(before, "GET /items/{item_id}"), _section(after, "GET /items/{slug}")
    assert "`item_id` | path | `string` | yes |" in previous
    assert "`slug` | path | `string` | yes |" in current
    assert "`filter` | query | `string` | no |" in previous
    assert "`filter` | query | `string` | yes |" in current
    wires = [item for item in facts.changes if item.category == "openapi-wire-parameter"]
    assert len(wires) == 2
    by_location = {}
    for item in wires:
        assert item.before and item.after and not item.review_only
        before_wire, after_wire = json.loads(item.before.value), json.loads(item.after.value)
        by_location[after_wire["location"]] = (before_wire, after_wire)
    assert by_location["query"][0]["required"] is False
    assert by_location["query"][1]["required"] is True
    assert by_location["path"][1]["wire_name"] == "slug"
    body, = [item for item in facts.changes if item.category == "openapi-request-body"]
    assert body.before and body.after and not body.review_only
    assert body.before.value == "false" and body.after.value == "true"
    assert "- Required: no" in _section(before, "POST /upload")
    assert "- Required: yes" in _section(after, "POST /upload")
    assert _section(before, "POST /nested") == _section(after, "POST /nested")
    nested, = [item for item in facts.changes if item.review_only]
    assert nested.category == "openapi-request-schema"
    assert nested.after and nested.reason
    assert "value" in nested.after.value and "no generated" in nested.reason
    assert all(item.source == _SPEC for change in facts.changes
               for item in (change.before, change.after) if item is not None)


def test_missing_invalid_and_oversize_specs_preserve_independent_facts(repo):
    missing, invalid, oversized, valid = "missing.json", "invalid.yaml", "large.json", _SPEC
    paths = {"/previous": {"get": _operation()}}
    for path in (missing, invalid, valid):
        _spec(repo, paths, path)
    padded = json.dumps(_document(paths)).ljust(16 << 20)
    _write(repo, oversized, padded)
    _commit(repo, "base")
    (repo / missing).unlink()
    _write(repo, invalid, "openapi: [")
    _write(repo, oversized, padded + " ")
    _spec(repo, {})
    _commit(repo, "head")
    with _capture(repo, missing, invalid, oversized, valid) as pair:
        facts = compare_openapi(pair, spec_paths=(missing, invalid, oversized, valid))
    assert not facts.complete
    assert len(facts.coverage) == 8
    rows = {tuple(json.loads(row["source"])): row for row in facts.coverage}
    assert rows["base", oversized]["status"] == "complete"
    assert rows["head", oversized]["reason"] == "OpenAPI input is 16777217 bytes, limit 16777216 bytes"
    assert rows["head", missing]["reason"] == "Missing required OpenAPI input"
    assert rows["head", invalid]["reason"] == "Invalid or unreadable required OpenAPI input"
    assert all(rows["head", path]["status"] == "unavailable" and rows["head", path]["recovery"]
               for path in (missing, invalid, oversized))
    removal, = facts.changes
    assert removal.before and removal.after is None and not removal.review_only
    assert removal.before.source == valid


def test_path_and_wire_ambiguity_do_not_suppress_independent_required_facts(repo, monkeypatch):
    _spec(repo, {
        "/keep": {"post": _operation(parameters=[_query("duplicate"), _query("filter")],
                                    requestBody=_body())},
        "/malformed": {"get": _operation()},
        "/external/{before}": {"get": _operation(parameters=[_path_parameter("before")])},
        "/ambiguous/{before}": {"get": _operation(parameters=[_path_parameter("before")])},
        "/retired": {"delete": _operation()},
    })
    _commit(repo, "base")
    _spec(repo, {
        "/keep": {"post": _operation(parameters=[_query("duplicate"), _query("duplicate", True),
                                                _query("filter", True)],
                                    requestBody=_body(required=True))},
        "/malformed": {"get": []},
        "/external/{after}": {"$ref": "https://example.invalid/hidden-reference-fragment"},
        "/ambiguous/{one}": {"get": _operation()},
        "/ambiguous/{two}": {"get": _operation()},
    })
    _commit(repo, "head")
    _protect(monkeypatch)
    with _capture(repo, _SPEC) as pair:
        facts = compare_openapi(pair)
    assert not facts.complete
    base, head = facts.coverage
    assert base["status"] == "complete" and head["status"] == "partial"
    assert head["unknown"] and head["emitted"] == 1 and head["recovery"]
    assert "ambiguous path templates" in head["reason"]
    assert "hidden-reference-fragment" not in repr(facts)
    assert [item.category for item in facts.changes] == [
        "openapi-operation", "openapi-request-body", "openapi-wire-parameter",
    ]
    removed, _, filter_change = facts.changes
    assert removed.before and "/retired" in removed.before.value
    assert filter_change.after and '"required":true,"wire_name":"filter"' in filter_change.after.value


def test_yaml_and_local_ref_overrides_match_rendered_parameter_evidence(repo):
    doc = _document({
        "/search": {
            "parameters": [{"$ref": "#/components/parameters/Filter"}],
            "get": _operation(),
        },
    })
    doc["components"] = {"parameters": {"Filter": _query("filter", required=True)}}
    # JSON is a valid YAML document. The extensions force both loader paths.
    path = "spec/openapi.yaml"
    _write(repo, path, json.dumps(doc))
    _commit(repo, "base")
    doc["paths"]["/search"]["get"]["parameters"] = [_query("filter")]
    _write(repo, path, json.dumps(doc))
    _commit(repo, "head")
    with _capture(repo, path) as pair:
        before, after = (render_api_contracts_markdown(build_api_contracts(
            {}, openapi_file=path, source_root=endpoint.root,
        )) for endpoint in (pair.base, pair.head))
        facts = compare_openapi(pair)
    assert facts.complete
    change, = facts.changes
    assert change.category == "openapi-wire-parameter"
    assert "`filter` | query | `string` | yes |" in before
    assert "`filter` | query | `string` | no |" in after
    assert change.after and json.loads(change.after.value)["required"] is False


def test_only_admitted_policy_paths_are_read_and_static_routes_are_qualified(repo, monkeypatch):
    _write(repo, "app.py", "from fastapi import FastAPI\napp = FastAPI()\n")
    _spec(repo, {"/before": {"get": _operation()}})
    _commit(repo, "base")
    _write(repo, "app.py", """from fastapi import FastAPI
app = FastAPI()
@app.get(dynamic_path())
def route(): pass
""")
    _spec(repo, {})
    _commit(repo, "head")
    _protect(monkeypatch)
    with _capture(repo) as pair:
        facts = compare_openapi(pair)
        unavailable = compare_openapi(pair, spec_paths=[_SPEC])
        with pytest.raises(ValueError):
            compare_openapi(pair, spec_paths=["../api.json"])
    assert facts.complete and not facts.changes
    assert [row["status"] for row in facts.coverage] == ["inapplicable", "inapplicable"]
    assert any("Static FastAPI" in item and "runtime-only" in item for item in facts.limitations)
    assert not unavailable.complete and not unavailable.changes
    assert [row["status"] for row in unavailable.coverage] == ["unavailable", "unavailable"]
    with _capture(repo, _SPEC) as pair, pytest.raises(ValueError, match="every admitted policy path"):
        compare_openapi(pair, spec_paths=[])


@pytest.mark.parametrize("suffix", ["json", "yaml"])
def test_duplicate_operation_keys_cannot_certify_any_removal(repo, suffix):
    path = f"openapi.{suffix}"
    _spec(repo, {"/items": {"get": _operation()}}, path)
    _commit(repo, "base")
    _write(repo, path, """{
      "openapi": "3.1.0",
      "paths": {"/items": {"get": {"responses": {"200": {"description": "OK"}}}, "get": null}}
    }""")
    _commit(repo, "head")
    with _capture(repo, path) as pair:
        facts = compare_openapi(pair)
    assert not facts.complete and not facts.changes
    assert facts.coverage[1]["status"] == "unavailable"
    assert facts.coverage[1]["recovery"]


@pytest.mark.parametrize("bad_key", ["get ", "get-route", "parameters "])
def test_malformed_path_item_fields_leave_scoped_coverage(repo, bad_key):
    parameter = _query("filter", required=True)
    _spec(repo, {
        "/affected": {"get": _operation(), "post": _operation(), "parameters": [parameter]},
        "/retired": {"delete": _operation()},
    })
    _commit(repo, "base")
    item = {
        "post": _operation(requestBody=_body(required=True)), "x-metadata": {"label": "allowed"},
    }
    if bad_key.startswith("get"):
        item[bad_key] = _operation()
        item["parameters"] = [parameter]
    else:
        item["get"] = _operation()
        item[bad_key] = [parameter]
    _spec(repo, {"/affected": item})
    _commit(repo, "head")
    with _capture(repo, _SPEC) as pair:
        facts = compare_openapi(pair)
    assert not facts.complete and facts.coverage[1]["status"] == "partial"
    assert facts.coverage[1]["recovery"]
    removed, body = facts.changes
    assert removed.category == "openapi-operation" and removed.before
    assert "/retired" in removed.before.value and removed.after is None
    assert body.category == "openapi-request-body" and body.after and body.after.value == "true"


@pytest.mark.parametrize(("version", "valid"), [("3.1.foo", False), ("3.1.0tail", False), ("3.0.4", True)])
def test_only_valid_supported_versions_certify_absence(repo, version, valid):
    _spec(repo, {"/retired": {"delete": _operation()}})
    _commit(repo, "base")
    _write(repo, _SPEC, json.dumps(dict(_document({}), openapi=version)))
    _commit(repo, "head")
    with _capture(repo, _SPEC) as pair:
        facts = compare_openapi(pair)
    assert facts.complete is valid
    if valid:
        removal, = facts.changes
        assert removal.category == "openapi-operation" and removal.before and removal.after is None
    else:
        assert not facts.changes and facts.coverage[1]["status"] == "unavailable"
        assert facts.coverage[1]["recovery"]


def test_missing_inherited_path_wire_preserves_an_independent_query_update(repo):
    first, second = _path_parameter("folder"), _path_parameter("item")
    path = "/folders/{folder}/items/{item}"
    _spec(repo, {path: {"parameters": [first], "get": _operation(parameters=[second, _query("filter")])}})
    _commit(repo, "base")
    _spec(repo, {path: {"get": _operation(parameters=[second, _query("filter", required=True)])}})
    _commit(repo, "head")
    with _capture(repo, _SPEC) as pair:
        before, after = _render(pair.base), _render(pair.head)
        facts = compare_openapi(pair)
    assert not facts.complete and facts.coverage[1]["status"] == "partial"
    assert "`folder` | path |" in before and "`folder` | path |" not in after
    assert "`item` | path |" in before and "`item` | path |" in after
    assert "`filter` | query | `string` | yes |" in after
    change, = facts.changes
    assert change.category == "openapi-wire-parameter" and change.after
    assert json.loads(change.after.value)["wire_name"] == "filter"


@pytest.mark.parametrize("ref", ["#/missing", "https://example.invalid/body"])
def test_unresolved_request_body_has_no_schema_advisory(repo, monkeypatch, ref):
    _spec(repo, {"/upload": {"post": _operation(requestBody=_body(nested=True),
                                               parameters=[_query("filter")])}})
    _commit(repo, "base")
    _spec(repo, {"/upload": {"post": _operation(requestBody={"$ref": ref},
                                               parameters=[_query("filter", required=True)])}})
    _commit(repo, "head")
    _protect(monkeypatch)
    with _capture(repo, _SPEC) as pair:
        facts = compare_openapi(pair)
    assert not facts.complete and facts.coverage[1]["status"] == "partial"
    assert facts.coverage[1]["recovery"] and ref not in repr(facts)
    change, = facts.changes
    assert change.category == "openapi-wire-parameter" and not change.review_only


def test_path_item_references_qualify_malformed_intermediate_fields(repo):
    def document(candidate):
        shortcut: dict[str, object] = {
            "$ref": "#/components/pathItems/Leaf", "summary": "Path Item reference",
        }
        leaf = {"get": _operation()} if not candidate else {}
        if candidate:
            shortcut["get "] = _operation()
        return dict(_document({
            "/ambiguous": {"$ref": "#/components/pathItems/Shortcut"},
            "/supported": {"$ref": "#/components/pathItems/Supported", "x-label": "allowed"},
        }), components={"pathItems": {
            "Shortcut": shortcut,
            "Leaf": leaf,
            "Supported": {"get": _operation(parameters=[_query("filter", required=candidate)])},
        }})

    _write(repo, _SPEC, json.dumps(document(candidate=False)))
    _commit(repo, "base")
    _write(repo, _SPEC, json.dumps(document(candidate=True)))
    _commit(repo, "head")
    with _capture(repo, _SPEC) as pair:
        before, after = _render(pair.base), _render(pair.head)
        facts = compare_openapi(pair)
    assert facts.coverage[0]["status"] == "complete" and facts.coverage[1]["status"] == "partial"
    change, = facts.changes
    assert change.category == "openapi-wire-parameter" and change.after
    assert "`filter` | query | `string` | no |" in before
    assert "`filter` | query | `string` | yes |" in after
    assert json.loads(change.after.value)["required"] is True


@pytest.mark.parametrize(("parameter_key", "body_key"), [
    ("parameters ", "requestbody"),
    ("paramters", "request_body"),
])
def test_misspelled_operation_fields_preserve_only_independent_facts(repo, parameter_key, body_key):
    parameter = _query("tag", required=True)
    _spec(repo, {
        "/parameters": {"post": _operation(parameters=[parameter], requestBody=_body())},
        "/body": {"post": _operation(parameters=[_query("filter")], requestBody=_body(nested=True))},
        "/omitted": {"post": _operation(parameters=[parameter], requestBody=_body())},
    })
    _commit(repo, "base")
    _spec(repo, {
        "/parameters": {"post": _operation(requestBody=_body(required=True), **{parameter_key: [parameter]})},
        "/body": {"post": _operation(parameters=[_query("filter", required=True)],
                                    **{body_key: _body(nested=True)})},
        "/omitted": {"post": _operation(**{"x-parameters": [parameter], "x-requestBody": _body()})},
    })
    _commit(repo, "head")
    with _capture(repo, _SPEC) as pair:
        facts = compare_openapi(pair)
    assert not facts.complete and facts.coverage[1]["status"] == "partial"
    assert facts.coverage[1]["recovery"]
    assert {
        (change.category, json.loads(change.entity)[2], change.after is None, change.review_only)
        for change in facts.changes
    } == {
        ("openapi-request-body", "/parameters", False, False),
        ("openapi-wire-parameter", "/body", False, False),
        ("openapi-wire-parameter", "/omitted", True, False),
        ("openapi-request-body", "/omitted", True, False),
    }


@pytest.mark.parametrize("position", ["inline", "target", "reference"])
@pytest.mark.parametrize(("parameter_key", "body_key"), [
    ("required ", "Required"),
    ("requred", "reqiured"),
])
def test_misspelled_required_fields_qualify_known_wires_and_bodies(repo, position, parameter_key, body_key):
    def document(candidate):
        parameter = _query("tag", required=True)
        body = _body(required=True, nested=candidate)
        if candidate and position != "reference":
            parameter[parameter_key] = parameter.pop("required")
            body[body_key] = body.pop("required")
        query: dict[str, object] = parameter
        request_body: dict[str, object] = body
        if position != "inline":
            query = {"$ref": "#/components/parameters/Tag"}
            request_body = {"$ref": "#/components/requestBodies/Body"}
        if candidate and position == "reference":
            query[parameter_key] = True
            request_body[body_key] = True
        return dict(_document({
            "/upload": {"post": _operation(
                parameters=[query, _query("filter", required=candidate)], requestBody=request_body,
            )},
            "/defaults": {"post": _operation(parameters=[_query("plain", required=True)],
                                             requestBody=_body(required=True))},
        }), components={"parameters": {"Tag": parameter}, "requestBodies": {"Body": body}})

    _write(repo, _SPEC, json.dumps(document(candidate=False)))
    _commit(repo, "base")
    after = document(candidate=True)
    del after["paths"]["/defaults"]["post"]["parameters"][0]["required"]
    del after["paths"]["/defaults"]["post"]["requestBody"]["required"]
    after["paths"]["/defaults"]["post"]["parameters"][0]["x-required"] = True
    after["paths"]["/defaults"]["post"]["requestBody"]["x-Required"] = True
    _write(repo, _SPEC, json.dumps(after))
    _commit(repo, "head")
    with _capture(repo, _SPEC) as pair:
        facts = compare_openapi(pair)
    assert not facts.complete and facts.coverage[1]["status"] == "partial"
    assert facts.coverage[1]["recovery"]
    assert {
        (change.category, *json.loads(change.entity)[2:]) for change in facts.changes
    } == {
        ("openapi-request-body", "/defaults"),
        ("openapi-wire-parameter", "/defaults", "query", "plain"),
        ("openapi-wire-parameter", "/upload", "query", "filter"),
        ("openapi-request-schema", "/upload"),
    }
    assert any(change.review_only and change.after and "value" in change.after.value for change in facts.changes)


def test_misspelled_wire_identity_does_not_certify_an_inherited_removal(repo):
    param = _query("tag", required=True)
    _spec(repo, {"/upload": {"parameters": [param], "post": _operation(requestBody=_body())}})
    _commit(repo, "base")
    _spec(repo, {"/upload": {"post": _operation(
        parameters=[dict(param, **{"Name ": "another"})], requestBody=_body(required=True),
    )}})
    _commit(repo, "head")
    with _capture(repo, _SPEC) as pair:
        facts = compare_openapi(pair)
    assert not facts.complete and facts.coverage[1]["status"] == "partial"
    body, = facts.changes
    assert body.category == "openapi-request-body" and body.after and body.after.value == "true"


@pytest.mark.parametrize("field", ["Required ", "Schema", "ref-sibling"])
def test_misspelled_nested_fields_preserve_whole_body_changes(repo, field):
    schema = {"type": "object", "properties": {"a": {"type": "string"}}, "required": ["a"]}

    def body(candidate):
        media: dict[str, dict[str, object]] = {"schema": {"$ref": "#/components/schemas/Model"}}
        model = dict(schema)
        if candidate:
            if field == "Schema":
                media[field] = media.pop("schema")
            elif field == "ref-sibling":
                media["schema"]["Required "] = model.pop("required")
            else:
                model[field] = model.pop("required")
        return dict(_document({
            "/upload": {"post": _operation(requestBody={"required": candidate, "content": {
                "application/json": media,
            }})},
        }), components={"schemas": {"Model": model}})

    _write(repo, _SPEC, json.dumps(body(candidate=False)))
    _commit(repo, "base")
    _write(repo, _SPEC, json.dumps(body(candidate=True)))
    _commit(repo, "head")
    with _capture(repo, _SPEC) as pair:
        facts = compare_openapi(pair)
    assert facts.complete and any("unresolved request schemas" in item for item in facts.limitations)
    change, = facts.changes
    assert change.category == "openapi-request-body" and not change.review_only


def test_unknown_closed_fields_preserve_known_operations_and_accept_metadata(repo):
    parameter = dict(_query("tag", required=True), description="Tag", style="form", explode=True)
    body = dict(_body(required=True), description="Body")
    operation = _operation(
        parameters=[parameter], requestBody=body, operationId="sample", summary="Sample",
        deprecated=False, externalDocs={"url": "https://example.invalid/docs"},
    )
    operation["x-label"] = "sample"
    _spec(repo, {
        "/metadata": {"post": operation},
        "/uncertain": {"post": _operation(parameters=[parameter], requestBody=body)},
        "/retired": {"delete": _operation()},
    })
    _commit(repo, "base")
    _spec(repo, {
        "/metadata": {"post": dict(operation, parameters=[dict(parameter, required=False)],
                                   requestBody=dict(body, required=False))},
        "/uncertain": {"post": _operation(unknown_field=[parameter])},
    })
    _commit(repo, "head")
    with _capture(repo, _SPEC) as pair:
        facts = compare_openapi(pair)
    assert facts.coverage[0]["status"] == "complete" and facts.coverage[1]["status"] == "partial"
    assert {
        (change.category, json.loads(change.entity)[2]) for change in facts.changes
    } == {
        ("openapi-operation", "/retired"),
        ("openapi-wire-parameter", "/metadata"),
        ("openapi-request-body", "/metadata"),
    }

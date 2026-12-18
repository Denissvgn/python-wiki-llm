"""Git-bound custody of retired entry pages before a regenerated roster."""

import shutil
from dataclasses import replace

import pytest

from llm_wiki_cli import api
from llm_wiki_cli.services import bootstrap_runtime, entrypoints, sync_runtime
from llm_wiki_cli.services.change_selection import select_diff_range
from llm_wiki_cli.services.drift_lookups import LookupLimits
from llm_wiki_cli.services.drift_sections import read_recorded_ownership
from llm_wiki_cli.services.drift_snapshots import open_drift_snapshots
from llm_wiki_cli.services.extraction_service import get_call_graph, get_inventory
from tests.test_change_selection import git
from tests.test_drift_views import _program
from tests.test_exact_change_ranges import _commit, _write


@pytest.fixture
def repo(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    root.mkdir()
    monkeypatch.chdir(root)
    git(root, "init", "-q")
    return root


def _proof(repo, *, limits=LookupLimits(), wrong_basis=False):
    selected = select_diff_range(repo, "HEAD~..HEAD", source_root="project")
    with open_drift_snapshots(repo, selected, policy_sha=selected.base_sha) as pair:
        before, after = (read_recorded_ownership(side, "wiki") for side in (pair.base, pair.head))
        assert before and after
        from llm_wiki_cli.services.drift_history import prove_history

        return prove_history(pair, wiki_dir="wiki", limits=limits,
                             prior=after if wrong_basis else before, current=after)


_OLD = "workflows/launch.md"
_LINK = "[go](../workflows/launch.md#behavior)"
_BODY = "Reviewed instructions for the second owner."


@pytest.fixture(scope="module")
def workflow_pages(tmp_path_factory):
    """Build both generator versions once. Each case commits its own copies."""
    repo = tmp_path_factory.mktemp("workflow-versions")
    with pytest.MonkeyPatch.context() as environment:
        environment.chdir(repo)
        return _generate_workflows(repo)


def _generate_workflows(repo):
    git(repo, "init", "-q")
    for name in "abc":
        _write(repo, f"project/{name}.py", "def work(): return 1\n")
    for owner in ("alpha", "beta"):
        _write(repo, f"project/{owner}.py", _program())
    graph = get_call_graph(get_inventory("project", deep=True))
    name, = (key for key, row in graph.items() if row["entry_module_path"] == "beta.py")
    peer, = graph.keys() - {name}
    with pytest.MonkeyPatch.context() as legacy:
        legacy.setattr(bootstrap_runtime, "get_call_graph", lambda _: {"launch": graph[name]})
        legacy.setattr(sync_runtime, "get_call_graph", bootstrap_runtime.get_call_graph)
        api.bootstrap_wiki("project", "wiki", skip_flows=True)
        old = repo / "wiki" / _OLD
        old.write_text(old.read_text() + "\n" + _BODY + "\n")
        _write(repo, "wiki/guides/start.md", f"# Start\n\n{_LINK}\n\n`{_LINK}`\n")
        api.sync_wiki("project", "wiki")
    _commit(repo, "committed legacy allocation")
    shutil.copytree(repo / "wiki", repo / "previous")
    api.sync_wiki("project", "wiki")
    assert not old.exists()
    return repo, name, peer


def _workflow_pair(repo, workflow_pages, problem=None):
    versions, name, peer = workflow_pages
    shutil.copytree(versions / "project", repo / "project")
    shutil.copytree(versions / "previous", repo / "wiki")
    old = repo / "wiki" / _OLD
    original = old.read_text()
    if problem == "owner":
        old.write_text(original.replace("beta.launch", "alpha.launch"))
    if problem == "marker":
        old.write_text(original.replace("<!-- Auto-generated static call-chain projection.", "<!-- Custom.")
                       + "\n<!-- Auto-generated static call-chain projection. -->\n")
    if problem == "module":
        old.write_text(original.replace("../modules/beta.md", "../modules/alpha.md"))
    if problem == "title":
        old.write_text(original.replace("# launch\n", "# Another owner\n"))
    _commit(repo, "legacy allocator")
    (repo / "wiki").rename(repo.parent / "previous")
    shutil.copytree(versions / "wiki", repo / "wiki")
    new = f"workflows/{name}.md"
    dest = repo / "wiki" / new
    if problem == "lost":
        dest.write_text(dest.read_text().replace(_BODY, ""))
    if problem == "duplicate":
        other = repo / "wiki/workflows" / f"{peer}.md"
        other.write_text(other.read_text() + "\n" + _BODY + "\n")
    if problem == "entry":
        dest.write_text(dest.read_text().replace("beta.launch", "alpha.launch"))
    if problem in {"missing-link", "wrong-link", "fragment"}:
        target = {"missing-link": "", "wrong-link": _LINK.replace("launch.", peer + "."),
                  "fragment": _LINK.replace("launch.", name + ".").replace("#behavior", "#sequence")}
        _write(repo, "wiki/guides/start.md", "# Start\n\n" + target[problem] + "\n")
    if problem == "case":
        _write(repo, "wiki/guides/start.md", f"# Start\n\n[go](../{new.upper()}#behavior)\n")
    if problem == "definition":
        _write(repo, "wiki/guides/start.md", f"# Start\n\n[go]: ../{new}#behavior\n")
    if problem == "mermaid":
        _write(repo, "wiki/guides/example.md",
               '# Example\n\n```mermaid\nflowchart LR\nclick Run "../workflows/launch.md"\n```\n')
    if problem == "retained":
        _write(repo, "wiki/misc/deep/note.md", "[See][ref]\n\n[ref]: ../../workflows/%6caunch.md\n")
    _commit(repo, "new allocator")
    return new


def test_stored_legacy_page_requires_verified_blobs_and_bounded_reads(repo, workflow_pages):
    new = _workflow_pair(repo, workflow_pages)
    proof = _proof(repo)
    assert proof.moves == {_OLD: new} and not proof.limitations and not proof.bindings
    wrong = _proof(repo, wrong_basis=True)
    assert not wrong.moves and wrong.limitations
    for field in ("records", "bytes", "recheck_bytes", "memory_bytes"):
        limited = _proof(repo, limits=replace(LookupLimits(), **{field: 1}))
        assert not limited.moves and limited.limitations


@pytest.mark.parametrize("problem", [
    "owner", "title", "module", "lost", "duplicate", "entry", "missing-link", "wrong-link", "fragment",
    "retained", "mermaid", "definition", "case", "marker",
])
def test_head_allocation_cannot_prove_historical_ownership_or_safe_transfer(repo, workflow_pages, problem):
    _workflow_pair(repo, workflow_pages, problem)
    proof = _proof(repo)
    assert not proof.moves and proof.limitations
    assert any("trusted migration review for sha256:" in gap and _OLD in gap for gap in proof.limitations)


_PROCESS = "flows/process-cli.md"
_CANONICAL = "flows/process-demo.md"
_SCRIPT = '[project.scripts]\ndemo = "pkg.cli:main"\n[tool.setuptools.packages.find]\nwhere = ["src"]\n'
_MAIN = 'def main(): pass\n\nif __name__ == "__main__":\n    main()\n'
_ORIGINAL = "Reviewed canonical instructions."
_TRANSFERRED = "Reviewed first detail.\n\nReviewed second detail."


@pytest.fixture(scope="module")
def process_pages(tmp_path_factory):
    repo = tmp_path_factory.mktemp("process-versions")
    with pytest.MonkeyPatch.context() as environment:
        environment.chdir(repo)
        _generate_process_pages(repo)
    return repo


def _generate_process_pages(repo, package="pkg"):
    folder = "project/src"
    for component in package.split("."):
        folder += "/" + component
        _write(repo, folder + "/__init__.py", "")
    _write(repo, folder + "/cli.py", _MAIN)
    _write(repo, "project/pyproject.toml", _SCRIPT.replace("pkg.cli", package + ".cli"))
    with pytest.MonkeyPatch.context() as legacy:
        legacy.setattr(entrypoints, "_resolve_module_file", lambda *_: None)
        api.bootstrap_wiki("project", "wiki")
    old = repo / "wiki" / _PROCESS
    canonical = repo / "wiki" / _CANONICAL
    old.write_text(old.read_text() + "\n" + _TRANSFERRED + "\n")
    canonical.write_text(canonical.read_text().partition("## Behavior")[0]
                         + "## Behavior\n\n" + _ORIGINAL + "\n")
    (repo / "wiki").rename(repo / "previous")
    api.bootstrap_wiki("project", "wiki")


@pytest.mark.parametrize("problem", [
    None, "script", "layout", "guard", "rebind", "missing", "duplicate", "canonical", "wrong-symbol", "link",
    "lost-canonical-reference", "delegated-backend", "dynamic-backend", "excluded-package",
])
def test_script_consolidation_requires_proven_base_declaration_and_both_behavior_bodies(
    repo, process_pages, problem,
):
    source = "src/pkg/cli.py"
    shutil.copytree(process_pages / "project", repo / "project")
    shutil.copytree(process_pages / "previous", repo / "wiki")
    old = repo / "wiki" / _PROCESS
    canonical = repo / "wiki" / _CANONICAL
    if problem == "script":
        _write(repo, "project/pyproject.toml", _SCRIPT.replace("pkg.cli", "missing.cli"))
    if problem == "layout":
        _write(repo, "project/pyproject.toml", _SCRIPT.replace('"src"', '"elsewhere"'))
    if problem == "excluded-package":
        _write(repo, "project/pyproject.toml", _SCRIPT + 'exclude = ["pkg*"]\n')
    if problem in {"delegated-backend", "dynamic-backend"}:
        _write(repo, "project/pyproject.toml", _SCRIPT +
               '[build-system]\nrequires=["setuptools"]\nbuild-backend="wrapper"\nbackend-path=["."]\n')
        wrapper = "from setuptools import build_meta as backend\nbuild_wheel = backend.build_wheel\n"
        if problem == "dynamic-backend":
            wrapper += "from pathlib import Path\nPath('executed').touch()\nbuild_wheel = None\n"
        _write(repo, "project/wrapper.py", wrapper)
    if problem == "guard":
        _write(repo, "project/" + source, _MAIN.replace("    main()", "    pass"))
    if problem == "rebind":
        _write(repo, "project/" + source, _MAIN.replace("if __name__", "main = print\nif __name__"))
    if problem == "link":
        old.write_text(old.read_text().replace("../modules/cli.md", "../modules/other.md"))
    if problem == "wrong-symbol":
        canonical.write_text(canonical.read_text().replace("`main`", "`other`"))
    if problem == "lost-canonical-reference":
        _write(repo, "wiki/guides/package.md", "# Package\n\n[Use demo](../flows/process-demo.md)\n")
    _commit(repo, "separate script records")
    _write(repo, "project/" + source, _MAIN)
    _write(repo, "project/pyproject.toml", _SCRIPT)
    (repo / "wiki").rename(repo.parent / "previous")
    shutil.copytree(process_pages / "wiki", repo / "wiki")
    body = _ORIGINAL + "\n\n" + _TRANSFERRED
    if problem == "missing":
        body = body.split("\n\n")[0] + "\n\nReviewed second detail."
    if problem == "canonical":
        body = _TRANSFERRED
    if problem == "duplicate":
        _write(repo, "wiki/guides/copy.md", "# Copy\n\nReviewed second detail.\n")
    canonical.write_text(canonical.read_text().partition("## Behavior")[0] + "## Behavior\n\n" + body + "\n")
    _commit(repo, "consolidated")
    proof = _proof(repo)
    assert not (repo / "executed").exists()
    if problem in {None, "delegated-backend"}:
        assert not proof.limitations and proof.moves == {_PROCESS: _CANONICAL}
        assert proof.bindings == {_CANONICAL: (source, "main", "process")}
    else:
        assert not proof.moves and not proof.bindings and proof.limitations


def test_unverified_historical_transfer_blocks_content_verification(repo, workflow_pages):
    from llm_wiki_cli.services.drift_content import verify_generated_content

    _workflow_pair(repo, workflow_pages, "lost")
    selected = select_diff_range(repo, "HEAD~..HEAD", source_root="project")
    with open_drift_snapshots(repo, selected, policy_sha=selected.base_sha) as pair:
        result = verify_generated_content(pair, wiki_dir="wiki")
    assert not result.complete and not result.mapping.history.moves
    assert any(_OLD in gap for rule in result.rules for gap in rule.limitations)


@pytest.fixture(scope="module")
def nested_process_pages(tmp_path_factory):
    repo = tmp_path_factory.mktemp("nested-versions")
    with pytest.MonkeyPatch.context() as environment:
        environment.chdir(repo)
        _generate_process_pages(repo, package="pkg.sub")
    return repo


@pytest.mark.parametrize("endpoint,mapping,expected", [
    ("base", '"" = "src"', True),
    ("head", '"pkg.sub" = "src/pkg/sub"', True),
    ("base", '"" = "alternate"', False),
    ("base", 'pkg = "alternate/pkg"', False),
    ("base", '"pkg.sub" = "alternate/pkg/sub"', False),
    ("head", '"pkg.sub" = "alternate/pkg/sub"', False),
])
def test_packaging_must_bind_the_same_process_on_both_sides(
    repo, nested_process_pages, endpoint, mapping, expected,
):
    shutil.copytree(nested_process_pages / "project", repo / "project")
    for folder in ("pkg", "pkg/sub"):
        _write(repo, f"project/alternate/{folder}/__init__.py", "")
    _write(repo, "project/alternate/pkg/sub/cli.py", "def main(): print(123)\n")
    for side, version in (("base", "previous"), ("head", "wiki")):
        script = _SCRIPT.replace("pkg.cli", "pkg.sub.cli")
        if side == endpoint:
            script += f"\n[tool.setuptools.package-dir]\n{mapping}\n"
        _write(repo, "project/pyproject.toml", script)
        shutil.copytree(nested_process_pages / version, repo / "wiki")
        if side == "head":
            page = repo / "wiki" / _CANONICAL
            page.write_text(page.read_text().partition("## Behavior")[0]
                            + f"## Behavior\n\n{_ORIGINAL}\n\n{_TRANSFERRED}\n")
        _commit(repo, side)
        if side == "base":
            (repo / "wiki").rename(repo.parent / "previous")
    proof = _proof(repo)
    if expected:
        assert proof.moves == {_PROCESS: _CANONICAL} and not proof.limitations
    else:
        assert not proof.moves and not proof.bindings and proof.limitations


@pytest.mark.parametrize("problem", [
    "renamed", "ambiguous-rename", "renamed-lost", "deleted", "label", "exchange", "same-label",
    "same-block", "table", "definition", "uses", "diagram", "definition-preserved", "stale",
])
def test_bind_rendered_reference_to_its_document_and_use(repo, workflow_pages, problem):
    versions, name, _ = workflow_pages
    new = f"workflows/{name}.md"
    guide = "wiki/guides/start.md"
    shutil.copytree(versions / "project", repo / "project")
    shutil.copytree(versions / "previous", repo / "wiki")
    external = "https://example.test/other"
    links = "[release]({})\n\n[other]({})"
    if problem == "same-label":
        links = "[go]({})\n\n[go]({})"
    if problem == "same-block":
        links = "[go]({}) or [go]({})"
    if problem == "table":
        links = "| Release | Test |\n|--|--|\n| [go]({}) | [go]({}) |"
    if problem in {"definition", "uses", "definition-preserved"}:
        links = "[go][first]\n\n[go][second]\n\n[first]: {}\n[second]: {}"
    if problem == "diagram":
        links = '```mermaid\nflowchart LR\nclick Run "{}"\nclick Other "{}"\n```'
    intro = "# Guide\n\n" + "Preserve these release instructions.\n\n" * 20
    _write(repo, guide, intro + links.format("../" + _OLD, external) + "\n")
    _commit(repo, "committed procedure")
    (repo / "wiki").rename(repo.parent / "previous")
    shutil.copytree(versions / "wiki", repo / "wiki")
    after = links.format("../" + new, external)
    if problem in {"same-label", "same-block", "definition", "exchange", "diagram", "table"}:
        after = links.format(external, "../" + new)
    if problem == "uses":
        after = after.replace("[go][first]\n\n[go][second]", "[go][second]\n\n[go][first]")
    if problem == "label":
        after = after.replace("[release]", "[unrelated]")
    if problem == "renamed-lost":
        after = after.replace(f"[release](../{new})", "release")
    if problem == "stale":
        after += f"\n\n[old](../{_OLD})"
    (repo / guide).unlink()
    if problem != "deleted":
        target = "wiki/guides/operator.md" if "rename" in problem else guide
        _write(repo, target, intro + after + "\n")
        if problem == "ambiguous-rename":
            _write(repo, "wiki/guides/another.md", intro + after + "\n")
    _commit(repo, "transferred workflow")
    proof = _proof(repo)
    if problem in {"renamed", "definition-preserved"}:
        assert proof.moves == {_OLD: new} and not proof.limitations
    else:
        assert not proof.moves and proof.limitations


@pytest.mark.parametrize("endpoint,missing,namespaces,expected", [
    ("base", "pkg", "false", False),
    ("head", "pkg", "false", False),
    ("base", "pkg/sub", "false", False),
    ("head", "pkg/sub", "false", False),
    ("base", "pkg", "true", True),
    ("head", "pkg/sub", "true", True),
    ("base", "pkg", None, True),
    ("base", None, "false", True),
    ("head", None, '"false"', False),
    ("base", "shadow", "true", False),
])
def test_package_discovery_checks_every_parent_in_each_git_tree(
    repo, nested_process_pages, endpoint, missing, namespaces, expected,
):
    for side, version in (("base", "previous"), ("head", "wiki")):
        shutil.copytree(nested_process_pages / "project", repo / "project")
        shutil.copytree(nested_process_pages / version, repo / "wiki")
        if side == endpoint:
            if missing == "shadow":
                (repo / "project/src/pkg/sub/__init__.py").unlink()
                _write(repo, "project/src/pkg/sub.py", "raise RuntimeError('shadow')\n")
            elif missing:
                (repo / f"project/src/{missing}/__init__.py").unlink()
            if namespaces:
                script = _SCRIPT.replace("pkg.cli", "pkg.sub.cli") + f"namespaces = {namespaces}\n"
                _write(repo, "project/pyproject.toml", script)
        if side == "head":
            page = repo / "wiki" / _CANONICAL
            page.write_text(page.read_text().partition("## Behavior")[0]
                            + f"## Behavior\n\n{_ORIGINAL}\n\n{_TRANSFERRED}\n")
        _commit(repo, side)
        if side == "base":
            for folder in ("project", "wiki"):
                (repo / folder).rename(repo.parent / ("previous-" + folder))
    proof = _proof(repo)
    if expected:
        assert proof.moves == {_PROCESS: _CANONICAL} and not proof.limitations
    else:
        assert not proof.moves and not proof.bindings and proof.limitations


_ALIASED_METHOD = """class Config:
    def configure(self):
        __path__[:] = [__path__[0] + "/alternatives"]
    update = configure
Config().update()
"""
_LOCAL_BUILTIN = """class Config:
    def __init__(self):
        def list():
            __path__[:] = [__path__[0] + "/alternatives"]
        list()
Config()
"""


@pytest.mark.parametrize("endpoint,package,initializer,expected", [
    *[(side, "pkg/sub", code, False) for side in ("base", "head")
      for code in (_ALIASED_METHOD, _LOCAL_BUILTIN)],
    ("base", "pkg/sub", _ALIASED_METHOD.replace("update =", "update = other ="), False),
    ("base", "pkg", 'class Config:\n    def update(self): self._names = list()\nConfig().update()\n', True),
    ("head", "pkg", 'class Config:\n    def configure(self): pass\n'
                    '    def __init__(self, callback=configure): pass\nConfig()\n', False),
    ("head", "pkg", 'class Config:\n    def __init__(self, list=str): list()\nConfig()\n', False),
    ("base", "pkg", 'def setup(list=str): list()\nsetup()\n', False),
    ("head", "pkg", 'class Config:\n    def list(): return []\n    names = list()\n', False),
    ("base", "pkg", '"""Package documentation about __path__."""\n__all__ = ["sub"]\n', True),
    ("head", "pkg/sub", '__version__ = "1"\n', True),
    ("base", "pkg", 'names = sorted(["sub", "cli"], key=None)\n', True),
    ("base", "pkg", 'names = sorted(["sub", "cli"], key=str)\n', False),
    ("head", "pkg/sub", 'class Names:\n'
                        '    def _key(self, name): return name.lower()\n'
                        '    def __init__(self): sorted(["sub", "cli"], key=self._key)\n'
                        'Names()\n', False),
    ("base", "pkg", 'class Names:\n'
                    '    if True:\n'
                    '        @property\n'
                    '        def _order(self): return "cli".lower()\n'
                    '    def __init__(self): order = self._order\n'
                    'Names()\n', False),
    ("head", "pkg", 'class Names:\n'
                    '    def __init__(self): sorted(["sub", "cli"], **{"key": str})\n'
                    'Names()\n', False),
    ("base", "pkg", '__path__ = [__path__[0] + "/alternatives"]\n', False),
    ("head", "pkg/sub", '__path__.insert(0, __path__[0] + "/alternatives")\n', False),
    ("base", "pkg/sub", 'search = __path__\nsearch[:] = ["elsewhere"]\n', False),
    ("head", "pkg", 'globals()["__" + "path__"] = ["elsewhere"]\n', False),
    ("base", "pkg", 'from pkgutil import extend_path\n__path__ = extend_path(__path__, __name__)\n', False),
    ("head", "pkg/sub", 'import sys\nfrom .alternatives import cli\nsys.modules[__name__ + ".cli"] = cli\n', False),
    ("base", "pkg", 'def redirect():\n    __path__.clear()\nredirect()\n', False),
    ("head", "pkg", 'def install(x=__path__.clear()): pass\n', False),
    ("base", "pkg/sub", 'def redirect(): __path__.clear()\nlist = redirect\nlist()\n', False),
    ("head", "pkg", 'from importlib import import_module\nimport_module("patch")\n', False),
    ("base", "pkg", 'from registry import hooks\nhooks.record({"cli": "cli"})\n', True),
    ("head", "pkg/sub", 'from registry import hooks\nhooks.record({"cli": "cli"})\n', False),
])
def test_initializer_must_preserve_package_search_on_both_endpoints(
    repo, nested_process_pages, endpoint, package, initializer, expected,
):
    shutil.copytree(nested_process_pages / "project", repo / "project")
    _write(repo, "project/src/pkg/sub/alternatives/__init__.py", "")
    _write(repo, "project/src/pkg/sub/alternatives/cli.py", "def main(): return 42\n")
    _write(repo, "project/src/registry/__init__.py", "")
    for side, version in (("base", "previous"), ("head", "wiki")):
        _write(repo, f"project/src/{package}/__init__.py", initializer if side == endpoint else "")
        if initializer.startswith("from registry"):
            provider = "names = {}\ndef record(entries):\n    names.update(entries)\n"
            if not expected and side == endpoint:
                provider += '    import sys\n    sys.modules["pkg.sub"].__path__.clear()\n'
            _write(repo, "project/src/registry/hooks.py", provider)
        shutil.copytree(nested_process_pages / version, repo / "wiki")
        if side == "head":
            page = repo / "wiki" / _CANONICAL
            page.write_text(page.read_text().partition("## Behavior")[0]
                            + f"## Behavior\n\n{_ORIGINAL}\n\n{_TRANSFERRED}\n")
        _commit(repo, side)
        if side == "base":
            (repo / "wiki").rename(repo.parent / "previous")
    proof = _proof(repo)
    if expected:
        assert proof.moves == {_PROCESS: _CANONICAL} and not proof.limitations
    else:
        assert not proof.moves and not proof.bindings
        assert any("trusted migration review for sha256:" in gap for gap in proof.limitations)


_INLINE = 'Follow <A title="release" HREF = \'{}\'><em>release</em></A> now.'
_BLOCK = '<div>\n<a\n href={}>release</a> or <a href="https://example.test/">test</a>\n</div>'
_EXAMPLES = '\\<a href="{0}">sample</a>\n\n`<a href="{0}">code</a>`\n\n' \
            '    <a href="{0}">indented</a>\n\n```html\n<a href="{0}">fenced</a>\n```\n\n' \
            '<!-- <a href="{0}">comment</a> -->'


@pytest.mark.parametrize("form", [_INLINE, _BLOCK])
@pytest.mark.parametrize("change", ["repair", "remove", "label", "fragment", "stale"])
def test_historical_html_reference_custody(repo, workflow_pages, form, change):
    versions, name, _ = workflow_pages
    new = f"workflows/{name}.md"
    shutil.copytree(versions / "project", repo / "project")
    for version, target in (("previous", _OLD), ("wiki", new)):
        shutil.copytree(versions / version, repo / "wiki")
        anchor = form.format("../" + target + "?lang=en&amp;n=1#behavior")
        if version == "wiki":
            if change == "remove":
                anchor = "release"
            elif change == "label":
                anchor = anchor.replace(">release<", ">test<")
            elif change == "fragment":
                anchor = anchor.replace("#behavior", "#sequence")
            elif change == "stale":
                anchor = anchor.replace(new, "workflows/l&#97;unch.md")
        _write(repo, "wiki/guides/start.md", "# Guide\n\n" + anchor + "\n")
        _commit(repo, version)
        if version == "previous":
            (repo / "wiki").rename(repo.parent / "previous")
    proof = _proof(repo)
    if change == "repair":
        assert proof.moves == {_OLD: new} and not proof.limitations
    else:
        assert not proof.moves and proof.limitations


@pytest.mark.parametrize("form", [_INLINE, _BLOCK, _EXAMPLES])
def test_sync_never_strands_an_authored_anchor_or_edits_code(repo, workflow_pages, form):
    versions, name, _ = workflow_pages
    shutil.copytree(versions / "project", repo / "project")
    shutil.copytree(versions / "previous", repo / "wiki")
    guide = repo / "wiki/guides/start.md"
    original = "# Guide\n\n" + form.format("../workflows/l&#97;unch.md#behavior") + "\n"
    guide.write_text(original)
    _commit(repo, "operator guide")
    api.sync_wiki("project", "wiki")
    assert not (repo / "wiki" / _OLD).exists()
    expected = original if form == _EXAMPLES else original.replace("l&#97;unch.md", name + ".md")
    assert guide.read_text() == expected


def test_ambiguous_html_offsets_stop_sync_before_retirement(repo, workflow_pages):
    versions, _, _ = workflow_pages
    shutil.copytree(versions / "project", repo / "project")
    shutil.copytree(versions / "previous", repo / "wiki")
    guide = repo / "wiki/guides/start.md"
    anchor = _INLINE.format("../" + _OLD + "#behavior")
    original = f"# Guide\n\n{anchor}\n\n`{anchor}`\n"
    guide.write_text(original)
    _commit(repo, "ambiguous rendered and example tag")
    with pytest.raises(api.WorkspaceStateError, match="unresolved workflow reference"):
        api.sync_wiki("project", "wiki")
    assert (repo / "wiki" / _OLD).is_file()
    assert guide.read_text() == original


@pytest.mark.parametrize("form", [
    '## <a href="{}">release</a>',
    '<div>\n<a href="{}">\n\nrelease\n\n</a>\n</div>',
    'Read <a href="{}">\n\nrelease\n\n</a>',
])
def test_link_heading_repair_and_unbounded_html_label(repo, workflow_pages, form):
    versions, name, _ = workflow_pages
    new = f"workflows/{name}.md"
    shutil.copytree(versions / "project", repo / "project")
    for version, target in (("previous", _OLD), ("wiki", new)):
        shutil.copytree(versions / version, repo / "wiki")
        body = form.format("../" + target)
        if version == "wiki" and not form.startswith("##"):
            body = body.replace("release", "unrelated")
        _write(repo, "wiki/guides/start.md", "# Guide\n\n" + body + "\n")
        _commit(repo, version)
        if version == "previous":
            (repo / "wiki").rename(repo.parent / "previous")
    proof = _proof(repo)
    if form.startswith("##"):
        assert proof.moves == {_OLD: new} and not proof.limitations
    else:
        assert not proof.moves and proof.limitations


def test_sync_and_history_rewrite_only_rendered_workflow_destinations(repo, workflow_pages):
    versions, name, _ = workflow_pages
    new = f"workflows/{name}.md"
    shutil.copytree(versions / "project", repo / "project")
    shutil.copytree(versions / "previous", repo / "wiki")
    example = f"[guide](../{_OLD})"
    literal = f"\n<pre>Example {example}</pre>\n"
    old = repo / "wiki" / _OLD
    expected_behavior = old.read_text().partition("## Behavior")[2] + literal
    old.write_text(old.read_text() + literal)
    guide = repo / "wiki/guides/start.md"
    template = (
        "# Guide\n\n"
        f'<a href="../{{page}}#behavior" title="Literal {example}">Release</a>\n\n'
        f'<div>\n<a href="../{{page}}">{example}</a>\n</div>\n\n'
        f'Next <!-- {example} --> read [release](../{{page}} "Literal {example}") or `{example}`.\n\n'
        f'\\{example}\n\n    {example}\n\n```markdown\n{example}\n```\n\n'
        f'<pre>\n```mermaid\nclick Run "../{_OLD}"\n```\n</pre>\n\n'
        '```mermaid\nflowchart LR\nclick Run "../{page}#behavior"\n```\n'
    )
    guide.write_text(template.format(page=_OLD))
    _commit(repo, "literal text beside live links")
    api.sync_wiki("project", "wiki")
    assert guide.read_text() == template.format(page=new)
    assert (repo / "wiki" / new).read_text().partition("## Behavior")[2] == expected_behavior
    _commit(repo, "rendered destination repair")
    proof = _proof(repo)
    assert proof.moves == {_OLD: new} and not proof.limitations


@pytest.mark.parametrize("preserved", [True, False])
def test_literal_behavior_custody_is_independent_of_the_writer(repo, workflow_pages, preserved):
    versions, name, _ = workflow_pages
    new = f"workflows/{name}.md"
    shutil.copytree(versions / "project", repo / "project")
    for version, path in (("previous", _OLD), ("wiki", new)):
        shutil.copytree(versions / version, repo / "wiki")
        page = repo / "wiki" / path
        literal = _OLD if preserved else path
        page.write_text(page.read_text() + f"\n<pre>Example [guide](../{literal})</pre>\n")
        _commit(repo, version)
        if version == "previous":
            (repo / "wiki").rename(repo.parent / "previous")
    proof = _proof(repo)
    if preserved:
        assert proof.moves == {_OLD: new} and not proof.limitations
    else:
        assert not proof.moves and proof.limitations


@pytest.mark.parametrize("change", ["repair", "relabel", "title", "fragment", "swap"])
def test_markdown_heading_link_keeps_its_label_and_occurrence(repo, workflow_pages, change):
    versions, name, _ = workflow_pages
    new = f"workflows/{name}.md"
    shutil.copytree(versions / "project", repo / "project")
    shutil.copytree(versions / "previous", repo / "wiki")
    guide = repo / "wiki/guides/start.md"
    section = '## [Release procedure]({0}#behavior "Instructions")\n\nRead [details]({0}).\n'
    external = "https://example.test/other"
    guide.write_text("# Guide\n\n" + section.format("../" + _OLD) + "\n" + section.format(external))
    _commit(repo, "two identically labeled headings")
    api.sync_wiki("project", "wiki")
    repaired = section.format("../" + new)
    expected = "# Guide\n\n" + repaired + "\n" + section.format(external)
    assert guide.read_text() == expected
    if change == "swap":
        guide.write_text("# Guide\n\n" + section.format(external) + "\n" + repaired)
    elif change != "repair":
        before, after = {"relabel": ("Release procedure", "Other"), "title": ("Instructions", "Tutorial"),
                         "fragment": ("#behavior", "#sequence")}[change]
        guide.write_text(expected.replace(before, after, 1))
    _commit(repo, "migrated references")
    proof = _proof(repo)
    if change == "repair":
        assert proof.moves == {_OLD: new} and not proof.limitations
    else:
        assert not proof.moves and proof.limitations

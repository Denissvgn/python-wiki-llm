"""Smoke-test the knowledge schema from built wheel and sdist installations."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import tarfile
import zipfile
from email.message import Message
from email.parser import BytesParser
from pathlib import Path

_PROBE = r"""
from pathlib import Path
from importlib.resources import files
import json
import re
import shlex
import subprocess
import sys

import llm_wiki_cli
from importlib.metadata import distribution
from llm_wiki_cli import api
from llm_wiki_engine.contracts import KNOWLEDGE_SCHEMA_VERSION, NORMALIZATION_DIAGNOSTIC_SCHEMA_VERSION
from llm_wiki_engine.knowledge_model import load_knowledge_schema

target = Path(sys.argv[1]).resolve()
Path(llm_wiki_cli.__file__).resolve().relative_to(target)
import llm_wiki_engine
Path(llm_wiki_engine.__file__).resolve().relative_to(target)
import llm_wiki_engine.validation as _alias, llm_wiki_engine.validation as _engine
assert _alias is _engine
schema = load_knowledge_schema()
assert KNOWLEDGE_SCHEMA_VERSION == "llm-wiki-knowledge/v1"
assert schema["properties"]["schema_version"]["const"] == KNOWLEDGE_SCHEMA_VERSION
diagnostic = json.loads(files("llm_wiki_cli").joinpath("schemas/llm-wiki-normalization-diagnostic-v1.schema.json").read_text(encoding="utf-8"))
assert diagnostic["properties"]["schema_version"]["const"] == NORMALIZATION_DIAGNOSTIC_SCHEMA_VERSION

# Exercise both installed distributions through a real compact packet.
from llm_wiki_cli.services.analysis_capture import analysis_input_status
from llm_wiki_engine.context_budget_format import validate_budgeted_context_response
from llm_wiki_engine.contracts import CONTEXT_COMPACT_PROTOCOL_VERSION, QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION
from llm_wiki_engine.source_metadata import verify_source_metadata_details

inputs = analysis_input_status()
assert inputs["status"] == "ready", inputs
source = Path.cwd() / (target.name + "-context")
source.mkdir()
(source / "example.py").write_text("class Example:\n    pass\n", encoding="utf-8")
result = api.build_budgeted_context(
    str(source), str(source / "wiki"),
    request={
        "protocol": CONTEXT_COMPACT_PROTOCOL_VERSION, "format": "packet",
        "budget_tokens": 8000, "budget_mode": "estimated", "source_metadata": "compact",
        "changes": {"mode": "paths", "paths": ["example.py"]},
    },
)
assert result.ok, result.error
envelope = json.loads(result.rendered)
validate_budgeted_context_response(envelope)
assert envelope["packet"]["schema_version"] == QUALIFIED_CONTEXT_PACKET_COMPACT_SCHEMA_VERSION
assert envelope["packet"]["response"]["source_metadata"]["omitted_count"] == 0
packet_file = source.with_suffix(".packet")
detail_file = source.with_suffix(".details")
packet_file.write_bytes(result.rendered.encode("utf-8"))
api.export_context_metadata(
    str(packet_file), str(detail_file), src_dir=str(source), wiki_dir=str(source / "wiki")
)
verify_source_metadata_details(envelope["packet"], detail_file.read_bytes())

behavior_schema = json.loads(files("llm_wiki_cli").joinpath("schemas/llm-wiki-behavior-facts-v1.schema.json").read_text(encoding="utf-8"))
behavior = api.get_behavior_facts()
assert behavior_schema["properties"]["schema_version"]["const"] == behavior["schema_version"]
api.validate_behavior_facts(behavior)
dist = distribution("agent-wiki-cli")
assert Path(dist.locate_file("llm_wiki_cli/__init__.py")).resolve() == Path(llm_wiki_cli.__file__).resolve()
assert behavior["facts"]["package"] == {
    "name": dist.metadata["Name"], "version": dist.version, "requires_python": dist.metadata["Requires-Python"],
}
installed_skill_ids = {path.parent.name for path in dist.files or ()
                       if len(path.parts) == 4 and path.parts[:2] == ("llm_wiki_cli", "skills")
                       and path.name == "SKILL.md"}
assert installed_skill_ids and {skill["id"] for skill in behavior["facts"]["skills"]} == installed_skill_ids

# Exercise the installed sample using only its exported, self-contained README.
from llm_wiki_cli.services.plugin_samples import export_sample

project = Path.cwd() / (target.name + "-plugin-demo")
project.mkdir()
plugin = project / "vendor/documentation-hooks"
export_sample("documentation-hooks", plugin, root=project)
assert {path.name for path in plugin.iterdir()} == {
    "README.md", "detectors.py", "styles.py", "llm-wiki-plugin.json"
}
readme = (plugin / "README.md").read_text(encoding="utf-8")
(project / "tasks.py").write_text(re.findall(r"```python\n(.*?)```", readme, re.S)[0], encoding="utf-8")
(project / ".gitignore").write_text(re.findall(r"```gitignore\n(.*?)```", readme, re.S)[0], encoding="utf-8")
blocks = re.findall(r"```sh\n(.*?)```", readme, re.S)
assert len(blocks) == 2
for stage, block in enumerate(blocks):
    if stage == 1:
        tasks = project / "tasks.py"
        tasks.write_text(tasks.read_text(encoding="utf-8").replace("handle_task", "task_handler"), encoding="utf-8")
    for line in block.splitlines():
        command = shlex.split(line)
        assert command[0] == "llm-wiki"
        # The README explicitly skips export when these files already exist.
        if command[1:4] == ["plugins", "samples", "export"]:
            continue
        result = subprocess.run(
            [sys.executable, "-m", "llm_wiki_cli.cli", *command[1:]],
            cwd=project, capture_output=True, text=True, encoding="utf-8", timeout=90,
        )
        assert result.returncode == 0, (command, result.stdout, result.stderr)
    markdown = (project / "wiki/flows/task-task-handler.md").read_text(encoding="utf-8")
    symbol = "handle_task" if stage == 0 else "task_handler"
    assert f's1["1. {symbol}"]' in markdown
    assert "classDef entry fill:#2E7D32,stroke:#2E7D32" in markdown
    assert "class s1 entry" in markdown
"""

_FORBIDDEN_PARTS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "private",
    "reports",
    "secrets",
}
_REQUIRED_HELPERS = {
    "llm_wiki_cli/py.typed",
    "llm_wiki_cli/schemas/llm-wiki-behavior-facts-v1.schema.json",
    "llm_wiki_cli/schemas/llm-wiki-normalization-diagnostic-v1.schema.json",
    "llm_wiki_cli/schemas/llm-wiki-engine-event-v1.schema.json",
    "llm_wiki_cli/schemas/llm-wiki-engine-capabilities-v1.schema.json",
    "llm_wiki_cli/schemas/llm-wiki-conformance-cases-v1.schema.json",
    "llm_wiki_cli/schemas/llm-wiki-qualified-context-packet-v1.schema.json",
    "llm_wiki_cli/schemas/llm-wiki-qualified-context-packet-v2.schema.json",
    "llm_wiki_cli/schemas/llm-wiki-qualified-context-packet-v3.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-qualified-context-packet-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-qualified-context-packet-v2.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-qualified-context-packet-v3.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-engine-event-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-engine-capabilities-v1.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-context-response-v1.schema.json",
    "llm_wiki_cli/schemas/llm-wiki-context-response-v2.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-context-response-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-context-response-v2.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-documentation-query-v1.schema.json",
    "llm_wiki_cli/schemas/llm-wiki-search-result-v1.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-documentation-query-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-search-result-v1.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-surface-index-v1.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-surface-index-v1.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-extract-v1.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-extract-v1.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-drift-v1.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-drift-v1.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-maintenance-status-v1.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-maintenance-status-v1.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-maintenance-queue-v1.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-maintenance-queue-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-maintenance-adoption-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-maintenance-basis-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-maintenance-binding-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-maintenance-event-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-maintenance-record-binding-v1.cases.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-maintenance-state-v1.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-context-response-v3.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-context-response-v3.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-context-response-v4.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-context-response-v4.cases.json",
    "llm_wiki_cli/schemas/llm-wiki-context-metadata-details-v1.schema.json",
    "llm_wiki_cli/schemas/conformance/llm-wiki-context-metadata-details-v1.cases.json",
    "llm_wiki_cli/extractors/go_scripts/go.mod",
    "llm_wiki_cli/extractors/go_scripts/main.go",
    "llm_wiki_cli/extractors/haskell_scripts/Main.hs",
    "llm_wiki_cli/extractors/rust_scripts/Cargo.lock",
    "llm_wiki_cli/extractors/rust_scripts/Cargo.toml",
    "llm_wiki_cli/extractors/rust_scripts/src/main.rs",
    "llm_wiki_cli/extractors/ts_scripts/extract.js",
    "llm_wiki_cli/extractors/ts_scripts/package-lock.json",
    "llm_wiki_cli/extractors/ts_scripts/package.json",
}
_SAMPLE_ROOT = "examples/plugins/documentation-hooks"
_SAMPLE_FILES = ("README.md", "detectors.py", "styles.py", "llm-wiki-plugin.json")


def _validate_member_names(names: set[str]) -> None:
    for name in names:
        path = Path(name)
        if path.is_absolute() or ".." in path.parts:
            raise RuntimeError(f"artifact contains an unsafe member: {name}")
        if _FORBIDDEN_PARTS.intersection(path.parts):
            raise RuntimeError(f"artifact contains a private/generated member: {name}")
        if path.suffix == ".pyc" or path.name in {".coverage", ".DS_Store", ".env"}:
            raise RuntimeError(f"artifact contains a cache/secret member: {name}")
        if "examples" in path.parts:
            parts = path.parts[path.parts.index("examples") + 1 :]
            if parts and parts[0] != "plugins":
                raise RuntimeError(
                    f"artifact contains a repository-only tutorial: {name}"
                )


_ENGINE = "llm_wiki_engine"
_ENGINE_DISTRIBUTION = "llm-wiki-engine"


def _wheel_metadata(archive: zipfile.ZipFile) -> Message:
    paths = {
        name
        for name in archive.namelist()
        if len(Path(name).parts) == 2 and name.endswith(".dist-info/METADATA")
    }
    if len(paths) != 1:
        raise RuntimeError("wheel must contain exactly one package metadata file")
    return BytesParser().parsebytes(archive.read(paths.pop()))


def _verify_engine_contents(wheel: Path, sdist: Path, cli_wheel: Path) -> None:
    """The engine ships alone, and the CLI pins exactly this engine version."""
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
        metadata = _wheel_metadata(archive)
    _validate_member_names(names)
    if metadata["Name"] != _ENGINE_DISTRIBUTION or metadata.get_all("Requires-Dist"):
        raise RuntimeError("engine wheel must be the dependency-free llm-wiki-engine")
    version = metadata["Version"]
    roots = {Path(name).parts[0] for name in names}
    if roots != {_ENGINE, f"{_ENGINE}-{version}.dist-info"}:
        raise RuntimeError(f"engine wheel has unexpected top-level entries: {sorted(roots)}")
    if not {f"{_ENGINE}/__init__.py", f"{_ENGINE}/py.typed"} <= names:
        raise RuntimeError("engine wheel is missing its package marker files")
    with tarfile.open(sdist, "r:gz") as archive:
        sdist_names = {member.name for member in archive.getmembers()}
    _validate_member_names(sdist_names)
    if {Path(name).parts[0] for name in sdist_names} != {f"{_ENGINE}-{version}"}:
        raise RuntimeError("engine sdist has an unexpected root")
    if any("llm_wiki_cli" in Path(name).parts for name in sdist_names):
        raise RuntimeError("engine sdist must not contain the CLI package")
    packaged = {
        Path(*Path(name).parts[1:]).as_posix()
        for name in sdist_names
        if len(Path(name).parts) > 2 and Path(name).parts[1] == _ENGINE
    }
    if packaged != {name for name in names if name.startswith(_ENGINE + "/")}:
        raise RuntimeError("engine wheel and sdist package different modules")
    with zipfile.ZipFile(cli_wheel) as archive:
        cli_names = set(archive.namelist())
        requirements = _wheel_metadata(archive).get_all("Requires-Dist") or []
    if any(Path(name).parts[0] == _ENGINE for name in cli_names):
        raise RuntimeError("CLI wheel must not bundle the engine package")
    pins = [value for value in requirements if value.split("=")[0].strip() == _ENGINE_DISTRIBUTION]
    if pins != [f"{_ENGINE_DISTRIBUTION}=={version}"]:
        raise RuntimeError(f"CLI must pin {_ENGINE_DISTRIBUTION}=={version}, found {pins}")


def _verify_contents(wheel: Path, sdist: Path) -> None:
    with zipfile.ZipFile(wheel) as archive:
        wheel_names = set(archive.namelist())
        metadata_paths = {
            name
            for name in wheel_names
            if len(Path(name).parts) == 2 and name.endswith(".dist-info/METADATA")
        }
        if len(metadata_paths) != 1:
            raise RuntimeError("wheel must contain exactly one package metadata file")
        metadata = BytesParser().parsebytes(archive.read(metadata_paths.pop()))
        versions = metadata.get_all("Version", [])
        if len(versions) != 1 or not versions[0].strip():
            raise RuntimeError("wheel metadata must contain exactly one version")
        version = versions[0].strip()
        wheel_sample = {}
        for filename in _SAMPLE_FILES:
            name = f"llm_wiki_cli/{_SAMPLE_ROOT}/{filename}"
            if name not in wheel_names:
                raise RuntimeError(f"wheel is missing a bundled sample file: {name}")
            wheel_sample[filename] = archive.read(name)
    _validate_member_names(wheel_names)
    missing_helpers = _REQUIRED_HELPERS - wheel_names
    if missing_helpers:
        raise RuntimeError(f"wheel is missing helper sources/locks: {missing_helpers}")
    wheel_docs = {
        name
        for name in wheel_names
        if name.endswith("/share/doc/agent-wiki-cli/standalone-documentation.md")
    }
    if len(wheel_docs) != 1:
        raise RuntimeError("wheel must contain one canonical standalone document")

    with tarfile.open(sdist, "r:gz") as archive:
        raw_sdist_names = {member.name for member in archive.getmembers()}
    _validate_member_names(raw_sdist_names)
    roots = {Path(name).parts[0] for name in raw_sdist_names if Path(name).parts}
    if roots != {f"agent_wiki_cli-{version}"}:
        raise RuntimeError(f"sdist has an unexpected root: {sorted(roots)}")
    sdist_names = {
        Path(*Path(name).parts[1:]).as_posix()
        for name in raw_sdist_names
        if len(Path(name).parts) > 1
    }
    required_sdist = {
        *(f"src/{name}" for name in _REQUIRED_HELPERS),
        "docs/standalone-documentation.md",
        "release_build_backend.py",
        *("tests/fixtures/knowledge-evidence/" + name for name in (
            "concept-observation-inventories.json", "producer-evidence-inventories.json",
            "producer-evidence-expectations.json", "released-2.5.0-large.json",
            "released-2.5.0-large-files.json",
        )),
    }
    missing_sdist = required_sdist - sdist_names
    if missing_sdist:
        raise RuntimeError(f"sdist is missing release inputs: {missing_sdist}")
    with tarfile.open(sdist, "r:gz") as archive:
        for prefix in (_SAMPLE_ROOT, f"src/llm_wiki_cli/{_SAMPLE_ROOT}"):
            for filename in _SAMPLE_FILES:
                name = f"{prefix}/{filename}"
                if name not in sdist_names:
                    raise RuntimeError(f"sdist is missing a sample file: {name}")
                stream = archive.extractfile(f"agent_wiki_cli-{version}/{name}")
                if stream is None or stream.read() != wheel_sample[filename]:
                    raise RuntimeError(f"source and packaged sample differ: {name}")


def _single_artifact(dist_dir: Path, pattern: str) -> Path:
    matches = sorted(dist_dir.glob(pattern))
    if len(matches) != 1:
        raise RuntimeError(
            f"expected exactly one {pattern!r} artifact in {dist_dir}, "
            f"found {[path.name for path in matches]}"
        )
    return matches[0]


def _verify_install(
    artifact: Path, engine: Path, root: Path, *, build_isolation: bool = True
) -> None:
    target = root / artifact.name.replace(".", "-")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--quiet",
            "--no-cache-dir",
            "--no-deps",
            "--target",
            str(target),
            *([] if build_isolation else ["--no-build-isolation"]),
            str(engine),
            str(artifact),
        ],
        check=True,
    )
    environment = os.environ.copy()
    environment["PYTHONNOUSERSITE"] = "1"
    environment["PYTHONUTF8"] = "1"
    environment["PYTHONIOENCODING"] = "utf-8"
    environment["PYTHONPATH"] = str(target)
    subprocess.run(
        [sys.executable, "-c", _PROBE, str(target)],
        cwd=root,
        env=environment,
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path, nargs="?", default=Path("dist"))
    parser.add_argument(
        "--engine",
        type=Path,
        help="Directory holding the llm-wiki-engine wheel and sdist (default: DIST/engine, else DIST)",
    )
    parser.add_argument(
        "--no-build-isolation",
        action="store_true",
        help="Use the explicitly hash-locked validation environment's backend",
    )
    args = parser.parse_args()
    dist_dir = args.dist.resolve()
    # Names select each distribution, so a flat release directory works too.
    artifacts = (
        _single_artifact(dist_dir, "agent_wiki_cli-*.whl"),
        _single_artifact(dist_dir, "agent_wiki_cli-*.tar.gz"),
    )
    engine_dir = args.engine or dist_dir / "engine"
    if args.engine is None and not engine_dir.is_dir():
        engine_dir = dist_dir
    engine_dir = engine_dir.resolve()
    engine = (
        _single_artifact(engine_dir, "llm_wiki_engine-*.whl"),
        _single_artifact(engine_dir, "llm_wiki_engine-*.tar.gz"),
    )
    _verify_contents(*artifacts)
    _verify_engine_contents(*engine, artifacts[0])
    with tempfile.TemporaryDirectory(prefix="llm-wiki-package-check-") as temporary:
        root = Path(temporary)
        # Each CLI artifact installs beside the engine artifact of the same kind.
        for artifact, engine_artifact in zip(artifacts, engine):
            _verify_install(
                artifact, engine_artifact, root, build_isolation=not args.no_build_isolation
            )
            print(f"verified installed schema from {artifact.name}")


if __name__ == "__main__":
    main()

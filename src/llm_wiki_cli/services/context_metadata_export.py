"""Verify and explicitly export compact context source metadata."""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from typing import Any, cast

from llm_wiki_engine.canonical_json import compact_line_bytes
from llm_wiki_engine.context_budget_format import (
    BudgetedContextResponseError,
    validate_budgeted_context_response,
)
from llm_wiki_engine.contracts import CONTEXT_COMPACT_PROTOCOL_VERSION
from llm_wiki_engine.filesystem_guard import atomic_write_private_bytes
from llm_wiki_engine.path_policy import DEFAULT_WIKI_DIR
from llm_wiki_engine.source_selection import SOURCE_SELECTION_PATH
from llm_wiki_engine.source_metadata import recover_source_metadata

from ..api_types import ContextMetadataDetails
from .context_budget import (
    assert_budget_read_unchanged,
    capture_budget_read,
    compact_packet_basis,
)
from .context_packet_builder import captured_source_priorities
from .helper_runtime import helper_operation
from .publication_snapshot import assert_bootstrap_output_excluded


MAX_METADATA_ENVELOPE_BYTES = 16 * 1024 * 1024


class ContextMetadataDriftError(ValueError):
    """The live capture differs from the packet's committed basis."""


def _read_envelope(path: Path) -> dict[str, Any]:
    # Nonblocking open prevents a non-regular input such as a FIFO from
    # waiting for a writer. The descriptor check also covers path replacement.
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise BudgetedContextResponseError("input must be a regular file")
        raw = stream.read(MAX_METADATA_ENVELOPE_BYTES + 1)
    if len(raw) > MAX_METADATA_ENVELOPE_BYTES:
        raise BudgetedContextResponseError("input exceeds the 16 MiB envelope limit")
    try:
        envelope = json.loads(raw.decode("utf-8"))
        canonical = compact_line_bytes(envelope)
    except (ValueError, RecursionError):
        raise BudgetedContextResponseError("input must be canonical UTF-8 JSON with one LF") from None
    if canonical != raw:
        raise BudgetedContextResponseError("input must be canonical UTF-8 JSON with one LF")
    if (not isinstance(envelope, dict) or envelope.get("protocol") != CONTEXT_COMPACT_PROTOCOL_VERSION
            or envelope.get("ok") is not True):
        raise BudgetedContextResponseError("input must be a successful compact v4 envelope")
    validate_budgeted_context_response(envelope)
    return envelope


def _output_path(path: str | Path) -> Path:
    output = Path(path).expanduser()
    destination = output.parent.resolve(strict=True) / output.name
    if destination.exists() or destination.is_symlink():
        raise ValueError("output must name a new file")
    if any(part.casefold() == ".git" for part in destination.parts):
        raise ValueError("output must be outside Git metadata")
    return destination


def _within(path: Path, root: Path) -> bool:
    if path.is_relative_to(root):
        return True
    # A differently spelled ancestor can be the same directory on a
    # case-insensitive filesystem. Resolve by identity before allowing a write.
    return root.exists() and any(parent.samefile(root) for parent in path.parents)


def export_context_metadata(
    input_path: str | Path,
    output_path: str | Path,
    *,
    src_dir: str = ".",
    wiki_dir: str = DEFAULT_WIKI_DIR,
    allow_external_src: bool = False,
    source_selection: str | Path | None = None,
) -> ContextMetadataDetails:
    """Recover and atomically write a new private detail record."""
    envelope = _read_envelope(Path(input_path).expanduser())
    destination = _output_path(output_path)
    packet = envelope["packet"]
    request = packet["request"]
    with helper_operation("never"):
        captured, changes = capture_budget_read(
            src_dir, wiki_dir, request, allow_external_src=allow_external_src,
            source_selection=source_selection,
        )
    basis = compact_packet_basis(captured, request, changes, envelope["accounting"]["counter_id"])
    if changes != envelope["changes"] or basis != packet["basis"]:
        raise ContextMetadataDriftError("current source, wiki, or change selection differs from the compact envelope")
    if _within(destination, captured.wiki_root):
        raise ValueError("output must be outside the wiki directory")
    if _within(destination, captured.source_root) and (
        destination.name.casefold() == Path(SOURCE_SELECTION_PATH).name
        and destination.parent.name.casefold() == Path(SOURCE_SELECTION_PATH).parent.name
    ):
        raise ValueError("output must not be a source selection profile")
    details = recover_source_metadata(packet, captured_source_priorities(captured, request))
    data = compact_line_bytes(details)
    assert_bootstrap_output_excluded(
        captured.source_root, destination.parent, {destination.name: data},
        source_snapshot=captured.source_snapshot,
    )
    assert_budget_read_unchanged(captured)
    atomic_write_private_bytes(destination, data, expected_existing=None)
    return cast(ContextMetadataDetails, details)


def run(args) -> None:
    export_context_metadata(
        args.input, args.output, src_dir=args.src_dir, wiki_dir=args.wiki_dir,
        allow_external_src=args.allow_external_src, source_selection=args.source_selection,
    )

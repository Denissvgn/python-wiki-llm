"""Private, expendable receipts for ordinary (non-authoritative) extraction.

Never treat digests transported with the inventory as attestations. Keep only
digests issued locally, separately from the checkout and cache destination.
The OS user and their private temporary files are trusted. A same-user process
with access to these receipts has the same authority as the local extractor.
Sync and implementation evidence instead require validated wiki commitments.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import stat

from llm_wiki_engine.filesystem_guard import atomic_write_guarded_bytes, ensure_guarded_directory
from llm_wiki_engine.host import current_host
from llm_wiki_engine.io import first_unsafe_path_component
from llm_wiki_engine.knowledge_storage_io import read_guarded
from llm_wiki_engine.layout import DEFAULT_LAYOUT

# Direct-mapped slots bound total storage to 64 MiB. An eviction or concurrent
# replacement can only cost a miss: every receipt includes the full namespace.
_MAX_BYTES = 1024 * 1024
_SLOTS = 64
_SIZE = 32


def _private_directory() -> Path:
    if os.name == "nt":
        # Use the per-user profile boundary, never the project's TEMP override.
        root = Path.home() / "AppData" / "Local" / "Temp"
        if not root.is_dir():
            raise ValueError("private temporary directory unavailable")
        return root / "agent-wiki-inventory-v1"
    root = Path("/tmp")
    if first_unsafe_path_component(root) is not None:
        raise ValueError("unsafe temporary directory")
    root = root.resolve(strict=True)
    metadata = root.stat()
    if metadata.st_uid != 0 or not metadata.st_mode & stat.S_ISVTX:
        raise ValueError("no system-owned sticky temporary directory")
    return root / f"agent-wiki-inventory-v1-{os.geteuid()}"


def _slot(source: Path, cache: Path, *, create: bool) -> tuple[Path, bytes]:
    root = _private_directory()
    if first_unsafe_path_component(root) is not None:
        raise ValueError("unsafe local receipt directory")
    for tree in (source.resolve(), cache.parent.resolve(), current_host().cwd().resolve()):
        if root.is_relative_to(tree) or tree.is_relative_to(root):
            raise ValueError("receipt directory overlaps project or cache")
    # Also refuse a repository nested around the receipt directory itself.
    if any((parent / name).exists() for parent in (root, *root.parents)
           for name in (".git", DEFAULT_LAYOUT.manifest)):
        raise ValueError("receipt directory inside checkout or wiki")
    if create:
        ensure_guarded_directory(root, mode=0o700)
    info = root.lstat()
    if not stat.S_ISDIR(info.st_mode) or (
        os.name != "nt" and (info.st_uid != os.geteuid() or info.st_mode & 0o077)
    ):
        raise ValueError("receipt directory is not private")
    namespace = hashlib.sha256(os.fsencode(source.resolve()) + b"\0" + os.fsencode(cache)).digest()
    return root / f"{namespace[0] % _SLOTS:02d}.bin", namespace


def read_receipts(source: Path, cache: Path) -> frozenset[str]:
    """Read bounded, fixed-size local commitments. Absence is an ordinary miss."""
    try:
        path, namespace = _slot(source, cache, create=False)
        raw = read_guarded(path, _MAX_BYTES).content
        if not raw.startswith(namespace) or len(raw) % _SIZE:
            return frozenset()
        return frozenset("sha256:" + raw[i:i + _SIZE].hex() for i in range(_SIZE, len(raw), _SIZE))
    except (OSError, ValueError, RuntimeError):
        return frozenset()


def write_receipts(source: Path, cache: Path, hashes: set[str]) -> bool:
    """Replace one private slot atomically after successful cache publication."""
    if not hashes or (len(hashes) + 1) * _SIZE > _MAX_BYTES:
        return False
    try:
        path, namespace = _slot(source, cache, create=True)
        data = namespace + b"".join(bytes.fromhex(value.removeprefix("sha256:")) for value in sorted(hashes))
        atomic_write_guarded_bytes(path, data)
        return True
    except (OSError, ValueError, RuntimeError):
        return False

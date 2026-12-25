"""Unqualified one-line core patch experiment. Never edits the frozen tree."""
import hashlib
from pathlib import Path

BASE_SHA256 = "5ef9f2b3000b70b902521d4f8d210cb2f578e933d110c89f58176a736a973dbd"
OLD = b"if manifestation['operation'] != expected:"
NEW = b"if canonical(manifestation['operation']) != canonical(expected):"


def proposal(raw: bytes) -> bytes:
    if hashlib.sha256(raw).hexdigest() != BASE_SHA256 or raw.count(OLD) != 1:
        raise ValueError("Unexpected frozen human.py; do not apply proposal")
    return raw.replace(OLD, NEW, 1)


def source(root: Path) -> bytes:
    return proposal((root / "runtime/scripts/human.py").read_bytes())

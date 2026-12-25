#!/usr/bin/env python3
from __future__ import annotations
import json
from pathlib import Path
from datetime import datetime, timezone
import uuid

PHASES = ["gating", "phase-1", "phase-2", "phase-3", "phase-4", "phase-5", "phase-6"]
MODES = ["phase-entry", "search", "awaiting-synthesis-authorization", "synthesis", "awaiting-phase-authorization", "audit", "complete"]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, value):
    reject_uncoordinated_canonical_write(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def append_jsonl(path: Path, value):
    reject_uncoordinated_canonical_write(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(value, ensure_ascii=False) + "\n")


def read_jsonl(path: Path):
    if not path.exists():
        return []
    out=[]
    for n,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if line.strip():
            try: out.append(json.loads(line))
            except Exception as e: raise ValueError(f"Invalid JSONL {path}:{n}: {e}")
    return out


def find_repo_root(start: Path | None = None) -> Path:
    p=(start or Path.cwd()).resolve()
    for candidate in [p, *p.parents]:
        if (candidate / "AGENTS.md").exists() and (candidate / "runtime").exists():
            return candidate
    raise SystemExit("Could not locate Precision Codex-Native repository root")


def resolve_run(root: Path, run_arg: str | None = None) -> Path:
    if run_arg:
        p=Path(run_arg)
        if not p.is_absolute(): p=root/p
        return p.resolve()
    active=root/"runs"/"ACTIVE_RUN"
    if not active.exists():
        raise SystemExit("No run supplied and runs/ACTIVE_RUN does not exist")
    rel=active.read_text(encoding="utf-8").strip()
    if not rel: raise SystemExit("runs/ACTIVE_RUN is empty")
    p=Path(rel)
    if not p.is_absolute(): p=root/p
    return p.resolve()


def bump_state(run_dir: Path, state: dict):
    raise ValueError('Direct bump_state is disabled: use the canonical mutation service with expected revision')


def reject_uncoordinated_canonical_write(path: Path):
    p = path.resolve()
    for parent in [p.parent, *p.parents]:
        if (parent/'state.json').exists() and (parent/'manifest.json').exists():
            raise ValueError('Direct canonical persistence is disabled; historical runs are read-only and new runs require engine.mutate')

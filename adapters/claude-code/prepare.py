"""Opt-in Claude Code workspace for a separately verified PRECISION installation."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[2]
FACTORY = ROOT / "factory"
DIST = "DIST1-8109b5a97c0c886bf561ddc7c7d6040a799d490f24452e81cb3bdb869272c0a6"
AGENTS = ("source-researcher", "evidence-verifier", "adversarial-auditor")
TOOLS = "Read, Glob, Grep, WebSearch, WebFetch"


def supported():
    return (platform.system() == "Windows" and struct.calcsize("P") == 8
            and sys.implementation.name == "cpython"
            and sys.version_info[:3] == (3, 14, 0))


def separate(a: Path, b: Path):
    if a == b or a.is_relative_to(b) or b.is_relative_to(a):
        raise ValueError("Paths must be disjoint; do not modify the checkout or installation")


def settings(python: str):
    def hook(event, matcher):
        return [{"matcher": matcher, "hooks": [{
            "type": "command", "command": python,
            "args": ["-B", "${CLAUDE_PROJECT_DIR}/.claude/precision_hook.py", event],
            "timeout": 5}]}]
    return {
        "permissions": {"defaultMode": "default"},
        "hooks": {
            "SessionStart": hook("SessionStart", "startup|resume|clear|compact"),
            "PreCompact": hook("PreCompact", "manual|auto"),
        },
    }


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def render(stage: Path, installation: Path, factory: Path = FACTORY):
    write(stage / "precision-binding.json", json.dumps({
        "schema": 1, "installation": str(installation),
        "distribution_id": DIST, "scope": "experimental-host-adapter"
    }, indent=2) + "\n")
    write(stage / "CLAUDE.md", """# PRECISION — experimental Claude Code host adapter

Read precision-binding.json for the explicitly selected, separate installation.
The frozen installation is the source of truth. Read its AGENTS.md, FIRST_RUN.md,
RUNBOOK_EXPLICIT.md and the constitution before material work. Resolve all
original skill reference paths relative to the installed skill directory.
Use the original public Python CLI with cwd set to that installation; never run
canonical operations from this adapter workspace. Only the human may explicitly
select/create a new run; never adopt a study or infer authorization.

Session start and compaction reminders do not inspect or validate the run.
Coordinate one explicit resume.py per run; await successful canonical validation,
then re-read current phase contract and full preserved evidence. Read-only status
is not readiness. Respect phase/mode, eligible operations and current human gates.
Do not treat a permission prompt, summary, hook, subagent or prior grant as
research authorization. Do not write canonical files directly; use the public CLI
and expected revision. Do not fabricate message references or replay a grant.
If the actual user message or stable reference cannot be captured, stop at the gate.

Only the primary agent adjudicates and calls canonical operations. Delegate bounded
read-only research/review; no shell or write tools for the three specialist agents.
Do not enable bypass/auto permission modes, extra mutating tools or inherited MCP
write tools. Tool restrictions are host configuration, not an OS security boundary.
Do not send private study data or credentials to external sources.
This preview does not establish Claude operational parity or academic adequacy.
""")
    skill_dir = factory / ".agents/skills/precision-exegesis"
    skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    # Preserve the original skill text and resolve its relative reference paths
    # against the installed directory, not the copied skill location.
    write(stage / ".claude/skills/precision-exegesis/SKILL.md", skill +
          "\n## Claude host boundary\nRead precision-binding.json in the adapter root. "
          "Resolve original references inside the bound installation at "
          ".agents/skills/precision-exegesis/. Follow CLAUDE.md. "
          "If native authorization message binding is unavailable, stop at the gate.\n")
    for name in AGENTS:
        with (factory / ".codex/agents" / (name + ".toml")).open("rb") as stream:
            agent = tomllib.load(stream)
        description = json.dumps(agent["description"], ensure_ascii=False)
        write(stage / ".claude/agents" / (name + ".md"),
              "---\nname: " + name + "\ndescription: " + description +
              "\ntools: " + TOOLS + "\npermissionMode: plan\n---\n\n" +
              agent["developer_instructions"] +
              "\nRead-only tools only. Do not request shell, writes, or canonical authority. "
              "Do not disclose private study data in network requests.\n")
    write(stage / ".claude/settings.json", json.dumps(settings(sys.executable), indent=2) + "\n")
    shutil.copyfile(Path(__file__).with_name("precision_hook.py"),
                    stage / ".claude/precision_hook.py")


def prepare(installation: Path, workspace: Path):
    if not supported():
        raise ValueError("Use the declared Windows x64 CPython 3.14.0 environment")
    installation = installation.resolve(strict=True)
    workspace = workspace.resolve()
    separate(installation, workspace)
    separate(ROOT, workspace)
    separate(ROOT, installation)
    if workspace.exists() or not workspace.parent.is_dir():
        raise ValueError("Workspace must be new, with an existing parent")
    # Only a pristine separately installed factory is accepted. This intentionally
    # does not support existing runs or adoption. Verify before executing its CLI.
    subprocess.run([sys.executable, "-B", str(FACTORY / "distribution/verify.py"),
                    "--root", str(installation), "--expect-id", DIST],
                   cwd=ROOT, check=True, timeout=120)
    subprocess.run([sys.executable, "-B", "runtime/scripts/verify_installation.py"],
                   cwd=installation, check=True, timeout=120)
    stage = Path(tempfile.mkdtemp(prefix=".precision-claude-", dir=workspace.parent))
    try:
        render(stage, installation)
        if workspace.exists():
            raise ValueError("Workspace appeared during preparation; refusing overwrite")
        stage.rename(workspace)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return workspace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installation", type=Path, required=True)
    parser.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args()
    try:
        path = prepare(args.installation, args.workspace)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(2, "Adapter preparation rejected: " + str(error) + "\n")
    print("Prepared experimental workspace: " + str(path))
    print("No run created, no authority granted, no Claude session started.")


if __name__ == "__main__":
    main()

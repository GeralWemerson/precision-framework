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
DENIED = ("Bash", "PowerShell", "Monitor", "Edit", "Write", "MultiEdit", "NotebookEdit", "mcp__*")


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
        "permissions": {"defaultMode": "plan", "deny": list(DENIED)},
        "hooks": {
            "SessionStart": hook("SessionStart", "startup|resume|clear|compact"),
            "PreCompact": hook("PreCompact", "manual|auto"),
            "UserPromptSubmit": hook("UserPromptSubmit", ""),
        },
    }


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def render(stage: Path, installation: Path, factory: Path = FACTORY):
    write(stage / "precision-binding.json", json.dumps({
        "schema": 1, "installation": str(installation),
        "distribution_id": DIST, "scope": "read-only-host-qualification", "canonical_mutations": False
    }, indent=2) + "\n")
    write(stage / "CLAUDE.md", """# PRECISION — experimental Claude Code host adapter

Read precision-binding.json for the explicitly selected, separate installation.
The frozen installation is the source of truth. Read its AGENTS.md, FIRST_RUN.md,
RUNBOOK_EXPLICIT.md and the constitution before material work. Resolve all
original skill reference paths relative to the installed skill directory.
This preview is READ-ONLY and limited to synthetic host qualification.
Do not initialize, adopt, recover, mutate or publish a run, execute canonical CLI
operations, or register a human manifestation from this workspace. Canonical
qualification requires a future reviewed adapter and isolated synthetic study.

Session start and compaction reminders do not inspect or validate the run.
In a future qualified workflow, explicit resume.py, current phase contract and
full preserved evidence are required before dependent work; status is not readiness.
Do not treat a permission prompt, summary, hook, subagent, scheduled task or prior
grant as research authorization. UserPromptSubmit is not proof of human origin.
Do not fabricate message references or replay a grant. Stop at every canonical
authorization gate in this preview, even when the user asks to proceed.
This is a temporary qualification hold, not a new authentication requirement
for the original PRECISION methodology.

The primary agent alone owns future adjudication. Delegate bounded read-only
review of synthetic data; no shell or write tools for primary or specialist agents.
Keep plan mode and configured deny rules. Inspect effective permissions; if a tool
can mutate state, stop. Disable external plugins/MCP for the pilot. Never switch
permission mode to evade the hold. Host settings are not an OS security boundary.
Do not send private study data or credentials to external sources.
This preview does not establish Claude operational parity or academic adequacy.
""")
    skill_dir = factory / ".agents/skills/precision-exegesis"
    skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    # The original body is a reference; the Claude-only header imposes the hold.
    if not skill.startswith("---\n") or "\n---\n" not in skill[4:]:
        raise ValueError("Unexpected skill frontmatter")
    header, body = skill[4:].split("\n---\n", 1)
    if "disable-model-invocation:" in header:
        raise ValueError("Unexpected original skill invocation policy")
    write(stage / ".claude/skills/precision-exegesis/SKILL.md",
          "---\n" + header + "\ndisable-model-invocation: true\n---\n" +
          "\n# Claude host qualification boundary\n"
          "READ-ONLY preview; the original workflow below is reference material only. "
          "Do not execute its mutation instructions or cross gates. Follow CLAUDE.md. "
          "Read precision-binding.json and resolve original references inside the "
          "bound installation at .agents/skills/precision-exegesis/.\n" + body)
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
        render(stage, installation, factory=installation)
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

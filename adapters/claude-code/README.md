# Claude Code adapter — experimental preview

This is an opt-in host adapter, not a requalified PRECISION factory. It preserves the frozen Codex-native tree and its HARD1/DIST1 identities. It is not a claim of Claude Code parity.

## Architecture and installation

Use a separate pristine installation of the existing factory, Windows x64 CPython 3.14.0, and an authenticated Claude Code CLI. Review all generated instructions before trusting a workspace. From this checkout:

    python -B factory/distribution/install.py --source-dir factory --target C:/PrecisionClaudeFactory --expect-id DIST1-8109b5a97c0c886bf561ddc7c7d6040a799d490f24452e81cb3bdb869272c0a6
    python -B adapters/claude-code/prepare.py --installation C:/PrecisionClaudeFactory --workspace C:/PrecisionClaudeWorkspace

The adapter verifies the pristine installation before creating a new, disjoint workspace. No active study is adopted. Both paths must be new or satisfy the original installer's rules; the adapter workspace must not exist. Use paths outside the repository. Review the generated .claude/settings.json, CLAUDE.md and skill/agents. Launch from the workspace, with explicitly approved installation access:

    cd C:/PrecisionClaudeWorkspace
    claude --add-dir C:/PrecisionClaudeFactory

Use /precision-exegesis only for an explicitly requested PRECISION workflow. Start with read-only status and a synthetic test, never an existing study. The original CLI must execute with the installation as cwd. No credentials, network access, model calls or automatic authorizations are needed to prepare the workspace.

## Host mapping

| Codex concept | Claude preview |
|---|---|
| AGENTS.md and methodological constitution | CLAUDE.md directs the primary agent to the authoritative installed originals |
| precision-exegesis skill | Native .claude/skills copy, with installed reference path binding |
| Three read-only specialists | Native .claude/agents files; explicit read/search tool allowlist; original role instructions |
| SessionStart / PreCompact | Native hooks providing bounded reminders; no state read or mutation |
| Canonical validation, recovery and mutations | Original CLI only; explicit cwd, run and revision |
| Human authorization | Existing runtime contract unchanged; stop if stable user message reference cannot be grounded |

Hooks are deliberately less capable than the original observational bridge; they do not claim to inspect HEAD/state or pending journals. Use the original status.py and resume.py explicitly. SessionStart injects context, PreCompact supplies summary instructions. Host permission mode is not a research authorization. The three agent tool allowlists are configuration restrictions, not OS isolation. Do not enable bypass/auto modes or additional mutating tools. User/managed settings may affect behavior; inspect /permissions and /agents before trials.

## Validation and promotion gates

Run python -B -m unittest discover -s tests -v. Offline tests exercise generated configurations, hook protocol, bounded untrusted input, read-only tool selection, path separation and refusal cases. A passing CI run is not a live Claude test. Next, verify on Windows with the actual CLI: skill discovery, all three agent tool restrictions, native lifecycle events including manual/automatic compact, explicit resume and stale-revision handling, true message-reference capture and single consumption, recovery after interruption, and full evidence fidelity on a synthetic study. Do not use a live study, synthesize after search without authorization, or promote before those gates pass.

Host docs: https://code.claude.com/docs/en/hooks ; https://code.claude.com/docs/en/sub-agents ; https://code.claude.com/docs/en/skills

The Windows CI job also prepares a separate workspace from a verified clean installation, invokes the generated hook scripts with synthetic events, and re-verifies the original installation. This is a native Python smoke test, not an authenticated Claude Code session.

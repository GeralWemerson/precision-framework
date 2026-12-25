# PRECISION

**Evidence-driven AI research and epistemic governance**

Experimental open-source, Codex-native research framework for rigorous academic biblical exegesis. PRECISION combines a methodological constitution, persistent structured research state, deterministic operational validation and explicit human authorization. Its design is relevant to broader evidence-intensive agent workflows, but those domains are not yet validated.

[Português](README.pt-BR.md) · [Architecture](docs/ARCHITECTURE.md) · [Quick start](docs/QUICKSTART.md) · [Verification](docs/VERIFICATION.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [MIT License](LICENSE)

> **Experimental release candidate.** Not a production-ready platform, academic certification, or independent security audit. The supplied snapshot targets Windows x64, CPython 3.14.0 and Codex CLI; Claude Code support is a proposed future integration, not an existing capability.

## Why PRECISION?

Long research sessions can lose distinctions between sources, hypotheses, interpretations and decisions. Context compaction can silently discard recovered evidence. PRECISION makes such boundaries explicit: research evidence is preserved separately from interpretive decisions, operations follow a journaled state machine, and human gates separate search, synthesis and phase transitions.

The runtime validates **structure, provenance and authorization**, not the truth of an exegetical conclusion. Interpretation remains the responsibility of the primary agent and human researcher.

## What's included

- Methodological constitution and six phase references plus initial gating.
- Codex-native skill, three bounded research/review subagents and observational hooks.
- Python CLI and deterministic state, mutation, recovery and authorization mechanisms.
- Evidence, source, claim, candidate, decision and related JSON contracts.
- Frozen software and distribution identities, a checksum catalog and prospective installer.
- Independent static verification tests and CI configuration in this public repository.

## Architecture

```mermaid
flowchart TD
    M[Methodological constitution] --> A[Primary agent]
    A --> S[Bounded read-only subagents]
    S --> A
    A --> G[Explicit human authorization gates]
    G --> R[Deterministic runtime]
    R --> C[Canonical state and evidence registries]
    H[Observational hooks] --> A
```

## Quick start

1. Review [the supported environment](factory/SUPPORTED_ENVIRONMENT.json) and [the original installation instructions](factory/INSTALLATION.md).
2. Clone or download this repository. Run `python -B -m unittest discover -s tests -v` from its root for independent static verification (Python 3.11+).
3. On the declared Windows x64 CPython 3.14.0 environment, follow [Quick start](docs/QUICKSTART.md) to install the frozen factory into a separate, new/empty directory.
4. Only after explicit authorization, follow [FIRST_RUN.md](factory/FIRST_RUN.md) and [RUNBOOK_EXPLICIT.md](factory/RUNBOOK_EXPLICIT.md). Never adopt a previous study automatically.

The repository wrapper and frozen factory are deliberately separate: `factory/` must remain byte-identical. Do not add files, licenses, `.git` or research data inside it. Do not operate Codex directly in the nested factory checkout; install separately first.

## Source snapshot and reproducibility

| Item | Value |
|---|---|
| Source candidate | `0.3.12-HARD-CLI-HOOKJSON01-rc1` |
| Candidate identity | `HARD1-7cf10f6be0d577875f70c7e36799744e9b8eac9cd94f09fe067326fd55a86944` |
| Distribution identity | `DIST1-8109b5a97c0c886bf561ddc7c7d6040a799d490f24452e81cb3bdb869272c0a6` |
| Public wrapper | Initial public preview |
| Historical qualification | Described by upstream candidate documentation; executable historical suite and laboratory artifacts were not supplied |

The initial public snapshot contains no claimed external adoption, benchmark results or downstream dependency metrics. See [Verification](docs/VERIFICATION.md) for independently checked scope and limitations.

## Contribute

Reproducible bug reports, documentation, independent verification and narrowly scoped adapter proposals are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). The original methodological invariants and authorization boundaries must not be weakened silently.

## License

MIT; see [LICENSE](LICENSE). Third-party scholarly texts, databases and external tools are not licensed by this repository. Respect their terms and applicable rights.

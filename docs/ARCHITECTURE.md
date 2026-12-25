# Architecture and boundaries

The source of truth is the original methodological constitution and runtime specifications, not this overview.

| Layer | Responsibility | Source |
|---|---|---|
| Methodology | Evidence classes, phase boundaries, academic reasoning invariants | [Constitution](../factory/docs/01_CONSTITUICAO_METODOLOGICA_v0.1.md) |
| Agent orchestration | Primary agent owns decisions; subagents gather/review evidence | [AGENTS.md](../factory/AGENTS.md) and [agent definitions](../factory/.codex/agents/) |
| Phase router | Initial gating and six research phases | [Skill](../factory/.agents/skills/precision-exegesis/SKILL.md) |
| State model | Durable run state and dependency-aware revisions | [State DAG](../factory/docs/02_STATE_DAG_SPEC_v0.1.md) |
| Runtime | Deterministic validation, journaled mutation, eligibility and recovery | [Runtime](../factory/docs/03_RUNTIME_COMPONENTS_v0.1.md), [scripts](../factory/runtime/scripts/) |
| Human control | Explicit local authorization, operation binding and single consumption | [Local authorization](../factory/docs/08_LOCAL_AUTHORIZATION_v0.3.2.md) |
| Hooks | Observational transport; cannot authorize transitions | [Hook definitions](../factory/.codex/hooks.json) |
| Packaging | Exact file inventory, candidate profile and distribution identity | [Distribution identity](../factory/DISTRIBUTION_IDENTITY.json) |

Structural acceptance is necessary but not sufficient for academic adequacy. A verified package does not mean a run is ready; use the explicit operational runbook. Historical states and authorizations must not be inherited from this factory.

The public wrapper is not part of the original runtime identity. A future Claude Code adapter is a proposed engineering workstream, not a claim of compatibility.

> Historical description of the 0.1/0.2 prototype. Current operational architecture and calibrated scope: [remediation 0.3](06_REMEDIATION_ARCHITECTURE_v0.3.md). Original text retained below.

# Precision Codex-Native — Prototype Status v0.1

## Implemented

- independent repo-local Precision Skill with a minimal router;
- progressive phase references rather than a monolithic resident protocol;
- durable run manifest and canonical state;
- source, evidence, candidate, issue, decision, claim, authorization registries;
- schema validation using JSON Schema Draft 2020-12 when `jsonschema` is available;
- explicit transition controller with non-inferable human authorization gates;
- candidate/issue state indexes and registry change history;
- snapshots and human-readable checkpoints;
- three bounded read-only subagent definitions;
- defensive `SessionStart` and `PreCompact` hooks;
- 22 behavioral eval specifications, preserving T1–T13 and adding T14–T22;
- five executable mechanical regression tests.

## Deliberately not implemented yet

- no MCP dependency;
- no plugin packaging;
- no Agents API service deployment;
- no programmatic-tool-calling orchestration;
- no hard-coded model selection;
- no automatic source-specific connectors;
- no automatic exegetical adjudication in Python;
- no claim that this prototype outperforms Precision 4.2 or 1.0.1 before passage-level benchmark runs.

## Next validation stage

Run the same representative passages through:

1. Precision 4.2;
2. Precision 1.0.1;
3. this Codex-native prototype.

Grade activation, phase fidelity, evidence retention, candidate coverage, source-to-claim fidelity, unsupported claims, ambiguity preservation, state recovery after compaction, tool efficiency, token/context cost, and final synthesis quality.

The architecture should only be promoted beyond prototype status after this comparative benchmark shows a real gain.

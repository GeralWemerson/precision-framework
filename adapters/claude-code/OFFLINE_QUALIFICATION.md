# Offline qualification — Claude adapter

Scope: source review and synthetic tests against the frozen runtime, not an independent security certification or an authenticated Claude session.

## Findings and actions

| ID | Finding | Action / disposition |
|---|---|---|
| CQ-01 | UserPromptSubmit can fire for automation and inter-agent messages. | No message capture or grant construction; hook returns only a static warning. Live origin remains blocked. |
| CQ-02 | The initial copied skill could auto-invoke and included operational mutation instructions. | User-only invocation; host-specific read-only boundary; plan mode and deny rules for known shell, write and MCP tools. Effective host permissions still need verification. |
| CQ-03 | Preparation verified installation but copied instructions from the checkout. | Render from the separately verified installation. The trusted checkout still supplies the verifier and adapter; review them before execution. |
| CQ-04 | Malformed, duplicated and nonfinite hook JSON can be ambiguous. | Reject duplicate keys, nonfinite constants, oversized or malformed input; no untrusted text echoed. |
| CQ-05 | The original human validator checks declared role, digest, operation and consumption, not independent message provenance. | Preserve the original contract; test with synthetic manifestations. No new grant mechanism. |
| CQ-06 | Dict equality in the frozen validator can alias boolean and numeric values in a free-form nested scope. | Expected-failure regression records the stricter desired property. Native BEGIN_REVIEW representation mismatch confirmed in bfd5e1d CI; semantic/security impact not established; separate core review required. No factory modification. |
| CQ-07 | Observation and compaction reminders do not establish readiness. | Test original observation with matching metadata, stale revision, pending journal and out-of-tree path. No automatic recovery. |

## Reproduce without Claude access

From the repository root: `python -B -m unittest discover -s tests -v` (CI Python 3.13 or the declared Windows 3.14.0). Existing factory static checks remain. The new cases use temporary synthetic metadata and the actual frozen human/observation modules; they do not mutate a canonical run. An expected failure is a known gap, not a passing strict-scope check. If it unexpectedly succeeds, review the frozen source and update this register through an authorized candidate process.

## Live qualification gates (not executed)

1. Record exact CLI version and effective permission configuration on a clean isolated workspace; verify skill cannot invoke itself and specialists cannot execute writes/shell/MCP.
2. Observe actual human prompt, background-agent/scheduled events and transcript availability, using only synthetic text. Establish stable recoverable message reference and provenance under the original local-authority contract. If unavailable, keep canonical authorization disabled. No text keyword parser or extra authentication mechanism.
3. Check native runtime consumption atomically through original controller in a separate reviewed development candidate (not this read-only preview); test stale revision, duplicate source, denial, ambiguity, revoked grant and interruption.
4. Compare pre/post-compaction evidence inventory, unresolved issues, active phase, source-access distinctions and authorization status. Summaries alone are insufficient.
5. Evaluate identical synthetic study in Codex and Claude; record tool evidence, failures, limitations and human review. No external adoption or academic parity claims.

References: original docs/08_LOCAL_AUTHORIZATION_v0.3.2.md, AGENTS.md and runtime/scripts/human.py and observation.py in factory; https://code.claude.com/docs/en/hooks ; https://code.claude.com/docs/en/skills ; https://code.claude.com/docs/en/sub-agents. Documentation reviewed 2026-12-25. Keep the PR draft until the live gates are complete.

## Native CLI smoke (separate Windows job step)

`tests/native_gate_smoke.py` installs a fresh copy inside a temporary directory, initializes an explicitly synthetic fixture through the public CLI, exercises search closure, denial, wrong cycle, stale revision, valid simulated grant consumption and replay rejection in a second search cycle. Failed commands must leave HEAD and the canonical bundle unchanged. `resume.py` must never infer authority. This is a mechanical gate test, not proof of atomicity under power loss, human origin, academic sufficiency or Claude behavior. No real study is created or adopted; no model or API credential is used. Review the CI result before relying on the smoke.

## Extended qualification lab

See [host fidelity lab](../../qualification/README.md). The scope correction is a source-hash-bound, in-memory proposal only, tested separately from the frozen core. The native recovery lab uses explicit fault injection in a disposable installation; its known-gap witness checks actual BEGIN_REVIEW scope equality. Confirm CI before claiming any result. No new factory identity, deployment, or human origin proof is asserted.

Follow-up: native smoke now contains two synthetic evidence/source pairs, captured bytes and one unresolved issue. Recovery checks preserve those exact records and captures. An in-memory scope proposal is exercised on the same BEGIN_REVIEW path before the frozen baseline witness. Rejection must not alter HEAD, journal or bundle. See qualification/README.md and the latest Actions results; this is not a new qualified factory.

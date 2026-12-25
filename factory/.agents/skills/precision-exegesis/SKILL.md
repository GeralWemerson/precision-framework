---
name: precision-exegesis
description: Execute the Precision Codex-Native academic biblical exegesis workflow. Use when the user explicitly requests the Precision protocol, starts/continues a Precision run, or asks to perform a full scientific exegesis with its gated phases. Do not trigger for ordinary Bible questions, devotionals, simple summaries, or isolated translation questions.
---

# Precision Codex-Native

## Purpose

Run a rigorous, stateful exegetical workflow while keeping interpretive judgment in the model and moving mechanical state/provenance checks into durable files and validators.

The legacy Precision 4.2 and 1.0.1 systems are baselines only. Do not modify them or imitate their file structure merely for compatibility.

## Resident invariants

Always preserve these:

1. DATA, INFERENCE, HYPOTHESIS, and CONCLUSION are distinct.
2. New external SEARCH and dependent SYNTHESIS are separate modes.
3. A completed search never authorizes synthesis by itself.
4. Evidence actually recovered governs claims; never simulate source access.
5. Material evidence cannot silently disappear from synthesis.
6. Open material issues remain active until a legitimate resolution state.
7. Later historical/rhetorical/intertextual models cannot silently override prior textual/linguistic constraints.
8. Human authorization gates cannot be bypassed by scripts, hooks, or subagents.
9. Runtime scripts validate structure and coverage, never exegesis.
10. Do not expose internal JSON/ledgers unless the user explicitly requests them.

For the full invariant set, read `references/epistemic-invariants.md` only when a material decision needs it.

## Runtime

A run lives under `runs/<run-id>/` and uses durable state plus registries.

Before material work:

1. locate the active run (`runs/ACTIVE_RUN` when present);
2. coordinate one explicit `resume.py --run ...` per run and require successful canonical validation; hook/status observation grants no readiness;
3. load only the current phase reference;
4. load the relevant open issues/candidates/decisions for the current task;
5. validate before dependent work, before a phase close and after structural mutation. After compaction/resume, re-anchor in the full preserved evidence and canonical records; summaries do not replace them. Coordinate explicit checkpoint/snapshot commands with an expected revision when required; lifecycle hooks never create revisions. During writer activity, open the session and read-only diagnosis only; do not begin dependent academic work, mutate or publish. After an interrupted response, inspect HEAD/history/journal and explicitly resume or recover as required; never replay uncertain authorization or mutation commits.

Do not reread all references by default.

## Phase router

- `gating` → `references/gating.md`
- `phase-1` → `references/phase-1.md`
- `phase-2` → `references/phase-2.md`
- `phase-3` → `references/phase-3.md`
- `phase-4` → `references/phase-4.md`
- `phase-5` → `references/phase-5.md`
- `phase-6` → `references/phase-6.md`
- external research/provenance → `references/research-policy.md`
- source discovery / scholarly landscape / citation routing → `references/academic-source-architecture.md`
- human-facing output/checkpoint → `references/output-contract.md`

## Mode contract

### phase-entry

Load the phase contract and decide whether new external research is materially required. Gating and Phase I default to directed research. Record the result through the runtime controller.

### search

Only acquire, inspect, triage, and register evidence. Begin with the most discriminating material question, but do not equate a strong first answer with adequate scholarly coverage. For each material external research question:

1. register the external question in the current cycle and create or update its linked `academic-coverage` entry;
2. deepen vertically in the most relevant source family;
3. map material scholarly alternatives and representative sources;
4. perform selective citation snowballing on central sources when it may change the analysis;
5. perform an adversarial/contrary search when a provisional view becomes favored;
6. test both discriminating sufficiency and academic coverage sufficiency.

Load `references/academic-source-architecture.md` when source routing, landscape discovery, or snowballing is needed. Do not produce the phase synthesis. `SEARCH_COMPLETE` is not eligible while an identified material question or its coverage lacks a grounded disposition, even if its status was changed, except when a documented limitation makes further coverage genuinely unavailable. End the search and wait for explicit synthesis authorization.

### awaiting-synthesis-authorization

Do not synthesize. A side question from the user is not authorization unless it clearly grants synthesis for the current phase.

### synthesis

Use already recovered evidence, make only decisions within the phase boundary, preserve live alternatives, and update canonical decisions/issues/claims. Produce the integral phase synthesis once on the appropriate primary analytical surface under `references/output-contract.md`, and create a checkpoint. A complete, current and eligible analytical publication satisfies that exposition obligation; the subsequent user interaction is a conversational handoff, not a second rendering of the synthesis. Without such a publication, the interaction surface may carry the full analysis with unchanged academic depth. Follow the output contract for decision-relevant explanations and surface selection.

If materially necessary new external evidence is discovered during synthesis, open a complementary search subcycle and stop the dependent conclusion until a new synthesis authorization is granted.

### awaiting-phase-authorization

Do not enter the next phase until the user explicitly authorizes it when the phase contract requires that gate.

## State changes

Use the canonical APIs under `runtime/scripts/` for every format 0.2 state, registry, control and artifact mutation. Supply the explicit run and `--expected-revision`; use `mutate.py` for one logical batch. Direct file writes are not canonical publication. Format 0.1 runs remain read-only; structural legacy inspection cannot establish new operational guarantees.

Never manually edit an authorization event to manufacture user approval. The explicit authorization of the user in this conversation is sufficient authority for a human gate. Preserve the existing recognition rule: only a clear grant for the pending operation is classified as grant; denial, ambiguity, revocation or absence do not authorize. Record the actual user message and stable conversation message reference, its content digest, role, decision and exact run/event/phase/base revision/cycle/scope through --authorization-json (or --authorization). Do not invent a phrase parser or manufacture a user message. A bare --user-signal omits these bindings and is insufficient. No exporter, key, trust store, signature, alternative mode or additional authentication step is required. The runtime consumes the manifestation once in the same canonical mutation that releases its gate; resumed context and past grants do not authorize a new operation. See docs/08_LOCAL_AUTHORIZATION_v0.3.2.md for the current operational contract; 0.3.0/0.3.1 authentication requirements are historical. Preserve captured proposals and the primary incorporation disposition. Use grounded individual dispositions, recovered-universe inventories and evidence-use controls. Pending dependencies, journals or missing validation capabilities condition eligibility. After complete, or for an earlier-phase adjudication, use authorized scoped `BEGIN_REVIEW` and finish with `END_REVIEW`. Publish through `publish.py`, resolve current deliverables through `deliver.py`, and preserve material limitations. These checks enforce operational declarations; academic sufficiency remains the primary agent's responsibility.

## Subagents

Delegate only bounded, independently useful tasks such as source discovery, source verification, or adversarial audit. The primary agent must reconcile returned evidence and remains the sole owner of canonical exegetical decisions.

## Stop conditions

Stop immediately when:

- the current mode requires human authorization;
- a material external gap requires a new search subcycle;
- a validator finds a structural inconsistency that could alter the next decision;
- required source access is unavailable and the conclusion cannot responsibly be strengthened.

Do not stop merely because a first plausible interpretation was found if a material discriminating path remains open.

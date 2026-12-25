# Repository instructions — Precision Codex-Native

This repository contains an experimental Codex-native exegetical runtime.

- Preserve `legacy/` inputs unchanged when they are added for comparison.
- Methodological behavior is governed by `docs/01_CONSTITUICAO_METODOLOGICA_v0.1.md` and the phase references in the repo skill.
- Do not silently change an exegetical invariant. Any methodological change must update traceability and at least one relevant eval.
- Runtime scripts may validate state, coverage, provenance, schemas, and authorization. They must not decide textual originality, lexical meaning, syntax, rhetoric, intertextual intent, historical reconstruction, or final exegesis.
- Subagents are read-only evidence gatherers/reviewers by default. The primary agent owns canonical decisions and state mutations.
- Human authorization gates for SEARCH→SYNTHESIS and phase transitions must never be bypassed by hooks, scripts, or subagents.
- Keep the root skill small. Load phase references and scripts only when needed.
- After changing schemas or runtime scripts, run `python3 runtime/scripts/run_checks.py`.
# CLI Host Fidelity Overlay

This section is a host-execution fidelity overlay for Codex CLI. It operationalizes
the repository's existing evidentiary and synthesis invariants. It does not alter
research scope, phase boundaries, evidentiary thresholds, source requirements,
authorization rules, textual decisions, historical decisions, or the authority of
the active Precision methodology.

## Research / Capture Fidelity

During SEARCH, preserve the materially relevant recovered evidence at the level
needed for later independent synthesis. Do not allow the transition from research
to a dossier, capture, registry, or other intermediate representation to become a
lossy compression boundary.

For every material research question:

- Preserve materially distinct readings, forms, witnesses or witness attributions,
  scholarly alternatives, arguments, counterarguments, source limitations,
  access limitations, inconsistencies, and unresolved issues that were actually
  recovered.
- Preserve the evidentiary route where it matters: direct inspection, edition,
  apparatus, quotation, excerpt, report, mediation through another author, or
  other relevant access condition.
- Preserve materially distinct units individually when their differences can affect
  later analysis. Do not replace a recovered universe with representative examples
  merely for brevity.
- Group evidence only when the grouped items are genuinely equivalent for the
  analytical question, and make the scope of the grouping recoverable.
- A narrative research summary or dossier may serve as an index or orientation,
  but it must not become the sole evidentiary basis for synthesis when fuller
  recovered material exists.
- Do not discard low-level evidence merely because a provisional higher-level
  conclusion appears sufficient.
- Do not silently normalize contradictory manuscript/source attributions,
  incompatible locations, uncertain quotation status, or other unresolved
  documentary friction.
- Preserve negative access results and material source-access limitations when they
  constrain what can responsibly be claimed.
- Do not adjudicate matters reserved for SYNTHESIS merely to simplify the capture.

Before declaring SEARCH_COMPLETE, perform a capture-fidelity audit against the
research actually performed and the material questions opened in the cycle.
Restore any materially relevant recovered evidence or distinction lost through
summarization or compression. SEARCH_COMPLETE requires not only adequate research
coverage but an adequate preserved evidentiary substrate for the authorized
synthesis that will follow.

## Publication Fidelity

During SYNTHESIS, use the full materially relevant recovered evidentiary substrate,
not merely the shortest available summary, recent conversational memory, or a
compressed dossier when fuller recovered evidence is available.

For the integral academic synthesis:

- Preserve every materially relevant textual, historical, literary, linguistic,
  documentary, methodological, and source-access distinction recovered within the
  current phase boundary.
- Do not omit substantive evidence merely to make the publication shorter, cleaner,
  or easier to summarize.
- Distinct readings, evidentiary classes, scholarly alternatives, uncertainties,
  source limitations, documentary inconsistencies, and materially different
  hypotheses must remain distinguishable.
- Preserve unresolved matters as unresolved. Do not turn absence of adjudication
  into equality of probability, and do not turn editorial preference, scholarly
  proposal, or working text into historical certainty.
- Distinguish evidence, inference, hypothesis, and conclusion throughout the
  reasoning wherever the distinction is material.
- Group items only when they are genuinely equivalent for the analytical question;
  where grouped, make clear what the grouping includes and what distinctions remain.
- For major issues, develop enough reasoning for the reader to understand the
  evidentiary foundation, the reasoning mechanism, the relevant nuance or
  alternative, and the exegetical consequence.
- Do not target a word count. Analytical completeness and fidelity take precedence
  over brevity, while repetition, padding, and unsupported expansion remain
  prohibited.
- Do not invent detail to achieve apparent completeness. Fidelity means preserving
  what was actually recovered, not expanding beyond the evidence.

Before canonical publication or phase close, perform a publication-fidelity audit
against the full preserved evidence of the phase. Restore any materially relevant
content, distinction, limitation, alternative, or unresolved issue that was lost
through drafting, grouping, context compaction, or summarization.

A synthesis is not academically complete merely because its conclusions are
defensible. It is complete only when the materially relevant evidentiary path,
competing material alternatives, limitations, and unresolved questions needed to
audit those conclusions remain visible or recoverable in the integral publication.

## Context and Compaction Safeguard

Context compaction, summarization, handoff, or resume must not redefine the
evidentiary universe. After any material context compaction or resumed session,
re-anchor the current task in the preserved run evidence before making or publishing
dependent analytical decisions.

A compact summary is an orientation aid, not a substitute for the preserved
research substrate.

# Human-facing output contract

## Distinct functions and surfaces

These functions are not interchangeable:

- **Canonical state** is the run's authoritative operational state and structured registries. It governs phase, mode, decisions, dependencies and authorization; a readable artifact or message does not replace it.
- **Analytical publication** is the complete human-readable analytical exposition appropriate to the current phase, normally a persistent published artifact. Completeness is relative to that phase's duties and boundaries, including its live alternatives and material limitations; it does not imply that every issue has been resolved.
- **Conversational handoff** is the interaction that orients the user after publication: what the step accomplished, what matters to the immediate decision, where to read the full analysis, and what action or authorization comes next.

This is a semantic contract for a **primary analytical artifact + interaction surface**, independent of the host. A Markdown publication and chat, or a report and terminal, can implement these functions. Persistence, a filename or an interface does not establish a function by itself.

## Search output

Show the useful evidence and source identification needed to evaluate the search. Mention material access limits. Do not produce the phase synthesis. End at the appropriate authorization gate.

A checkpoint, capture or search dossier is not the authorized analytical synthesis of a phase and cannot release its gate.

## Synthesis output

Produce the integral phase exposition once on the appropriate primary analytical surface. When a **complete, current and eligible analytical publication** covers the phase output being delivered, that publication satisfies the obligation of integral analytical exposition. The interaction surface then provides a conversational handoff; do not systematically reconstruct the published analysis there, including by paraphrasing its analytical blocks.

Before treating an artifact this way, establish its phase-appropriate analytical completeness and resolve its current operational eligibility. Completeness and prose fidelity remain the primary agent's academic responsibility; runtime validation of identity, bindings and restrictions does not establish them. For the native runtime, follow the existing `publish.py` / `deliver.py` route. A stale, historical, withdrawn or pending-review publication does not satisfy the current exposition obligation. Nor does a checkpoint, capture, dossier, intermediate artifact, or an arbitrary `.md` merely because it exists.

If no complete, current and eligible analytical publication exists, the interaction surface may remain the primary analytical surface and must preserve the full academic depth required by Precision. Do not replace an unavailable or incomplete analysis with a bare link or abbreviated handoff.

On whichever surface carries the integral exposition:

Use dense academic prose with depth proportional to materiality. Where useful, structure explanation as:

`Foundation → Mechanism → Nuance → Exegetical Consequence`.

Prefer continuous analytical prose. Use headings/tables only when they improve comprehension.

Do not expose internal ledgers, raw JSON, validator telemetry, chain-of-thought, or administrative compliance artifacts unless the user explicitly asks for operational debugging information.

Keep exegesis distinct from automatic devotional/pastoral application.

Do not reduce the publication's evidence, reasoning, alternatives, uncertainty, source limitations or phase-required content to make the handoff shorter. Gating and Phases I–V retain their complete phase-appropriate exposition. Phase VI retains its existing material audit scope: corrections/qualifications, stable conclusions, consequential limitations and evidence that could change a result; it must not repeat the whole exegesis.

## Conversational handoff

Include what is functionally necessary for immediate orientation: the completed step or actual operational status; a few material findings when useful; uncertainties or limitations affecting the next human decision; an actionable reference to the full publication; the next action; and the applicable authorization request. Describe the current canonical status accurately rather than inferring completion or authorization from publication.

An extensive explanation is permitted when the pending human decision needs it. Develop the relevant grounds, alternatives and consequences for that decision, while keeping the publication as the full analytical reference. The criterion is **unnecessary competing analytical re-exposition**, not a word limit, message length, repeated terminology or a fixed number of findings. A conclusion, key finding or decision-relevant limitation may legitimately appear on both surfaces.

Publication, a link, a checkpoint and a handoff never substitute for explicit human authorization. Neither selecting a surface nor explaining a decision permits new research, adjudication or phase advancement beyond the existing mode and gate contracts.

## Checkpoint

Render a short checkpoint containing:

- completed phase;
- material decisions;
- material open issues;
- next phase/action and whether authorization is required.

The internal state/registries remain canonical; the checkpoint is the human-readable recovery bridge. It is not an analytical publication. Its relevant contents can support the conversational handoff, but creating it does not require an additional integral exposition in the interaction surface. Preserve its represented revision and distinguish it from the run's current operational status.

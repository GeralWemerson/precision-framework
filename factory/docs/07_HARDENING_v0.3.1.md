# Hardening 0.3.1 — operational scope and traceability

This configuration addresses the independent AP-01 through AP-09 counterexamples
against 0.3.0. It extends the existing mutation service; format 0.2 and the
nineteen human-adopted methodological criteria remain distinct from prototype
version, canonical revision, package identity and profile identity. The original
audit, CP-001, the late Phase I helper guard, 0.3.0 reports and preserved format
0.1 run remain historical evidence. No academic analysis was reopened.

## Causes and operational changes

| Finding | Cause in 0.3.0 | 0.3.1 enforcement |
|---|---|---|
| AP-01 | Adoption checks depended on storage class; candidate adjudication escaped them. | Terminal candidate adjudication and declared substantive procedures receive preventive mode, cycle, procedure and competence checks. A textual adoption must declare the Phase I procedure. Preliminary description/materiality/effect tests and provisional comparison remain possible. |
| AP-02 | Candidate downstream references were absent from validation and dependency propagation. | Typed references, or uniquely resolvable bare IDs, join the before/after dependency graph. Changed candidate grounds mark registered dependent decisions, claims and publications for review. Association of an evidence item with a candidate does not itself imply dependence on the preferred choice. |
| AP-03 | Provenance bindings and restriction aggregation considered supporting evidence only. | Both support and contrary evidence require recoverable capture, access/object/location/use compatibility and treatment of problematic statuses. Contrary restrictions flow to publication; contrary evidence alone does not satisfy the positive-foundation requirement. No academic winner is selected. |
| AP-04 | Valid individual paths could form an impossible file tree. | The complete final mirror tree is checked for case aliases and file/descendant conflicts; physical destinations and ancestors are checked under the writer lock. Untracked destinations are preserved and rejected. Recovery admits only the registered before/after bytes. |
| AP-05 | Contract profiles were written before final validation and journal publication. | Capture and proposal validation occur in memory. Atomic journal intent contains the captured profile bytes before profile persistence. Verified profile staging is renamed into its immutable destination; recovery uses the captured payload and previous trust for authorization. |
| AP-06 | Initialization exposed a live directory before validating and completing genesis. | Validate first, then record a recoverable initialization intent under a per-ID external OS lock. Build and validate a private stage before rename. Interrupted stages require explicit recovery; public writers cannot target them. |
| AP-07 | The current-result filter excluded publication status `current`. | Phase closure recognizes current publications, and configurations returning to `complete` require global current-result eligibility. Historical publication bytes remain available. |
| AP-08 | New publication was outside the scope check for new decisions/claims. | Current publication creation and material updates must use scoped foundations, or have explicit human publication scope. Mixed integration is allowed. A traceable removal may retain the original independent residue after affected conclusions become noncurrent. |
| AP-09 | An execution guard conditioned on `__main__` allowed alternate loading. | All 27 archival helpers stop unconditionally before imports/effects. Their source bodies remain preserved, and original files are in the 0.3.0 backup. |

## Consolidation and recovery

For ordinary mutation, the journal directory becomes a pending attempt before
its atomic `INTENT.json` is written. That intent contains the complete before,
after, preparation metadata and, when relevant, captured contract payload.
Preparation images and `PREPARED.json` are cross-checked against the intent.
Contracts, version, mirrors, HEAD and consolidation marker follow preflight.

If interruption precedes publication of an intent, recovery verifies that the
canonical base has no divergent effects and records `ABORTED.json`. It retains
the attempt rather than deleting or silently retrying it. A valid intent with
missing preparation images can reconstruct those images. Contradictory images
are rejected. A prepared mutation uses explicit roll-forward recovery through
`recover.py --run runs/ID --tx TX`; the resulting revision still belongs to the
same logical mutation. Old journals without the new intent remain readable by
the supported recovery path.

Initialization has no prior run version. Its intent and stage are siblings of
the eventual run, named from the run ID. A separate OS lock coordinates the
initialization owner because an internal lock handle would obstruct rename on
Windows. `recover.py --run runs/ID --initialization` reconstructs the captured
genesis without rerunning academic analysis. A failed preflight occupies no live
run ID. A stage with valid-looking HEAD and versions is still unavailable to
public mutation. The final stage must equal the prepared genesis before rename.

## Closure, contracts and publication scope

`complete` means all current canonical conclusions and current publications
satisfy the pertinent operational gates. A current pending publication must be
re-evaluated/replaced or explicitly made historical before return to completion.
This does not assert that a formerly dependent conclusion is false.

Human-authorized `ADOPT_CONTRACT` normally binds `from`, `to`, `reason`,
`compatibility` and `affected_refs`. If `review-required` affects a completed
run, its signed scope must also declare `review.phase` and the boolean
`review.research_required`. The same logical adoption opens that scoped review,
records its previous closure/base, preserves previous contract bytes and marks
the registered dependents pending. This prevents both an ineligible complete
state and an inability to enter legitimate review after root contract drift.
Subsequent search/synthesis and closure gates remain applicable.

A dependent publication is within an authorized review because it consumes an
affected foundation. Reusing its ID does not authorize an unrelated new result.
An explicit human target of the publication itself authorizes its whole review.
A mixed publication may preserve independent foundations alongside scoped ones.
If affected foundations are withdrawn, a publication can retain its original
independent residue only with a scoped, grounded re-evaluation binding the
pending grounds; no affected conclusion is forced to remain in the prose.

## Evidence and limits

`.hardening/ap-baseline-0.3.0.json` preserves the executed pre-fix result.
`.hardening/baseline-test_hardening.py` preserves the harness recovered from the
source read in the work transcript. Its AP09 reused a disposable copy: later
drift assertions include contamination from earlier unsafe entries. The 88
baseline assertion/subtest failures are not 88 independent defects. Some
procedures stopped at their first failed assertion; later subcases in those
procedures were not executed before repair. No historical result is rewritten.

The post-fix AP09 isolates each of 27 helpers times three entries: direct,
`runpy` and import. It requires the seal sentinel, expected exit and unchanged
bytes. Additional bounded scenarios cover partial preparation, genesis failure
points, staging writer interleaving, existing-publication scope, traceable
independent residue and closed-run contract review. The previous suite retains
its failure, stale-write, actual process-lock, bridge and isolation scenarios.

Run `python -B runtime/scripts/run_checks.py`. The current result is written to
`.hardening/validation/latest.json`; it identifies procedure, configuration,
trust override, observed result, limits, package inventory and profile inventory.
`evals/runtime-procedures.json` maps only the exercised operational portions of
T1–T27. `evals/hardening-procedures.json` maps AP regressions. Specification,
inspection, mechanical tests, scoped behavioral evaluation and comparative
superiority remain different evidence categories.

The baseline 0.3.0 package inventory contained **135 files** while its runtime
profile contained **81 files**. Current counts and hashes must be recomputed;
they are not interchangeable. Profiles in disposable tests explicitly replace
production trust with a public test-only key and are identified separately.

Remaining scope limits: local supported APIs and coordinated processes;
arbitrary privileged filesystem edits are detected where validation applies,
not prevented by filesystem ACLs. Selected I/O/process interruptions do not
prove universal power-loss durability or remote filesystem semantics. Production
human authentication still requires an independent exporter and trust anchor;
production trust remains empty. Source acquisition fidelity, academic
materiality, evidential pertinence, semantic prose fidelity and exegesis remain
agent/evaluator responsibilities. External interface delivery confirmation,
real-use academic evals and comparative superiority are not demonstrated.
The implementation is ready for a separate clean-room audit, not self-certified.

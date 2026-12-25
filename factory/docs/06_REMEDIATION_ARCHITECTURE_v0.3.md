# Precision operational remediation 0.3

This configuration implements operational contracts derived from the nineteen
human-adopted criteria within the declared validation scope. It is
an engineering prototype, not an academic benchmark or retrospective approval
of the historical run. The methodological constitution remains authoritative.

## Historical boundary and backup

The pre-remediation project is preserved at
`<engineering-baseline>/pre-remediation-20261002-161859/project`.
The adjacent `BACKUP_MANIFEST.json` records SHA-256, bytes and directories for
503 files / 63 directories. The backup is not a build/test workspace.
`.remediation/baseline.json` preserves the old checks executed in a disposable
copy: six tests passed; jsonschema absent; T1–T27 were specifications only.
`.remediation/audit-baseline.json` preserves the diagnostic tree and saturation
without changing its historical findings.

Existing 0.1 runs are read-only. Their original eleven schemas are retained in
`runtime/schemas/legacy-0.1/`. `validate_run.py --legacy-structural` explicitly
reports preserved-format structural validity, not new operational compliance.
`--strict` without that explicit scope returns exit 3 for a legacy run. Hooks
inspect such runs without advancing revisions or creating snapshots. No
receipt, journal, profile or evaluation is retroactively invented. Run-specific
old helpers are sealed against execution; the Phase I helper additionally has
its phase/mode guard before its first effect. Original helper bytes are in the
backup. No automatic 0.1→0.2 migration is provided: start a new run or prepare a
separately reviewed import with explicit historical unknowns.

## One mutation service

All supported canonical writers call `engine.mutate`. Record creation, complete
replacement, batches, transition, checkpoint, snapshot, review, contract change
and publication share this service. Generic low-level `bump_state`, `save_json`
and `append_jsonl` refuse canonical publication. Non-record events cannot carry
record/artifact operations: a maintenance label cannot authorize substantive
work. Hooks can inspect or request the narrow snapshot event; they cannot
authorize phases, reopen complete runs or integrate exegesis.

An OS file lock covers load → base check → proposal → gates → journal → publish
→ consolidation. It is released by the OS when a process ends, and is not
stolen merely because it is old. Every supplied mutation requires an expected
revision. Writer/process/event identity is retained in the journal/history;
writer invocations are serialized or rejected. A stale proposal must be rebuilt
from the new base. Arbitrary filesystem editors are outside this trust boundary;
the validator detects mirror and artifact drift rather than claiming OS ACL
immutability.

Each successful logical mutation gets one revision, including registry-only
changes and batches. `versions/<revision>/bundle.json` retains the complete
canonical configuration. `HEAD.json` identifies its revision/digest. State,
manifest, registries, controls and delivered artifacts are validated mirrors of
that configuration, not separate competing authorities. Consumers must load
through the service/validator; reading `state.json` alone does not establish
integrity or eligibility.

Before effects, a journal retains before/after images, their digests, changed
records/paths, writer and consolidation identity. A prepared mutation without
`COMMITTED.json` is explicit pending reconciliation, independently of whether
the state mirror was written. Normal dependent commands refuse it. A retry
cannot erase it. `recover.py --tx ID` validates recovery images and continuity
before roll-forward, records recovery, and can be retried after another failure.
Recovery does not redo exegetical analysis. Every necessary history/version/
profile/journal artifact is validated; missing or corrupt history cannot be
ignored. Power-loss durability of directory metadata and network filesystems
is outside the local fault-injection demonstrations.

## Structural validation and contracts

`structure.py` is mandatory and dependency-free. It supports the explicitly
declared JSON Schema vocabulary used here: types, required fields, enums/const,
additional properties, collection and numeric bounds, uniqueness, local refs,
anyOf and relevant formats. Unsupported assertions, missing schemas and corrupt
contracts reject approval. It is not a general implementation of every JSON
Schema feature. Optional jsonschema availability never changes approval scope.

Every run and revision binds a contract profile including methodology, runtime,
schemas, hooks, configuration, specialized agents and trust keys. Recoverable
contract bytes are stored as flat content-addressed blobs, avoiding Windows path
length limits. Format version, package version, state revision and profile ID
remain separate namespaces. Old configurations are validated with their stored
schemas. Current material contract drift blocks dependent operations until an
explicit `ADOPT_CONTRACT` with human receipt, old/new profile identity, reason,
compatibility and affected references. Required review is operationally pending.
Trust rotation is authorized with the previous profile's key, never merely with
the proposed replacement key. Declared affected contract references propagate
through the dependency graph, including sources without pre-existing controls
and dependent publications.

## Human origin boundary

Free-form `--user-signal` is insufficient and rejected. Human gates consume a
signed export linking the actual message, source reference, message hash, human
role, explicit grant/deny/ambiguity, run, event, phase, base revision, search
cycle and scope. The full signed message remains recoverable in the canonical
authorization event. Replay, mismatch, denial, unknown key and signature damage
are rejected before effects.

`runtime/human-trust.json` contains public keys only. Production starts with no
keys and fails closed. An operator must provision an exporter that authenticates
humans and keeps its private key outside the workspace and agent control before
new runs can pass human gates. This repository implements/verifies the export
contract; it does not ship or claim to have demonstrated that external exporter.
The private key in `runtime/tests/fixtures` is explicitly a public test fixture,
never a production credential. Tests demonstrate the verifier under a simulated
trust boundary, not end-to-end authentication of a real person.

## Operational declarations, obligations and eligibility

Controls are separate canonical objects bound to the exact record hash. Material
decisions/claims require focal object, producer/origin, purpose, competent
procedure, recoverable procedure reference, evidence-use bindings and limits.
The principal supplies these judgments; the runtime checks their declarations
and relationships, not whether the interpretation is academically true.

New adopted decisions, promotions and same-status substantive replacements are
gated by synthesis/audit mode, search cycle and competent procedure. Claims
cannot bypass this by directly publishing a new current conclusion during
search. Phase competence considers purpose/procedure/scope and status; it is not
a rigid phase × topic matrix. Preliminary descriptions may discuss another
discipline without performing its reserved adjudication. Full textual,
linguistic, rhetorical and intertextual procedures have declared competencies.
Previously adopted results remain present during complementary research.
Preliminary premises require an explicit descriptive decision-use declaration
and carry an automatic restriction into publication.

Material issues require individual grounded disposition before relevant close.
Resolution, calibrated closure and transport preserve their operational limits;
transport declares its responsible phase. Blocking links cannot silently
disappear. Candidate materiality and outcome must be grounded; untested or
in-progress labels cannot become completion, and a low-risk effect-test reference
must be available. Captured recovery batches preserve the preselection unit
inventory. Every unit belongs to its immutable batch and receives a candidate,
consolidation/equivalence, irrelevance or limitation destination. Candidates must
be reconciled to that captured universe. The agent/retrieval process remains
responsible for faithfully capturing what was recovered; this is not universal
manuscript exhaustiveness or automatic philological extraction.

External research questions have stable phase/cycle identities and maps.
Renaming status or deleting a known position/family cannot erase obligations.
Representation requires recoverable references; exceptional dispositions and
search actions require specific grounds. A limited closure carries restrictions.
Academic pertinence and discriminating sufficiency remain agent judgments.
Context questions stay nonmaterial and disposed, with immutable kind. New
material external obligations enter the current search. Evidence binds its
question; question/coverage limits and changes reach dependents and mediators.

Provenance follows source→captured observation→decision→claim, including indirect
mediators. IDs, location, focal object, captured bytes/hash, access, evidence
status and declared use must agree. Metadata-only sources can support metadata
or explicit mediation, not simulated direct access. Problematic evidence and
partial access require treatment/limits. Empty intermediate decisions cannot
substitute for a material foundation. Qualified claims have explicit restrictions.

Dependency edges include forward/reverse decision links, source/evidence changes,
mediators, issues and publications. Changes to records or material controls mark
only registered dependents pending review, transitively. Their content is not
declared false, but it is ineligible as current foundation until reevaluation
binds the affected configuration and records maintain/reformulate/qualify/withdraw.
Review bindings are runtime-owned; a caller cannot clear them by relabeling.
Independent results remain preserved.

## Closure, publication and recovery bridges

Complete blocks substantive mutation. `BEGIN_REVIEW` requires a human receipt
bound to its base configuration, declared scope/phase and necessary research.
It can also initiate a local earlier-phase review during authorized active
synthesis. The old configuration stays immutable. Changes remain within targets
and registered dependents; new material results bind that scope. `END_REVIEW`
validates affected and newly created obligations before returning to the saved
active context, preserving independent open work. Returning to complete requires
global final eligibility. A Gating review cannot skip late focal candidates.
Transport obligations become due at the responsible phase and require a new
captured reassessment. Incorporated auxiliary proposals are immutable; a new
proposal uses a new identity. Administrative snapshots/checkpoints remain possible.

`publish.py` stores the delivered bytes/hash and binds current material results
to their origin configuration and operational declarations. Limits are gathered
through intermediate foundations. Current publication is ineligible when affected
grounds enter review; historical bytes remain stored. Silent external edits are
detected. The runtime does not compare semantic fidelity of every prose sentence:
that remains the principal's responsibility. `deliver.py` resolves eligibility
of the registered artifact; external-interface receipt is a separate integration
contract and was not demonstrated here.

Checkpoints/snapshots refer to their represented historical revision/digest,
material IDs, pending reviews, authorization conditions and profile. `CP-001` is
resolved by selecting supported adopted status. A historical bridge is compared
to its own version, not the current state. `resume.py` can reconstruct a bridge
from validated canonical versions without rerunning analysis. Reserved bridge
namespaces cannot be forged through generic artifact batches.

## Evaluation scope

Run `python -B runtime/scripts/run_checks.py`. It compiles without bytecode,
validates the supported schema vocabulary and package checksums, checks routing
references/catalog identity, then runs isolated mechanical/adversarial scenarios.
`evals/runtime-procedures.json` maps applicable portions of T1–T27 to actually
executed scenarios. Reports preserve test identity, procedure, configuration,
results and limitations. Unexecuted academic portions remain manual-required;
no overall Tn approval is invented. No comparative superiority or full exegetical
correctness is claimed from this runtime suite.

The backup path above is a historical engineering reference, not an installation dependency.

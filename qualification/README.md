# Host Fidelity & Adversarial Qualification Lab

Independent of any paid model account. Run `python -B -m unittest discover -s tests -v`; on the declared Windows CPython 3.14.0 profile, run `python -B tests/native_recovery_lab.py`. The original distribution stays byte-identical. These are synthetic mechanical tests, not an academic evaluation or host execution.

| Contract | Evidence / test | Boundary |
|---|---|---|
| Exact operation / single consumption | native_gate_smoke.py; test_offline_qualification.py | simulated grant, not verified human provenance |
| Scope type identity (CQ-06, #4) | scope_patch.py; test_qualification_lab.py; native_recovery_lab.py | source-hash-bound unqualified proposal; baseline behavior witness |
| Interrupted canonical grant | native_recovery_lab.py | injected OSError after prepared journal, not process kill or power loss |
| Journal recovery and stale replay | native_recovery_lab.py | fault stages in frozen engine; no automatic recovery |
| Evidence retention / source limitations | evidence_fidelity.py; test_qualification_lab.py | exact synthetic record comparison, not meaning or adequacy |
| Host lifecycle and no implicit authorization | test_claude_adapter.py | simulated hook payloads, not authenticated host |
| Phase/academic fidelity | live protocol below | not executed |

## CQ-06 candidate proposal

The frozen human.py compares Python dictionaries, permitting numeric aliases in a free-form operation scope. BEGIN_REVIEW requires a boolean research_required in the actual scope; the manifestation schema is looser. A native witness exercises boolean true versus integer 1 in a disposable run; no conclusion about a different semantic operation or exploit follows. The proposed single comparison uses the existing canonical JSON serializer to distinguish types, numeric representation and nested values while ignoring object-key order. Tests execute a modified source image in memory only, guarded by the original file SHA-256. This deliberately does not create a distributable factory, modify historical runs, regenerate HARD1/DIST1, or change human authority rules. Promotion requires original build harness recovery, contract/profile review and new candidate qualification.

## Comparative host protocol (not run)

Use identical synthetic input and isolated fresh runs, pinned host/model versions and explicit operator decisions. Capture the same registry fields before and after manual/automatic compaction: IDs, literal recovered evidence, source access, material alternatives, unresolved issues, phase/mode, gate and restrictions. Run the comparator only on comparable frozen inventory snapshots. Any addition or change is flagged for human review; a legitimate new search must be recorded separately. Compare actual source-access evidence and academic reasoning with human review; an exact inventory match cannot establish correctness. Record failures and unknowns; never manufacture a grant or substitute a summary for evidence. Stop at all gates in the read-only Claude preview. The live trial remains blocked until a supported authenticated CLI is available.

## CI and limitations

The native laboratory calls the original runtime's fault-injection parameter; it explicitly distinguishes a pending transaction, a pre-intent failure and a committed operation whose response was lost. It verifies recovered identity, ledger stability, explicit resume, and rejection of stale revision. It does not test physical power-loss durability, concurrent hostile writers, every possible error path or model behavior. Consult actual CI logs before accepting a result.

## Verified baseline and follow-up

Commit `bfd5e1d` completed both push and PR Actions successfully ([Windows recovery evidence](https://github.com/GeralWemerson/precision-framework/actions/runs/51813955955)): 47 unittest cases, 46 passed and one expected failure; all ten injected interruption points passed, and the native BEGIN_REVIEW witness confirmed the boolean/integer binding mismatch. This establishes reachability of the representation mismatch, not an authorization bypass or malicious origin. The follow-up revision strengthens the native fixture with nonempty evidence, source-access restrictions, exact captured bytes and an open issue; it compares baseline acceptance with strict-proposal rejection in the same engine path before journal creation. These new checks require their own CI result. The proposal remains process-local and unqualified; historical profiles and the public factory are unchanged.

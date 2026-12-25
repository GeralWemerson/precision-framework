"""Offline qualification of unchanged runtime contracts. No real user messages or runs."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "factory"
SCRIPTS = ROOT / "runtime/scripts"


class NativeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(SCRIPTS))
        try:
            import human
            import observation
            cls.human = human
            cls.observation = observation
        except BaseException:
            sys.path.remove(str(SCRIPTS))
            raise

    @classmethod
    def tearDownClass(cls):
        sys.path.remove(str(SCRIPTS))

    def setUp(self):
        self.expected = {"run_id": "synthetic-run", "event": "AUTHORIZE_SYNTHESIS",
                         "phase": "phase-1", "base_revision": 5,
                         "cycle_id": "synthetic-cycle", "scope": {}}
        message = "SYNTHETIC FIXTURE ONLY: explicit authorization for current synthesis"
        self.record = {"id": "synthetic-id", "source_ref": "fixture://message/001",
                       "human_role": "user", "message": message,
                       "message_sha256": hashlib.sha256(message.encode()).hexdigest(),
                       "decision": "grant", "operation": copy.deepcopy(self.expected)}

    def verify(self, record=None, ids=(), sources=()):
        return self.human.verify_authorization(ROOT, self.record if record is None else record,
                                               self.expected, set(ids), set(sources))

    def test_mechanical_acceptance_of_simulated_grant_not_origin_proof(self):
        self.assertEqual(self.verify(), self.record)

    def test_nongrants_rejected(self):
        for value in ("deny", "ambiguous", "revoked"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.verify(dict(self.record, decision=value))

    def test_nonuser_role_rejected(self):
        for role in ("assistant", "auxiliary"):
            with self.subTest(role=role), self.assertRaises(ValueError):
                self.verify(dict(self.record, human_role=role))

    def test_replay_same_id_rejected(self):
        with self.assertRaises(ValueError):
            self.verify(ids={"synthetic-id"})

    def test_replay_source_even_with_different_id_rejected(self):
        with self.assertRaises(ValueError):
            self.verify(dict(self.record, id="different"), sources={"fixture://message/001"})

    def test_operation_bindings_rejected_individually(self):
        for key, value in {"run_id": "other", "event": "AUTHORIZE_NEXT_PHASE",
                           "phase": "phase-2", "base_revision": 4,
                           "cycle_id": "other", "scope": {"extra": "value"}}.items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                record = copy.deepcopy(self.record)
                record["operation"][key] = value
                self.verify(record)

    def test_tampered_message_rejected(self):
        with self.assertRaises(ValueError):
            self.verify(dict(self.record, message="altered"))

    def test_blank_message_and_ref_rejected(self):
        with self.assertRaises(ValueError):
            self.verify(dict(self.record, source_ref=" "))
        with self.assertRaises(ValueError):
            self.verify(dict(self.record, message=" ",
                             message_sha256=hashlib.sha256(b" ").hexdigest()))

    def test_extra_or_missing_manifestation_fields_rejected(self):
        with self.assertRaises(ValueError):
            self.verify(dict(self.record, origin="invented"))
        for key in self.record:
            record = dict(self.record)
            del record[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify(record)

    @unittest.expectedFailure
    def test_strict_nested_scope_type_identity_known_frozen_gap(self):
        # Python equality aliases True and 1 inside dicts. The free-form scope
        # schema permits both. This test captures the stricter desired invariant;
        # it is not a claim of an exploitable event or a repair of the frozen core.
        self.expected["scope"] = {"flag": True}
        record = copy.deepcopy(self.record)
        record["operation"]["scope"] = {"flag": 1}
        with self.assertRaises(ValueError):
            self.verify(record)

    def observation_fixture(self, root, state_revision=5, pending=False):
        run = root / "runs" / "synthetic"
        journal = run / "journal"
        journal.mkdir(parents=True)
        (run / "HEAD.json").write_text('{"revision":5}', encoding="utf-8")
        (run / "state.json").write_text(json.dumps({"revision": state_revision,
            "run_id": "synthetic", "phase": "phase-1", "mode": "awaiting-synthesis-authorization"}), encoding="utf-8")
        if pending:
            (journal / "pending-fixture").mkdir()
        return run

    def assert_no_readiness(self, report):
        self.assertEqual(report["operational"]["canonical"], "NOT-VALIDATED")
        self.assertFalse(report["operational"]["can_continue"])
        self.assertFalse(report["operational"]["load_completed"])

    def test_matching_metadata_never_establishes_readiness(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = self.observation_fixture(root)
            before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            report = self.observation.observe(root, run)
            self.assert_no_readiness(report)
            self.assertEqual(report["status"], "observed-not-validated")
            after = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            self.assertEqual(before, after)

    def test_revision_mismatch_never_establishes_readiness(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = self.observation.observe(root, self.observation_fixture(root, 4))
            self.assert_no_readiness(report)
            self.assertEqual(report["status"], "observation-error")
            self.assertTrue(any(d.get("error_code") == "METADATA_REVISION_MISMATCH" for d in report["diagnostics"]))

    def test_pending_journal_requires_diagnosis(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = self.observation.observe(root, self.observation_fixture(root, pending=True))
            self.assert_no_readiness(report)
            self.assertEqual(report["operational"]["state"], "PENDING-RECOVERY-OBSERVED")

    def test_outside_installation_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                self.observation.observe(root / "installation", root / "other")


if __name__ == "__main__":
    unittest.main()

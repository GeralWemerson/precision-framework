"""Offline proposal and fixture evaluator tests; not a qualified factory or model benchmark."""
import copy
import hashlib
import importlib.util
from pathlib import Path
import sys
import types
import unittest

ROOT = Path(__file__).resolve().parents[1]
FACTORY = ROOT / "factory"
QUAL = ROOT / "qualification"


def load(name):
    spec = importlib.util.spec_from_file_location(name, QUAL / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


patch = load("scope_patch")
fidelity = load("evidence_fidelity")


class ScopeProposalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = str(FACTORY / "runtime/scripts")
        sys.path.insert(0, path)
        cls.addClassCleanup(sys.path.remove, path)
        cls.baseline = (FACTORY / "runtime/scripts/human.py").read_bytes()
        cls.candidate = types.ModuleType("precision_scope_proposal")
        exec(compile(patch.proposal(cls.baseline), "<unqualified scope proposal>", "exec"),
             cls.candidate.__dict__)

    def record(self, scope):
        operation = {"run_id": "fixture-run", "event": "BEGIN_REVIEW", "phase": "gating",
                     "base_revision": 1, "cycle_id": "fixture-cycle",
                     "scope": copy.deepcopy(scope)}
        message = "SYNTHETIC FIXTURE ONLY"
        return operation, {"id": "fixture-id", "source_ref": "fixture://prompt/1",
                           "human_role": "user", "message": message,
                           "message_sha256": hashlib.sha256(message.encode()).hexdigest(),
                           "decision": "grant", "operation": copy.deepcopy(operation)}

    def verify(self, record, expected, ids=(), refs=()):
        return self.candidate.verify_authorization(FACTORY, record, expected, set(ids), set(refs))

    def test_proposal_does_not_change_original_bytes(self):
        self.assertEqual((FACTORY / "runtime/scripts/human.py").read_bytes(), self.baseline)
        self.assertEqual(hashlib.sha256(self.baseline).hexdigest(), patch.BASE_SHA256)
        self.assertNotEqual(patch.proposal(self.baseline), self.baseline)
        with self.assertRaises(ValueError):
            patch.proposal(self.baseline + b"\n")

    def test_exact_typed_scope_and_object_order(self):
        expected, record = self.record({"phase": "gating", "targets": ["question:q"],
                                        "research_required": True})
        record["operation"]["scope"] = dict(reversed(list(expected["scope"].items())))
        self.assertEqual(self.verify(record, expected), record)

    def test_boolean_numeric_aliases_rejected_recursively(self):
        for left, right in ((True, 1), (False, 0), (1, 1.0), (0.0, -0.0),
                            ({"nested": [True]}, {"nested": [1]})):
            with self.subTest(left=left, right=right):
                expected, record = self.record({"value": left})
                record["operation"]["scope"]["value"] = right
                with self.assertRaisesRegex(ValueError, "operation/base/scope mismatch"):
                    self.verify(record, expected)

    def test_replay_and_non_grant_still_rejected(self):
        expected, record = self.record({})
        for kwargs in ({"ids": {"fixture-id"}}, {"refs": {"fixture://prompt/1"}}):
            with self.assertRaises(ValueError):
                self.verify(record, expected, **kwargs)
        for decision in ("deny", "ambiguous", "revoked"):
            with self.assertRaises(ValueError):
                self.verify(dict(record, decision=decision), expected)

    def test_message_integrity_and_binding_still_rejected(self):
        expected, record = self.record({})
        with self.assertRaises(ValueError):
            self.verify(dict(record, message="changed"), expected)
        record["operation"]["base_revision"] = 2
        with self.assertRaises(ValueError):
            self.verify(record, expected)


class FidelityFixtureTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            {"id": "fixture-a", "class": "DATA", "access": "direct", "text": "reading A"},
            {"id": "fixture-b", "class": "HYPOTHESIS", "access": "mediated", "text": "reading B",
             "limitations": ["synthetic incomplete access"], "unresolved": True},
        ]

    def test_reordered_records_and_keys_preserved(self):
        after = [dict(reversed(list(row.items()))) for row in reversed(self.records)]
        self.assertTrue(fidelity.compare(self.records, after)["exact_match"])

    def test_loss_in_compaction_fixture_detected(self):
        self.assertEqual(fidelity.compare(self.records, self.records[:1])["missing"], ["fixture-b"])

    def test_source_limitation_and_epistemic_class_changes_detected(self):
        for key, value in (("access", "direct"), ("class", "CONCLUSION"), ("limitations", []),
                           ("unresolved", False)):
            with self.subTest(key=key):
                after = copy.deepcopy(self.records)
                after[1][key] = value
                self.assertEqual(fidelity.compare(self.records, after)["changed"], ["fixture-b"])

    def test_unsupported_addition_detected(self):
        after = self.records + [{"id": "fabricated", "text": "not in baseline"}]
        self.assertEqual(fidelity.compare(self.records, after)["added"], ["fabricated"])

    def test_duplicate_or_missing_identity_refused(self):
        for invalid in (self.records + [self.records[0]], [{}]):
            with self.assertRaises(ValueError):
                fidelity.inventory(invalid)

    def test_nonfinite_value_refused(self):
        with self.assertRaises(ValueError):
            fidelity.inventory([{"id": "fixture", "value": float("nan")}])


if __name__ == "__main__":
    unittest.main()

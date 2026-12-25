"""Independent static checks; never import/execute frozen runtime code."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "factory"
DIST_FIELDS = ("format", "distribution_version", "runtime_source", "source_provenance", "runtime_compatibility", "supported_environment", "inventory", "inventory_sha256")
CAND_FIELDS = ("version", "profile_id", "files", "supported_environment", "test_inputs_sha256")


def read(path):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError(f"Duplicate key: {k}")
            result[k] = v
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def inventory(root):
    result = {}
    for p in root.rglob("*"):
        name = p.relative_to(root).as_posix()
        if name == "DISTRIBUTION_IDENTITY.json":
            continue
        if p.is_symlink():
            raise ValueError(f"Unexpected symlink: {name}")
        if p.is_dir():
            result[name] = {"type": "directory", "bytes": 0, "sha256": None}
        elif p.is_file():
            raw = p.read_bytes()
            result[name] = {"type": "file", "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        else:
            raise ValueError(f"Unexpected special file: {name}")
    return result


def verify_inventory(root):
    expected = read(root / "DISTRIBUTION_IDENTITY.json")["inventory"]
    actual = inventory(root)
    if expected != actual:
        raise ValueError(f"Inventory mismatch: missing={sorted(expected.keys()-actual.keys())}, extra={sorted(actual.keys()-expected.keys())}, changed={sorted(k for k in actual.keys() & expected.keys() if actual[k] != expected[k])}")


class StaticChecks(unittest.TestCase):
    def test_exact_inventory(self):
        verify_inventory(ROOT)

    def test_distribution_binding(self):
        d = read(ROOT / "DISTRIBUTION_IDENTITY.json")
        self.assertEqual(d["inventory_sha256"], digest(d["inventory"]))
        self.assertEqual(d["distribution_id"], "DIST1-" + digest({k: d[k] for k in DIST_FIELDS}))

    def test_candidate_binding(self):
        c = read(ROOT / "CANDIDATE_IDENTITY.json")
        self.assertEqual(c["candidate_id"], "HARD1-" + digest({k: c[k] for k in CAND_FIELDS}))
        for name, row in c["files"].items():
            with self.subTest(path=name):
                raw = (ROOT / name).read_bytes()
                self.assertEqual(row["bytes"], len(raw))
                self.assertEqual(row["sha256"], hashlib.sha256(raw).hexdigest())

    def test_catalog(self):
        c = read(ROOT / "CANDIDATE_IDENTITY.json")
        catalog = read(ROOT / "CHECKSUMS.json")
        self.assertEqual(catalog["algorithm"], "sha256")
        self.assertEqual(catalog["package_version"], c["version"])
        rows = catalog["files"]
        self.assertEqual(len(rows), len({row["path"] for row in rows}))
        for row in rows:
            self.assertEqual(row["sha256"], c["files"][row["path"]]["sha256"])
            self.assertEqual(row["bytes"], c["files"][row["path"]]["bytes"])

    def test_python_syntax(self):
        for p in ROOT.rglob("*.py"):
            with self.subTest(path=p.name):
                compile(p.read_bytes(), str(p), "exec")

    def test_json_parsing(self):
        for p in ROOT.rglob("*.json"):
            with self.subTest(path=p.name):
                read(p)

    def test_factory_declarations(self):
        f = read(ROOT / "FACTORY_STATE.json")
        for key in ("runs_included", "authority_included", "canonical_state_included", "history_included", "secrets_included"):
            self.assertIs(f[key], False)
        for name in ("runs", ".r-authority", "deliveries"):
            self.assertFalse((ROOT / name).exists())

    def test_modified_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp) / "factory"
            shutil.copytree(ROOT, clone)
            p = clone / "README.md"
            p.write_bytes(p.read_bytes() + b"\nmodified")
            with self.assertRaises(ValueError):
                verify_inventory(clone)

    def test_extra_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp) / "factory"
            shutil.copytree(ROOT, clone)
            (clone / "unexpected.txt").write_text("extra")
            with self.assertRaises(ValueError):
                verify_inventory(clone)

    def test_missing_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp) / "factory"
            shutil.copytree(ROOT, clone)
            (clone / "README.md").unlink()
            with self.assertRaises(ValueError):
                verify_inventory(clone)


if __name__ == "__main__":
    unittest.main()

"""Mechanical comparison of synthetic evidence inventories, not academic adjudication."""
import hashlib
import json


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def inventory(records):
    rows = {}
    for row in records:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip():
            raise ValueError("Each record needs a stable nonempty id")
        if row["id"] in rows:
            raise ValueError("Duplicate evidence id")
        rows[row["id"]] = hashlib.sha256(canonical(row)).hexdigest()
    return rows


def compare(before, after):
    a, b = inventory(before), inventory(after)
    missing = sorted(a.keys() - b.keys())
    added = sorted(b.keys() - a.keys())
    changed = sorted(k for k in a.keys() & b.keys() if a[k] != b[k])
    return {"missing": missing, "added": added, "changed": changed,
            "exact_match": not (missing or added or changed)}

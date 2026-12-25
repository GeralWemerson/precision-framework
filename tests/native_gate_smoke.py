"""Disposable Windows native CLI smoke: simulated grants, never real authorization."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FACTORY = ROOT / "factory"
RUN_ID = "synthetic-gate-ci"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def execute(cwd, script, *args, payload=None, error=None):
    result = subprocess.run(
        [sys.executable, "-B", str(script), *map(str, args)],
        cwd=cwd, input=None if payload is None else json.dumps(payload),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8",
        timeout=180, check=False,
    )
    if error is None:
        require(result.returncode == 0,
                f"{script} failed: {result.returncode} {result.stderr[-2000:]}")
        return result.stdout.strip()
    require(result.returncode == 2 and error in result.stderr,
            f"{script} unexpected rejection: {result.returncode} {result.stderr[-2000:]}")
    return result.stderr


def scenario(installation):
    run = installation / "runs" / RUN_ID
    scriptdir = installation / "runtime/scripts"
    selector = ["--run", run]

    def bundle():
        head = json.loads((run / "HEAD.json").read_text(encoding="utf-8"))
        result = json.loads((run / "versions" / str(head["revision"]) /
                             "bundle.json").read_text(encoding="utf-8"))
        require(head["revision"] == result["state"]["revision"], "revision disagreement")
        return result

    def cli(name, *args, **kwargs):
        return execute(installation, scriptdir / name, *args, **kwargs)

    def transition(event, *args, payload=None, error=None, revision=None):
        before = bundle()
        rev = before["state"]["revision"] if revision is None else revision
        head_bytes = (run / "HEAD.json").read_bytes()
        value = cli("transition.py", event, *selector, "--expected-revision", rev,
                    *args, payload=payload, error=error)
        if error is not None:
            require((run / "HEAD.json").read_bytes() == head_bytes and bundle() == before,
                    "rejected command changed canonical version")
        else:
            require(json.loads(value)["revision"] == before["state"]["revision"] + 1,
                    "unexpected revision after transition")
        return bundle()

    def resume():
        result = json.loads(cli("resume.py", *selector))
        require(result["status"] == "canonical-bridge-reconstructed",
                "resume did not reconstruct bridge")
        require(result["authorization_inferred"] is False, "resume inferred authorization")
        return result

    def close_synthetic_search(number):
        state = bundle()["state"]
        require(state["mode"] == "search", "not in search")
        question = {
            "id": f"fixture-question-{number}",
            "question": "SYNTHETIC ONLY: mechanical lifecycle test; no academic claim",
            "phase": state["phase"], "cycle_id": state["search_cycle_id"],
            "materiality": "non-material", "status": "closed", "coverage_ids": [],
            "kind": "context",
            "disposition": {"kind": "non-pertinent",
                            "reason": "Synthetic context fixture; no real source or evidence asserted",
                            "restrictions": ["No academic adequacy claim"]}
        }
        cli("record.py", "question", *selector,
            "--expected-revision", state["revision"], payload=question)
        result = transition("SEARCH_COMPLETE")
        require(result["state"]["mode"] == "awaiting-synthesis-authorization",
                "search completion bypassed gate")
        require(result["state"]["awaiting_authorization"] is True, "missing gate")
        return result

    def synthetic_manifestation(state, suffix, source):
        message = "SYNTHETIC TEST ONLY — simulated user grant for current gate"
        return {"id": f"fixture-auth-{suffix}", "source_ref": source, "human_role": "user",
                "message": message, "message_sha256": hashlib.sha256(message.encode()).hexdigest(),
                "decision": "grant", "operation": {
                    "run_id": state["run_id"], "event": "AUTHORIZE_SYNTHESIS",
                    "phase": state["phase"], "base_revision": state["revision"],
                    "cycle_id": state["search_cycle_id"], "scope": {}}}

    cli("init_run.py", "SYNTHETIC FIXTURE ONLY", "--run-id", RUN_ID)
    require(bundle()["state"]["revision"] == 0, "unexpected genesis")
    resume()
    transition("SET_RESEARCH_REQUIRED", "--research-required", "true")
    transition("AUTHORIZE_SYNTHESIS", "--user-signal", "SYNTHETIC", error="--user-signal lacks")
    gate = close_synthetic_search(1)
    state = gate["state"]
    auth = synthetic_manifestation(state, "1", "fixture://gate/message/1")
    transition("AUTHORIZE_SYNTHESIS", "--authorization-json", "-",
               payload=dict(auth, decision="deny"), error="not granted")
    wrong = copy.deepcopy(auth)
    wrong["operation"]["cycle_id"] = "not-current"
    transition("AUTHORIZE_SYNTHESIS", "--authorization-json", "-", payload=wrong,
               error="operation/base/scope mismatch")
    transition("AUTHORIZE_SYNTHESIS", "--authorization-json", "-", payload=auth,
               revision=state["revision"] - 1, error="Stale canonical base revision")
    after = transition("AUTHORIZE_SYNTHESIS", "--authorization-json", "-", payload=auth)
    require(after["state"]["mode"] == "synthesis" and not after["state"]["awaiting_authorization"],
            "valid simulated grant did not release gate")
    require(after["registries"]["authorizations"] == [
        {"id": auth["id"], "manifestation": auth, "consumed_by": after["state"]["last_mutation_id"]}],
        "grant was not consumed with transition")
    resume()

    transition("REQUIRE_COMPLEMENTARY_SEARCH", "--reason", "synthetic second cycle")
    gate2 = close_synthetic_search(2)
    require(gate2["state"]["search_cycle_id"] != state["search_cycle_id"], "cycle not renewed")
    replay = synthetic_manifestation(gate2["state"], "new-id", auth["source_ref"])
    transition("AUTHORIZE_SYNTHESIS", "--authorization-json", "-", payload=replay,
               error="Human manifestation already consumed")
    require(len(bundle()["registries"]["authorizations"]) == 1, "replay changed ledger")
    resume()
    print("PASS: native gate, denied/wrong/stale bindings, atomic consumption, replay rejection; synthetic only")


def main():
    require(sys.platform == "win32" and sys.version_info[:3] == (3, 14, 0),
            "Use native declared Windows CPython 3.14.0 profile")
    identity = json.loads((FACTORY / "DISTRIBUTION_IDENTITY.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="precision-ci-gate-") as temp:
        install = Path(temp) / "factory"
        execute(ROOT, FACTORY / "distribution/install.py",
                "--source-dir", FACTORY, "--target", install,
                "--expect-id", identity["distribution_id"])
        scenario(install)


if __name__ == "__main__":
    main()

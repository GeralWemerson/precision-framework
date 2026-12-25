"""Native failure-injection lab on a disposable verified installation only."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile

from native_gate_smoke import ROOT, FACTORY, RUN_ID, execute, require, scenario


def lab(install):
    # The preceding smoke prepares a second pending synthesis gate, with a
    # consumed first authorization. It is an explicitly synthetic run.
    scenario(install)
    run = install / "runs" / RUN_ID
    scripts = install / "runtime/scripts"
    sys.path.insert(0, str(scripts))
    import engine

    def cli(name, *args, **kwargs):
        return execute(install, scripts / name, *args, **kwargs)

    def load():
        with engine.locked(run):
            return engine.load_current(install, run)

    def resume():
        result = json.loads(cli("resume.py", "--run", run))
        require(result["authorization_inferred"] is False, "resume inferred grant")
        return result

    def authorization(state, event, scope, suffix):
        message = "SYNTHETIC FAULT INJECTION ONLY"
        return {"id": f"fixture-recovery-{suffix}", "source_ref": f"fixture://recovery/{suffix}",
                "human_role": "user", "message": message,
                "message_sha256": hashlib.sha256(message.encode()).hexdigest(),
                "decision": "grant", "operation": {"run_id": state["run_id"],
                    "event": event, "phase": state["phase"], "base_revision": state["revision"],
                    "cycle_id": state["search_cycle_id"], "scope": copy.deepcopy(scope)}}

    def exercise(event, args, fault):
        before = load()
        rev = before["state"]["revision"]
        head = (run / "HEAD.json").read_bytes()
        try:
            engine.mutate(install, run, rev, event=event, arguments=args, failure=fault)
        except OSError as exc:
            require(str(exc) == "Injected canonical fault: " + fault, "unexpected I/O failure")
        else:
            raise AssertionError("fault was not injected: " + fault)
        pending = engine.pending(run)
        if fault == "before_prepare":
            require(not pending and (run / "HEAD.json").read_bytes() == head,
                    "pre-prepare fault changed HEAD or created intent")
            require(load() == before, "pre-prepare fault changed canonical bundle")
            return before
        if fault == "committed":
            require(not pending, "committed fault left pending journal")
            result = load()
            require(result["state"]["revision"] == rev + 1, "lost committed revision")
        else:
            require(len(pending) == 1, "expected one pending journal")
            tx = pending[0].name
            cli("resume.py", "--run", run, error="Pending canonical mutation")
            cli("recover.py", "--run", run, "--tx", tx)
            result = load()
            require(not engine.pending(run), "recovery left pending journal")
            require(result["state"]["revision"] == rev + 1, "incorrect recovered revision")
            require(result["state"]["last_mutation_id"] == tx, "recovery replaced mutation identity")
        resume()
        try:
            engine.mutate(install, run, rev, event=event, arguments=args)
        except ValueError as exc:
            require("Stale canonical base revision" in str(exc), "unexpected replay rejection")
        else:
            raise AssertionError("stale replay accepted")
        require(load() == result, "replay changed recovered bundle")
        return result

    state = load()["state"]
    require(state["mode"] == "awaiting-synthesis-authorization", "expected synthetic gate")
    auth = authorization(state, "AUTHORIZE_SYNTHESIS", {}, "atomic")
    result = exercise("AUTHORIZE_SYNTHESIS", {"authorization": auth}, "prepared")
    matches = [r for r in result["registries"]["authorizations"] if r["id"] == auth["id"]]
    require(matches == [{"id": auth["id"], "manifestation": auth,
                         "consumed_by": result["state"]["last_mutation_id"]}], "lost or repeated grant")
    require(result["state"]["mode"] == "synthesis", "recovered gate not released")
    print("PASS: interrupted synthetic grant recovered and consumed exactly once", flush=True)

    for fault in ("before_prepare", "contract", "version", "registry", "controls",
                  "state", "mirrors", "head", "committed"):
        before = load()
        result = exercise("checkpoint", {"summary": "synthetic orientation only",
                                         "next_step": "no academic work"}, fault)
        for key in ("authorizations", "questions", "evidence", "sources", "issues"):
            require(before["registries"][key] == result["registries"][key],
                    "checkpoint changed preserved registry: " + key)
        require(before["state"]["mode"] == result["state"]["mode"], "checkpoint changed gate/mode")
        print("PASS: checkpoint fault " + fault, flush=True)

    # Reachability witness for CQ-06: actual BEGIN_REVIEW requires a boolean
    # scope, but the frozen manifestation compares equal to integer 1.
    # This intentionally documents baseline acceptance, not a qualified fix.
    state = load()["state"]
    scope = {"phase": "gating", "targets": ["question:fixture-question-1"],
             "research_required": True}
    record = authorization(state, "BEGIN_REVIEW", scope, "typed-scope")
    record["operation"]["scope"]["research_required"] = 1
    result = engine.mutate(install, run, state["revision"], event="BEGIN_REVIEW",
                           arguments={"scope": scope, "authorization": record})
    require(result["registries"]["reviews"][-1]["scope"]["research_required"] is True,
            "review scope not boolean")
    require(type(result["registries"]["authorizations"][-1]["manifestation"]
                 ["operation"]["scope"]["research_required"]) is int,
            "manifestation was not the numeric witness")
    resume()
    print("KNOWN GAP: BEGIN_REVIEW accepted numeric manifestation for boolean scope; "
          "no claim of different semantic action or malicious origin", flush=True)


def main():
    require(sys.platform == "win32" and sys.version_info[:3] == (3, 14, 0),
            "Use declared Windows CPython 3.14.0")
    identity = json.loads((FACTORY / "DISTRIBUTION_IDENTITY.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="precision-ci-recovery-") as temp:
        install = Path(temp) / "factory"
        execute(ROOT, FACTORY / "distribution/install.py", "--source-dir", FACTORY,
                "--target", install, "--expect-id", identity["distribution_id"])
        lab(install)


if __name__ == "__main__":
    main()

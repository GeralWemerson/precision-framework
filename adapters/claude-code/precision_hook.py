"""Host-specific, bounded reminder. No run access, writes or authority."""
import json
import sys

LIMIT = 65536
REMINDER = (
    "PRECISION: NOT VALIDATED. Lifecycle reminders do not inspect run state, "
    "grant authority, create checkpoints or establish readiness. Coordinate one "
    "explicit resume.py in the bound installation before dependent work. "
    "Honor phase/mode and explicit human gates. Re-anchor in full preserved "
    "evidence and the active phase contract after compaction; summaries are only "
    "orientation. Never replay an uncertain mutation or authorization."
)


def response(event, raw):
    if len(raw) > LIMIT:
        raise ValueError("oversized event")
    payload = json.loads(raw)
    if not isinstance(payload, dict) or payload.get("hook_event_name") != event:
        raise ValueError("unexpected event")
    if event == "SessionStart":
        return json.dumps({"hookSpecificOutput": {
            "hookEventName": "SessionStart", "additionalContext": REMINDER}})
    if event == "PreCompact":
        # Claude Code uses stdout as compaction-summary instructions.
        return REMINDER
    raise ValueError("unsupported event")


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("expected one event")
        print(response(sys.argv[1], sys.stdin.buffer.read(LIMIT + 1)))
    except (ValueError, TypeError):
        print("PRECISION reminder failed; no validation or authorization established.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

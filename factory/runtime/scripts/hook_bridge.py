"""Informative lifecycle hooks; explicit operations own validation/checkpoints."""
import json,sys
from pathlib import Path
from common import find_repo_root
from observation import active_run,bounded_text,details,observe

def main(event,run_arg=None):
    try:
        raw=sys.stdin.buffer.read(16385)
        if len(raw)>16384:raise ValueError('Hook payload exceeds byte limit')
        payload=json.loads(raw) if raw.strip() else {}
        if not isinstance(payload,dict):raise ValueError('Hook payload must be an object')
        try:root=find_repo_root(Path(payload.get('cwd','.')))
        except SystemExit:
            message=json.dumps({'status':'no-precision-installation','canonical':'NOT-VALIDATED'},ensure_ascii=True)
            print(json.dumps({'continue':True,'systemMessage':message},ensure_ascii=True));return
        run=Path(run_arg) if run_arg else active_run(root)
        observation=observe(root,run) if run else {'status':'no-active-run','operational':{'canonical':'NOT-VALIDATED','can_continue':False}}
        message=('Precision lifecycle OBSERVATION ONLY; observation is not validation. '
            'No lock, snapshot, canonical load, background validator or authorization was performed. '
            'Open the session/read-only diagnosis even if a writer is busy. Coordinate one explicit resume.py per run before dependent academic work, mutations or publication; all public gates remain mandatory. '
            'After compaction/resume, re-anchor in the full preserved evidence, active phase contract and canonical records; a compact summary is only an orientation aid. '
            'If a checkpoint/snapshot is needed, coordinate its explicit command with expected revision; never repeat uncertain authorization or mutation commits. '
            +json.dumps(observation,ensure_ascii=True,separators=(',',':')))
        out={'continue':True,'systemMessage':message}
        if event=='SessionStart':out['hookSpecificOutput']={'hookEventName':event,'additionalContext':message}
        print(json.dumps(out,ensure_ascii=True))
        # Session continuation is distinct from successful observation. Failures
        # stay nonzero and visible; neither success nor failure grants readiness.
        if observation['status']=='observation-error':raise SystemExit(1)
    except (ValueError,OSError,KeyError,TypeError) as error:
        diagnostic={'status':'observation-error','diagnostic':details(error),
            'operational':{'canonical':'NOT-VALIDATED','can_continue':False}}
        message=('Precision observation failed; session and read-only diagnosis may open. Dependent work is blocked until coordinated explicit validation succeeds. '
            +str(error)+' '+json.dumps(diagnostic,ensure_ascii=True,separators=(',',':')))
        print(json.dumps({'continue':True,'systemMessage':message},ensure_ascii=True))
        raise SystemExit(1)

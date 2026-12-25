"""Bounded, non-transactional metadata observation; NEVER canonical validation.

No engine, validator, kernel lock, subprocess, mutation or proof verification.
The host timeout also bounds an OS read stalled beyond this cooperative budget.
"""
import json,os,time
from pathlib import Path
BUDGET_SECONDS=0.25
MAX_JOURNALS=128
MAX_METADATA_BYTES=65536

def details(error):
    result={'error':str(error),'exception_class':type(error).__name__}
    for field in ['errno','winerror','filename','filename2']:
        value=getattr(error,field,None)
        if value is not None:result[field]=str(value) if field.startswith('filename') else value
    return result

def bounded_text(path,limit=MAX_METADATA_BYTES):
    if path.is_symlink() or path.is_junction():raise ValueError('Observation refuses redirected metadata: '+str(path))
    with path.open('rb') as stream:raw=stream.read(limit+1)
    if len(raw)>limit:raise ValueError('Observation metadata exceeds byte limit: '+str(path))
    return raw.decode('utf-8')

def active_run(root):
    path=root/'runs/ACTIVE_RUN'
    try:value=bounded_text(path,4096).strip()
    except FileNotFoundError:return None
    if not value:return None
    p=Path(value)
    return (p if p.is_absolute() else root/p).resolve()

def observe(root,run):
    start=time.monotonic();deadline=start+BUDGET_SECONDS
    root=root.resolve();run=run.resolve()
    if not run.is_relative_to(root/'runs') or run==root/'runs':raise ValueError('Observed run must be inside this installation runs directory')
    errors=[];values={}
    for name in ['HEAD.json','state.json']:
        try:
            if time.monotonic()>deadline:raise ValueError('Observation time budget exhausted')
            value=json.loads(bounded_text(run/name))
            if not isinstance(value,dict):raise ValueError('Observed metadata must be an object: '+name)
            values[name]=value
        except (ValueError,OSError,TypeError) as error:errors.append({'path':name,**details(error)})
    head=values.get('HEAD.json',{});state=values.get('state.json',{})
    if head and state and head.get('revision')!=state.get('revision'):
        errors.append({'error_code':'METADATA_REVISION_MISMATCH','error':'Non-transactional HEAD/state observations differ; writer activity or corruption requires explicit diagnosis'})
    pending=[];scanned=0;complete=True
    try:
        with os.scandir(run/'journal') as entries:
            for entry in entries:
                if scanned>=MAX_JOURNALS or time.monotonic()>deadline:
                    complete=False;break
                scanned+=1
                if entry.is_dir(follow_symlinks=False):
                    p=Path(entry.path)
                    if not (p/'COMMITTED.json').exists() and not (p/'ABORTED.json').exists():pending.append(entry.name)
    except FileNotFoundError:
        complete=False
    except OSError as error:
        complete=False;errors.append({'path':'journal',**details(error)})
    return {'status':'observation-error' if errors else 'observed-not-validated',
        'installation':str(root),'run':str(run),'run_id':state.get('run_id'),
        'revision_observed':head.get('revision'),'phase_observed':state.get('phase'),'mode_observed':state.get('mode'),
        'pending_observed':pending,'journal_scan':{'complete':complete,'entries':scanned,'limit':MAX_JOURNALS},
        'diagnostics':errors,'wall_seconds':time.monotonic()-start,
        'operational':{'state':'OBSERVATION-ERROR' if errors else ('PENDING-RECOVERY-OBSERVED' if pending else 'NOT-VALIDATED'),
            'canonical':'NOT-VALIDATED','load_completed':False,'can_continue':False,'writer':'NOT-PROBED',
            'next_action':'Coordinate one explicit resume.py per run; inspect pending transactions before any recovery. Never replay an uncertain commit.'},
        'scope':'Observation is not validation. Non-transactional and possibly partial; absence of observed pending journals proves nothing. Session/diagnosis may open during writer activity; dependent academic work, mutation and publication require explicit successful canonical validation and all existing gates.'}

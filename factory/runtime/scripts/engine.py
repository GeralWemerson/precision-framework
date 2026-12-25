"""Single canonical mutation service: lock, base, preflight, journal, consolidation.

All logical revisions retain immutable before/after images. Mirrors are useful
to people; HEAD and its validated version bind their configuration. Filesystem
editors are outside the writer trust boundary, but drift is detected.
"""
from __future__ import annotations
import base64
import errno
from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import sys
import uuid
from common import now, new_id
from human import canonical, verify_authorization, MANIFESTATION_FIELDS
from structure import validate, check_schema
import policy

REGS = list(policy.REGISTRY.values()) + ['authorizations','reviews','history']
SCHEMAS = {v:k+'.schema.json' for k,v in policy.REGISTRY.items()}
SCHEMAS.update({'academic-coverage':'academic-coverage.schema.json','recovered-units':'unit.schema.json','recovery-batches':'recovery-batch.schema.json','authorizations':'authorization-event.schema.json','reviews':'review.schema.json','history':'history.schema.json'})

def sha(data): return hashlib.sha256(data).hexdigest()
def encode(data): return {'sha256':sha(data),'content':base64.b64encode(data).decode('ascii')}
def decode(artifact):
    raw=base64.b64decode(artifact['content'],validate=True)
    policy.require(sha(raw)==artifact['sha256'],'Artifact hash/content mismatch')
    return raw
def _read_json_bytes(raw):
    text=raw.decode('utf-8')
    if '\r' in text: text=text.replace('\r\n','\n').replace('\r','\n')
    return json.loads(text)

def read(path): return _read_json_bytes(path.read_bytes())

def _read_snapshot(path):
    # Operation-local byte witness, obtained from the SAME read that is parsed.
    raw=path.read_bytes()
    return raw,_read_json_bytes(raw)

def _image_matches(path,expected_raw,expected_value):
    # Every image is physically reread. No stat/hash/persistent cache shortcut.
    raw=path.read_bytes()
    if raw==expected_raw: return True
    # Preserve baseline semantic JSON equality, including alternate formatting.
    return _read_json_bytes(raw)==expected_value
def atomic(path,data):
    tmp=path.parent/(path.name+'.'+uuid.uuid4().hex+'.tmp')
    operation='mkdir'
    try:
        path.parent.mkdir(parents=True,exist_ok=True)
        operation='open'
        with tmp.open('wb') as f:
            operation='write'; f.write(data)
            operation='flush'; f.flush()
            operation='fsync'; os.fsync(f.fileno())
            operation='close'
        operation='replace'; os.replace(tmp,path)
    except OSError as error:
        # Keep the original class/errno/winerror and propagate the failure.
        # There is exactly one attempt; this metadata introduces no retry.
        error.filesystem_context={'temporary_source':str(tmp),'destination':str(path),
                                  'operation':operation,'attempt':1}
        raise
def write(path,value): atomic(path,canonical(value)+b'\n')

def atomic_if_different(path,data):
    """Elide only physical writes; global preflight and validation stay mandatory."""
    if path.is_file() and path.read_bytes()==data: return False
    atomic(path,data)
    return True
def safe_path(run,relative):
    policy.require(isinstance(relative,str) and relative and not Path(relative).is_absolute(),'Artifact path must be relative')
    parts=relative.split('/')
    reserved={'CON','PRN','AUX','NUL',*[f'COM{i}' for i in range(1,10)],*[f'LPT{i}' for i in range(1,10)]}
    policy.require('\\' not in relative and all(x not in {'','.','..'} and not any(c in '<>:"|?*' or ord(c)<32 for c in x) and x.rstrip(' .')==x and x.split('.')[0].upper() not in reserved for x in parts),'Artifact path must be normalized and portable')
    p=(run/relative).resolve(); base=run.resolve()
    policy.require(p.is_relative_to(base) and p!=base,'Artifact escapes run')
    if os.name=='nt': policy.require(len(str(p))<=215,'Artifact path exceeds portable atomic-write limit')
    return p

def lock_error(error,path,stage,platform=None):
    """Annotate the ORIGINAL OSError. Only documented acquisition codes are busy.

    MS CRT _locking(_LK_NBLCK): EACCES is a locking violation; EBADF/EINVAL
    are not. POSIX nonblocking flock: EACCES/EAGAIN signal contention.
    An open/mkdir/seek access denial is never classified as contention.
    https://learn.microsoft.com/en-us/cpp/c-runtime-library/reference/locking
    """
    platform=os.name if platform is None else platform
    native=getattr(error,'winerror',None)
    busy=stage=='acquire' and ((platform=='nt' and error.errno==errno.EACCES and native in (None,33)) or
                              (platform!='nt' and error.errno in (errno.EACCES,errno.EAGAIN)))
    code=('WRITER_BUSY' if busy else ('LOCK_ACCESS_DENIED' if stage!='acquire' and error.errno in (errno.EACCES,errno.EPERM)
          else ('LOCK_ACQUISITION_ERROR' if stage=='acquire' else 'LOCK_FILESYSTEM_ERROR')))
    error.interface_code=code
    error.interface_action=('Wait for the coordinated writer; inspect status.py without the lock; then explicitly resume.py. Do not replay an uncertain commit.' if busy
        else 'Inspect original filesystem/lock error; do not delete the lock file or infer ownership from its existence, age or PID.')
    error.filesystem_context={'operation':'canonical-lock-'+stage,'lock_path':str(path),'lock_backend':'msvcrt.LK_NBLCK' if platform=='nt' else 'flock.LOCK_NB','attempt':1}
    if busy:error.add_note('Canonical writer busy; original acquisition error preserved. No owner inferred.')
    return error

@contextmanager
def locked(run,initializing=False):
    """One nonblocking kernel lock per run; observation never participates.

    OS process death releases exclusion. File existence/age/PID proves nothing.
    Never write to the protected byte before acquiring it; Windows permits a
    locked range beyond EOF, including a newly created empty lock file.
    """
    if not initializing:
        if not run.exists() and (run.parent/('.init-'+sha(run.name.encode())[:20]+'.json')).exists():
            raise ValueError('Pending initialization: explicit recover --initialization required')
        policy.require(run.exists(),'Run unavailable')
        policy.require(not run.name.startswith('.init-'),'Initialization staging is not a canonical run')
        modern=any((run/p).exists() for p in ['HEAD.json','versions','journal'])
        if not modern and (run/'state.json').exists():
            policy.require(read(run/'state.json').get('schema_version')=='0.2','Historical 0.1 run is read-only before lock effects')
        policy.require(modern or (run/'state.json').exists(),'Run initialization incomplete')
    path=run/'.writer.lock';stage='mkdir'
    try:
        run.mkdir(parents=True,exist_ok=True)
        stage='open';handle=path.open('a+b')
    except OSError as error:
        lock_error(error,path,stage);raise
    with handle:
        try:
            stage='seek';handle.seek(0);stage='acquire'
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as error:
            lock_error(error,path,stage);raise
        try:
            from operation_memo import operation
            with operation():yield
        finally:
            try:
                handle.seek(0)
                if os.name=='nt':msvcrt.locking(handle.fileno(),msvcrt.LK_UNLCK,1)
                else:fcntl.flock(handle.fileno(),fcntl.LOCK_UN)
            except OSError as error:
                lock_error(error,path,'release');raise


def contract_files(root):
    names={p.relative_to(root).as_posix():p.read_bytes() for folder in ['runtime/scripts','runtime/schemas','.agents','.codex','docs'] for p in (root/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in {'.pyc','.tmp'}}
    for name in ['AGENTS.md','MANIFEST.json']: names[name]=(root/name).read_bytes()
    return names

def current_profile(root):
    files=contract_files(root)
    inventory={k:sha(v) for k,v in sorted(files.items())}
    return {'id':policy.digest(inventory),'files':inventory,'package':json.loads(files['MANIFEST.json'])['version'],'capabilities':['precision-structure-v1','explicit-local-human-authorization-v1','journal-v1','kernel-file-lock-v1']},files

def profile_payload(profile,files):
    return {'profile':profile,'files':{k:encode(v) for k,v in files.items()}}

def validate_payload(payload,pid):
    profile=payload['profile']; files={k:decode(v) for k,v in payload['files'].items()}
    policy.require(profile['id']==pid==policy.digest(profile['files']),'Captured contract identity mismatch')
    policy.require({k:sha(v) for k,v in files.items()}==profile['files'],'Captured contract inventory mismatch')
    return profile,files

def preserve_profile(run,profile,files,staging=None):
    out=run/'contracts'/profile['id'][:16]
    if out.exists():
        validate_profile(run,profile['id']); return
    stage=staging or run/('.contract-'+profile['id'][:16])
    stage.mkdir(parents=True,exist_ok=True)
    # Flat content-addressed blobs avoid Windows MAX_PATH for nested skill paths.
    for name,data in files.items(): atomic(stage/(sha(data)[:16]+'.blob'),data)
    write(stage/'profile.json',profile)
    validate_payload(profile_payload(read(stage/'profile.json'),files),profile['id'])
    for h in profile['files'].values(): policy.require(sha((stage/(h[:16]+'.blob')).read_bytes())==h,'Staged contract corrupted')
    out.parent.mkdir(parents=True,exist_ok=True)
    os.replace(stage,out)

def validate_profile(run,pid):
    out=run/'contracts'/pid[:16]
    profile=read(out/'profile.json')
    policy.require(profile['id']==pid==policy.digest(profile['files']),'Contract identity mismatch')
    for name,h in profile['files'].items():
        path=out/(h[:16]+'.blob')
        policy.require(path.is_file() and sha(path.read_bytes())==h,'Applicable contract unavailable/corrupt: '+name)
    return profile

def contract_json(run,pid,name):
    profile=validate_profile(run,pid)
    h=profile['files'][name]
    return json.loads((run/'contracts'/pid[:16]/(h[:16]+'.blob')).read_bytes())

def schema_validate(root,bundle,run=None,payload=None):
    captured=validate_payload(payload,bundle['state']['contract_profile_id'])[1] if payload else None
    profile=validate_profile(run,bundle['state']['contract_profile_id']) if run and captured is None else None
    def schema_read(name):
        if captured is not None: return json.loads(captured['runtime/schemas/'+name])
        if not run: return read(root/'runtime/schemas'/name)
        h=profile['files']['runtime/schemas/'+name]
        return read(run/'contracts'/profile['id'][:16]/(h[:16]+'.blob'))
    for label, value, schema in [('state',bundle['state'],'run-state.schema.json'),('manifest',bundle['manifest'],'run-manifest.schema.json')]:
        validate(value,schema_read(schema),label)
    for reg in REGS:
        schema=schema_read(SCHEMAS[reg])
        check_schema(schema)
        ids=[]
        for record in bundle['registries'][reg]:
            validate(record,schema,reg,root=schema); ids.append(record['id'])
        policy.require(len(ids)==len(set(ids)),reg+': duplicate id')
    cs=schema_read('control.schema.json')
    if bundle['controls']:check_schema(cs)
    for key,control in bundle['controls'].items(): validate(control,cs,key,root=cs)
    for name,artifact in bundle['artifacts'].items(): decode(artifact)
    policy.require(bundle['manifest']['run_id']==bundle['state']['run_id'],'Run identity mismatch')
    policy.validate_relations(bundle)

def mirrors(bundle):
    out={'state.json':canonical(bundle['state'])+b'\n','manifest.json':canonical(bundle['manifest'])+b'\n','controls.json':canonical(bundle['controls'])+b'\n'}
    for reg,entries in bundle['registries'].items(): out['registries/'+reg+'.jsonl']=b''.join(canonical(x)+b'\n' for x in entries)
    if bundle['artifacts']:
        policy.require(len({x.casefold() for x in bundle['artifacts']})==len(bundle['artifacts']),'Artifact path case alias')
    for name,artifact in bundle['artifacts'].items():
        policy.require(name.startswith(('phases/','checkpoints/','snapshots/','publications/','captures/','inventories/')),'Artifact cannot overwrite canonical metadata')
        out[name]=decode(artifact)
    paths=sorted(x.casefold() for x in out)
    policy.require(len(paths)==len(set(paths)),'Canonical path case alias')
    path_set=set(paths)
    for name in paths:
        parts=name.split('/')
        policy.require(not any('/'.join(parts[:i]) in path_set for i in range(1,len(parts))),'Canonical file/descendant conflict: '+name)
    return out

def preflight_paths(run,before,after,recovery=False):
    previous=mirrors(before) if before else {}; final=mirrors(after)
    for name,data in final.items():
        path=safe_path(run,name)
        for parent in path.parents:
            if parent==run.resolve(): break
            policy.require(not parent.exists() or parent.is_dir(),'Canonical file obstructs artifact ancestor: '+name)
        policy.require(not path.exists() or path.is_file(),'Canonical destination is a directory: '+name)
        if path.exists():
            allowed=[previous[name]] if name in previous else []
            if recovery: allowed.append(data)
            policy.require(path.read_bytes() in allowed,'Untracked or divergent canonical destination: '+name)

def pending(run):
    journal=run/'journal'
    if not journal.exists(): return []
    return [p for p in sorted(journal.iterdir()) if p.is_dir() and not (p/'COMMITTED.json').exists() and not (p/'ABORTED.json').exists()]

def load_current(root,run,allow_contract_change=False,initialization_stage=False):
    if read(run/'state.json').get('schema_version')!='0.2':
        raise ValueError('Historical 0.1 run is read-only; legacy structural inspection or explicit new-run import required')
    policy.require(not pending(run),'Pending canonical mutation: explicit recover --tx required before dependent work')
    head=read(run/'HEAD.json'); bundle=read(run/'versions'/str(head['revision'])/'bundle.json')
    policy.require(initialization_stage or bundle['state']['run_id']==run.name,'Canonical run directory identity mismatch')
    policy.require(head['digest']==policy.digest(bundle),'Canonical version digest mismatch')
    policy.require(head['revision']==bundle['state']['revision'],'HEAD revision mismatch')
    for name,data in mirrors(bundle).items():
        path=safe_path(run,name)
        policy.require(path.is_file() and path.read_bytes()==data,'Canonical mirror/artifact drift: '+name)
    validate_profile(run,bundle['state']['contract_profile_id'])
    current,_=current_profile(root)
    if not allow_contract_change: policy.require(current['id']==bundle['state']['contract_profile_id'],'Applicable contracts changed: explicit human-authorized ADOPT_CONTRACT required')
    history=validate_trail(run,bundle)
    _validate_bridges(run,bundle,history)
    schema_validate(root,bundle,run)
    if bundle['state']['status']=='complete':
        policy.close_phase(bundle,final=True)
        _validate_publications(bundle,run,require_eligible=True,history=history)
    return bundle

def validate_trail(run,bundle):
    # Always validate every canonical revision and journal; no optional proof path.
    return _validate_trail_oracle(run,bundle)

def _validate_trail_oracle(run,bundle):
    previous=None; last=None; previous_mirrors=None; previous_raw=None
    profiles=set(); valid_ids=set(); history={}
    origins={}
    for publication in bundle['registries']['publications']:
        if publication['status']=='current':
            keys=['claim:'+x for x in publication['claim_ids']]+['decision:'+x for x in publication['decision_ids']]
            origins.setdefault(publication['origin_revision'],set()).update(keys)
    revision=bundle['state']['revision']
    for rev in range(revision+1):
        value_raw,value=_read_snapshot(run/'versions'/str(rev)/'bundle.json')
        value_digest=policy.digest(value); value_mirrors=mirrors(value)
        policy.require(value['state']['revision']==rev,'Version sequence mismatch')
        pid=value['state']['contract_profile_id']
        if pid not in profiles:
            validate_profile(run,pid); profiles.add(pid)
        if rev:
            tid=value['state']['last_mutation_id']; journal=run/'journal'/tid
            valid_ids.add(tid)
            prepared=read(journal/'PREPARED.json'); committed=read(journal/'COMMITTED.json')
            policy.require(prepared['base_revision']==rev-1 and prepared['result_revision']==rev,'Mutation revision discontinuity')
            policy.require(prepared['before_digest']==last and prepared['after_digest']==value_digest,'Mutation images differ from version chain')
            policy.require(_image_matches(journal/'before.json',previous_raw,previous) and _image_matches(journal/'after.json',value_raw,value),'Recovery images corrupted')
            policy.require(committed['after_digest']==prepared['after_digest'] and committed['tx_id']==tid,'Consolidation marker mismatch')
            policy.require(value['registries']['history'][:-1]==previous['registries']['history'],'History prefix discontinuity')
            event=value['registries']['history'][-1]
            policy.require(event['id']==tid and event['base_revision']==rev-1 and event['result_revision']==rev and event['before_digest']==last,'History mutation linkage broken')
            actual=changed_records(previous,value)
            policy.require(event['changed_records']==actual,'History changed-record inventory mismatch')
            _validate_prepared(prepared,previous,value,event,tid,previous_mirrors,value_mirrors)
        # Small projections only; do not retain 103 full historical bundles in
        # the installed 32-bit process. Physical journal images still compare
        # against their corresponding fully decoded version on every revision.
        history[rev]={'digest':value_digest,'bridge':_bridge_data(value,value_digest),
                      'foundations':{key:policy.foundation_digest(value,key) for key in origins.get(rev,())}}
        previous=value; last=value_digest; previous_mirrors=value_mirrors; previous_raw=value_raw
    policy.require(last==policy.digest(bundle),'Current content differs from historical endpoint')
    allowed_versions={str(r) for r in range(revision+1)}
    for p in pending(run):
        if (p/'PREPARED.json').exists(): allowed_versions.add(str(read(p/'PREPARED.json')['result_revision']))
    policy.require({p.name for p in (run/'versions').iterdir() if p.is_dir()}<=allowed_versions,'Orphan future version without pending journal')
    for p in (run/'journal').iterdir():
        if p.is_dir() and (p/'COMMITTED.json').exists(): policy.require(p.name in valid_ids,'Orphan committed mutation')
        if p.is_dir() and (p/'ABORTED.json').exists():
            marker=read(p/'ABORTED.json'); base=read(run/'versions'/str(marker['base_revision'])/'bundle.json')
            policy.require(marker['tx_id']==p.name and marker['base_digest']==policy.digest(base),'Aborted preparation base unavailable/corrupt')
            policy.require(not (p/'PREPARED.json').exists() and not (p/'INTENT.json').exists() and not (p/'COMMITTED.json').exists(),'Aborted preparation has contradictory consolidation state')
    return history

def changed_records(before,after):
    old=policy.objects(before); new=policy.objects(after)
    for reg in ['authorizations','reviews']:
        old.update({reg+':'+r['id']:r for r in before['registries'][reg]})
        new.update({reg+':'+r['id']:r for r in after['registries'][reg]})
    changed=[k for k in set(old)|set(new) if old.get(k)!=new.get(k) or before['controls'].get(k)!=after['controls'].get(k)]
    changed += ['artifact:'+k for k in set(before['artifacts'])|set(after['artifacts']) if before['artifacts'].get(k)!=after['artifacts'].get(k)]
    return sorted(changed)

def validate_prepared(prepared,before,after,event,tid):
    previous=mirrors(before); final=mirrors(after)
    return _validate_prepared(prepared,before,after,event,tid,previous,final)

def _validate_prepared(prepared,before,after,event,tid,previous,final):
    expected_paths=sorted(k for k,v in final.items() if previous.get(k)!=v)
    policy.require(prepared['tx_id']==tid==event['id'],'Journal mutation identity mismatch')
    policy.require(prepared['writer_id']==event['writer_id'] and prepared['event']==event['event'],'Journal writer/event mismatch')
    policy.require(prepared['changed_records']==event['changed_records']==changed_records(before,after),'Journal changed-record inventory mismatch')
    policy.require(prepared['changed_paths']==expected_paths,'Journal changed-path inventory mismatch')
    policy.require(event['contract_profile_id']==after['state']['contract_profile_id'],'History applicable-contract linkage mismatch')

def derive(bundle):
    s=bundle['state']; regs=bundle['registries']
    s['open_issue_ids']=sorted(x['id'] for x in regs['issues'] if x['status']=='open')
    s['material_candidate_ids']=sorted(x['id'] for x in regs['candidates'] if x['materiality_status']=='material')
    s['active_research_question_ids']=sorted(x['id'] for x in regs['questions'] if x['materiality'] in {'material','uncertain'} and not x.get('disposition'))

def validate_bridges(run,bundle):
    return _validate_bridges(run,bundle)

def _validate_bridges(run,bundle,history=None):
    for name,artifact in bundle['artifacts'].items():
        if name.endswith('.json') and name.startswith(('checkpoints/','snapshots/')):
            bridge=json.loads(decode(artifact))
            if history is None:
                version=read(run/'versions'/str(bridge['revision'])/'bundle.json')
                expected=bridge_data(version)
            else: expected=history[bridge['revision']]['bridge']
            policy.require(bridge['run_id']==expected['run_id']==bundle['state']['run_id'],'Bridge run mismatch')
            policy.require(bridge['configuration_digest']==expected['configuration_digest'],'Bridge historical revision mismatch')
            for key in expected: policy.require(bridge[key]==expected[key],'Bridge material/auth consistency mismatch: '+key)
    s=bundle['state']
    for key,prefix in [('last_checkpoint_id','checkpoints'),('last_snapshot_id','snapshots')]:
        if s.get(key): policy.require(prefix+'/'+s[key]+'.json' in bundle['artifacts'],'Recovery bridge pointer unavailable')

def bridge_data(bundle):
    return _bridge_data(bundle,policy.digest(bundle))

def _bridge_data(bundle,configuration_digest):
    s=bundle['state']
    return {'run_id':s['run_id'],'revision':s['revision'],'configuration_digest':configuration_digest,
            'phase':s['phase'],'mode':s['mode'],'contract_profile_id':s['contract_profile_id'],
            'material_decision_ids':sorted(d['id'] for d in bundle['registries']['decisions'] if d['status']=='adopted'),
            'registry_ids':{reg:sorted(r['id'] for r in records) for reg,records in bundle['registries'].items() if reg!='history'},
            'pending_focal_ids':sorted(['candidate:'+c['id'] for c in bundle['registries']['candidates'] if c['materiality_status']=='untested' or not c.get('materiality_basis') or c['adjudication_status'] in {'not-started','in-progress'} or not c.get('disposition')]+['unit:'+u['id'] for u in bundle['registries']['recovered-units'] if not u.get('disposition')]),
            'open_issue_ids':s['open_issue_ids'],'pending_review_ids':sorted(k for k,c in bundle['controls'].items() if c.get('pending_review')),
            'authorization_required':s['awaiting_authorization'],'authorization_kind':s['authorization_kind'],
            'active_research_question_ids':s['active_research_question_ids']}

def fault(name,requested):
    if name==requested: raise OSError('Injected canonical fault: '+name)

def publish(run,before,after,context,failure=None,payload=None):
    tid=after['state']['last_mutation_id']; journal=run/'journal'/tid
    # All validation and rejection must precede journal publication.
    fault('before_prepare',failure)
    previous=mirrors(before); final=mirrors(after)
    prepared={'tx_id':tid,'base_revision':before['state']['revision'],'result_revision':after['state']['revision'],
              'before_digest':policy.digest(before),'after_digest':policy.digest(after),'writer_id':context['writer_id'],
              'process_id':os.getpid(),'event':context['event'],'prepared_at':now(),
              'changed_records':changed_records(before,after),'changed_paths':sorted(k for k,v in final.items() if previous.get(k)!=v)}
    journal.mkdir()
    # Atomic intent precedes all contract/version/mirror effects. Even failure
    # while preparing it leaves an explicit journal requiring reconciliation.
    intent={'before':before,'after':after,'prepared':prepared,'contract':payload}
    write(journal/'INTENT.json',intent)
    write(journal/'before.json',before); write(journal/'after.json',after)
    write(journal/'PREPARED.json',prepared)
    fault('prepared',failure)
    if payload:
        profile,files=validate_payload(payload,after['state']['contract_profile_id'])
        preserve_profile(run,profile,files,journal/'contract-stage')
    fault('contract',failure)
    write(run/'versions'/str(after['state']['revision'])/'bundle.json',after)
    fault('version',failure)
    for name,data in final.items():
        atomic_if_different(safe_path(run,name),data)
        if name.startswith('registries/'): fault('registry',failure)
        if name=='controls.json': fault('controls',failure)
        if name=='state.json': fault('state',failure)
    fault('mirrors',failure)
    write(run/'HEAD.json',{'revision':after['state']['revision'],'digest':policy.digest(after)})
    fault('head',failure)
    write(journal/'COMMITTED.json',{'tx_id':tid,'after_digest':policy.digest(after),'consolidated_at':now()})
    fault('committed',failure)

def initialization_paths(root,run):
    policy.require(not run.name.startswith('.init-'),'Run identifier uses reserved initialization prefix')
    policy.require(run.parent.resolve()==(root/'runs').resolve() and run.name not in {'ACTIVE_RUN','.'},'Invalid run path')
    safe_path(root/'runs',run.name)
    policy.require(len(run.name)<=64,'Run identifier too long')
    prefix='.init-'+sha(run.name.encode())[:20]
    return run.parent/(prefix+'.json'),run.parent/(prefix+'.stage'),run.parent/(prefix+'.lock')

@contextmanager
def initialization_lock(path):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a+b') as handle:
        handle.seek(0); handle.write(b'\0'); handle.flush(); handle.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except (OSError,BlockingIOError): raise ValueError('Initialization writer busy') from None
        try: yield
        finally:
            handle.seek(0)
            if os.name=='nt': msvcrt.locking(handle.fileno(),msvcrt.LK_UNLCK,1)
            else: fcntl.flock(handle.fileno(),fcntl.LOCK_UN)

def finish_initialization(root,run,intent,stage):
    bundle=intent['bundle']; payload=intent['contract']
    policy.require(intent['run_id']==run.name==bundle['state']['run_id'] and intent['digest']==policy.digest(bundle),'Initialization intent identity corrupted')
    profile,files=validate_payload(payload,bundle['state']['contract_profile_id'])
    policy.require(current_profile(root)[0]['id']==profile['id'],'Initialization recovery requires captured applicable contracts')
    schema_validate(root,bundle,payload=payload); mirrors(bundle)
    if run.exists():
        with locked(run):
            result=load_current(root,run)
            policy.require(read(run/'versions/0/bundle.json')==bundle,'Initialized identifier has another genesis')
        return result
    stage.mkdir(exist_ok=True)
    # A stage is owned by the recoverable intent, never exposed as a live run.
    preserve_profile(stage,profile,files)
    (stage/'journal').mkdir(exist_ok=True); write(stage/'versions/0/bundle.json',bundle)
    for name,data in mirrors(bundle).items(): atomic(safe_path(stage,name),data)
    write(stage/'HEAD.json',{'revision':0,'digest':policy.digest(bundle)})
    write(stage/'INITIALIZATION.json',{'run_id':run.name,'digest':intent['digest'],'contract_profile_id':profile['id'],'prepared_at':intent['prepared_at']})
    policy.require(load_current(root,stage,initialization_stage=True)==bundle,'Initialization staging differs from prepared genesis')
    os.replace(stage,run)
    return bundle

def initialize(root,run,passage,focus=None):
    intent_path,stage,lock=initialization_paths(root,run)
    policy.require(not run.exists(),'Run already exists')
    profile,files=current_profile(root)
    s={'schema_version':'0.2','run_id':run.name,'passage':passage,'phase':'gating','mode':'phase-entry','status':'active','revision':0,
           'awaiting_authorization':False,'authorization_kind':None,'research_required':None,'return_context':None,'working_text_id':None,
           'open_issue_ids':[],'material_candidate_ids':[],'active_research_question_ids':[],'last_checkpoint_id':None,'last_snapshot_id':None,
           'search_cycle_id':None,'current_review_id':None,'contract_profile_id':profile['id'],'last_mutation_id':None,'updated_at':now()}
    m={'schema_version':'0.2','run_id':run.name,'created_at':now(),'protocol':'precision-codex-native','passage':passage,'user_focus':focus,
           'legacy_baseline':None,'notes':None,'initial_contract_profile_id':profile['id']}
    bundle={'state':s,'manifest':m,'registries':{r:[] for r in REGS},'controls':{},'artifacts':{}}
    payload=profile_payload(profile,files)
    schema_validate(root,bundle,payload=payload); mirrors(bundle)
    with initialization_lock(lock):
        policy.require(not run.exists(),'Run already exists')
        policy.require(not intent_path.exists() and not stage.exists(),'Pending initialization: recover --initialization required')
        intent={'run_id':run.name,'bundle':bundle,'digest':policy.digest(bundle),'contract':payload,'prepared_at':now()}
        write(intent_path,intent)
        return finish_initialization(root,run,intent,stage)

def recover_initialization(root,run):
    intent_path,stage,lock=initialization_paths(root,run)
    with initialization_lock(lock):
        policy.require(intent_path.is_file(),'Recoverable initialization intent unavailable')
        return finish_initialization(root,run,read(intent_path),stage)

def authorization(root,run,bundle,event,manifestation,scope=None,payload=None):
    s=bundle['state']
    expected={'run_id':s['run_id'],'event':event,'phase':s['phase'],'base_revision':s['revision'],
              'cycle_id':s['search_cycle_id'],'scope':scope or {}}
    # ADOPT_CONTRACT uses the captured proposed local schema. Old consumed
    # records are preserved data, never an alternative authorization input.
    if payload is not None:
        files=validate_payload(payload,payload['profile']['id'])[1]
        schema=json.loads(files['runtime/schemas/human-authorization.schema.json'])
    else:
        schema=contract_json(run,s['contract_profile_id'],'runtime/schemas/human-authorization.schema.json')
    consumed=[a.get('manifestation',a.get('receipt')) for a in bundle['registries']['authorizations']]
    verify_authorization(root,manifestation,expected,{a['id'] for a in bundle['registries']['authorizations']},
                         {a['source_ref'] for a in consumed},schema=schema)
    bundle['registries']['authorizations'].append({'id':manifestation['id'],'manifestation':manifestation,'consumed_by':s['last_mutation_id']})

def apply_event(root,run,before,after,event,arguments,payload=None):
    s=after['state']; old=before['state']; require=policy.require
    if event=='SET_RESEARCH_REQUIRED':
        require(old['mode']=='phase-entry','SET_RESEARCH_REQUIRED requires phase-entry')
        required=arguments['research_required']; require(type(required) is bool,'research_required must be boolean')
        if s['current_review_id']:
            review=next(r for r in after['registries']['reviews'] if r['id']==s['current_review_id'])
            require(required or not review['scope']['research_required'],'Review declared necessary search cannot be skipped')
        require(required or s['phase'] not in {'gating','phase-1'},'Gating and Phase I require search')
        s['research_required']=required; s['search_cycle_id']=new_id('search')
        s['mode']='search' if required else ('audit' if s['phase']=='phase-6' else 'synthesis')
    elif event=='SEARCH_COMPLETE':
        require(old['mode']=='search','SEARCH_COMPLETE requires search'); policy.close_search(after)
        s['mode']='awaiting-synthesis-authorization'; s['awaiting_authorization']=True; s['authorization_kind']='synthesis'
    elif event in {'AUTHORIZE_SYNTHESIS','AUTHORIZE_NEXT_PHASE','OPEN_AUDIT','COMPLETE_RUN'}:
        if event=='AUTHORIZE_SYNTHESIS': require(old['mode']=='awaiting-synthesis-authorization','Synthesis authorization not expected')
        elif event=='AUTHORIZE_NEXT_PHASE': require(old['mode']=='awaiting-phase-authorization' and old['authorization_kind']=='next-phase','Next phase authorization not expected')
        else: require(old['phase']=='phase-5' and old['mode']=='awaiting-phase-authorization','Audit/closure requires completed Phase V')
        authorization(root,run,after,event,arguments['authorization'])
        s['awaiting_authorization']=False; s['authorization_kind']=None
        if event=='AUTHORIZE_SYNTHESIS': s['mode']='audit' if s['phase']=='phase-6' else 'synthesis'
        elif event=='AUTHORIZE_NEXT_PHASE': s['phase']=policy.PHASES[policy.PHASES.index(s['phase'])+1]; s['mode']='phase-entry'
        elif event=='OPEN_AUDIT': s['phase']='phase-6'; s['mode']='phase-entry'
        else: policy.close_phase(before,final=True); s.update(phase='complete',mode='complete',status='complete')
    elif event=='REQUIRE_COMPLEMENTARY_SEARCH':
        require(old['mode'] in {'synthesis','audit'},'Complementary search requires synthesis/audit')
        s['return_context']={'phase':s['phase'],'mode':s['mode'],'reason':arguments.get('reason','material external gap')}
        s['mode']='search'; s['research_required']=True; s['search_cycle_id']=new_id('search')
    elif event=='PHASE_COMPLETE':
        require(not s['current_review_id'],'Scoped revision must finish through END_REVIEW')
        require(old['mode'] in {'synthesis','audit'},'PHASE_COMPLETE requires synthesis/audit'); policy.close_phase(before,final=(s['phase']=='phase-6'))
        if s['phase']=='phase-6': s.update(phase='complete',mode='complete',status='complete')
        else:
            s['mode']='awaiting-phase-authorization'; s['awaiting_authorization']=True
            s['authorization_kind']='audit' if s['phase']=='phase-5' else 'next-phase'
    elif event=='PAUSE': require(old['status']=='active','Only active run can pause'); s['status']='paused'
    elif event=='RESUME': require(old['status']=='paused' and old['mode']!='complete','RESUME cannot reopen complete'); s['status']='active'
    elif event=='BEGIN_REVIEW':
        require(not old['current_review_id'],'Nested review is not permitted')
        require(old['status']=='complete' or (old['status']=='active' and old['mode'] in {'synthesis','audit'}),'Review requires complete or an authorized active synthesis/audit')
        scope=arguments['scope']; require(scope.get('phase') in policy.PHASES and scope.get('targets'),'Review phase/targets required')
        if old['status']!='complete': require(policy.PHASES.index(scope['phase'])<=policy.PHASES.index(old['phase']),'Active review cannot anticipate a future phase')
        require(set(scope['targets'])<=set(policy.objects(before)),'Review scope references unknown material records')
        require(type(scope.get('research_required')) is bool,'Review search need must be declared')
        authorization(root,run,after,event,arguments['authorization'],scope)
        targets=policy.review_targets(before,scope['targets'])
        rid=new_id('review'); after['registries']['reviews'].append({'id':rid,'base_revision':old['revision'],'base_digest':policy.digest(before),
            'return_state':{k:old[k] for k in ['phase','mode','status','research_required','search_cycle_id','return_context']},
            'scope':scope,'effective_targets':sorted(targets),'authorization_id':arguments['authorization']['id'],'started_at':now()})
        s.update(current_review_id=rid,status='active',phase=scope['phase'],mode='phase-entry',research_required=None,search_cycle_id=None)
    elif event=='END_REVIEW':
        require(s['current_review_id'] and old['mode'] in {'synthesis','audit'},'END_REVIEW requires authorized scoped synthesis/audit')
        review=next(r for r in after['registries']['reviews'] if r['id']==s['current_review_id'])
        base=read(run/'versions'/str(review['base_revision'])/'bundle.json')
        require(policy.digest(base)==review['base_digest'],'Review base configuration unavailable or changed')
        selected=set(review['effective_targets']) | (set(policy.objects(before))-set(policy.objects(base)))
        # Include registered blockers and focal destinations of affected candidates.
        for issue in before['registries']['issues']:
            if any('claim:'+cid in selected for cid in issue.get('blocks_claim_ids',[])): selected.add('issue:'+issue['id'])
        for unit in before['registries']['recovered-units']:
            if any('candidate:'+cid in selected for cid in unit['candidate_ids']): selected.add('unit:'+unit['id'])
        complete=review['return_state']['status']=='complete'
        policy.close_phase(before,final=complete,selected=None if complete else selected)
        review.update(ended_at=now(),result_revision=old['revision']+1)
        s.update(review['return_state']); s['current_review_id']=None
    elif event=='ADOPT_CONTRACT':
        profile,files=validate_payload(payload,payload['profile']['id']); scope=arguments['scope']
        require(scope.get('from')==old['contract_profile_id'] and scope.get('to')==profile['id'],'Contract change binding mismatch')
        require(policy.text(scope.get('reason')) and scope.get('affected_refs') is not None,'Contract compatibility disposition required')
        require(scope.get('compatibility') in {'compatible','review-required'},'Explicit compatibility required')
        require(set(scope['affected_refs'])<=set(policy.objects(before)),'Contract affected reference unknown')
        authorization(root,run,after,event,arguments['authorization'],scope,payload)
        # Versioned projection preserves semantic fields and consumption links;
        # prior records remain intact in their immutable before/version images.
        for entry in after['registries']['authorizations']:
            if 'receipt' in entry:
                prior=entry.pop('receipt')
                entry['manifestation']={k:deepcopy(prior[k]) for k in MANIFESTATION_FIELDS}
        s['contract_profile_id']=profile['id']
        if scope['compatibility']=='review-required':
            affected=set(scope['affected_refs']); queue=list(affected); graph=policy.dependency_graph(after)
            while queue:
                for key in graph.get(queue.pop(),[]):
                    if key not in affected: affected.add(key); queue.append(key)
            for key in affected:
                if key.startswith(('decision:','claim:','publication:')):
                    c=after['controls'].setdefault(key,{'target':key,'record_hash':policy.digest(policy.objects(after)[key])})
                    c.setdefault('pending_review',{})['contract:'+profile['id']]=profile['id']
            if old['status']=='complete' and affected:
                configuration=scope.get('review',{})
                require(configuration.get('phase') in policy.PHASES and type(configuration.get('research_required')) is bool,'Affected complete run requires explicit contract review phase/search scope')
                review_scope={'phase':configuration['phase'],'research_required':configuration['research_required'],'targets':scope['affected_refs']}
                targets=policy.review_targets(before,scope['affected_refs']); rid=new_id('review')
                after['registries']['reviews'].append({'id':rid,'base_revision':old['revision'],'base_digest':policy.digest(before),
                    'return_state':{k:old[k] for k in ['phase','mode','status','research_required','search_cycle_id','return_context']},
                    'scope':review_scope,'effective_targets':targets,'authorization_id':arguments['authorization']['id'],'started_at':now()})
                s.update(current_review_id=rid,status='active',phase=configuration['phase'],mode='phase-entry',research_required=None,search_cycle_id=None)
        after['manifest']['notes']='Contract adoption: '+json.dumps(scope,ensure_ascii=False)
    elif event in {'checkpoint','snapshot'}:
        bid=new_id('cp' if event=='checkpoint' else 'snap'); data=bridge_data(before)
        data.update(id=bid,created_at=now(),summary=arguments.get('summary',''),next_step=arguments.get('next_step',''),reason=arguments.get('reason','manual'))
        name=('checkpoints/' if event=='checkpoint' else 'snapshots/')+bid+'.json'
        after['artifacts'][name]=encode(canonical(data))
        s['last_checkpoint_id' if event=='checkpoint' else 'last_snapshot_id']=bid
        if event=='checkpoint': after['artifacts']['checkpoints/'+bid+'.md']=encode(('# Checkpoint '+bid+'\n\n'+data['summary']+'\n\n'+data['next_step']+'\n').encode('utf-8'))
    else: require(event=='records','Unknown canonical event')

def mutate(root,run,expected_revision,operations=None,event='records',arguments=None,writer_id='primary',failure=None):
    policy.require(event=='records' or not operations,'Non-record events cannot carry substantive operations')
    with locked(run):
        before=load_current(root,run,allow_contract_change=(event=='ADOPT_CONTRACT'))
        return _mutate_validated(root,run,before,expected_revision,operations,event,arguments,writer_id,failure)

def snapshot_current(root,run,reason='explicit-maintenance',writer_id='primary-explicit-maintenance'):
    # One protected operation: no externally supplied/stale cached base.
    with locked(run):
        before=load_current(root,run)
        return _mutate_validated(root,run,before,before['state']['revision'],None,'snapshot',{'reason':reason},writer_id,None)

def _mutate_validated(root,run,before,expected_revision,operations,event,arguments,writer_id,failure):
    """Internal body; both callers hold the original kernel lock throughout."""
    policy.require(type(expected_revision) is int and expected_revision==before['state']['revision'],'Stale canonical base revision')
    after=deepcopy(before); s=after['state']; s['last_mutation_id']=new_id('tx')
    changes=[]; operations=operations or []
    for op in operations:
        kind=op['kind']
        if kind=='artifact':
            name=op['path']; safe_path(run,name); raw=base64.b64decode(op['content'],validate=True)
            policy.require(not name.startswith(('checkpoints/','snapshots/')),'Bridge namespaces are generated only by validated maintenance events')
            policy.require(name not in after['artifacts'],'Artifacts immutable: publish a new identity')
            after['artifacts'][name]=encode(raw); continue
        if kind=='recovery-batch': reg='recovery-batches'
        else: policy.require(kind in policy.REGISTRY,'Unsupported canonical registry'); reg=policy.REGISTRY[kind]
        record=op['record']; key=kind+':'+record['id']; entries=after['registries'][reg]
        index=next((i for i,r in enumerate(entries) if r['id']==record['id']),None)
        action=op.get('action','create')
        policy.require(action in {'create','update'},'Deletion is not canonical disposition')
        policy.require((index is None)==(action=='create'),'Duplicate or unknown canonical record')
        if index is None: entries.append(deepcopy(record))
        else: entries[index]=deepcopy(record)
        if 'meta' in op:
            meta=deepcopy(op['meta']); meta.update(target=key,record_hash=policy.digest(record))
            if key in after['controls']: meta.setdefault('pending_review',after['controls'][key].get('pending_review',{}))
            after['controls'][key]=meta
        elif key in after['controls']: after['controls'][key]['record_hash']=policy.digest(record)
        changes.append(key)
    context={'actor':'primary','writer_id':writer_id,'event':event}
    policy.enforce_mutation(before,after,changes,context)
    payload=profile_payload(*current_profile(root)) if event=='ADOPT_CONTRACT' else None
    apply_event(root,run,before,after,event,arguments or {},payload)
    # A legitimate partial review may mutate only declared scope or new foundations.
    if before['state']['current_review_id'] and event=='records':
        review=next(r for r in before['registries']['reviews'] if r['id']==before['state']['current_review_id'])
        for key in changes:
            if key in policy.objects(before): policy.require(key in review['effective_targets'],'Substantive mutation outside review scope')
            elif key.startswith(('decision:','claim:')) and policy.objects(after)[key].get('status') in policy.CURRENT:
                policy.require(set(after['controls'][key].get('result_for',[])) & set(review['effective_targets']),'New substantive review result must bind authorized scope')
            if key.startswith('publication:') and policy.objects(after)[key].get('status')=='current':
                publication=policy.objects(after)[key]
                refs=['claim:'+x for x in publication['claim_ids']]+['decision:'+x for x in publication['decision_ids']]
                targets=set(review['effective_targets'])
                # Explicit publication roots may be rewritten as authorized;
                # a dependent publication cannot be repurposed outside scope.
                explicit_publication=key in review['scope']['targets']
                bound=any(ref in targets or (ref not in policy.objects(read(run/'versions'/str(review['base_revision'])/'bundle.json')) and set(after['controls'].get(ref,{}).get('result_for',[])) & targets) for ref in refs)
                prior=policy.objects(before).get(key)
                residual=False
                if prior:
                    prior_refs={'claim:'+x for x in prior['claim_ids']}|{'decision:'+x for x in prior['decision_ids']}
                    removed=(prior_refs & targets)-set(refs)
                    declaration=after['controls'].get(key,{})
                    disposition=declaration.get('reevaluation',{})
                    residual=key in context['validated_reevaluations'] and bool(removed) and set(refs)<=prior_refs and removed<=set(declaration.get('result_for',[])) and disposition.get('outcome') in {'reformulate','qualify'} and policy.text(disposition.get('reason')) and all(not policy.current_record(ref,policy.objects(after)[ref]) for ref in removed)
                policy.require(explicit_publication or bound or residual,'Current publication must use foundations or a residual disposition bound to authorized review scope')
    derive(after)
    # New current conclusions must be operationally eligible. Existing affected
    # conclusions retain content but are explicitly unavailable pending review.
    for key in changes:
        obj=policy.objects(after).get(key,{})
        if key.startswith('claim:') and obj.get('status') in {'active','qualified'}:
            policy.eligible(key,after)
        if key.startswith('decision:') and obj.get('status')=='adopted' and (obj.get('basis_evidence_ids') or obj.get('depends_on_decision_ids') or after['controls'][key].get('purpose') in {'adjudication','revision','integration'}):
            policy.check_provenance(key,after)
    skipped=validate_publications(after,run)
    if s['status']=='complete':
        policy.close_phase(after,final=True)
        # Same after image, no mutation since publication verification above.
        policy.require(not skipped,'Current publication review pending: '+', '.join(skipped))
    s['revision']=before['state']['revision']+1; s['updated_at']=now()
    after['registries']['history'].append({'id':s['last_mutation_id'],'at':now(),'base_revision':before['state']['revision'],'result_revision':s['revision'],
        'before_digest':policy.digest(before),'event':event,'writer_id':writer_id,'changed_records':changed_records(before,after),
        'contract_profile_id':s['contract_profile_id'],'arguments':deepcopy(arguments or {})})
    schema_validate(root,after,run,payload)
    validate_bridges(run,after)
    preflight_paths(run,before,after)
    publish(run,before,after,context,failure,payload)
    return after

def validate_publications(bundle,run=None,require_eligible=False):
    return _validate_publications(bundle,run,require_eligible)

def _validate_publications(bundle,run=None,require_eligible=False,history=None):
    proof=policy._provenance_context(bundle); skipped=[]
    for p in bundle['registries']['publications']:
        c=bundle['controls'].get('publication:'+p['id'],{})
        if p['status']!='current': continue
        if c.get('pending_review'):
            policy.require(not require_eligible,'Current publication review pending: '+p['id'])
            skipped.append(p['id'])
            continue
        artifact=bundle['artifacts'].get(p['artifact_ref'])
        policy.require(artifact is not None and artifact['sha256']==p['sha256'],'Published artifact unavailable/changed')
        required=set()
        refs=['claim:'+x for x in p['claim_ids']]+['decision:'+x for x in p['decision_ids']]
        policy.require(refs,'Publication must identify material canonical foundations')
        policy.require(set(p['bindings'])==set(refs),'Publication bindings incomplete')
        origin=read(run/'versions'/str(p['origin_revision'])/'bundle.json') if run and history is None else None
        historical=history[p['origin_revision']] if history is not None else None
        if origin is not None or historical is not None:
            policy.require((historical['digest'] if historical is not None else policy.digest(origin))==p['origin_digest'],'Publication origin configuration mismatch')
        for key in refs:
            current_foundation=policy.foundation_digest(bundle,key)
            policy.require(p['bindings'][key]==current_foundation,'Publication foundation changed without explicit disposition')
            if origin is not None or historical is not None:
                policy.require((historical['foundations'][key] if historical is not None else policy.foundation_digest(origin,key))==current_foundation,'Publication foundation absent from origin configuration')
            policy._eligible(key,bundle,proof); required.update(policy.all_restrictions(bundle,key))
        policy.require(required<=set(p['restrictions']),'Publication lost material limitations')
        policy.require(p['origin_revision']<=bundle['state']['revision'],'Publication refers to future origin')
    return skipped

def recover(root,run,tx_id):
    with locked(run):
        pend=pending(run); target=run/'journal'/tx_id
        policy.require(pend==[target],'Recovery must identify the single pending mutation')
        payload=None
        if not (target/'INTENT.json').exists() and not (target/'PREPARED.json').exists():
            # No canonical effect is allowed before the atomic intent. Preserve
            # incomplete preparation as an explicit aborted historical attempt.
            head=read(run/'HEAD.json'); base=read(run/'versions'/str(head['revision'])/'bundle.json')
            policy.require(head['digest']==policy.digest(base),'Incomplete preparation base corrupt')
            validate_trail(run,base); schema_validate(root,base,run); validate_bridges(run,base)
            preflight_paths(run,base,base)
            write(target/'ABORTED.json',{'tx_id':tx_id,'base_revision':head['revision'],'base_digest':head['digest'],'reason':'Atomic intent was not published; no canonical effects existed','at':now()})
            return load_current(root,run)
        if (target/'INTENT.json').exists():
            intent=read(target/'INTENT.json'); prepared=intent['prepared']; before=intent['before']; after=intent['after']; payload=intent['contract']
            for name,value in [('PREPARED.json',prepared),('before.json',before),('after.json',after)]:
                if (target/name).exists(): policy.require(read(target/name)==value,'Recovery base/result/images differ from atomic intent: '+name)
        else:
            prepared=read(target/'PREPARED.json'); before=read(target/'before.json'); after=read(target/'after.json')
        policy.require(policy.digest(before)==prepared['before_digest'] and policy.digest(after)==prepared['after_digest'],'Recovery journal corrupt')
        head=read(run/'HEAD.json')
        policy.require(head['digest'] in {prepared['before_digest'],prepared['after_digest']},'Recovery base diverged')
        policy.require(prepared['tx_id']==tx_id and prepared['base_revision']==before['state']['revision'] and prepared['result_revision']==before['state']['revision']+1==after['state']['revision'],'Recovery mutation/base/result mismatch')
        policy.require(after['state']['last_mutation_id']==tx_id,'Recovery mutation identity mismatch')
        policy.require(current_profile(root)[0]['id']==after['state']['contract_profile_id'],'Recover with the applicable contracts before adopting a further profile')
        validate_trail(run,before)
        schema_validate(root,after,run,payload)
        validate_bridges(run,after); validate_publications(after,run,require_eligible=after['state']['status']=='complete')
        if after['state']['status']=='complete': policy.close_phase(after,final=True)
        policy.require(after['registries']['history'][:-1]==before['registries']['history'],'Recovery history prefix mismatch')
        event=after['registries']['history'][-1]
        policy.require(event['id']==tx_id and event['base_revision']==before['state']['revision'] and event['result_revision']==after['state']['revision'] and event['before_digest']==policy.digest(before) and event['changed_records']==changed_records(before,after),'Recovery history mutation mismatch')
        validate_prepared(prepared,before,after,event,tx_id)
        preflight_paths(run,before,after,recovery=True)
        # Preflight is complete. Rebuild only missing preparation files; never
        # silently replace contradictory images or recapture changed contracts.
        for name,value in [('PREPARED.json',prepared),('before.json',before),('after.json',after)]:
            if not (target/name).exists(): write(target/name,value)
        if payload:
            profile,files=validate_payload(payload,after['state']['contract_profile_id'])
            preserve_profile(run,profile,files,target/'contract-stage')
        atomic_if_different(run/'versions'/str(after['state']['revision'])/'bundle.json',canonical(after)+b'\n')
        for name,data in mirrors(after).items(): atomic_if_different(safe_path(run,name),data)
        atomic_if_different(run/'HEAD.json',canonical({'revision':after['state']['revision'],'digest':policy.digest(after)})+b'\n')
        write(target/('RECOVERY-'+new_id('r')+'.json'),{'tx_id':tx_id,'strategy':'roll-forward','recovered_at':now(),'process_id':os.getpid()})
        write(target/'COMMITTED.json',{'tx_id':tx_id,'after_digest':prepared['after_digest'],'consolidated_at':now()})
        return load_current(root,run)

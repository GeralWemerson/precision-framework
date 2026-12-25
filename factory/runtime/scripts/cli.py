from __future__ import annotations
import argparse
import base64
import json
import sys
from pathlib import Path
from common import find_repo_root, resolve_run, new_id
import engine

def run_call(function):
    try: function()
    except (ValueError, OSError, KeyError, TypeError) as error:
        details={'status':'rejected-or-pending','error':str(error),'exception_class':type(error).__name__}
        from operational import error_details
        details.update(error_details(error))
        details.update(getattr(error,'interface_context',{}))
        if details['error_code']=='OPERATION_FAILED' and details.get('operational',{}).get('state')=='INVALID/BLOCKED':
            details['error_code']='INVALID_STATE'
        if isinstance(error,OSError):
            for field in ['errno','winerror']:
                value=getattr(error,field,None)
                if value is not None: details[field]=value
            if getattr(error,'filename',None) is not None: details['source']=str(error.filename)
            if getattr(error,'filename2',None) is not None: details['destination']=str(error.filename2)
            details.update(getattr(error,'filesystem_context',{}))
        print(json.dumps(details,ensure_ascii=True),file=sys.stderr)
        raise SystemExit(2)

def parser(description):
    p=argparse.ArgumentParser(description=description)
    p.add_argument('--run'); p.add_argument('--expected-revision',type=int,required=True)
    p.add_argument('--writer-id',default='primary')
    return p

def input_json(value): return json.loads(value if value is not None else sys.stdin.read())
def locations(args):
    root=find_repo_root()
    from operational import require_installation
    require_installation(root)
    return root,resolve_run(root,args.run)
def result(bundle):
    print(json.dumps({'status':'consolidated','run_id':bundle['state']['run_id'],'revision':bundle['state']['revision'],'mutation_id':bundle['state']['last_mutation_id'],
        'reload_required':True,'next_action':'resume.py'},ensure_ascii=True))

def record_main(update=False):
    p=parser('Canonical record mutation with preventive policy and recoverable consolidation')
    p.add_argument('kind',choices=list(engine.policy.REGISTRY)+['recovery-batch'])
    if update: p.add_argument('id')
    p.add_argument('--json',dest='json_text'); p.add_argument('--meta-json')
    args=p.parse_args(); root,run=locations(args); record=input_json(args.json_text)
    if update and record.get('id')!=args.id: raise ValueError('Replacement id must equal target')
    op={'kind':args.kind,'action':'update' if update else 'create','record':record}
    if args.meta_json: op['meta']=json.loads(args.meta_json)
    result(engine.mutate(root,run,args.expected_revision,[op],writer_id=args.writer_id))

def batch_main():
    p=parser('Publish a logical multi-record canonical mutation')
    p.add_argument('--json',dest='json_text'); args=p.parse_args(); root,run=locations(args)
    operations=input_json(args.json_text)
    if not isinstance(operations,list): raise ValueError('Batch input must be an operation list')
    result(engine.mutate(root,run,args.expected_revision,operations,writer_id=args.writer_id))

def transition_main():
    p=parser('Canonical state transitions with operation-specific local user manifestations')
    p.add_argument('event',choices=['SET_RESEARCH_REQUIRED','SEARCH_COMPLETE','AUTHORIZE_SYNTHESIS','REQUIRE_COMPLEMENTARY_SEARCH','PHASE_COMPLETE','AUTHORIZE_NEXT_PHASE','OPEN_AUDIT','COMPLETE_RUN','PAUSE','RESUME','BEGIN_REVIEW','END_REVIEW','ADOPT_CONTRACT'])
    p.add_argument('--research-required',choices=['true','false'])
    origin=p.add_mutually_exclusive_group(); origin.add_argument('--authorization',type=Path)
    origin.add_argument('--authorization-json',help='Bound user manifestation JSON; - reads stdin')
    p.add_argument('--scope-json'); p.add_argument('--reason'); p.add_argument('--user-signal',help='Unbound text cannot replace a recoverable operation-bound user manifestation')
    args=p.parse_args(); root,run=locations(args); arguments={}
    if args.user_signal: raise ValueError('--user-signal lacks message identity and operation binding; supply --authorization or --authorization-json')
    if args.research_required: arguments['research_required']=args.research_required=='true'
    if args.authorization: arguments['authorization']=engine.read(args.authorization)
    if args.authorization_json is not None: arguments['authorization']=input_json(None if args.authorization_json=='-' else args.authorization_json)
    if args.scope_json: arguments['scope']=json.loads(args.scope_json)
    if args.reason: arguments['reason']=args.reason
    result(engine.mutate(root,run,args.expected_revision,event=args.event,arguments=arguments,writer_id=args.writer_id))

def bridge_main(event):
    p=parser('Create a canonical-subordinate historical recovery bridge')
    if event=='checkpoint': p.add_argument('--summary',required=True); p.add_argument('--next-step',required=True)
    else: p.add_argument('--reason',default='manual')
    args=p.parse_args(); root,run=locations(args)
    arguments={k:getattr(args,k) for k in (['summary','next_step'] if event=='checkpoint' else ['reason'])}
    result(engine.mutate(root,run,args.expected_revision,event=event,arguments=arguments,writer_id=args.writer_id))

def publish_main():
    p=parser('Bind an actually delivered artifact to eligible canonical foundations')
    p.add_argument('--file',type=Path,required=True); p.add_argument('--claim-ids',nargs='*',default=[])
    p.add_argument('--decision-ids',nargs='*',default=[]); p.add_argument('--restrictions-json',default='[]')
    args=p.parse_args(); root,run=locations(args)
    with engine.locked(run): before=engine.load_current(root,run)
    pid=new_id('pub'); name='publications/'+pid+args.file.suffix
    raw=args.file.read_bytes(); all_objects=engine.policy.objects(before)
    refs=['claim:'+c for c in args.claim_ids]+['decision:'+d for d in args.decision_ids]
    record={'id':pid,'artifact_ref':name,'sha256':engine.sha(raw),'origin_revision':before['state']['revision'],'origin_digest':engine.policy.digest(before),
            'claim_ids':args.claim_ids,'decision_ids':args.decision_ids,'bindings':{k:engine.policy.foundation_digest(before,k) for k in refs},
            'restrictions':json.loads(args.restrictions_json),'status':'current'}
    result(engine.mutate(root,run,args.expected_revision,[{'kind':'artifact','path':name,'content':base64.b64encode(raw).decode()}, {'kind':'publication','record':record}],writer_id=args.writer_id))

def validation_main():
    p=argparse.ArgumentParser(); p.add_argument('--run'); p.add_argument('--strict',action='store_true'); p.add_argument('--legacy-structural',action='store_true')
    args=p.parse_args(); root,run=locations(args)
    if not run.exists():
        with engine.locked(run): pass
    if engine.read(run/'state.json').get('schema_version')=='0.1' and not any((run/p).exists() for p in ['HEAD.json','versions','journal']):
        legacy_inspect(root,run)
        if args.strict and not args.legacy_structural: raise SystemExit(3)
        return
    with engine.locked(run):
        bundle=engine.load_current(root,run); engine.validate_publications(bundle,run)
        current=engine.policy.objects(bundle); eligibility={}
        for key,obj in current.items():
            if key.startswith(('claim:','decision:')) and obj.get('status') in engine.policy.CURRENT:
                try: engine.policy.eligible(key,bundle); eligibility[key]='eligible'
                except ValueError as error: eligibility[key]=str(error)
        print(json.dumps({'status':'validated','structural':'complete','trail':'coherent','contract_profile_id':bundle['state']['contract_profile_id'],
            'revision':bundle['state']['revision'],'eligibility':eligibility,'scope':'Structural and declared operational contracts; no judgment of academic correctness'},ensure_ascii=True))

def legacy_inspect(root,run):
    from structure import validate
    schemas=root/'runtime/schemas/legacy-0.1'
    for name,schema in [('state.json','run-state.schema.json'),('manifest.json','run-manifest.schema.json')]: validate(engine.read(run/name),engine.read(schemas/schema),name)
    from common import read_jsonl
    for name,schema in list(engine.SCHEMAS.items()):
        if (schemas/schema).exists():
            for item in read_jsonl(run/'registries'/f'{name}.jsonl'): validate(item,engine.read(schemas/schema),name)
    for path in (run/'checkpoints').glob('*.json'): validate(engine.read(path),engine.read(schemas/'checkpoint.schema.json'),str(path))
    print(json.dumps({'status':'legacy-structural-only','structural':'complete-for-preserved-0.1-schemas','operational':'not-established-under-0.2',
        'mutations':'read-only','revision':engine.read(run/'state.json')['revision'],'limitations':['Historical human origins, transactions, contract applicability and publication eligibility were not retroactively established.']},ensure_ascii=True))

def resume_main():
    p=argparse.ArgumentParser(); p.add_argument('--run'); args=p.parse_args(); root,run=locations(args)
    from operational import after_load,blocked,require_installation
    require_installation(root)
    with engine.locked(run):
        try:bundle=engine.load_current(root,run)
        except (ValueError,OSError,KeyError,TypeError) as error:
            error.interface_context=blocked(root,run,error)
            raise
        print(json.dumps({'status':'canonical-bridge-reconstructed','bridge':engine.bridge_data(bundle),'authorization_inferred':False,
            'installation':str(root),'run':str(run),'operational':after_load(root,run,bundle)},ensure_ascii=True))

def recovery_main():
    p=argparse.ArgumentParser(); p.add_argument('--run')
    choice=p.add_mutually_exclusive_group(required=True); choice.add_argument('--tx'); choice.add_argument('--initialization',action='store_true')
    args=p.parse_args(); root,run=locations(args)
    result(engine.recover_initialization(root,run) if args.initialization else engine.recover(root,run,args.tx))

def init_main():
    import re
    p=argparse.ArgumentParser(); p.add_argument('passage'); p.add_argument('--run-id'); p.add_argument('--focus'); p.add_argument('--activate',action='store_true')
    args=p.parse_args(); root=find_repo_root()
    from operational import require_installation
    require_installation(root)
    rid=args.run_id or (re.sub(r'[^a-zA-Z0-9]+','-',args.passage).strip('-').lower()[:48]+'-'+new_id('r'))
    if Path(rid).name!=rid or rid in {'ACTIVE_RUN','.','..'}: raise ValueError('Run id must be a single directory name')
    run=root/'runs'/rid; engine.initialize(root,run,args.passage,args.focus)
    if args.activate: engine.atomic(root/'runs/ACTIVE_RUN',(str(run.relative_to(root))+'\n').encode())
    print(run)

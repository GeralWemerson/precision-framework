"""Presentation only: observations never replace canonical validation."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import engine

def require_installation(root):
    if root.resolve()!=Path(__file__).resolve().parents[2]:
        raise ValueError('Installation selection mismatch: run the command from its installation directory')

def error_details(error):
    if getattr(error,'interface_code',None):
        return {'error_code':error.interface_code,'next_action':error.interface_action}
    message=str(error)
    if message.startswith('Stale canonical base revision'):
        code,action='STALE_REVISION','resume.py; use its new revision'
    elif 'Pending canonical mutation' in message:
        code,action='PENDING_RECOVERY','recover.py --tx TX; then resume.py'
    elif 'Pending initialization' in message:
        code,action='PENDING_INITIALIZATION','recover.py --initialization; then resume.py'
    elif 'Installation selection mismatch' in message:
        code,action='INSTALLATION_MISMATCH','select the installation directory and explicit run'
    else:
        code,action='OPERATION_FAILED','inspect the error; do not continue without a successful resume'
    return {'error_code':code,'next_action':action}

def blocked(root,run,error):
    try:transactions=[p.name for p in engine.pending(run)]
    except (ValueError,OSError,KeyError,TypeError):transactions=[]
    return {'installation':str(root),'run':str(run),'operational':{
        'state':'PENDING-RECOVERY' if transactions else 'INVALID/BLOCKED',
        'canonical':'NOT-ESTABLISHED','can_continue':False,'pending':transactions,
        'load_completed':False,'next_action':error_details(error)['next_action']}}

def after_load(root,run,bundle):
    """Call only after load_current returned under the existing canonical lock."""
    return {'state':'CANONICAL-READY','canonical':'VALIDATED',
        'can_continue':True,'load_completed':True,'pending':[],
        'revision':bundle['state']['revision'],'phase':bundle['state']['phase'],
        'mode':bundle['state']['mode'],'authorization_inferred':False,
        'validation':'integral-canonical-trail',
        'next_action':'continue only within the current phase, eligibility and human authorization gates'}


def inspect(root,run):
    """Strict read-only metadata; deliberately does not take the writing lock."""
    require_installation(root)
    from observation import observe
    return observe(root,run)

def status_main():
    from cli import locations
    parser=argparse.ArgumentParser(description='Read-only metadata status; resume performs complete validation')
    parser.add_argument('--run')
    root,run=locations(parser.parse_args())
    try:observed=inspect(root,run)
    except (ValueError,OSError,KeyError,TypeError) as error:
        error.interface_context=blocked(root,run,error)
        raise
    print(json.dumps(observed,ensure_ascii=True))

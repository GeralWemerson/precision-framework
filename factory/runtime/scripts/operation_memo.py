"""Exact computational memo, scoped to one continuously held canonical lock.

No I/O result is cached. Every input tree is checked again before a hit.
Only plain JSON bundles qualify; unsupported values take the original encoder.
"""
from contextlib import contextmanager
from contextvars import ContextVar
import hashlib,math,os,threading
CURRENT=ContextVar('precision_operation_memo',default=None)
LIMIT=192*1024*1024
class Unsupported(Exception):pass
def signature(value,active=None):
    typ=type(value)
    if typ in (str,int,bool,type(None)):return (typ,value)
    if typ is float:
        if not math.isfinite(value):raise Unsupported()
        return (float,value.hex())
    if typ not in (dict,list,tuple):raise Unsupported()
    active=set() if active is None else active
    ident=id(value)
    if ident in active:raise Unsupported()
    active.add(ident)
    try:
        if typ is dict:return (dict,tuple((signature(k,active),signature(v,active)) for k,v in value.items()))
        return (typ,tuple(signature(v,active) for v in value))
    finally:active.remove(ident)
@contextmanager
def operation():
    token=CURRENT.set({'pid':os.getpid(),'thread':threading.get_ident(),'entries':{},'hashes':{},'bytes':0})
    try:yield
    finally:CURRENT.reset(token)
def state():
    s=CURRENT.get()
    return s if s and s['pid']==os.getpid() and s['thread']==threading.get_ident() else None
def canonical(value,uncached):
    s=state()
    if not s or type(value) is not dict or type(value.get('artifacts')) is not dict or type(value.get('state')) is not dict:return uncached(value)
    try:sig=signature(value)
    except (Unsupported,RecursionError):return uncached(value)
    old=s['entries'].get(id(value))
    if old and old[0] is value and old[1]==sig:return old[2]
    raw=uncached(value)
    if 64*1024<=len(raw)<=96*1024*1024:
        if old:
            s['bytes']-=len(old[2]);s['hashes'].pop(id(old[2]),None);del s['entries'][id(value)]
        if len(s['entries'])>=16 or s['bytes']+len(raw)>LIMIT:
            s['entries'].clear();s['hashes'].clear();s['bytes']=0
        s['entries'][id(value)]=(value,sig,raw);s['hashes'][id(raw)]=(raw,None);s['bytes']+=len(raw)
    return raw
def sha256(raw):
    s=state();entry=s['hashes'].get(id(raw)) if s else None
    if entry and entry[0] is raw:
        if entry[1] is None:s['hashes'][id(raw)]=(raw,hashlib.sha256(raw).hexdigest())
        return s['hashes'][id(raw)][1]
    return hashlib.sha256(raw).hexdigest()

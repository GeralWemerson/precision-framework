"""Static distribution verification. Does not load runs or change core gates."""
from __future__ import annotations
import argparse
import hashlib
import json
import ntpath
import os
from pathlib import Path, PurePosixPath
import stat
import sys
sys.dont_write_bytecode=True
IDENTITY='DISTRIBUTION_IDENTITY.json'
FORMAT='precision-factory-distribution-v1'
MUTABLE={'runs','.r-authority','deliveries'}
FORBIDDEN={'runs','.r-authority','.r','.scratch','scratch','oracle','baseline','baselines','evidence','audit','qa','tmp','work','private','logs','__pycache__','evals','architecture'}
BIND=['format','distribution_version','runtime_source','source_provenance','runtime_compatibility','supported_environment','inventory','inventory_sha256']
class DistributionError(ValueError):pass
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')
def digest(v):return hashlib.sha256(canon(v)).hexdigest()
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise DistributionError('Duplicate JSON key: '+k)
        d[k]=v
    return d
def decode(raw):return json.loads(raw,object_pairs_hook=unique)
def safe_name(name):
    if not isinstance(name,str) or not name:raise DistributionError('Empty/non-string relative path')
    p=PurePosixPath(name)
    if p.is_absolute() or p.as_posix()!=name or '\\' in name:raise DistributionError('Path is not normalized and relative: '+name)
    for part in name.split('/'):
        if part in {'','.','..'} or part.rstrip(' .')!=part or any(ord(c)<32 or c in '<>:"|?*' for c in part):raise DistributionError('Unsafe path component: '+name)
        if os.path.isreserved(part):raise DistributionError('Reserved Windows path: '+name)
    return name
def folded(name):return ntpath.normcase(name.replace('/','\\'))
def metadata(raw):return {'type':'file','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def check_identity(identity,expected_id=None):
    if not isinstance(identity,dict) or identity.get('format')!=FORMAT:raise DistributionError('Unsupported distribution identity')
    inv=identity.get('inventory')
    if not isinstance(inv,dict) or not inv:raise DistributionError('Distribution inventory absent')
    seen={folded(IDENTITY):'file'}
    for name,row in inv.items():
        safe_name(name);fold=folded(name)
        if fold in seen:raise DistributionError('Case/path collision: '+name)
        if not isinstance(row,dict) or row.get('type') not in {'file','directory'}:raise DistributionError('Invalid inventory type')
        if name.split('/')[0].lower() in FORBIDDEN or name.startswith('runtime/tests/') or name=='TEST_INPUTS.json':raise DistributionError('Forbidden factory payload: '+name)
        if row['type']=='file':
            if type(row.get('bytes')) is not int or row['bytes']<0 or not isinstance(row.get('sha256'),str) or len(row['sha256'])!=64 or any(c not in '0123456789abcdef' for c in row['sha256']):raise DistributionError('Invalid file digest/size')
        elif row.get('bytes')!=0 or row.get('sha256') is not None:raise DistributionError('Directories have no retroactive byte digest')
        seen[fold]=row['type']
    for name in inv:
        for parent in PurePosixPath(name).parents:
            if parent.as_posix()=='.':continue
            if seen.get(folded(parent.as_posix()))!='directory':raise DistributionError('Missing/wrong parent type: '+name)
    if identity.get('inventory_sha256')!=digest(inv):raise DistributionError('Inventory digest mismatch')
    actual='DIST1-'+digest({k:identity[k] for k in BIND})
    if identity.get('distribution_id')!=actual:raise DistributionError('Distribution identity digest mismatch')
    if expected_id is not None and expected_id!=actual:raise DistributionError('Distribution differs from expected external identity')
    return inv
def check_root(root):
    root=Path(root).absolute()
    if not root.is_dir():raise DistributionError('Package root must be a directory')
    for p in [root,*root.parents]:
        if getattr(p.lstat(),'st_file_attributes',0)&1024:raise DistributionError('Root/ancestor reparse point rejected')
    return root
def verify_tree(root,expected_id=None,factory=True):
    root=check_root(root);identity_path=root/IDENTITY
    if not identity_path.is_file() or getattr(identity_path.lstat(),'st_file_attributes',0)&1024:raise DistributionError('Distribution identity missing/wrong type')
    identity=decode(identity_path.read_bytes());inv=check_identity(identity,expected_id)
    actual={};errors=[];seen={};ids={};todo=[root]
    while todo:
        p=todo.pop();name=p.relative_to(root).as_posix()
        if name=='.':
            with os.scandir(p) as scan:todo.extend(Path(e.path) for e in scan)
            continue
        safe_name(name)
        if not factory and name.split('/')[0] in MUTABLE:continue
        s=p.lstat()
        if getattr(s,'st_file_attributes',0)&1024:raise DistributionError('Reparse point in static scope: '+name)
        fold=folded(name)
        if fold in seen:raise DistributionError('Actual case collision: '+name)
        seen[fold]=name
        if stat.S_ISDIR(s.st_mode):
            actual[name]={'type':'directory','bytes':0,'sha256':None}
            with os.scandir(p) as scan:todo.extend(Path(e.path) for e in scan)
        elif stat.S_ISREG(s.st_mode):
            if s.st_nlink!=1:raise DistributionError('Hardlink outside/inside static scope rejected: '+name)
            inode=(s.st_dev,s.st_ino)
            if s.st_ino and inode in ids:raise DistributionError('Hardlink/static alias: '+name)
            ids[inode]=name
            raw=p.read_bytes();end=p.lstat()
            if (s.st_size,s.st_mtime_ns,s.st_ino)!=(end.st_size,end.st_mtime_ns,end.st_ino):raise DistributionError('Static file changed while reading')
            actual[name]=metadata(raw)
        else:raise DistributionError('Special file in static scope')
        if not p.resolve().is_relative_to(root.resolve()):raise DistributionError('Path escapes package root')
    payload={n:v for n,v in actual.items() if n!=IDENTITY}
    missing=sorted(set(inv)-set(payload));unexpected=sorted(set(payload)-set(inv))
    mismatched=sorted(n for n in set(inv)&set(payload) if inv[n]!=payload[n])
    if missing or unexpected or mismatched:raise DistributionError(json.dumps({'missing':missing,'unexpected':unexpected,'type_size_or_digest_mismatch':mismatched}))
    factory_state=decode((root/'FACTORY_STATE.json').read_bytes())
    for k in ['runs_included','authority_included','canonical_state_included','history_included','secrets_included']:
        if factory_state.get(k) is not False:raise DistributionError('Invalid factory declaration: '+k)
    return {'status':'distribution-verified','distribution_id':identity['distribution_id'],
            'distribution_version':identity['distribution_version'],'runtime_source_version':identity['runtime_source']['version'],
            'files':sum(v['type']=='file' for v in actual.values()),'directories':sum(v['type']=='directory' for v in actual.values()),
            'mode':'factory-state' if factory else 'static-installed-scope','runtime_state_validated':False,
            'inventory_self_exclusion':'Identity verifies its own bound digest; external full package inventory also records the identity file SHA-256.'}
def main():
    p=argparse.ArgumentParser(description='Verify the clean DIST inventory; never certify canonical readiness')
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--expect-id');p.add_argument('--installed',action='store_true')
    a=p.parse_args();print(json.dumps(verify_tree(a.root,a.expect_id,not a.installed),ensure_ascii=True))
if __name__=='__main__':
    try:main()
    except (DistributionError,ValueError,OSError,KeyError,TypeError) as e:
        print(json.dumps({'status':'distribution-rejected','error':str(e)},ensure_ascii=True),file=sys.stderr);raise SystemExit(2)

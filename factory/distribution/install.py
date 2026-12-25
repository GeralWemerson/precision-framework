"""Install a verified factory payload into a new/empty target, never an existing run."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
import zipfile
sys.dont_write_bytecode=True
from verify import IDENTITY, DistributionError, check_identity, check_root, decode, folded, safe_name, verify_tree

def inspect_zip(archive,expected):
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist();seen={};identity=None
        for info in entries:
            name=info.filename[:-1] if info.is_dir() else info.filename;safe_name(name)
            fold=folded(name)
            if fold in seen:raise DistributionError('Archive duplicate/case collision: '+name)
            seen[fold]=info
            kind=(info.external_attr>>16)&0o170000
            if kind not in {0,stat.S_IFREG,stat.S_IFDIR}:raise DistributionError('Archive special/link entry rejected')
            if kind and kind!=(stat.S_IFDIR if info.is_dir() else stat.S_IFREG):raise DistributionError('Archive attribute/name type disagreement')
            if info.flag_bits&1:raise DistributionError('Encrypted archive not a public factory package')
            if info.is_dir() and info.file_size:raise DistributionError('Directory archive entry has content')
            if name==IDENTITY and not info.is_dir():identity=decode(z.read(info))
        if identity is None:raise DistributionError('Archive identity absent')
        inv=check_identity(identity,expected)
        expected_names=set(inv)|{IDENTITY};actual_names={i.filename.rstrip('/') for i in entries}
        if actual_names!=expected_names:raise DistributionError('Archive entry set differs from distribution inventory')
        for info in entries:
            name=info.filename.rstrip('/')
            if name==IDENTITY:continue
            row=inv[name]
            if info.is_dir()!=(row['type']=='directory'):raise DistributionError('Archive type mismatch: '+name)
            if not info.is_dir():
                import hashlib
                raw=z.read(info)
                if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:raise DistributionError('Archive size/hash mismatch: '+name)
        return identity
def install(target,expected,source=None,archive=None):
    target=Path(target).absolute()
    if target.exists():
        if not target.is_dir() or any(target.iterdir()) or getattr(target.lstat(),'st_file_attributes',0)&1024:raise DistributionError('Install target must be new or empty; never overwrite')
    check_root(target.parent)
    if source:
        source=check_root(source);verified=verify_tree(source,expected,True);identity=decode((source/IDENTITY).read_bytes())
        if source==target or target.is_relative_to(source) or source.is_relative_to(target):raise DistributionError('Source and target must not overlap')
    else:identity=inspect_zip(archive,expected)
    stage=Path(tempfile.mkdtemp(prefix='.factory-install-',dir=target.parent))
    inv=identity['inventory']
    for name,row in sorted(inv.items(),key=lambda p:(len(Path(p[0]).parts),p[0])):
        if row['type']=='directory':(stage/name).mkdir()
    if source:
        for name,row in inv.items():
            if row['type']=='file':shutil.copyfile(source/name,stage/name)
        shutil.copyfile(source/IDENTITY,stage/IDENTITY)
    else:
        with zipfile.ZipFile(archive) as z:
            for name in [n for n,v in inv.items() if v['type']=='file']+[IDENTITY]:(stage/name).write_bytes(z.read(name))
    verified=verify_tree(stage,expected,True)
    if target.exists():target.rmdir() # only a caller-specified, verified empty directory
    os.replace(stage,target)
    return {'status':'factory-installed','target':str(target),'distribution_id':verified['distribution_id'],
            'run_or_authority_created':False,'scope':'Only verified static payload; initialize a new run through the existing public CLI.'}
def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--source-dir',type=Path);g.add_argument('--archive',type=Path)
    p.add_argument('--target',type=Path,required=True);p.add_argument('--expect-id',required=True);a=p.parse_args()
    print(json.dumps(install(a.target,a.expect_id,a.source_dir,a.archive),ensure_ascii=True))
if __name__=='__main__':
    try:main()
    except (DistributionError,ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile) as e:
        print(json.dumps({'status':'installation-rejected','error':str(e)},ensure_ascii=True),file=sys.stderr);raise SystemExit(2)

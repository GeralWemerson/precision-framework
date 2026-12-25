"""Frozen-file inspection; canonical validation remains in engine."""
from __future__ import annotations
import hashlib,json,platform,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def identity_digest(identity):
    bound={k:identity[k] for k in ['version','profile_id','files','supported_environment','test_inputs_sha256']}
    return 'HARD1-'+hashlib.sha256(json.dumps(bound,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')).hexdigest()

def fail(code,message,action):
    error=ValueError(message);error.interface_code=code;error.interface_action=action;raise error

def selected_root():
    from common import find_repo_root
    from operational import require_installation
    root=find_repo_root();require_installation(root);return root

def inspect_package(root):
    try:
        identity=json.loads((root/'CANDIDATE_IDENTITY.json').read_text(encoding='utf-8'))
        files=identity['files']
        if not isinstance(files,dict):raise ValueError('Frozen file inventory must be an object')
        if identity_digest(identity)!=identity['candidate_id']:raise ValueError('Candidate identity binding differs')
        for name,item in files.items():
            path=root/name
            if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or path.is_junction():raise ValueError('Unsafe frozen file path')
            raw=path.read_bytes()
            if len(raw)!=item['bytes'] or hashlib.sha256(raw).hexdigest()!=item['sha256']:raise ValueError('Frozen file differs: '+name)
        # Catch added runtime/contracts as well as changed declared files. Caches
        # excluded by the unchanged captured-profile algorithm are not source.
        for directory in ['runtime','.agents','.codex','docs']:
            for path in (root/directory).rglob('*'):
                if path.is_file() and '__pycache__' not in path.parts and path.suffix not in {'.pyc','.tmp'}:
                    if path.relative_to(root).as_posix() not in files:raise ValueError('Undeclared static component')
        import engine
        profile,_=engine.current_profile(root)
        if profile['id']!=identity['profile_id'] or profile['package']!=identity['version']:raise ValueError('Installed profile/version differs')
        manifest=json.loads((root/'MANIFEST.json').read_text(encoding='utf-8'))
        catalog=json.loads((root/'CHECKSUMS.json').read_text(encoding='utf-8'))
        if manifest['version']!=catalog['package_version'] or manifest['version']!=identity['version']:raise ValueError('Package identities disagree')
        if catalog['algorithm']!='sha256' or len({x['path'] for x in catalog['files']})!=len(catalog['files']):raise ValueError('Invalid package catalog')
        for entry in catalog['files']:
            if entry['path'] not in files or entry['sha256']!=files[entry['path']]['sha256'] or entry['bytes']!=files[entry['path']]['bytes']:raise ValueError('Catalog/frozen inventory differ')
        expected=identity['supported_environment']
        if platform.system()!='Windows' or struct.calcsize('P')!=8 or sys.implementation.name!='cpython' or tuple(sys.version_info[:3])!=tuple(expected['python_version_info']):raise ValueError('Unsupported platform/Python; use the declared Windows x64 CPython build')
        return identity
    except (ValueError,OSError,KeyError,TypeError) as error:
        if getattr(error,'interface_code',None):raise
        error.interface_code='INSTALLATION_INVALID';error.interface_action='Restore the exact frozen software package; then verify_installation.py'
        raise

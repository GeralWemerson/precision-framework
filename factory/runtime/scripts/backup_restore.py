"""Whole-file and directory backup/restore; canonical validation stays in engine."""
from __future__ import annotations
import hashlib,json,os,uuid,zipfile
from pathlib import Path,PurePosixPath
import engine
from installation import fail,inspect_package

FORMAT='precision-private-canonical-backup-v3'
def metadata(raw):return {'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
def inventory_digest(files,directories):
    return hashlib.sha256(json.dumps({'files':files,'directories':sorted(directories)},sort_keys=True,separators=(',',':')).encode()).hexdigest()
def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate manifest object key')
        result[key]=value
    return result
def logical_path(name,directory=False):
    if not isinstance(name,str) or not name:raise ValueError('Empty/non-string backup path')
    path=PurePosixPath(name)
    if path.is_absolute() or path.as_posix()!=name:raise ValueError('Backup path is not normalized and relative')
    for part in name.split('/'):
        if not part or part in {'.','..'} or part.endswith((' ','.')) or any(ord(c)<32 or c in '<>:"\\|?*' for c in part):raise ValueError('Invalid backup path component')
        if os.path.isreserved(part):raise ValueError('Reserved Windows backup name')
    allowed=(name.startswith('run/') or (directory and name=='run')) and not (name=='run/.r' or name.startswith('run/.r/'))
    if not allowed:raise ValueError('Backup path outside supported roots')
    return name
def validate_structure(files,directories):
    if not isinstance(files,dict) or not isinstance(directories,list):raise ValueError('Invalid backup inventory types')
    seen={}
    for name,kind in [(n,'directory') for n in directories]+[(n,'file') for n in files]:
        logical_path(name,kind=='directory');fold=name.casefold()
        if fold in seen:raise ValueError('Duplicate or file/directory collision in backup inventory')
        seen[fold]=kind
    if 'run' not in directories:raise ValueError('Backup run root directory absent')
    for name in list(files)+directories:
        for parent in PurePosixPath(name).parents:
            if parent.as_posix()=='.':continue
            if seen.get(parent.as_posix().casefold())!='directory':raise ValueError('Declared parent directory absent or collides with a file')

def backup(root,run,output):
    identity=inspect_package(root)
    if output.resolve().is_relative_to(run.resolve()):fail('BACKUP_DESTINATION_INVALID','Backup destination must be outside the run','Choose a private external backup location')
    with engine.locked(run):
        bundle=engine.load_current(root,run);files={};directories={'run'}
        for p in sorted(run.rglob('*')):
            # Retired sidecars are historical data, never restored as live components.
            if p.relative_to(run).parts[0]=='.r':continue
            if p.is_symlink() or p.is_junction():fail('BACKUP_INVALID','Linked backup input refused','Use regular canonical files/directories')
            name='run/'+p.relative_to(run).as_posix()
            if p.is_dir():directories.add(name)
            elif p.is_file() and p.name!='.writer.lock':files[name]=p.read_bytes()
        directories=sorted(directories);entries={n:metadata(v) for n,v in files.items()}
        validate_structure(entries,directories)
        header={'format':FORMAT,'candidate_id':identity['candidate_id'],
          'profile_id':bundle['state']['contract_profile_id'],'run_id':run.name,'revision':bundle['state']['revision'],
          'head':engine.read(run/'HEAD.json'),'source_installation':str(root.resolve()),'source_run':str(run.resolve()),
          'files':entries,'directories':directories,'inventory_sha256':inventory_digest(entries,directories),
          'scope':'Private canonical backup. Explicit file/directory inventory; retired sidecars excluded; software kept separately.'}
        with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
            z.writestr('BACKUP_MANIFEST.json',json.dumps(header,ensure_ascii=False,indent=2)+'\n')
            for name in directories:z.writestr(name+'/',b'')
            for name,raw in files.items():z.writestr(name,raw)
    return {'status':'private-backup-created','revision':header['revision'],'files':len(files),'directories':len(directories),
            'classification':'PRIVATE','software_included':False,'format':FORMAT}

def read_backup(path):
    try:
        with zipfile.ZipFile(path) as z:
            names=z.namelist()
            if len(names)!=len(set(names)):raise ValueError('Duplicate backup archive entry')
            manifest_info=z.getinfo('BACKUP_MANIFEST.json')
            if manifest_info.is_dir() or ((manifest_info.external_attr>>16)&0o170000) not in {0,0o100000}:raise ValueError('Backup manifest file type differs')
            header=json.loads(z.read(manifest_info),object_pairs_hook=unique_object)
            if not isinstance(header,dict):raise ValueError('Backup manifest must be an object')
            if header['format']!=FORMAT:
                fail('BACKUP_FORMAT_UNSUPPORTED','Backup format is not the canonical-only v3 contract','Use this candidate canonical v3 backup; preserve older archives with their exact software')
            directories=header['directories'];entries=header['files'];validate_structure(entries,directories)
            expected=set(entries)|{n+'/' for n in directories}|{'BACKUP_MANIFEST.json'}
            if set(names)!=expected:raise ValueError('Backup file/directory archive inventory differs')
            if inventory_digest(entries,directories)!=header['inventory_sha256']:raise ValueError('Backup manifest inventory digest differs')
            for name in directories:
                info=z.getinfo(name+'/');kind=(info.external_attr>>16)&0o170000
                if not info.is_dir() or kind not in {0,0o040000} or z.read(info)!=b'':raise ValueError('Backup directory type/content differs')
            files={}
            for name,item in entries.items():
                info=z.getinfo(name);kind=(info.external_attr>>16)&0o170000
                if info.is_dir() or kind not in {0,0o100000}:raise ValueError('Backup file type differs')
                if not isinstance(item,dict) or set(item)!={'bytes','sha256'} or type(item['bytes']) is not int or item['bytes']<0:raise ValueError('Invalid backup file metadata')
                raw=z.read(info)
                if metadata(raw)!=item:raise ValueError('Backup bytes differ: '+name)
                files[name]=raw
            for name in ['candidate_id','profile_id','run_id','source_installation','source_run']:
                if not isinstance(header[name],str) or not header[name]:raise ValueError('Invalid backup context metadata')
            if type(header['revision']) is not int or header['revision']<0:raise ValueError('Invalid backup revision metadata')
            if 'run/HEAD.json' not in files or json.loads(files['run/HEAD.json'])!=header['head']:raise ValueError('Backup HEAD metadata differs')
            return header,files
    except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile) as error:
        if not getattr(error,'interface_code',None):
            error.interface_code='BACKUP_INVALID';error.interface_action='Use the complete trusted canonical v3 backup; no files were authorized for restore'
        raise

def restore(root,run,path):
    identity=inspect_package(root);header,files=read_backup(path)
    if header['candidate_id']!=identity['candidate_id']:fail('INSTALLATION_INVALID','Backup belongs to another frozen software candidate','Install its exact software, or use a separately authorized migration procedure')
    if run.exists():fail('RESTORE_DESTINATION_NOT_EMPTY','Existing run will not be overwritten or rolled back','Restore into an empty destination; preserve current canonical history')
    if run.name!=header['run_id']:fail('BACKUP_INVALID','Restore run id must equal the backed-up run id','Use the backed-up run id in a new or empty installation')
    stage=run.parent/('.restore-'+uuid.uuid4().hex+'.stage')
    stage.mkdir(parents=True,exist_ok=False)
    for name in header['directories']:
        if name.startswith('run/'):(stage/name[4:]).mkdir(parents=True,exist_ok=True)
    for name,raw in files.items():
        if not name.startswith('run/'):continue
        target=stage/name[4:]
        if not target.resolve().is_relative_to(stage.resolve()):raise ValueError('Restore path escaped staging')
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    os.replace(stage,run)
    return {'status':'backup-restored-reload-required','revision_backed_up':header['revision'],
            'canonical_only':True,'reload_required':True,
            'next_action':'resume.py','scope':'Whole saved file/directory structure restored to an empty run; readiness is not certified by restore'}

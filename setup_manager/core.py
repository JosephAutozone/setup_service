"""Generic project manifest and non-destructive environment checks."""
import json
import os
import re
import sys
from pathlib import Path

ID = re.compile(r'^[A-Za-z0-9_-]{1,64}$')
MODULES = {'email_service','oracle_connector','file_manager'}

def read_manifest(path):
    path=Path(path).expanduser().resolve(strict=True)
    obj=json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(obj,dict) or obj.get('schema_version')!=1:
        raise ValueError('Expected schema_version=1.')
    if not isinstance(obj.get('project_id'),str) or not ID.fullmatch(obj['project_id']):
        raise ValueError('Invalid project_id.')
    if not isinstance(obj.get('project_name'),str) or not obj['project_name'].strip():
        raise ValueError('project_name required.')
    if not isinstance(obj.get('python_version'),str) or not re.fullmatch(r'\d+\.\d+',obj['python_version']):
        raise ValueError('python_version must be major.minor.')
    req=obj.get('requirements_file','requirements.txt')
    if not isinstance(req,str) or not req or Path(req).name!=req or req in ('.','..') or '/' in req or '\\' in req:
        raise ValueError('requirements_file must be a filename.')
    mods=obj.get('modules',[])
    if not isinstance(mods,list) or any(not isinstance(m,str) or m not in MODULES for m in mods) or len(set(mods))!=len(mods):
        raise ValueError('Invalid modules.')
    email=obj.get('email',{})
    if not isinstance(email,dict):
        raise ValueError('email must be an object.')
    if 'email_service' not in mods and email:
        raise ValueError('email settings require email_service module.')
    reg=email.get('variables_registry')
    if reg is not None and (not isinstance(reg,str) or not reg or Path(reg).name!=reg or '/' in reg or '\\' in reg):
        raise ValueError('variables_registry must be a filename.')
    return path,obj

def inspect_project(manifest_path,project_root=None):
    path,obj=read_manifest(manifest_path)
    root=Path(project_root).expanduser().resolve(strict=True) if project_root else path.parent
    if not root.is_dir(): raise ValueError('Project root is not a directory.')
    checks=[]
    def add(name,status,detail): checks.append({'name':name,'status':status,'detail':detail})
    current=f'{sys.version_info.major}.{sys.version_info.minor}'
    add('python','OK' if current==obj['python_version'] else 'ACTION_REQUIRED',f"Expected {obj['python_version']}; running {current}")
    venv=root/'.venv'
    if not venv.exists(): add('virtual_environment','NOT_INSTALLED','.venv not found')
    elif not venv.is_dir() or not (venv/'pyvenv.cfg').is_file() or (venv/'.setup_incomplete').exists():
        add('virtual_environment','REPAIR_REQUIRED','Incomplete or invalid .venv')
    else: add('virtual_environment','PRESENT','venv marker found; package health not verified')
    req=root/obj.get('requirements_file','requirements.txt')
    add('requirements','PRESENT' if req.is_file() else 'ACTION_REQUIRED','File found' if req.is_file() else 'File missing')
    for mod in obj.get('modules',[]):
        if mod=='email_service':
            add(mod,'NOT_CHECKED','Use --check-email for API-based validation')
        else: add(mod,'NOT_CHECKED','Adapter not implemented in V0.3')
    return {'schema_version':1,'project_id':obj['project_id'],'project_name':obj['project_name'],
            'project_root':str(root),'mode':'READ_ONLY','checks':checks}

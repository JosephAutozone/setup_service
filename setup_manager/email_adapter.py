"""Adapter uses only Email Service public API; never accesses its profile files."""
import importlib
from pathlib import Path
from .core import read_manifest

class EmailServiceUnavailable(RuntimeError):
    pass

def _resolve(manifest_path,project_root=None):
    path,obj=read_manifest(manifest_path)
    if 'email_service' not in obj.get('modules',[]):
        raise ValueError('Project does not declare email_service.')
    root=Path(project_root).expanduser().resolve(strict=True) if project_root else path.parent
    registry=obj.get('email',{}).get('variables_registry')
    if registry:
        registry=root/registry
        if not registry.is_file(): raise FileNotFoundError(f'Variable registry missing: {registry}')
    return obj,registry

def _api():
    try:
        api=importlib.import_module('finance_email_service')
    except ImportError as exc:
        raise EmailServiceUnavailable('Email Service not importable in this Python environment. Install it in the project venv.') from exc
    if not callable(getattr(api,'check_configuration',None)) or not callable(getattr(api,'configure',None)):
        raise EmailServiceUnavailable('Email Service public API is incompatible.')
    return api

def check_email(manifest_path,project_root=None):
    obj,_=_resolve(manifest_path,project_root)
    api=_api()
    ready=api.check_configuration(obj['project_id'])
    return {'module':'email_service','project_id':obj['project_id'],
            'status':'READY' if ready else 'SETUP_REQUIRED'}

def configure_email(manifest_path,project_root=None):
    """Explicit interactive action; never sends email or installs dependencies."""
    obj,registry=_resolve(manifest_path,project_root)
    api=_api()
    ready=api.configure(obj['project_id'],obj['project_name'],variable_registry=registry)
    return {'module':'email_service','project_id':obj['project_id'],
            'status':'READY' if ready else 'SETUP_REQUIRED'}

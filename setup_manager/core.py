"""Read-only manifest validation and environment detection."""
import json
import os
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

IDENTIFIER = re.compile(r'^[A-Za-z0-9_-]{1,64}$')
SUPPORTED_MODULES = {'email_service', 'oracle_connector', 'file_manager'}

@dataclass(frozen=True)
class Check:
    name: str
    status: str
    detail: str


def read_manifest(path):
    path = Path(path).expanduser().resolve(strict=True)
    if not path.is_file() or path.suffix.lower() != '.json':
        raise ValueError('Manifest must be a JSON file.')
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('schema_version') != 1:
        raise ValueError('Expected schema_version=1.')
    if not isinstance(data.get('project_id'), str) or not IDENTIFIER.fullmatch(data['project_id']):
        raise ValueError('Invalid project_id.')
    if not isinstance(data.get('project_name'), str) or not data['project_name'].strip():
        raise ValueError('project_name is required.')
    if not isinstance(data.get('python_version'), str) or not re.fullmatch(r'\d+\.\d+', data['python_version']):
        raise ValueError('python_version must be major.minor, e.g. 3.11.')
    requirements = data.get('requirements_file', 'requirements.txt')
    if not isinstance(requirements, str) or not requirements or Path(requirements).name != requirements or requirements in ('.', '..'):
        raise ValueError('requirements_file must be a filename inside the project root.')
    modules = data.get('modules', [])
    if not isinstance(modules, list) or len(modules) != len(set(str(x) for x in modules)) or any(not isinstance(x, str) or x not in SUPPORTED_MODULES for x in modules):
        raise ValueError('modules must be a unique list of supported identifiers.')
    return path, data


def inspect_project(manifest_path, project_root=None):
    manifest_path, data = read_manifest(manifest_path)
    root = Path(project_root).expanduser().resolve(strict=True) if project_root else manifest_path.parent
    if not root.is_dir():
        raise ValueError('Project root is not a directory.')
    checks = []
    expected = tuple(int(x) for x in data['python_version'].split('.'))
    actual = sys.version_info[:2]
    checks.append(Check('python', 'OK' if actual == expected else 'ACTION_REQUIRED',
                        f'Expected {expected[0]}.{expected[1]}; running {actual[0]}.{actual[1]}'))
    venv = root / '.venv'
    venv_cfg = venv / 'pyvenv.cfg'
    if not venv.exists():
        checks.append(Check('virtual_environment', 'NOT_INSTALLED', '.venv not found'))
    elif not venv.is_dir() or not venv_cfg.is_file():
        checks.append(Check('virtual_environment', 'REPAIR_REQUIRED', '.venv exists but pyvenv.cfg is missing'))
    else:
        checks.append(Check('virtual_environment', 'PRESENT', 'venv marker found; package health not verified'))
    req = root / data.get('requirements_file', 'requirements.txt')
    checks.append(Check('requirements', 'PRESENT' if req.is_file() else 'ACTION_REQUIRED',
                        'Requirements file found; packages not installed or validated' if req.is_file() else 'Requirements file missing'))
    for module in data.get('modules', []):
        if module == 'email_service':
            local = Path(os.environ.get('LOCALAPPDATA') or Path.home()/'.config')
            profile = local / 'FinanceEmailService' / 'profiles' / data['project_id']
            required = ('email_config.json', 'subject.txt', 'body.txt')
            present = all((profile / name).is_file() for name in required)
            checks.append(Check(module, 'PRESENT' if present else 'SETUP_REQUIRED',
                                'Profile files found; content not validated' if present else 'Email profile not configured'))
        else:
            checks.append(Check(module, 'NOT_CHECKED', 'Adapter will be added during integration'))
    return {'schema_version': 1, 'project_id': data['project_id'], 'project_name': data['project_name'],
            'project_root': str(root), 'mode': 'READ_ONLY', 'checks': [asdict(c) for c in checks]}

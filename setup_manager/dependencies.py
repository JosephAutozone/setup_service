"""Conservative per-project venv preparation; no global pip changes."""
import re
import subprocess
import sys
from pathlib import Path
PIN=re.compile(r'^([A-Za-z0-9][A-Za-z0-9_.-]*)==([A-Za-z0-9][A-Za-z0-9_.!+\-]*)$')

def read_pins(path):
    pins=[]; seen=set()
    for i,line in enumerate(Path(path).read_text(encoding='utf-8-sig').splitlines(),1):
        value=line.split('#',1)[0].strip()
        if not value: continue
        m=PIN.fullmatch(value)
        if not m: raise ValueError(f'Unsupported requirement on line {i}: use package==version.')
        name=m.group(1).lower().replace('_','-').replace('.','-')
        if name in seen: raise ValueError(f'Duplicate dependency: {name}')
        seen.add(name); pins.append(value)
    return pins

def prepare_environment(root,requirements_file,expected_version,apply=False,runner=subprocess.run):
    root=Path(root).resolve(strict=True)
    if Path(requirements_file).name!=requirements_file or '/' in requirements_file or '\\' in requirements_file:
        raise ValueError('Invalid requirements filename.')
    req=root/requirements_file
    pins=read_pins(req)
    venv=root/'.venv'; python=venv/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
    marker=venv/'.setup_incomplete'
    if not apply:
        return {'status':'PLAN_ONLY','venv':str(venv),'requirements':pins}
    current=f'{sys.version_info.major}.{sys.version_info.minor}'
    if current!=expected_version: raise RuntimeError(f'Python {expected_version} required; running {current}')
    if venv.exists():
        if marker.exists() or not python.is_file(): raise RuntimeError('Existing environment incomplete; no changes made.')
        return {'status':'ALREADY_PRESENT','venv':str(venv),'detail':'Dependency health not verified.'}
    try:
        runner([sys.executable,'-m','venv',str(venv)],check=True,timeout=180)
        if not python.is_file(): raise RuntimeError('venv interpreter missing.')
        marker.write_text('Setup incomplete\n',encoding='utf-8')
        if pins:
            runner([str(python),'-m','pip','install','--disable-pip-version-check','-r',str(req)],check=True,timeout=900)
        runner([str(python),'-m','pip','check'],check=True,timeout=120)
        marker.unlink()
        return {'status':'INSTALLED','venv':str(venv),'packages_requested':len(pins)}
    except (OSError,RuntimeError,subprocess.CalledProcessError,subprocess.TimeoutExpired) as exc:
        if venv.is_dir(): marker.write_text('Setup incomplete; manual repair required\n',encoding='utf-8')
        raise RuntimeError(f'Setup incomplete; preserved environment: {exc}') from exc

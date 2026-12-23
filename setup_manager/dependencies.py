"""Conservative per-project venv preparation. No global pip changes."""
import re
import subprocess
import sys
from pathlib import Path

PIN = re.compile(r'^([A-Za-z0-9][A-Za-z0-9_.-]*)==([A-Za-z0-9][A-Za-z0-9_.!+\-]*)$')


def read_pins(requirements_path):
    """V0.2 deliberately supports only exact pins; no includes, URLs or pip flags."""
    lines = Path(requirements_path).read_text(encoding='utf-8-sig').splitlines()
    pins = []
    seen = set()
    for number, line in enumerate(lines, 1):
        value = line.split('#', 1)[0].strip()
        if not value:
            continue
        match = PIN.fullmatch(value)
        if not match:
            raise ValueError(f'Unsupported requirement on line {number}: use package==version only.')
        name = match.group(1).lower().replace('_', '-').replace('.', '-')
        if name in seen:
            raise ValueError(f'Duplicate dependency: {name}')
        seen.add(name)
        pins.append(value)
    return pins


def prepare_environment(root, requirements_file, expected_version, apply=False, runner=subprocess.run):
    root = Path(root).resolve(strict=True)
    requirements = root / requirements_file
    pins = read_pins(requirements)
    venv = root / '.venv'
    python = venv / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    marker = venv / '.setup_incomplete'
    if not apply:
        return {'status': 'PLAN_ONLY', 'venv': str(venv), 'requirements': pins,
                'actions': ['Create isolated .venv' if not venv.exists() else 'Inspect existing .venv',
                            'Install pinned packages' if pins else 'No third-party packages required']}
    current = f'{sys.version_info.major}.{sys.version_info.minor}'
    if current != expected_version:
        raise RuntimeError(f'Python {expected_version} required; current interpreter is {current}.')
    if venv.exists():
        if marker.exists():
            raise RuntimeError('Previous setup incomplete. Existing .venv was preserved; manual repair required.')
        if not python.is_file():
            raise RuntimeError('Existing .venv is invalid. No files were modified.')
        # Never silently change an existing environment in V0.2.
        return {'status': 'ALREADY_PRESENT', 'venv': str(venv),
                'detail': 'Existing environment preserved; dependency health not yet verified.'}
    # Create in final location: Python venv paths are not safely relocatable.
    # A failure leaves a visible marker, rather than deleting an unknown directory.
    try:
        runner([sys.executable, '-m', 'venv', str(venv)], check=True, timeout=180)
        if not python.is_file():
            raise RuntimeError('venv command completed without creating its interpreter.')
        marker.write_text('Setup incomplete; do not run this environment until repaired.\n', encoding='utf-8')
        if pins:
            runner([str(python), '-m', 'pip', 'install', '--disable-pip-version-check',
                    '--requirement', str(requirements)], check=True, timeout=900)
        runner([str(python), '-m', 'pip', 'check'], check=True, timeout=120)
        marker.unlink()
        return {'status': 'INSTALLED', 'venv': str(venv), 'packages_requested': len(pins)}
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, RuntimeError) as exc:
        if venv.is_dir():
            marker.write_text('Setup incomplete; inspect and repair before use.\n', encoding='utf-8')
        raise RuntimeError(f'Environment setup failed; no automatic deletion performed: {exc}') from exc

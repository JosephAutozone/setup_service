import argparse
import json
import sys
from .core import inspect_project

def main():
    parser = argparse.ArgumentParser(description='Finance Setup Manager v0.1: read-only diagnostics')
    parser.add_argument('--manifest', required=True)
    parser.add_argument('--project-root', help='Project directory; defaults to manifest parent')
    parser.add_argument('--json', action='store_true', help='Print JSON diagnostics')
    parser.add_argument('--dependencies', action='store_true', help='Plan dependency setup')
    parser.add_argument('--apply', action='store_true', help='Explicitly create .venv and install pinned dependencies')
    args = parser.parse_args()
    try:
        result = inspect_project(args.manifest, args.project_root)
        if args.apply and not args.dependencies:
            parser.error('--apply requires --dependencies')
        if args.dependencies:
            from .core import read_manifest
            from .dependencies import prepare_environment
            _, manifest = read_manifest(args.manifest)
            result['dependency_setup'] = prepare_environment(result['project_root'],
                manifest.get('requirements_file', 'requirements.txt'),
                manifest['python_version'], apply=args.apply)
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        print(f'MANIFEST_ERROR: {exc}', file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{result['project_name']} | Setup diagnostic (READ ONLY)")
        for check in result['checks']:
            print(f"[{check['status']}] {check['name']}: {check['detail']}")
        if args.dependencies:
            print('Dependency setup:', result['dependency_setup']['status'])
            print('Details:', result['dependency_setup'])
        if not args.apply:
            print('No files were created, modified, installed or deleted.')
    return 0

if __name__ == '__main__':
    sys.exit(main())

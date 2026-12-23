import argparse
import json
import sys
from .core import inspect_project

def main():
    parser = argparse.ArgumentParser(description='Finance Setup Manager v0.1: read-only diagnostics')
    parser.add_argument('--manifest', required=True)
    parser.add_argument('--project-root', help='Project directory; defaults to manifest parent')
    parser.add_argument('--json', action='store_true', help='Print JSON diagnostics')
    args = parser.parse_args()
    try:
        result = inspect_project(args.manifest, args.project_root)
    except (OSError, ValueError, TypeError) as exc:
        print(f'MANIFEST_ERROR: {exc}', file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{result['project_name']} | Setup diagnostic (READ ONLY)")
        for check in result['checks']:
            print(f"[{check['status']}] {check['name']}: {check['detail']}")
        print('No files were created, modified, installed or deleted.')
    return 0

if __name__ == '__main__':
    sys.exit(main())

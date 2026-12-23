import argparse
import json
import sys
from .core import inspect_project,read_manifest
from .dependencies import prepare_environment
from .email_adapter import check_email,configure_email

def main():
    p=argparse.ArgumentParser(description='Finance Setup Manager v0.3')
    p.add_argument('--manifest',required=True)
    p.add_argument('--project-root')
    p.add_argument('--json',action='store_true')
    p.add_argument('--dependencies',action='store_true')
    p.add_argument('--apply',action='store_true')
    group=p.add_mutually_exclusive_group()
    group.add_argument('--check-email',action='store_true')
    group.add_argument('--configure-email',action='store_true')
    args=p.parse_args()
    if args.apply and not args.dependencies: p.error('--apply requires --dependencies')
    try:
        result=inspect_project(args.manifest,args.project_root)
        if args.dependencies:
            _,manifest=read_manifest(args.manifest)
            result['dependency_setup']=prepare_environment(result['project_root'],manifest.get('requirements_file','requirements.txt'),manifest['python_version'],apply=args.apply)
        if args.check_email:
            result['email_configuration']=check_email(args.manifest,args.project_root)
        if args.configure_email:
            result['email_configuration']=configure_email(args.manifest,args.project_root)
    except (OSError,ValueError,TypeError,RuntimeError) as exc:
        print(f'SETUP_ERROR: {exc}',file=sys.stderr)
        return 2
    if args.json: print(json.dumps(result,ensure_ascii=False,indent=2))
    else:
        print(f"{result['project_name']} | Setup Manager")
        for c in result['checks']: print(f"[{c['status']}] {c['name']}: {c['detail']}")
        for key in ('dependency_setup','email_configuration'):
            if key in result: print(key+':',result[key])
        if not args.apply and not args.configure_email: print('No configuration changes requested.')
    return 0
if __name__=='__main__': sys.exit(main())

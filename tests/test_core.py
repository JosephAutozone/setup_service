import json
import tempfile
import unittest
from pathlib import Path
from setup_manager.core import inspect_project, read_manifest

class CoreTests(unittest.TestCase):
    def manifest(self, folder, **changes):
        obj={'schema_version':1,'project_id':'vcb_report','project_name':'VCB List Report',
             'python_version':'3.11','requirements_file':'requirements.txt','modules':['email_service']}
        obj.update(changes)
        path=Path(folder)/'manifest.json'
        path.write_text(json.dumps(obj),encoding='utf-8')
        return path
    def test_valid(self):
        with tempfile.TemporaryDirectory() as d:
            path=self.manifest(d)
            _, data=read_manifest(path)
            self.assertEqual(data['project_id'],'vcb_report')
    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path=self.manifest(d,requirements_file='../secret.txt')
            with self.assertRaises(ValueError): read_manifest(path)
    def test_unknown_module_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path=self.manifest(d,modules=['run_arbitrary_command'])
            with self.assertRaises(ValueError): read_manifest(path)
    def test_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            path=self.manifest(d)
            before=set(Path(d).iterdir())
            result=inspect_project(path)
            after=set(Path(d).iterdir())
            self.assertEqual(before,after)
            self.assertEqual(result['mode'],'READ_ONLY')
            self.assertIn('NOT_INSTALLED',[x['status'] for x in result['checks']])
    def test_invalid_schema(self):
        with tempfile.TemporaryDirectory() as d:
            path=self.manifest(d,schema_version=99)
            with self.assertRaises(ValueError): read_manifest(path)
    def test_corrupt_venv_marker(self):
        with tempfile.TemporaryDirectory() as d:
            path=self.manifest(d,modules=[])
            (Path(d)/'.venv').mkdir()
            result=inspect_project(path)
            self.assertIn('REPAIR_REQUIRED',[x['status'] for x in result['checks']])

if __name__=='__main__': unittest.main()

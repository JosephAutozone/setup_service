import json
import tempfile
import unittest
from pathlib import Path
from setup_manager.core import inspect_project,read_manifest
from setup_manager.dependencies import read_pins,prepare_environment

class CoreTests(unittest.TestCase):
    def test_manifest_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'m.json'
            p.write_text(json.dumps({'schema_version':1,'project_id':'test','project_name':'Test','python_version':'3.11','requirements_file':'../bad','modules':[]}))
            with self.assertRaises(ValueError): read_manifest(p)
    def test_diagnostic_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'m.json'
            p.write_text(json.dumps({'schema_version':1,'project_id':'test','project_name':'Test','python_version':'3.11','modules':[]}))
            before=set(Path(d).iterdir())
            self.assertEqual(inspect_project(p)['mode'],'READ_ONLY')
            self.assertEqual(before,set(Path(d).iterdir()))
    def test_plan_no_change(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'requirements.txt').write_text('')
            self.assertEqual(prepare_environment(d,'requirements.txt','3.11')['status'],'PLAN_ONLY')
            self.assertFalse((Path(d)/'.venv').exists())
    def test_reject_pip_flags(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'requirements.txt'
            p.write_text('--index-url https://example.com')
            with self.assertRaises(ValueError): read_pins(p)

import tempfile
import unittest
from pathlib import Path
from setup_manager.dependencies import read_pins, prepare_environment

class DependencyTests(unittest.TestCase):
    def test_exact_pins(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'requirements.txt'
            f.write_text('# comment\nopenpyxl==3.1.5\n',encoding='utf-8')
            self.assertEqual(read_pins(f),['openpyxl==3.1.5'])
    def test_reject_unsafe_pip_flags(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'requirements.txt'
            f.write_text('--extra-index-url https://example.com\n')
            with self.assertRaises(ValueError): read_pins(f)
    def test_plan_does_not_create_venv(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'requirements.txt'
            f.write_text('')
            result=prepare_environment(d,'requirements.txt','3.11',apply=False)
            self.assertEqual(result['status'],'PLAN_ONLY')
            self.assertFalse((Path(d)/'.venv').exists())
    def test_existing_environment_not_modified(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'requirements.txt'
            f.write_text('')
            (Path(d)/'.venv').mkdir()
            with self.assertRaises(RuntimeError): prepare_environment(d,'requirements.txt',f'{__import__("sys").version_info.major}.{__import__("sys").version_info.minor}',apply=True)
    def test_duplicate_pins(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'requirements.txt'
            f.write_text('Open_PyXL==3.1.5\nopen-pyxl==3.1.5\n')
            with self.assertRaises(ValueError): read_pins(f)

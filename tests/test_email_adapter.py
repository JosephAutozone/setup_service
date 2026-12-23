import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from setup_manager.email_adapter import check_email,configure_email,EmailServiceUnavailable

class AdapterTests(unittest.TestCase):
    def manifest(self,root,modules=None,registry=None):
        data={'schema_version':1,'project_id':'test_process','project_name':'Test Process','python_version':'3.11',
              'requirements_file':'requirements.txt','modules':modules if modules is not None else ['email_service']}
        if registry: data['email']={'variables_registry':registry}
        path=Path(root)/'manifest.json'
        path.write_text(json.dumps(data))
        return path
    def test_check_uses_public_api(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.manifest(d)
            class Fake:
                @staticmethod
                def check_configuration(profile):
                    assert profile=='test_process'
                    return True
                @staticmethod
                def configure(*args,**kwargs): return True
            with patch('setup_manager.email_adapter._api',return_value=Fake):
                self.assertEqual(check_email(p)['status'],'READY')
    def test_configure_passes_registry(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.manifest(d,registry='variables.json')
            (Path(d)/'variables.json').write_text('{}')
            class Fake:
                @staticmethod
                def check_configuration(profile): return False
                @staticmethod
                def configure(profile,name,*,variable_registry):
                    assert profile=='test_process' and name=='Test Process'
                    assert variable_registry.name=='variables.json'
                    return True
            with patch('setup_manager.email_adapter._api',return_value=Fake):
                self.assertEqual(configure_email(p)['status'],'READY')
    def test_no_email_module(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.manifest(d,modules=[])
            with self.assertRaises(ValueError): check_email(p)
    def test_missing_registry(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.manifest(d,registry='missing.json')
            with self.assertRaises(FileNotFoundError): configure_email(p)
    def test_unavailable_module(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.manifest(d)
            with patch('setup_manager.email_adapter.importlib.import_module',side_effect=ImportError('missing')):
                with self.assertRaises(EmailServiceUnavailable): check_email(p)

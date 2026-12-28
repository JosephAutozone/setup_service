import unittest
from pathlib import Path
try:
    from setup_manager.gui import supports_email
except ImportError:
    supports_email = None

EXAMPLE = Path(__file__).resolve().parents[1] / 'examples' / 'project_manifest.example.json'

@unittest.skipIf(supports_email is None, "Tkinter unavailable in build environment")
class GuiTests(unittest.TestCase):
    def test_email_enabled_by_manifest(self):
        self.assertTrue(supports_email(EXAMPLE))

    def test_missing_manifest_fails(self):
        with self.assertRaises((OSError, ValueError)):
            supports_email(EXAMPLE.with_name('missing.json'))

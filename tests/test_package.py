import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import biopaa_ontology

class PackageTest(unittest.TestCase):
    def test_version(self):
        self.assertEqual(biopaa_ontology.__version__, "0.1.0.dev0")

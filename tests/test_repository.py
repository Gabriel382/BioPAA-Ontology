from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]

class RepositoryContract(unittest.TestCase):
    def test_required_files(self):
        for name in ("README.md", "REPOSITORY_DESCRIPTION.txt", ".env.example", ".gitignore", ".gitattributes", "LICENSE-STATUS.md", "CONTRIBUTING.md", "CITATION.cff"):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_template_has_no_credentials(self):
        for line in (ROOT / ".env.example").read_text().splitlines():
            if not line or line.startswith("#"):
                continue
            key, value = line.split("=", 1)
            if any(key.endswith(suffix) for suffix in ("_KEY", "_PASSWORD", "_TOKEN", "_SECRET")):
                self.assertEqual(value, "", key)

    def test_git_ignore_policy(self):
        rules = (ROOT / ".gitignore").read_text().splitlines()
        self.assertIn(".env", rules)
        self.assertIn("!.env.example", rules)
        self.assertIn("/data/raw/", rules)

if __name__ == "__main__":
    unittest.main()

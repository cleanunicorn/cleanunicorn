"""Check the project list and the light and dark profile assets."""

import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.generate_assets import generate_all

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


class ProfileTests(unittest.TestCase):
    def test_only_main_projects_appear_once_in_priority_order(self) -> None:
        repos = re.findall(r"https://github\.com/([\w.-]+/[\w.-]+)", README.lower())
        self.assertEqual(
            repos,
            [
                "earheart-hq/earheart",
                "cleanunicorn/drove",
                "cleanunicorn/agents-library",
                "cleanunicorn/bb-plugin-power-mode",
            ],
        )

    def test_generated_assets_match_profile(self) -> None:
        referenced = set(re.findall(r'assets/([\w-]+\.svg)', README))
        with tempfile.TemporaryDirectory() as tmp:
            generated = generate_all(Path(tmp))
            self.assertEqual({p.name for p in generated}, referenced)
            self.assertEqual({p.name for p in (ROOT / "assets").glob("*.svg")}, referenced)
            for path in generated:
                with self.subTest(asset=path.name):
                    root = ET.parse(path).getroot()
                    self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
                    self.assertTrue(root.get("aria-label"))


if __name__ == "__main__":
    unittest.main()

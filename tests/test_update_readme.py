"""Unit tests for profile README updater and SVG asset generator."""

from __future__ import annotations

import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.generate_assets import generate_all
from scripts.update_readme import (
    END_MARKER,
    START_MARKER,
    RepoItem,
    render_recent_list,
    replace_section,
    select_recent_repos,
)


class UpdateReadmeTests(unittest.TestCase):
    def test_select_recent_repos_filters_and_sorts(self) -> None:
        repos = [
            RepoItem("cleanunicorn/cleanunicorn", "cleanunicorn", "https://example.com/0", "Profile", "—", 0, "2026-12-08T12:00:00Z"),
            RepoItem("cleanunicorn/forked", "forked", "https://example.com/1", "A fork", "Python", 5, "2026-12-08T11:00:00Z", is_fork=True),
            RepoItem("cleanunicorn/old", "old", "https://example.com/2", "Archived", "Go", 2, "2026-12-08T10:00:00Z", is_archived=True),
            RepoItem("cleanunicorn/drove", "drove", "https://example.com/3", "GGUF model manager", "Python", 8, "2026-12-07T09:00:00Z"),
            RepoItem("earheart-hq/earheart", "earheart", "https://example.com/4", "Local voice dictation", "JavaScript", 35, "2026-12-08T09:00:00Z"),
            RepoItem("cleanunicorn/empty", "empty", "https://example.com/5", "", "Python", 0, "2026-12-08T08:00:00Z"),
        ]
        selected = select_recent_repos(repos, limit=6)
        self.assertEqual([r.full_name for r in selected], ["earheart-hq/earheart", "cleanunicorn/drove"])

    def test_render_recent_list_formats_owner_and_org_repos(self) -> None:
        repos = [
            RepoItem("earheart-hq/earheart", "earheart", "https://github.com/earheart-hq/earheart", "Local voice dictation", "JavaScript", 35, "2026-12-08T09:46:27Z"),
            RepoItem("cleanunicorn/drove", "drove", "https://github.com/cleanunicorn/drove", "GGUF model manager", "Python", 0, "2026-12-07T08:00:00Z"),
        ]
        rendered = render_recent_list(repos)
        self.assertIn("- [**earheart-hq/earheart**](https://github.com/earheart-hq/earheart) — Local voice dictation · `JavaScript` · ★ 35", rendered)
        self.assertIn("- [**drove**](https://github.com/cleanunicorn/drove) — GGUF model manager · `Python`", rendered)
        self.assertNotIn("2026-12-08", rendered)
        self.assertNotIn("2026-12-07", rendered)

    def test_replace_section_preserves_surrounding_content(self) -> None:
        doc = f"# Title\n\n{START_MARKER}\nold\n{END_MARKER}\n\nFooter\n"
        updated = replace_section(doc, "new-table")
        self.assertEqual(updated, f"# Title\n\n{START_MARKER}\nnew-table\n{END_MARKER}\n\nFooter\n")

    def test_replace_section_handles_backslashes_literally(self) -> None:
        doc = f"{START_MARKER}\nold\n{END_MARKER}\n"
        body = r"path C:\new\1\g<1> stays literal"
        updated = replace_section(doc, body)
        self.assertEqual(updated, f"{START_MARKER}\n{body}\n{END_MARKER}\n")

    def test_replace_section_raises_without_markers(self) -> None:
        with self.assertRaises(ValueError):
            replace_section("# No markers here", "new-table")

    def test_render_recent_list_truncates_on_word_boundary(self) -> None:
        long_desc = "A " + " ".join(["word"] * 30)
        repos = [
            RepoItem("cleanunicorn/demo", "demo", "https://github.com/cleanunicorn/demo", long_desc, "Python", 1, "2026-12-08T00:00:00Z"),
        ]
        rendered = render_recent_list(repos)
        self.assertIn("word…", rendered)
        self.assertNotIn("wor…", rendered)


class GenerateAssetsTests(unittest.TestCase):
    def test_generate_all_writes_dark_and_light_svgs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = generate_all(Path(tmp))
            names = sorted(p.name for p in out)
            self.assertEqual(
                names,
                [
                    "divider-dark.svg",
                    "divider-light.svg",
                    "hero-dark.svg",
                    "hero-light.svg",
                    "section-building-dark.svg",
                    "section-building-light.svg",
                    "section-investing-dark.svg",
                    "section-investing-light.svg",
                    "section-recent-dark.svg",
                    "section-recent-light.svg",
                    "section-security-dark.svg",
                    "section-security-light.svg",
                    "thesis-dark.svg",
                    "thesis-light.svg",
                ],
            )
            for path in out:
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("<svg "))
                self.assertIn("</svg>", text)
                root = ET.fromstring(text)
                self.assertTrue(root.tag.endswith("svg"))


if __name__ == "__main__":
    unittest.main()

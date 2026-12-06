"""Tests for the GitHub Primer neofetch terminal profile generator."""

from __future__ import annotations

import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.update_profile import aggregate_stats, generate_svgs

ROOT = Path(__file__).resolve().parent.parent

FIXTURE_PAYLOAD = {
    "data": {
        "user": {
            "contributionsCollection": {
                "contributionCalendar": {
                    "totalContributions": 490,
                    "weeks": [
                        {
                            "contributionDays": [
                                {"date": "2026-12-01", "contributionCount": 4},
                                {"date": "2026-12-02", "contributionCount": 0},
                                {"date": "2026-12-06", "contributionCount": 12},
                            ]
                        }
                    ],
                }
            },
            "repositories": {
                "nodes": [
                    {
                        "name": "Abdullah-dev2.github.io",
                        "isPrivate": False,
                        "isFork": False,
                        "languages": {"edges": [{"size": 400, "node": {"name": "TypeScript"}}]},
                    },
                    {
                        "name": "YOLO_MODEL",
                        "isPrivate": False,
                        "isFork": False,
                        "languages": {"edges": [{"size": 300, "node": {"name": "Python"}}]},
                    },
                    {
                        "name": "Abdullah-dev2",
                        "isPrivate": False,
                        "isFork": False,
                        "languages": {"edges": [{"size": 9999, "node": {"name": "Python"}}]},
                    },
                    {
                        "name": "private-secret",
                        "isPrivate": True,
                        "isFork": False,
                        "languages": {"edges": [{"size": 9999, "node": {"name": "Lua"}}]},
                    },
                    {
                        "name": "forked-repo",
                        "isPrivate": False,
                        "isFork": True,
                        "languages": {"edges": [{"size": 9999, "node": {"name": "Rust"}}]},
                    },
                ]
            },
        }
    }
}


class TestTerminalProfile(unittest.TestCase):
    def test_aggregate_excludes_private_forks_and_profile_repo(self) -> None:
        stats = aggregate_stats(FIXTURE_PAYLOAD, username="Abdullah-dev2", synced_date="2026-12-06")
        self.assertEqual(stats["total_contributions"], 490)
        self.assertEqual(stats["active_days"], 2)
        self.assertEqual(stats["public_projects"], 2)
        self.assertEqual(stats["top_languages"], ["TS", "Python"])
        self.assertNotIn("Lua", stats["top_languages"])
        self.assertNotIn("Rust", stats["top_languages"])

    def test_generated_svgs_are_valid_accessible_and_camo_safe(self) -> None:
        stats = aggregate_stats(FIXTURE_PAYLOAD, username="Abdullah-dev2", synced_date="2026-12-06")
        with tempfile.TemporaryDirectory() as tmp:
            paths = generate_svgs(stats, Path(tmp))
            self.assertEqual(len(paths), 2)
            for p in paths:
                raw = p.read_text(encoding="utf-8")
                root = ET.fromstring(raw)
                self.assertTrue(root.tag.endswith("svg"))
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertIn("<title>", raw)
                self.assertIn("prefers-reduced-motion: reduce", raw)
                self.assertIn("490 (12 mo)", raw)
                lower = raw.lower()
                self.assertNotIn("<script", lower)
                self.assertNotIn("<foreignobject", lower)
                self.assertNotIn("@import", lower)
                self.assertNotIn("&amp;amp;", lower)
                self.assertNotIn("lua", lower)
                self.assertNotIn("private-secret", lower)

    def test_readme_references_existing_terminal_svgs(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        refs = set(re.findall(r"\./assets/(terminal-(?:light|dark)\.svg)", readme))
        self.assertEqual(refs, {"terminal-light.svg", "terminal-dark.svg"})
        for name in refs:
            self.assertTrue((ROOT / "assets" / name).exists(), f"Missing {name}")


if __name__ == "__main__":
    unittest.main()

"""Unit tests for the original Abdullah-dev2 dual-theme monograph profile generator."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.build_profile import PLATE_NAMES, generate_all, parse_telemetry

ROOT = Path(__file__).resolve().parent.parent


def _sample_payload() -> dict:
    weeks = []
    for i in range(52):
        cnt = 42 if i == 30 else (i % 9)
        mon = f"{min(12, 1 + i // 5):02d}"
        weeks.append({"contributionDays": [{"date": f"2026-{mon}-01", "contributionCount": cnt}]})
    return {
        "data": {
            "user": {
                "contributionsCollection": {
                    "contributionCalendar": {"totalContributions": 492, "weeks": weeks}
                },
                "repositories": {
                    "nodes": [
                        {
                            "name": "Abdullah-dev2.github.io",
                            "isPrivate": False,
                            "isFork": False,
                            "languages": {"edges": [{"size": 500, "node": {"name": "TypeScript"}}]},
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
                            "languages": {"edges": [{"size": 99999, "node": {"name": "Python"}}]},
                        },
                        {
                            "name": "private-game",
                            "isPrivate": True,
                            "isFork": False,
                            "languages": {"edges": [{"size": 99999, "node": {"name": "Lua"}}]},
                        },
                    ]
                },
            }
        }
    }


class TestMonographProfile(unittest.TestCase):
    def test_parse_telemetry_excludes_private_and_profile_repo(self) -> None:
        tel = parse_telemetry(_sample_payload(), username="Abdullah-dev2", synced_date="2026-12-06")
        self.assertEqual(tel["total_contributions"], 492)
        self.assertEqual(tel["public_projects"], 2)
        self.assertEqual(tel["peak_week"]["count"], 42)
        lang_names = [x["name"] for x in tel["languages"]]
        self.assertEqual(lang_names, ["TypeScript", "Python"])
        self.assertNotIn("Lua", lang_names)

    def test_generate_all_produces_12_valid_embedded_font_svgs(self) -> None:
        tel = parse_telemetry(_sample_payload(), username="Abdullah-dev2", synced_date="2026-12-06")
        portrait = json.loads((ROOT / "data" / "portrait_paths.json").read_text(encoding="utf-8"))

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            written = generate_all(tel, portrait, out)
            self.assertEqual(len(written), len(PLATE_NAMES) * 2)
            for base in PLATE_NAMES:
                for mode in ("light", "dark"):
                    p = out / f"{base}-{mode}.svg"
                    self.assertTrue(p.exists(), f"Missing {p.name}")
                    raw = p.read_text(encoding="utf-8")
                    root = ET.fromstring(raw)
                    self.assertTrue(root.tag.endswith("svg"))
                    self.assertEqual(root.attrib.get("role"), "img")
                    self.assertIn("<title>", raw)
                    self.assertIn("data:font/woff2;base64,", raw, p.name)
                    lower = raw.lower()
                    visible = re.sub(r"<style>.*?</style>", "", lower, flags=re.S)
                    self.assertNotIn("<script", lower)
                    self.assertNotIn("<foreignobject", lower)
                    self.assertNotIn("@import", lower)
                    self.assertNotIn("&amp;amp;", lower)
                    self.assertNotIn("lua", visible)
                    self.assertNotIn("private-game", visible)

    def test_readme_references_all_12_svg_plates(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        refs = set(re.findall(r"\./assets/([a-z0-9-]+-(?:light|dark)\.svg)", readme))
        expected = {f"{base}-{mode}.svg" for base in PLATE_NAMES for mode in ("light", "dark")}
        self.assertEqual(refs, expected)
        for name in refs:
            self.assertTrue((ROOT / "assets" / name).exists(), f"Missing {name}")


if __name__ == "__main__":
    unittest.main()

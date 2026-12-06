"""Verification suite for the Inside-the-Network GitHub profile build."""

from __future__ import annotations

import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts import build_profile

ROOT = Path(__file__).resolve().parent.parent


def _strip_style_blocks(svg: str) -> str:
    return re.sub(r"<style>.*?</style>", "", svg, flags=re.S | re.I)


class ProfileBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.telemetry = json.loads((ROOT / "data" / "telemetry.json").read_text(encoding="utf-8"))
        cls.outputs = build_profile.render_all(cls.telemetry)
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_expected_six_dual_theme_svgs_exist_and_parse(self) -> None:
        expected = {f"{plate}-{mode}.svg" for plate in build_profile.PLATE_NAMES for mode in ("dark", "light")}
        self.assertEqual(set(self.outputs.keys()), expected)
        for fname, svg in self.outputs.items():
            path = ROOT / "assets" / fname
            self.assertTrue(path.exists(), f"Missing {path}")
            root = ET.fromstring(svg)
            self.assertTrue(root.tag.endswith("svg"))
            # GitHub Camo security constraints
            lower = svg.lower()
            self.assertNotIn("<script", lower, fname)
            self.assertNotIn("<foreignobject", lower, fname)
            self.assertIn("data:font/woff2;base64,", svg, f"Missing embedded font in {fname}")

    def test_zero_portrait_or_private_repo_leaks(self) -> None:
        self.assertFalse((ROOT / "data" / "portrait_paths.json").exists())
        self.assertFalse((ROOT / "scripts" / "extract_portrait.py").exists())

        forbidden_patterns = (r"tata7", r"exemption", r"\blua\b", r"portrait")
        for fname, svg in self.outputs.items():
            cleaned = _strip_style_blocks(svg).lower()
            for pat in forbidden_patterns:
                self.assertIsNone(re.search(pat, cleaned), f"Forbidden pattern {pat!r} found in {fname}")
        readme_lower = self.readme.lower()
        for pat in forbidden_patterns:
            self.assertIsNone(re.search(pat, readme_lower), f"Forbidden pattern {pat!r} found in README.md")

    def test_telemetry_excludes_private_and_lua_repos(self) -> None:
        fake_graphql = {
            "contributionsCollection": {
                "contributionCalendar": {
                    "totalContributions": 42,
                    "weeks": [
                        {
                            "contributionDays": [
                                {"date": "2026-12-06", "contributionCount": 42},
                            ]
                        }
                    ],
                }
            },
            "repositories": {
                "nodes": [
                    {
                        "name": "Anime-Recommendation-System",
                        "isPrivate": False,
                        "isFork": False,
                        "languages": {"edges": [{"size": 1000, "node": {"name": "Python"}}]},
                    },
                    {
                        "name": "tata7-exemption-adventure",
                        "isPrivate": True,
                        "isFork": False,
                        "languages": {"edges": [{"size": 99999, "node": {"name": "Lua"}}]},
                    },
                ]
            },
        }
        parsed = build_profile.build_telemetry_from_graphql(fake_graphql, "Abdullah-dev2")
        self.assertEqual(parsed["public_projects"], 1)
        self.assertEqual([l["name"] for l in parsed["languages"]], ["Python"])

    def test_readme_references_only_existing_local_assets(self) -> None:
        refs = re.findall(r'(?:src|srcset)="(\./assets/[^"]+)"', self.readme)
        self.assertEqual(len(refs), 9)  # 3 plates * (dark + light + fallback)
        for ref in refs:
            asset_path = ROOT / ref.lstrip("./")
            self.assertTrue(asset_path.exists(), f"README references missing asset {ref}")
        self.assertNotIn("shields.io", self.readme)
        self.assertNotIn("skillicons.dev", self.readme)

    def test_network_hero_has_five_layers_and_motion(self) -> None:
        hero = self.outputs["network-hero-dark.svg"]
        for layer in ("DATA", "EMBEDDINGS", "MODELS", "EVALUATION", "PRODUCTION"):
            self.assertIn(layer, hero)
        self.assertIn("animateMotion", hero)
        self.assertIn("prefers-reduced-motion", hero)


if __name__ == "__main__":
    unittest.main()

"""Unit tests for the Abdullah-dev2 GitHub profile SVG generator."""

from __future__ import annotations

import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestPaletteAndSvgUtils(unittest.TestCase):
    def test_themes_contain_light_and_dark_matching_portfolio_tokens(self) -> None:
        from scripts.palette import THEMES

        self.assertEqual(set(THEMES.keys()), {"light", "dark"})
        self.assertEqual(THEMES["light"].canvas, "#F7F7F5")
        self.assertEqual(THEMES["light"].cobalt, "#1B4D7E")
        self.assertEqual(THEMES["light"].emerald, "#13734F")
        self.assertEqual(THEMES["light"].burgundy, "#7D293E")
        self.assertEqual(THEMES["dark"].canvas, "#0D1117")

    def test_esc_escapes_xml_reserved_characters(self) -> None:
        from scripts.svg_utils import esc

        self.assertEqual(esc('A & B < "C" > \'D\''), "A &amp; B &lt; &quot;C&quot; &gt; &apos;D&apos;")

    def test_svg_document_produces_valid_accessible_svg_with_motion_guard(self) -> None:
        from scripts.svg_utils import svg_document

        raw = svg_document(
            width=400,
            height=120,
            title="Sample & Card",
            body='<rect x="0" y="0" width="400" height="120" fill="#fff"/>',
            css=".pulse { animation: p 2s infinite; } @keyframes p { 0%,100%{opacity:1} 50%{opacity:.4} }",
            animated=True,
        )
        root = ET.fromstring(raw)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertEqual(root.attrib["viewBox"], "0 0 400 120")
        self.assertEqual(root.attrib["width"], "400")
        self.assertEqual(root.attrib["height"], "120")
        self.assertEqual(root.attrib["role"], "img")
        self.assertIn("<title>Sample &amp; Card</title>", raw)
        self.assertIn("prefers-reduced-motion: reduce", raw)


SAMPLE_GRAPHQL_PAYLOAD = {
    "data": {
        "user": {
            "contributionsCollection": {
                "contributionCalendar": {
                    "totalContributions": 474,
                    "weeks": [
                        {
                            "contributionDays": [
                                {"date": "2025-12-10", "contributionCount": 3},
                                {"date": "2026-01-05", "contributionCount": 12},
                                {"date": "2026-02-14", "contributionCount": 0},
                                {"date": "2026-03-08", "contributionCount": 40},
                                {"date": "2026-04-02", "contributionCount": 25},
                                {"date": "2026-05-19", "contributionCount": 110},
                                {"date": "2026-05-20", "contributionCount": 14},
                                {"date": "2026-06-11", "contributionCount": 30},
                                {"date": "2026-07-02", "contributionCount": 55},
                                {"date": "2026-08-18", "contributionCount": 18},
                                {"date": "2026-09-09", "contributionCount": 22},
                                {"date": "2026-10-29", "contributionCount": 45},
                                {"date": "2026-11-05", "contributionCount": 60},
                                {"date": "2026-12-06", "contributionCount": 40},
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
                        "languages": {
                            "edges": [
                                {"size": 600, "node": {"name": "TypeScript"}},
                                {"size": 100, "node": {"name": "CSS"}},
                            ]
                        },
                    },
                    {
                        "name": "Anime-Recommendation-System",
                        "isPrivate": False,
                        "isFork": False,
                        "languages": {
                            "edges": [
                                {"size": 300, "node": {"name": "Python"}},
                            ]
                        },
                    },
                    {
                        "name": "Abdullah-dev2",
                        "isPrivate": False,
                        "isFork": False,
                        "languages": {
                            "edges": [{"size": 99999, "node": {"name": "Python"}}]
                        },
                    },
                    {
                        "name": "secret-private-game",
                        "isPrivate": True,
                        "isFork": False,
                        "languages": {
                            "edges": [{"size": 99999, "node": {"name": "Lua"}}]
                        },
                    },
                    {
                        "name": "some-forked-lib",
                        "isPrivate": False,
                        "isFork": True,
                        "languages": {
                            "edges": [{"size": 99999, "node": {"name": "Rust"}}]
                        },
                    },
                ]
            },
        }
    }
}


class TestGithubStats(unittest.TestCase):
    def test_aggregate_excludes_private_forks_and_profile_repo(self) -> None:
        from scripts.github_stats import aggregate_stats

        stats = aggregate_stats(SAMPLE_GRAPHQL_PAYLOAD, username="Abdullah-dev2", synced_date="2026-12-06")
        self.assertEqual(stats["total_contributions"], 474)
        self.assertEqual(stats["public_projects"], 2)
        self.assertEqual(stats["active_days"], 13)
        self.assertEqual(stats["peak_month"], {"key": "2026-05", "label": "May", "count": 124})
        self.assertEqual(len(stats["monthly_contributions"]), 12)
        self.assertEqual(stats["monthly_contributions"][0]["key"], "2026-01")
        self.assertEqual(stats["monthly_contributions"][-1]["key"], "2026-12")

        lang_names = [entry["name"] for entry in stats["languages"]]
        self.assertEqual(lang_names, ["TypeScript", "Python", "CSS"])
        self.assertNotIn("Lua", lang_names)
        self.assertNotIn("Rust", lang_names)
        self.assertAlmostEqual(stats["languages"][0]["percent"], 60.0, places=1)
        self.assertAlmostEqual(stats["languages"][1]["percent"], 30.0, places=1)
        self.assertAlmostEqual(stats["languages"][2]["percent"], 10.0, places=1)

    def test_save_and_load_cached_stats_roundtrip(self) -> None:
        from scripts.github_stats import aggregate_stats, load_cached_stats, save_stats

        stats = aggregate_stats(SAMPLE_GRAPHQL_PAYLOAD, username="Abdullah-dev2", synced_date="2026-12-06")
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "stats.json"
            save_stats(stats, target)
            loaded = load_cached_stats(target)
        self.assertEqual(loaded, stats)


class TestGenerateAssets(unittest.TestCase):
    def test_generate_all_outputs_30_valid_camo_safe_svgs(self) -> None:
        from scripts.generate_assets import ASSET_NAMES, generate_all
        from scripts.github_stats import aggregate_stats

        self.assertEqual(len(ASSET_NAMES), 15)
        stats = aggregate_stats(SAMPLE_GRAPHQL_PAYLOAD, username="Abdullah-dev2", synced_date="2026-12-06")

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            paths = generate_all(stats, out_dir)
            self.assertEqual(len(paths), 30)

            for base in ASSET_NAMES:
                for mode in ("light", "dark"):
                    svg_path = out_dir / f"{base}-{mode}.svg"
                    self.assertTrue(svg_path.exists(), f"Missing {svg_path.name}")
                    raw = svg_path.read_text(encoding="utf-8")

                    root = ET.fromstring(raw)
                    self.assertTrue(root.tag.endswith("svg"))
                    self.assertIn("viewBox", root.attrib)
                    self.assertIn("width", root.attrib)
                    self.assertIn("height", root.attrib)
                    self.assertEqual(root.attrib.get("role"), "img")
                    self.assertIn("<title>", raw)

                    lower = raw.lower()
                    self.assertNotIn("<script", lower, svg_path.name)
                    self.assertNotIn("<foreignobject", lower, svg_path.name)
                    self.assertNotIn("@import", lower, svg_path.name)
                    self.assertNotIn("<image", lower, svg_path.name)
                    self.assertNotIn("xlink:href", lower, svg_path.name)
                    self.assertNotIn("&amp;amp;", lower, svg_path.name)
                    self.assertIsNone(re.search(r"url\(\s*['\"]?https?:", lower), svg_path.name)

                    if base in ("hero", "telemetry"):
                        self.assertIn("prefers-reduced-motion: reduce", raw, svg_path.name)

            telemetry_raw = (out_dir / "telemetry-dark.svg").read_text(encoding="utf-8")
            self.assertIn("474", telemetry_raw)
            self.assertIn("2026-12-06", telemetry_raw)
            self.assertIn("TypeScript", telemetry_raw)
            self.assertNotIn("secret-private-game", telemetry_raw)
            self.assertNotIn("Lua", telemetry_raw)


class TestReadmeAssetLinks(unittest.TestCase):
    def test_every_readme_svg_reference_exists_with_light_and_dark_pair(self) -> None:
        readme_path = ROOT / "README.md"
        self.assertTrue(readme_path.exists(), "README.md must exist")
        text = readme_path.read_text(encoding="utf-8")

        refs = set(re.findall(r"\./assets/([a-z0-9-]+-(?:light|dark)\.svg)", text))
        self.assertGreaterEqual(len(refs), 30, "Expected all 15 light/dark SVG pairs in README.md")

        for filename in sorted(refs):
            self.assertTrue((ROOT / "assets" / filename).exists(), f"Missing referenced asset: {filename}")
            if filename.endswith("-light.svg"):
                sibling = filename.replace("-light.svg", "-dark.svg")
                self.assertIn(sibling, refs, f"Missing dark-mode pair in README.md for {filename}")
            else:
                sibling = filename.replace("-dark.svg", "-light.svg")
                self.assertIn(sibling, refs, f"Missing light-mode pair in README.md for {filename}")


if __name__ == "__main__":
    unittest.main()

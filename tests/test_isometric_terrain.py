"""Unit tests for the pure-Python 3D isometric commit terrain engine."""

from __future__ import annotations

import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.isometric_terrain import (
    PALETTES,
    Camera,
    Vec3,
    generate_terrains,
    parse_calendar,
)

ROOT = Path(__file__).resolve().parent.parent


def _sample_payload() -> dict:
    weeks = []
    for w in range(53):
        days = []
        for d in range(7):
            cnt = 18 if (w == 40 and d == 3) else ((w + d) % 5 if w > 25 else 0)
            lvl = (
                "FOURTH_QUARTILE"
                if cnt >= 10
                else ("THIRD_QUARTILE" if cnt >= 4 else ("SECOND_QUARTILE" if cnt >= 2 else ("FIRST_QUARTILE" if cnt == 1 else "NONE")))
            )
            month = f"{min(12, 1 + w // 5):02d}"
            day_num = f"{1 + (d % 28):02d}"
            days.append(
                {
                    "date": f"2026-{month}-{day_num}",
                    "weekday": d,
                    "contributionCount": cnt,
                    "contributionLevel": lvl,
                }
            )
        weeks.append({"contributionDays": days})
    return {
        "data": {
            "user": {
                "contributionsCollection": {
                    "contributionCalendar": {
                        "totalContributions": 490,
                        "weeks": weeks,
                    }
                }
            }
        }
    }


class TestIsometricTerrain(unittest.TestCase):
    def test_camera_depth_orders_front_days_closer_than_back_days(self) -> None:
        cam = Camera(yaw_deg=-15.5, pitch_deg=56.0, scale=14.6)
        back = cam.to_camera(Vec3(10.0, 0.0, 0.0))
        front = cam.to_camera(Vec3(10.0, 6.0, 0.0))
        self.assertGreater(front.z, back.z, "Larger world +Y must sort closer to camera")

    def test_camera_projects_higher_z_upward_on_screen(self) -> None:
        cam = Camera(yaw_deg=-15.5, pitch_deg=56.0, scale=14.6)
        base = cam.to_camera(Vec3(20.0, 3.0, 0.0))
        peak = cam.to_camera(Vec3(20.0, 3.0, 6.0))
        self.assertLess(peak.y, base.y, "Positive world +Z must move upward (smaller screen Y)")

    def test_parse_calendar_identifies_peak_day_and_active_days(self) -> None:
        cal = parse_calendar(_sample_payload(), username="Abdullah-dev2", synced_date="2026-12-06")
        self.assertEqual(cal["total_contributions"], 490)
        self.assertEqual(len(cal["weeks"]), 53)
        self.assertEqual(cal["peak_day"]["count"], 18)
        self.assertEqual(cal["peak_day"]["week"], 40)
        self.assertEqual(cal["peak_day"]["weekday"], 3)

    def test_generated_terrains_are_valid_transparent_camo_safe_svgs(self) -> None:
        cal = parse_calendar(_sample_payload(), username="Abdullah-dev2", synced_date="2026-12-06")
        with tempfile.TemporaryDirectory() as tmp:
            paths = generate_terrains(cal, Path(tmp))
            self.assertEqual(len(paths), 2)
            for p in paths:
                raw = p.read_text(encoding="utf-8")
                root = ET.fromstring(raw)
                self.assertTrue(root.tag.endswith("svg"))
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertIn("<title>", raw)
                self.assertIn("prefers-reduced-motion: reduce", raw)
                self.assertIn("peak: 18 commits", raw)
                self.assertIn("490 contributions", raw)
                # Ensure transparent canvas (no full-bleed background <rect>)
                self.assertIsNone(re.search(r'<rect[^>]*width="880"[^>]*height="376"', raw))
                # Ensure every projected polygon stays strictly inside 880x376 bounds
                for pts in re.findall(r'points="([^"]+)"', raw):
                    for pair in pts.split():
                        px, py = map(float, pair.split(","))
                        self.assertGreaterEqual(px, 0.0, f"{p.name} clipped left: {px}")
                        self.assertLessEqual(px, 880.0, f"{p.name} clipped right: {px}")
                        self.assertGreaterEqual(py, 0.0, f"{p.name} clipped top: {py}")
                        self.assertLessEqual(py, 376.0, f"{p.name} clipped bottom: {py}")
                lower = raw.lower()
                self.assertNotIn("<script", lower)
                self.assertNotIn("<foreignobject", lower)
                self.assertNotIn("@import", lower)
                self.assertNotIn("&amp;amp;", lower)

    def test_readme_references_existing_terrain_svgs(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        refs = set(re.findall(r"\./assets/(terrain-(?:light|dark)\.svg)", readme))
        self.assertEqual(refs, {"terrain-light.svg", "terrain-dark.svg"})
        for name in refs:
            self.assertTrue((ROOT / "assets" / name).exists(), f"Missing {name}")


if __name__ == "__main__":
    unittest.main()

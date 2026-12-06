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


if __name__ == "__main__":
    unittest.main()

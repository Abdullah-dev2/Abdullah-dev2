"""Dual-theme color tokens unified with https://abdullahhussien.me."""

from __future__ import annotations

from dataclasses import dataclass

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


@dataclass(frozen=True)
class Theme:
    mode: str
    canvas: str
    surface: str
    surface_alt: str
    cobalt_soft: str
    emerald_soft: str
    burgundy_soft: str
    ink: str
    ink_secondary: str
    ink_muted: str
    cobalt: str
    cobalt_bright: str
    emerald: str
    burgundy: str
    border: str
    border_strong: str
    grid_line: str
    glow_cobalt: str
    glow_burgundy: str
    bar_muted: str
    bar_mid: str
    mono_bg_start: str
    mono_bg_end: str
    mono_dot: str
    hero_ribbon_1: str
    hero_ribbon_2: str
    hero_ribbon_3: str
    card_inset: str
    primary_pill_text: str


LIGHT = Theme(
    mode="light",
    canvas="#F7F7F5",
    surface="#FFFFFF",
    surface_alt="#EEF1F6",
    cobalt_soft="#E8F0FA",
    emerald_soft="#E6F4EE",
    burgundy_soft="#F6EAEF",
    ink="#141619",
    ink_secondary="#474E5C",
    ink_muted="#5B6270",
    cobalt="#1B4D7E",
    cobalt_bright="#1D4ED8",
    emerald="#13734F",
    burgundy="#7D293E",
    border="#E2E5EB",
    border_strong="#C9D0DB",
    grid_line="#E6E9F0",
    glow_cobalt="#1B4D7E",
    glow_burgundy="#7D293E",
    bar_muted="#DCE2EC",
    bar_mid="#94B3D4",
    mono_bg_start="#141619",
    mono_bg_end="#1B4D7E",
    mono_dot="#34D399",
    hero_ribbon_1="#1B4D7E",
    hero_ribbon_2="#1D4ED8",
    hero_ribbon_3="#7D293E",
    card_inset="#F4F6FA",
    primary_pill_text="#FFFFFF",
)

DARK = Theme(
    mode="dark",
    canvas="#0D1117",
    surface="#131820",
    surface_alt="#1A2230",
    cobalt_soft="#162842",
    emerald_soft="#102C23",
    burgundy_soft="#2E1823",
    ink="#F0F3F8",
    ink_secondary="#A9B3C4",
    ink_muted="#7D889C",
    cobalt="#5B9BF0",
    cobalt_bright="#82B6FF",
    emerald="#34D399",
    burgundy="#E5738F",
    border="#253042",
    border_strong="#36455E",
    grid_line="#1C2534",
    glow_cobalt="#3B82F6",
    glow_burgundy="#BE3E62",
    bar_muted="#212B3B",
    bar_mid="#355B8C",
    mono_bg_start="#1B4D7E",
    mono_bg_end="#2563EB",
    mono_dot="#34D399",
    hero_ribbon_1="#5B9BF0",
    hero_ribbon_2="#34D399",
    hero_ribbon_3="#E5738F",
    card_inset="#0F141C",
    primary_pill_text="#FFFFFF",
)

THEMES: dict[str, Theme] = {
    "light": LIGHT,
    "dark": DARK,
}

# Refined editorial language swatches tuned for contrast on both themes
LANG_COLORS: dict[str, dict[str, str]] = {
    "light": {
        "Python": "#1B4D7E",
        "TypeScript": "#2563EB",
        "JavaScript": "#C2820A",
        "Jupyter Notebook": "#B84A14",
        "CSS": "#6D4C9E",
        "HTML": "#7D293E",
        "Dockerfile": "#13734F",
        "Shell": "#475569",
    },
    "dark": {
        "Python": "#5B9BF0",
        "TypeScript": "#7CB3FF",
        "JavaScript": "#F0B94A",
        "Jupyter Notebook": "#EC8B49",
        "CSS": "#A78BFA",
        "HTML": "#E5738F",
        "Dockerfile": "#34D399",
        "Shell": "#94A3B8",
    },
}

DEFAULT_LANG_COLOR = {"light": "#64748B", "dark": "#94A3B8"}


def lang_color(mode: str, language: str) -> str:
    palette = LANG_COLORS.get(mode, LANG_COLORS["light"])
    return palette.get(language, DEFAULT_LANG_COLOR.get(mode, "#64748B"))

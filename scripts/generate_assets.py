"""Generate all dual-theme Camo-safe SVG assets for the Abdullah-dev2 GitHub profile."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any

# Support running directly as `python scripts/generate_assets.py`
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.github_stats import (
    DEFAULT_USERNAME,
    fetch_live_stats,
    load_cached_stats,
    save_stats,
)
from scripts.palette import THEMES, Theme, lang_color
from scripts.svg_utils import esc, monogram_badge, pill, section_header, svg_document

ASSET_NAMES: tuple[str, ...] = (
    "hero",
    "pill-portfolio",
    "pill-resume",
    "pill-linkedin",
    "pill-huggingface",
    "pill-email",
    "impact",
    "section-work",
    "project-seazera",
    "project-anibot",
    "project-medical",
    "project-gesture",
    "stack",
    "telemetry",
    "footer",
)


# ---------------------------------------------------------------------------
# 1. Hero Banner (880 x 260)
# ---------------------------------------------------------------------------
def render_hero(t: Theme) -> str:
    w, h = 880, 260
    glow_c_op = "0.10" if t.mode == "light" else "0.22"
    glow_b_op = "0.06" if t.mode == "light" else "0.14"
    rib_main_op = "0.78" if t.mode == "light" else "0.88"
    rib_soft_op = "0.14" if t.mode == "light" else "0.18"
    grid_op = "0.85" if t.mode == "light" else "0.65"

    # Architectural right-hand coordinate grid lines
    grid_lines: list[str] = []
    for gx in range(448, 880, 28):
        grid_lines.append(
            f'      <line x1="{gx}" y1="0" x2="{gx}" y2="{h}" stroke="{t.grid_line}" stroke-width="1"/>'
        )
    for gy in range(24, h, 28):
        grid_lines.append(
            f'      <line x1="420" y1="{gy}" x2="{w}" y2="{gy}" stroke="{t.grid_line}" stroke-width="1"/>'
        )

    # Registration crosshairs for subtle lab-grade precision
    cross_coords = [(560, 80), (672, 136), (784, 80), (616, 192), (756, 192)]
    crosshairs = "\n".join(
        f'      <path d="M{cx - 4} {cy}h8M{cx} {cy - 4}v8" stroke="{t.cobalt}" '
        f'stroke-opacity="{"0.28" if t.mode == "light" else "0.35"}" stroke-width="1"/>'
        for cx, cy in cross_coords
    )

    defs = f"""    <clipPath id="heroClip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="17.5"/>
    </clipPath>
    <clipPath id="heroUpperClip">
      <rect x="1" y="1" width="{w - 2}" height="208.5" rx="0"/>
    </clipPath>
    <linearGradient id="heroBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.canvas}"/>
    </linearGradient>
    <linearGradient id="monoGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t.mono_bg_start}"/>
      <stop offset="100%" stop-color="{t.mono_bg_end}"/>
    </linearGradient>
    <radialGradient id="glowCobalt" cx="80%" cy="28%" r="48%">
      <stop offset="0%" stop-color="{t.glow_cobalt}" stop-opacity="{glow_c_op}"/>
      <stop offset="100%" stop-color="{t.glow_cobalt}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowBurgundy" cx="66%" cy="88%" r="36%">
      <stop offset="0%" stop-color="{t.glow_burgundy}" stop-opacity="{glow_b_op}"/>
      <stop offset="100%" stop-color="{t.glow_burgundy}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="gridFade" cx="76%" cy="48%" r="46%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="68%" stop-color="#FFFFFF" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
    <mask id="gridMask">
      <rect x="0" y="0" width="{w}" height="{h}" fill="url(#gridFade)"/>
    </mask>
    <linearGradient id="ribGrad1" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.hero_ribbon_1}" stop-opacity="0.05"/>
      <stop offset="42%" stop-color="{t.hero_ribbon_1}" stop-opacity="{rib_main_op}"/>
      <stop offset="78%" stop-color="{t.hero_ribbon_2}" stop-opacity="{rib_main_op}"/>
      <stop offset="100%" stop-color="{t.emerald}" stop-opacity="0.15"/>
    </linearGradient>
    <linearGradient id="ribGrad2" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.hero_ribbon_3}" stop-opacity="0.04"/>
      <stop offset="50%" stop-color="{t.hero_ribbon_3}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{t.hero_ribbon_1}" stop-opacity="0.12"/>
    </linearGradient>
    <linearGradient id="topHairline" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.cobalt}" stop-opacity="0"/>
      <stop offset="28%" stop-color="{t.cobalt}" stop-opacity="0.55"/>
      <stop offset="65%" stop-color="{t.emerald}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t.burgundy}" stop-opacity="0"/>
    </linearGradient>"""

    css = """    .flow-a { stroke-dasharray: 90 220; animation: dashA 11s linear infinite; }
    .flow-b { stroke-dasharray: 64 260; animation: dashB 14s linear infinite; }
    .beacon-ring { transform-origin: 638px 44px; animation: beacon 2.8s ease-out infinite; }
    .node-a { animation: breathe 4.2s ease-in-out infinite; }
    .node-b { animation: breathe 5.4s ease-in-out 1.2s infinite; }
    .node-c { animation: breathe 4.8s ease-in-out 2.3s infinite; }
    @keyframes dashA { from { stroke-dashoffset: 310; } to { stroke-dashoffset: 0; } }
    @keyframes dashB { from { stroke-dashoffset: 0; } to { stroke-dashoffset: 324; } }
    @keyframes beacon {
      0% { transform: scale(1); opacity: 0.65; }
      75% { transform: scale(2.35); opacity: 0; }
      100% { transform: scale(2.35); opacity: 0; }
    }
    @keyframes breathe {
      0%, 100% { opacity: 0.95; }
      50% { opacity: 0.42; }
    }"""

    # Fluid-ink inspired harmonic curves (right hemisphere, clipped above bottom bar)
    path_1 = "M 538 228 C 588 176, 642 192, 698 138 C 752 86, 810 114, 896 40"
    path_2 = "M 572 232 C 626 192, 674 156, 738 150 C 796 144, 834 102, 898 74"
    path_3 = "M 594 228 C 642 146, 718 128, 766 92 C 812 58, 850 70, 898 20"

    pill_stroke_op = "0.28" if t.mode == "light" else "0.38"
    node_fill = t.surface

    body = f"""  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="url(#heroBg)" stroke="{t.border}" stroke-width="1"/>
  <g clip-path="url(#heroClip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#glowCobalt)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#glowBurgundy)"/>
    <rect x="0" y="0" width="{w}" height="2.5" fill="url(#topHairline)"/>

    <!-- Masked precision coordinate grid & ribbons kept cleanly above bottom divider -->
    <g clip-path="url(#heroUpperClip)">
      <g mask="url(#gridMask)" opacity="{grid_op}">
{chr(10).join(grid_lines)}
{crosshairs}
      </g>

      <!-- Soft fluid-ink ambient ribbons echoing abdullahhussien.me -->
      <path d="{path_1}" fill="none" stroke="{t.hero_ribbon_1}" stroke-opacity="{rib_soft_op}" stroke-width="24" stroke-linecap="round"/>
      <path d="{path_2}" fill="none" stroke="{t.hero_ribbon_3}" stroke-opacity="{"0.08" if t.mode == "light" else "0.11"}" stroke-width="17" stroke-linecap="round"/>

      <!-- Fine structural spline curves -->
      <path d="{path_1}" fill="none" stroke="url(#ribGrad1)" stroke-width="1.8" stroke-linecap="round"/>
      <path d="{path_2}" fill="none" stroke="url(#ribGrad2)" stroke-width="1.3" stroke-linecap="round"/>
      <path d="{path_3}" fill="none" stroke="{t.cobalt}" stroke-opacity="{"0.18" if t.mode == "light" else "0.28"}" stroke-width="1" stroke-dasharray="3 5"/>

      <!-- Animated signal pulses travelling along curves -->
      <path d="{path_1}" fill="none" stroke="{t.cobalt_bright}" stroke-width="2.2" stroke-linecap="round" opacity="0.82" class="flow-a"/>
      <path d="{path_2}" fill="none" stroke="{t.emerald}" stroke-width="1.8" stroke-linecap="round" opacity="0.72" class="flow-b"/>

      <!-- Embedding manifold triangulation & orbital nodes -->
      <g stroke="{t.cobalt}" stroke-opacity="{"0.20" if t.mode == "light" else "0.30"}" stroke-width="0.9" stroke-dasharray="2 3">
        <line x1="658" y1="166" x2="722" y2="119"/>
        <line x1="722" y1="119" x2="782" y2="143"/>
        <line x1="722" y1="119" x2="764" y2="91"/>
        <line x1="782" y1="143" x2="826" y2="90"/>
        <line x1="658" y1="166" x2="712" y2="155"/>
        <line x1="712" y1="155" x2="782" y2="143"/>
      </g>
      <g class="node-a">
        <circle cx="722" cy="119" r="9" fill="{t.cobalt}" fill-opacity="0.10"/>
        <circle cx="722" cy="119" r="3.8" fill="{node_fill}" stroke="{t.cobalt}" stroke-width="1.8"/>
      </g>
      <g class="node-b">
        <circle cx="782" cy="143" r="7.5" fill="{t.emerald}" fill-opacity="0.12"/>
        <circle cx="782" cy="143" r="3.2" fill="{node_fill}" stroke="{t.emerald}" stroke-width="1.6"/>
      </g>
      <g class="node-c">
        <circle cx="658" cy="166" r="7" fill="{t.burgundy}" fill-opacity="0.12"/>
        <circle cx="658" cy="166" r="3.1" fill="{node_fill}" stroke="{t.burgundy}" stroke-width="1.6"/>
      </g>
      <circle cx="764" cy="91" r="2.6" fill="{t.cobalt}" opacity="0.65"/>
      <circle cx="826" cy="90" r="2.8" fill="{t.emerald}" opacity="0.72"/>
      <circle cx="712" cy="155" r="2.4" fill="{t.burgundy}" opacity="0.58"/>
    </g>
  </g>

  <!-- Top bar: Monogram + Identity Eyebrow -->
{monogram_badge(t, 34, 26, size=36, grad_id="monoGrad")}
  <text x="82" y="41.5" class="mono" font-size="10.5" font-weight="600" letter-spacing="0.95" fill="{t.cobalt}">AI ENGINEER · ADWAT</text>
  <text x="82" y="56" class="mono" font-size="9.5" font-weight="500" letter-spacing="0.6" fill="{t.ink_muted}">CAIRO, EGYPT</text>

  <!-- Top-right Availability Beacon Pill (balanced horizontal padding) -->
  <rect x="622" y="30" width="224" height="28" rx="14" fill="{t.emerald_soft}" stroke="{t.emerald}" stroke-opacity="{pill_stroke_op}" stroke-width="1"/>
  <circle cx="638" cy="44" r="3.4" fill="{t.emerald}" class="beacon-ring"/>
  <circle cx="638" cy="44" r="3.4" fill="{t.emerald}"/>
  <text x="649.5" y="47.6" class="sans" font-size="10.8" font-weight="600" fill="{t.emerald}">Open to remote, hybrid &amp; relocation</text>

  <!-- Primary Typography -->
  <text x="34" y="126" class="sans" font-size="42" font-weight="800" letter-spacing="-1.25" fill="{t.ink}">Abdullah Hussien</text>
  <text x="34" y="157" class="sans" font-size="18.2" font-weight="600" letter-spacing="-0.25" fill="{t.cobalt}">AI systems built to perform in production.</text>
  <text x="34" y="184" class="sans" font-size="13.2" font-weight="400" fill="{t.ink_secondary}">LLMs, semantic search, recommender systems &amp; computer vision — engineered &amp; tested.</text>

  <!-- Bottom Editorial Credential Strip -->
  <line x1="34" y1="210" x2="846" y2="210" stroke="{t.border}" stroke-width="1"/>
  <circle cx="38" cy="233" r="2.6" fill="{t.cobalt}"/>
  <text x="48" y="236.6" class="mono" font-size="10" font-weight="500" fill="{t.ink_muted}">B.SC. ARTIFICIAL INTELLIGENCE</text>
  <circle cx="252" cy="233" r="2.6" fill="{t.emerald}"/>
  <text x="262" y="236.6" class="mono" font-size="10" font-weight="500" fill="{t.ink_muted}">400+ STUDENTS MENTORED</text>
  <circle cx="430" cy="233" r="2.6" fill="{t.burgundy}"/>
  <text x="440" y="236.6" class="mono" font-size="10" font-weight="500" fill="{t.ink_muted}">7TH PLACE ECPC</text>
  <text x="846" y="236.6" text-anchor="end" class="mono" font-size="10.2" font-weight="600" letter-spacing="0.3" fill="{t.cobalt}">abdullahhussien.me ↗</text>"""

    return svg_document(
        w,
        h,
        "Abdullah Hussien — AI Engineer at Adwat, Cairo, Egypt",
        body,
        defs=defs,
        css=css,
        animated=True,
    )


# ---------------------------------------------------------------------------
# 2. Action Pills (height 38)
# ---------------------------------------------------------------------------
def render_pill(t: Theme, kind: str) -> str:
    h = 38
    if kind == "portfolio":
        w = 240
        defs = f"""    <linearGradient id="ctaGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t.mono_bg_start}"/>
      <stop offset="100%" stop-color="{t.mono_bg_end}"/>
    </linearGradient>"""
        # Globe icon at x=16, y=12 (14x14)
        icon = (
            '  <g transform="translate(17, 12)" fill="none" stroke="#FFFFFF" stroke-width="1.35">\n'
            '    <circle cx="7" cy="7" r="5.8"/>\n'
            '    <ellipse cx="7" cy="7" rx="2.7" ry="5.8"/>\n'
            '    <line x1="1.4" y1="7" x2="12.6" y2="7"/>\n'
            "  </g>"
        )
        body = f"""  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="url(#ctaGrad)"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="1"/>
{icon}
  <text x="39" y="23" class="sans" font-size="11.8" font-weight="600" fill="{t.primary_pill_text}">Portfolio</text>
  <text x="95" y="22.8" class="mono" font-size="10.3" font-weight="500" fill="#FFFFFF" fill-opacity="0.78">· abdullahhussien.me</text>
  <text x="224" y="22.8" text-anchor="end" class="sans" font-size="11.5" font-weight="700" fill="{"#FFFFFF" if t.mode == "dark" else t.mono_dot}">↗</text>"""
        return svg_document(w, h, "Visit Portfolio — abdullahhussien.me", body, defs=defs)

    specs: dict[str, tuple[int, str, str, str]] = {
        "resume": (
            128,
            "Resume PDF",
            "Download Resume PDF",
            f'  <g transform="translate(15, 12)" fill="none" stroke="{t.cobalt}" stroke-width="1.4" stroke-linejoin="round">\n'
            '    <path d="M2.5 1.2h6l3 3v8.6a1 1 0 0 1-1 1h-8a1 1 0 0 1-1-1V2.2a1 1 0 0 1 1-1z"/>\n'
            '    <path d="M8.5 1.2v3h3M4.4 7.4h5.2M4.4 10.2h3.6"/>\n'
            "  </g>",
        ),
        "linkedin": (
            110,
            "LinkedIn",
            "Connect on LinkedIn",
            f'  <g transform="translate(15, 12)">\n'
            f'    <rect x="0.5" y="0.5" width="13" height="13" rx="3" fill="{t.cobalt}"/>\n'
            '    <text x="7" y="10.2" text-anchor="middle" class="sans" font-size="8.6" font-weight="800" fill="#FFFFFF">in</text>\n'
            "  </g>",
        ),
        "huggingface": (
            138,
            "Hugging Face",
            "View Hugging Face Spaces",
            f'  <g transform="translate(15, 12)" fill="none" stroke="{t.emerald}" stroke-width="1.35">\n'
            '    <circle cx="7" cy="7" r="5.8"/>\n'
            f'    <circle cx="5" cy="5.8" r="0.9" fill="{t.emerald}" stroke="none"/>\n'
            f'    <circle cx="9" cy="5.8" r="0.9" fill="{t.emerald}" stroke="none"/>\n'
            '    <path d="M4.5 8.8c.7 1.1 1.6 1.6 2.5 1.6s1.8-.5 2.5-1.6" stroke-linecap="round"/>\n'
            "  </g>",
        ),
        "email": (
            96,
            "Email",
            "Send an email to Abdullah Hussien",
            f'  <g transform="translate(15, 12)" fill="none" stroke="{t.burgundy}" stroke-width="1.4" stroke-linejoin="round">\n'
            '    <rect x="1" y="2.4" width="12" height="9.2" rx="1.6"/>\n'
            '    <path d="M1.6 3.2L7 7.6l5.4-4.4"/>\n'
            "  </g>",
        ),
    }

    w, label, title, icon = specs[kind]
    body = f"""  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t.surface}" stroke="{t.border_strong}" stroke-width="1"/>
{icon}
  <text x="36" y="23" class="sans" font-size="11.8" font-weight="600" fill="{t.ink}">{esc(label)}</text>"""
    return svg_document(w, h, title, body)


# ---------------------------------------------------------------------------
# 3. Production Impact Strip (880 x 176)
# ---------------------------------------------------------------------------
def render_impact(t: Theme) -> str:
    w, h = 880, 176
    card_w, card_h, card_y, gap = 208, 134, 36, 16

    clip_defs = "\n".join(
        f'    <clipPath id="impClip{i}">'
        f'<rect x="{i * (card_w + gap) + 0.5}" y="{card_y + 0.5}" width="{card_w - 1}" height="{card_h - 1}" rx="13.5"/>'
        "</clipPath>"
        for i in range(4)
    )
    defs = f"""    <linearGradient id="covGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.cobalt}"/>
      <stop offset="100%" stop-color="{t.emerald}"/>
    </linearGradient>
{clip_defs}"""

    cards_svg: list[str] = []

    def card_shell(idx: int, accent: str, tag: str, value: str, value_size: int, label: str, visual: str) -> str:
        x = idx * (card_w + gap)
        clip_id = f"impClip{idx}"
        return f"""  <rect x="{x + 0.5}" y="{card_y + 0.5}" width="{card_w - 1}" height="{card_h - 1}" rx="14" fill="{t.surface}" stroke="{t.border}" stroke-width="1"/>
  <rect x="{x}" y="{card_y}" width="{card_w}" height="3" fill="{accent}" clip-path="url(#{clip_id})" opacity="0.88"/>
  <text x="{x + 18}" y="{card_y + 22}" class="mono" font-size="8.8" font-weight="600" letter-spacing="0.8" fill="{t.ink_muted}">{esc(tag)}</text>
  <text x="{x + 18}" y="{card_y + 57}" class="sans tnum" font-size="{value_size}" font-weight="800" letter-spacing="-0.9" fill="{t.ink}">{esc(value)}</text>
  <text x="{x + 18}" y="{card_y + 76}" class="sans" font-size="11.6" font-weight="600" fill="{t.ink_secondary}">{esc(label)}</text>
{visual}"""

    # Card 0: 50x latency delta bars
    x0 = 0
    vis0 = (
        f'  <rect x="{x0 + 18}" y="{card_y + 92}" width="118" height="5" rx="2.5" fill="{t.bar_muted}"/>\n'
        f'  <text x="{x0 + 190}" y="{card_y + 97}" text-anchor="end" class="mono tnum" font-size="8.6" fill="{t.ink_muted}">230 ms</text>\n'
        f'  <rect x="{x0 + 18}" y="{card_y + 104}" width="118" height="5" rx="2.5" fill="{t.surface_alt}"/>\n'
        f'  <rect x="{x0 + 18}" y="{card_y + 104}" width="7" height="5" rx="2.5" fill="{t.emerald}"/>\n'
        f'  <text x="{x0 + 190}" y="{card_y + 109}" text-anchor="end" class="mono tnum" font-size="8.6" font-weight="600" fill="{t.emerald}">4.6 ms</text>\n'
        f'  <text x="{x0 + 18}" y="{card_y + 123}" class="mono tnum" font-size="8.6" fill="{t.ink_muted}">16.5 → 214 req/s peak</text>'
    )
    cards_svg.append(card_shell(0, t.emerald, "LATENCY · P50", "50×", 32, "Lower serving latency", vis0))

    # Card 1: 37x warm retrains (segmented embedding cache blocks)
    x1 = card_w + gap
    segs = []
    for s in range(10):
        sx = x1 + 18 + s * 17.4
        fill = t.cobalt_soft if s < 9 else t.cobalt
        stroke = t.cobalt if s < 9 else t.cobalt
        op = "0.42" if s < 9 else "1"
        segs.append(
            f'  <rect x="{sx:.1f}" y="{card_y + 94}" width="13.5" height="11" rx="2.5" '
            f'fill="{fill}" stroke="{stroke}" stroke-opacity="{op}" stroke-width="0.9"/>'
        )
    vis1 = (
        "\n".join(segs)
        + f'\n  <text x="{x1 + 18}" y="{card_y + 123}" class="mono" font-size="8.6" fill="{t.ink_muted}">Skip unchanged embeddings</text>'
    )
    cards_svg.append(card_shell(1, t.cobalt, "TRAINING PIPELINE", "37×", 32, "Faster warm retrains", vis1))

    # Card 2: 3.6–4.1x LLM cost reduction
    x2 = 2 * (card_w + gap)
    vis2 = (
        f'  <rect x="{x2 + 18}" y="{card_y + 92}" width="118" height="5" rx="2.5" fill="{t.bar_muted}"/>\n'
        f'  <text x="{x2 + 190}" y="{card_y + 97}" text-anchor="end" class="mono tnum" font-size="8.6" fill="{t.ink_muted}">$0.83</text>\n'
        f'  <rect x="{x2 + 18}" y="{card_y + 104}" width="118" height="5" rx="2.5" fill="{t.surface_alt}"/>\n'
        f'  <rect x="{x2 + 18}" y="{card_y + 104}" width="71" height="5" rx="2.5" fill="{t.emerald}"/>\n'
        f'  <text x="{x2 + 190}" y="{card_y + 109}" text-anchor="end" class="mono tnum" font-size="8.6" font-weight="600" fill="{t.emerald}">$0.50</text>\n'
        f'  <text x="{x2 + 18}" y="{card_y + 123}" class="mono tnum" font-size="8.6" fill="{t.ink_muted}">Long-PDF · −22% session</text>'
    )
    cards_svg.append(card_shell(2, t.emerald, "INFERENCE SPEND", "3.6–4.1×", 28, "Lower LLM cost", vis2))

    # Card 3: ~2,000 automated tests (95% gauge)
    x3 = 3 * (card_w + gap)
    vis3 = (
        f'  <rect x="{x3 + 18}" y="{card_y + 96}" width="172" height="7" rx="3.5" fill="{t.surface_alt}"/>\n'
        f'  <rect x="{x3 + 18}" y="{card_y + 96}" width="163" height="7" rx="3.5" fill="url(#covGrad)"/>\n'
        f'  <text x="{x3 + 18}" y="{card_y + 123}" class="mono tnum" font-size="8.6" fill="{t.ink_muted}">95% ML cov · 800+ LLM</text>'
    )
    cards_svg.append(card_shell(3, t.cobalt, "QUALITY & CI", "~2,000", 31, "Automated tests", vis3))

    body = (
        section_header(
            t,
            "01",
            "PRODUCTION IMPACT · ADWAT",
            "Selected public outcomes · architectures omitted",
            width=w,
            y=6,
        )
        + "\n"
        + "\n".join(cards_svg)
    )
    return svg_document(w, h, "Production Impact Metrics at Adwat", body, defs=defs)


# ---------------------------------------------------------------------------
# 4. Selected Work Header (880 x 30) + 4 Bento Project Cards (432 x 218)
# ---------------------------------------------------------------------------
def render_section_work(t: Theme) -> str:
    w, h = 880, 22
    body = section_header(t, "02", "SELECTED WORK", "Click any card to inspect", width=w, y=2)
    return svg_document(w, h, "Selected Work Section Header", body)


def _stack_pills_row(t: Theme, items: list[str], x_start: float, y: float) -> str:
    parts: list[str] = []
    cx = x_start
    for item in items:
        markup, pw = pill(
            cx,
            y,
            item,
            fill=t.surface_alt,
            text_color=t.ink_secondary,
            stroke=t.border,
            font_size=9.1,
            height=21,
            px=8.0,
            mono=True,
            rx=6.0,
        )
        parts.append(f"  {markup}")
        cx += pw + 6.5
    return "\n".join(parts)


def _project_card_frame(
    t: Theme,
    badge_label: str,
    year: str,
    accent: str,
    accent_soft: str,
    title: str,
    subtitle: str,
    diagram: str,
    stack: list[str],
    a11y_title: str,
) -> str:
    w, h = 432, 218
    tag_svg, tag_w = pill(
        18,
        17,
        badge_label,
        fill=accent_soft,
        text_color=accent,
        stroke=accent,
        font_size=8.6,
        height=20,
        px=7.5,
        mono=True,
        bold=True,
        rx=6.0,
    )
    # Soften badge border opacity by injecting stroke-opacity
    tag_svg = tag_svg.replace('stroke-width="1"', 'stroke-opacity="0.28" stroke-width="0.9"')
    year_x = 18 + tag_w + 9

    defs = f"""    <clipPath id="pClip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14.5"/>
    </clipPath>"""

    body = f"""  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="15" fill="{t.surface}" stroke="{t.border}" stroke-width="1"/>
  <rect x="0" y="0" width="{w}" height="3" fill="{accent}" clip-path="url(#pClip)" opacity="0.88"/>

  <!-- Top row: category badge + year + link cue -->
  {tag_svg}
  <text x="{year_x:.1f}" y="30.2" class="mono tnum" font-size="9.5" font-weight="500" fill="{t.ink_muted}">{esc(year)}</text>
  <rect x="389" y="15" width="25" height="25" rx="7.5" fill="{t.surface_alt}" stroke="{t.border}" stroke-width="0.9"/>
  <text x="401.5" y="31.3" text-anchor="middle" class="sans" font-size="11.8" font-weight="700" fill="{accent}">↗</text>

  <!-- Title & 1-line description -->
  <text x="18" y="61" class="sans" font-size="16.2" font-weight="700" letter-spacing="-0.3" fill="{t.ink}">{esc(title)}</text>
  <text x="18" y="80" class="sans" font-size="11.7" fill="{t.ink_secondary}">{esc(subtitle)}</text>

  <!-- Inset schematic container -->
  <rect x="18" y="94" width="396" height="72" rx="10" fill="{t.card_inset}" stroke="{t.border}" stroke-width="0.9"/>
{diagram}

  <!-- Stack tags -->
{_stack_pills_row(t, stack, 18, 180)}"""

    return svg_document(w, h, a11y_title, body, defs=defs)


def _node_box(
    t: Theme,
    x: float,
    y: float,
    w: float,
    h: float,
    top_label: str,
    bottom_label: str,
    accent: str,
) -> str:
    cx = x + w / 2
    return (
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="7" '
        f'fill="{t.surface}" stroke="{t.border_strong}" stroke-width="0.9"/>\n'
        f'  <text x="{cx:.1f}" y="{y + 15.5:.1f}" text-anchor="middle" class="sans" '
        f'font-size="10.2" font-weight="700" fill="{t.ink}">{esc(top_label)}</text>\n'
        f'  <text x="{cx:.1f}" y="{y + 28.5:.1f}" text-anchor="middle" class="mono tnum" '
        f'font-size="8.6" font-weight="600" fill="{accent}">{esc(bottom_label)}</text>'
    )


def _arrow(x1: float, x2: float, y: float, color: str) -> str:
    return (
        f'  <line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2 - 4:.1f}" y2="{y:.1f}" '
        f'stroke="{color}" stroke-width="1.3" stroke-linecap="round"/>\n'
        f'  <path d="M{x2 - 5.5:.1f} {y - 3.2:.1f} L{x2:.1f} {y:.1f} L{x2 - 5.5:.1f} {y + 3.2:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def render_project_seazera(t: Theme) -> str:
    diagram = "\n".join(
        [
            _node_box(t, 30, 106, 108, 37, "1 · YOLO Detect", "93.6% mAP@0.5", t.burgundy),
            _arrow(140, 160, 124.5, t.burgundy),
            _node_box(t, 162, 106, 108, 37, "2 · ResNet50", "84.0% test acc", t.cobalt),
            _arrow(272, 292, 124.5, t.cobalt),
            _node_box(t, 294, 106, 108, 37, "3 · U-Net Mask", "0.858 Dice", t.emerald),
            f'  <text x="216" y="157.5" text-anchor="middle" class="mono" font-size="8.3" fill="{t.ink_muted}">'
            "Nile tilapia localization → pathology class → 0.751 IoU lesions</text>",
        ]
    )
    return _project_card_frame(
        t,
        badge_label="GRADUATION PROJECT",
        year="2025",
        accent=t.burgundy,
        accent_soft=t.burgundy_soft,
        title="SeaZera — Fish Disease Detection",
        subtitle="3-stage aquaculture computer vision pipeline for tilapia.",
        diagram=diagram,
        stack=["PyTorch", "TensorFlow", "YOLO", "U-Net", "OpenCV"],
        a11y_title="SeaZera Fish Disease Detection — interactive showcase on abdullahhussien.me",
    )


def render_project_anibot(t: Theme) -> str:
    diagram = "\n".join(
        [
            _node_box(t, 30, 102, 108, 34, "Extract", "JSON prefs", t.cobalt),
            _arrow(140, 160, 119, t.emerald),
            _node_box(t, 162, 102, 108, 34, "Fetch", "Jikan API", t.emerald),
            _arrow(272, 292, 119, t.emerald),
            _node_box(t, 294, 102, 108, 34, "Synthesize", "AniBot UI", t.cobalt),
            f'  <path d="M 192 136 C 192 145.5, 240 145.5, 240 136" fill="none" stroke="{t.emerald}" '
            f'stroke-opacity="0.72" stroke-width="1.1" stroke-dasharray="2.5 2.5"/>',
            f'  <text x="216" y="158.5" text-anchor="middle" class="mono" font-size="8.2" fill="{t.ink_muted}">'
            "LangGraph 3-node workflow · offline fallback dataset</text>",
        ]
    )
    return _project_card_frame(
        t,
        badge_label="LIVE · HF SPACES",
        year="2026",
        accent=t.emerald,
        accent_soft=t.emerald_soft,
        title="AniBot — AI Anime Recommender",
        subtitle="Natural-language discovery agent with live React chat UI.",
        diagram=diagram,
        stack=["FastAPI", "LangGraph", "React", "Tailwind", "Docker"],
        a11y_title="AniBot Conversational AI Anime Recommender repository",
    )


def render_project_medical(t: Theme) -> str:
    diagram = "\n".join(
        [
            _node_box(t, 30, 106, 78, 37, "PDFs", "Chunked", t.ink_secondary),
            _arrow(110, 125, 124.5, t.cobalt),
            _node_box(t, 127, 106, 80, 37, "Embed", "Vectors", t.cobalt),
            _arrow(209, 224, 124.5, t.cobalt),
            _node_box(t, 226, 106, 82, 37, "Pinecone", "Top-K", t.emerald),
            _arrow(310, 325, 124.5, t.emerald),
            _node_box(t, 327, 106, 75, 37, "LLM", "Grounded", t.cobalt),
            f'  <text x="216" y="157.5" text-anchor="middle" class="mono" font-size="8.3" fill="{t.ink_muted}">'
            "Semantic ingestion → retrieval chain → containerized AWS deploy</text>",
        ]
    )
    return _project_card_frame(
        t,
        badge_label="OPEN SOURCE · AWS",
        year="2025",
        accent=t.cobalt,
        accent_soft=t.cobalt_soft,
        title="Medical AI Chatbot (RAG)",
        subtitle="Document-grounded medical Q&A via vector similarity search.",
        diagram=diagram,
        stack=["LangChain", "Pinecone", "Flask", "Docker", "AWS"],
        a11y_title="Medical AI Chatbot RAG repository",
    )


def render_project_gesture(t: Theme) -> str:
    # Mini webcam viewport with YOLOv5 corner brackets + clean OS action chip grid
    cam_x, cam_y, cam_w, cam_h = 30, 104, 122, 52
    diagram = f"""  <rect x="{cam_x}" y="{cam_y}" width="{cam_w}" height="{cam_h}" rx="7" fill="{t.surface}" stroke="{t.border_strong}" stroke-width="0.9"/>
  <!-- Corner-bracket YOLOv5 detection reticle -->
  <g fill="none" stroke="{t.burgundy}" stroke-width="1.6" stroke-linecap="round">
    <path d="M{cam_x + 14} {cam_y + 18}v-6h6"/>
    <path d="M{cam_x + 62} {cam_y + 12}h6v6"/>
    <path d="M{cam_x + 14} {cam_y + 36}v6h6"/>
    <path d="M{cam_x + 62} {cam_y + 42}h6v-6"/>
  </g>
  <!-- Stylized 5-point hand gesture landmarks -->
  <g stroke="{t.cobalt}" stroke-width="1.2" stroke-linecap="round">
    <line x1="{cam_x + 41}" y1="{cam_y + 34}" x2="{cam_x + 30}" y2="{cam_y + 26}"/>
    <line x1="{cam_x + 41}" y1="{cam_y + 34}" x2="{cam_x + 36}" y2="{cam_y + 19}"/>
    <line x1="{cam_x + 41}" y1="{cam_y + 34}" x2="{cam_x + 42}" y2="{cam_y + 17}"/>
    <line x1="{cam_x + 41}" y1="{cam_y + 34}" x2="{cam_x + 48}" y2="{cam_y + 20}"/>
    <line x1="{cam_x + 41}" y1="{cam_y + 34}" x2="{cam_x + 53}" y2="{cam_y + 25}"/>
  </g>
  <circle cx="{cam_x + 41}" cy="{cam_y + 34}" r="2.6" fill="{t.burgundy}"/>
  <circle cx="{cam_x + 30}" cy="{cam_y + 26}" r="1.7" fill="{t.cobalt}"/>
  <circle cx="{cam_x + 36}" cy="{cam_y + 19}" r="1.7" fill="{t.cobalt}"/>
  <circle cx="{cam_x + 42}" cy="{cam_y + 17}" r="1.7" fill="{t.cobalt}"/>
  <circle cx="{cam_x + 48}" cy="{cam_y + 20}" r="1.7" fill="{t.cobalt}"/>
  <circle cx="{cam_x + 53}" cy="{cam_y + 25}" r="1.7" fill="{t.cobalt}"/>
  <rect x="{cam_x + 76}" y="{cam_y + 11}" width="36" height="15" rx="4" fill="{t.emerald_soft}"/>
  <text x="{cam_x + 94}" y="{cam_y + 21.5}" text-anchor="middle" class="mono tnum" font-size="8.2" font-weight="600" fill="{t.emerald}">0.96</text>
  <text x="{cam_x + 94}" y="{cam_y + 39}" text-anchor="middle" class="mono" font-size="7.6" fill="{t.ink_muted}">LIVE</text>
  <text x="{cam_x + 94}" y="{cam_y + 47}" text-anchor="middle" class="mono" font-size="7.2" fill="{t.ink_muted}">WEBCAM</text>

{_arrow(156, 178, 130, t.burgundy)}

  <!-- OS Controls matrix -->
  <rect x="182" y="104" width="220" height="52" rx="7" fill="{t.surface}" stroke="{t.border_strong}" stroke-width="0.9"/>
  <text x="195" y="120" class="sans" font-size="10.2" font-weight="700" fill="{t.ink}">10 Real-Time OS Commands</text>
  <text x="195" y="135.5" class="mono" font-size="8.3" fill="{t.ink_secondary}">Audio · Brightness · Media</text>
  <text x="195" y="148.5" class="mono" font-size="8.3" fill="{t.burgundy}">Voice Wake · Safe Power Guard</text>"""

    return _project_card_frame(
        t,
        badge_label="PUBLISHED RESEARCH",
        year="2025",
        accent=t.burgundy,
        accent_soft=t.burgundy_soft,
        title="Hand Gesture Recognition",
        subtitle="Touchless workstation control powered by real-time YOLOv5.",
        diagram=diagram,
        stack=["YOLOv5", "PyTorch", "OpenCV", "TensorFlow"],
        a11y_title="Hand Gesture Recognition YOLOv5 repository",
    )


# ---------------------------------------------------------------------------
# 5. Engineering Stack Matrix (880 x 240)
# ---------------------------------------------------------------------------
def render_stack(t: Theme) -> str:
    w, h = 880, 240
    card_w, card_h, gap_x, gap_y = 282, 92, 17, 14

    groups = [
        (
            "Languages & Data",
            "CORE",
            t.cobalt,
            t.cobalt_soft,
            "Python (strong) · SQL · TypeScript",
            "Pandas · NumPy · REST APIs · Scraping",
        ),
        (
            "LLMs & Agents",
            "GENAI",
            t.emerald,
            t.emerald_soft,
            "Claude · GPT · Gemini · RAG · Tool Use",
            "Prompt Caching · LangChain · LangGraph",
        ),
        (
            "Fine-Tuning & Eval",
            "EVAL",
            t.cobalt,
            t.cobalt_soft,
            "PEFT / LoRA · lm-evaluation-harness",
            "LightEval · Benchmarks · Cost vs Quality",
        ),
        (
            "ML & Vision",
            "VISION",
            t.burgundy,
            t.burgundy_soft,
            "PyTorch · TensorFlow · scikit-learn",
            "RecSys · YOLO · OpenCV · U-Net · ResNet",
        ),
        (
            "Backend & MLOps",
            "INFRA",
            t.emerald,
            t.emerald_soft,
            "FastAPI · gRPC · MLflow · Redis · AWS",
            "PostgreSQL · Pinecone · Docker · CI/CD",
        ),
        (
            "Frontend & Testing",
            "WEB",
            t.burgundy,
            t.burgundy_soft,
            "React · Next.js · Tailwind CSS",
            "Vitest · Playwright · Linux · LangSmith",
        ),
    ]

    cells: list[str] = []
    for idx, (title, code, accent, accent_soft, line1, line2) in enumerate(groups):
        col = idx % 3
        row = idx // 3
        x = col * (card_w + gap_x)
        y = 36 + row * (card_h + gap_y)
        code_svg, code_w = pill(
            0,
            y + 13,
            code,
            fill=accent_soft,
            text_color=accent,
            font_size=8.0,
            height=17,
            px=6.0,
            mono=True,
            bold=True,
            rx=4.5,
        )
        # Position code badge flush right at x + card_w - 16
        shift_x = x + card_w - 16 - code_w
        code_svg = f'<g transform="translate({shift_x:.1f}, 0)">{code_svg}</g>'
        cells.append(
            f'  <rect x="{x + 0.5}" y="{y + 0.5}" width="{card_w - 1}" height="{card_h - 1}" rx="13" '
            f'fill="{t.surface}" stroke="{t.border}" stroke-width="1"/>\n'
            f'  <circle cx="{x + 20}" cy="{y + 21.5}" r="3.6" fill="{accent}"/>\n'
            f'  <text x="{x + 31}" y="{y + 25.2}" class="sans" font-size="12.6" font-weight="700" '
            f'letter-spacing="-0.15" fill="{t.ink}">{esc(title)}</text>\n'
            f"  {code_svg}\n"
            f'  <line x1="{x + 16}" y1="{y + 39}" x2="{x + card_w - 16}" y2="{y + 39}" '
            f'stroke="{t.border}" stroke-width="0.9"/>\n'
            f'  <text x="{x + 16}" y="{y + 58}" class="sans" font-size="11.0" font-weight="500" '
            f'fill="{t.ink_secondary}">{esc(line1)}</text>\n'
            f'  <text x="{x + 16}" y="{y + 76}" class="sans" font-size="10.7" '
            f'fill="{t.ink_muted}">{esc(line2)}</text>'
        )

    body = (
        section_header(
            t,
            "03",
            "ENGINEERING STACK",
            "Core tools shipped in production & research",
            width=w,
            y=6,
        )
        + "\n"
        + "\n".join(cells)
    )
    return svg_document(w, h, "Engineering Stack and Technical Capabilities", body)


# ---------------------------------------------------------------------------
# 6. Live GitHub Telemetry (880 x 208)
# ---------------------------------------------------------------------------
def render_telemetry(t: Theme, stats: dict[str, Any]) -> str:
    w, h = 880, 208
    synced_date = str(stats.get("synced_date", "—"))
    total_contribs = int(stats.get("total_contributions", 0))
    active_days = int(stats.get("active_days", 0))
    public_projects = int(stats.get("public_projects", 0))
    peak = stats.get("peak_month") or {"label": "—", "count": 0, "key": ""}
    peak_count = int(peak.get("count", 0))
    peak_label = str(peak.get("label", "—"))
    peak_key = str(peak.get("key", ""))
    monthly: list[dict[str, Any]] = list(stats.get("monthly_contributions") or [])
    languages: list[dict[str, Any]] = list(stats.get("languages") or [])

    defs = f"""    <linearGradient id="peakBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t.emerald}"/>
      <stop offset="100%" stop-color="{t.cobalt}"/>
    </linearGradient>
    <linearGradient id="currBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t.cobalt_bright}"/>
      <stop offset="100%" stop-color="{t.cobalt}"/>
    </linearGradient>
    <clipPath id="langBarClip">
      <rect x="654" y="74" width="204" height="9" rx="4.5"/>
    </clipPath>"""

    css = """    .sync-dot { animation: syncPulse 3s ease-in-out infinite; }
    @keyframes syncPulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }"""

    # Center chart: 12-month vertical velocity bars
    chart_x, chart_w = 248.0, 364.0
    plot_top, plot_bottom = 86.0, 166.0
    plot_h = plot_bottom - plot_top
    max_val = max((int(m.get("count", 0)) for m in monthly), default=1) or 1

    bars_svg: list[str] = [
        f'  <line x1="{chart_x:.1f}" y1="{plot_top:.1f}" x2="{chart_x + chart_w:.1f}" y2="{plot_top:.1f}" '
        f'stroke="{t.border}" stroke-width="0.8" stroke-dasharray="3 3"/>',
        f'  <line x1="{chart_x:.1f}" y1="{plot_top + plot_h / 2:.1f}" x2="{chart_x + chart_w:.1f}" y2="{plot_top + plot_h / 2:.1f}" '
        f'stroke="{t.border}" stroke-width="0.8" stroke-dasharray="3 3"/>',
        f'  <line x1="{chart_x:.1f}" y1="{plot_bottom:.1f}" x2="{chart_x + chart_w:.1f}" y2="{plot_bottom:.1f}" '
        f'stroke="{t.border_strong}" stroke-width="0.9"/>',
    ]

    n = max(len(monthly), 1)
    step = chart_w / n
    bar_w = min(19.0, step * 0.62)
    trend_points: list[str] = []

    for i, item in enumerate(monthly):
        cnt = int(item.get("count", 0))
        lbl = str(item.get("label", ""))[:3]
        key = str(item.get("key", ""))
        cx = chart_x + step * (i + 0.5)
        bx = cx - bar_w / 2
        if cnt > 0:
            bh = max(6.0, (cnt / max_val) * plot_h)
        else:
            bh = 3.0
        by = plot_bottom - bh
        is_peak = cnt > 0 and (key == peak_key if peak_key else cnt == peak_count)
        is_last = i == len(monthly) - 1 and cnt > 0

        if is_peak:
            fill = "url(#peakBar)"
            op = "1"
        elif is_last:
            fill = "url(#currBar)"
            op = "0.9"
        elif cnt > 0:
            fill = t.bar_mid
            op = f"{0.48 + 0.42 * (cnt / max_val):.2f}"
        else:
            fill = t.bar_muted
            op = "0.7"

        bars_svg.append(
            f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" '
            f'rx="{min(4.2, bh / 2):.1f}" fill="{fill}" opacity="{op}"/>'
        )
        if is_peak:
            bars_svg.append(
                f'  <text x="{cx:.1f}" y="{by - 5:.1f}" text-anchor="middle" '
                f'class="mono tnum" font-size="8.2" font-weight="700" fill="{t.emerald}">{cnt}</text>'
            )
        lbl_color = t.ink if (is_peak or is_last) else t.ink_muted
        lbl_weight = "600" if (is_peak or is_last) else "500"
        bars_svg.append(
            f'  <text x="{cx:.1f}" y="{plot_bottom + 14.5:.1f}" text-anchor="middle" '
            f'class="mono" font-size="7.8" font-weight="{lbl_weight}" fill="{lbl_color}">{esc(lbl)}</text>'
        )
        trend_points.append(f"{cx:.1f},{by:.1f}")

    if len(trend_points) >= 2:
        bars_svg.insert(
            3,
            f'  <polyline points="{" ".join(trend_points)}" fill="none" stroke="{t.cobalt}" '
            f'stroke-opacity="{"0.26" if t.mode == "light" else "0.34"}" stroke-width="1.3" '
            f'stroke-linecap="round" stroke-linejoin="round"/>',
        )

    # Right panel: public project language mix
    seg_x = 654.0
    seg_total_w = 204.0
    pct_sum = sum(float(item.get("percent", 0.0)) for item in languages) or 100.0
    seg_rects: list[str] = [
        f'    <rect x="654" y="74" width="204" height="9" fill="{t.surface_alt}"/>'
    ]
    cursor = seg_x
    for idx, item in enumerate(languages):
        lname = str(item.get("name", ""))
        pct = float(item.get("percent", 0.0))
        color = lang_color(t.mode, lname)
        sw = (pct / pct_sum) * seg_total_w if idx < len(languages) - 1 else (seg_x + seg_total_w - cursor)
        draw_w = max(0.0, sw - (1.5 if idx < len(languages) - 1 else 0.0))
        seg_rects.append(
            f'    <rect x="{cursor:.1f}" y="74" width="{draw_w:.1f}" height="9" fill="{color}"/>'
        )
        cursor += sw

    lang_rows: list[str] = []
    for idx, item in enumerate(languages[:5]):
        ry = 103 + idx * 18.8
        lname = str(item.get("name", ""))
        pct = float(item.get("percent", 0.0))
        color = lang_color(t.mode, lname)
        lang_rows.append(
            f'  <circle cx="658.5" cy="{ry - 3.3:.1f}" r="3.6" fill="{color}"/>\n'
            f'  <text x="668" y="{ry:.1f}" class="sans" font-size="10.8" font-weight="500" fill="{t.ink}">{esc(lname)}</text>\n'
            f'  <text x="858" y="{ry:.1f}" text-anchor="end" class="mono tnum" font-size="9.8" font-weight="600" fill="{t.ink_secondary}">{pct:.1f}%</text>'
        )

    body = f"""{section_header(t, "04", "GITHUB TELEMETRY", f"Auto-synced · {synced_date} · GraphQL", width=w, y=6)}
  <rect x="0.5" y="36.5" width="{w - 1}" height="166" rx="15" fill="{t.surface}" stroke="{t.border}" stroke-width="1"/>

  <!-- Vertical panel dividers -->
  <line x1="226" y1="54" x2="226" y2="185" stroke="{t.border}" stroke-width="1"/>
  <line x1="632" y1="54" x2="632" y2="185" stroke="{t.border}" stroke-width="1"/>

  <!-- Left panel: headline counters -->
  <text x="22" y="60" class="mono" font-size="8.8" font-weight="600" letter-spacing="0.8" fill="{t.ink_muted}">ROLLING 12 MO</text>
  <circle cx="177" cy="56.8" r="2.7" fill="{t.emerald}" class="sync-dot"/>
  <text x="184" y="60" class="mono" font-size="8.2" font-weight="600" fill="{t.emerald}">SYNC</text>
  <text x="22" y="100" class="sans tnum" font-size="37" font-weight="800" letter-spacing="-1.2" fill="{t.ink}">{total_contribs:,}</text>
  <text x="22" y="117" class="sans" font-size="11.2" font-weight="500" fill="{t.ink_secondary}">total contributions</text>
  <line x1="22" y1="130" x2="205" y2="130" stroke="{t.border}" stroke-width="0.9"/>

  <text x="22" y="148" class="sans" font-size="10.4" fill="{t.ink_muted}">Peak month</text>
  <text x="205" y="148" text-anchor="end" class="mono tnum" font-size="10.1" font-weight="600" fill="{t.ink}">{peak_count} · {esc(peak_label)}</text>
  <text x="22" y="165" class="sans" font-size="10.4" fill="{t.ink_muted}">Active days</text>
  <text x="205" y="165" text-anchor="end" class="mono tnum" font-size="10.1" font-weight="600" fill="{t.ink}">{active_days}</text>
  <text x="22" y="182" class="sans" font-size="10.4" fill="{t.ink_muted}">Public projects</text>
  <text x="205" y="182" text-anchor="end" class="mono tnum" font-size="10.1" font-weight="600" fill="{t.ink}">{public_projects}</text>

  <!-- Center panel: 12-month contribution velocity -->
  <text x="248" y="60" class="mono" font-size="8.8" font-weight="600" letter-spacing="0.8" fill="{t.ink_muted}">MONTHLY VELOCITY</text>
  <text x="612" y="60" text-anchor="end" class="mono tnum" font-size="8.6" font-weight="500" fill="{t.cobalt}">Peak {peak_count} in {esc(peak_label)}</text>
{chr(10).join(bars_svg)}

  <!-- Right panel: public code mix -->
  <text x="654" y="60" class="mono" font-size="8.8" font-weight="600" letter-spacing="0.8" fill="{t.ink_muted}">PUBLIC CODE MIX</text>
  <text x="858" y="60" text-anchor="end" class="mono" font-size="8.2" fill="{t.ink_muted}">Non-fork</text>
  <g clip-path="url(#langBarClip)">
{chr(10).join(seg_rects)}
  </g>
{chr(10).join(lang_rows)}"""

    return svg_document(
        w,
        h,
        f"Live GitHub Telemetry for {stats.get('username', DEFAULT_USERNAME)} ({total_contribs} contributions)",
        body,
        defs=defs,
        css=css,
        animated=True,
    )


# ---------------------------------------------------------------------------
# 7. Footer Strip (880 x 66)
# ---------------------------------------------------------------------------
def render_footer(t: Theme) -> str:
    w, h = 880, 66
    defs = f"""    <linearGradient id="footMono" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t.mono_bg_start}"/>
      <stop offset="100%" stop-color="{t.mono_bg_end}"/>
    </linearGradient>"""

    body = f"""  <rect x="0.5" y="4.5" width="{w - 1}" height="57" rx="14" fill="{t.surface}" stroke="{t.border}" stroke-width="1"/>
{monogram_badge(t, 20, 18, size=30, grad_id="footMono")}
  <text x="62" y="31.5" class="sans" font-size="12.6" font-weight="700" fill="{t.ink}">Building fast, well-tested AI systems.</text>
  <text x="62" y="45.8" class="mono" font-size="9.2" fill="{t.ink_muted}">abdullahhussien200377@gmail.com · Cairo, Egypt</text>
  <rect x="692" y="19" width="168" height="28" rx="8" fill="{t.cobalt_soft}" stroke="{t.cobalt}" stroke-opacity="0.28" stroke-width="0.9"/>
  <text x="776" y="36.5" text-anchor="middle" class="mono" font-size="10.0" font-weight="600" fill="{t.cobalt}">abdullahhussien.me ↗</text>"""

    return svg_document(w, h, "Abdullah Hussien — Portfolio Footer", body, defs=defs)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def render_asset(name: str, theme: Theme, stats: dict[str, Any]) -> str:
    if name == "hero":
        return render_hero(theme)
    if name.startswith("pill-"):
        return render_pill(theme, name.removeprefix("pill-"))
    if name == "impact":
        return render_impact(theme)
    if name == "section-work":
        return render_section_work(theme)
    if name == "project-seazera":
        return render_project_seazera(theme)
    if name == "project-anibot":
        return render_project_anibot(theme)
    if name == "project-medical":
        return render_project_medical(theme)
    if name == "project-gesture":
        return render_project_gesture(theme)
    if name == "stack":
        return render_stack(theme)
    if name == "telemetry":
        return render_telemetry(theme, stats)
    if name == "footer":
        return render_footer(theme)
    raise ValueError(f"Unknown SVG asset: {name!r}")


def generate_all(stats: dict[str, Any], out_dir: Path) -> list[Path]:
    """Render all 15 light/dark SVG pairs (30 files) into ``out_dir``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for base in ASSET_NAMES:
        for mode, theme in THEMES.items():
            svg = render_asset(base, theme, stats)
            target = out_dir / f"{base}-{mode}.svg"
            target.write_text(svg, encoding="utf-8", newline="\n")
            written.append(target)
    return written


def main(argv: list[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Generate dual-theme GitHub profile SVGs.")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--refresh",
        action="store_true",
        help="Fetch live telemetry via GitHub GraphQL API (fails if unavailable).",
    )
    mode_group.add_argument(
        "--offline",
        action="store_true",
        help="Force rendering from cached stats JSON without calling GitHub API.",
    )
    parser.add_argument("--username", default=DEFAULT_USERNAME, help="GitHub username.")
    parser.add_argument(
        "--stats",
        type=Path,
        default=repo_root / "data" / "stats.json",
        help="Path to cached telemetry JSON.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=repo_root / "assets",
        help="Output directory for generated SVG files.",
    )
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if args.refresh:
        stats = fetch_live_stats(token=token, username=args.username)
        save_stats(stats, args.stats)
    elif args.offline or not token:
        stats = load_cached_stats(args.stats)
    else:
        stats = fetch_live_stats(token=token, username=args.username)
        save_stats(stats, args.stats)

    written = generate_all(stats, args.out)
    print(f"Generated {len(written)} SVG assets in {args.out} (synced {stats.get('synced_date')}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

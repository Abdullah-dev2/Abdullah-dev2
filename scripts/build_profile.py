"""Build dual-theme 'Inside the Network' SVGs for Abdullah-dev2 (pure Python stdlib).

Unified directly with https://abdullahhussien.me (v5 "Inside the network"):
- Instrument Serif (upright + italic), Instrument Sans, JetBrains Mono (self-hosted WOFF2)
- Warm obsidian (#0b0b0a), warm bone (#ece7df), signal vermilion (#ff6a2b), 5-layer spectrum
- Three surgical, portrait-free visual plates:
  1. assets/network-hero-{dark,light}.svg      : 3D-projected 5-layer stippled point-cloud neural
                                                  network with synchronized forward-pass signal waves
  2. assets/pipeline-chapters-{dark,light}.svg : Borderless hairline-ruled 4-stage visual specimen
                                                  strip (Embeddings · SeaZera CV · Evaluation · Production)
  3. assets/signal-footer-{dark,light}.svg     : Auto-synced borderless 52-week public commit pulse
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import urllib.error
import urllib.request
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from xml.sax.saxutils import escape as _xml_escape

DEFAULT_USERNAME = "Abdullah-dev2"
GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"
ROOT = Path(__file__).resolve().parent.parent

MONTH_ABBR = {
    "01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
    "05": "May", "06": "Jun", "07": "Jul", "08": "Aug",
    "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec",
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(
      first: 100
      ownerAffiliations: OWNER
      privacy: PUBLIC
      isFork: false
      orderBy: { field: PUSHED_AT, direction: DESC }
    ) {
      nodes {
        name
        isPrivate
        isFork
        languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
  }
}
""".strip()

PLATE_NAMES: tuple[str, ...] = (
    "network-hero",
    "pipeline-chapters",
    "signal-footer",
)

# Exact 5-layer pipeline definition from abdullahhussien.me (src/data/portfolio.ts)
PIPELINE_LAYERS: tuple[dict[str, Any], ...] = (
    {"code": "01", "name": "DATA", "nodes": 4, "hex": "#8faedc"},
    {"code": "02", "name": "EMBEDDINGS", "nodes": 6, "hex": "#8fcc9e"},
    {"code": "03", "name": "MODELS", "nodes": 6, "hex": "#f0e8d9"},
    {"code": "04", "name": "EVALUATION", "nodes": 4, "hex": "#f7c980"},
    {"code": "05", "name": "PRODUCTION", "nodes": 2, "hex": "#ff6a2b"},
)

FONT_SPECS: dict[str, tuple[str, str, str, str]] = {
    # key -> (filename, css family, font-weight, font-style)
    "serif": ("instrument-serif-400.woff2", "Instrument Serif", "400", "normal"),
    "serif_i": ("instrument-serif-400-italic.woff2", "Instrument Serif", "400", "italic"),
    "sans": ("instrument-sans-var.woff2", "Instrument Sans", "400 700", "normal"),
    "mono": ("jetbrains-mono-400.woff2", "JetBrains Mono", "400", "normal"),
    "mono_m": ("jetbrains-mono-500.woff2", "JetBrains Mono", "500", "normal"),
}


@dataclass(frozen=True)
class Theme:
    mode: str
    hero_border: str
    hairline: str
    hairline_soft: str
    ink: str
    ink_2: str
    ink_3: str
    accent: str
    accent_soft: str
    live: str
    c_data: str
    c_embed: str
    c_model: str
    c_eval: str
    c_prod: str
    fish_body: str
    fish_rim: str
    bar_muted: str
    bar_track: str
    pulse_idle: str
    pulse_mid: str
    pulse_peak: str


DARK = Theme(
    mode="dark",
    hero_border="rgba(236,231,223,0.11)",
    hairline="rgba(236,231,223,0.13)",
    hairline_soft="rgba(236,231,223,0.07)",
    ink="#ece7df",
    ink_2="#b4aea5",
    ink_3="#8d877e",
    accent="#ff6a2b",
    accent_soft="#ff9466",
    live="#7fd69a",
    c_data="#8faedc",
    c_embed="#8fcc9e",
    c_model="#f0e8d9",
    c_eval="#f7c980",
    c_prod="#ff6a2b",
    fish_body="#cfc9be",
    fish_rim="#f2ede4",
    bar_muted="#4d4943",
    bar_track="rgba(236,231,223,0.08)",
    pulse_idle="rgba(236,231,223,0.14)",
    pulse_mid="#8d877e",
    pulse_peak="#ff6a2b",
)

LIGHT = Theme(
    mode="light",
    hero_border="rgba(11,11,10,0.16)",
    hairline="rgba(20,19,17,0.13)",
    hairline_soft="rgba(20,19,17,0.07)",
    ink="#141311",
    ink_2="#4d4943",
    ink_3="#736e66",
    accent="#d9480f",
    accent_soft="#ea6a32",
    live="#1c7c4a",
    c_data="#2d5d92",
    c_embed="#1c7c4a",
    c_model="#262421",
    c_eval="#b56b08",
    c_prod="#d9480f",
    fish_body="#3b3833",
    fish_rim="#141311",
    bar_muted="#b8b2a8",
    bar_track="rgba(20,19,17,0.07)",
    pulse_idle="rgba(20,19,17,0.12)",
    pulse_mid="#736e66",
    pulse_peak="#d9480f",
)

THEMES: dict[str, Theme] = {"dark": DARK, "light": LIGHT}


def mulberry32(seed: int) -> Callable[[], float]:
    """Deterministic PRNG matching src/lib/scenes.ts."""
    state = seed & 0xFFFFFFFF

    def rand() -> float:
        nonlocal state
        state = (state + 0x6D2B79F5) & 0xFFFFFFFF
        t = state
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t = (t ^ (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF))) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    return rand


def gaussian(rand: Callable[[], float]) -> float:
    u = max(1e-6, rand())
    return math.sqrt(-2.0 * math.log(u)) * math.cos(2.0 * math.pi * rand())


def esc(text: Any) -> str:
    return _xml_escape(str(text), {"'": "&apos;", '"': "&quot;"})


def load_font_css(keys: tuple[str, ...]) -> str:
    fonts_dir = ROOT / "fonts"
    blocks: list[str] = []
    for k in keys:
        fname, family, weight, style = FONT_SPECS[k]
        fpath = fonts_dir / fname
        if not fpath.exists():
            continue
        b64 = base64.b64encode(fpath.read_bytes()).decode("ascii")
        blocks.append(
            f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
    return "\n".join(blocks)


def _fetch_graphql(username: str, token: str) -> dict[str, Any]:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        GITHUB_GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Abdullah-dev2-network-profile",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("errors"):
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def build_telemetry_from_graphql(user_data: dict[str, Any], username: str) -> dict[str, Any]:
    cal = user_data["contributionsCollection"]["contributionCalendar"]
    weeks_raw = cal["weeks"]
    weekly_counts: list[dict[str, Any]] = []
    active_days = 0
    peak_day = 0

    for week in weeks_raw[-52:]:
        days = week["contributionDays"]
        if not days:
            continue
        w_sum = 0
        for d in days:
            cnt = int(d["contributionCount"])
            w_sum += cnt
            if cnt > 0:
                active_days += 1
            if cnt > peak_day:
                peak_day = cnt
        first_date = days[0]["date"]
        month = MONTH_ABBR.get(first_date[5:7], "")
        weekly_counts.append({"date": first_date, "month": month, "count": w_sum})

    peak_week = max(weekly_counts, key=lambda w: w["count"], default={"date": "", "month": "", "count": 0})

    # Public, non-fork repos only (strictly excludes any private repo or profile repo)
    lang_bytes: dict[str, int] = defaultdict(int)
    public_projects = 0
    for repo in user_data["repositories"]["nodes"]:
        if repo.get("isPrivate") or repo.get("isFork"):
            continue
        if repo["name"].lower() == username.lower():
            continue
        public_projects += 1
        for edge in repo.get("languages", {}).get("edges", []):
            lang_name = edge["node"]["name"]
            if lang_name.lower() == "lua":
                continue
            lang_bytes[lang_name] += int(edge["size"])

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda kv: -kv[1])[:4]
    languages = [
        {"name": name, "bytes": size, "percent": round((size / total_bytes) * 100.0, 1)}
        for name, size in top_langs
    ]

    return {
        "username": username,
        "synced_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "total_contributions": int(cal["totalContributions"]),
        "active_days": active_days,
        "peak_day": peak_day,
        "peak_week": peak_week,
        "public_projects": public_projects,
        "weekly_counts": weekly_counts,
        "languages": languages,
    }


def load_or_refresh_telemetry(username: str, refresh: bool) -> dict[str, Any]:
    data_path = ROOT / "data" / "telemetry.json"
    if refresh:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise RuntimeError("GITHUB_TOKEN is required with --refresh")
        user_data = _fetch_graphql(username, token)
        telemetry = build_telemetry_from_graphql(user_data, username)
        data_path.parent.mkdir(parents=True, exist_ok=True)
        data_path.write_text(json.dumps(telemetry, indent=2) + "\n", encoding="utf-8")
        return telemetry
    return json.loads(data_path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# SVG 1: Living 5-Layer Stippled Neural Network Hero (960 x 404)
# ---------------------------------------------------------------------------

def _project_network() -> tuple[list[list[dict[str, float]]], list[dict[str, Any]]]:
    """Port of src/lib/scenes.ts buildNetwork() with 3D perspective projection."""
    layer_gap = 0.62
    n_layers = len(PIPELINE_LAYERS)
    rot_y = -0.22
    rot_x = 0.07
    cy_cos, cy_sin = math.cos(rot_y), math.sin(rot_y)
    cx_cos, cx_sin = math.cos(rot_x), math.sin(rot_x)
    cam_z = 4.6

    # Screen mapping inside right visual stage (x=444..916, y=46..322)
    origin_x = 682.0
    origin_y = 182.0
    scale_x = 176.0
    scale_y = 132.0

    layers_out: list[list[dict[str, float]]] = []
    for l_idx, layer in enumerate(PIPELINE_LAYERS):
        lx = (l_idx - (n_layers - 1) / 2.0) * layer_gap
        n = int(layer["nodes"])
        span = 0.36 + n * 0.10
        col: list[dict[str, float]] = []
        for j in range(n):
            t = 0.5 if n == 1 else j / (n - 1)
            my = (0.5 - t) * span * 2.0
            mz = math.sin((j + l_idx * 0.5) * 2.1) * 0.18
            # Rotate Y then X
            rx = lx * cy_cos + mz * cy_sin
            rz1 = -lx * cy_sin + mz * cy_cos
            ry = my * cx_cos - rz1 * cx_sin
            rz = my * cx_sin + rz1 * cx_cos
            zc = max(cam_z - rz, 0.5)
            persp = cam_z / zc
            sx = origin_x + rx * scale_x * persp
            sy = origin_y - ry * scale_y * persp
            col.append({
                "x": round(sx, 2),
                "y": round(sy, 2),
                "z": round(rz, 3),
                "persp": round(persp, 3),
                "layer": l_idx,
                "idx": j,
            })
        layers_out.append(col)

    edges: list[dict[str, Any]] = []
    for l_idx in range(n_layers - 1):
        for a in layers_out[l_idx]:
            for b in layers_out[l_idx + 1]:
                edges.append({"a": a, "b": b, "layer": l_idx})
    return layers_out, edges


def render_network_hero(theme: Theme) -> str:
    W, H = 960, 404
    fonts = load_font_css(("serif", "serif_i", "sans", "mono"))
    layers_pts, edges = _project_network()
    rand = mulberry32(20261206)

    # Radial glow defs for the 5 layers + traveling photon
    defs: list[str] = [
        '<radialGradient id="bg-stage" cx="72%" cy="46%" r="54%">'
        '<stop offset="0%" stop-color="#191613"/>'
        '<stop offset="62%" stop-color="#0f0e0c"/>'
        '<stop offset="100%" stop-color="#0b0b0a"/>'
        '</radialGradient>',
        '<radialGradient id="photon-glow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#fff4e8" stop-opacity="1"/>'
        '<stop offset="40%" stop-color="#ff7a3d" stop-opacity="0.85"/>'
        '<stop offset="100%" stop-color="#ff6a2b" stop-opacity="0"/>'
        '</radialGradient>',
    ]
    for l_idx, layer in enumerate(PIPELINE_LAYERS):
        hx = layer["hex"]
        defs.append(
            f'<radialGradient id="glow-{l_idx}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#fffbf5" stop-opacity="0.95"/>'
            f'<stop offset="28%" stop-color="{hx}" stop-opacity="0.62"/>'
            f'<stop offset="68%" stop-color="{hx}" stop-opacity="0.16"/>'
            f'<stop offset="100%" stop-color="{hx}" stop-opacity="0"/>'
            f'</radialGradient>'
        )

    # Ambient starry latent-space dust across the dark canvas (kept clear of text & label bands)
    dust_els: list[str] = []
    for _ in range(135):
        dx = round(24.0 + rand() * (W - 48.0), 1)
        dy = round(18.0 + rand() * (H - 36.0), 1)
        # Keep dust clear of left editorial block and bottom label/caption band
        if dx < 425 and rand() < 0.72:
            continue
        if dy > 322:
            continue
        dr = round(0.55 + rand() * 0.75, 2)
        op = round(0.08 + rand() * 0.24, 2)
        col = "#ece7df" if rand() > 0.22 else "#8faedc"
        dust_els.append(f'<circle cx="{dx}" cy="{dy}" r="{dr}" fill="{col}" opacity="{op}"/>')

    # Base dotted synaptic edges + synchronized wave-lit vermilion-gold edges grouped by layer transition
    base_edge_groups: list[str] = []
    wave_edge_groups: list[str] = []
    for l_idx in range(len(PIPELINE_LAYERS) - 1):
        base_lines: list[str] = []
        wave_lines: list[str] = []
        for e in edges:
            if e["layer"] != l_idx:
                continue
            ax, ay = e["a"]["x"], e["a"]["y"]
            bx, by = e["b"]["x"], e["b"]["y"]
            base_lines.append(f"M{ax},{ay}L{bx},{by}")
            # Highlight ~60% of paths strongly in the wave pass for textured brilliance
            if ((e["a"]["idx"] + e["b"]["idx"] * 2 + l_idx) % 5) != 0:
                wave_lines.append(f"M{ax},{ay}L{bx},{by}")
        base_d = "".join(base_lines)
        wave_d = "".join(wave_lines)
        base_edge_groups.append(
            f'<path d="{base_d}" fill="none" stroke="#c8c2b8" stroke-width="0.9" '
            f'stroke-dasharray="1.1 4.3" stroke-linecap="round" opacity="0.20"/>'
        )
        wave_edge_groups.append(
            f'<path class="we we-{l_idx}" d="{wave_d}" fill="none" stroke="#ff9558" '
            f'stroke-width="1.25" stroke-dasharray="1.4 3.8" stroke-linecap="round"/>'
        )

    # Stippled point-cloud nodes per layer
    node_groups: list[str] = []
    for l_idx, col_nodes in enumerate(layers_pts):
        hx = PIPELINE_LAYERS[l_idx]["hex"]
        parts: list[str] = []
        for nd in col_nodes:
            nx, ny, persp = nd["x"], nd["y"], nd["persp"]
            glow_r = round(17.5 * persp, 1)
            parts.append(f'<circle cx="{nx}" cy="{ny}" r="{glow_r}" fill="url(#glow-{l_idx})"/>')
            # 18 Gaussian stipple particles forming a crystalline point-cloud sphere
            for p_i in range(18):
                ang = rand() * math.tau
                rad = abs(gaussian(rand)) * 4.4 * persp
                rad = min(rad, 9.8 * persp)
                px = round(nx + math.cos(ang) * rad, 2)
                py = round(ny + math.sin(ang) * rad, 2)
                pr = round((0.65 + rand() * 0.95) * persp, 2)
                pcol = "#fffaf2" if rad < 3.6 else (hx if p_i % 5 != 0 else "#ffb885")
                pop = round(max(0.28, 0.96 - (rad / (11.0 * persp))), 2)
                parts.append(f'<circle cx="{px}" cy="{py}" r="{pr}" fill="{pcol}" opacity="{pop}"/>')
            core_r = round(4.0 * persp, 2)
            parts.append(f'<circle cx="{nx}" cy="{ny}" r="{core_r}" fill="#fffcf7" opacity="0.94"/>')
        node_groups.append(f'<g class="wn wn-{l_idx}">{"".join(parts)}</g>')

    # 10 Multi-hop traveling photons flowing left -> right through the 5 layers
    photon_routes = [
        (0, 0, 1, 0, 0),
        (1, 2, 2, 1, 0),
        (2, 3, 3, 2, 1),
        (3, 5, 4, 3, 1),
        (0, 1, 3, 1, 0),
        (1, 4, 2, 2, 1),
        (2, 1, 4, 3, 1),
        (3, 4, 5, 2, 1),
        (0, 2, 1, 0, 0),
        (2, 5, 3, 1, 0),
    ]
    photon_els: list[str] = []
    for idx, route in enumerate(photon_routes):
        pts = [layers_pts[l_i][n_i] for l_i, n_i in enumerate(route)]
        path_d = f"M{pts[0]['x']},{pts[0]['y']}" + "".join(f"L{p['x']},{p['y']}" for p in pts[1:])
        dur = round(4.6 + (idx % 4) * 0.55, 2)
        begin = round(-0.65 * idx - 0.3, 2)
        photon_els.append(
            f'<g>'
            f'<circle r="4.8" fill="url(#photon-glow)" opacity="0.9">'
            f'<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path_d}"/>'
            f'</circle>'
            f'<circle r="1.45" fill="#fff6eb">'
            f'<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path_d}"/>'
            f'</circle>'
            f'</g>'
        )

    # Staggered monospace layer labels underneath each column
    label_els: list[str] = []
    for l_idx, layer in enumerate(PIPELINE_LAYERS):
        cx = round(sum(p["x"] for p in layers_pts[l_idx]) / len(layers_pts[l_idx]), 1)
        if l_idx == len(PIPELINE_LAYERS) - 1:
            cx = min(cx, 892.0)
        ly = 342 if (l_idx % 2 == 0) else 359
        label_els.append(
            f'<text x="{cx}" y="{ly}" text-anchor="middle" class="lbl lbl-{l_idx}">'
            f'<tspan fill="#6e6962">{layer["code"]}</tspan>'
            f'<tspan dx="5" fill="#c7c0b6">{layer["name"]}</tspan>'
            f'</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Abdullah Hussien — AI Engineer. Five-layer interactive neural pipeline from Data to Production.">
  <defs>
    {"".join(defs)}
    <clipPath id="hero-clip"><rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14"/></clipPath>
  </defs>
  <style>
    {fonts}
    .kicker {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 10px; letter-spacing: 1.7px; fill: #9b948b; }}
    .name-r {{ font-family: 'Instrument Serif', Georgia, serif; font-size: 80px; letter-spacing: -1.6px; fill: #ece7df; }}
    .name-i {{ font-family: 'Instrument Serif', Georgia, serif; font-size: 80px; font-style: italic; letter-spacing: -1.6px; fill: #ece7df; opacity: 0.96; }}
    .lead   {{ font-family: 'Instrument Sans', ui-sans-serif, system-ui, sans-serif; font-size: 14.5px; fill: #d8d2c9; }}
    .lead-a {{ fill: #ff6a2b; font-weight: 500; }}
    .stat-v {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 10.5px; fill: #ece7df; }}
    .stat-l {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 10px; fill: #8d877e; }}
    .stat-d {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 10px; fill: #524e48; }}
    .fig    {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 9.2px; letter-spacing: 0.4px; fill: #736d65; }}
    .lbl    {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 8.8px; letter-spacing: 1.3px; }}

    @keyframes live-ring {{
      0%   {{ r: 3px; opacity: 0.65; }}
      75%  {{ r: 9px; opacity: 0; }}
      100% {{ r: 9px; opacity: 0; }}
    }}
    .live-halo {{ animation: live-ring 2.6s ease-out infinite; }}

    @keyframes wave-edge {{
      0%, 100% {{ opacity: 0.08; }}
      18%      {{ opacity: 0.88; }}
      42%      {{ opacity: 0.14; }}
    }}
    .we   {{ opacity: 0.12; animation: wave-edge 6.4s ease-in-out infinite; }}
    .we-0 {{ animation-delay: -5.2s; }}
    .we-1 {{ animation-delay: -3.9s; }}
    .we-2 {{ animation-delay: -2.6s; }}
    .we-3 {{ animation-delay: -1.3s; }}

    @keyframes wave-node {{
      0%, 100% {{ opacity: 0.84; }}
      18%      {{ opacity: 1.00; }}
      45%      {{ opacity: 0.84; }}
    }}
    .wn   {{ animation: wave-node 6.4s ease-in-out infinite; }}
    .wn-0 {{ animation-delay: -5.6s; }}
    .wn-1 {{ animation-delay: -4.4s; }}
    .wn-2 {{ animation-delay: -3.1s; }}
    .wn-3 {{ animation-delay: -1.8s; }}
    .wn-4 {{ animation-delay: -0.6s; }}

    @keyframes wave-lbl {{
      0%, 100% {{ opacity: 0.62; }}
      18%      {{ opacity: 1.00; }}
      45%      {{ opacity: 0.62; }}
    }}
    .lbl   {{ animation: wave-lbl 6.4s ease-in-out infinite; }}
    .lbl-0 {{ animation-delay: -5.6s; }}
    .lbl-1 {{ animation-delay: -4.4s; }}
    .lbl-2 {{ animation-delay: -3.1s; }}
    .lbl-3 {{ animation-delay: -1.8s; }}
    .lbl-4 {{ animation-delay: -0.6s; }}

    @media (prefers-reduced-motion: reduce) {{
      .live-halo, .we, .wn, .lbl {{ animation: none !important; }}
      .we-2 {{ opacity: 0.58; }}
      .wn, .lbl {{ opacity: 0.95; }}
    }}
  </style>

  <g clip-path="url(#hero-clip)">
    <rect width="{W}" height="{H}" fill="url(#bg-stage)"/>
    <g>{"".join(dust_els)}</g>

    <!-- Living 5-layer point-cloud neural network (right) -->
    <g>{"".join(base_edge_groups)}</g>
    <g>{"".join(wave_edge_groups)}</g>
    <g>{"".join(photon_els)}</g>
    <g>{"".join(node_groups)}</g>
    <g>{"".join(label_els)}</g>

    <!-- Left editorial column -->
    <circle cx="53" cy="50" r="3" fill="#7fd69a" class="live-halo"/>
    <circle cx="53" cy="50" r="3" fill="#7fd69a"/>
    <text x="66" y="53.5" class="kicker">AI ENGINEER · ADWAT · CAIRO</text>

    <text x="48" y="148" class="name-r">Abdullah</text>
    <text x="48" y="220" class="name-i">Hussien</text>

    <text x="50" y="264" class="lead"><tspan class="lead-a">AI engineer.</tspan> I ship LLM pipelines, semantic</text>
    <text x="50" y="286" class="lead">search, recommenders &amp; vision — measured &amp; tested.</text>

    <line x1="50" y1="316" x2="394" y2="316" stroke="rgba(236,231,223,0.11)" stroke-width="1"/>

    <text x="50" y="344">
      <tspan class="stat-v">50×</tspan><tspan class="stat-l"> p50 serving</tspan>
      <tspan class="stat-d">  ·  </tspan>
      <tspan class="stat-v">4.1×</tspan><tspan class="stat-l"> LLM cost</tspan>
      <tspan class="stat-d">  ·  </tspan>
      <tspan class="stat-v">~2,000</tspan><tspan class="stat-l"> tests</tspan>
    </text>

    <line x1="50" y1="364" x2="50" y2="379" stroke="#ff6a2b" stroke-width="1.3"/>
    <text x="60" y="375" class="fig" fill="#9b948b">abdullahhussien.me</text>
    <path d="M174,374.5 L179.5,369 M175.5,369 L179.5,369 L179.5,373" fill="none" stroke="#ff6a2b" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="190" y="375" class="fig" fill="#6f6a63">·  step inside the network</text>

    <text x="916" y="384" text-anchor="end" class="fig">fig. 01 — data in, measured answers out</text>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{theme.hero_border}" stroke-width="1"/>
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 2: Borderless 4-Stage Pipeline Chapters Strip (960 x 256, transparent)
# ---------------------------------------------------------------------------

def _tilapia_half_height(u: float) -> float:
    """Parametric fusiform Nile tilapia profile for u in [0, 1]."""
    if u < 0.0 or u > 1.0:
        return 0.0
    if u <= 0.78:
        # Smooth oval body narrowing toward caudal peduncle
        s = u / 0.78
        return 24.0 * math.sin(math.pi * (s ** 0.74)) + 4.8 * (s ** 2.2)
    # Forked caudal fin for u in (0.78, 1.0]
    t = (u - 0.78) / 0.22
    return 6.2 + 16.5 * (t ** 1.15)


def _render_seazera_micro(theme: Theme, ox: float, oy: float) -> str:
    """Stippled point-cloud Nile tilapia + YOLO box + U-Net lesion mask."""
    rand = mulberry32(9360858)
    parts: list[str] = []

    # Bounding box coordinates inside column 2 micro-stage
    bx, by, bw, bh = ox + 10.0, oy + 16.0, 184.0, 74.0
    # Dashed YOLO detection box
    parts.append(
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="none" '
        f'stroke="{theme.live}" stroke-width="1.0" stroke-dasharray="2.4 2.8" opacity="0.88"/>'
    )
    # Crisp corner ticks
    tk = 5.0
    for cx, cy, dx, dy in (
        (bx, by, tk, tk), (bx + bw, by, -tk, tk),
        (bx, by + bh, tk, -tk), (bx + bw, by + bh, -tk, -tk),
    ):
        parts.append(
            f'<path d="M{cx + dx},{cy}L{cx},{cy}L{cx},{cy + dy}" '
            f'fill="none" stroke="{theme.live}" stroke-width="1.4"/>'
        )
    # YOLO detection tag
    tag_bg = theme.live
    tag_fg = "#0b0b0a" if theme.mode == "dark" else "#ffffff"
    parts.append(f'<rect x="{bx}" y="{by - 12.5}" width="78" height="12" rx="1.5" fill="{tag_bg}"/>')
    parts.append(
        f'<text x="{bx + 4}" y="{by - 3.8}" class="micro-tag" fill="{tag_fg}">TILAPIA 0.94</text>'
    )

    # Fish stippled point-cloud body
    fx0, fx1, fcy = bx + 12.0, bx + 166.0, by + bh * 0.50
    flen = fx1 - fx0

    # Rim points along dorsal + ventral silhouette
    rim_pts: list[tuple[float, float]] = []
    for k in range(62):
        u = k / 61.0
        hh = _tilapia_half_height(u)
        px = fx0 + u * flen
        # Tail fork notch at u > 0.90
        if u > 0.90:
            notch = (u - 0.90) / 0.10 * 9.5
            rim_pts.append((px, fcy - hh))
            rim_pts.append((px, fcy + hh))
            if k % 3 == 0:
                rim_pts.append((px - 2.0, fcy - notch))
                rim_pts.append((px - 2.0, fcy + notch))
        else:
            rim_pts.append((px, fcy - hh))
            rim_pts.append((px, fcy + hh))

    for px, py in rim_pts:
        jx = round(px + (rand() - 0.5) * 1.3, 1)
        jy = round(py + (rand() - 0.5) * 1.3, 1)
        r = round(0.7 + rand() * 0.5, 2)
        parts.append(f'<circle cx="{jx}" cy="{jy}" r="{r}" fill="{theme.fish_rim}" opacity="0.88"/>')

    # Interior body stipple (~145 points)
    placed = 0
    attempts = 0
    while placed < 145 and attempts < 900:
        attempts += 1
        u = rand()
        hh = _tilapia_half_height(u)
        if hh <= 1.0:
            continue
        dy = (rand() * 2.0 - 1.0) * hh
        # Fork cutout at trailing edge of tail
        if u > 0.88 and abs(dy) < ((u - 0.88) / 0.12) * 9.5:
            continue
        px = round(fx0 + u * flen, 1)
        py = round(fcy + dy, 1)
        r = round(0.55 + rand() * 0.55, 2)
        op = round(0.28 + 0.45 * (abs(dy) / max(hh, 1.0)), 2)
        parts.append(f'<circle cx="{px}" cy="{py}" r="{r}" fill="{theme.fish_body}" opacity="{op}"/>')
        placed += 1

    # Eye ring
    parts.append(
        f'<circle cx="{round(fx0 + 18, 1)}" cy="{round(fcy - 4.5, 1)}" r="3.4" '
        f'fill="none" stroke="{theme.fish_rim}" stroke-width="1.0" opacity="0.9"/>'
    )

    # 3 U-Net glowing amber-vermilion lesion clusters
    lesions = [
        (fx0 + 44.0, fcy + 5.0, 6.2),
        (fx0 + 78.0, fcy + 1.5, 10.5),
        (fx0 + 106.0, fcy - 4.0, 5.0),
    ]
    lesion_els: list[str] = []
    for lx, ly, lrad in lesions:
        count = int(lrad * 4.2)
        for _ in range(count):
            ang = rand() * math.tau
            rr = math.sqrt(rand()) * lrad
            px = round(lx + math.cos(ang) * rr, 1)
            py = round(ly + math.sin(ang) * rr, 1)
            pr = round(0.75 + rand() * 0.65, 2)
            col = theme.accent if rand() > 0.35 else theme.c_eval
            lesion_els.append(f'<circle cx="{px}" cy="{py}" r="{pr}" fill="{col}" opacity="0.92"/>')
    parts.append(f'<g class="lesion-pulse">{"".join(lesion_els)}</g>')

    # Subtle animated inference scan hairline sweeping across bounding box
    parts.append(
        f'<line x1="{bx + 2}" y1="{by + 1}" x2="{bx + 2}" y2="{by + bh - 1}" '
        f'stroke="{theme.live}" stroke-width="1.1" opacity="0.45">'
        f'<animate attributeName="x1" values="{bx + 2};{bx + bw - 2};{bx + 2}" dur="5.6s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="{bx + 2};{bx + bw - 2};{bx + 2}" dur="5.6s" repeatCount="indefinite"/>'
        f'</line>'
    )
    parts.append(
        f'<text x="{bx + bw / 2}" y="{by + bh + 12}" text-anchor="middle" class="micro-sub" fill="{theme.accent}">'
        f'U-NET LESION MASK</text>'
    )
    return "".join(parts)


def _render_embeddings_micro(theme: Theme, ox: float, oy: float) -> str:
    """Miniature AR + EN vector-space cluster plot."""
    rand = mulberry32(37001)
    parts: list[str] = []
    # Faint vector-space crosshair
    cx, cy = ox + 102.0, oy + 52.0
    parts.append(f'<line x1="{ox + 8}" y1="{cy}" x2="{ox + 196}" y2="{cy}" stroke="{theme.hairline}" stroke-width="0.9"/>')
    parts.append(f'<line x1="{cx}" y1="{oy + 8}" x2="{cx}" y2="{oy + 96}" stroke="{theme.hairline}" stroke-width="0.9"/>')
    # Outer semantic circle
    parts.append(
        f'<circle cx="{cx}" cy="{cy}" r="39" fill="none" stroke="{theme.hairline_soft}" '
        f'stroke-width="1" stroke-dasharray="2 3"/>'
    )

    clusters = [
        (ox + 56.0, oy + 31.0, theme.c_embed, "serum", "سيروم"),
        (ox + 148.0, oy + 31.0, theme.c_data, "price", "سعر"),
        (ox + 102.0, oy + 78.0, theme.c_eval, "photo", "صورة"),
    ]
    for clx, cly, col, en, ar in clusters:
        # Cluster ring
        parts.append(
            f'<circle cx="{clx}" cy="{cly}" r="15" fill="none" stroke="{col}" stroke-width="0.8" opacity="0.30"/>'
        )
        # Stipple neighborhood points
        for _ in range(11):
            ang = rand() * math.tau
            rad = 2.0 + rand() * 11.5
            px = round(clx + math.cos(ang) * rad, 1)
            py = round(cly + math.sin(ang) * rad, 1)
            parts.append(f'<circle cx="{px}" cy="{py}" r="{round(0.75 + rand() * 0.50, 2)}" fill="{col}" opacity="0.60"/>')
        # Bilingual pair anchor dots + semantic tether line
        ax, ay = round(clx - 6.0, 1), round(cly - 1.5, 1)
        bx, by = round(clx + 6.0, 1), round(cly + 1.5, 1)
        parts.append(
            f'<line x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="{col}" stroke-width="1.0" '
            f'stroke-dasharray="2 2" opacity="0.85"/>'
        )
        parts.append(f'<circle cx="{ax}" cy="{ay}" r="2.1" fill="{col}"/>')
        parts.append(f'<circle cx="{bx}" cy="{by}" r="2.1" fill="{theme.ink}"/>')
        # Labels placed cleanly outside rings with zero collision
        parts.append(f'<text x="{clx - 16}" y="{cly - 12}" text-anchor="end" class="micro-mono" fill="{theme.ink_2}">{en}</text>')
        parts.append(f'<text x="{clx + 17}" y="{cly + 16}" text-anchor="start" class="micro-ar" fill="{col}">{ar}</text>')

    return "".join(parts)


def _render_eval_micro(theme: Theme, ox: float, oy: float) -> str:
    """Drawn-to-scale cost & test-coverage benchmark bars."""
    parts: list[str] = []
    x0 = ox + 10.0
    bw = 182.0

    # Group 1: LLM Cost (Council 100% vs Chairman 24.4% -> 4.1x lower)
    parts.append(f'<text x="{x0}" y="{oy + 18}" class="micro-sub" fill="{theme.ink_3}">LLM COST</text>')
    # Council baseline bar (full width muted)
    parts.append(f'<rect x="{x0}" y="{oy + 24}" width="{bw}" height="9" rx="1.5" fill="{theme.bar_muted}" opacity="0.42"/>')
    parts.append(f'<text x="{x0 + bw}" y="{oy + 18}" text-anchor="end" class="micro-mono" fill="{theme.ink_3}">council 1.0×</text>')
    # Chairman optimized bar (45px = 24.7% width, vermilion!)
    parts.append(f'<rect x="{x0}" y="{oy + 37}" width="45" height="9" rx="1.5" fill="{theme.accent}"/>')
    parts.append(f'<text x="{x0 + 52}" y="{oy + 44.5}" class="micro-mono" fill="{theme.accent}">chairman 0.24×</text>')

    # Subtle divider
    parts.append(f'<line x1="{x0}" y1="{oy + 55}" x2="{x0 + bw}" y2="{oy + 55}" stroke="{theme.hairline_soft}" stroke-width="1"/>')

    # Group 2: Automated Test Suite (479 -> ~2,000 at 95% cov)
    parts.append(f'<text x="{x0}" y="{oy + 69}" class="micro-sub" fill="{theme.ink_3}">AUTOMATED TESTS</text>')
    parts.append(f'<rect x="{x0}" y="{oy + 75}" width="44" height="9" rx="1.5" fill="{theme.bar_muted}" opacity="0.55"/>')
    parts.append(f'<text x="{x0 + 50}" y="{oy + 82.5}" class="micro-mono" fill="{theme.ink_3}">479 before</text>')
    parts.append(f'<rect x="{x0}" y="{oy + 87}" width="{bw}" height="9" rx="1.5" fill="{theme.c_eval}"/>')
    parts.append(f'<text x="{x0 + bw}" y="{oy + 106}" text-anchor="end" class="micro-mono" fill="{theme.ink_2}">~2,000 · 95% coverage</text>')

    return "".join(parts)


def _render_production_micro(theme: Theme, ox: float, oy: float) -> str:
    """Service ring with animated inbound/outbound request packets (Stage 5 buildFlow)."""
    parts: list[str] = []
    cx, cy = ox + 102.0, oy + 53.0

    # Inbound & outbound curved request lanes
    lanes = [
        (f"M{ox + 10},{cy - 22}Q{cx - 48},{cy - 18} {cx - 24},{cy - 6}",
         f"M{cx + 24},{cy - 6}Q{cx + 48},{cy - 18} {ox + 194},{cy - 22}"),
        (f"M{ox + 10},{cy}L{cx - 24},{cy}",
         f"M{cx + 24},{cy}L{ox + 194},{cy}"),
        (f"M{ox + 10},{cy + 22}Q{cx - 48},{cy + 18} {cx - 24},{cy + 6}",
         f"M{cx + 24},{cy + 6}Q{cx + 48},{cy + 18} {ox + 194},{cy + 22}"),
    ]
    for idx, (in_d, out_d) in enumerate(lanes):
        parts.append(f'<path d="{in_d}" fill="none" stroke="{theme.hairline}" stroke-width="1.0" stroke-dasharray="2 3"/>')
        parts.append(f'<path d="{out_d}" fill="none" stroke="{theme.hairline}" stroke-width="1.0" stroke-dasharray="2 3"/>')
        # 2 inbound packets + 2 outbound packets per lane (live at t=0 via negative begin)
        for rep in range(2):
            b_in = round(-0.55 * idx - 1.15 * rep - 0.2, 2)
            b_out = round(-0.45 * idx - 0.95 * rep - 0.1, 2)
            parts.append(
                f'<circle r="2.0" fill="{theme.c_data}" opacity="0.92">'
                f'<animateMotion dur="2.3s" begin="{b_in}s" repeatCount="indefinite" path="{in_d}"/>'
                f'</circle>'
            )
            parts.append(
                f'<circle r="2.2" fill="{theme.accent}" opacity="0.96">'
                f'<animateMotion dur="1.8s" begin="{b_out}s" repeatCount="indefinite" path="{out_d}"/>'
                f'</circle>'
            )

    # Central double-ring inference service node
    parts.append(
        f'<circle cx="{cx}" cy="{cy}" r="25" fill="none" stroke="{theme.accent}" '
        f'stroke-width="1.1" stroke-dasharray="2.5 2.5" opacity="0.55"/>'
    )
    parts.append(
        f'<circle cx="{cx}" cy="{cy}" r="19" fill="none" stroke="{theme.accent}" stroke-width="1.4"/>'
    )
    parts.append(f'<text x="{cx}" y="{cy + 3.2}" text-anchor="middle" class="micro-core" fill="{theme.ink}">4.6ms</text>')
    parts.append(f'<text x="{ox + 10}" y="{cy - 32}" class="micro-sub" fill="{theme.ink_3}">REQ IN</text>')
    parts.append(f'<text x="{ox + 194}" y="{cy - 32}" text-anchor="end" class="micro-sub" fill="{theme.accent}">214 REQ/S</text>')
    parts.append(f'<text x="{cx}" y="{cy + 40}" text-anchor="middle" class="micro-mono" fill="{theme.ink_3}">FASTAPI · GRPC · DOCKER</text>')
    return "".join(parts)


def render_pipeline_chapters(theme: Theme) -> str:
    W, H = 960, 258
    fonts = load_font_css(("serif", "sans", "mono"))

    cols = [
        {
            "dot": theme.c_embed,
            "kicker": "02 · EMBEDDINGS",
            "value": "37×",
            "title": "Faster warm retrains",
            "detail": "AR + EN Gemini vectors",
            "scene": _render_embeddings_micro(theme, 18.0, 42.0),
        },
        {
            "dot": theme.c_model,
            "kicker": "03 · MODELS · SEAZERA",
            "value": "93.6%",
            "title": "mAP@0.5, 0.858 Dice",
            "detail": "YOLO · ResNet50 · U-Net",
            "scene": _render_seazera_micro(theme, 258.0, 42.0),
        },
        {
            "dot": theme.c_eval,
            "kicker": "04 · EVALUATION",
            "value": "4.1×",
            "title": "Lower LLM cost",
            "detail": "~2,000 tests · 95% cov",
            "scene": _render_eval_micro(theme, 498.0, 42.0),
        },
        {
            "dot": theme.c_prod,
            "kicker": "05 · PRODUCTION",
            "value": "50×",
            "title": "Faster p50 serving",
            "detail": "230 → 4.6 ms · 214 req/s",
            "scene": _render_production_micro(theme, 738.0, 42.0),
        },
    ]

    col_els: list[str] = []
    for i, c in enumerate(cols):
        x0 = i * 240.0
        tx = x0 + 18.0
        if i > 0:
            col_els.append(f'<line x1="{x0}" y1="18" x2="{x0}" y2="{H - 18}" stroke="{theme.hairline}" stroke-width="1"/>')
        col_els.append(f'<circle cx="{tx + 3.5}" cy="24.5" r="3" fill="{c["dot"]}"/>')
        col_els.append(f'<text x="{tx + 13}" y="28" class="kicker">{esc(c["kicker"])}</text>')
        col_els.append(c["scene"])
        col_els.append(f'<text x="{tx}" y="200" class="metric">{esc(c["value"])}</text>')
        col_els.append(f'<text x="{tx}" y="221" class="m-title">{esc(c["title"])}</text>')
        col_els.append(f'<text x="{tx}" y="238" class="m-detail">{esc(c["detail"])}</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Pipeline chapters: Embeddings 37x faster retrains, SeaZera 93.6% mAP and 0.858 Dice, Evaluation 4.1x lower LLM cost and 2000 tests, Production 50x faster p50 serving at 214 req/s.">
  <style>
    {fonts}
    .kicker     {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 9.2px; letter-spacing: 1.3px; fill: {theme.ink_3}; }}
    .metric     {{ font-family: 'Instrument Serif', Georgia, serif; font-size: 42px; letter-spacing: -0.8px; fill: {theme.accent}; }}
    .m-title    {{ font-family: 'Instrument Sans', ui-sans-serif, system-ui, sans-serif; font-size: 13px; font-weight: 500; fill: {theme.ink}; }}
    .m-detail   {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 9.5px; fill: {theme.ink_3}; }}
    .micro-tag  {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 8.2px; font-weight: 500; letter-spacing: 0.7px; }}
    .micro-sub  {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 7.8px; letter-spacing: 1.1px; }}
    .micro-mono {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 8.6px; }}
    .micro-core {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 9.2px; font-weight: 500; }}
    .micro-ar   {{ font-family: 'Instrument Sans', 'Segoe UI', Tahoma, sans-serif; font-size: 10px; font-weight: 500; }}

    @keyframes lesion-breathe {{
      0%, 100% {{ opacity: 0.78; }}
      50%      {{ opacity: 1.00; }}
    }}
    .lesion-pulse {{ animation: lesion-breathe 3.2s ease-in-out infinite; }}

    @media (prefers-reduced-motion: reduce) {{
      .lesion-pulse {{ animation: none !important; opacity: 0.95; }}
    }}
  </style>

  <line x1="0" y1="0.5" x2="{W}" y2="0.5" stroke="{theme.hairline}" stroke-width="1"/>
  {"".join(col_els)}
  <line x1="0" y1="{H - 0.5}" x2="{W}" y2="{H - 0.5}" stroke="{theme.hairline}" stroke-width="1"/>
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 3: Borderless Public Commit Pulse Footer (960 x 84, transparent)
# ---------------------------------------------------------------------------

def render_signal_footer(theme: Theme, telemetry: dict[str, Any]) -> str:
    W, H = 960, 84
    fonts = load_font_css(("mono",))

    weeks = telemetry.get("weekly_counts", [])[-52:]
    max_w = max((int(w.get("count", 0)) for w in weeks), default=1) or 1
    total = int(telemetry.get("total_contributions", 0))
    active = int(telemetry.get("active_days", 0))
    synced = telemetry.get("synced_date", "")

    langs = [
        l for l in telemetry.get("languages", [])
        if str(l.get("name", "")).lower() != "lua"
    ][:3]
    lang_str = " · ".join(f"{l['name']} {int(round(float(l['percent'])))}%" for l in langs)

    # 52-week vertical stipple pulse spectrogram on right (x=478..956)
    bars: list[str] = []
    bx0 = 482.0
    step = 9.25
    base_y = 59.0
    max_dots = 7
    for idx, wk in enumerate(weeks):
        cnt = int(wk.get("count", 0))
        x = round(bx0 + idx * step, 1)
        if cnt == 0:
            bars.append(f'<circle cx="{x}" cy="{base_y}" r="1.35" fill="{theme.pulse_idle}"/>')
            continue
        ratio = cnt / max_w
        n_dots = max(1, int(round(ratio * max_dots)))
        is_peak = ratio >= 0.62
        for d in range(n_dots):
            cy = round(base_y - d * 5.2, 1)
            col = theme.pulse_peak if (is_peak and d >= n_dots - 2) else (theme.ink if d == n_dots - 1 else theme.pulse_mid)
            op = 0.95 if (is_peak and d >= n_dots - 2) else round(0.48 + 0.45 * (d / max(n_dots, 1)), 2)
            bars.append(f'<circle cx="{x}" cy="{cy}" r="1.65" fill="{col}" opacity="{op}"/>')

    first_m = weeks[0]["month"] if weeks else ""
    last_m = weeks[-1]["month"] if weeks else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Public GitHub activity pulse: {total} contributions across {active} active days.">
  <style>
    {fonts}
    .kicker {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 9.2px; letter-spacing: 1.4px; fill: {theme.ink_3}; }}
    .val    {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 11px; fill: {theme.ink}; }}
    .muted  {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 9.5px; fill: {theme.ink_3}; }}
  </style>

  <line x1="0" y1="0.5" x2="{W}" y2="0.5" stroke="{theme.hairline}" stroke-width="1"/>

  <text x="2" y="28" class="kicker">FIG. 02 — PUBLIC GITHUB PULSE</text>
  <text x="2" y="49" class="val">{total:,} contributions · {active} active days</text>
  <text x="2" y="67" class="muted">{esc(lang_str)}  ·  synced {esc(synced)}</text>

  <g>{"".join(bars)}</g>
  <text x="{bx0 - 2}" y="75" class="muted">{esc(first_m)}</text>
  <text x="{round(bx0 + max(len(weeks) - 1, 0) * step + 2, 1)}" y="75" text-anchor="end" class="muted">{esc(last_m)} · 52w</text>
</svg>
'''


def render_all(telemetry: dict[str, Any], out_dir: Path | None = None) -> dict[str, str]:
    target_dir = out_dir or (ROOT / "assets")
    target_dir.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, str] = {}
    for mode, theme in THEMES.items():
        outputs[f"network-hero-{mode}.svg"] = render_network_hero(theme)
        outputs[f"pipeline-chapters-{mode}.svg"] = render_pipeline_chapters(theme)
        outputs[f"signal-footer-{mode}.svg"] = render_signal_footer(theme, telemetry)

    for fname, content in outputs.items():
        (target_dir / fname).write_text(content, encoding="utf-8")
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Inside-the-Network GitHub profile SVGs.")
    parser.add_argument("--username", default=DEFAULT_USERNAME)
    parser.add_argument("--refresh", action="store_true", help="Fetch live telemetry via GitHub GraphQL API.")
    args = parser.parse_args()

    telemetry = load_or_refresh_telemetry(args.username, refresh=args.refresh)
    outputs = render_all(telemetry)
    for fname, content in sorted(outputs.items()):
        print(f"wrote assets/{fname} ({len(content.encode('utf-8')):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

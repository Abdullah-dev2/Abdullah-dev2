"""Pure-Python 3D isometric commit terrain renderer (stdlib only).

Projects a GitHub user's 53x7 contribution calendar into a 3D orthographic scene:
- Full 3x3 camera rotation matrix (yaw + pitch)
- Painter's algorithm back-to-front depth sorting
- Lambertian directional lighting across top, front, and side prism faces
- Transparent-canvas dual-theme SVGs tailored to GitHub Light & Dark modes
"""

from __future__ import annotations

import argparse
import json
import math
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as _xml_escape

DEFAULT_USERNAME = "Abdullah-dev2"
GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"

MONTH_ABBR = {
    "01": "Jan",
    "02": "Feb",
    "03": "Mar",
    "04": "Apr",
    "05": "May",
    "06": "Jun",
    "07": "Jul",
    "08": "Aug",
    "09": "Sep",
    "10": "Oct",
    "11": "Nov",
    "12": "Dec",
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
            weekday
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
""".strip()

LEVEL_INDEX = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


# ---------------------------------------------------------------------------
# 3D Linear Algebra Primitives
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Vec3:
    x: float
    y: float
    z: float

    def dot(self, other: Vec3) -> float:
        return self.x * other.x + self.y * other.y + self.z * other.z

    def norm(self) -> float:
        return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)

    def normalized(self) -> Vec3:
        n = self.norm()
        return Vec3(self.x / n, self.y / n, self.z / n) if n > 0 else Vec3(0.0, 0.0, 1.0)


@dataclass(frozen=True)
class Camera:
    """Orthographic 3D camera using intrinsic Z (yaw) then X (pitch) rotation."""

    yaw_deg: float = -23.0
    pitch_deg: float = 56.0
    scale: float = 15.6

    def _angles(self) -> tuple[float, float, float, float]:
        yaw = math.radians(self.yaw_deg)
        pitch = math.radians(self.pitch_deg)
        return math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)

    def to_camera(self, p: Vec3) -> Vec3:
        """Transform world point ``(x, y, z)`` into camera space ``(u, v_screen, depth)``.

        World axes:
          +X = weeks (0 -> 52, left to right)
          +Y = weekday (0=Sun back -> 6=Sat front)
          +Z = contribution height (up)
        Camera space:
          u = screen right, v_screen = screen down, depth = larger means closer to viewer.
        """
        cy, sy, cp, sp = self._angles()
        # Rotate around world Z by yaw
        xr = p.x * cy - p.y * sy
        yr = p.x * sy + p.y * cy
        zr = p.z
        # Tilt around camera X by pitch (looking down from +Y/+Z toward origin)
        # At pitch=60 deg: screen_y = yr * cos(pitch) - zr * sin(pitch)
        u = xr
        v = yr * cp - zr * sp
        depth = yr * sp + zr * cp
        return Vec3(u, v, depth)

    def project(self, p: Vec3, ox: float = 0.0, oy: float = 0.0) -> tuple[float, float, float]:
        c = self.to_camera(p)
        return (ox + c.x * self.scale, oy + c.y * self.scale, c.z)


# ---------------------------------------------------------------------------
# Color & Lambertian Shading
# ---------------------------------------------------------------------------
def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    h = hx.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(r: float, g: float, b: float) -> str:
    ri = max(0, min(255, int(round(r))))
    gi = max(0, min(255, int(round(g))))
    bi = max(0, min(255, int(round(b))))
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def shade_rgb(base_hex: str, intensity: float, tint_hex: str | None = None, tint_mix: float = 0.0) -> str:
    """Apply Lambertian intensity factor and optional ambient tint to a hex swatch."""
    r, g, b = hex_to_rgb(base_hex)
    r *= intensity
    g *= intensity
    b *= intensity
    if tint_hex and tint_mix > 0.0:
        tr, tg, tb = hex_to_rgb(tint_hex)
        r = r * (1.0 - tint_mix) + tr * tint_mix
        g = g * (1.0 - tint_mix) + tg * tint_mix
        b = b * (1.0 - tint_mix) + tb * tint_mix
    return rgb_to_hex(r, g, b)


@dataclass(frozen=True)
class TerrainPalette:
    mode: str
    levels: tuple[str, str, str, str, str]  # NONE, Q1, Q2, Q3, Q4
    plinth_top: str
    plinth_front: str
    plinth_side: str
    plinth_stroke: str
    ambient_tint: str
    edge_stroke: str
    edge_opacity: float
    shadow_color: str
    shadow_opacity: float
    text_primary: str
    text_muted: str
    callout_accent: str
    callout_bg: str
    callout_border: str


PALETTES: dict[str, TerrainPalette] = {
    "dark": TerrainPalette(
        mode="dark",
        levels=("#1c232d", "#0e4429", "#006d32", "#26a641", "#39d353"),
        plinth_top="#151b23",
        plinth_front="#0f141b",
        plinth_side="#121821",
        plinth_stroke="#2a3442",
        ambient_tint="#0d1117",
        edge_stroke="#0d1117",
        edge_opacity=0.45,
        shadow_color="#010409",
        shadow_opacity=0.55,
        text_primary="#e6edf3",
        text_muted="#7d8590",
        callout_accent="#3fb950",
        callout_bg="#161b22",
        callout_border="#30363d",
    ),
    "light": TerrainPalette(
        mode="light",
        levels=("#e8ecf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"),
        plinth_top="#f3f5f7",
        plinth_front="#dce1e7",
        plinth_side="#e4e8ed",
        plinth_stroke="#cfd6de",
        ambient_tint="#eef2f6",
        edge_stroke="#ffffff",
        edge_opacity=0.55,
        shadow_color="#1f2328",
        shadow_opacity=0.11,
        text_primary="#1f2328",
        text_muted="#656d76",
        callout_accent="#1a7f37",
        callout_bg="#ffffff",
        callout_border="#d0d7de",
    ),
}


def esc(text: str) -> str:
    return _xml_escape(str(text), {'"': "&quot;", "'": "&apos;"})


# ---------------------------------------------------------------------------
# GitHub GraphQL Fetching & Normalization
# ---------------------------------------------------------------------------
def parse_calendar(
    payload: dict[str, Any],
    username: str = DEFAULT_USERNAME,
    synced_date: str | None = None,
) -> dict[str, Any]:
    """Normalize GitHub GraphQL contributionCalendar into compact grid JSON."""
    user = payload.get("data", {}).get("user")
    if not user:
        raise ValueError(f"GraphQL payload missing user data for {username!r}")

    cal = user["contributionsCollection"]["contributionCalendar"]
    total = int(cal.get("totalContributions", 0))
    weeks_out: list[list[dict[str, Any]]] = []
    active_days = 0
    max_day = {"date": "", "count": 0, "week": 0, "weekday": 0}

    for w_idx, week in enumerate(cal.get("weeks", [])):
        days_out: list[dict[str, Any]] = []
        for day in week.get("contributionDays", []):
            cnt = int(day.get("contributionCount", 0))
            wd = int(day.get("weekday", len(days_out)))
            date_s = str(day.get("date", ""))
            lvl = LEVEL_INDEX.get(str(day.get("contributionLevel", "NONE")), 0)
            if cnt > 0:
                active_days += 1
                if lvl == 0:
                    lvl = 1
            if cnt > max_day["count"] or (cnt == max_day["count"] and date_s > max_day["date"]):
                max_day = {"date": date_s, "count": cnt, "week": w_idx, "weekday": wd}
            days_out.append({"date": date_s, "weekday": wd, "count": cnt, "level": lvl})
        if days_out:
            weeks_out.append(days_out)

    return {
        "username": username,
        "synced_date": synced_date or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "total_contributions": total,
        "active_days": active_days,
        "peak_day": max_day,
        "weeks": weeks_out,
    }


def fetch_calendar(token: str, username: str = DEFAULT_USERNAME, timeout: int = 20) -> dict[str, Any]:
    if not token:
        raise ValueError("GITHUB_TOKEN is required to fetch live contribution calendar")
    body = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        GITHUB_GRAPHQL_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{username}-isometric-terrain/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:400]
        raise RuntimeError(f"GitHub GraphQL HTTP {exc.code}: {detail}") from exc

    if payload.get("errors"):
        raise RuntimeError(f"GitHub GraphQL errors: {payload['errors']}")
    return parse_calendar(payload, username=username)


# ---------------------------------------------------------------------------
# 3D Isometric Prism Renderer
# ---------------------------------------------------------------------------
def _fmt_pts(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def _prism_faces(
    cam: Camera,
    ox: float,
    oy: float,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]], list[tuple[float, float]]]:
    """Return projected 2D polygons for (top, front_+Y, side_visible) of an axis-aligned box.

    For negative yaw (camera looking from front-left-above, +Y and -X):
      Visible vertical faces are Front (+Y) and Left (-X).
    For positive yaw:
      Visible vertical faces are Front (+Y) and Right (+X).
    """
    p = lambda x, y, z: cam.project(Vec3(x, y, z), ox, oy)[:2]

    top = [p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)]
    front = [p(x0, y1, z0), p(x1, y1, z0), p(x1, y1, z1), p(x0, y1, z1)]
    if cam.yaw_deg < 0:
        # Left face (-X) faces viewer when yaw < 0
        side = [p(x0, y0, z0), p(x0, y1, z0), p(x0, y1, z1), p(x0, y0, z1)]
    else:
        # Right face (+X) faces viewer when yaw >= 0
        side = [p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1), p(x1, y0, z1)]
    return top, front, side


def _format_peak_date(iso_date: str) -> str:
    parts = iso_date.split("-")
    if len(parts) == 3:
        mon = MONTH_ABBR.get(parts[1], parts[1])
        return f"{mon} {int(parts[2])}"
    return iso_date


def render_terrain_svg(calendar_data: dict[str, Any], palette: TerrainPalette) -> str:
    """Render a transparent-canvas 3D orthographic isometric commit landscape SVG."""
    w, h = 880, 376
    weeks: list[list[dict[str, Any]]] = calendar_data.get("weeks") or []
    num_weeks = max(len(weeks), 1)
    total_contribs = int(calendar_data.get("total_contributions", 0))
    active_days = int(calendar_data.get("active_days", 0))
    synced = str(calendar_data.get("synced_date", ""))
    peak_day = calendar_data.get("peak_day") or {"date": "", "count": 0, "week": 0, "weekday": 0}
    max_count = max(int(peak_day.get("count", 1)), 1)

    # Architectural diorama camera: gentle sweep across 880px width with crisp 3D extrusion
    cam = Camera(yaw_deg=-13.5, pitch_deg=57.0, scale=14.6)

    # Directional light from upper-left-front so top is brightest, side medium, front crisp shaded
    light = Vec3(-0.52, 0.34, 0.78).normalized()
    n_top = Vec3(0.0, 0.0, 1.0)
    n_front = Vec3(0.0, 1.0, 0.0)
    n_side = Vec3(-1.0, 0.0, 0.0) if cam.yaw_deg < 0 else Vec3(1.0, 0.0, 0.0)

    def lambert(normal: Vec3, ambient: float, diffuse: float) -> float:
        return ambient + diffuse * max(0.0, normal.dot(light))

    i_top = lambert(n_top, 0.62, 0.46)
    i_side = lambert(n_side, 0.54 if palette.mode == "dark" else 0.50, 0.36)
    i_front = lambert(n_front, 0.48 if palette.mode == "dark" else 0.42, 0.28)

    # Compute exact projected bounding box of plinth + shadow + month row + max tower height
    plinth_pad = 0.85
    shadow_offset_x = 0.65
    shadow_offset_y = 0.75
    px0, px1 = -plinth_pad, num_weeks - 1 + plinth_pad + 1.0
    py0, py1 = -plinth_pad, 7.0 + plinth_pad
    max_h = 0.58 + 7.45

    probe_pts = [
        Vec3(px0, py0, -0.85),
        Vec3(px1, py0, -0.85),
        Vec3(px0, py1, -0.85),
        Vec3(px1, py1, -0.85),
        Vec3(px1 + shadow_offset_x, py1 + shadow_offset_y, -0.85),
        Vec3(px0, py0, max_h),
        Vec3(px1, py0, max_h),
        Vec3(px1, py1 + 1.25, -0.85),  # lowest front month label
    ]
    proj_x = [cam.to_camera(p).x * cam.scale for p in probe_pts]
    proj_y = [cam.to_camera(p).y * cam.scale for p in probe_pts]
    ox = (w / 2.0) - (min(proj_x) + max(proj_x)) / 2.0
    # Anchor lowest front month label cleanly at y = h - 40 (generous clearance above colophon at h - 8)
    oy = (h - 42.0) - max(proj_y)

    svg_parts: list[str] = []

    # 1. Soft architectural ground shadow directly under the 3D plinth
    shadow_poly = [
        cam.project(Vec3(px0 + shadow_offset_x, py0 + shadow_offset_y, -0.85), ox, oy)[:2],
        cam.project(Vec3(px1 + shadow_offset_x, py0 + shadow_offset_y, -0.85), ox, oy)[:2],
        cam.project(Vec3(px1 + shadow_offset_x, py1 + shadow_offset_y, -0.85), ox, oy)[:2],
        cam.project(Vec3(px0 + shadow_offset_x, py1 + shadow_offset_y, -0.85), ox, oy)[:2],
    ]
    svg_parts.append(
        f'  <polygon points="{_fmt_pts(shadow_poly)}" fill="{palette.shadow_color}" '
        f'fill-opacity="{palette.shadow_opacity:.2f}"/>'
    )

    # 2. Architectural base plinth slab (z = -0.85 .. 0.0)
    ptop, pfront, pside = _prism_faces(cam, ox, oy, px0, px1, py0, py1, -0.85, 0.0)
    svg_parts.append(
        f'  <g stroke="{palette.plinth_stroke}" stroke-width="0.75" stroke-linejoin="round">\n'
        f'    <polygon points="{_fmt_pts(pside)}" fill="{palette.plinth_side}"/>\n'
        f'    <polygon points="{_fmt_pts(pfront)}" fill="{palette.plinth_front}"/>\n'
        f'    <polygon points="{_fmt_pts(ptop)}" fill="{palette.plinth_top}"/>\n'
        "  </g>"
    )

    # 3. Collect all day prisms and depth-sort strictly back-to-front (Painter's algorithm)
    blocks: list[tuple[float, int, int, dict[str, Any]]] = []
    for w_idx, week in enumerate(weeks):
        for day in week:
            wd = int(day.get("weekday", 0))
            depth = cam.to_camera(Vec3(w_idx + 0.5, wd + 0.5, 0.0)).z
            blocks.append((depth, w_idx, wd, day))

    blocks.sort(key=lambda item: item[0])

    # Pre-calculate peak spire screen anchor for callout annotation
    peak_anchor: tuple[float, float] | None = None
    peak_w = int(peak_day.get("week", -1))
    peak_d = int(peak_day.get("weekday", -1))

    gap = 0.11
    prism_svg: list[str] = []
    for _, w_idx, wd, day in blocks:
        cnt = int(day.get("count", 0))
        lvl = max(0, min(4, int(day.get("level", 0))))
        if cnt == 0:
            height = 0.24
        else:
            # Smooth sub-linear extrusion: 1-commit stands proud; peaks tower dramatically
            height = 0.58 + 7.45 * math.sqrt(cnt / max_count)

        base_hex = palette.levels[lvl]
        # Subtle atmospheric height lift on taller towers
        height_boost = 1.0 + 0.08 * min(1.0, height / 7.5) if cnt > 0 else 1.0
        c_top = shade_rgb(base_hex, i_top * height_boost)
        c_side = shade_rgb(base_hex, i_side, palette.ambient_tint, 0.10 if cnt > 0 else 0.05)
        c_front = shade_rgb(base_hex, i_front, palette.ambient_tint, 0.18 if cnt > 0 else 0.08)

        x0, x1 = w_idx + gap, w_idx + 1.0 - gap
        y0, y1 = wd + gap, wd + 1.0 - gap
        top, front, side = _prism_faces(cam, ox, oy, x0, x1, y0, y1, 0.0, height)

        if w_idx == peak_w and wd == peak_d and cnt > 0:
            top_cx, top_cy, _ = cam.project(Vec3(w_idx + 0.5, wd + 0.5, height), ox, oy)
            peak_anchor = (top_cx, top_cy)

        # Draw side, front, then top face for crisp orthographic self-occlusion
        prism_svg.append(
            f'    <polygon points="{_fmt_pts(side)}" fill="{c_side}"/>'
            f'<polygon points="{_fmt_pts(front)}" fill="{c_front}"/>'
            f'<polygon points="{_fmt_pts(top)}" fill="{c_top}"/>'
        )

    svg_parts.append(
        f'  <g stroke="{palette.edge_stroke}" stroke-opacity="{palette.edge_opacity:.2f}" '
        'stroke-width="0.45" stroke-linejoin="round">\n'
        + "\n".join(prism_svg)
        + "\n  </g>"
    )

    # 4. Projected 3D month labels running along the front edge of the plinth
    seen_months: set[str] = set()
    month_labels: list[str] = []
    last_label_x = -999.0
    for w_idx, week in enumerate(weeks):
        if not week:
            continue
        date_s = str(week[0].get("date", ""))
        if len(date_s) < 7:
            continue
        ym = date_s[:7]
        if ym in seen_months:
            continue
        seen_months.add(ym)
        lx, ly, _ = cam.project(Vec3(w_idx + 0.5, 7.0 + plinth_pad + 1.15, -0.85), ox, oy)
        if lx - last_label_x < 42.0:
            continue
        last_label_x = lx
        abbr = MONTH_ABBR.get(date_s[5:7], "")
        if abbr:
            month_labels.append(
                f'    <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" '
                f'class="mono" font-size="9.5" fill="{palette.text_muted}">{esc(abbr)}</text>'
            )
    if month_labels:
        svg_parts.append("  <g>\n" + "\n".join(month_labels) + "\n  </g>")

    # 5. Single Tufte-style architectural callout pointing to the highest commit spire
    if peak_anchor and int(peak_day.get("count", 0)) > 0:
        ax, ay = peak_anchor
        label_y = max(22.0, ay - 34.0)
        p_date = _format_peak_date(str(peak_day.get("date", "")))
        p_cnt = int(peak_day.get("count", 0))
        callout_txt = f"peak: {p_cnt} commits ({p_date})"
        # Keep pill safely inside [16 .. w-16]
        pill_w = len(callout_txt) * 6.3 + 22.0
        pill_x = max(16.0, min(w - pill_w - 16.0, ax - pill_w / 2.0))
        pill_y = label_y - 16.0
        svg_parts.append(
            f'  <g>\n'
            f'    <line x1="{ax:.1f}" y1="{ay - 2.0:.1f}" x2="{ax:.1f}" y2="{pill_y + 21.0:.1f}" '
            f'stroke="{palette.callout_accent}" stroke-width="1" stroke-dasharray="2 2"/>\n'
            f'    <circle cx="{ax:.1f}" cy="{ay:.1f}" r="2.6" fill="{palette.callout_accent}" class="peak-dot"/>\n'
            f'    <rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="21" rx="6" '
            f'fill="{palette.callout_bg}" stroke="{palette.callout_border}" stroke-width="1"/>\n'
            f'    <text x="{pill_x + pill_w / 2.0:.1f}" y="{pill_y + 13.8:.1f}" text-anchor="middle" '
            f'class="mono" font-size="9.8" font-weight="600" fill="{palette.text_primary}">{esc(callout_txt)}</text>\n'
            "  </g>"
        )

    # 6. Quiet, transparent technical colophon tucked cleanly into the bottom corners
    left_meta = f"{total_contribs:,} contributions · {active_days} active days · {num_weeks}x7 orthographic projection"
    right_meta = f"rendered from github graphql · {synced}" if synced else "rendered from github graphql"
    svg_parts.append(
        f'  <text x="12" y="{h - 8}" class="mono" font-size="9.5" fill="{palette.text_muted}">{esc(left_meta)}</text>\n'
        f'  <text x="{w - 12}" y="{h - 8}" text-anchor="end" class="mono" font-size="9.5" fill="{palette.text_muted}">{esc(right_meta)}</text>'
    )

    font_mono = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="3D isometric terrain of {total_contribs} GitHub contributions over the last year">
  <title>3D Isometric Commit Terrain — {total_contribs} contributions ({active_days} active days)</title>
  <style>
    .mono {{ font-family: {font_mono}; font-variant-numeric: tabular-nums; }}
    .peak-dot {{ animation: pulse 3.2s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.45; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .peak-dot {{ animation: none !important; opacity: 1; }}
    }}
  </style>
{chr(10).join(svg_parts)}
</svg>
"""


def generate_terrains(calendar_data: dict[str, Any], out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for mode, pal in PALETTES.items():
        target = out_dir / f"terrain-{mode}.svg"
        target.write_text(render_terrain_svg(calendar_data, pal), encoding="utf-8", newline="\n")
        written.append(target)
    return written


def save_calendar(data: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def load_calendar(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Render 3D isometric GitHub commit terrain SVGs.")
    grp = parser.add_mutually_exclusive_group()
    grp.add_argument("--refresh", action="store_true", help="Fetch live calendar via GraphQL.")
    grp.add_argument("--offline", action="store_true", help="Render from cached data/calendar.json.")
    parser.add_argument("--username", default=DEFAULT_USERNAME)
    parser.add_argument("--data", type=Path, default=root / "data" / "calendar.json")
    parser.add_argument("--out", type=Path, default=root / "assets")
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if args.refresh or (not args.offline and token):
        cal = fetch_calendar(token=token, username=args.username)
        save_calendar(cal, args.data)
    else:
        cal = load_calendar(args.data)

    written = generate_terrains(cal, args.out)
    print(
        f"Rendered {len(written)} 3D isometric terrain SVGs "
        f"({cal['total_contributions']} contributions, peak {cal['peak_day']['count']} on {cal['peak_day']['date']})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

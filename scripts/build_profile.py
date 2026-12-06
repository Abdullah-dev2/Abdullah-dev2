"""Build original dual-theme monograph SVGs for Abdullah-dev2 (pure Python stdlib).

Unified with https://abdullahhussien.me (Bricolage Grotesque, DM Sans, JetBrains Mono,
deep cobalt / burgundy / emerald accents) while blending seamlessly with native GitHub Markdown:
- masthead-{light,dark}.svg : Asymmetric split-plate cyanotype portrait + typographic impact ledger
- project-{seazera,anibot,medical,gesture}-{light,dark}.svg : Compact Swiss index project cards
- cadence-{light,dark}.svg  : Daily-synced 52-week commit ridge silhouette + public code mix
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import urllib.error
import urllib.request
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as _xml_escape

DEFAULT_USERNAME = "Abdullah-dev2"
GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"
ROOT = Path(__file__).resolve().parent.parent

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
    "masthead",
    "project-seazera",
    "project-anibot",
    "project-medical",
    "project-gesture",
    "cadence",
)

FONT_SPECS: dict[str, tuple[str, str, str]] = {
    # key -> (filename, css family, font-weight)
    "display_sb": ("bricolage-600.woff2", "Bricolage Grotesque", "600"),
    "display_xb": ("bricolage-800.woff2", "Bricolage Grotesque", "800"),
    "sans": ("dm-sans-400.woff2", "DM Sans", "400"),
    "sans_sb": ("dm-sans-600.woff2", "DM Sans", "600"),
    "mono": ("jetbrains-mono-400.woff2", "JetBrains Mono", "400"),
    "mono_m": ("jetbrains-mono-500.woff2", "JetBrains Mono", "500"),
}


@dataclass(frozen=True)
class MonographTheme:
    mode: str
    plate_navy: str
    plate_navy_accent: str
    portrait_ink: str
    paper: str
    card_bg: str
    border: str
    hairline: str
    ink: str
    ink_secondary: str
    ink_muted: str
    cobalt: str
    burgundy: str
    emerald: str
    ridge_stroke: str
    ridge_fill_top: str
    bar_track: str


THEMES: dict[str, MonographTheme] = {
    "light": MonographTheme(
        mode="light",
        plate_navy="#1B4D7E",
        plate_navy_accent="#143B61",
        portrait_ink="#F4F5F0",
        paper="#F6F5F1",
        card_bg="#FAFAF8",
        border="#E2E4E9",
        hairline="#E5E4DF",
        ink="#141619",
        ink_secondary="#474E5C",
        ink_muted="#6B7280",
        cobalt="#1B4D7E",
        burgundy="#7D293E",
        emerald="#13734F",
        ridge_stroke="#1B4D7E",
        ridge_fill_top="#1B4D7E",
        bar_track="#EAECEB",
    ),
    "dark": MonographTheme(
        mode="dark",
        plate_navy="#121E32",
        plate_navy_accent="#0C1524",
        portrait_ink="#E2ECF8",
        paper="#161B22",
        card_bg="#131820",
        border="#27303F",
        hairline="#262F3D",
        ink="#F0F3F8",
        ink_secondary="#A1ACB9",
        ink_muted="#6E7887",
        cobalt="#60A5FA",
        burgundy="#E5738F",
        emerald="#34D399",
        ridge_stroke="#60A5FA",
        ridge_fill_top="#3B82F6",
        bar_track="#212936",
    ),
}

LANG_SWATCHES: dict[str, dict[str, str]] = {
    "light": {
        "TypeScript": "#1B4D7E",
        "Python": "#13734F",
        "JavaScript": "#B47409",
        "CSS": "#6D4C9E",
        "Jupyter Notebook": "#7D293E",
        "HTML": "#9A3412",
    },
    "dark": {
        "TypeScript": "#60A5FA",
        "Python": "#34D399",
        "JavaScript": "#FBBF24",
        "CSS": "#A78BFA",
        "Jupyter Notebook": "#E5738F",
        "HTML": "#FB923C",
    },
}


def esc(text: str) -> str:
    return _xml_escape(str(text), {'"': "&quot;", "'": "&apos;"})


def lang_color(mode: str, name: str) -> str:
    return LANG_SWATCHES.get(mode, LANG_SWATCHES["light"]).get(name, "#6E7781")


def load_font_css(keys: tuple[str, ...], fonts_dir: Path | None = None) -> str:
    fdir = fonts_dir or (ROOT / "fonts")
    rules: list[str] = []
    for key in keys:
        fname, family, weight = FONT_SPECS[key]
        b64 = base64.b64encode((fdir / fname).read_bytes()).decode("ascii")
        rules.append(
            f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
        )
    return "\n".join(rules)


def svg_wrap(
    w: float,
    h: float,
    title: str,
    font_keys: tuple[str, ...],
    body: str,
    defs: str = "",
    fonts_dir: Path | None = None,
) -> str:
    font_css = load_font_css(font_keys, fonts_dir=fonts_dir)
    base_css = (
        ".disp{font-family:'Bricolage Grotesque',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}\n"
        ".sans{font-family:'DM Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}\n"
        ".mono{font-family:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}\n"
        ".tnum{font-variant-numeric:tabular-nums}"
    )
    defs_block = f"  <defs>\n{defs.rstrip()}\n  </defs>\n" if defs.strip() else ""
    safe_title = esc(title)
    ws = f"{w:.2f}".rstrip("0").rstrip(".")
    hs = f"{h:.2f}".rstrip("0").rstrip(".")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ws} {hs}" '
        f'width="{ws}" height="{hs}" role="img" aria-label="{safe_title}">\n'
        f"  <title>{safe_title}</title>\n"
        f"  <style>\n{font_css}\n{base_css}\n  </style>\n"
        f"{defs_block}"
        f"{body.rstrip()}\n"
        "</svg>\n"
    )


# ---------------------------------------------------------------------------
# GitHub GraphQL Aggregation (public repos & calendar only)
# ---------------------------------------------------------------------------
def parse_telemetry(
    payload: dict[str, Any],
    username: str = DEFAULT_USERNAME,
    synced_date: str | None = None,
) -> dict[str, Any]:
    user = payload.get("data", {}).get("user")
    if not user:
        raise ValueError(f"GraphQL payload missing user data for {username!r}")

    cal = user["contributionsCollection"]["contributionCalendar"]
    total = int(cal.get("totalContributions", 0))

    weekly_counts: list[dict[str, Any]] = []
    active_days = 0
    peak_day = 0

    for week in cal.get("weeks", []):
        days = week.get("contributionDays", [])
        if not days:
            continue
        w_sum = 0
        for d in days:
            cnt = int(d.get("contributionCount", 0))
            w_sum += cnt
            if cnt > 0:
                active_days += 1
            if cnt > peak_day:
                peak_day = cnt
        first_date = str(days[0].get("date", ""))
        mon = MONTH_ABBR.get(first_date[5:7], "") if len(first_date) >= 7 else ""
        weekly_counts.append({"date": first_date, "month": mon, "count": w_sum})

    weekly_counts = weekly_counts[-52:]
    peak_week = max(weekly_counts, key=lambda x: (x["count"], x["date"])) if weekly_counts else {"date": "", "month": "", "count": 0}

    lang_bytes: dict[str, int] = defaultdict(int)
    public_projects = 0
    excluded = username.lower()
    for repo in user.get("repositories", {}).get("nodes", []) or []:
        if not repo or repo.get("isPrivate", False) or repo.get("isFork", False):
            continue
        if str(repo.get("name", "")).lower() == excluded:
            continue
        public_projects += 1
        for edge in repo.get("languages", {}).get("edges", []) or []:
            size = int(edge.get("size", 0))
            lname = str((edge.get("node") or {}).get("name", "")).strip()
            if size > 0 and lname:
                lang_bytes[lname] += size

    total_bytes = sum(lang_bytes.values())
    top_langs = [
        {
            "name": name,
            "bytes": size,
            "percent": round((size / total_bytes) * 100.0, 1) if total_bytes > 0 else 0.0,
        }
        for name, size in sorted(lang_bytes.items(), key=lambda kv: (-kv[1], kv[0]))[:4]
    ]

    return {
        "username": username,
        "synced_date": synced_date or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "total_contributions": total,
        "active_days": active_days,
        "peak_day": peak_day,
        "peak_week": peak_week,
        "public_projects": public_projects,
        "weekly_counts": weekly_counts,
        "languages": top_langs,
    }


def fetch_telemetry(token: str, username: str = DEFAULT_USERNAME, timeout: int = 20) -> dict[str, Any]:
    if not token:
        raise ValueError("GITHUB_TOKEN is required to refresh live telemetry")
    body = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        GITHUB_GRAPHQL_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{username}-monograph-profile/1.0",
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
    return parse_telemetry(payload, username=username)


# ---------------------------------------------------------------------------
# 1. Original Split-Plate Cyanotype Masthead (880 x 288)
# ---------------------------------------------------------------------------
def render_masthead(t: MonographTheme, portrait: dict[str, Any], fonts_dir: Path | None = None) -> str:
    w, h = 880.0, 288.0
    split_x = 276.0
    path_d = str(portrait["cyanotype"])

    defs = f"""    <clipPath id="mastClip">
      <rect x="0.5" y="0.5" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="15.5"/>
    </clipPath>
    <linearGradient id="navyPlate" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t.plate_navy}"/>
      <stop offset="100%" stop-color="{t.plate_navy_accent}"/>
    </linearGradient>"""

    # 4-column Swiss typographic ledger integrated cleanly inside right plate (x=312..844)
    ledger = [
        ("50×", t.cobalt, "p50 latency", "230 → 4.6 ms"),
        ("37×", t.ink, "warm retrains", "cached embeds"),
        ("4.1×", t.burgundy, "lower LLM cost", "$0.83 → $0.50"),
        ("~2k", t.emerald, "auto tests", "95% ML cov"),
    ]
    col_w = 133.0
    ledger_svg: list[str] = []
    for idx, (val, accent, label, detail) in enumerate(ledger):
        lx = 312.0 + idx * col_w
        if idx > 0:
            ledger_svg.append(
                f'  <line x1="{lx - 14:.1f}" y1="210" x2="{lx - 14:.1f}" y2="262" '
                f'stroke="{t.hairline}" stroke-width="1"/>'
            )
        ledger_svg.append(
            f'  <text x="{lx:.1f}" y="233" class="disp tnum" font-size="25" font-weight="800" '
            f'letter-spacing="-0.6" fill="{accent}">{esc(val)}</text>\n'
            f'  <text x="{lx:.1f}" y="250" class="sans" font-size="11.2" font-weight="600" '
            f'fill="{t.ink}">{esc(label)}</text>\n'
            f'  <text x="{lx:.1f}" y="264" class="mono tnum" font-size="9.6" '
            f'fill="{t.ink_muted}">{esc(detail)}</text>'
        )

    body = f"""  <g clip-path="url(#mastClip)">
    <!-- Right daylight/obsidian plate -->
    <rect x="0" y="0" width="{w:.0f}" height="{h:.0f}" fill="{t.paper}"/>

    <!-- Left cyanotype portrait plate -->
    <rect x="0" y="0" width="{split_x:.0f}" height="{h:.0f}" fill="url(#navyPlate)"/>
    <g transform="translate(16, 10)" fill="{t.portrait_ink}" fill-opacity="0.94">
      <path d="{path_d}"/>
    </g>
    <text x="20" y="272" class="mono" font-size="8.8" letter-spacing="0.9" fill="{t.portrait_ink}" fill-opacity="0.56">CAIRO · 30.04°N 31.23°E</text>
    <text x="{split_x - 16:.0f}" y="272" text-anchor="end" class="mono" font-size="8.8" fill="{t.portrait_ink}" fill-opacity="0.56">74L ENGRAVING</text>
  </g>

  <!-- Crisp outer hairline frame -->
  <rect x="0.5" y="0.5" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="16" fill="none" stroke="{t.border}" stroke-width="1"/>

  <!-- Right editorial identity header -->
  <text x="312" y="42" class="disp" font-size="17" font-weight="800" fill="{t.ink}">A<tspan fill="{t.cobalt}">.</tspan></text>
  <text x="844" y="40" text-anchor="end" class="sans" font-size="12.2" font-weight="600" fill="{t.ink_muted}">AI Engineer · Adwat</text>

  <text x="310" y="108" class="disp" font-size="47" font-weight="800" letter-spacing="-1.4" fill="{t.ink}">Abdullah Hussien</text>
  <text x="312" y="139" class="sans" font-size="14.2" fill="{t.ink_secondary}">Turning language models, recommendation pipelines, and</text>
  <text x="312" y="160" class="sans" font-size="14.2" fill="{t.ink_secondary}">computer vision into fast, well-tested production software.</text>

  <!-- Horizontal ledger separator -->
  <line x1="312" y1="191" x2="844" y2="191" stroke="{t.hairline}" stroke-width="1"/>
{chr(10).join(ledger_svg)}"""

    return svg_wrap(
        w,
        h,
        "Abdullah Hussien — AI Engineer at Adwat, Cairo",
        ("display_xb", "sans", "sans_sb", "mono"),
        body,
        defs=defs,
        fonts_dir=fonts_dir,
    )


# ---------------------------------------------------------------------------
# 2. Compact Swiss Index Project Cards (440 x 134, baked 5px side + 10px bottom gutter)
# ---------------------------------------------------------------------------
def render_project(
    t: MonographTheme,
    side: str,
    title: str,
    tag: str,
    tag_color: str,
    line1: str,
    line2: str,
    stack: str,
    fonts_dir: Path | None = None,
) -> str:
    w, card_h, h = 440.0, 124.0, 134.0
    cx = 0.0 if side == "left" else 5.0
    cw = 435.0
    lx = cx + 22.0
    rx = cx + cw - 22.0

    body = f"""  <rect x="{cx + 0.5:.1f}" y="0.5" width="{cw - 1:.1f}" height="{card_h - 1:.1f}" rx="12" fill="{t.card_bg}" stroke="{t.border}" stroke-width="1"/>
  <text x="{lx:.1f}" y="31" class="disp" font-size="16.8" font-weight="600" letter-spacing="-0.3" fill="{t.ink}">{esc(title)}</text>
  <text x="{rx:.1f}" y="30" text-anchor="end" class="mono" font-size="9.6" font-weight="500" fill="{tag_color}">{esc(tag)}</text>

  <text x="{lx:.1f}" y="58" class="sans" font-size="12.8" fill="{t.ink_secondary}">{esc(line1)}</text>
  <text x="{lx:.1f}" y="77" class="sans" font-size="12.8" fill="{t.ink_secondary}">{esc(line2)}</text>

  <line x1="{lx:.1f}" y1="94" x2="{rx:.1f}" y2="94" stroke="{t.hairline}" stroke-width="0.9"/>
  <text x="{lx:.1f}" y="111" class="mono" font-size="10.0" fill="{t.ink_muted}">{esc(stack)}</text>"""

    return svg_wrap(
        w,
        h,
        f"{title} — {line1} {line2}",
        ("display_sb", "sans", "mono", "mono_m"),
        body,
        fonts_dir=fonts_dir,
    )


# ---------------------------------------------------------------------------
# 3. Sleek Daily-Synced 52-Week Commit Ridge & Public Code Mix (880 x 118)
# ---------------------------------------------------------------------------
def _smooth_ridge_path(points: list[tuple[float, float]]) -> str:
    """Build a Catmull-Rom-inspired smooth cubic Bezier polyline through weekly points."""
    if len(points) < 2:
        return ""
    cmds = [f"M{points[0][0]:.1f},{points[0][1]:.1f}"]
    for i in range(len(points) - 1):
        p0 = points[max(0, i - 1)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(len(points) - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        # Clamp y softly so curve never dips below baseline
        max_y = max(p1[1], p2[1])
        c1y = min(max_y, c1y)
        c2y = min(max_y, c2y)
        cmds.append(f"C{c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(cmds)


def render_cadence(t: MonographTheme, tel: dict[str, Any], fonts_dir: Path | None = None) -> str:
    w, h = 880.0, 118.0
    total = int(tel.get("total_contributions", 0))
    active_days = int(tel.get("active_days", 0))
    peak_day = int(tel.get("peak_day", 0))
    synced = str(tel.get("synced_date", ""))
    weeks: list[dict[str, Any]] = list(tel.get("weekly_counts") or [])
    languages: list[dict[str, Any]] = list(tel.get("languages") or [])

    defs = f"""    <linearGradient id="ridgeFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t.ridge_fill_top}" stop-opacity="{"0.24" if t.mode == "light" else "0.34"}"/>
      <stop offset="100%" stop-color="{t.ridge_fill_top}" stop-opacity="0.02"/>
    </linearGradient>
    <clipPath id="mixClip">
      <rect x="634" y="42" width="222" height="7" rx="3.5"/>
    </clipPath>"""

    # Center 52-week smooth commit ridge curve (x=242..600, y=34..88)
    rx0, rx1 = 242.0, 600.0
    ry_top, ry_bot = 36.0, 88.0
    max_w = max((int(item.get("count", 0)) for item in weeks), default=1) or 1
    pts: list[tuple[float, float]] = []
    peak_pt: tuple[float, float, int, str] | None = None

    n = max(len(weeks), 2)
    for i, item in enumerate(weeks):
        cnt = int(item.get("count", 0))
        px = rx0 + (i / (n - 1)) * (rx1 - rx0)
        py = ry_bot - (cnt / max_w) * (ry_bot - ry_top)
        pts.append((px, py))
        if peak_pt is None or cnt >= peak_pt[2]:
            peak_pt = (px, py, cnt, str(item.get("month", "")))

    stroke_d = _smooth_ridge_path(pts)
    area_d = f"{stroke_d} L{rx1:.1f},{ry_bot:.1f} L{rx0:.1f},{ry_bot:.1f} Z" if stroke_d else ""

    peak_marker = ""
    if peak_pt and peak_pt[2] > 0:
        px, py, pcnt, pmon = peak_pt
        lbl_x = min(rx1 - 28.0, max(rx0 + 28.0, px))
        peak_marker = (
            f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="3.2" fill="{t.card_bg}" stroke="{t.ridge_stroke}" stroke-width="1.8"/>\n'
            f'  <text x="{lbl_x:.1f}" y="{max(24.0, py - 9.0):.1f}" text-anchor="middle" '
            f'class="mono tnum" font-size="9.0" font-weight="500" fill="{t.cobalt}">peak {pcnt}/wk ({esc(pmon)})</text>'
        )

    # Right public code mix bar + crisp 2x2 inline legend
    seg_x, seg_w = 634.0, 222.0
    pct_sum = sum(float(l.get("percent", 0.0)) for l in languages) or 100.0
    segs = [f'    <rect x="634" y="42" width="222" height="7" fill="{t.bar_track}"/>']
    cur = seg_x
    for idx, item in enumerate(languages):
        lname = str(item.get("name", ""))
        pct = float(item.get("percent", 0.0))
        sw = (pct / pct_sum) * seg_w if idx < len(languages) - 1 else (seg_x + seg_w - cur)
        dw = max(0.0, sw - (1.4 if idx < len(languages) - 1 else 0.0))
        segs.append(f'    <rect x="{cur:.1f}" y="42" width="{dw:.1f}" height="7" fill="{lang_color(t.mode, lname)}"/>')
        cur += sw

    legend_svg: list[str] = []
    for idx, item in enumerate(languages[:4]):
        col = idx % 2
        row = idx // 2
        lx = 634.0 + col * 116.0
        ly = 72.0 + row * 20.0
        lname = str(item.get("name", ""))
        short = "Jupyter" if lname == "Jupyter Notebook" else lname
        pct = float(item.get("percent", 0.0))
        legend_svg.append(
            f'  <circle cx="{lx + 4:.1f}" cy="{ly - 3.3:.1f}" r="3.3" fill="{lang_color(t.mode, lname)}"/>\n'
            f'  <text x="{lx + 12:.1f}" y="{ly:.1f}" class="sans" font-size="10.8" fill="{t.ink_secondary}">{esc(short)} '
            f'<tspan class="mono tnum" font-size="9.8" fill="{t.ink_muted}">{pct:.0f}%</tspan></text>'
        )

    body = f"""  <rect x="0.5" y="0.5" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="12" fill="{t.card_bg}" stroke="{t.border}" stroke-width="1"/>
  <line x1="218" y1="20" x2="218" y2="98" stroke="{t.hairline}" stroke-width="1"/>
  <line x1="614" y1="20" x2="614" y2="98" stroke="{t.hairline}" stroke-width="1"/>

  <!-- Left: live counter -->
  <text x="24" y="29" class="mono" font-size="9.2" font-weight="500" fill="{t.ink_muted}">12-MONTH ACTIVITY</text>
  <text x="24" y="68" class="disp tnum" font-size="37" font-weight="800" letter-spacing="-1.0" fill="{t.ink}">{total:,}</text>
  <text x="24" y="88" class="sans" font-size="11.6" fill="{t.ink_secondary}">contributions · {active_days} active days</text>
  <text x="24" y="103" class="mono tnum" font-size="9.2" fill="{t.ink_muted}">peak {peak_day}/day · synced {esc(synced)}</text>

  <!-- Center: smooth 52-week elevation curve -->
  <text x="242" y="26" class="mono" font-size="9.0" fill="{t.ink_muted}">WEEKLY CADENCE</text>
  <line x1="{rx0:.0f}" y1="{ry_bot:.0f}" x2="{rx1:.0f}" y2="{ry_bot:.0f}" stroke="{t.hairline}" stroke-width="1"/>
  <path d="{area_d}" fill="url(#ridgeFill)"/>
  <path d="{stroke_d}" fill="none" stroke="{t.ridge_stroke}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
{peak_marker}
  <text x="{rx0:.0f}" y="103" class="mono" font-size="8.8" fill="{t.ink_muted}">52 weeks ago</text>
  <text x="{rx1:.0f}" y="103" text-anchor="end" class="mono" font-size="8.8" fill="{t.ink_muted}">today</text>

  <!-- Right: public project language mix -->
  <text x="634" y="29" class="mono" font-size="9.2" font-weight="500" fill="{t.ink_muted}">PUBLIC CODE MIX</text>
  <g clip-path="url(#mixClip)">
{chr(10).join(segs)}
  </g>
{chr(10).join(legend_svg)}"""

    return svg_wrap(
        w,
        h,
        f"GitHub Cadence: {total} contributions across {active_days} active days",
        ("display_xb", "sans", "mono", "mono_m"),
        body,
        defs=defs,
        fonts_dir=fonts_dir,
    )


def generate_all(
    tel: dict[str, Any],
    portrait: dict[str, Any],
    out_dir: Path,
    fonts_dir: Path | None = None,
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for mode, t in THEMES.items():
        plates = {
            "masthead": render_masthead(t, portrait, fonts_dir=fonts_dir),
            "project-seazera": render_project(
                t,
                "left",
                "SeaZera",
                "93.6% mAP · 0.858 Dice",
                t.burgundy,
                "3-stage aquaculture CV pipeline for tilapia detection,",
                "pathology classification, and pixel lesion segmentation.",
                "Python  PyTorch  TensorFlow  YOLO  U-Net  OpenCV",
                fonts_dir=fonts_dir,
            ),
            "project-anibot": render_project(
                t,
                "right",
                "AniBot",
                "Live on HF Spaces",
                t.emerald,
                "Conversational anime recommender on a 3-node LangGraph",
                "workflow with offline fallback and Dockerized React UI.",
                "Python  FastAPI  LangGraph  React  Tailwind  Docker",
                fonts_dir=fonts_dir,
            ),
            "project-medical": render_project(
                t,
                "left",
                "Medical AI Chatbot",
                "RAG · AWS",
                t.cobalt,
                "Document-grounded medical Q&A over indexed PDF",
                "literature using Sentence Transformers and Pinecone.",
                "Python  LangChain  Pinecone  Flask  Docker  AWS",
                fonts_dir=fonts_dir,
            ),
            "project-gesture": render_project(
                t,
                "right",
                "Hand Gesture Control",
                "Published Research",
                t.burgundy,
                "Real-time YOLOv5 webcam pipeline mapping 10 gestures",
                "to audio, display, media, voice wake, and power guards.",
                "Python  PyTorch  YOLOv5  OpenCV  TensorFlow",
                fonts_dir=fonts_dir,
            ),
            "cadence": render_cadence(t, tel, fonts_dir=fonts_dir),
        }
        for base, markup in plates.items():
            target = out_dir / f"{base}-{mode}.svg"
            target.write_text(markup, encoding="utf-8", newline="\n")
            written.append(target)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build original dual-theme monograph profile SVGs.")
    grp = parser.add_mutually_exclusive_group()
    grp.add_argument("--refresh", action="store_true", help="Fetch live telemetry via GraphQL.")
    grp.add_argument("--offline", action="store_true", help="Use cached data/telemetry.json.")
    parser.add_argument("--username", default=DEFAULT_USERNAME)
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "telemetry.json")
    parser.add_argument("--portrait", type=Path, default=ROOT / "data" / "portrait_paths.json")
    parser.add_argument("--out", type=Path, default=ROOT / "assets")
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if args.refresh or (not args.offline and token):
        tel = fetch_telemetry(token=token, username=args.username)
        args.data.parent.mkdir(parents=True, exist_ok=True)
        args.data.write_text(json.dumps(tel, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        tel = json.loads(args.data.read_text(encoding="utf-8"))

    portrait = json.loads(args.portrait.read_text(encoding="utf-8"))
    written = generate_all(tel, portrait, args.out)
    print(f"Rendered {len(written)} monograph SVG plates ({tel['total_contributions']} contributions, synced {tel['synced_date']}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

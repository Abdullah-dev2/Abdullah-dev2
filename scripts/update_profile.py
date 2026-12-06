"""Generate dual-theme GitHub Primer neofetch terminal SVGs for Abdullah-dev2.

Zero third-party dependencies (Python 3.11+ stdlib only). Queries GitHub's GraphQL
API for rolling public contribution counts and non-fork public project languages,
excluding private repositories and the profile repository itself.
"""

from __future__ import annotations

import argparse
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
RIGHT_COL_WIDTH = 58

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
        languages(first: 8, orderBy: { field: SIZE, direction: DESC }) {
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

# Symmetrical Arch-inspired ASCII 'A' emblem (28 chars wide x 16 lines)
ASCII_EMBLEM: tuple[tuple[str, str], ...] = (
    ("            ..              ", "top"),
    ("           /::\\             ", "top"),
    ("          /::::\\            ", "top"),
    ("         /::::::\\           ", "top"),
    ("        /:::/\\:::\\          ", "top"),
    ("       /:::/  \\:::\\         ", "mid"),
    ("      /:::/    \\:::\\        ", "mid"),
    ("     /:::/  /\\  \\:::\\       ", "accent"),
    ("    /:::/  /::\\  \\:::\\      ", "accent"),
    ("   /:::/  /____\\  \\:::\\     ", "accent"),
    ("  /:::/   ______   \\:::\\    ", "mid"),
    (" /:::/   /::::::\\   \\:::\\   ", "mid"),
    ("/:::/   /::/  \\::\\   \\:::\\  ", "base"),
    ("/___/   /__/    \\__\\   \\___\\", "base"),
    ("\\   \\   \\  \\    /  /   /   /", "base"),
    (" \\___\\   \\__\\  /__/   /___/ ", "base"),
)


@dataclass(frozen=True)
class PrimerTheme:
    mode: str
    bg: str
    titlebar: str
    border: str
    divider: str
    text: str
    muted: str
    dots: str
    heading: str
    key: str
    value: str
    green: str
    accent_top: str
    accent_mid: str
    accent_core: str
    accent_base: str
    swatches: tuple[str, ...]
    win_red: str
    win_yellow: str
    win_green: str


THEMES: dict[str, PrimerTheme] = {
    "dark": PrimerTheme(
        mode="dark",
        bg="#161b22",
        titlebar="#21262d",
        border="#30363d",
        divider="#30363d",
        text="#e6edf3",
        muted="#8b949e",
        dots="#484f58",
        heading="#79c0ff",
        key="#ffa657",
        value="#a5d6ff",
        green="#3fb950",
        accent_top="#79c0ff",
        accent_mid="#58a6ff",
        accent_core="#3fb950",
        accent_base="#388bfd",
        swatches=(
            "#484f58",
            "#ff7b72",
            "#3fb950",
            "#ffa657",
            "#58a6ff",
            "#d2a8ff",
            "#39c5cf",
            "#e6edf3",
        ),
        win_red="#f85149",
        win_yellow="#d29922",
        win_green="#3fb950",
    ),
    "light": PrimerTheme(
        mode="light",
        bg="#f6f8fa",
        titlebar="#eaeef2",
        border="#d0d7de",
        divider="#d0d7de",
        text="#1f2328",
        muted="#57606a",
        dots="#afb8c1",
        heading="#0550ae",
        key="#953800",
        value="#0a3069",
        green="#1a7f37",
        accent_top="#0969da",
        accent_mid="#1b4d7e",
        accent_core="#1a7f37",
        accent_base="#54aeff",
        swatches=(
            "#6e7781",
            "#cf222e",
            "#1a7f37",
            "#9a6700",
            "#0969da",
            "#8250df",
            "#1b7c83",
            "#24292f",
        ),
        win_red="#cf222e",
        win_yellow="#bf8700",
        win_green="#1a7f37",
    ),
}

LANG_SHORT = {
    "TypeScript": "TS",
    "JavaScript": "JS",
    "Jupyter Notebook": "Jupyter",
}


def esc(text: str) -> str:
    return _xml_escape(str(text), {'"': "&quot;", "'": "&apos;"})


def aggregate_stats(
    payload: dict[str, Any],
    username: str = DEFAULT_USERNAME,
    synced_date: str | None = None,
) -> dict[str, Any]:
    """Aggregate rolling public contribution stats and public non-fork languages."""
    user = payload.get("data", {}).get("user")
    if not user:
        raise ValueError(f"GraphQL payload missing user data for {username!r}")

    calendar = user["contributionsCollection"]["contributionCalendar"]
    total_contributions = int(calendar.get("totalContributions", 0))
    active_days = 0
    for week in calendar.get("weeks", []):
        for day in week.get("contributionDays", []):
            if int(day.get("contributionCount", 0)) > 0:
                active_days += 1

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

    top_langs = [
        LANG_SHORT.get(name, name)
        for name, _ in sorted(lang_bytes.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    ]

    return {
        "username": username,
        "synced_date": synced_date or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "total_contributions": total_contributions,
        "active_days": active_days,
        "public_projects": public_projects,
        "top_languages": top_langs,
    }


def fetch_live_stats(token: str, username: str = DEFAULT_USERNAME, timeout: int = 20) -> dict[str, Any]:
    if not token:
        raise ValueError("GITHUB_TOKEN is required to refresh live stats")
    body = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        GITHUB_GRAPHQL_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{username}-profile/2.0",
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
    return aggregate_stats(payload, username=username)


def _kv_row(y: int, key: str, value: str, highlight: str = "", value_is_green: bool = False) -> str:
    """Build one exact-column-aligned neofetch dotted-leader line."""
    right_text = f"{value}  {highlight}" if highlight else value
    # Pattern: "{key}: {dots} {right_text}" targeting RIGHT_COL_WIDTH chars
    dots_count = max(2, RIGHT_COL_WIDTH - len(key) - len(right_text) - 3)
    dots = "." * dots_count
    val_cls = "grn" if value_is_green else "val"
    if highlight:
        hi_cls = "mut" if value_is_green else "grn"
        tail = f'<tspan class="{val_cls}">{esc(value)}</tspan>  <tspan class="{hi_cls}">{esc(highlight)}</tspan>'
    else:
        tail = f'<tspan class="{val_cls}">{esc(value)}</tspan>'
    return (
        f'    <tspan x="364" y="{y}"><tspan class="key">{esc(key)}</tspan>'
        f'<tspan class="mut">:</tspan> <tspan class="dot">{dots}</tspan> {tail}</tspan>'
    )


def _section_rule(y: int, label: str) -> str:
    prefix = f"─ {label} "
    dashes = "─" * max(4, RIGHT_COL_WIDTH - len(prefix))
    return (
        f'    <tspan x="364" y="{y}"><tspan class="hd">{esc(prefix)}</tspan>'
        f'<tspan class="dot">{dashes}</tspan></tspan>'
    )


def render_terminal(t: PrimerTheme, stats: dict[str, Any]) -> str:
    """Render a crisp GitHub-Primer-native neofetch terminal SVG."""
    w, h = 920, 456
    contribs = int(stats.get("total_contributions", 0))
    active_days = int(stats.get("active_days", 0))
    projects = int(stats.get("public_projects", 0))
    top_langs = ", ".join(stats.get("top_languages") or ["TypeScript", "Python", "JS"])
    synced = str(stats.get("synced_date", "2026-12-06"))

    # ASCII emblem lines on left column
    tier_class = {
        "top": "em-top",
        "mid": "em-mid",
        "accent": "em-core",
        "base": "em-base",
    }
    emblem_lines: list[str] = []
    for idx, (art, tier) in enumerate(ASCII_EMBLEM):
        ly = 104 + idx * 16
        emblem_lines.append(
            f'    <tspan x="60" y="{ly}" class="{tier_class[tier]}">{esc(art)}</tspan>'
        )

    # Classic neofetch 8-color ANSI swatch strip
    swatch_rects: list[str] = []
    sw_x0 = 64
    for i, col in enumerate(t.swatches):
        sx = sw_x0 + i * 27
        swatch_rects.append(
            f'  <rect x="{sx}" y="394" width="23" height="12" rx="2.5" fill="{col}"/>'
        )

    # Right column neofetch rows (exact 20px vertical step, 18 clean lines)
    header_dashes = "─" * (RIGHT_COL_WIDTH - len("abdullah@cairo "))
    right_lines = [
        f'    <tspan x="364" y="64"><tspan class="grn" font-weight="700">abdullah</tspan>'
        f'<tspan class="mut">@</tspan><tspan class="hd" font-weight="700">cairo</tspan> '
        f'<tspan class="dot">{header_dashes}</tspan></tspan>',
        _kv_row(86, "Role", "AI Engineer @ Adwat (AI & Data)"),
        _kv_row(106, "Location", "Cairo, Egypt (Remote / Hybrid)"),
        _kv_row(126, "Education", "B.Sc. AI, Kafr El-Sheikh Univ."),
        _kv_row(146, "Focus", "LLMs, RecSys, Search, Evals, CV"),
        _section_rule(178, "Production (Adwat)"),
        _kv_row(200, "Latency", "230ms -> 4.6ms p50", "[50x]"),
        _kv_row(220, "Throughput", "16.5 -> 214 req/s", "[peak]"),
        _kv_row(240, "Warm Retrains", "37x faster", "[cached embeds]", value_is_green=True),
        _kv_row(260, "LLM Spend", "3.6-4.1x lower", "[$0.83 -> $0.50]", value_is_green=True),
        _kv_row(280, "Test Suite", "~2,000 tests", "[95% ML cov]", value_is_green=True),
        _section_rule(312, "Milestones & GitHub"),
        _kv_row(334, "ECPC", "7th Place (Competitive Prog.)"),
        _kv_row(354, "Mentored", "400+ students (iSchool, Hash+)"),
        _kv_row(374, "Honors", "Best Head MLSA · DEPI Achiever"),
        _kv_row(394, "Contributions", f"{contribs:,} (12 mo)", f"[{active_days} active days]"),
        _kv_row(414, "Public Repos", f"{projects} projects", f"[{top_langs}]"),
    ]

    font_stack = "'JetBrains Mono', Consolas, ui-monospace, SFMono-Regular, Menlo, Monaco, 'Liberation Mono', monospace"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Abdullah Hussien — AI Engineer terminal profile">
  <title>Abdullah Hussien — AI Engineer at Adwat (Terminal Profile)</title>
  <style>
    text, tspan {{
      font-family: {font_stack};
      white-space: pre;
    }}
    .txt {{ fill: {t.text}; }}
    .mut {{ fill: {t.muted}; }}
    .dot {{ fill: {t.dots}; }}
    .hd  {{ fill: {t.heading}; }}
    .key {{ fill: {t.key}; }}
    .val {{ fill: {t.value}; }}
    .grn {{ fill: {t.green}; }}
    .em-top  {{ fill: {t.accent_top}; }}
    .em-mid  {{ fill: {t.accent_mid}; }}
    .em-core {{ fill: {t.accent_core}; }}
    .em-base {{ fill: {t.accent_base}; }}
    .cursor {{ animation: blink 1.15s steps(1, end) infinite; }}
    @keyframes blink {{
      0%, 54% {{ opacity: 1; }}
      55%, 100% {{ opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .cursor {{ animation: none !important; opacity: 1; }}
    }}
  </style>
  <defs>
    <clipPath id="termClip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10"/>
    </clipPath>
  </defs>

  <!-- GitHub Primer terminal surface -->
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t.bg}" stroke="{t.border}" stroke-width="1"/>
  <g clip-path="url(#termClip)">
    <rect x="0" y="0" width="{w}" height="34" fill="{t.titlebar}"/>
    <line x1="0" y1="34.5" x2="{w}" y2="34.5" stroke="{t.border}" stroke-width="1"/>
  </g>

  <!-- Subtle window controls + title -->
  <circle cx="20" cy="17" r="5" fill="{t.win_red}" fill-opacity="0.78"/>
  <circle cx="38" cy="17" r="5" fill="{t.win_yellow}" fill-opacity="0.78"/>
  <circle cx="56" cy="17" r="5" fill="{t.win_green}" fill-opacity="0.78"/>
  <text x="{w // 2}" y="21" text-anchor="middle" font-size="11.5" class="mut">abdullah@cairo: ~</text>
  <text x="{w - 18}" y="21" text-anchor="end" font-size="10.5" class="mut">synced {esc(synced)}</text>

  <!-- Vertical column separator -->
  <line x1="340" y1="52" x2="340" y2="436" stroke="{t.divider}" stroke-width="1" stroke-dasharray="3 4"/>

  <!-- Left column: shell command + ASCII monogram emblem + classic ANSI palette -->
  <text x="26" y="64" font-size="12.5"><tspan class="grn">$</tspan> <tspan class="txt">neofetch</tspan> <tspan class="hd">--profile</tspan></text>
  <text font-size="13.0" xml:space="preserve">
{chr(10).join(emblem_lines)}
  </text>
  <text x="172" y="381" text-anchor="middle" font-size="11.5" class="hd" font-weight="600">abdullahhussien.me</text>
{chr(10).join(swatch_rects)}
  <text x="26" y="435" font-size="12.2"><tspan class="grn">abdullah@cairo</tspan><tspan class="mut">:~$ </tspan><tspan class="grn cursor">█</tspan></text>

  <!-- Right column: aligned neofetch system readout -->
  <text font-size="13.2" xml:space="preserve">
{chr(10).join(right_lines)}
  </text>
  <text x="364" y="435" font-size="10.5" class="mut">Internal Adwat architectures omitted · resume &amp; demos linked below</text>
</svg>
"""


def generate_svgs(stats: dict[str, Any], out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for mode, theme in THEMES.items():
        path = out_dir / f"terminal-{mode}.svg"
        path.write_text(render_terminal(theme, stats), encoding="utf-8", newline="\n")
        written.append(path)
    return written


def save_stats(stats: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8", newline="\n")


def load_stats(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Update GitHub Primer neofetch terminal SVGs.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--refresh", action="store_true", help="Fetch live stats from GitHub GraphQL.")
    mode.add_argument("--offline", action="store_true", help="Use cached data/stats.json.")
    parser.add_argument("--username", default=DEFAULT_USERNAME)
    parser.add_argument("--stats", type=Path, default=root / "data" / "stats.json")
    parser.add_argument("--out", type=Path, default=root / "assets")
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if args.refresh or (not args.offline and token):
        stats = fetch_live_stats(token=token, username=args.username)
        save_stats(stats, args.stats)
    else:
        stats = load_stats(args.stats)

    written = generate_svgs(stats, args.out)
    print(f"Generated {len(written)} terminal SVGs ({stats['total_contributions']} contributions, synced {stats['synced_date']}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

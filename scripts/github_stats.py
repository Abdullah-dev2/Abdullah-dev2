"""Public-only GitHub GraphQL telemetry client and aggregator (stdlib only)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_USERNAME = "Abdullah-dev2"
GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"

MONTH_LABELS = {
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


def _month_label(ym: str) -> str:
    parts = ym.split("-")
    if len(parts) == 2:
        return MONTH_LABELS.get(parts[1], ym)
    return ym


def aggregate_stats(
    payload: dict[str, Any],
    username: str = DEFAULT_USERNAME,
    synced_date: str | None = None,
) -> dict[str, Any]:
    """Aggregate public contribution calendar and public project language mix."""
    user = payload.get("data", {}).get("user")
    if not user:
        raise ValueError(f"GitHub GraphQL payload missing user data for {username!r}")

    calendar = user["contributionsCollection"]["contributionCalendar"]
    total_contributions = int(calendar.get("totalContributions", 0))

    monthly_totals: dict[str, int] = defaultdict(int)
    active_days = 0
    for week in calendar.get("weeks", []):
        for day in week.get("contributionDays", []):
            date_str = str(day.get("date", ""))
            count = int(day.get("contributionCount", 0))
            if len(date_str) >= 7:
                monthly_totals[date_str[:7]] += count
            if count > 0:
                active_days += 1

    sorted_keys = sorted(monthly_totals.keys())[-12:]
    monthly_contributions = [
        {"key": k, "label": _month_label(k), "count": monthly_totals[k]}
        for k in sorted_keys
    ]

    if monthly_contributions:
        peak = max(monthly_contributions, key=lambda item: (item["count"], item["key"]))
        peak_month = dict(peak)
    else:
        peak_month = {"key": "", "label": "—", "count": 0}

    lang_bytes: dict[str, int] = defaultdict(int)
    public_projects = 0
    excluded_name = username.lower()

    for repo in user.get("repositories", {}).get("nodes", []) or []:
        if not repo:
            continue
        if repo.get("isPrivate", False) or repo.get("isFork", False):
            continue
        name = str(repo.get("name", ""))
        if name.lower() == excluded_name:
            continue
        public_projects += 1
        for edge in repo.get("languages", {}).get("edges", []) or []:
            size = int(edge.get("size", 0))
            lang_name = str((edge.get("node") or {}).get("name", "")).strip()
            if size > 0 and lang_name:
                lang_bytes[lang_name] += size

    total_bytes = sum(lang_bytes.values())
    ranked = sorted(lang_bytes.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    languages = [
        {
            "name": name,
            "bytes": size,
            "percent": round((size / total_bytes) * 100.0, 1) if total_bytes > 0 else 0.0,
        }
        for name, size in ranked
    ]

    stamp = synced_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return {
        "username": username,
        "synced_date": stamp,
        "total_contributions": total_contributions,
        "active_days": active_days,
        "public_projects": public_projects,
        "peak_month": peak_month,
        "monthly_contributions": monthly_contributions,
        "languages": languages,
    }


def fetch_live_stats(token: str, username: str = DEFAULT_USERNAME, timeout: int = 20) -> dict[str, Any]:
    """Query GitHub GraphQL API for public telemetry and return aggregated stats."""
    if not token:
        raise ValueError("GITHUB_TOKEN is required to fetch live telemetry")

    body = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        GITHUB_GRAPHQL_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{username}-profile-generator/1.0",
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


def save_stats(stats: dict[str, Any], path: Path) -> None:
    """Persist telemetry snapshot as formatted JSON with trailing LF newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8", newline="\n")


def load_cached_stats(path: Path) -> dict[str, Any]:
    """Load cached telemetry snapshot from JSON."""
    return json.loads(path.read_text(encoding="utf-8"))

"""Render 52 weeks of GitHub contributions as a standalone animated SVG."""

import argparse
import json
import os
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from string import Template
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
QUERY = """
query Activity($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    login
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch_user(login, start, end):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN to read the GitHub GraphQL API.")
    variables = {"login": login, "from": f"{start}T00:00:00Z", "to": f"{end}T23:59:59Z"}
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise ValueError(result["errors"][0]["message"])
    user = result["data"]["user"]
    if user is None:
        raise ValueError(f"No GitHub user found for {login}")
    return user


def render(user, start, end):
    days = {}
    calendar = user["contributionsCollection"]["contributionCalendar"]
    for week in calendar["weeks"]:
        for entry in week["contributionDays"]:
            days[date.fromisoformat(entry["date"])] = entry["contributionCount"]
    # Requiring every day prevents a partial API response from looking like zero activity.
    counts = [days[start + timedelta(days=i)] for i in range((end - start).days + 1)]
    weeks = [sum(counts[i:i + 7]) for i in range(0, len(counts), 7)]
    peak = max(weeks)
    # A readable upper tick, with a nonzero scale for an empty calendar.
    step = 10 ** max(0, len(str(peak)) - 2)
    ceiling = max(2 * step, ((peak + 2 * step - 1) // (2 * step)) * 2 * step)
    points = [(364 + 550 * i / 51, 224 - 105 * value / ceiling) for i, value in enumerate(weeks)]
    trace = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    guides = []
    for i in range(5):
        x = 364 + i * 137.5
        guides.append(f'<path d="M{x:g} 119V224"/>')
    for y in (119, 171.5, 224):
        guides.append(f'<path d="M364 {y:g}H914"/>')
    markers = []
    # Mark the most recent peak if several weeks have the same count.
    if peak:
        peak_index = max(i for i, value in enumerate(weeks) if value == peak)
        x, y = points[peak_index]
        markers.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#c0d94d" stroke="#282b23" stroke-width="2"/>')
    values = {
        "login": escape(user["login"]),
        "start": start.isoformat(),
        "end": end.isoformat(),
        "total": f"{sum(counts):,}",
        "active": sum(count > 0 for count in counts),
        "repos": user["repositories"]["totalCount"],
        "peak": peak,
        "ceiling": ceiling,
        "mid": ceiling // 2,
        "guides": "\n".join(guides),
        "trace": trace,
        "peak_marker": "".join(markers),
        "first_week": (start + timedelta(days=6)).strftime("%m.%d"),
        "last_week": end.strftime("%m.%d"),
    }
    return Template((ROOT / "card.svg.tmpl").read_text()).substitute(values)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("login")
    parser.add_argument("--output", type=Path, default=ROOT / "activity.svg")
    args = parser.parse_args()
    end = datetime.now(timezone.utc).date() - timedelta(days=1)
    start = end - timedelta(days=363)
    svg = render(fetch_user(args.login, start, end), start, end)
    args.output.write_text(svg, encoding="utf-8")

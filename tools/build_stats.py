"""Builds assets/stats.svg from the GitHub contribution calendar.

Run locally:   GITHUB_TOKEN=$(gh auth token) python tools/build_stats.py
In CI:         the stats workflow runs it daily with the workflow token.
"""
import json
import os
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_assets import (GLOW, GLOW_FILTERS, NEBULA, SURFACE, TURQ, VIOLET, VOID,  # noqa: E402
                          VOID2, W, doc, neon, write)

USER = os.environ.get("STATS_USER", "DenizYag")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""


def fetch():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(f"GraphQL error: {data['errors'][0].get('message')}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def streaks(days):
    counts = {date.fromisoformat(d["date"]): d["contributionCount"] for d in days}
    longest = run = 0
    for day in sorted(counts):
        run = run + 1 if counts[day] else 0
        longest = max(longest, run)
    day = max(counts)
    if not counts[day]:          # today without activity does not break the streak yet
        day -= timedelta(days=1)
    current = 0
    while counts.get(day):
        current += 1
        day -= timedelta(days=1)
    return current, longest


LEVEL = {  # contributionLevel -> radius, colour, opacity, glow
    "NONE": (1.1, SURFACE, 1, False),
    "FIRST_QUARTILE": (1.6, VIOLET, .75, False),
    "SECOND_QUARTILE": (2.1, VIOLET, 1, False),
    "THIRD_QUARTILE": (2.5, NEBULA, 1, True),
    "FOURTH_QUARTILE": (2.9, GLOW, 1, True),
}


def render(cal):
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    current, longest = streaks(days)

    H, pad_x, top = 196, 44, 34
    step = (W - 2 * pad_x) / max(1, len(weeks) - 1)
    dots = []
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            wd = (date.fromisoformat(d["date"]).weekday() + 1) % 7  # Sunday first, like GitHub
            x, y = pad_x + wi * step, top + wd * 13
            r, col, op, glow = LEVEL[d["contributionLevel"]]
            if glow:
                dots.append(f'<circle cx="{x:.1f}" cy="{y}" r="{r * 2:.1f}" fill="{VIOLET}" opacity=".5" '
                            'filter="url(#soft)"/>')
            dots.append(f'<circle cx="{x:.1f}" cy="{y}" r="{r}" fill="{col}" opacity="{op}"/>')

    figures = [(cal["totalContributions"], "contributions, last year"),
               (current, "day streak"), (longest, "longest streak")]
    stats = "".join(
        neon(f'<text x="{W * (2 * i + 1) / 6:.0f}" y="{H - 28}" text-anchor="middle" fill="{TURQ}">'
             f'<tspan class="s" font-size="27" font-weight="400">{n}</tspan>'
             f'<tspan class="m" dx="10" font-size="13" letter-spacing=".5" opacity=".8">{label}</tspan></text>')
        for i, (n, label) in enumerate(figures)
    )
    defs = GLOW_FILTERS + (
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VOID}"/>'
        f'<stop offset="1" stop-color="{VOID2}"/></linearGradient>'
    )
    body = (f'<rect width="{W}" height="{H}" rx="14" fill="url(#sky)"/>'
            f'<rect x="{pad_x}" y="{H - 62}" width="{W - 2 * pad_x}" height="1" fill="{SURFACE}"/>'
            + "".join(dots) + stats)
    write("stats.svg", doc(W, H, body, f"{cal['totalContributions']} contributions in the last year, "
                                       f"current streak {current} days, longest streak {longest} days", defs))


if __name__ == "__main__":
    render(fetch())

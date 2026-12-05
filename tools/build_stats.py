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
from build_assets import (GLOW, GLOW_FILTERS, NEBULA, ROW_H, SURFACE, TURQ, VIOLET,  # noqa: E402
                          VOID, VOID2, W, doc, neon, panel, panel_defs, write)
import math  # noqa: E402

USER = os.environ.get("STATS_USER", "DenizYag")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""


def fetch(query=QUERY):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(f"GraphQL error: {data['errors'][0].get('message')}")
    return data["data"]["user"]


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
    write("activity.svg", doc(W, H, body, f"{cal['totalContributions']} contributions in the last year, "
                                       f"current streak {current} days, longest streak {longest} days", defs))


LANG_QUERY = """query($login:String!){user(login:$login){repositories(first:100,ownerAffiliations:OWNER,isFork:false){
  nodes{languages(first:20){edges{size node{name}}}}}}}"""
NOT_LANGUAGES = {"HTML", "CSS", "SCSS", "Batchfile", "Shell", "PowerShell", "Dockerfile", "Makefile", "Hack"}


def languages(user, top=4):
    """Top languages by code volume across own repositories. Bars are log-scaled, so one huge
    repository does not flatten everything else to nothing."""
    total = {}
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in NOT_LANGUAGES:
                total[name] = total.get(name, 0) + e["size"]
    ranked = sorted(total.items(), key=lambda kv: -kv[1])[:top]
    w = 420
    peak = math.log10(ranked[0][1])
    rows = []
    for i, (name, size) in enumerate(ranked):
        y = 50 + i * 19
        frac = max(.08, (math.log10(size) - 2) / (peak - 2))
        bar_w = (w - 150 - 26) * frac
        rows.append(
            neon(f'<text x="26" y="{y}" class="m" font-size="13" fill="{TURQ}">{name.lower()}</text>')
            + f'<rect x="150" y="{y - 6}" width="{w - 176}" height="4" rx="2" fill="{SURFACE}"/>'
            + f'<rect x="150" y="{y - 6}" width="{bar_w:.1f}" height="4" rx="2" fill="url(#bar)"/>'
        )
    defs = panel_defs() + (f'<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{VIOLET}"/>'
                           f'<stop offset="1" stop-color="{GLOW}"/></linearGradient>')
    head = (f'<text x="26" y="26" class="m" font-size="10.5" letter-spacing="2" fill="{TURQ}" opacity=".65">'
            "languages</text>")
    write("languages.svg", doc(w, ROW_H, panel(w) + head + "".join(rows),
                               "Most used languages: " + ", ".join(n for n, _ in ranked), defs))


if __name__ == "__main__":
    render(fetch()["contributionsCollection"]["contributionCalendar"])
    if os.environ.get("STATS_LANGS", "1") == "1":   # CI without a personal token cannot see private repos
        languages(fetch(LANG_QUERY))

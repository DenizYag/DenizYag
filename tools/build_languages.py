"""Builds assets/languages-row.svg: most used languages across own repositories.

Run locally:   GITHUB_TOKEN=$(gh auth token) python tools/build_languages.py
In CI the workflow runs it only when the STATS_TOKEN secret exists, because the
default workflow token cannot see private repositories.
"""
import json
import math
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_assets import GLOW, GLOW_FILTERS, SURFACE, TURQ, VIOLET, VOID2, W, doc, neon, write  # noqa: E402

USER = os.environ.get("STATS_USER", "DenizYag")
QUERY = """query($login:String!){user(login:$login){repositories(first:100,ownerAffiliations:OWNER,isFork:false){
  nodes{languages(first:20){edges{size node{name}}}}}}}"""
NOT_LANGUAGES = {"HTML", "CSS", "SCSS", "Batchfile", "Shell", "PowerShell", "Dockerfile", "Makefile", "Hack"}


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
    return data["data"]["user"]["repositories"]["nodes"]


def render(repos, top=4):
    """Bars are log-scaled, so one huge repository does not flatten everything else to nothing."""
    total = {}
    for repo in repos:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in NOT_LANGUAGES:
                total[name] = total.get(name, 0) + e["size"]
    ranked = sorted(total.items(), key=lambda kv: -kv[1])[:top]
    peak = math.log10(ranked[0][1])

    h, pad, gap = 96, 36, 36
    col_w = (W - 2 * pad - gap * (len(ranked) - 1)) / len(ranked)
    parts = [f'<rect x=".75" y=".75" width="{W - 1.5}" height="{h - 1.5}" rx="14" fill="{VOID2}" '
             f'stroke="{SURFACE}" stroke-width="1.5"/>',
             f'<rect x=".75" y=".75" width="{W - 1.5}" height="{h - 1.5}" rx="14" fill="url(#wash)"/>']
    for i, (name, size) in enumerate(ranked):
        x = pad + i * (col_w + gap)
        frac = max(.08, (math.log10(size) - 2) / (peak - 2))
        parts.append(neon(f'<text x="{x:.1f}" y="44" class="m" font-size="17" letter-spacing="1" '
                          f'fill="{TURQ}">{name.lower()}</text>'))
        parts.append(f'<rect x="{x:.1f}" y="60" width="{col_w:.1f}" height="4" rx="2" fill="{SURFACE}"/>')
        parts.append(f'<rect x="{x:.1f}" y="60" width="{col_w * frac:.1f}" height="4" rx="2" fill="url(#bar)"/>')
    defs = GLOW_FILTERS + (
        f'<radialGradient id="wash" cx="0" cy="0" r="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{VIOLET}"/>'
        f'<stop offset="1" stop-color="{GLOW}"/></linearGradient>'
    )
    write("languages-row.svg", doc(W, h, "".join(parts),
                                   "Most used languages: " + ", ".join(n for n, _ in ranked), defs))


if __name__ == "__main__":
    render(fetch())

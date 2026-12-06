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


MIN_BYTES = 2_000   # a language needs at least this much code to show up
MAX_LANGS = 8       # hard cap, so the panel never turns into a wall
PER_ROW = 4         # more than this wraps into another row; the panel grows downwards


def render(repos, name="languages-row.svg"):
    """Shows every language with real code in it, so the panel follows whatever is current.

    Percentages weight every repository equally: each repo's code mix counts once, then the
    mixes are averaged. Raw bytes would let one large repository read as ~100 % of everything."""
    total, share = {}, {}
    for repo in repos:
        sizes = {e["node"]["name"]: e["size"] for e in repo["languages"]["edges"]
                 if e["node"]["name"] not in NOT_LANGUAGES}
        repo_sum = sum(sizes.values())
        if not repo_sum:
            continue
        for lang, size in sizes.items():
            total[lang] = total.get(lang, 0) + size
            share[lang] = share.get(lang, 0) + size / repo_sum
    norm = sum(share.values())
    ranked = [(lang, share[lang] / norm * 100) for lang in sorted(share, key=lambda k: -share[k])
              if total[lang] >= MIN_BYTES][:MAX_LANGS]
    if not ranked:
        sys.exit("no languages found")
    peak = ranked[0][1]

    cols = min(len(ranked), PER_ROW)
    rows = math.ceil(len(ranked) / PER_ROW)
    pad, gap, row_h = 36, 36, 52
    h = 96 + (rows - 1) * row_h
    col_w = (W - 2 * pad - gap * (cols - 1)) / cols
    parts = [f'<rect x=".75" y=".75" width="{W - 1.5}" height="{h - 1.5}" rx="14" fill="{VOID2}" '
             f'stroke="{SURFACE}" stroke-width="1.5"/>',
             f'<rect x=".75" y=".75" width="{W - 1.5}" height="{h - 1.5}" rx="14" fill="url(#wash)"/>']
    for i, (lang, pct) in enumerate(ranked):
        r, c = divmod(i, PER_ROW)
        in_row = min(PER_ROW, len(ranked) - r * PER_ROW)
        offset = (cols - in_row) * (col_w + gap) / 2          # centre a shorter last row
        x = pad + offset + c * (col_w + gap)
        y = 44 + r * row_h
        label = "<1%" if pct < 1 else f"{pct:.0f}%"
        parts.append(neon(f'<text x="{x:.1f}" y="{y}" class="m" font-size="17" letter-spacing="1" '
                          f'fill="{TURQ}">{lang.lower()}</text>'))
        parts.append(f'<text x="{x + col_w:.1f}" y="{y}" class="m" font-size="13" text-anchor="end" '
                     f'fill="{TURQ}" opacity=".6">{label.replace("<", "&lt;")}</text>')
        parts.append(f'<rect x="{x:.1f}" y="{y + 16}" width="{col_w:.1f}" height="4" rx="2" fill="{SURFACE}"/>')
        parts.append(f'<rect x="{x:.1f}" y="{y + 16}" width="{max(4, col_w * pct / peak):.1f}" height="4" rx="2" '
                     'fill="url(#bar)"/>')
    defs = GLOW_FILTERS + (
        f'<radialGradient id="wash" cx="0" cy="0" r="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{VIOLET}"/>'
        f'<stop offset="1" stop-color="{GLOW}"/></linearGradient>'
    )
    write(name, doc(W, h, "".join(parts), "Most used languages: " + ", ".join(f"{n} {'under 1' if p < 1 else round(p)}%" for n, p in ranked), defs))


if __name__ == "__main__":
    render(fetch())

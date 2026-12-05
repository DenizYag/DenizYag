"""Generates every SVG in assets/ from code: one palette, one type system.

Run:  python tools/build_assets.py
Only the standard library is used. Output is deterministic (fixed seeds).
"""
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

# --- palette (nothing outside this list is ever drawn) ---------------------
VOID = "#07060D"
VOID2 = "#0B0914"
SURFACE = "#141026"
VIOLET = "#7C3AED"
NEBULA = "#9D4EDD"
GLOW = "#C084FC"
STAR = "#E2E8F0"
SLATE = "#64748B"
TURQ = "#2DE2E6"       # neon text accent
TURQ_DEEP = "#0E7C86"  # same accent, readable on white

W = 840  # GitHub's README column
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'SF Mono','Cascadia Mono',Menlo,Consolas,monospace"

STYLE = (
    "<style>"
    f".s{{font-family:{SANS}}}.m{{font-family:{MONO}}}"
    ".tw{animation:tw 7s ease-in-out infinite}"
    "@keyframes tw{0%,100%{opacity:.35}50%{opacity:1}}"
    "@media (prefers-reduced-motion:reduce){.tw{animation:none}}"
    "</style>"
)


def doc(w, h, body, title, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{title}"><title>{title}</title>{STYLE}<defs>{defs}</defs>{body}</svg>\n'
    )


def write(name, content):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"{name:20} {len(content.encode()) / 1024:5.1f} KB")


GLOW_FILTERS = (
    '<filter id="soft" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>'
    '<filter id="neon" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="2.4"/></filter>'
    '<filter id="halo" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>'
)


def sparkle(x, y, r, color, cls="", delay=0.0):
    """Four-point star with a soft glow."""
    k = r * 0.18
    d = (f"M{x} {y - r}Q{x + k} {y - k} {x + r} {y}Q{x + k} {y + k} {x} {y + r}"
         f"Q{x - k} {y + k} {x - r} {y}Q{x - k} {y - k} {x} {y - r}Z")
    attrs = f' class="{cls}" style="animation-delay:-{delay:.1f}s"' if cls else ""
    return (f'<g{attrs}><circle cx="{x}" cy="{y}" r="{r * 0.9:.1f}" fill="{GLOW}" opacity=".35" filter="url(#soft)"/>'
            f'<path d="{d}" fill="{color}"/></g>')


# --- hero ------------------------------------------------------------------
NEBULA_LAYERS = [  # base frequency, seed, alpha gain, alpha offset, colour
    ("0.0045 0.009", 7, 2.6, -0.95, VIOLET),
    ("0.007 0.013", 3, 3.4, -1.75, NEBULA),
    ("0.011 0.02", 9, 4.2, -2.75, GLOW),
]


CROP_Y, CROP_H = 30, 200  # the scene is drawn 300 tall; this band of it is shown


def hero():
    H = 300
    rng = random.Random(11)
    defs = GLOW_FILTERS + (
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{VOID}"/><stop offset="1" stop-color="{VOID2}"/></linearGradient>'
        # nebula: fractal noise thresholded into alpha, clipped by the soft shape it is applied to
        + "".join(
            f'<filter id="n{i}" x="0" y="0" width="100%" height="100%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{bf}" numOctaves="5" seed="{seed}" result="t"/>'
            f'<feColorMatrix in="t" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  {a} 0 0 0 {b}" result="a"/>'
            f'<feFlood flood-color="{col}"/><feComposite in2="a" operator="in"/>'
            f'<feComposite in2="SourceGraphic" operator="in"/></filter>'
            for i, (bf, seed, a, b, col) in enumerate(NEBULA_LAYERS)
        )
        + '<radialGradient id="band" cx=".5" cy=".5" r=".5">'
        '<stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".7"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="core" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{VIOLET}" stop-opacity=".30"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="pDark" cx=".35" cy=".3" r=".8">'
        f'<stop offset="0" stop-color="{SURFACE}"/><stop offset="1" stop-color="{VOID}"/></radialGradient>'
        f'<linearGradient id="pLit" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset=".35" stop-color="{VIOLET}"/><stop offset=".75" stop-color="{NEBULA}"/>'
        f'<stop offset="1" stop-color="{GLOW}"/></linearGradient>'
        '<mask id="crescent"><circle cx="640" cy="104" r="30" fill="#fff"/>'
        '<circle cx="635" cy="99" r="30" fill="#000"/></mask>'
        f'<linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="{GLOW}"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="frame"><rect y="{CROP_Y}" width="{W}" height="{CROP_H}" rx="14"/></clipPath>'
    )

    band = '<ellipse cx="0" cy="0" rx="330" ry="95" fill="url(#band)"/>'
    nebula = (
        '<g transform="translate(470 190) rotate(-18)">'
        '<ellipse cx="0" cy="0" rx="360" ry="120" fill="url(#core)"/>'
        f'<g filter="url(#n0)">{band}</g>'
        f'<g filter="url(#n1)" opacity=".9">{band}</g>'
        '<g filter="url(#n2)" opacity=".8"><ellipse cx="20" cy="0" rx="220" ry="60" fill="url(#band)"/></g>'
        "</g>"
    )

    stars = []
    for _ in range(55):
        x, y = rng.uniform(4, W - 4), rng.uniform(4, H - 4)
        r = rng.choice([0.6, 0.7, 0.8, 1.0, 1.2])
        col, op = rng.choices([(STAR, rng.uniform(.5, .95)), (SLATE, .9), (GLOW, .8)], [4, 5, 2])[0]
        stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" opacity="{op:.2f}"/>')
    sparkles = "".join(
        sparkle(x, y, r, STAR, "tw", i * 1.9)
        for i, (x, y, r) in enumerate([(212, 70, 6), (786, 236, 4), (96, 214, 3)])
    )

    # eclipsed planet: dark disc, thin lit rim, corona glow
    planet = (
        f'<circle cx="640" cy="104" r="44" fill="{VIOLET}" opacity=".45" filter="url(#halo)"/>'
        f'<circle cx="640" cy="104" r="31" fill="none" stroke="{GLOW}" stroke-width="2" opacity=".9" '
        'filter="url(#soft)"/>'
        '<circle cx="640" cy="104" r="30" fill="url(#pLit)" mask="url(#crescent)"/>'
        f'<circle cx="637" cy="101" r="29.4" fill="{VOID}"/>'
    )

    body = (f'<g transform="translate(0 -{CROP_Y})"><g clip-path="url(#frame)">'
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
            f'{nebula}{"".join(stars)}{sparkles}{planet}</g></g>')
    write("banner.svg", doc(W, CROP_H, body, "Dark violet nebula with an eclipsed planet", defs))


# --- shared pieces ---------------------------------------------------------
def neon(text, glow=True):
    """Text with a soft blurred copy behind it, so it reads like a neon tube."""
    return (f'<g filter="url(#neon)" opacity=".7">{text}</g>' if glow else "") + text


ROW_H = 120  # links and languages share this height so they line up in one row


def panel(w, h=ROW_H):
    return (f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{VOID2}" '
            f'stroke="{SURFACE}" stroke-width="1.5"/>'
            f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="url(#wash)"/>')


def panel_defs():
    return GLOW_FILTERS + (
        f'<radialGradient id="wash" cx="0" cy="0" r="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>'
    )


# --- links -----------------------------------------------------------------
ICONS = {
    "mail": '<rect x="-15" y="-11" width="30" height="22" rx="4"/><path d="M-13 -8l13 10 13-10"/>',
    "linkedin": '<rect x="-14" y="-14" width="28" height="28" rx="6"/>'
                '<path d="M-7 -1v9M-7 -6.5v.01M-1.5 8v-9M-1.5 3c0-3 2.2-4.5 4.4-4.5s3.6 1.4 3.6 4.2V8"/>',
}


def link_card(name, icon, label, detail):
    w = 200
    body = (
        panel(w)
        + f'<g transform="translate({w / 2} 44)" fill="none" stroke="{GLOW}" stroke-width="1.8" '
          f'stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>'
        + neon(f'<text x="{w / 2}" y="86" class="s" font-size="17" letter-spacing="2" text-anchor="middle" '
               f'fill="{TURQ}">{label}</text>')
        + f'<text x="{w / 2}" y="104" class="m" font-size="10.5" text-anchor="middle" fill="{TURQ}" '
          f'opacity=".65">{detail}</text>'
    )
    write(name, doc(w, ROW_H, body, f"{label}: {detail}", panel_defs()))


if __name__ == "__main__":
    hero()
    link_card("link-mail-card.svg", "mail", "mail", "Deniz-Github@riseup.net")
    link_card("link-linkedin-card.svg", "linkedin", "linkedin", "in/yagbasan-deniz")

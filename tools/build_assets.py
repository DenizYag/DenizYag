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
        f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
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

    body = (f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="url(#sky)"/>'
            f'{nebula}{"".join(stars)}{sparkles}{planet}</g>')
    write("hero.svg", doc(W, H, body, "Dark violet nebula with an eclipsed planet", defs))


# --- dividers --------------------------------------------------------------
def line_defs():
    return GLOW_FILTERS + (
        f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{NEBULA}"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>'
        "</linearGradient>"
    )


def divider_end():
    h, c, y = 36, W / 2, 18
    ring = f'transform="rotate(-14 {c} {y})" fill="none" stroke="{SLATE}" stroke-width="1"'
    body = (
        f'<rect x="80" y="{y - .5}" width="{W - 160}" height="1" fill="url(#fade)" opacity=".6"/>'
        f'<circle cx="{c}" cy="{y}" r="10" fill="{VIOLET}" opacity=".45" filter="url(#soft)"/>'
        f'<path d="M{c - 16} {y} A16 4 0 0 1 {c + 16} {y}" {ring}/>'      # back half of the ring
        f'<circle cx="{c}" cy="{y}" r="6" fill="{NEBULA}"/>'
        f'<circle cx="{c + 1.6}" cy="{y + 1.6}" r="4" fill="{GLOW}" opacity=".7"/>'
        f'<path d="M{c - 16} {y} A16 4 0 0 0 {c + 16} {y}" {ring}/>'      # front half
    )
    write("divider-end.svg", doc(W, h, body, "divider", line_defs()))


# --- selected work: one quiet line ---------------------------------------
def neon(text, glow=True):
    """Text with a soft blurred copy behind it, so it reads like a neon tube."""
    return (f'<g filter="url(#neon)" opacity=".7">{text}</g>' if glow else "") + text


def work(name, color, glow):
    w, h = 460, 48
    title = (f'<text x="36" y="30" class="s" font-size="21" font-weight="400" letter-spacing="3" '
             f'fill="{color}">alloy</text>')
    desc = (f'<text x="112" y="29" class="m" font-size="14" letter-spacing="1" fill="{color}" opacity=".8">'
            "local-first organizer · java</text>")
    body = sparkle(18, 24, 5, GLOW) + neon(title, glow) + neon(desc, glow)
    body = f'<g transform="translate(22 0)">{body}</g>'  # optically centre the line
    write(name, doc(w, h, body, "Alloy, a local-first organizer written in Java", GLOW_FILTERS))


# --- contact: icon only ----------------------------------------------------
ICONS = {
    "mail": '<rect x="-9" y="-6.5" width="18" height="13" rx="2.5"/><path d="M-8 -5l8 6 8-6"/>',
    "linkedin": '<path d="M-6 -1v8M-6 -6v.01M-1 7v-8M-1 3c0-3 2-4.5 4-4.5s3.5 1.3 3.5 4V7"/>',
}


def contact(name, icon):
    s = 44
    body = (
        f'<circle cx="22" cy="22" r="21.25" fill="{VOID2}" stroke="{SURFACE}" stroke-width="1.5"/>'
        f'<g transform="translate(22 22)" fill="none" stroke="{GLOW}" stroke-width="1.6" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>'
    )
    write(name, doc(s, s, body, icon))


if __name__ == "__main__":
    hero()
    divider_end()
    work("work.svg", TURQ, True)
    work("work-light.svg", TURQ_DEEP, False)
    contact("link-mail.svg", "mail")
    contact("link-linkedin.svg", "linkedin")

"""Shared drawing helpers: outlined type, isometric blocks, logos, SVG shell.

Text is converted to outlines because GitHub serves README images without web
fonts. Everything moves with CSS only, so it stops for visitors who have asked
their system to reduce motion.
"""
import random
import re
from pathlib import Path

import uharfbuzz as hb

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
FACE = hb.Face(hb.Blob.from_file_path(str(HERE / "font/Anybody.ttf")))

INK, MUTED, DEEP, WHITE = "#F4F2FF", "#A9B4D6", "#12102B", "#FFFFFF"
NIGHT0, NIGHT1, NIGHT2 = "#03050F", "#080C24", "#101B42"
TEAL, VIOLET, PINK, GOLD = "#4FF0D8", "#9D8CFF", "#FF6FA8", "#FFC654"
# top, side-left, side-right
CORAL = ("#FF8272", "#DB5C50", "#B8443C")
SAFFRON = ("#FFC654", "#DE9F2C", "#B87E1C")
AQUA = ("#43CDB9", "#23A494", "#178275")
IRIS = ("#9A97FF", "#716DE0", "#5550BD")

KX, KY = 0.866, 0.43  # isometric projection, slightly flattened


def n(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ---------------------------------------------------------------- type
def text(s, x, y, size, fill, wght=500, wdth=100, anchor="start", extra=""):
    font = hb.Font(FACE)
    font.set_variations({"wght": wght, "wdth": wdth})
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    k = size / FACE.upem
    total = sum(p.x_advance for p in buf.glyph_positions) * k
    cx = x - {"start": 0, "middle": total / 2, "end": total}[anchor]
    d = []
    fn = hb.DrawFuncs()
    X = lambda v: n(cx + v * k)
    Y = lambda v: n(y - v * k)
    fn.set_move_to_func(lambda a, b, _: d.append(f"M{X(a)} {Y(b)}"))
    fn.set_line_to_func(lambda a, b, _: d.append(f"L{X(a)} {Y(b)}"))
    fn.set_quadratic_to_func(lambda a, b, c, e, _: d.append(f"Q{X(a)} {Y(b)} {X(c)} {Y(e)}"))
    fn.set_cubic_to_func(lambda a, b, c, e, f, g, _: d.append(f"C{X(a)} {Y(b)} {X(c)} {Y(e)} {X(f)} {Y(g)}"))
    fn.set_close_path_func(lambda _: d.append("Z"))
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        font.draw_glyph(info.codepoint, fn, None)
        cx += pos.x_advance * k
    return f'<path fill="{fill}" {extra} d="{"".join(d)}"/>', total


def T(*a, **k):
    return text(*a, **k)[0]


# ---------------------------------------------------------------- isometric
def iso(x, y, z=0):
    return (x - y) * KX, (x + y) * KY - z


def flat(content, cls=""):
    """Lay flat artwork, drawn in ordinary x/y, onto the ground plane."""
    return f'<g transform="matrix({KX} {KY} {-KX} {KY} 0 0)">{content}</g>'


def poly(pts, fill, extra=""):
    return f'<path fill="{fill}" {extra} d="M{"L".join(n(a) + " " + n(b) for a, b in pts)}Z"/>'


def box(x, y, z, w, d, h, c, cls=""):
    """Solid block with its back corner at x,y and base at z."""
    top = [iso(x, y, z + h), iso(x + w, y, z + h), iso(x + w, y + d, z + h), iso(x, y + d, z + h)]
    left = [iso(x, y + d, z + h), iso(x + w, y + d, z + h), iso(x + w, y + d, z), iso(x, y + d, z)]
    right = [iso(x + w, y, z + h), iso(x + w, y + d, z + h), iso(x + w, y + d, z), iso(x + w, y, z)]
    j = 'stroke-linejoin="round"'
    return (poly(left, c[1], f'class="{cls}b" {j}' if cls else j)
            + poly(right, c[2], f'class="{cls}c" {j}' if cls else j)
            + poly(top, c[0], f'class="{cls}a" {j}' if cls else j))


def plate(s, c, t=16, r=26):
    """Rounded slab, centred on 0,0, with its top face at z=0."""
    h = s / 2
    rr = f'<rect x="{-h}" y="{-h}" width="{s}" height="{s}" rx="{r}"'
    # Leftmost / rightmost points of a rounded square under this projection.
    e = (h - r) * 2 * KX + r * KX * 2 ** .5
    side = f"M{n(-e)} 0V{t}H0V0Z"
    front = f"M0 0V{t}H{n(e)}V0Z"
    return (f'<path fill="{c[1]}" d="{side}"/><path fill="{c[2]}" d="{front}"/>'
            f'<g transform="translate(0 {t})">{flat(rr + f""" fill="{c[1]}"/>""")}</g>'
            + flat(rr + f' fill="{c[0]}"/>')), e



# ---------------------------------------------------------------- extras
def letters(s, x, y, size, fill, wght, wdth, attr):
    """One path per letter, so each can animate. attr(i) returns its attributes."""
    out = ""
    for i, ch in enumerate(s):
        w = text(s[:i], 0, 0, size, fill, wght, wdth)[1] if i else 0
        if ch != " ":
            out += T(ch, x + w, y, size, fill, wght, wdth, extra=attr(i))
    return out


def logo(name, x, y, size, uid):
    """A real product logo, inlined with its ids namespaced."""
    s = (HERE / "logos" / f"{name}.svg").read_text()
    s = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<title>.*?</title>", "", s, flags=re.S)
    box = re.search(r'viewBox="([^"]+)"', s)[1]
    inner = re.search(r"<svg[^>]*>(.*)</svg>", s, re.S)[1]
    for i in set(re.findall(r'\bid="([^"]+)"', inner)):
        inner = inner.replace(f'id="{i}"', f'id="{uid}{i}"').replace(f"url(#{i})", f"url(#{uid}{i})").replace(f'"#{i}"', f'"#{uid}{i}"')
    if name == "prisma":
        inner = inner.replace("#2d3748", WHITE)
    if name == "pnpm":
        inner = inner.replace("#4c4c4c", "#E4E4EE")
    fill = {"express": WHITE, "three": WHITE, "vercel": WHITE, "langchain": "#7FC8FF", "gemini": "#8E9BFF", "claude": "#D97757"}.get(name, "")
    if name == "three":
        inner = re.sub(r'style="[^"]*"', "", inner).replace('color="#000"', "")
    f = f' fill="{fill}"' if fill else ""
    return f'<svg x="{n(x - size / 2)}" y="{n(y - size / 2)}" width="{n(size)}" height="{n(size)}" viewBox="{box}"{f}>{inner}</svg>'


def stars(w, h, count, seed):
    r = random.Random(seed)
    return "".join(
        f'<circle class="tw" style="animation-delay:-{r.uniform(0, 6):.1f}s;animation-duration:{r.uniform(2.4, 6):.1f}s" '
        f'cx="{r.uniform(0, w):.0f}" cy="{r.uniform(0, h):.0f}" r="{r.choice([.8, 1, 1.2, 1.7])}" fill="{r.choice([WHITE, WHITE, "#CFE8FF", "#FFE9C9"])}"/>'
        for _ in range(count))


BASE_CSS = "@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}.tw{animation:tw 4s ease-in-out infinite}"


def panel(w, h, title, css, body, defs="", seed=1, star_count=40, bg=None):
    """A night-sky panel with rounded corners. Reads the same on light and dark pages."""
    bg = bg or f'<rect width="{w}" height="{h}" fill="url(#night)"/>' + stars(w, h, star_count, seed)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{title}</title><style>{BASE_CSS}{css}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
            f'<defs><linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT0}"/><stop offset=".6" stop-color="{NIGHT1}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient>'
            f'<clipPath id="card"><rect width="{w}" height="{h}" rx="22"/></clipPath>{defs}</defs>'
            f'<g clip-path="url(#card)">{bg}{body}</g></svg>\n')

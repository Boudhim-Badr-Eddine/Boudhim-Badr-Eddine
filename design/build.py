# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz"]
# ///
"""Draws every SVG in assets/. Run with: uv run design/build.py

Text is converted to outlines because GitHub serves README images without
access to web fonts. Animation is CSS only, and stops for visitors who have
asked their system to reduce motion.
"""
from pathlib import Path
import uharfbuzz as hb

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
FACE = hb.Face(hb.Blob.from_file_path(str(HERE / "font/Anybody.ttf")))

THEMES = {
    "dark": dict(ink="#F3F1FF", muted="#A3ABC2", line="#3B4358", old="#7E879F"),
    "light": dict(ink="#191731", muted="#555C75", line="#C5CAD8", old="#7A8197"),
}
# top, side-left, side-right. One colour per layer, used the same way everywhere.
CORAL = ("#FF8272", "#DB5C50", "#B8443C")
SAFFRON = ("#FFC654", "#DE9F2C", "#B87E1C")
AQUA = ("#43CDB9", "#23A494", "#178275")
IRIS = ("#9A97FF", "#716DE0", "#5550BD")
DEEP = "#1E1A3A"  # drawing colour on top of plates
WHITE = "#FFFFFF"

KX, KY = 0.866, 0.43  # isometric projection, slightly flattened


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if "." in f"{v:.1f}" else f"{v:.1f}"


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
            f'<g transform="translate(0 {t})">{flat(rr + f""" fill="url(#s{c[0][1:]})"/>""")}</g>'
            + flat(rr + f' fill="{c[0]}"/>')), e


def side_gradient(c):
    # In plate space the left/right halves split along the x=y diagonal.
    return (f'<linearGradient id="s{c[0][1:]}" x1="0" y1="1" x2="1" y2="0">'
            f'<stop offset=".5" stop-color="{c[1]}"/><stop offset=".5" stop-color="{c[2]}"/></linearGradient>')


def svg(w, h, title, css, body, colours=(), top=0):
    defs = "".join(side_gradient(c) for c in colours)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {top} {w} {h - top}" width="{w}" height="{h - top}" role="img">'
            f"<title>{title}</title><style>{css}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
            f"<defs>{defs}</defs>{body}</svg>\n")


# ---------------------------------------------------------------- hero
def art_interface(s):
    h = s / 2 - 20
    w = h * 2
    dots = "".join(f'<circle cx="{-h + 14 + i * 13}" cy="{-h + 13}" r="4" fill="{DEEP}" opacity=".55"/>' for i in range(3))
    return flat(
        f'<rect x="{-h}" y="{-h}" width="{w}" height="{w}" rx="12" fill="{WHITE}" opacity=".94"/>'
        f'<path d="M{-h} {-h + 27}H{h}" stroke="{DEEP}" stroke-opacity=".16" stroke-width="2"/>{dots}'
        f'<rect x="{-h + 14}" y="{-h + 42}" width="{w * .5}" height="16" rx="5" fill="{DEEP}"/>'
        f'<rect x="{-h + 14}" y="{-h + 66}" width="{w * .36}" height="8" rx="4" fill="{DEEP}" opacity=".3"/>'
        f'<rect class="cta" x="{-h + 14}" y="{-h + 88}" width="52" height="20" rx="10" fill="{CORAL[0]}"/>'
        f'<rect x="{h - 62}" y="{-h + 42}" width="48" height="66" rx="8" fill="{IRIS[0]}"/>'
        f'<rect x="{-h + 14}" y="{h - 50}" width="40" height="36" rx="7" fill="{SAFFRON[0]}"/>'
        f'<rect x="{-h + 62}" y="{h - 50}" width="40" height="36" rx="7" fill="{AQUA[0]}"/>'
        f'<rect x="{-h + 110}" y="{h - 50}" width="{w - 124}" height="36" rx="7" fill="{DEEP}" opacity=".12"/>')


def art_logic(s):
    h = s / 2 - 22
    out = ""
    for i, (a, b) in enumerate([(0, 1), (1, 0), (2, 3), (3, 2), (4, 4)]):
        ya, yb = -h + a * h / 2, -h + b * h / 2
        p = f"M{-h} {ya}C0 {ya} 0 {yb} {h} {yb}"
        out += (f'<path d="{p}" fill="none" stroke="{DEEP}" stroke-opacity=".28" stroke-width="5"/>'
                f'<path class="flow" style="animation-delay:-{i * .7:.1f}s" d="{p}" fill="none" stroke="{DEEP}" stroke-width="5" stroke-linecap="round" stroke-dasharray="26 74" pathLength="100"/>'
                f'<circle cx="{-h}" cy="{ya}" r="8" fill="{DEEP}"/><circle cx="{h}" cy="{yb}" r="8" fill="{WHITE}"/>')
    return flat(out)


def art_data(s):
    h, k = s / 2 - 20, 6
    c = 2 * h / k
    lit = {(5, 1): 0, (2, 5): 1, (4, 4): 2, (5, 3): 3, (0, 5): 4, (3, 2): 5, (4, 5): 1.5}
    out = ""
    for i in range(k):
        for j in range(k):
            base = f'x="{n(-h + i * c + 3)}" y="{n(-h + j * c + 3)}" width="{n(c - 6)}" height="{n(c - 6)}" rx="5"'
            out += f'<rect {base} fill="{DEEP}" opacity=".2"/>'
            if (i, j) in lit:
                out += f'<rect class="cell" style="animation-delay:{lit[i, j]}s" {base} fill="{WHITE}"/>'
    return flat(out)


def art_model(s):
    h = s / 2 - 26
    cols = [[-.7, 0, .7], [-1, -.33, .33, 1], [-1, -.33, .33, 1], [-.5, .5]]
    xs = [-1, -.33, .33, 1]
    lines, nodes = "", ""
    for i, col in enumerate(cols):
        for a in col:
            if i < 3:
                for b in cols[i + 1]:
                    lines += f"M{n(xs[i] * h)} {n(a * h)}L{n(xs[i + 1] * h)} {n(b * h)}"
            nodes += f'<circle class="node" style="animation-delay:{i * .35:.2f}s" cx="{n(xs[i] * h)}" cy="{n(a * h)}" r="9" fill="{WHITE}"/>'
    return flat(f'<path d="{lines}" stroke="{DEEP}" stroke-opacity=".38" stroke-width="2.5"/>{nodes}')


LAYERS = [
    ("Interface", ["Next.js, React", "Tailwind, Three.js"], CORAL, art_interface),
    ("Logic", ["TypeScript, Python", "FastAPI, Express"], SAFFRON, art_logic),
    ("Data", ["Postgres, pgvector", "MongoDB, Redis"], AQUA, art_data),
    ("Model", ["Gemini, LangChain", "scikit-learn"], IRIS, art_model),
]
LOOP = 9  # seconds for one request to go down the stack and come back


def hero_css():
    css = (
        "@keyframes drop{from{transform:translateY(-90px);opacity:0}}"
        "@keyframes fade{from{opacity:0;transform:translateY(14px)}}"
        "@keyframes flow{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
        "@keyframes cell{0%,60%,100%{opacity:0}20%,35%{opacity:.95}}"
        "@keyframes node{0%,70%,100%{opacity:.55}25%{opacity:1}}"
        ".drop{animation:drop .9s cubic-bezier(.2,.9,.25,1) backwards}"
        ".fade{animation:fade .8s cubic-bezier(.2,.8,.2,1) backwards}"
        ".flow{animation:flow 3.5s linear infinite}"
        ".cell{animation:cell 6s ease-in-out infinite}"
        ".node{animation:node 3s ease-in-out infinite}"
        ".ring,.sig{opacity:0}"
        f".ring{{animation:{LOOP}s linear infinite}}.sig{{animation:{LOOP}s linear infinite}}")
    for i, amp in enumerate((-9, -3, 3, 9)):  # the stack breathes open and shut
        css += (f"@keyframes br{i}{{to{{transform:translateY({amp}px)}}}}"
                f".br{i}{{animation:br{i} 4.5s ease-in-out infinite alternate}}")
    step = 10  # percent of the loop per layer
    for i in range(4):
        hits = sorted({5 + i * step, 5 + (6 - i) * step})
        ks = "0%{opacity:0;transform:scale(.1)}"
        for h in hits:
            ks += f"{h}%{{opacity:0;transform:scale(.1)}}{h + 1}%{{opacity:.95;transform:scale(.25)}}{h + 9}%{{opacity:0;transform:scale(1)}}"
        css += f"@keyframes ring{i}{{{ks}100%{{opacity:0;transform:scale(.1)}}}}.ring{i}{{animation-name:ring{i}}}"
    return css, step


def stack(cx, top, size, gap, t, label):
    css, step = hero_css()
    body, e = "", 0
    f = size / 2 - 26  # the request passes near the front corner, where it can be seen
    fx, fy = iso(f, f)
    for i in reversed(range(4)):
        name, tools, c, art = LAYERS[i]
        y = top + i * gap
        slab, e = plate(size, c)
        ring = flat(f'<g transform="translate({f} {f})"><circle class="ring ring{i}" r="62" fill="none" stroke="{WHITE}" stroke-width="7"/></g>')
        # clip ring to plate
        clip = f'<clipPath id="k{i}"><rect x="{-size / 2}" y="{-size / 2}" width="{size}" height="{size}" rx="26" transform="matrix({KX} {KY} {-KX} {KY} 0 0)"/></clipPath>'
        body += (f'<g transform="translate({cx} {y})"><g class="drop" style="animation-delay:{(3 - i) * .16:.2f}s"><g class="br{i}">'
                 f'{slab}{art(size)}{clip}<g clip-path="url(#k{i})">{ring}</g></g></g></g>')
        if i:  # the signal in the gap above this plate, hidden behind the plate above it
            d0, d1 = 5 + (i - 1) * step, 5 + i * step
            u0, u1 = 5 + (6 - i) * step, 5 + (7 - i) * step
            css += (f"@keyframes sig{i}{{0%,{d0}%{{opacity:0;transform:translateY(-{gap}px)}}{d0 + .1}%{{opacity:1;transform:translateY(-{gap}px)}}"
                    f"{d1}%{{opacity:1;transform:none}}{d1 + .1}%,{u0 - .1}%{{opacity:0;transform:none}}{u0}%{{opacity:1;transform:none}}"
                    f"{u1}%{{opacity:1;transform:translateY(-{gap}px)}}{u1 + .1}%,100%{{opacity:0;transform:translateY(-{gap}px)}}}}.sig{i}{{animation-name:sig{i}}}")
            X, Y = cx + fx, y + fy
            body += (f'<path class="fade" style="animation-delay:.9s" d="M{n(X)} {n(Y - gap + 10)}V{n(Y)}" stroke="{t["muted"]}" stroke-width="2.5" stroke-dasharray="1 8" stroke-linecap="round"/>'
                     f'<circle class="sig sig{i}" cx="{n(X)}" cy="{n(Y)}" r="8" fill="{t["ink"]}"/>')
    for i, (name, tools, c, _) in enumerate(LAYERS):
        y = top + i * gap
        x0 = cx + e + 8
        x1 = x0 + label["lead"]
        ns, ts = label["name"], label["tool"]
        body += (f'<g class="fade" style="animation-delay:{.8 + i * .12:.2f}s"><g class="br{i}">'
                 f'<path d="M{n(x0)} {y}H{n(x1)}" stroke="{c[0]}" stroke-width="3" stroke-linecap="round"/>'
                 + T(name, x1 + 14, y + ns * .34, ns, t["ink"], 750, 110)
                 + "".join(T(l, x1 + 14, y + ns * .34 + ts * 1.4 * (k + 1), ts, t["muted"], 450, 95) for k, l in enumerate(tools))
                 + "</g></g>")
    return css, body


COPY = ["I build the whole stack, from the pixels", "to the model behind them. I vibe-code in", "whatever language fits, on the newest", "tools that hold up."]
TITLE = "Badr-Eddine Boudhim, full-stack developer"


def hero(t):
    css, art = stack(778, 116, 236, 138, t, dict(lead=26, name=27, tool=19.5))
    b = '<g class="fade">' + T("Badr-Eddine", 6, 226, 69, t["ink"], 850, 112) + T("Boudhim", 6, 298, 69, t["ink"], 850, 112) + "</g>"
    b += '<g class="fade" style="animation-delay:.15s">' + T("Full-stack developer", 7, 352, 31, t["ink"], 600, 105) + "</g>"
    b += '<g class="fade" style="animation-delay:.3s">' + "".join(T(l, 7, 402 + i * 33, 22.5, t["muted"], 450, 98) for i, l in enumerate(COPY)) + "</g>"
    return svg(1200, 670, TITLE, css, b + art, [l[2] for l in LAYERS])


def hero_mobile(t):
    css, art = stack(216, 540, 236, 138, t, dict(lead=22, name=34, tool=26))
    b = '<g class="fade">' + T("Badr-Eddine", 4, 78, 84, t["ink"], 850, 112) + T("Boudhim", 4, 164, 84, t["ink"], 850, 112) + "</g>"
    b += T("Full-stack developer", 6, 226, 38, t["ink"], 600, 105)
    b += "".join(T(l, 6, 278 + i * 39, 30, t["muted"], 450, 95) for i, l in enumerate(COPY))
    return svg(700, 1090, TITLE, css, b + art, [l[2] for l in LAYERS])


# ---------------------------------------------------------------- projects
def bounce(cls, px, dur):
    return f"@keyframes {cls}{{to{{transform:translateY({px}px)}}}}.{cls}{{animation:{cls} {dur}s ease-in-out infinite alternate}}"


def art_toyota():
    """A configurator: the car changes paint while the turntable turns."""
    paints = [CORAL, IRIS, AQUA, ("#F4F2FF", "#CFCBE8", "#ACA7CC")]
    css = "@keyframes spin{to{transform:rotate(360deg)}}.spin{animation:spin 24s linear infinite}"
    for face, idx in (("a", 0), ("b", 1), ("c", 2)):
        k = "".join(f"{i * 25}%,{i * 25 + 19}%{{fill:{p[idx]}}}" for i, p in enumerate(paints))
        css += f"@keyframes p{face}{{{k}100%{{fill:{paints[0][idx]}}}}}.p{face}{{animation:p{face} 14s ease-in-out infinite}}"
    table = flat(f'<circle r="92" fill="{DEEP}" opacity=".16"/><circle class="spin" r="82" fill="none" stroke="{DEEP}" stroke-width="5" stroke-dasharray="4 13.2" opacity=".6"/>')
    glass, dark = ("#3A3563", "#2B2750", "#221E42"), (DEEP, DEEP, DEEP)

    def wheel(x):
        a, b = iso(x, 31, 13)
        return f'<g transform="matrix({KX} {KY} 0 1 {n(a)} {n(b)})"><circle r="13" fill="{DEEP}"/><circle r="5.5" fill="#CFCBE8"/></g>'
    car = (box(-68, -30, 9, 136, 60, 22, CORAL, "p") + box(-46, -25, 31, 80, 50, 21, glass) + box(-40, -24, 52, 66, 48, 4, CORAL, "p")
           + wheel(-42) + wheel(42))
    hx = [iso(68.2, y, 25) for y in (-24, 13)]
    lamps = "".join(f'<path d="M{n(a)} {n(b)}l{n(-11 * KX)} {n(11 * KY)}" stroke="#FFF3C9" stroke-width="6" stroke-linecap="round"/>' for a, b in hx)
    return css, table + car + lamps


def art_minerva():
    """Notes floating at different heights, linked by meaning."""
    css = bounce("notes", -10, 3.4)
    css += "@keyframes link{to{stroke-dashoffset:-36}}.link{animation:link 2.4s linear infinite}"
    css += "@keyframes write{0%,8%{stroke-dashoffset:100}45%,100%{stroke-dashoffset:0}}.write{animation:write 7s ease-in-out infinite}"
    paper = ("#FFFFFF", "#D4D0EC", "#B5B0D6")

    def note(x, y, z, w, d, tag, delay):
        px, py = iso(x, y, z + 7)
        lines = "".join(
            f'<path class="write" style="animation-delay:{delay + i * .4:.1f}s" d="M12 {30 + i * 14}H{w - (14 if i != 2 else 34)}" pathLength="100" stroke-dasharray="100" stroke="{DEEP}" stroke-opacity=".45" stroke-width="5"/>'
            for i in range(int((d - 34) // 14)))
        return (box(x, y, z, w, d, 7, paper)
                + f'<g transform="translate({n(px)} {n(py)})">' + flat(f'<rect x="12" y="10" width="34" height="11" rx="5" fill="{tag}"/>' + lines) + "</g>")
    shadow = flat(f'<g fill="{DEEP}" opacity=".18"><rect x="-86" y="-70" width="78" height="78" rx="8"/><rect x="6" y="-84" width="78" height="78" rx="8"/><rect x="-24" y="16" width="92" height="66" rx="8"/></g>')
    a, b, c = iso(-28, -12, 29), iso(64, -26, 45), iso(50, 62, 23)
    wire = lambda p, q: f'<path class="link" d="M{n(p[0])} {n(p[1])}Q{n((p[0] + q[0]) / 2)} {n(min(p[1], q[1]) - 26)} {n(q[0])} {n(q[1])}" fill="none" stroke="{CORAL[1]}" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 11"/>'
    dots = "".join(f'<circle cx="{n(p[0])}" cy="{n(p[1])}" r="7.5" fill="{CORAL[1]}"/>' for p in (a, b, c))
    body = note(-86, -70, 22, 78, 78, CORAL[0], 0) + note(6, -84, 38, 78, 78, AQUA[0], 1.2) + note(-24, 16, 16, 92, 66, SAFFRON[0], 2.4)
    return css, f'{shadow}<g class="notes">{body}{wire(a, b)}{wire(b, c)}{wire(c, a)}{dots}</g>'


def art_nutri():
    """A capsule that opens to show the data it answers from."""
    css = ("@keyframes lid{0%,18%,88%,100%{transform:translateY(38px)}38%,68%{transform:none}}.lid{animation:lid 7s cubic-bezier(.6,0,.2,1) infinite}"
           "@keyframes bead{0%,24%,82%,100%{transform:translateY(34px)}42%,64%{transform:none}}.bead{animation:bead 7s cubic-bezier(.5,0,.2,1) infinite}")
    r, ry = 45, 21
    shadow = flat(f'<circle r="62" fill="{DEEP}" opacity=".18"/>')
    rim = f'<ellipse cy="-78" rx="{r}" ry="{ry}" fill="#8F89B8"/>'
    beads = ""
    for i, (x, y, c) in enumerate([(-20, -84, CORAL), (4, -78, IRIS), (24, -88, SAFFRON), (-7, -102, SAFFRON), (15, -112, CORAL), (-17, -118, IRIS)]):
        beads += f'<circle class="bead" style="animation-delay:{i * .05:.2f}s" cx="{x}" cy="{y}" r="10.5" fill="{c[0]}"/>'
    front = (f'<path fill="{WHITE}" d="M-{r} -78V-32A{r} 38 0 0 0 {r} -32V-78A{r} {ry} 0 0 1 -{r} -78Z"/>'
             f'<path fill="#CFCBE8" d="M12 -57.8V4.5A{r} 38 0 0 0 {r} -32V-78A{r} {ry} 0 0 1 12 -57.8Z"/>')
    lid = (f'<g class="lid"><path fill="{CORAL[0]}" d="M-{r} -122V-150A{r} 42 0 0 1 {r} -150V-122A{r} {ry} 0 0 1 -{r} -122Z"/>'
           f'<path fill="{CORAL[1]}" d="M12 {-122 + 20.2:.1f}V-190.5A{r} 42 0 0 1 {r} -150V-122A{r} {ry} 0 0 1 12 {-122 + 20.2:.1f}Z"/>'
           f'<path d="M-27 -132V-150Q-26 -166 -14 -173" fill="none" stroke="{WHITE}" stroke-opacity=".6" stroke-width="7" stroke-linecap="round"/></g>')
    return css, shadow + f'<g transform="translate(0 12)">{rim}{beads}{front}{lid}</g>'


def art_presence():
    """A camera frame that scans a face, then marks it present."""
    css = ("@keyframes scan{0%,100%{transform:translateY(0)}50%{transform:translateY(108px)}}.scan{animation:scan 4s ease-in-out infinite}"
           "@keyframes ok{0%,48%,97%,100%{transform:scale(0)}56%{transform:scale(1.15)}60%,92%{transform:none}}.ok{animation:ok 8s ease-out infinite}")
    w, h = 132, 148
    x0, y0 = iso(-66, 0, h + 4)
    d = 14
    c = ("#3A3563", "#2B2750", "#1B1736")
    screen = (f'<rect x="8" y="8" width="{w - 16}" height="{h - 16}" rx="8" fill="#F3F1FF"/>'
              f'<path d="M30 {h - 8}C30 98 102 98 102 {h - 8}Z" fill="{AQUA[0]}"/><rect x="56" y="82" width="20" height="28" rx="9" fill="#DB9C7E"/>'
              f'<ellipse cx="66" cy="66" rx="23" ry="28" fill="#F2B797"/><path d="M42 66C38 28 94 28 90 66C86 50 78 48 66 48S46 50 42 66Z" fill="{DEEP}"/>'
              f'<circle cx="57" cy="67" r="2.8" fill="{DEEP}"/><circle cx="75" cy="67" r="2.8" fill="{DEEP}"/><path d="M58 79Q66 85 74 79" fill="none" stroke="{DEEP}" stroke-width="2.8" stroke-linecap="round"/>'
              f'<path d="M30 44V30H44M88 30H102V44M102 92V106H88M44 106H30V92" fill="none" stroke="{CORAL[0]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<rect class="scan" x="16" y="18" width="{w - 32}" height="4" rx="2" fill="{CORAL[0]}"/>')
    ok = (f'<g transform="translate(110 18)"><g class="ok"><circle r="21" fill="{AQUA[1]}"/><path d="M-9 0L-3 7L10 -7" fill="none" stroke="{WHITE}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    shadow = flat(f'<rect x="-76" y="-22" width="152" height="54" rx="10" fill="{DEEP}" opacity=".2"/>')
    panel = box(-66, -d, 4, w, d, h, c)
    return css, shadow + box(-40, -22, 0, 80, 34, 5, c) + panel + f'<g transform="matrix({KX} {KY} 0 1 {n(x0)} {n(y0)})">{screen}{ok}</g>'


PROJECTS = {
    "toyota": ("Toyota AI platform", ["Pick a car by chatting, then paint it", "and spin it in 3D."], "Next.js 16, React Three Fiber, FastAPI", SAFFRON, art_toyota),
    "minerva": ("Minerva", ["Notes that link themselves by meaning,", "with an AI that has read them all."], "Next.js 16, pgvector, LangChain, Tiptap", IRIS, art_minerva),
    "nutrisense": ("NutriSense AI", ["A supplement catalogue you can question,", "answered from its own data."], "Next.js 16, Express, MongoDB, Gemini", AQUA, art_nutri),
    "presence": ("Smart Presence AI", ["Class attendance by face check-in,", "with liveness detection and QR backup."], "FastAPI, pgvector, InsightFace, Docker", CORAL, art_presence),
}


def project(t, key):
    name, desc, tools, c, art = PROJECTS[key]
    css, body = art()
    slab, _ = plate(236, c, 18)
    b = f'<g transform="translate(300 218)">{slab}{body}</g>'
    b += T(name, 300, 404, 37, t["ink"], 800, 110, "middle")
    b += "".join(T(l, 300, 444 + i * 32, 24, t["muted"], 450, 97, "middle") for i, l in enumerate(desc))
    b += T(tools, 300, 516, 21, t["ink"], 550, 97, "middle")
    # the first row holds the two shorter drawings, so trim the air above them
    return svg(600, 550, name, css, b, [c], 60 if key in ("toyota", "minerva") else 0)


# ---------------------------------------------------------------- swaps
SWAPS = [
    ("npm", "pnpm", "One store on disk, strict installs", CORAL),
    ("Pages Router", "App Router", "Server components by default", SAFFRON),
    ("Keyword search", "Embeddings", "Matches meaning, not spelling", AQUA),
    ("Spinners", "Streaming", "The answer appears as it is written", IRIS),
]


def swaps(t, mobile=False):
    W = 700 if mobile else 1200
    row, size = (138, 43) if mobile else (92, 42)
    css = ("@keyframes strike{0%,6%{transform:scaleX(0)}14%,92%{transform:none}97%,100%{transform:scaleX(0)}}"
           "@keyframes come{0%,11%{transform:translateX(-26px);opacity:0}20%,92%{transform:none;opacity:1}97%,100%{opacity:0;transform:none}}"
           "@keyframes push{0%,11%{transform:translateX(VARpx)}18%,92%{transform:none}97%,100%{transform:translateX(VARpx)}}"
           "@keyframes pop{0%,12%{transform:translateY(-46px);opacity:0}20%,92%{transform:none;opacity:1}97%,100%{transform:translateY(-46px);opacity:0}}"
           ".strike{animation:strike 12s cubic-bezier(.6,0,.2,1) infinite backwards;transform-box:fill-box;transform-origin:0 50%}"
           ".come{animation:come 12s cubic-bezier(.2,.8,.2,1) infinite backwards}"
           ".push{animation:push 12s cubic-bezier(.3,1.5,.5,1) infinite backwards}"
           ".pop{animation:pop 12s cubic-bezier(.3,1.5,.5,1) infinite backwards}")
    b = ""
    x_new = 335 if mobile else 380
    for i, (old, new, why, c) in enumerate(SWAPS):
        y = 58 + i * row
        dl = f'style="animation-delay:{i * .55:.2f}s"'
        old_size = size * (.84 if mobile else .88)
        o, w = text(old, 6, y, old_size, t["old"], 500, 96)
        b += o + f'<rect class="strike" {dl} x="0" y="{n(y - old_size * .3)}" width="{n(w + 12)}" height="5" rx="2.5" fill="{c[0]}"/>'
        if new == "pnpm":  # the p drops in and shoves npm along
            p, pw = text("p", x_new, y, size, t["ink"], 850, 112)
            css = css.replace("VAR", n(-pw))
            b += f'<g class="pop" {dl}>{p}</g><g class="push" {dl}>' + T("npm", x_new + pw, y, size, t["ink"], 850, 112) + "</g>"
        else:
            b += f'<g class="come" {dl}>' + T(new, x_new, y, size, t["ink"], 850, 112) + "</g>"
        if mobile:
            b += T(why, 6, y + 42, 27, t["muted"], 450, 97)
        else:
            b += T(why, 786, y - 6, 21.5, t["muted"], 450, 96)
        if i < 3:
            ly = y + (72 if mobile else 32)
            b += f'<path d="M0 {ly}H{W}" stroke="{t["line"]}" stroke-width="1.5"/>'
    return svg(W, 58 + row * 3 + (62 if mobile else 34), "Defaults I have replaced", css, b)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        files = {"hero": hero(t), "hero-mobile": hero_mobile(t), "swaps": swaps(t), "swaps-mobile": swaps(t, True)}
        files |= {f"project-{k}": project(t, k) for k in PROJECTS}
        for name, content in files.items():
            (OUT / f"{name}-{mode}.svg").write_text(content)
            print(f"{name}-{mode}.svg  {len(content) / 1024:.0f} KB")

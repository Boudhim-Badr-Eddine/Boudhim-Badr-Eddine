# /// script
# requires-python = ">=3.12"
# dependencies = ["uharfbuzz"]
# ///
"""Draws the still-data SVGs in assets/. Run with: uv run design/build.py

live.py draws the two panels that depend on contribution data.
"""
import math
import random

from kit import *


# ---------------------------------------------------------------- hero
def ridge(w, base, amp, seed, h, step=26):
    """Mountain outline from three octaves of value noise."""
    r = random.Random(seed)
    pts = []
    layers = [(step * 9, 1), (step * 4, .45), (step * 1.5, .2)]
    grids = [[r.random() for _ in range(int(w / s) + 3)] for s, _ in layers]
    x = 0
    while x <= w + step:
        v = 0
        for (s, k), g in zip(layers, grids):
            i, f = divmod(x / s, 1)
            v += k * (g[int(i)] * (1 - f) + g[int(i) + 1] * f)
        pts.append((x, base - amp * v / 1.65))
        x += step
    line = "L".join(f"{n(a)} {n(b)}" for a, b in pts)
    return f"M{line}", f"M0 {h}L{line}V{h}Z", pts


def aurora(w, y, colours, seed):
    """Curtains of soft light. Each ray rises and dims on its own clock, so the ribbon ripples."""
    r = random.Random(seed)
    out = ""
    for li, (colour, dy, height, dur) in enumerate(colours):
        count = int(w / 34)
        rays = ""
        for i in range(-2, count + 2):
            x = i * 34 + r.uniform(-8, 8)
            wave = math.sin(i * .34 + li * 1.9) * 34 + math.sin(i * .13 + li) * 26
            ry = height * r.uniform(.72, 1.15)
            rays += (f'<g class="ray" style="animation-duration:{dur}s;animation-delay:-{(i * .33) % dur:.1f}s">'
                     f'<ellipse class="glim" style="animation-delay:-{r.uniform(0, 7):.1f}s" cx="{n(x)}" cy="{n(y + dy + wave - ry * .55)}" rx="{n(r.uniform(52, 92))}" ry="{n(ry)}" fill="url(#ray{li})"/></g>')
        out += f'<g class="veil{li}">{rays}</g>'
    defs = "".join(
        f'<radialGradient id="ray{i}" cx=".5" cy=".5" r=".5" fx=".5" fy=".84"><stop offset="0" stop-color="{c[0]}" stop-opacity=".8"/>'
        f'<stop offset=".45" stop-color="{c[0]}" stop-opacity=".32"/><stop offset="1" stop-color="{c[0]}" stop-opacity="0"/></radialGradient>'
        for i, c in enumerate(colours))
    return out, defs


def coder(x, y, k=1.0):
    """Someone on the ridge, lit by a laptop."""
    return (f'<g transform="translate({x} {y}) scale({k})">'
            f'<ellipse class="lamp" cx="26" cy="-34" rx="92" ry="74" fill="url(#lamp)"/>'
            f'<path fill="#02030A" d="M-34 2C-36 -26 -28 -46 -12 -50C-2 -52 6 -46 8 -34L26 -20L24 -13L2 -20L4 -8H26C34 -8 36 2 28 3Z"/>'
            f'<circle cx="-4" cy="-66" r="14.5" fill="#02030A"/><path d="M-19 -68A15 15 0 0 1 11 -70" fill="none" stroke="#02030A" stroke-width="5"/><rect x="-21" y="-72" width="7" height="13" rx="3.5" fill="{VIOLET}"/>'
            f'<path d="M10 -64Q12 -58 8 -54" stroke="{TEAL}" stroke-width="2" fill="none" opacity=".8"/>'
            f'<path d="M20 -8H50L62 -38" fill="none" stroke="#0B1028" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path class="lamp" d="M51 -12L60 -35" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/></g>')


PHRASES = ["Full-stack developer", "I turn vibes into software", "Any language, latest tools", "pnpm install future"]


def phrases(x, y, size, slot=3.6):
    """Phrases take turns, landing letter by letter."""
    loop = slot * len(PHRASES)
    on = slot / loop * 100
    css = (f"@keyframes say{{0%{{opacity:0;transform:translateY(16px)}}{on * .07:.1f}%,{on * .84:.1f}%{{opacity:1;transform:none}}"
           f"{on * .92:.1f}%,100%{{opacity:0;transform:translateY(-14px)}}}}.say{{animation:say {loop}s cubic-bezier(.2,.8,.2,1) infinite backwards}}")
    out = ""
    for p, s in enumerate(PHRASES):
        colour = (TEAL, "#C9BFFF", GOLD, "#FF9CC2")[p]
        # only the first phrase is visible when motion is off
        still = "" if p == 0 else "opacity=\"0\" "
        out += letters(s, x, y, size, colour, 640, 104, lambda i: f'{still}class="say" style="animation-delay:{p * slot + i * .035:.2f}s"')
    return css, out


def hero(W, H, mobile):
    sky = int(H * (.5 if mobile else .53))
    veil, defs = aurora(W, sky - 60, [("#3E6BFF", 10, 190, 13), (VIOLET, -20, 210, 11), (PINK, 26, 120, 9), (TEAL, 0, 170, 8)], 5)
    far = ridge(W, sky + 84, 215, 4, H, 17)
    mid = ridge(W, sky + 116, 165, 11, H, 21)
    near = ridge(W, sky + 130, 60, 23, H, 40)
    css = ("@keyframes ray{from{transform:translateY(-22px)}to{transform:translateY(24px)}}.ray{animation:ray 8s ease-in-out infinite alternate}"
           "@keyframes glim{0%,100%{opacity:.35}50%{opacity:1}}.glim{animation:glim 7s ease-in-out infinite}"
           + "".join(f"@keyframes veil{i}{{to{{transform:translateX({d}px)}}}}.veil{i}{{animation:veil{i} {t}s ease-in-out infinite alternate}}" for i, (d, t) in enumerate([(70, 19), (-80, 16), (60, 23), (-50, 14)]))
           + "@keyframes shoot{0%{transform:none;opacity:0}1%{opacity:1}7%{transform:translate(-420px,190px);opacity:0}100%{transform:translate(-420px,190px);opacity:0}}.shoot{opacity:0;animation:shoot 11s ease-in infinite}"
           "@keyframes lamp{0%,100%{opacity:.75}40%{opacity:1}46%{opacity:.82}52%{opacity:1}}.lamp{animation:lamp 3.4s ease-in-out infinite}"
           "@keyframes rise{0%{opacity:0;transform:translate(0,0) scale(.5)}12%{opacity:1}70%{opacity:.8}100%{opacity:0;transform:translate(var(--x),-230px) scale(1.25) rotate(var(--r))}}.rise{opacity:0;animation:rise 7s ease-out infinite}"
           "@keyframes name{0%{opacity:0;transform:translateY(46px)}100%{opacity:1;transform:none}}.name{animation:name 1s cubic-bezier(.15,.9,.2,1) backwards}"
           "@keyframes sheen{0%,35%{transform:translateX(-500px)}75%,100%{transform:translateX(1500px)}}.sheen{animation:sheen 7s ease-in-out infinite}")
    # names
    if mobile:
        lines, size, x, y0 = ["Badr-Eddine", "Boudhim"], 76, 40, sky + 232
        cx, k = W * .74, 1.25
        ps, py = 37, y0 + 158
    else:
        lines, size, x, y0 = ["Badr-Eddine Boudhim"], 79, 56, sky + 196
        cx, k = W * .8, 1.15
        ps, py = 36, y0 + 58
    cy = min(p[1] for p in near[2] if abs(p[0] - cx) < 70) + 5
    big, clip, count = "", "", 0
    for i, line in enumerate(lines):
        y = y0 + i * size * 1.02
        big += letters(line, x, y, size, INK, 880, 112, lambda k_: f'class="name" style="animation-delay:{.25 + (count + k_) * .045:.2f}s"')
        clip += T(line, x, y, size, INK, 880, 112)
        count += len(line)
    pcss, ptxt = phrases(x + 3, py, ps)
    glyphs = ""
    r = random.Random(8)
    for i, g in enumerate(["</>", "{ }", "=>", "( )", "&&", "AI", "[ ]", "fn"]):
        glyphs += (f'<g class="rise" style="--x:{r.uniform(-150, 110):.0f}px;--r:{r.uniform(-30, 30):.0f}deg;animation-delay:{i * .88:.2f}s;transform-origin:{n(cx + 50)}px {n(cy - 50)}px">'
                   + T(g, cx + 50, cy - 46, 26, (TEAL, "#C9BFFF", GOLD, "#FF9CC2")[i % 4], 700, 110, "middle") + "</g>")
    defs += (f'<radialGradient id="lamp"><stop offset="0" stop-color="{TEAL}" stop-opacity=".55"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>'
             f'<linearGradient id="far" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#27407F"/><stop offset=".6" stop-color="#101A45"/></linearGradient>'
             f'<linearGradient id="mid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14214F"/><stop offset=".7" stop-color="#080D28"/></linearGradient>'
             f'<linearGradient id="near" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070A1F"/><stop offset="1" stop-color="#03040D"/></linearGradient>'
             f'<linearGradient id="trail"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="sheen"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/><stop offset=".35" stop-color="{TEAL}"/><stop offset=".65" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient>'
             f'<clipPath id="type">{clip}</clipPath>')
    shoot = "".join(f'<g transform="translate({n(W * a)} {b})"><g class="shoot" style="animation-delay:{d}s"><path d="M0 0L118 -53" stroke="url(#trail)" stroke-width="2.6" stroke-linecap="round"/></g></g>' for a, b, d in [(.92, 40, 1.5), (.55, 22, 6.2), (.78, 90, 9.4)])
    bg = f'<rect width="{W}" height="{H}" fill="url(#night)"/>' + stars(W, sky, 90 if not mobile else 70, 3)
    body = (f'{veil}{shoot}<path d="{far[1]}" fill="url(#far)"/><path d="{far[0]}" fill="none" stroke="#8FB6FF" stroke-opacity=".5" stroke-width="1.4"/>'
            f'<path d="{mid[1]}" fill="url(#mid)"/><path d="{mid[0]}" fill="none" stroke="{TEAL}" stroke-opacity=".28" stroke-width="1.4"/>{glyphs}'
            f'<path d="{near[1]}" fill="url(#near)"/>{coder(n(cx), n(cy), k)}{big}'
            f'<g clip-path="url(#type)"><rect class="sheen" x="-420" y="{y0 - 90}" width="420" height="{H}" fill="url(#sheen)"/></g>{ptxt}')
    return panel(W, H, "Badr-Eddine Boudhim, full-stack developer", css + pcss, body, defs, bg=bg)


# ---------------------------------------------------------------- about
def about(mobile):
    W, H = (700, 900) if mobile else (1200, 330)
    css = ("@keyframes lift{0%,100%{transform:translateY(var(--a))}50%{transform:translateY(var(--b))}}.lift{animation:lift 4s ease-in-out infinite}"
           "@keyframes eq{0%,100%{transform:scaleY(.22)}50%{transform:scaleY(1)}}.eq{animation:eq 1.6s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 50%}"
           "@keyframes pin{0%,14%{transform:translateY(-120px) rotate(-14deg);opacity:0}24%,90%{transform:none;opacity:1}96%,100%{transform:translateY(-120px);opacity:0}}"
           "@keyframes shove{0%,18%{transform:translateX(var(--s))}25%,90%{transform:none}96%,100%{transform:translateX(var(--s))}}"
           "@keyframes boom{0%,21%{transform:scale(.2);opacity:0}24%{opacity:1}36%,100%{transform:scale(1.7);opacity:0}}"
           ".pin{animation:pin 6s cubic-bezier(.3,1.5,.5,1) infinite backwards;transform-box:fill-box;transform-origin:50% 100%}.shove{animation:shove 6s cubic-bezier(.3,1.5,.5,1) infinite backwards}"
           ".boom{opacity:0;animation:boom 6s ease-out infinite;transform-box:fill-box;transform-origin:center}")
    items = [("Full-stack", "Pixels, APIs, data, AI."), ("Vibe coder", "Idea in. Product out."), ("Always latest", "Best tool, never the oldest.")]
    body = ""
    for i, (head, line) in enumerate(items):
        cx, top = (W / 2, i * 300) if mobile else (200 + i * 400, 14)
        a = f'<g transform="translate({n(cx)} {top + 112})">'
        if i == 0:
            for j, (c, lo, hi) in enumerate([(IRIS, 44, 58), (AQUA, 16, 20), (SAFFRON, -12, -18), (CORAL, -40, -56)]):
                a += f'<g class="lift" style="--a:{lo}px;--b:{hi}px" transform="translate(0 {lo})">{plate(92, c, 9, 16)[0]}</g>'
        elif i == 1:
            r = random.Random(2)
            for j in range(17):
                hh = 40 + 78 * math.exp(-((j - 8) / 4.6) ** 2) * r.uniform(.75, 1.1)
                a += f'<rect class="eq" style="animation-delay:-{r.uniform(0, 1.6):.2f}s;animation-duration:{r.uniform(1, 1.9):.2f}s" x="{(j - 8) * 13 - 4}" y="{n(-hh / 2)}" width="8" height="{n(hh)}" rx="4" fill="url(#eq)"/>'
            a += T("<", -140, 24, 74, "#C9BFFF", 760, 90, "middle") + T(">", 140, 24, 74, "#C9BFFF", 760, 90, "middle")
        else:
            size = 78
            pw, nw = text("p", 0, 0, size, INK, 880, 112)[1], text("npm", 0, 0, size, INK, 880, 112)[1]
            x = -(pw + nw) / 2
            a += (f'<circle class="boom" cx="{n(x + pw / 2)}" cy="0" r="46" fill="none" stroke="{GOLD}" stroke-width="5"/>'
                  f'<g class="pin">{T("p", x, 24, size, GOLD, 880, 112)}</g><g class="shove" style="--s:{n(-pw / 2)}px">{T("npm", x + pw, 24, size, INK, 880, 112)}</g>')
        body += a + "</g>" + T(head, cx, top + 236, 33 if not mobile else 40, INK, 820, 110, "middle") + T(line, cx, top + (272 if not mobile else 278), 22.5 if not mobile else 30, MUTED, 480, 98, "middle")
    defs = f'<linearGradient id="eq" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TEAL}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
    return panel(W, H, "Full-stack, vibe coder, always on the latest tools", css, body, defs, 12, 44)


# ---------------------------------------------------------------- stack
ORBITS = [["react", "typescript", "next", "python"],
          ["tailwind", "fastapi", "postgres", "three", "docker", "mongodb"],
          ["supabase", "pnpm", "redis", "gemini", "express", "prisma", "langchain", "sklearn"]]


def orbit(W, H, mobile):
    cx, cy = W / 2, H / 2
    radii = [(150, 78), (245, 190), (318, 318)] if mobile else [(225, 74), (385, 142), (535, 212)]
    durs, css, back, front, rings = [22, 34, 48], "", "", "", ""
    steps = 48
    uses = "".join(f'<symbol id="g-{name}" viewBox="-40 -40 80 80"><circle r="38" fill="#0D1433" stroke="#33427E" stroke-width="1.6"/>{logo(name, 0, 0, 44, name)}</symbol>' for ring in ORBITS for name in ring)
    for o, (ring, (rx, ry), dur) in enumerate(zip(ORBITS, radii, durs)):
        rot = 0 if mobile else (-7, 5, -4)[o]
        cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))

        def at(p):
            a = 2 * math.pi * p * (-1 if o == 1 else 1)
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            depth = math.sin(a)  # -1 behind the core, 1 in front
            return ex * cr - ey * sr, ex * sr + ey * cr, .8 + .24 * depth, depth
        rings += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({rot} {cx} {cy})" fill="none" stroke="url(#ring)" stroke-width="1.8"/><ellipse class="dash" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({rot} {cx} {cy})" fill="none" stroke="{(TEAL, VIOLET, PINK)[o]}" stroke-width="3" stroke-linecap="round" pathLength="100" stroke-dasharray="7 93" style="animation-duration:{dur / 2.4:.0f}s"/>'
        for side in "bf":
            ks = ""
            for i in range(steps + 1):
                x, y, s, d = at(i / steps)
                shown = (d < 0) == (side == "b")
                ks += f"{i / steps * 100:.2f}%{{transform:translate({n(x)}px,{n(y)}px) scale({s:.2f});opacity:{(.55 + .45 * (d + 1) if side == 'b' else 1) if shown else 0:.2f}}}"
            css += f"@keyframes o{o}{side}{{{ks}}}.o{o}{side}{{animation:o{o}{side} {dur}s linear infinite}}"
        for i, name in enumerate(ring):
            p = i / len(ring) + o * .06
            x, y, s, d = at(p)
            for side in "bf":
                vis = (d < 0) == (side == "b")
                g = (f'<g class="o{o}{side}" style="animation-delay:-{p * dur:.2f}s" transform="translate({n(x)} {n(y)}) scale({s:.2f})" opacity="{1 if vis else 0}">'
                     f'<use href="#g-{name}" x="-40" y="-40" width="80" height="80"/></g>')
                if side == "b":
                    back += g
                else:
                    front += g
    css += ("@keyframes dash{to{stroke-dashoffset:-100}}.dash{animation:dash 12s linear infinite}"
            "@keyframes pulse{0%,100%{transform:scale(1);opacity:.9}50%{transform:scale(1.14);opacity:1}}.pulse{animation:pulse 3.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
            "@keyframes wave{0%{transform:scale(.4);opacity:.9}100%{transform:scale(4.6);opacity:0}}.wave{opacity:0;animation:wave 6s ease-out infinite;transform-box:fill-box;transform-origin:center}")
    defs = (uses + f'<linearGradient id="ring"><stop offset="0" stop-color="{TEAL}" stop-opacity=".45"/><stop offset=".5" stop-color="{VIOLET}" stop-opacity=".18"/><stop offset="1" stop-color="{PINK}" stop-opacity=".45"/></linearGradient>'
            f'<radialGradient id="halo"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".6"/><stop offset=".5" stop-color="#3E6BFF" stop-opacity=".2"/><stop offset="1" stop-color="#3E6BFF" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="core" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#D9FFF7"/><stop offset=".35" stop-color="{TEAL}"/><stop offset=".7" stop-color="{VIOLET}"/><stop offset="1" stop-color="#3A2A8C"/></radialGradient>')
    waves = "".join(f'<circle class="wave" style="animation-delay:{d}s" cx="{cx}" cy="{cy}" r="58" fill="none" stroke="{VIOLET}" stroke-width="1.6"/>' for d in (0, 2, 4))
    core = f'<circle class="pulse" cx="{cx}" cy="{cy}" r="190" fill="url(#halo)"/>{waves}'
    ball = f'<circle cx="{cx}" cy="{cy}" r="56" fill="url(#core)"/>' + T("</>", cx, cy + 14, 41, DEEP, 850, 100, "middle")
    # nested groups: position the orbit system once, animate inside it
    g = lambda s: f'<g transform="translate({cx} {cy})">{s}</g>'
    return panel(W, H, "The technologies I work with, in orbit", css, core + rings + g(back) + ball + g(front), defs, 21, 90)


NAMES = dict(react="React", typescript="TypeScript", next="Next.js", python="Python", tailwind="Tailwind", fastapi="FastAPI", postgres="PostgreSQL", three="Three.js", docker="Docker",
             mongodb="MongoDB", supabase="Supabase", pnpm="pnpm", redis="Redis", gemini="Gemini", express="Express", prisma="Prisma", langchain="LangChain", sklearn="scikit-learn", node="Node.js", git="Git")
ROWS = [["next", "react", "typescript", "tailwind", "three", "node", "express", "pnpm", "git", "docker"],
        ["python", "fastapi", "postgres", "supabase", "prisma", "mongodb", "redis", "gemini", "langchain", "sklearn"]]


def marquee(W, k):
    """Two rows of logos and names, sliding past each other forever."""
    css, body, defs = "", "", ""
    for r, row in enumerate(ROWS):
        x, chips = 0, ""
        for name in row:
            label, tw = text(NAMES[name], 72 * k, 41 * k, 25 * k, INK, 620, 102)
            w = tw + 98 * k
            chips += f'<g transform="translate({n(x)} 0)"><rect width="{n(w)}" height="{n(64 * k)}" rx="{n(32 * k)}" fill="#0E1536" stroke="#2D3B74" stroke-width="1.5"/>{logo(name, 40 * k, 32 * k, 36 * k, "m" + name)}{label}</g>'
            x += w + 16 * k
        defs += f'<g id="row{r}">{chips}</g>'
        a, b = (0, -x) if r == 0 else (-x, 0)
        css += f"@keyframes row{r}{{from{{transform:translateX({n(a)}px)}}to{{transform:translateX({n(b)}px)}}}}.row{r}{{animation:row{r} {46 + r * 8}s linear infinite}}"
        body += f'<g transform="translate(0 {n((26 + r * 82) * k)})"><g class="row{r}">' + "".join(f'<use href="#row{r}" x="{n(i * x)}"/>' for i in range(3)) + "</g></g>"
    H = int(200 * k)
    defs += f'<linearGradient id="edge"><stop offset="0" stop-color="{NIGHT1}"/><stop offset=".1" stop-color="{NIGHT1}" stop-opacity="0"/><stop offset=".9" stop-color="{NIGHT1}" stop-opacity="0"/><stop offset="1" stop-color="{NIGHT1}"/></linearGradient>'
    bg = f'<rect width="{W}" height="{H}" fill="{NIGHT1}"/>'
    return panel(W, H, "Tools: " + ", ".join(NAMES[x] for r in ROWS for x in r), css, body + f'<rect width="{W}" height="{H}" fill="url(#edge)"/>', defs, bg=bg)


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
    "toyota": ("Toyota AI", ["Chat with it. Pick a car.", "Paint it in 3D."], ["next", "react", "three", "fastapi", "supabase", "gemini"], GOLD, art_toyota),
    "minerva": ("Minerva", ["Notes that find each other.", "AI that read them all."], ["next", "typescript", "prisma", "supabase", "langchain", "gemini"], VIOLET, art_minerva),
    "nutrisense": ("NutriSense AI", ["Ask your supplements", "anything."], ["next", "typescript", "tailwind", "express", "mongodb", "gemini"], TEAL, art_nutri),
}
GLASS = ("#182452", "#0E1638", "#0A102B")


def project(key, flip, mobile):
    name, desc, logos, glow, art = PROJECTS[key]
    W, H = (700, 760) if mobile else (1200, 400)
    css, scene = art()
    ax, ay, k = (350, 270, 1.5) if mobile else (900 if not flip else 300, 236, 1.42)
    tx = 48 if mobile else (70 if not flip else 610)
    ty = 512 if mobile else 128
    css += ("@keyframes edge{to{stroke-dashoffset:-100}}.edge{animation:edge 5s linear infinite}"
            "@keyframes beam{0%,100%{opacity:.35}50%{opacity:.8}}.beam{animation:beam 4s ease-in-out infinite}"
            "@keyframes mote{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-190px);opacity:0}}.mote{opacity:0;animation:mote 5s ease-out infinite}"
            "@keyframes hop{0%,72%,100%{transform:none}80%{transform:translateY(-13px)}88%{transform:none}93%{transform:translateY(-4px)}}.hop{animation:hop 5s ease-in-out infinite}")
    h = 118
    rim = flat(f'<rect x="{-h}" y="{-h}" width="236" height="236" rx="26" fill="none" stroke="{glow}" stroke-opacity=".5" stroke-width="2.5"/>'
               f'<rect class="edge" x="{-h}" y="{-h}" width="236" height="236" rx="26" fill="none" stroke="{glow}" stroke-width="6" stroke-linecap="round" pathLength="100" stroke-dasharray="14 36"/>')
    r = random.Random(key)
    motes = "".join(f'<circle class="mote" style="animation-delay:{r.uniform(0, 5):.1f}s" cx="{r.uniform(-170, 170):.0f}" cy="{r.uniform(-20, 50):.0f}" r="{r.choice([2, 3, 4])}" fill="{glow}"/>' for _ in range(16))
    if key == "nutrisense":
        ay, k = ay + 14, k * .9  # room for the lid when it opens
    body = (f'<g transform="translate({ax} {ay}) scale({k})"><ellipse class="beam" cx="0" cy="30" rx="270" ry="150" fill="url(#beam)"/>'
            f'{plate(236, GLASS, 16)[0]}{rim}{scene}{motes}</g>')
    ts, ds = (62, 35) if mobile else (60, 29)
    body += T(name, tx, ty, ts, INK, 880, 112)
    body += "".join(T(l, tx, ty + (54 if mobile else 52) + i * ds * 1.32, ds, MUTED, 480, 98) for i, l in enumerate(desc))
    for i, lg in enumerate(logos):
        s = 78 if mobile else 66
        lx, ly = tx + s / 2 + i * (s + 14), ty + (188 if mobile else 172)
        body += f'<g class="hop" style="animation-delay:{i * .16:.2f}s"><circle cx="{n(lx)}" cy="{n(ly)}" r="{s / 2}" fill="#0D1433" stroke="#33427E" stroke-width="1.6"/>{logo(lg, lx, ly, s * .56, "p" + lg)}</g>'
    defs = f'<radialGradient id="beam"><stop offset="0" stop-color="{glow}" stop-opacity=".5"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
    return panel(W, H, name, css, body, defs, len(key), 60)


if __name__ == "__main__":
    files = {"hero": hero(1200, 640, False), "hero-mobile": hero(700, 900, True), "about": about(False), "about-mobile": about(True),
             "orbit": orbit(1200, 560, False), "orbit-mobile": orbit(700, 760, True), "marquee": marquee(1200, 1), "marquee-mobile": marquee(700, 1.45)}
    for i, k in enumerate(PROJECTS):
        files |= {f"project-{k}": project(k, i % 2 == 1, False), f"project-{k}-mobile": project(k, False, True)}
    OUT.mkdir(exist_ok=True)
    for name, content in files.items():
        (OUT / f"{name}.svg").write_text(content)
        print(f"{name}.svg  {len(content) / 1024:.0f} KB")

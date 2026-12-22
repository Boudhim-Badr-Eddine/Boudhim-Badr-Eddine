# /// script
# requires-python = ">=3.12"
# dependencies = ["uharfbuzz", "pillow"]
# ///
"""Draws every panel of the profile into assets/. Run with: uv run design/build.py

One idea: a 1-bit desktop. Each section is an old window, and the only colour
is the aurora burning inside PROJECT.EXE, between the two hands.
"""
import random
import re
from pathlib import Path

import uharfbuzz as hb
from PIL import Image

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
BLACK, WHITE, CHROME, SHADE, DIM, AURORA = "#000", "#fff", "#c3c3c3", "#7b7b7b", "#a8a8a8", "#3fffe6"
FACES = {k: hb.Face(hb.Blob.from_file_path(str(HERE / "fonts" / f"{v}.ttf")))
         for k, v in dict(bold="Silkscreen-Bold", pixel="Silkscreen-Regular", term="VT323").items()}

# Motion comes in steps, never eased: this is an old machine.
CSS = ("@keyframes blink{50%{opacity:0}}.blink{animation:blink 1s step-end infinite}"
       "@keyframes type{from{transform:scaleX(0)}}.type{animation:type var(--d) steps(var(--n),end) var(--w) both;transform-box:fill-box;transform-origin:left}")


def n(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def text(s, x, y, size, fill=WHITE, face="term", anchor="start"):
    """Text as outlines, because GitHub serves README images without web fonts."""
    font = hb.Font(FACES[face])
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    k = size / FACES[face].upem
    width = sum(p.x_advance for p in buf.glyph_positions) * k
    cx = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
    d, fn = [], hb.DrawFuncs()
    X, Y = lambda v: n(cx + v * k), lambda v: n(y - v * k)
    fn.set_move_to_func(lambda a, b, _: d.append(f"M{X(a)} {Y(b)}"))
    fn.set_line_to_func(lambda a, b, _: d.append(f"L{X(a)} {Y(b)}"))
    fn.set_quadratic_to_func(lambda a, b, c, e, _: d.append(f"Q{X(a)} {Y(b)} {X(c)} {Y(e)}"))
    fn.set_close_path_func(lambda _: d.append("Z"))
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        font.draw_glyph(info.codepoint, fn, None)
        cx += pos.x_advance * k
    return f'<path fill="{fill}" d="{"".join(d)}"/>', width


def T(*a, **k):
    return text(*a, **k)[0]


def typed(s, x, y, size, when, fill=WHITE, face="term", anchor="start", speed=.05, uid=""):
    """A line that appears one character at a time, once."""
    path, w = text(s, x, y, size, fill, face, anchor)
    left = x - {"start": 0, "middle": w / 2, "end": w}[anchor]
    cid = f"t{uid}{abs(hash((n(x), n(y))))}"
    return (f'<clipPath id="{cid}"><rect class="type" style="--d:{len(s) * speed:.2f}s;--n:{len(s)};--w:{when}s" '
            f'x="{n(left)}" y="{n(y - size)}" width="{n(w + 4)}" height="{n(size * 1.5)}"/></clipPath><g clip-path="url(#{cid})">{path}</g>'), w


def bitmap(rows, x, y, k, fill=WHITE):
    """Lit pixels as one path. rows is a list of strings or of booleans."""
    d = ""
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            if row[i] in (True, "#"):
                run = i
                while run < len(row) and row[run] in (True, "#"):
                    run += 1
                d += f"M{n(x + i * k)} {n(y + j * k)}h{n((run - i) * k)}v{n(k)}h{n(-(run - i) * k)}z"
                i = run
            else:
                i += 1
    return f'<path fill="{fill}" d="{d}" shape-rendering="crispEdges"/>'


def button(x, y, s, glyph):
    b = (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{CHROME}"/>'
         f'<path d="M{x} {y + s}V{y}H{x + s}" stroke="{WHITE}" stroke-width="2" fill="none"/><path d="M{x} {y + s}H{x + s}V{y}" stroke="{SHADE}" stroke-width="2" fill="none"/>')
    art = dict(min=["", "", "", "", ".####.."], max=["#######", "#######", "#.....#", "#.....#", "#######"],
               close=["#....#", ".#..#.", "..##..", ".#..#.", "#....#"])[glyph]
    return b + bitmap(art, x + s * .2, y + s * .22, s / 11, BLACK)


def window(x, y, w, h, title, body, bar=40, fill=BLACK):
    s = bar - 14
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{CHROME}" stroke-width="5"/>'
           f'<g>{body}</g><rect x="{x}" y="{y}" width="{w}" height="{bar}" fill="{BLACK}" stroke="{CHROME}" stroke-width="5"/>'
           + T(title, x + 18, y + bar / 2 + s * .3, s * .8, WHITE, "bold"))
    for i, g in enumerate(["min", "max", "close"]):
        out += button(x + w - (3 - i) * (s + 4) - 6, y + 7, s, g)
    return out


def svg(w, h, title, body, css="", defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title>'
            f"<style>{CSS}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
            f'<defs>{defs}</defs><rect width="{w}" height="{h}" fill="{BLACK}"/>{body}</svg>\n')


def aurora(x, y, w, h):
    """The Aurora Veil sky (from awesome-github-profile), without its lettering."""
    s = (HERE / "aurora-veil.svg").read_text()
    inner = re.search(r"<svg[^>]*>(.*)</svg>", s, re.S)[1]
    inner = re.sub(r"<text.*?</text>", "", inner, flags=re.S)
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="200 0 800 400" preserveAspectRatio="xMidYMid slice">{inner}</svg>'


# ------------------------------------------------------------------ hero
def hero(mobile):
    W, H = (700, 800) if mobile else (1200, 640)
    g = Image.open(HERE / "hands.png").convert("1")
    k = 1200 / g.width
    rows = [[bool(g.getpixel((i, j))) for i in range(g.width)] for j in range(g.height)]
    cut = 166  # the column of empty space between the two fingertips
    left = [r[:cut] for r in rows]
    right = [r[cut:] for r in rows]
    ox, oy = (-250, 90) if mobile else (0, 20)
    wx, wy, ww, wh = (110, 70, 480, 340) if mobile else (392, 40, 430, 362)
    screen = aurora(wx, wy, ww, wh) + f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="{BLACK}" opacity=".28"/>'
    body = window(wx, wy, ww, wh, "PROJECT.EXE", screen)
    tip = (ox + 170.5 * k, oy + 50 * k)  # where the fingers almost meet
    spark = ["...#...", "...#...", ".......", "##.#.##", ".......", "...#...", "...#..."]
    body += (f'<g class="left">{bitmap(left, ox, oy, k)}</g><g class="right">{bitmap(right, ox + cut * k, oy, k)}</g>'
             f'<g class="spark">{bitmap(spark, tip[0] - 17.5, tip[1] - 17.5, 5)}</g>')
    r = random.Random(4)
    for i in range(46):  # loose pixels drifting up out of the dither
        s = r.choice([3.7, 3.7, 7.4])
        body += (f'<rect class="dust" style="animation-delay:-{r.uniform(0, 8):.1f}s;animation-duration:{r.uniform(5, 9):.1f}s" '
                 f'x="{r.randrange(20, W - 20)}" y="{r.randrange(int(H * .42), int(H * .66))}" width="{s}" height="{s}" fill="{WHITE}"/>')
    cx, y = W / 2, (545 if mobile else 505)
    if mobile:
        a, _ = typed("BADR-EDDINE", cx, y, 66, .4, face="bold", anchor="middle", speed=.09)
        b, w2 = typed("BOUDHIM", cx, y + 70, 66, 1.4, face="bold", anchor="middle", speed=.09)
        c, w3 = typed("> full-stack developer", cx, y + 135, 44, 2.3, anchor="middle")
        d, w4 = typed("> vibe coder", cx, y + 185, 44, 3.6, anchor="middle", fill=AURORA)
        body += a + b + c + d + f'<rect class="blink" x="{n(cx + w4 / 2 + 8)}" y="{y + 156}" width="18" height="34" fill="{AURORA}"/>'
    else:
        a, _ = typed("BADR-EDDINE BOUDHIM", cx, y + 2, 70, .4, face="bold", anchor="middle", speed=.08)
        b, w = typed("> full-stack developer  //  vibe coder", cx, y + 66, 40, 2.1, anchor="middle")
        body += a + b + f'<rect class="blink" x="{n(cx + w / 2 + 8)}" y="{y + 40}" width="16" height="30" fill="{AURORA}"/>'
        body += T("C:\\MOROCCO\\DEV", 28, H - 22, 24, SHADE) + T("v2026.12", W - 28, H - 22, 24, SHADE, anchor="end")
    css = ("@keyframes left{0%,100%{transform:none}45%,55%{transform:translate(11px,0)}}@keyframes right{0%,100%{transform:none}45%,55%{transform:translate(-11px,0)}}"
           ".left{animation:left 6s steps(9) infinite}.right{animation:right 6s steps(9) infinite}"
           "@keyframes spark{0%,40%,62%,100%{opacity:0}44%,52%{opacity:1}48%,57%{opacity:.25}}.spark{animation:spark 6s step-end infinite;opacity:0}"
           "@keyframes dust{0%{transform:none;opacity:0}12%{opacity:1}80%{opacity:.6}100%{transform:translateY(-210px);opacity:0}}.dust{opacity:0;animation:dust 7s steps(36) infinite}")
    return svg(W, H, "Badr-Eddine Boudhim, full-stack developer and vibe coder", body, css)


# ------------------------------------------------------------------ about
def about(mobile):
    W = 700 if mobile else 1200
    size, step = (36, 50) if mobile else (38, 52)
    lines = [("C:\\> whoami", SHADE), ("I build the whole thing: interface, API, database, AI.", WHITE),
             ("C:\\> cat method.txt", SHADE), ("Idea in. Product out. Any language.", WHITE),
             ("C:\\> which npm", SHADE), ("pnpm. Always the newest tool that holds up.", AURORA)]
    if mobile:
        lines = [lines[0], ("I build the whole thing:", WHITE), ("interface, API, database, AI.", WHITE), lines[2], ("Idea in. Product out.", WHITE),
                 ("Any language.", WHITE), lines[4], ("pnpm. Always the newest", AURORA), ("tool that holds up.", AURORA)]
    H = 96 + step * len(lines) + 24
    body, when = "", .3
    for i, (s, c) in enumerate(lines):
        t, w = typed(s, 44, 100 + i * step, size, round(when, 2), c, uid="a", speed=.03)
        body += t
        when += len(s) * .03 + .25
    body += f'<rect class="blink" x="{n(44 + w + 8)}" y="{100 + (len(lines) - 1) * step - 25}" width="15" height="29" fill="{AURORA}"/>'
    return svg(W, H, " ".join(s for s, _ in lines), window(8, 8, W - 16, H - 16, "ABOUT.TXT", body))


# ------------------------------------------------------------------ stack
TOOLS = [("nextdotjs", "Next.js"), ("react", "React"), ("typescript", "TypeScript"), ("tailwindcss", "Tailwind"), ("threedotjs", "Three.js"), ("nodedotjs", "Node.js"), ("pnpm", "pnpm"), ("git", "Git"),
         ("python", "Python"), ("fastapi", "FastAPI"), ("postgresql", "Postgres"), ("supabase", "Supabase"), ("prisma", "Prisma"), ("mongodb", "MongoDB"), ("redis", "Redis"), ("docker", "Docker")]


def logo(name, x, y, s, fill=WHITE):
    d = re.search(r'<path d="([^"]+)"', (HERE / "logos" / f"{name}.svg").read_text())[1]
    return f'<path transform="translate({n(x - s / 2)} {n(y - s / 2)}) scale({s / 24:.3f})" fill="{fill}" d="{d}"/>'


def stack(mobile):
    W, cols = (700, 4) if mobile else (1200, 8)
    rows = len(TOOLS) // cols
    cw, ch = (W - 60) / cols, 150
    H = 70 + rows * ch + 30
    body = ""
    for i, (key, name) in enumerate(TOOLS):
        x, y = 30 + (i % cols + .5) * cw, 70 + (i // cols) * ch
        # the selection box walks across the icons like someone clicking through them
        body += (f'<rect class="pick" style="animation-delay:{i * .5}s" x="{n(x - cw / 2 + 8)}" y="{y + 10}" width="{n(cw - 16)}" height="{ch - 16}" fill="{WHITE}"/>'
                 f'<g style="mix-blend-mode:difference">{logo(key, x, y + 62, 60)}{T(name, x, y + 128, 30 if mobile else 28, anchor="middle")}</g>')
    css = (f"@keyframes pick{{0%{{opacity:1}}{100 / len(TOOLS):.2f}%,100%{{opacity:0}}}}.pick{{opacity:0;animation:pick {len(TOOLS) * .5}s step-end infinite}}")
    return svg(W, H, "Stack: " + ", ".join(v for _, v in TOOLS), window(8, 8, W - 16, H - 16, "STACK.DLL", body), css)


# ------------------------------------------------------------------ projects
CAR = ["..........############..........", ".........#............#.........", "........#..####..####..#........", ".......#..#####..#####..#.......",
       "..#####..######..######..#####..", ".##............................#", "##..##....................##..##", "##............................##",
       "#####..####..........####..#####", ".###..######........######..###.", "......##..##........##..##......", "......######........######......", ".......####..........####......."]
GRAPH = ["..................###.", "..###............#####", ".#####...........#####", ".#####..........######", ".######........#..###.", "..###..##....##....#..", "...#......###......#..", "..#......#####....#...", "..#......#####....#...", "..#....########...#...", "..#..##...###..#..#...", ".###.............###..", "#####...........#####.", "#####...........#####.", "#####...........#####.", ".###.............###.."]
PILL = [".............###....", "...........#######..", "..........#########.", ".........##########.", "........############", ".......#############", "......##############", ".....#..###########.", "....#....##########.", "...#......########..", "..#........######...", ".#..........####....", ".#...........##.....", "#............#......", "#...........#.......", "#..........#........", ".#........#.........", ".#.......#..........", "..##...##...........", "....###............."]
PROJECTS = [("toyota", "TOYOTA.EXE", "TOYOTA AI", "Chat to find your car, then paint it in 3D.", "Next.js  React  Three.js  FastAPI  Gemini", CAR, "drive"),
            ("minerva", "MINERVA.EXE", "MINERVA", "Notes that link themselves by meaning.", "Next.js  Prisma  pgvector  LangChain  Gemini", GRAPH, "float"),
            ("nutrisense", "NUTRISENSE.EXE", "NUTRISENSE AI", "A supplement catalogue you can question.", "Next.js  Express  MongoDB  Gemini", PILL, "float")]


def project(p, flip, mobile):
    key, title, name, desc, tech, art, move = p
    W, H = (700, 560) if mobile else (1200, 330)
    k = 9 if mobile else 8
    aw, ah = len(art[0]) * k, len(art) * k
    cx = W / 2 if mobile else (W - 220 if not flip else 220)
    cy = 185 if mobile else 185
    body = f'<g class="{move}">{bitmap(art, cx - aw / 2, cy - ah / 2, k)}</g>'
    if move == "drive":
        body += "".join(f'<rect class="road" x="{n(cx - 170 + i * 68)}" y="{cy + ah / 2 + 14}" width="34" height="6" fill="{WHITE}"/>' for i in range(5))
    else:
        r = random.Random(key)
        body += "".join(f'<rect class="blink" style="animation-delay:-{r.random():.2f}s" x="{n(cx + r.choice([-1, 1]) * r.uniform(aw / 2 + 10, aw / 2 + 80))}" y="{n(cy + r.uniform(-ah / 2, ah / 2))}" width="8" height="8" fill="{AURORA}"/>' for _ in range(9))
    tx, ty = (W / 2, 340) if mobile else (60 if not flip else 440, 135)
    anchor = "middle" if mobile else "start"
    body += T(name, tx, ty, 54 if mobile else 60, WHITE, "bold", anchor)
    if mobile:
        words, lines = desc.split(), [""]
        for w_ in words:
            if len(lines[-1] + w_) > 30:
                lines.append("")
            lines[-1] += w_ + " "
        body += "".join(T(s.strip(), tx, ty + 52 + i * 40, 40, WHITE, "term", anchor) for i, s in enumerate(lines))
        body += T(tech, tx, 468, 28, DIM, anchor=anchor)
        bx, by = W / 2 - 100, 490
    else:
        body += T(desc, tx, ty + 56, 38) + T(tech, tx, ty + 96, 29, DIM)
        bx, by = tx, ty + 122
    body += (f'<rect x="{bx}" y="{by}" width="200" height="44" fill="{CHROME}"/><path d="M{bx} {by + 44}V{by}H{bx + 200}" stroke="{WHITE}" stroke-width="3" fill="none"/>'
             f'<path d="M{bx} {by + 44}H{bx + 200}V{by}" stroke="{SHADE}" stroke-width="3" fill="none"/>' + T("OPEN REPO", bx + 100, by + 29, 22, BLACK, "bold", "middle"))
    css = ("@keyframes float{50%{transform:translateY(-12px)}}.float{animation:float 2.4s steps(6) infinite}"
           "@keyframes drive{50%{transform:translateY(-4px)}}.drive{animation:drive .4s step-end infinite}"
           "@keyframes road{to{transform:translateX(-68px)}}.road{animation:road .6s steps(8) infinite}")
    return svg(W, H, f"{name}: {desc}", window(8, 8, W - 16, H - 16, title, body), css)


# ------------------------------------------------------------------ chrome
def titlebar(mobile):
    W, H = (700, 70) if mobile else (1200, 70)
    return svg(W, H, "SNAKE.EXE", window(8, 8, W - 16, H - 16, "SNAKE.EXE" if mobile else "SNAKE.EXE  -  eating my commits", "", bar=54))


def taskbar(mobile):
    W, H = (700, 66) if mobile else (1200, 66)
    body = (f'<rect width="{W}" height="{H}" fill="{CHROME}"/><path d="M0 2H{W}" stroke="{WHITE}" stroke-width="4"/>'
            f'<rect x="8" y="12" width="130" height="44" fill="{CHROME}" stroke="{BLACK}" stroke-width="2"/>' + T("START", 73, 42, 26, BLACK, "bold", "middle")
            + T("Thanks for visiting. Say hi on GitHub.", 162, 43, 24 if mobile else 34, BLACK)
            + f'<rect class="blink" x="{W - 40}" y="24" width="18" height="18" fill="{BLACK}"/>')
    return svg(W, H, "Thanks for visiting", body)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for suffix, m in (("", False), ("-mobile", True)):
        panels = {"hero": hero(m), "about": about(m), "stack": stack(m), "snake-bar": titlebar(m), "taskbar": taskbar(m)}
        panels |= {p[0]: project(p, i % 2 == 1, m) for i, p in enumerate(PROJECTS)}
        for name, content in panels.items():
            (OUT / f"{name}{suffix}.svg").write_text(content)

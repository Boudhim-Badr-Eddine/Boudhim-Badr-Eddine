# /// script
# requires-python = ">=3.12"
# dependencies = ["uharfbuzz"]
# ///
"""Draws every panel of the profile into assets/. Run with: uv run design/build.py

Each section has its own art direction and typeface: 1-bit desktop, printed
editorial, glass over aurora, race poster, star chart, wellness app, arcade.
"""
import base64
import math
import random
import re
from pathlib import Path

import uharfbuzz as hb

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
FACES = {p.stem: hb.Face(hb.Blob.from_file_path(str(p))) for p in (HERE / "fonts").glob("*.ttf")}


def n(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def text(s, x, y, size, fill, face, anchor="start", track=0, extra=""):
    """Text as outlines, because GitHub serves README images without web fonts."""
    font = hb.Font(FACES[face])
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"liga": not track})
    k = size / FACES[face].upem
    width = sum(p.x_advance * k + track for p in buf.glyph_positions) - track
    cx = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
    d, fn = [], hb.DrawFuncs()
    X, Y = lambda v: n(cx + v * k), lambda v: n(y - v * k)
    fn.set_move_to_func(lambda a, b, _: d.append(f"M{X(a)} {Y(b)}"))
    fn.set_line_to_func(lambda a, b, _: d.append(f"L{X(a)} {Y(b)}"))
    fn.set_quadratic_to_func(lambda a, b, c, e, _: d.append(f"Q{X(a)} {Y(b)} {X(c)} {Y(e)}"))
    fn.set_cubic_to_func(lambda a, b, c, e, f, g, _: d.append(f"C{X(a)} {Y(b)} {X(c)} {Y(e)} {X(f)} {Y(g)}"))
    fn.set_close_path_func(lambda _: d.append("Z"))
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        font.draw_glyph(info.codepoint, fn, None)
        cx += pos.x_advance * k + track
    return f'<path fill="{fill}" d="{"".join(d)}" {extra}/>', width


def T(*a, **k):
    return text(*a, **k)[0]


def svg(w, h, title, body, css="", defs="", radius=20):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title>'
            f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
            f'<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>{defs}</defs><g clip-path="url(#card)">{body}</g></svg>\n')


def logo(name, x, y, size):
    s = (HERE / "logos" / f"{name}.svg").read_text()
    box = re.search(r'viewBox="([^"]+)"', s)[1]
    inner = re.search(r"<svg[^>]*>(.*)</svg>", s, re.S)[1]
    for i in set(re.findall(r'\bid="([^"]+)"', inner)):
        inner = inner.replace(f'id="{i}"', f'id="{name}{i}"').replace(f"url(#{i})", f"url(#{name}{i})").replace(f'"#{i}"', f'"#{name}{i}"')
    fill = ""
    if name in ("express", "three"):
        fill, inner = ' fill="#fff"', re.sub(r'style="[^"]*"', "", inner).replace('color="#000"', "")
    inner = inner.replace("#2d3748", "#fff").replace("#4c4c4c", "#e8e8f0")
    return f'<svg x="{n(x - size / 2)}" y="{n(y - size / 2)}" width="{n(size)}" height="{n(size)}" viewBox="{box}"{fill}>{inner}</svg>'


# ------------------------------------------------ 1. hero: 1-bit desktop
def hero(mobile):
    art = base64.b64encode((HERE / "reference.png").read_bytes()).decode()
    vx, W, H = (230, 620, 640) if mobile else (0, 1080, 560)
    img = f'<image href="data:image/png;base64,{art}" width="1080" height="405"/>'
    body = f'<rect width="{W}" height="{H}" fill="#000"/><g transform="translate({-vx} 10)">{img}'
    # the two halves of the picture slide into view, then a spark jumps between the fingers
    body += '<rect width="4" height="405" fill="#000"/><rect class="wipeL" x="0" y="0" width="398" height="405" fill="#000"/><rect class="wipeR" x="733" y="0" width="347" height="405" fill="#000"/>'
    body += ('<g class="spark" fill="#fff"><path d="M553 190h5v10h-5zM553 222h5v10h-5zM532 208h11v5h-11zM568 208h11v5h-11zM541 195h6v6h-6zM565 195h6v6h-6zM541 218h6v6h-6zM565 218h6v6h-6z"/></g>'
             '<g class="mouse"><path d="M0 0v30l8 -7l6 13l7 -3l-6 -12h11z" fill="#fff" stroke="#000" stroke-width="2"/></g></g>')
    mid = W / 2
    if mobile:
        body += T("BADR-EDDINE", mid, 492, 58, "#fff", "pixel", "middle") + T("BOUDHIM", mid, 556, 58, "#fff", "pixel", "middle")
        body += T("FULL-STACK DEVELOPER", mid, 604, 26, "#bdbdbd", "pixel", "middle")
    else:
        body += T("BADR-EDDINE BOUDHIM", mid, 478, 46, "#fff", "pixel", "middle", track=2)
        body += T("FULL-STACK DEVELOPER  /  VIBE CODER", mid, 524, 19, "#9b9b9b", "pixel", "middle", track=4)
    css = ("@keyframes wipeL{to{transform:translateX(-400px)}}.wipeL{animation:wipeL 1.4s steps(22) .2s forwards}"
           "@keyframes wipeR{to{transform:translateX(350px)}}.wipeR{animation:wipeR 1.4s steps(20) .2s forwards}"
           "@media (prefers-reduced-motion:reduce){.wipeL,.wipeR{display:none}}"
           "@keyframes spark{0%,46%,70%,100%{opacity:0}50%,60%{opacity:1}55%,65%{opacity:.2}}.spark{opacity:0;animation:spark 6s step-end infinite}"
           "@keyframes mouse{0%,12%{transform:translate(690px,240px)}45%,70%{transform:translate(560px,216px)}95%,100%{transform:translate(690px,240px)}}"
           ".mouse{transform:translate(690px,240px);animation:mouse 6s steps(24) infinite}")
    return svg(W, H, "Badr-Eddine Boudhim, full-stack developer and vibe coder", body, css, radius=14)


# ------------------------------------------------ 2. about: printed editorial
PAPER, INK, RED = "#F2EDE3", "#171513", "#D9412B"
FACTS = [("Vibe coder", ["Idea in,", "product out."]), ("Any language", ["The right one", "for the job."]), ("pnpm over npm", ["The newest tool", "that holds up."])]


def about(mobile):
    W, H = (620, 760) if mobile else (1080, 470)
    x = 44 if mobile else 64
    body = f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
    body += T("ABOUT", x, 58, 15, INK, "grotesk", track=5) + T("MOROCCO", W - x, 58, 15, INK, "grotesk", "end", track=5) + f'<path d="M{x} 78H{W - x}" stroke="{INK}" stroke-width="1.5"/>'
    if mobile:
        body += T("I build the", x, 180, 92, INK, "serif") + T("whole thing.", x, 270, 92, INK, "serif")
        body += T("Interface, API,", x, 348, 58, RED, "serif-italic") + T("database, AI.", x, 406, 58, RED, "serif-italic")
        line = f"M{x} 292q120 -14 240 -4t150 -10"
    else:
        body += T("I build the whole thing.", x, 196, 100, INK, "serif") + T("Interface, API, database, AI.", x, 270, 60, RED, "serif-italic")
        line = "M462 218q120 -16 250 -5t190 -12"
    body += f'<path class="draw" d="{line}" fill="none" stroke="{RED}" stroke-width="5" stroke-linecap="round" pathLength="100"/>'
    for i, (head, lines) in enumerate(FACTS):
        if mobile:
            cx, cy = x, 470 + i * 96
            body += f'<path d="M{x} {cy - 26}H{W - x}" stroke="{INK}" stroke-opacity=".3"/>' + T(head, cx, cy + 14, 27, INK, "grotesk") + T(" ".join(lines), cx, cy + 50, 25, "#5c554d", "grotesk-medium")
        else:
            cx, cy = x + i * 328, 348
            body += (f'<path d="M{cx} {cy - 22}H{cx + 290}" stroke="{INK}" stroke-width="1.5"/>' + T(f"0{i + 1}", cx + 290, cy + 14, 16, RED, "grotesk", "end")
                     + T(head, cx, cy + 16, 26, INK, "grotesk") + "".join(T(s, cx, cy + 50 + j * 27, 21, "#5c554d", "grotesk-medium") for j, s in enumerate(lines)))
    css = "@keyframes draw{0%,8%{stroke-dashoffset:100}30%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:-100}}.draw{stroke-dasharray:100 100;animation:draw 7s cubic-bezier(.6,0,.2,1) infinite}"
    return svg(W, H, "I build the whole thing: interface, API, database, AI. Vibe coder. Any language. pnpm over npm.", body, css, radius=6)


# ------------------------------------------------ 3. stack: glass over aurora
TOOLS = [("next", "Next.js"), ("react", "React"), ("typescript", "TypeScript"), ("tailwind", "Tailwind"), ("three", "Three.js"), ("node", "Node.js"), ("pnpm", "pnpm"), ("git", "Git"),
         ("python", "Python"), ("fastapi", "FastAPI"), ("postgres", "Postgres"), ("supabase", "Supabase"), ("prisma", "Prisma"), ("mongodb", "MongoDB"), ("redis", "Redis"), ("docker", "Docker")]


def stack(mobile):
    W, cols = (620, 4) if mobile else (1080, 8)
    cw = (W - 56) / cols
    tile = cw - 16
    H = 112 + (len(TOOLS) // cols) * (tile + 52)
    sky = (HERE / "aurora-veil.svg").read_text()
    sky = re.sub(r"<text.*?</text>", "", re.search(r"<svg[^>]*>(.*)</svg>", sky, re.S)[1], flags=re.S)
    body = f'<svg width="{W}" height="{H}" viewBox="150 0 900 400" preserveAspectRatio="xMidYMid slice">{sky}</svg><rect width="{W}" height="{H}" fill="#050616" opacity=".48"/>'
    body += T("The toolkit", W / 2, 64, 34, "#fff", "grotesk", "middle")
    for i, (key, name) in enumerate(TOOLS):
        x, y = 28 + (i % cols + .5) * cw, 96 + (i // cols) * (tile + 52)
        cy = y + tile / 2
        body += (f'<g class="wave" style="animation-delay:{(i % cols) * .14 + (i // cols) * .3:.2f}s">'
                 f'<rect x="{n(x - tile / 2)}" y="{n(y)}" width="{n(tile)}" height="{n(tile)}" rx="{n(tile * .24)}" fill="#0b0f26" fill-opacity=".62" stroke="#fff" stroke-opacity=".22"/>'
                 f'<path d="M{n(x - tile / 2 + tile * .24)} {n(y + 1)}h{n(tile * .52)}" stroke="#fff" stroke-opacity=".55"/>'
                 f'{logo(key, x, cy, tile * .52)}</g>' + T(name, x, y + tile + 28, 22 if mobile else 16, "#e8eaff", "grotesk-medium", "middle"))
    css = "@keyframes wave{0%,28%,100%{transform:none}12%{transform:translateY(-14px)}}.wave{animation:wave 4.2s cubic-bezier(.3,.7,.3,1.4) infinite}"
    return svg(W, H, "Toolkit: " + ", ".join(t for _, t in TOOLS), body, css)


# ------------------------------------------------ 4. Toyota: race poster
def wheel(x, y, r):
    spokes = "".join(f'<path d="M0 0L{n(r * .62 * math.cos(a))} {n(r * .62 * math.sin(a))}" stroke="#d9dbe0" stroke-width="5"/>' for a in (i * math.tau / 5 for i in range(5)))
    return (f'<g transform="translate({x} {y})"><circle r="{r}" fill="#0b0b0d" stroke="#fff" stroke-width="3"/><g class="spin"><circle r="{n(r * .66)}" fill="none" stroke="#d9dbe0" stroke-width="3"/>{spokes}</g><circle r="6" fill="#EB0A1E"/></g>')


def toyota(mobile):
    W, H = (620, 600) if mobile else (1080, 380)
    body = f'<rect width="{W}" height="{H}" fill="#0B0B0D"/><path d="M{W * (.0 if mobile else .56)} {H}L{W * (.34 if mobile else .72)} {0 if not mobile else 250}H{W}V{H}Z" fill="#EB0A1E"/>'
    r = random.Random(7)
    for i in range(16):
        y, ln = r.uniform(20, H - 20), r.uniform(50, 180)
        body += f'<rect class="rush" style="animation-delay:-{r.uniform(0, 1.6):.2f}s;animation-duration:{r.uniform(.7, 1.5):.2f}s" x="{W}" y="{n(y)}" width="{n(ln)}" height="{r.choice([2, 2, 3])}" fill="#fff" opacity=".35"/>'
    car = ('<path d="M10 108C8 88 20 78 52 72L112 62C150 30 190 12 252 12C312 12 350 34 392 62C440 68 476 76 486 92L490 112Q488 122 476 122H438A44 44 0 0 0 350 122H160A44 44 0 0 0 72 122H24Q10 122 10 108Z" fill="#0B0B0D" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>'
           '<path d="M134 62C164 36 196 24 240 23V62ZM256 23C304 24 336 40 368 62H256Z" fill="#fff" opacity=".92"/>'
           '<path d="M20 90h34l-6 12H18z" fill="#FFD66B"/><path d="M452 84h30l6 14h-30z" fill="#EB0A1E"/><path d="M112 96H430" stroke="#EB0A1E" stroke-width="4"/>')
    cs = 1.0 if mobile else 1.02
    cx, cy = (62, 318) if mobile else (538, 148)
    body += f'<g transform="translate({cx} {cy}) scale({cs})"><ellipse cx="250" cy="168" rx="255" ry="10" fill="#000" opacity=".55"/><g class="bob">{car}</g>{wheel(116, 124, 38)}{wheel(394, 124, 38)}</g>'
    x = 40 if mobile else 56
    body += T("REACT THREE FIBER  /  FASTAPI  /  GEMINI", x, 66 if mobile else 92, 24, "#EB0A1E", "race", track=2)
    body += T("TOYOTA AI", x - 4, 172 if mobile else 204, 118, "#fff", "race")
    body += T("Chat to find your car.", x, 222 if mobile else 254, 36, "#d9dbe0", "race") + T("Then paint it in 3D.", x, 264 if mobile else 296, 36, "#d9dbe0", "race")
    size, y = (34, 560) if mobile else (26, 346)
    label, w = text("OPEN REPO", x, y, size, "#fff", "race", track=2)
    ay, ax = y - size * .36, x + w + 14
    body += label + f'<path d="M{n(ax)} {n(ay)}h30m-10 -9l11 9l-11 9" fill="none" stroke="#fff" stroke-width="4"/>'
    css = (f"@keyframes rush{{to{{transform:translateX(-{W + 200}px)}}}}.rush{{animation:rush 1s linear infinite}}"
           "@keyframes spin{to{transform:rotate(-360deg)}}.spin{animation:spin .7s linear infinite}"
           "@keyframes bob{50%{transform:translateY(3px)}}.bob{animation:bob .35s ease-in-out infinite}")
    return svg(W, H, "Toyota AI: chat to find your car, then paint it in 3D", body, css, radius=14)


# ------------------------------------------------ 5. Minerva: star chart of notes
def minerva():
    W, H = 520, 620
    body = f'<rect width="{W}" height="{H}" fill="#1B1440"/>'
    pts = [(96, 120), (228, 68), (382, 108), (444, 214), (300, 190), (170, 232), (72, 300), (262, 316), (412, 328)]
    edges = [(0, 1), (1, 4), (4, 2), (2, 3), (4, 5), (5, 0), (5, 6), (5, 7), (4, 7), (7, 8), (3, 8)]
    for k, (a, b) in enumerate(edges):
        (x1, y1), (x2, y2) = pts[a], pts[b]
        body += f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#6F5FD6" stroke-width="1.4" opacity=".65"/>'
        body += f'<path class="signal" style="animation-delay:{k * .55:.2f}s" d="M{x1} {y1}L{x2} {y2}" stroke="#F4D58D" stroke-width="2.6" stroke-linecap="round" pathLength="100"/>'
    for i, (x, y) in enumerate(pts):
        r = 11 if i in (4, 5, 7) else 7
        body += f'<circle class="halo" style="animation-delay:{i * .45:.2f}s" cx="{x}" cy="{y}" r="{r * 2.6}" fill="#B9A8FF"/><circle cx="{x}" cy="{y}" r="{r}" fill="#F5F0FF"/>'
    body += T("Minerva", 40, 456, 108, "#F5F0FF", "serif-italic")
    body += T("Notes that link themselves", 42, 506, 30, "#D6CCFF", "serif") + T("by meaning.", 42, 540, 30, "#D6CCFF", "serif")
    body += T("PGVECTOR · LANGCHAIN · GEMINI", 42, 586, 15, "#F4D58D", "grotesk", track=2)
    css = ("@keyframes signal{0%{stroke-dashoffset:12;opacity:1}30%{stroke-dashoffset:-100;opacity:1}31%,100%{opacity:0}}.signal{stroke-dasharray:12 200;opacity:0;animation:signal 6s linear infinite}"
           "@keyframes halo{0%,100%{opacity:.05}50%{opacity:.28}}.halo{opacity:.1;animation:halo 4s ease-in-out infinite}")
    return svg(W, H, "Minerva: notes that link themselves by meaning", body, css)


# ------------------------------------------------ 6. NutriSense: wellness app
def nutri():
    W, H = 520, 620
    body = f'<rect width="{W}" height="{H}" fill="#DDF5E8"/><circle class="breathe" cx="392" cy="118" r="150" fill="#BDEBD3"/><circle class="breathe" style="animation-delay:-3s" cx="80" cy="250" r="96" fill="#FFE2C7"/>'
    for i, (x, y, rot, c, s) in enumerate([(152, 148, -34, "#FF7A59", 1.25), (356, 96, 28, "#0F9D6B", .85), (440, 268, 62, "#FFB020", .9), (114, 290, 18, "#5B7CFA", .7)]):
        body += (f'<g transform="translate({x} {y}) scale({s})"><g class="drift" style="animation-delay:-{i * 1.3:.1f}s"><g transform="rotate({rot})">'
                 f'<rect x="-58" y="-24" width="116" height="52" rx="26" fill="#0B3B2C" opacity=".09" transform="translate(0 14)"/>'
                 f'<path d="M0 -26H-32A26 26 0 0 0 -32 26H0Z" fill="{c}"/><path d="M0 -26H32A26 26 0 0 1 32 26H0Z" fill="#fff"/><path d="M-40 -15H-10" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".55"/></g></g></g>')
    # a chat bubble that answers
    body += '<g transform="translate(196 196)"><path d="M0 0h150a26 26 0 0 1 0 52H20L2 66V46A26 26 0 0 1 0 0Z" fill="#fff"/>' + "".join(
        f'<circle class="dot" style="animation-delay:{i * .18:.2f}s" cx="{56 + i * 30}" cy="26" r="7" fill="#0F9D6B"/>' for i in range(3)) + "</g>"
    body += T("NutriSense AI", 40, 440, 54, "#0B3B2C", "soft")
    body += T("Ask your supplement", 42, 490, 27, "#2F6B57", "soft-medium") + T("catalogue anything.", 42, 524, 27, "#2F6B57", "soft-medium")
    x = 42
    for tag in ("Next.js", "Express", "MongoDB"):
        label, w = text(tag, x + 16, 583, 17, "#0B3B2C", "soft")
        body += f'<rect x="{n(x)}" y="560" width="{n(w + 32)}" height="34" rx="17" fill="#fff"/>' + label
        x += w + 42
    css = ("@keyframes drift{50%{transform:translateY(-18px) rotate(7deg)}}.drift{animation:drift 5s ease-in-out infinite}"
           "@keyframes breathe{50%{transform:scale(1.08)}}.breathe{animation:breathe 6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
           "@keyframes dot{0%,60%,100%{transform:none;opacity:.35}30%{transform:translateY(-7px);opacity:1}}.dot{animation:dot 1.3s ease-in-out infinite}")
    return svg(W, H, "NutriSense AI: ask your supplement catalogue anything", body, css)


# ------------------------------------------------ 7. snake: arcade marquee
def arcade(mobile):
    W, H = (620, 130) if mobile else (1080, 130)
    body = f'<rect width="{W}" height="{H}" fill="#12061F"/>'
    body += "".join(f'<path d="M{i * 54} 0V{H}" stroke="#35145A" stroke-width="1"/>' for i in range(1, W // 54 + 1))
    size = 44 if mobile else 56
    for dx, c, o in ((0, "#FF2E97", .22), (0, "#FF2E97", 1)):
        extra = f'stroke="{c}" stroke-width="14" stroke-opacity=".22" stroke-linejoin="round"' if o < 1 else 'class="neon"'
        body += T("FEED THE SNAKE", W / 2, 72 if mobile else 80, size, "#FFE9F5", "pixel", "middle", extra=extra)
    body += T("POWERED BY MY COMMITS", W / 2, 110, 15, "#3FFFE6", "pixel", "middle", track=4, extra='class="coin"')
    css = ("@keyframes neon{0%,18%,22%,62%,66%,100%{opacity:1}20%,64%{opacity:.45}}.neon{animation:neon 5s step-end infinite}"
           "@keyframes coin{50%{opacity:.2}}.coin{animation:coin 1.2s step-end infinite}")
    return svg(W, H, "Feed the snake", body, css, radius=14)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    panels = {"minerva": minerva(), "nutrisense": nutri()}
    for suffix, m in (("", False), ("-mobile", True)):
        panels |= {k + suffix: f(m) for k, f in dict(hero=hero, about=about, stack=stack, toyota=toyota, arcade=arcade).items()}
    for name, content in panels.items():
        (OUT / f"{name}.svg").write_text(content)

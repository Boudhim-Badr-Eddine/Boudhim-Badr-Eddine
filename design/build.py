# /// script
# requires-python = ">=3.12"
# dependencies = ["uharfbuzz"]
# ///
"""Draws every panel of the profile into assets/. Run with: uv run design/build.py

Black and white throughout: the 1-bit header with the introduction, the toolkit
over a drifting sky, and the arcade sign. The project table is made by projects.py.
"""
import base64
import math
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


def logo(name, x, y, size, fill="#fff"):
    d = re.search(r'<path d="([^"]+)"', (HERE / "logos" / f"{name}.svg").read_text())[1]
    return f'<path transform="translate({n(x - size / 2)} {n(y - size / 2)}) scale({size / 24:.3f})" fill="{fill}" d="{d}"/>'


# ------------------------------------------------ 1. header and introduction, 1-bit
GREY, FAINT = "#a3a3a3", "#3a3a3a"
FACTS = [("Vibe coder", ["Idea in,", "product out."]), ("Any language", ["The right one", "for the job."]), ("pnpm over npm", ["The newest tool", "that holds up."])]


def hero(mobile):
    art = base64.b64encode((HERE / "reference.png").read_bytes()).decode()
    vx, W, H = (230, 620, 1330) if mobile else (0, 1080, 950)
    mid = W / 2
    img = f'<image href="data:image/png;base64,{art}" width="1080" height="405"/>'
    body = f'<rect width="{W}" height="{H}" fill="#000"/><g transform="translate({-vx} 10)">{img}<rect width="4" height="405" fill="#000"/>'
    # the two halves of the picture slide into view, then a spark jumps between the fingers
    body += '<rect class="wipeL" x="0" y="0" width="398" height="405" fill="#000"/><rect class="wipeR" x="733" y="0" width="347" height="405" fill="#000"/>'
    body += ('<g class="spark" fill="#fff"><path d="M553 190h5v10h-5zM553 222h5v10h-5zM532 208h11v5h-11zM568 208h11v5h-11zM541 195h6v6h-6zM565 195h6v6h-6zM541 218h6v6h-6zM565 218h6v6h-6z"/></g>'
             '<g class="mouse"><path d="M0 0v30l8 -7l6 13l7 -3l-6 -12h11z" fill="#fff" stroke="#000" stroke-width="2"/></g></g>')
    if mobile:
        body += T("BADR-EDDINE", mid, 492, 58, "#fff", "pixel", "middle") + T("BOUDHIM", mid, 556, 58, "#fff", "pixel", "middle")
        body += T("FULL-STACK DEVELOPER", mid, 604, 26, GREY, "pixel", "middle")
        rule = 652
        body += f'<path d="M44 {rule}H{W - 44}" stroke="{FAINT}" stroke-width="1.5"/>'
        body += T("I build the", mid, 752, 88, "#fff", "serif", "middle") + T("whole thing.", mid, 840, 88, "#fff", "serif", "middle")
        line = f"M{mid - 180} 862q120 -14 230 -4t140 -10"
        body += T("Interface, API, database, AI.", mid, 920, 44, GREY, "serif-italic", "middle")
        for i, (head, lines) in enumerate(FACTS):
            y = 1010 + i * 108
            body += f'<path d="M44 {y - 36}H{W - 44}" stroke="{FAINT}"/>' + T(head, mid, y + 8, 29, "#fff", "grotesk", "middle") + T(" ".join(lines), mid, y + 46, 25, GREY, "grotesk-medium", "middle")
    else:
        body += T("BADR-EDDINE BOUDHIM", mid, 478, 46, "#fff", "pixel", "middle", track=2)
        body += T("FULL-STACK DEVELOPER  /  VIBE CODER", mid, 524, 19, GREY, "pixel", "middle", track=4)
        body += f'<path d="M64 576H{W - 64}" stroke="{FAINT}" stroke-width="1.5"/>'
        body += T("I build the whole thing.", mid, 682, 90, "#fff", "serif", "middle") + T("Interface, API, database, AI.", mid, 742, 44, GREY, "serif-italic", "middle")
        line = f"M{mid - 30} 702q110 -15 230 -5t180 -11"
        for i, (head, lines) in enumerate(FACTS):
            cx, y = 64 + 317 * i + 159, 838
            if i:
                body += f'<path d="M{64 + 317 * i} {y - 30}v100" stroke="{FAINT}"/>'
            body += T(head, cx, y, 25, "#fff", "grotesk", "middle") + "".join(T(t, cx, y + 36 + j * 27, 20, GREY, "grotesk-medium", "middle") for j, t in enumerate(lines))
    body += f'<path class="draw" d="{line}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" pathLength="100"/>'
    css = ("@keyframes wipeL{to{transform:translateX(-400px)}}.wipeL{animation:wipeL 1.4s steps(22) .2s forwards}"
           "@keyframes wipeR{to{transform:translateX(350px)}}.wipeR{animation:wipeR 1.4s steps(20) .2s forwards}"
           "@media (prefers-reduced-motion:reduce){.wipeL,.wipeR{display:none}}"
           "@keyframes spark{0%,46%,70%,100%{opacity:0}50%,60%{opacity:1}55%,65%{opacity:.2}}.spark{opacity:0;animation:spark 6s step-end infinite}"
           "@keyframes mouse{0%,12%{transform:translate(690px,240px)}45%,70%{transform:translate(560px,216px)}95%,100%{transform:translate(690px,240px)}}"
           ".mouse{transform:translate(690px,240px);animation:mouse 6s steps(24) infinite}"
           "@keyframes draw{0%,8%{stroke-dashoffset:100}30%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:-100}}.draw{stroke-dasharray:100 100;animation:draw 7s cubic-bezier(.6,0,.2,1) infinite}")
    return svg(W, H, "Badr-Eddine Boudhim, full-stack developer and vibe coder. I build the whole thing: interface, API, database, AI. Any language. pnpm over npm.", body, css, radius=14)


# ------------------------------------------------ 3. stack: glass over aurora
TOOLS = [("nextdotjs", "Next.js"), ("react", "React"), ("typescript", "TypeScript"), ("tailwindcss", "Tailwind"), ("threedotjs", "Three.js"), ("nodedotjs", "Node.js"), ("pnpm", "pnpm"), ("git", "Git"),
         ("python", "Python"), ("fastapi", "FastAPI"), ("postgresql", "Postgres"), ("supabase", "Supabase"), ("prisma", "Prisma"), ("mongodb", "MongoDB"), ("redis", "Redis"), ("docker", "Docker")]


def stack(mobile):
    W, cols = (620, 4) if mobile else (1080, 8)
    cw = (W - 56) / cols
    tile = cw - 16
    H = 112 + (len(TOOLS) // cols) * (tile + 52)
    sky = (HERE / "aurora-veil.svg").read_text()
    sky = re.sub(r"<text.*?</text>", "", re.search(r"<svg[^>]*>(.*)</svg>", sky, re.S)[1], flags=re.S)
    body = f'<svg width="{W}" height="{H}" viewBox="150 0 900 400" preserveAspectRatio="xMidYMid slice">{sky}</svg>'
    body = f'<rect width="{W}" height="{H}" fill="#000"/><g filter="url(#mono)">{body}</g><rect width="{W}" height="{H}" fill="#000" opacity=".74"/>'
    body += T("The toolkit", W / 2, 64, 34, "#fff", "grotesk", "middle")
    for i, (key, name) in enumerate(TOOLS):
        x, y = 28 + (i % cols + .5) * cw, 96 + (i // cols) * (tile + 52)
        cy = y + tile / 2
        body += (f'<g class="wave" style="animation-delay:{(i % cols) * .14 + (i // cols) * .3:.2f}s">'
                 f'<rect x="{n(x - tile / 2)}" y="{n(y)}" width="{n(tile)}" height="{n(tile)}" rx="{n(tile * .24)}" fill="#000" fill-opacity=".72" stroke="#fff" stroke-opacity=".22"/>'
                 f'<path d="M{n(x - tile / 2 + tile * .24)} {n(y + 1)}h{n(tile * .52)}" stroke="#fff" stroke-opacity=".55"/>'
                 f'{logo(key, x, cy, tile * .52)}</g>' + T(name, x, y + tile + 28, 22 if mobile else 16, "#e6e6e6", "grotesk-medium", "middle"))
    css = "@keyframes wave{0%,28%,100%{transform:none}12%{transform:translateY(-14px)}}.wave{animation:wave 4.2s cubic-bezier(.3,.7,.3,1.4) infinite}"
    return svg(W, H, "Toolkit: " + ", ".join(t for _, t in TOOLS), body, css, '<filter id="mono"><feColorMatrix type="saturate" values="0"/></filter>')


# ------------------------------------------------ 4. snake: arcade marquee
def arcade(mobile):
    W, H = (620, 130) if mobile else (1080, 130)
    body = f'<rect width="{W}" height="{H}" fill="#000"/>'
    body += "".join(f'<path d="M{i * 54} 0V{H}" stroke="#222" stroke-width="1"/>' for i in range(1, W // 54 + 1))
    size = 44 if mobile else 56
    for dx, c, o in ((0, "#fff", .22), (0, "#fff", 1)):
        extra = f'stroke="{c}" stroke-width="14" stroke-opacity=".22" stroke-linejoin="round"' if o < 1 else 'class="neon"'
        body += T("FEED THE SNAKE", W / 2, 72 if mobile else 80, size, "#fff", "pixel", "middle", extra=extra)
    body += T("POWERED BY MY COMMITS", W / 2, 110, 15, "#a3a3a3", "pixel", "middle", track=4, extra='class="coin"')
    css = ("@keyframes neon{0%,18%,22%,62%,66%,100%{opacity:1}20%,64%{opacity:.45}}.neon{animation:neon 5s step-end infinite}"
           "@keyframes coin{50%{opacity:.2}}.coin{animation:coin 1.2s step-end infinite}")
    return svg(W, H, "Feed the snake", body, css, radius=14)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    panels = {}
    for suffix, m in (("", False), ("-mobile", True)):
        panels |= {k + suffix: f(m) for k, f in dict(hero=hero, stack=stack, arcade=arcade).items()}
    for name, content in panels.items():
        (OUT / f"{name}.svg").write_text(content)

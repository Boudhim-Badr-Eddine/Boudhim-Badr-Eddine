"""Draws the two panels that follow real contribution data: the snake and the pulse.

Runs daily in .github/workflows/live.yml, which publishes the result to the
`output` branch. Needs GITHUB_TOKEN; reads only public contribution counts.
"""
import json
import os
import sys
import urllib.request
from collections import deque
from datetime import date
from pathlib import Path

from kit import *

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""
LEVELS = dict(NONE=0, FIRST_QUARTILE=1, SECOND_QUARTILE=2, THIRD_QUARTILE=3, FOURTH_QUARTILE=4)
RAMP = ["#141C40", "#1B5C6B", "#2A9C98", "#3FD6C0", "#A5FFEC"]


def fetch(login):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
                                 {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json", "User-Agent": "profile-readme"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get("errors"):
        sys.exit(f"GitHub API: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def stats(items, W, y, mobile):
    out, cols = "", 2 if mobile else 4
    step = (W - (72 if mobile else 128)) / cols
    for i, (label, value) in enumerate(items):
        x = (36 if mobile else 64) + (i % cols) * step
        yy = y + (i // cols) * 104
        out += T(value, x, yy, 46 if mobile else 40, INK, 820, 108) + T(label, x, yy + (36 if mobile else 30), 25 if mobile else 19, MUTED, 480, 98)
    return out


# ---------------------------------------------------------------- snake
def route(food, cols, length):
    """Visit every active day, always heading for the nearest one without biting the tail."""
    food, head = set(food), (-2, 3)
    path = [(x, 3) for x in range(-length - 3, -1)]

    def search(goal, blocked):
        seen, queue = {head: None}, deque([head])
        while queue:
            cur = queue.popleft()
            if goal(cur):
                trail = []
                while cur != head:
                    trail.append(cur)
                    cur = seen[cur]
                return trail[::-1]
            for dx, dy in ((1, 0), (0, 1), (0, -1), (-1, 0)):
                nxt = (cur[0] + dx, cur[1] + dy)
                if nxt not in seen and nxt not in blocked and -2 <= nxt[0] <= cols + 1 and -1 <= nxt[1] <= 7:
                    seen[nxt] = cur
                    queue.append(nxt)

    eaten = {}
    while food:
        body = set(path[-length:-1])
        trail = search(lambda c: c in food, body) or search(lambda c: c in food, set())
        for c in trail:
            path.append(c)
            if c in food:
                food.discard(c)
                eaten[c] = len(path) - 1
        head = path[-1]
    out = search(lambda c: c[0] == cols + 1, set(path[-length:-1])) or search(lambda c: c[0] == cols + 1, set())
    path += out
    path += [(cols + 1 + i, path[-1][1]) for i in range(1, length + 3)]
    return path, eaten


def snake(cal, mobile):
    weeks = cal["weeks"]
    cols, W = len(weeks), 700 if mobile else 1200
    pitch = (W - (56 if mobile else 128)) / cols
    size, x0, y0, H = pitch * .8, (28 if mobile else 64), 128 if mobile else 116, 510 if mobile else 400
    at = lambda c: (x0 + c[0] * pitch + size / 2, y0 + c[1] * pitch + size / 2)
    days = {(i, d["weekday"]): d for i, w in enumerate(weeks) for d in w["contributionDays"]}
    food = [c for c, d in days.items() if d["contributionCount"]]
    length = 9
    path, eaten = route(food, cols, length)
    dt = max(.07, min(.16, 45 / len(path)))
    dur, last = dt * len(path), len(path) - 1
    # keyframes only where the snake turns
    ks = ""
    for i, c in enumerate(path):
        if 0 < i < last and path[i + 1][0] - c[0] == c[0] - path[i - 1][0] and path[i + 1][1] - c[1] == c[1] - path[i - 1][1]:
            continue
        x, y = at(c)
        ks += f"{i / last * 100:.3f}%{{transform:translate({n(x)}px,{n(y)}px)}}"
    css = f"@keyframes go{{{ks}}}.seg{{animation:go {dur:.2f}s linear infinite}}.eat{{animation-duration:{dur:.2f}s;animation-iteration-count:infinite;transform-box:fill-box;transform-origin:center}}"
    cells = ""
    for c, d in days.items():
        x, y = at(c)
        box_ = f'x="{n(x - size / 2)}" y="{n(y - size / 2)}" width="{n(size)}" height="{n(size)}" rx="{n(size * .26)}"'
        cells += f'<rect {box_} fill="{RAMP[0]}"/>'
        if c in eaten:
            k = eaten[c] / last * 100
            name = f"e{eaten[c]}"
            css += f"@keyframes {name}{{0%,{k:.2f}%{{opacity:1;transform:none}}{min(k + .5, 97):.2f}%{{opacity:0;transform:scale(1.9)}}{min(k + .55, 97.1):.2f}%,97.5%{{opacity:0;transform:scale(.2)}}99.5%,100%{{opacity:1;transform:none}}}}"
            cells += f'<rect class="eat" style="animation-name:{name}" {box_} fill="{RAMP[LEVELS[d["contributionLevel"]]]}"/>'
    body = ""
    sx, sy = at(path[0])
    for i in reversed(range(length)):
        k = pitch * (1.08 - i * .055)
        fill = f"hsl({252 + i * 9} 100% {72 - i * 2}%)"
        face = f'<circle cx="{n(k * .16)}" cy="{n(-k * .16)}" r="{n(k * .1)}" fill="{DEEP}"/><circle cx="{n(-k * .16)}" cy="{n(-k * .16)}" r="{n(k * .1)}" fill="{DEEP}"/>' if i == 0 else ""
        body += f'<g class="seg" style="animation-delay:{i * dt - dur:.3f}s" transform="translate({n(sx)} {n(sy)})"><rect x="{n(-k / 2)}" y="{n(-k / 2)}" width="{n(k)}" height="{n(k)}" rx="{n(k * .34)}" fill="{fill}"/>{face}</g>'
    # facts
    flat_days = [d for w in weeks for d in w["contributionDays"]]
    best = max(flat_days, key=lambda d: d["contributionCount"])
    run = longest = 0
    for d in flat_days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    facts = [("contributions this year", f"{cal['totalContributions']:,}"), ("active days", str(len(food))),
             ("day longest streak", str(longest)), (f"on my best day, {date.fromisoformat(best['date']):%b %-d}", str(best["contributionCount"]))]
    x = 28 if mobile else 64
    head = T("Feeding the snake", x, 74 if mobile else 72, 42 if mobile else 36, INK, 860, 112)
    return panel(W, H, "A snake eating my GitHub contributions", css, head + cells + body + stats(facts, W, y0 + pitch * 7 + (82 if mobile else 74), mobile), seed=31, star_count=30)


# ---------------------------------------------------------------- pulse
def pulse(cal, mobile):
    W, H = (700, 560) if mobile else (1200, 400)
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    weeks = weeks[-26:] if mobile else weeks[-52:]
    top, x0, base, reach = max(max(weeks), 1), 28 if mobile else 64, 236 if mobile else 208, 104 if mobile else 96
    step = (W - 2 * x0) / len(weeks)
    d = f"M{x0} {base}"
    for i, c in enumerate(weeks):
        x = x0 + i * step
        a = reach * (c / top) ** .6
        if c:
            d += "".join(f"L{n(x + step * fx)} {n(base - a * fy)}" for fx, fy in [(.2, 0), (.32, .16), (.42, 0), (.54, 1), (.68, -.42), (.8, 0)])
        d += f"L{n(x + step)} {base}"
    css = ("@keyframes sweep{from{stroke-dashoffset:12}to{stroke-dashoffset:-100}}.sweep{animation:sweep 5.5s linear infinite}"
           "@keyframes beat{0%,100%{transform:scale(1)}12%{transform:scale(1.28)}24%{transform:scale(1)}36%{transform:scale(1.16)}50%{transform:scale(1)}}.beat{animation:beat 1.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}")
    line = lambda cls, w, o, extra="": f'<path {cls} d="{d}" fill="none" stroke="url(#trace)" stroke-width="{w}" stroke-opacity="{o}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
    grid = "".join(f'<path d="M{n(x0 + i * (W - 2 * x0) / 20)} {base - 112}V{base + 60}" stroke="#1A2550" stroke-width="1"/>' for i in range(21)) + "".join(f'<path d="M{x0} {base - 112 + i * 34}H{W - x0}" stroke="#1A2550" stroke-width="1"/>' for i in range(6))
    dash = 'pathLength="100" stroke-dasharray="12 100" stroke-dashoffset="12"'
    days = [x for w in cal["weeks"] for x in w["contributionDays"]]
    names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    by = [sum(x["contributionCount"] for x in days if x["weekday"] == k) for k in range(7)]
    active = [x["contributionCount"] for x in days if x["contributionCount"]]
    facts = [("in the last 30 days", str(sum(x["contributionCount"] for x in days[-30:]))), ("in my biggest week", str(max(weeks))),
             ("when I ship most", names[by.index(max(by))] if active else "Any day"), ("per active day", f"{sum(active) / max(len(active), 1):.1f}")]
    hx = x0 + (26 if mobile else 22)
    hs = 1.5 if mobile else 1.25
    heart = f'<g transform="translate({hx} {60 if mobile else 58}) scale({hs})"><path class="beat" fill="{PINK}" d="M0 14C-22 0 -16 -15 -7 -15C-3 -15 0 -12 0 -9C0 -12 3 -15 7 -15C16 -15 22 0 0 14Z"/></g>'
    head = T("Activity pulse", hx + (38 if mobile else 32), 74 if mobile else 72, 42 if mobile else 36, INK, 860, 112)
    defs = f'<linearGradient id="trace" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{W - x0}" y2="0"><stop offset="0" stop-color="{VIOLET}"/><stop offset=".5" stop-color="{TEAL}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
    trace = line("", 2.4, .5) + line('class="sweep"', 13, .16, dash) + line('class="sweep"', 7, .3, dash) + line('class="sweep"', 3.4, 1, dash)
    return panel(W, H, "My weekly GitHub activity, drawn as a heartbeat", css, grid + heart + head + trace + stats(facts, W, base + (126 if mobile else 122), mobile), defs, 41, 24)


if __name__ == "__main__":
    login, out = sys.argv[1], Path(sys.argv[2])
    cal = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else fetch(login)
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in (("snake", snake), ("pulse", pulse)):
        for suffix, mobile in (("", False), ("-mobile", True)):
            (out / f"{name}{suffix}.svg").write_text(draw(cal, mobile))
    print(f"{cal['totalContributions']} contributions drawn")

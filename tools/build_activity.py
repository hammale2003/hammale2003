"""Draw the last year of contributions as a city: one tower per day, taller for busier days.

Usage: GITHUB_TOKEN=... python3 tools/build_activity.py hammale2003 assets/
Run every day by .github/workflows/activity.yml.
"""

import json
import os
import sys
import urllib.request
from datetime import date

from art import BLUE, GREY, ICE, SOFT, WHITE, Svg, width

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{contributionCount date weekday}}}}}}"""
# top, front and side colour for each level, quiet to busy
FACES = [
    ("#13203A", "#0D172B", "#0A1222"),
    ("#2459B8", "#183F87", "#112E66"),
    ("#3B82F6", "#2560C4", "#1A4796"),
    ("#7DB2FF", "#4382E0", "#2C62B8"),
    ("#E6F0FF", "#8DBBFB", "#5C93E3"),
]
CSS = (
    ".t{animation:t .9s cubic-bezier(.2,.8,.2,1) both;transform-box:fill-box;transform-origin:50% 100%}@keyframes t{from{transform:scaleY(.55)}}"
    ".l{animation:l 7s linear infinite both}@keyframes l{0%{opacity:0}3%{opacity:.85}12%,100%{opacity:0}}"
    "@media (prefers-reduced-motion:reduce){.l{opacity:0}}"
)


def fetch(login):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-activity"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        cal = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], [
        [(d["date"], d["weekday"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]
    ]


def longest_run(days):
    best = run = 0
    for _, _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    return best


def draw(total, weeks, phone=False):
    days = [d for w in weeks for d in w]
    active = sum(1 for d in days if d[2])
    peak = max(days, key=lambda d: d[2])
    vals = sorted(d[2] for d in days if d[2]) or [1]
    cuts = [vals[int(len(vals) * q)] for q in (0.25, 0.5, 0.75)]
    level = lambda n: 0 if not n else 1 + sum(n > c for c in cuts)
    when = date.fromisoformat(peak[0])
    shown = weeks[-26:] if phone else weeks

    # u runs along the weeks (right and slightly up), v along the days (right and down)
    if phone:
        w, h, ux, uy, vx, vy, x0, y0, tall = 720, 880, 17.4, -4.6, 25.5, 17.0, 34, 640, 290
    else:
        w, h, ux, uy, vx, vy, x0, y0, tall = 1200, 650, 17.9, -3.3, 22.0, 13.5, 40, 498, 285
    s = Svg(w, h, f"{total:,} contributions in the last year on {active} days; busiest day {peak[2]} on {when.day} {when:%B}", CSS, 24, (w * 0.76, h * 0.55, w * 0.55))

    def height(n):
        return 3 + tall * (n / max(peak[2], 1)) ** 0.72 if n else 2.5

    f = 0.84  # share of the plot a tower covers
    for i in reversed(range(len(shown))):
        g, lit = [], []
        for _, wd, n in shown[i]:
            bx, by, t = x0 + ux * i + vx * wd, y0 + uy * i + vy * wd, height(n)
            a, b = (bx, by), (bx + ux * f, by + uy * f)
            c, d = (b[0] + vx * f, b[1] + vy * f), (a[0] + vx * f, a[1] + vy * f)
            up = lambda p: (p[0], p[1] - t)
            poly = lambda pts: "M" + "L".join(f"{px:.1f} {py:.1f}" for px, py in pts) + "Z"
            top, front, side = FACES[level(n)]
            roof = poly([up(a), up(b), up(c), up(d)])
            g.append(f'<path d="{poly([d, c, up(c), up(d)])}" fill="{front}"/><path d="{poly([a, d, up(d), up(a)])}" fill="{side}"/><path d="{roof}" fill="{top}"/>')
            if n:
                lit.append(roof)
        s.add(f'<g class="t" style="animation-delay:{i * .014:.2f}s">{"".join(g)}'
              + (f'<path class="l" style="animation-delay:{1.2 + i * .07 * (2 if phone else 1):.2f}s" d="{"".join(lit)}" fill="#fff"/>' if lit else "") + "</g>")

    # month names along the front edge
    fs = 21 if phone else 15
    month, last_x = None, -99
    for i, wk in enumerate(shown):
        m = wk[0][0][5:7]
        if m != month:
            lx, ly = x0 + ux * i + vx * 7 + 4, y0 + uy * i + vy * 7 + fs * 1.3
            if month is not None and lx - last_x > fs * 2.6 and lx < w - fs * 2.4:
                s.add(s.text(date(2000, int(m), 1).strftime("%b"), lx, ly, fs, SOFT, "mono"))
                last_x = lx
            month = m

    pad = 44
    if phone:
        s.add(s.text("[ LAST 12 MONTHS ]", pad, 70, 23, SOFT, "mono"))
        s.mixed([(f"{total:,} ", "serif", WHITE), ("contributions", "italic", BLUE)], pad - 2, 142, 72)
        size, sx, sy, step = 25, pad, 200, 0
    else:
        s.add(s.text("[ LAST 12 MONTHS ]", pad, 66, 17, SOFT, "mono"))
        s.mixed([(f"{total:,} ", "serif", WHITE), ("contributions", "italic", BLUE)], pad - 2, 128, 64)
        size, sx, sy, step = 20, pad, 174, 0
    facts = [(str(active), "active days"), (str(longest_run(days)), "days in a row"), (str(peak[2]), f"on {when.day} {when:%b}")]
    for v, k in facts:
        s.add(s.text(v, sx, sy, size, ICE), s.text(k, sx + width(v, size) + size * .35, sy, size, GREY))
        sx += width(v + k, size) + size * (1.5 if phone else 1.9)
    if phone:
        s.add(s.text("Towers show the last 26 weeks", pad, h - 40, 21, SOFT, "mono"))
    return s


if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    total, weeks = fetch(login)
    draw(total, weeks).save(os.path.join(out, "activity.svg"))
    draw(total, weeks, phone=True).save(os.path.join(out, "activity-phone.svg"))

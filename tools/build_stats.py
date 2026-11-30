"""Build assets/stats.svg: live GitHub numbers in the same window style as the other cards.

Usage: GITHUB_TOKEN=... python3 tools/build_stats.py hammale2003 assets/stats.svg
Run every day by .github/workflows/stats.yml.
"""

import json
import os
import sys
import urllib.request
from collections import Counter
from datetime import date, timedelta
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_cards import BAR, BORDER, CYAN, DIM, GREEN, MUTED, TEXT, VIOLET, W, YELLOW, t, window  # noqa: E402

QUERY = """query($login:String!){user(login:$login){
  followers{totalCount}
  repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){totalCount nodes{stargazerCount
    languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}
}}"""
# notebooks and markup are counted in bytes and would hide the real code languages
SKIP_LANGS = {"Jupyter Notebook", "HTML", "CSS", "TeX", "Makefile", "Dockerfile", "Shell", "Procfile"}


def fetch(login):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["data"]["user"]


def streaks(days):
    longest = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current, i = 0, len(days) - 1
    if i >= 0 and days[i][1] == 0:  # today may not have started yet
        i -= 1
    while i >= 0 and days[i][1]:
        current += 1
        i -= 1
    return current, longest


def build(user):
    repos = user["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    current, longest = streaks(days)
    busiest = max(days, key=lambda d: d[1])
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]][-52:]
    langs, colors = Counter(), {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in SKIP_LANGS:
                langs[name] += e["size"]
                colors[name] = e["node"]["color"] or DIM
    all_code = sum(langs.values()) or 1
    top = [(n, s) for n, s in langs.most_common(5) if s / all_code >= 0.01]
    total = sum(s for _, s in top) or 1

    body = [t(40, 76, "# stats.json — live, refreshed every day by GitHub Actions", 13, MUTED)]

    # left: the numbers as JSON
    pairs = [
        ("repositories", repos["totalCount"]),
        ("stars", stars),
        ("followers", user["followers"]["totalCount"]),
        ("contributions_last_year", cal["totalContributions"]),
        ("current_streak_days", current),
        ("longest_streak_days", longest),
        ("busiest_day", f'"{busiest[0]}"'),
    ]
    x, y = 40, 112
    body.append('<g class="f">' + t(x, y, "{", 14, DIM))
    for i, (k, v) in enumerate(pairs):
        comma = "," if i < len(pairs) - 1 else ""
        vcol = YELLOW if isinstance(v, int) else GREEN
        body.append(
            t(x + 18, y + 24 * (i + 1),
              f'<tspan fill="{CYAN}">"{k}"</tspan><tspan fill="{DIM}">: </tspan>'
              f'<tspan fill="{vcol}">{escape(str(v))}</tspan><tspan fill="{DIM}">{comma}</tspan>', 13.5)
        )
    body.append(t(x, y + 24 * (len(pairs) + 1), "}", 14, DIM) + "</g>")

    # right top: weekly activity curve
    rx, rw = 470, W - 40 - 470
    body.append(f'<g class="f" style="animation-delay:.15s">')
    body.append(f'<rect x="{rx}" y="96" width="{rw}" height="132" rx="10" fill="{BAR}" stroke="{BORDER}"/>')
    body.append(t(rx + 16, 120, "weekly_activity", 12.5, VIOLET, 700))
    body.append(t(rx + rw - 16, 120, f"# last 52 weeks · peak {max(weeks)}", 11.5, MUTED, anchor="end"))
    cx0, cx1, cy0, cy1 = rx + 16, rx + rw - 16, 216, 136
    peak = max(weeks) or 1
    pts = [(cx0 + i * (cx1 - cx0) / (len(weeks) - 1), cy0 - (v / peak) * (cy0 - cy1)) for i, v in enumerate(weeks)]
    line = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    body.append(
        '<defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".45"/>'
        '<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="stroke" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/></linearGradient></defs>'
    )
    body.append(f'<polygon points="{cx0},{cy0} {line} {cx1},{cy0}" fill="url(#area)"/>')
    body.append(f'<polyline class="draw" points="{line}" fill="none" stroke="url(#stroke)" stroke-width="2" stroke-linejoin="round"/>')
    lx, ly = pts[-1]
    body.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="3.5" fill="{VIOLET}"><animate attributeName="r" values="3.5;6;3.5" dur="1.6s" repeatCount="indefinite"/></circle>')
    body.append("</g>")

    # right bottom: languages bar
    by = 244
    body.append(f'<g class="f" style="animation-delay:.3s">')
    body.append(f'<rect x="{rx}" y="{by}" width="{rw}" height="92" rx="10" fill="{BAR}" stroke="{BORDER}"/>')
    body.append(t(rx + 16, by + 24, "top_languages", 12.5, VIOLET, 700))
    body.append(t(rx + rw - 16, by + 24, "# public repos, by code size", 11.5, MUTED, anchor="end"))
    bx, bw = rx + 16, rw - 32
    body.append(f'<clipPath id="pill"><rect x="{bx}" y="{by + 36}" width="{bw}" height="10" rx="5"/></clipPath><g clip-path="url(#pill)">')
    cur = bx
    for name, size in top:
        wpx = bw * size / total
        body.append(f'<rect x="{cur:.1f}" y="{by + 36}" width="{wpx + .5:.1f}" height="10" fill="{colors[name]}"/>')
        cur += wpx
    body.append("</g>")
    lx = bx
    for name, size in top:
        label = f"{name} {100 * size / total:.0f}%"
        body.append(f'<circle cx="{lx + 4}" cy="{by + 69}" r="4" fill="{colors[name]}"/>')
        body.append(t(lx + 13, by + 73, escape(label), 11, DIM))
        lx += 13 + len(label) * 6.7 + 14
    body.append("</g>")

    h = by + 92 + 34
    body.append(t(W - 40, h - 12, f"updated {date.today().isoformat()}", 11, MUTED, anchor="end"))
    css = (
        ".draw{stroke-dasharray:2000;stroke-dashoffset:2000;animation:draw 2.2s ease-out .3s forwards}"
        "@keyframes draw{to{stroke-dashoffset:0}}"
    )
    return window("stats.json", h, "".join(body), css,
                  label=f"Stats: {repos['totalCount']} repositories, {stars} stars, {cal['totalContributions']} contributions in the last year")


if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    svg = build(fetch(login))
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(out, f"{len(svg)/1024:.0f} KB")

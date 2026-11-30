"""Build the section cards of the profile, all in the same "editor window" style as terminal.svg.

Usage: python3 tools/build_cards.py <icons_dir> assets/
<icons_dir> holds the skillicons.dev dark icons (python.svg, rust.svg, ...) and the simple-icons
files si-huggingface.svg and si-langchain.svg. The icons are embedded, so the cards need no network.
"""

import base64
import os
import re
import sys
from html import escape

W = 1000
BG, BAR, BORDER = "#0a0f1c", "#0d1424", "#1f2a44"
TEXT, MUTED, DIM = "#e5e7eb", "#64748b", "#94a3b8"
CYAN, VIOLET, GREEN, YELLOW, PINK = "#22d3ee", "#a78bfa", "#22c55e", "#facc15", "#ec4899"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

BASE_CSS = (
    f".m{{font-family:{MONO}}}"
    ".f{animation:show .5s ease-out both}"
    "@keyframes show{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
)


def window(title, h, body, css="", label=""):
    """Common frame: rounded dark window, traffic lights, file name in the title bar."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
        f'role="img" aria-label="{escape(label or title)}">'
        f"<style>{BASE_CSS}{css}</style>"
        f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="14" fill="{BG}" stroke="{BORDER}"/>'
        f'<path d="M14.5 .5h{W-29}a14 14 0 0 1 14 14v23.5h-{W-1}v-23.5a14 14 0 0 1 14-14z" fill="{BAR}"/>'
        f'<line x1=".5" y1="38" x2="{W-.5}" y2="38" stroke="{BORDER}"/>'
        '<circle cx="24" cy="19.5" r="6" fill="#ff5f57"/><circle cx="44" cy="19.5" r="6" fill="#febc2e"/>'
        '<circle cx="64" cy="19.5" r="6" fill="#28c840"/>'
        f'<text x="{W/2}" y="24" class="m" text-anchor="middle" font-size="12.5" fill="{DIM}">{escape(title)}</text>'
        f"{body}</svg>"
    )


def t(x, y, s, size=14, fill=TEXT, weight=400, anchor="start", cls="m", extra=""):
    return (
        f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
        f'text-anchor="{anchor}" xml:space="preserve"{extra}>{s}</text>'
    )


# ---------------------------------------------------------------- about.md
def about():
    cols = [
        ("01", "RESEARCH", CYAN, ["Deep learning & generative AI", "LLMs, vision, speech", "Distillation & quantization", "Continual learning"]),
        ("02", "BUILD", VIOLET, ["AI agents & RAG systems", "APIs in Ruby on Rails", "Fast tools in Rust", "Interfaces in React"]),
        ("03", "IMPACT", GREEN, ["LegalTech", "HealthTech", "FinTech", "Ideas → real products"]),
    ]
    body = [t(40, 76, "# whoami", 13, MUTED)]
    body.append(t(40, 104, "AI engineer at CentraleSupélec. I turn research into products people use.", 17, TEXT, 700))
    cw, gap, x0, y0 = 296, 16, 40, 132
    for i, (num, title, col, lines) in enumerate(cols):
        x = x0 + i * (cw + gap)
        d = f' style="animation-delay:{0.15 + i*0.15:.2f}s"'
        g = [f'<g class="f"{d}>']
        g.append(f'<rect x="{x}" y="{y0}" width="{cw}" height="168" rx="10" fill="{BAR}" stroke="{BORDER}"/>')
        g.append(f'<rect x="{x}" y="{y0}" width="4" height="168" rx="2" fill="{col}"/>')
        g.append(t(x + 22, y0 + 34, num, 13, col, 700))
        g.append(t(x + 52, y0 + 34, title, 15, TEXT, 800, extra=' letter-spacing="2"'))
        for j, line in enumerate(lines):
            g.append(t(x + 22, y0 + 70 + j * 24, f'<tspan fill="{col}">▸</tspan> {escape(line)}', 13.5, DIM))
        g.append("</g>")
        body.extend(g)
    h = y0 + 168 + 34
    # status line
    body.append(
        f'<g class="f" style="animation-delay:.7s"><circle cx="46" cy="{h-1}" r="5" fill="{GREEN}">'
        f'<animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        + t(60, h + 4, f'open to <tspan fill="{TEXT}">research</tspan>, <tspan fill="{TEXT}">startups</tspan> and <tspan fill="{TEXT}">AI collaborations</tspan>', 13, DIM)
        + "</g>"
    )
    h += 28
    return window("about.md", h, "".join(body), label="About: AI engineer at CentraleSupélec. Research, build, impact.")


# ---------------------------------------------------------------- stack.toml
GROUPS = [
    ("ai_ml", "models · llms · agents · vision · speech", CYAN,
     [("python", "Python"), ("pytorch", "PyTorch"), ("tensorflow", "TensorFlow"), ("si-huggingface", "Hugging Face"),
      ("si-langchain", "LangChain"), ("sklearn", "scikit-learn"), ("opencv", "OpenCV")]),
    ("backend", "apis · systems", VIOLET,
     [("ruby", "Ruby"), ("rails", "Rails"), ("rust", "Rust"), ("postgres", "Postgres"), ("redis", "Redis")]),
    ("frontend", "interfaces", PINK,
     [("react", "React"), ("ts", "TypeScript"), ("nextjs", "Next.js"), ("tailwind", "Tailwind")]),
    ("infra", "ship it", GREEN,
     [("docker", "Docker"), ("azure", "Azure"), ("githubactions", "Actions"), ("linux", "Linux"), ("git", "Git")]),
]
SI_COLORS = {"si-huggingface": "#FFD21E", "si-langchain": "#e5e7eb"}


def icon_uri(icons, name):
    with open(os.path.join(icons, name + ".svg"), encoding="utf-8") as f:
        raw = f.read()
    if name.startswith("si-"):
        path = re.search(r'<path d="([^"]+)"', raw).group(1)
        raw = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
            '<rect width="256" height="256" rx="60" fill="#242938"/>'
            f'<g transform="translate(52 52) scale(6.333)"><path fill="{SI_COLORS[name]}" d="{path}"/></g></svg>'
        )
    return "data:image/svg+xml;base64," + base64.b64encode(raw.encode()).decode()


def stack(icons):
    body = [t(40, 76, '# stack.toml — what I build with', 13, MUTED)]
    # row 1: ai_ml across the full width (the main focus); row 2: three equal boxes
    x0, y0, gap, full = 40, 96, 16, W - 80
    small = (full - 2 * gap) / 3
    bh = 156
    boxes = [(x0, y0, full, 52, 92)] + [(x0 + k * (small + gap), y0 + bh + gap, small, 42, 54) for k in range(3)]
    for i, ((key, comment, col, items), (x, y, bw, size, step)) in enumerate(zip(GROUPS, boxes)):
        g = [f'<g class="f" style="animation-delay:{0.1 + i*0.12:.2f}s">']
        g.append(f'<rect x="{x}" y="{y}" width="{bw:.1f}" height="{bh}" rx="10" fill="{BAR}" stroke="{BORDER}"/>')
        g.append(f'<rect x="{x}" y="{y}" width="4" height="{bh}" rx="2" fill="{col}"/>')
        g.append(t(x + 20, y + 30, f'<tspan fill="{MUTED}">[</tspan>{key}<tspan fill="{MUTED}">]</tspan>', 15, col, 800))
        g.append(t(x + bw - 18, y + 30, f"# {escape(comment)}", 11.5, MUTED, anchor="end"))
        row_w = (len(items) - 1) * step + size
        ix0 = x + (bw - row_w) / 2
        iy = y + 50 if size > 45 else y + 56
        for j, (name, labl) in enumerate(items):
            ix = ix0 + j * step
            g.append(f'<image x="{ix:.1f}" y="{iy}" width="{size}" height="{size}" href="{icon_uri(icons, name)}"/>')
            g.append(t(f"{ix + size / 2:.1f}", iy + size + 22, escape(labl), 10.5 if size > 45 else 9.5, DIM, anchor="middle"))
        g.append("</g>")
        body.extend(g)
    h = y0 + 2 * bh + gap + 30
    return window("stack.toml", h, "".join(body), label="Stack: Python, PyTorch, TensorFlow, Hugging Face, LangChain, Ruby, Rails, Rust, React, TypeScript, Docker, Azure")


# ---------------------------------------------------------------- pipeline.py
def pipeline():
    steps = [
        ("data", "collect · clean · embed", ["datasets & RAG", "vector search"], CYAN),
        ("train", "learn from it", ["PyTorch · Transformers", "fine-tuning · RL"], VIOLET),
        ("compress", "make it small", ["distillation", "quantization"], PINK),
        ("deploy", "put it in hands", ["Rails · Rust APIs", "Docker · Azure"], GREEN),
    ]
    body = [t(40, 76, "# pipeline.py — how I take an idea to production", 13, MUTED)]
    nw, nh, y0 = 196, 150, 104
    gap = (W - 80 - 4 * nw) / 3
    xs = [40 + i * (nw + gap) for i in range(4)]
    cy = y0 + 46
    # connecting arrows with flowing dashes
    for i in range(3):
        x1, x2 = xs[i] + nw + 6, xs[i + 1] - 10
        body.append(f'<line x1="{x1}" y1="{cy}" x2="{x2}" y2="{cy}" stroke="{BORDER}" stroke-width="2"/>')
        body.append(f'<line class="flow" x1="{x1}" y1="{cy}" x2="{x2}" y2="{cy}" stroke="{steps[i+1][3]}" stroke-width="2" stroke-dasharray="4 8"/>')
        body.append(f'<path d="M{x2-2} {cy-5} l7 5 l-7 5z" fill="{steps[i+1][3]}"/>')
    for i, (name, sub, lines, col) in enumerate(steps):
        x = xs[i]
        g = [f'<g class="f" style="animation-delay:{0.1 + i*0.18:.2f}s">']
        g.append(f'<rect x="{x}" y="{y0}" width="{nw}" height="{nh}" rx="10" fill="{BAR}" stroke="{col}" stroke-opacity=".55"/>')
        g.append(t(x + 16, y0 + 28, f"0{i+1}", 12, col, 700))
        g.append(t(x + 16, y0 + 52, f'{name}<tspan fill="{MUTED}">()</tspan>', 18, TEXT, 800))
        g.append(t(x + 16, y0 + 74, f"# {escape(sub)}", 11.5, MUTED))
        for j, line in enumerate(lines):
            g.append(t(x + 16, y0 + 104 + j * 21, escape(line), 12.5, DIM))
        g.append("</g>")
        body.extend(g)
    # a packet travelling through the whole pipeline
    body.append(
        f'<circle r="5" fill="{YELLOW}"><animateMotion dur="4s" repeatCount="indefinite" '
        f'path="M{xs[0] + nw} {cy} H{xs[3]}"/>'
        '<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.9;1" dur="4s" repeatCount="indefinite"/></circle>'
    )
    h = y0 + nh + 36
    css = ".flow{animation:flow 1s linear infinite}@keyframes flow{to{stroke-dashoffset:-12}}"
    return window("pipeline.py", h, "".join(body), css, label="Pipeline: data, train, compress, deploy")


# ---------------------------------------------------------------- contributions header
def contrib_header():
    body = t(40, 74, f'# contributions.log — <tspan fill="{DIM}">one square per day, one snake per year</tspan>', 13, MUTED)
    return window("contributions.log", 96, body, label="Contributions")


if __name__ == "__main__":
    icons, out = sys.argv[1], sys.argv[2]
    cards = {"about.svg": about(), "stack.svg": stack(icons), "pipeline.svg": pipeline(), "contributions.svg": contrib_header()}
    for name, svg in cards.items():
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print(name, f"{len(svg)/1024:.0f} KB")

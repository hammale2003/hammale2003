"""Draw everything in assets/ except the contribution skyline.

Usage: python3 tools/build_profile.py assets/
Edit the words below and run it again. portrait.json is the photo as a grid of dots.
"""

import json
import os
import sys

from art import BG, BLUE, DEEP, DIM, GREY, HERE, ICE, LINE, PANEL, SOFT, WHITE, Svg, width, wrap

TAG = "[ AI / ML ENGINEER · TRANCHIFY ]"
TOPICS = "Agentic AI · LLMOps · Machine learning"
LOOP = ["build", "evaluate", "deploy", "monitor"]
FACTS = [("MSc in AI", "CentraleSupélec"), ("AI Engineer", "Tranchify"),
         ("Hands-on ML", "Fine-tuning, research"), ("Entrepreneurship", "ESSEC")]

DOT = [None, "#12305F", "#17407F", "#1B52A6", "#2166CF", "#2F7DFF", "#5A9BFF", "#8BBAFF", "#BDD8FF", "#F0F6FF"]
SIZE = [0, 0.36, 0.44, 0.54, 0.62, 0.7, 0.76, 0.82, 0.88, 0.93]

HERO_CSS = (
    ".scan{animation:scan 7s ease-in-out infinite}@keyframes scan{0%,12%{transform:translateY(-140px)}70%,100%{transform:translateY(var(--h))}}"
    ".run{animation:run 5s linear infinite}@keyframes run{from{transform:translateX(-220px)}to{transform:translateX(var(--w))}}"
    ".step{animation:step 6s infinite both}@keyframes step{0%,24%{fill:#F3F7FF}30%,94%{fill:#7C89A3}100%{fill:#F3F7FF}}"
)


def portrait(s, x, y, w):
    """The photo as dots, one path per brightness level."""
    with open(os.path.join(HERE, "portrait.json"), encoding="utf-8") as f:
        data = json.load(f)
    p = w / data["cols"]
    paths = [""] * 10
    for j, row in enumerate(data["rows"]):
        for i, c in enumerate(row):
            if c != "0":
                paths[int(c)] += f"M{x + (i + .5) * p:.1f} {y + (j + .5) * p:.1f}h0"
    s.add('<g fill="none" stroke-linecap="round">')
    s.add(*(f'<path d="{d}" stroke="{DOT[k]}" stroke-width="{SIZE[k] * p:.2f}"/>' for k, d in enumerate(paths) if d))
    s.add("</g>")
    return p * len(data["rows"])


def frame(s, x, y, w, pad, fact, small):
    """Portrait card: dots, a passing scan light, and four facts under a hairline."""
    inner = w - 2 * pad
    ph = inner * 128 / 112
    foot = small * 8.4
    h = pad * 0.6 + ph + foot
    s.defs.append(f'<clipPath id="fr"><rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="14"/></clipPath>')
    s.defs.append(
        '<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4C93FF" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#4C93FF" stop-opacity=".30"/></linearGradient>'
    )
    s.add(f'<g clip-path="url(#fr)"><rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" fill="{PANEL}"/>')
    portrait(s, x + pad, y + pad * 0.6, inner)
    s.add(f'<g style="--h:{ph + pad:.0f}px"><rect class="scan" x="{x}" y="{y}" width="{w}" height="120" fill="url(#beam)"/></g>')
    fy = y + pad * 0.6 + ph
    s.add(f'<rect x="{x}" y="{fy:.1f}" width="{w}" height="{foot:.1f}" fill="{PANEL}"/><path d="M{x + pad} {fy:.1f}h{inner}" stroke="{LINE}" stroke-width="1.5"/>')
    col = inner / 2
    for i, (v, k) in enumerate(FACTS):
        fx, top = x + pad + (i % 2) * (col + small * 0.6), fy + (i // 2) * small * 3.7
        s.add(s.text(v, fx, top + small * 2.0, fact, WHITE), s.text(k, fx, top + small * 3.45, small, SOFT))
    s.add(f'<path d="M{x + pad + col - small * .5:.1f} {fy + small:.1f}v{small * 6.4:.1f}" stroke="{LINE}" stroke-width="1.5"/>')
    s.add(f'</g><rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="14" fill="none" stroke="#27406F" stroke-width="1.5"/>')
    return h


def rail(s, x, y, w, size):
    """Blue line with a light running along it, and the working loop in a pill."""
    pw = sum(width(word, size, "mono") for word in LOOP) + 3 * width(" → ", size) + size * 2.6
    ph = size * 2.6
    px = x + (w - pw) / 2
    s.defs.append(f'<clipPath id="rail"><rect x="{x}" y="{y - 3}" width="{w}" height="6" rx="3"/></clipPath>')
    s.defs.append('<linearGradient id="lite"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>')
    s.add(f'<g clip-path="url(#rail)" style="--w:{w}px"><rect x="{x}" y="{y - 3}" width="{w}" height="6" fill="{BLUE}"/>'
          f'<rect class="run" x="{x}" y="{y - 3}" width="220" height="6" fill="url(#lite)"/></g>')
    s.add(f'<rect x="{px:.1f}" y="{y - ph / 2:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="{ph / 2:.1f}" fill="{PANEL}" stroke="#27406F" stroke-width="1.5"/>')
    tx = px + size * 1.3
    for i, word in enumerate(LOOP):
        g = s.text(word, tx, y + size * 0.35, size, SOFT, "mono")
        s.add(g.replace(f'fill="{SOFT}"', f'class="step" style="animation-delay:{-6 + 1.5 * i:.1f}s"'))
        tx += width(word, size, "mono")
        if i < 3:
            s.add(s.text(" → ", tx, y + size * 0.35, size, BLUE))
            tx += width(" → ", size)


LABEL = "Mourad Hammale, AI and ML engineer at Tranchify. I build AI agents that hold up in production. " + TOPICS + "."


def hero():
    s = Svg(1200, 640, LABEL, HERO_CSS, 24, (960, 270, 620))
    s.mixed([("Mourad ", "serif", WHITE), ("Hammale", "italic", BLUE)], 58, 130, 85)
    s.add(s.text(TAG, 62, 196, 22, SOFT, "mono"))
    s.mixed([("I build AI agents that", "serif", WHITE)], 60, 302, 57)
    s.mixed([("hold up in production.", "italic", BLUE)], 60, 368, 57)
    s.add(s.text("Agentic AI · LLMOps · Machine learning", 62, 440, 26, GREY))
    s.add(s.text("Fine-tuning, retrieval and applied research", 62, 478, 26, GREY))
    frame(s, 786, 44, 354, 18, 17, 13.5)
    rail(s, 60, 582, 1080, 19)
    return s


def hero_phone():
    s = Svg(720, 1370, LABEL, HERO_CSS, 32, (360, 830, 620))
    s.mixed([("Mourad ", "serif", WHITE), ("Hammale", "italic", BLUE)], 42, 122, 77)
    s.add(s.text(TAG, 46, 184, 27, SOFT, "mono"))
    s.mixed([("I build AI agents that", "serif", WHITE)], 44, 284, 62)
    s.mixed([("hold up in production.", "italic", BLUE)], 44, 354, 62)
    s.add(s.text(TOPICS, 46, 420, 32, GREY))
    frame(s, 84, 466, 552, 26, 27, 22)
    rail(s, 44, 1302, 632, 24)
    return s


# ------------------------------------------------------------------ project cards
CARD_W, CARD_H = 418, 262  # two fit side by side on GitHub, one per line on a phone
CARD_CSS = (
    ".spin{animation:spin 10s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
    ".bar{animation:bar 1.2s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center}@keyframes bar{from{transform:scaleY(.4)}}"
    ".grow{animation:grow 1.1s cubic-bezier(.2,.8,.2,1) both;transform-box:fill-box;transform-origin:bottom}@keyframes grow{from{transform:scaleY(.6)}}"
    ".blip{animation:blip 3s ease-in-out infinite}@keyframes blip{0%,60%,100%{opacity:1}80%{opacity:.25}}"
    ".flow{stroke-dasharray:4 7;animation:flow 1.1s linear infinite}@keyframes flow{to{stroke-dashoffset:-11}}"
    ".sweep{animation:sweep 4s ease-in-out infinite alternate}@keyframes sweep{from{transform:translateY(-44px)}to{transform:translateY(44px)}}"
)


def m_loop():
    """Generator, reflector and curator circling one playbook."""
    out = f'<circle r="44" fill="none" stroke="{DEEP}" stroke-width="2" class="flow"/>'
    out += "".join(f'<rect x="-15" y="{-13 + i * 9}" width="{w}" height="4" rx="2" fill="{ICE}"/>' for i, w in enumerate([30, 22, 30, 16]))
    return out + '<g class="spin">' + "".join(f'<circle cx="{x}" cy="{y}" r="8.5" fill="{c}"/>' for x, y, c in [(0, -44, WHITE), (38.1, 22, BLUE), (-38.1, 22, BLUE)]) + "</g>"


def m_bars():
    """nDCG@5 on 200 queries, to scale from zero: text 0.443, page images 0.500, both 0.520."""
    out = f'<path d="M-56 50H56" stroke="{LINE}" stroke-width="2"/>'
    for i, (v, c) in enumerate([(0.4426, DEEP), (0.5002, DEEP), (0.5201, ICE)]):
        h = v * 180
        out += f'<rect class="grow" style="animation-delay:{i * .12:.2f}s" x="{-50 + i * 36}" y="{50 - h:.1f}" width="28" height="{h:.1f}" rx="3" fill="{c}"/>'
    return out


def m_wave():
    hs = [20, 46, 78, 34, 96, 60, 28, 72, 88, 42, 58, 22]
    return "".join(
        f'<rect class="bar" style="animation-delay:-{(i * .37) % 1.2:.2f}s" x="{-56 + i * 9.6:.1f}" y="{-h / 2}" width="5" height="{h}" rx="2.5" fill="{[DEEP, BLUE, ICE][(h > 40) + (h > 70)]}"/>'
        for i, h in enumerate(hs)
    )


def m_layers():
    """Twelve teacher layers, four student layers."""
    out = "".join(f'<rect x="-56" y="{-50 + i * 8.6:.1f}" width="54" height="5" rx="2.5" fill="{DEEP}"/>' for i in range(12))
    out += f'<path class="flow" d="M4 0H26" stroke="{BLUE}" stroke-width="2"/>'
    return out + "".join(f'<rect class="blip" style="animation-delay:{i * .25:.2f}s" x="32" y="{-15.4 + i * 8.6:.1f}" width="26" height="5" rx="2.5" fill="{ICE}"/>' for i in range(4))


def m_hub():
    pts = [(-42, -36), (42, -36), (-42, 36), (42, 36)]
    out = "".join(f'<path class="flow" d="M0 0L{x} {y}" stroke="{BLUE}" stroke-width="2"/>' for x, y in pts)
    out += "".join(f'<circle class="blip" style="animation-delay:{i * .7:.1f}s" cx="{x}" cy="{y}" r="10" fill="{BLUE}"/>' for i, (x, y) in enumerate(pts))
    return out + f'<circle r="19" fill="{PANEL}" stroke="{ICE}" stroke-width="2.5"/><circle r="8" fill="{ICE}"/>'


def m_watch():
    """A page of blocks being scanned; the changed ones light up."""
    hot = {(1, 0), (2, 2), (0, 3)}
    out = f'<rect x="-52" y="-52" width="104" height="104" rx="8" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'
    for r in range(4):
        for c in range(3):
            h = (c, r) in hot
            out += f'<rect{" class=blip".replace("blip", chr(34) + "blip" + chr(34)) if h else ""} x="{-42 + c * 29}" y="{-41 + r * 22}" width="25" height="15" rx="3" fill="{ICE if h else DIM}"/>'
    return out + f'<rect class="sweep" x="-60" y="-1.5" width="120" height="3" rx="1.5" fill="{BLUE}"/>'


CARDS = [
    ("context", "SELF-IMPROVING AGENTS", m_loop, ["Agentic Context", "Engineering"],
     "One agent answers, one reviews the mistakes, one writes the lesson into a playbook. The next answer starts from it.",
     "FastAPI · Streamlit · multi-LLM"),
    ("hermes", "MULTIMODAL RETRIEVAL", m_bars, ["Hermes RAG"],
     "Searches pharmaceutical documents by text and by page image. Together they lift nDCG@5 from 0.443 to 0.520.",
     "ColPali · LangGraph · Qdrant"),
    ("watchbot", "SCHEDULED LLM AGENT", m_watch, ["Watchbot"],
     "Reads a list of websites every week, asks an LLM what changed since last time, and emails me the report.",
     "Firecrawl · GitHub Actions · Python"),
    ("darija", "SPEECH", m_wave, ["Darija", "text to speech"],
     "SpeechT5 fine-tuned to speak Moroccan Arabic. Type a sentence in the live demo and listen to it.",
     "SpeechT5 · Transformers · Gradio"),
    ("distill", "MODEL COMPRESSION", m_layers, ["DiT teaches", "LayoutLMv3"],
     "A large vision model trains a small document classifier: 4 layers in place of 12, reading text, layout and image.",
     "PyTorch · Transformers · RVL-CDIP"),
    ("hr", "AGENT ORCHESTRATION", m_hub, ["HR-AgentHub"],
     "Four specialised agents and one orchestrator: skill gaps, job matching, training suggestions and turnover risk.",
     "LangGraph · FastAPI · Docker"),
]


def card(kind, motif, title, desc, tech):
    s = Svg(CARD_W, CARD_H, f"{' '.join(title)}. {desc}", CARD_CSS, 16, (CARD_W - 84, 84, 210))
    s.add(f'<g transform="translate({CARD_W - 84} 88)">{motif()}</g>')
    s.add(s.text(f"[ {kind} ]", 24, 41, 12, SOFT, "mono"))
    for i, line in enumerate(title):
        s.add(s.text(line, 23, 82 + i * 34, 33, WHITE if i == 0 and len(title) > 1 or len(title) == 1 else BLUE, "serif" if i == 0 else "italic"))
    for i, line in enumerate(wrap(desc, 15, CARD_W - 50)):
        s.add(s.text(line, 24, 172 + i * 21, 15, GREY))
    s.add(s.text(tech, 24, 242, 12, BLUE, "mono"), s.text("↗", CARD_W - 22, 243, 18, WHITE, anchor="end"))
    return s


# ------------------------------------------------------------------ feature: log verifier
F_TITLE = [("Agentic ", "serif", WHITE), ("Log Verifier", "italic", BLUE)]
F_DESC = ("A team of agents that reads raw product logs, finds the errors that keep coming back, "
          "diagnoses the root cause, writes a patch and runs the tests. Each run leaves a lesson for the next one.")
F_TECH = "LangGraph · Gemini · ACE playbook"
STEPS = ["read logs", "find error", "diagnose", "write patch", "run tests", "learn"]
F_CSS = CARD_CSS + (
    ".on{animation:on 9s infinite both}@keyframes on{0%{opacity:0}2%,15%{opacity:1}19%,100%{opacity:0}}"
)


def steps(s, x, y, w, size, cols):
    """Six agents in a ring of boxes; the active one lights up in turn."""
    gap = size * 1.9
    bw = (w - gap * (cols - 1)) / cols
    bh = size * 3
    rows = 6 // cols
    order = []
    for r in range(rows):
        cs = range(cols) if r % 2 == 0 else reversed(range(cols))
        order += [(x + c * (bw + gap), y + r * (bh + gap * 1.15)) for c in cs]
    for i in range(6):
        (ax, ay), (bx, by) = order[i], order[(i + 1) % 6]
        if i == 5 and cols == 2:
            break
        if ay == by:
            d = f"M{ax + bw} {ay + bh / 2}H{bx}" if bx > ax else f"M{ax} {ay + bh / 2}H{bx + bw}"
        else:
            d = f"M{ax + bw / 2} {ay + bh}V{by}" if by > ay else f"M{ax + bw / 2} {ay}V{by + bh}"
        s.add(f'<path class="flow" d="{d}" stroke="{BLUE}" stroke-width="2" fill="none"/>')
    for i, ((bx, by), name) in enumerate(zip(order, STEPS)):
        box = f'x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="8"'
        cx, cy = bx + bw / 2, by + bh / 2 + size * 0.34
        s.add(f'<rect {box} fill="{PANEL}" stroke="#27406F" stroke-width="1.5"/>', s.text(name, cx, cy, size, GREY, "mono", "middle"))
        cls = "on" if i == 0 else "on alt"
        s.add(f'<g class="{cls}" style="animation-delay:{-9 + 1.5 * i if i else -.3:.1f}s"><rect {box} fill="{BLUE}"/>{s.text(name, cx, cy, size, BG, "mono", "middle")}</g>')
    return rows * bh + (rows - 1) * gap * 1.15


def feature():
    s = Svg(1200, 372, "Agentic Log Verifier. " + F_DESC, F_CSS, 22, (900, 170, 520))
    s.add(s.text("[ WITH ILLUIN TECHNOLOGIES ]", 36, 60, 17, SOFT, "mono"))
    s.mixed(F_TITLE, 34, 124, 57)
    for i, line in enumerate(wrap(F_DESC, 21.5, 480)):
        s.add(s.text(line, 36, 176 + i * 30, 21.5, GREY))
    s.add(s.text(F_TECH, 36, 344, 17, BLUE, "mono"))
    steps(s, 590, 118, 572, 17, 3)
    return s


def feature_phone():
    s = Svg(720, 850, "Agentic Log Verifier. " + F_DESC, F_CSS, 28, (420, 560, 560))
    s.add(s.text("[ WITH ILLUIN TECHNOLOGIES ]", 42, 72, 21, SOFT, "mono"))
    s.mixed(F_TITLE, 40, 142, 62)
    for i, line in enumerate(wrap(F_DESC, 27, 636)):
        s.add(s.text(line, 42, 200 + i * 38, 27, GREY))
    steps(s, 42, 420, 636, 23, 2)
    s.add(s.text(F_TECH, 42, 808, 21, BLUE, "mono"))
    return s


# ------------------------------------------------------------------ stack
STACK = [
    ("Coding agents", ["Claude Code", "Codex", "Hermes Agent", "DeepSeek Harness", "Orca", "Cursor"]),
    ("Agent frameworks", ["LangGraph", "LangChain", "Google ADK", "MCP", "LlamaIndex", "Pydantic AI"]),
    ("Models", ["Claude", "OpenAI", "Gemini", "OpenRouter", "Hugging Face"]),
    ("Local models", ["Ollama", "llama.cpp", "LM Studio", "vLLM", "Unsloth", "Open WebUI"]),
    ("Data and retrieval", ["Qdrant", "FAISS", "PostgreSQL", "Redis", "Supabase", "Firecrawl"]),
    ("LLMOps and cloud", ["Vertex AI", "Vercel", "Google Cloud", "Azure", "Docker", "Kubernetes", "GitHub Actions", "Langfuse", "MLflow"]),
    ("Machine learning", ["PyTorch", "Transformers", "TensorFlow", "scikit-learn", "OpenCV", "Weights & Biases", "Gradio"]),
    ("Engineering", ["Python", "FastAPI", "TypeScript", "React", "Next.js", "Flutter", "Streamlit", "Rust", "Rails"]),
    ("Workspace", ["Notion", "GitHub", "Linear", "Jupyter"]),
]
with open(os.path.join(HERE, "logos.json"), encoding="utf-8") as f:
    LOGOS = json.load(f)


def logo(name, x, y, size, fill):
    """One-colour logo, fitted into a square."""
    g = LOGOS[name]
    vx, vy, vw, vh = g["v"]
    k = size / max(vw, vh)
    rule = ' fill-rule="evenodd"' if g.get("e") else ""
    inner = "".join(f'<path d="{d}"/>' for d in g["d"])
    if g.get("t"):
        inner = f'<g transform="{g["t"]}">{inner}</g>'
    ox, oy = x + (size - vw * k) / 2 - vx * k, y + (size - vh * k) / 2 - vy * k
    return f'<g fill="{fill}"{rule} transform="translate({ox:.2f} {oy:.2f}) scale({k:.4f})">{inner}</g>'


def stack(w, left, size, pad, stacked):
    s = Svg(w, 10, "Stack. " + ". ".join(f"{g}: {', '.join(i)}" for g, i in STACK) + ".", "", 24, (w * 0.8, 120, w * 0.7))
    chip, gap, name_size, icon = size * 2.3, size * 0.5, size * 1.42, size * 1.15
    y = pad
    for r, (name, items) in enumerate(STACK):
        if r:
            s.add(f'<path d="M{pad} {y - size * .85:.1f}H{w - pad}" stroke="{LINE}" stroke-width="1.5"/>')
        if stacked:
            s.add(s.text(name, pad, y + size * 1.1, name_size, WHITE, "italic"))
            y += size * 1.9
        else:
            s.add(s.text(name, pad, y + chip * 0.66, name_size, WHITE, "italic"))
        x = left
        for it in items:
            cw = width(it, size) + icon + size * 1.75
            if x + cw > w - pad:
                x, y = left, y + chip + gap
            s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{chip:.1f}" rx="9" fill="{PANEL}" stroke="#27406F" stroke-width="1.5"/>')
            s.add(logo(it, x + size * 0.65, y + (chip - icon) / 2, icon, BLUE), s.text(it, x + size * 1.1 + icon, y + chip * 0.65, size, "#DCE8FF"))
            x += cw + gap
        y += chip + size * 1.7
    s.h = round(y - size * 1.7 + pad)
    return s


LINKS = [("linkedin", "LinkedIn", True), ("huggingface", "Hugging Face", False), ("repositories", "All repositories", False)]


def button(label, solid):
    w = round(width(label, 14, "mono") + 58)
    s = Svg(w, 40, label, "", 20)
    s.add(f'<rect width="{w}" height="40" fill="{BLUE if solid else PANEL}"/>')
    s.add(s.text(label, 20, 25, 14, BG if solid else ICE, "mono"), s.text("↗", w - 17, 26, 16, BG if solid else BLUE, anchor="end"))
    return s


if __name__ == "__main__":
    out = sys.argv[1]
    save = lambda svg, name: svg.save(os.path.join(out, name + ".svg"))
    save(hero(), "hero")
    save(hero_phone(), "hero-phone")
    save(feature(), "project-logs")
    save(feature_phone(), "project-logs-phone")
    for name, *rest in CARDS:
        save(card(*rest), f"project-{name}")
    save(stack(1200, 266, 17.2, 44, False), "stack")
    save(stack(720, 42, 26, 46, True), "stack-phone")
    for name, label, solid in LINKS:
        save(button(label, solid), f"link-{name}")

"""Build assets/terminal.svg: a terminal where the profile photo "compiles" into ASCII art.

Usage: python3 tools/build_terminal.py assets/avatar.png assets/terminal.svg [--static]
--static drops the animations (for previews / screenshots).
"""

import sys
from html import escape

from PIL import Image, ImageEnhance, ImageFilter

# ---------- layout ----------
W, H = 1000, 620
COLS = 100
CHAR_W = 3.6  # px per char in the portrait
LINE_H = 6.6  # px per row in the portrait
PORTRAIT_X, PORTRAIT_Y = 28, 70
CROP = (98, 18, 368, 410)  # left, top, right, bottom in the 460x460 photo
NAME = "HAMMALEMOURAD"
CODE = (
    "import torch;model=AutoModel.from_pretrained();fn main(){let x=vec![];}"
    "rails g model Post;useState(0);loss.backward();cargo build --release;"
)

# head ellipse + shoulders: the subject is drawn bright, the rest is dim "noise"
HEAD = (232, 158, 82, 112)  # cx, cy, rx, ry in photo pixels


def in_subject(px, py):
    cx, cy, rx, ry = HEAD
    if ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1:
        return True
    if py >= 255:  # neck + shoulders widen downwards
        half = 45 + (py - 255) * 1.25
        return abs(px - 232) <= min(half, 170)
    return False


def build_rows(path):
    img = Image.open(path).convert("RGB")
    img = img.crop(CROP)
    cw, ch = img.size
    rows = round(COLS * (ch / cw) * (CHAR_W / LINE_H))
    img = ImageEnhance.Contrast(img).enhance(1.15)
    img = ImageEnhance.Color(img).enhance(1.25)
    img = img.filter(ImageFilter.SHARPEN)
    small = img.resize((COLS, rows), Image.LANCZOS)
    gray = small.convert("L")

    out = []
    name_i = code_i = 0
    for y in range(rows):
        row = []
        for x in range(COLS):
            px = CROP[0] + (x + 0.5) * cw / COLS
            py = CROP[1] + (y + 0.5) * ch / rows
            subject = in_subject(px, py)
            lum = gray.getpixel((x, y)) / 255
            if subject:
                # the portrait is written with the name itself; colour carries the picture
                ch_ = NAME[name_i % len(NAME)]
                name_i += 1
            else:
                ch_ = CODE[code_i % len(CODE)] if lum > 0.18 else " "
                code_i += 1
            r, g, b = small.getpixel((x, y))
            if subject:
                # lift dark tones so hair / suit stay readable on the dark terminal
                r, g, b = (min(255, int(255 * (v / 255) ** 0.8) + 14) for v in (r, g, b))
                col = "#%02x%02x%02x" % (r & 0xF0, g & 0xF0, b & 0xF0)
                op = 1.0
            else:
                col = "#3b82f6"
                op = 0.28
            row.append((ch_, col, op))
        out.append(row)
    return out


def row_svg(row, y, idx):
    """One <text> per row, consecutive chars with the same colour merged in one tspan."""
    parts, run, cur = [], "", None
    for ch_, col, op in row:
        key = (col, op)
        if key != cur and run:
            parts.append((run, cur))
            run = ""
        cur = key
        run += ch_
    if run:
        parts.append((run, cur))
    spans = "".join(
        f'<tspan fill="{c}"{"" if o == 1 else f" fill-opacity={chr(34)}{o}{chr(34)}"}>{escape(t)}</tspan>'
        for t, (c, o) in parts
    )
    length = COLS * CHAR_W
    return (
        f'<text class="pr r{idx}" x="{PORTRAIT_X}" y="{y:.1f}" textLength="{length:.1f}" '
        f'lengthAdjust="spacingAndGlyphs" xml:space="preserve">{spans}</text>'
    )


# ---------- right pane text ----------
RX = PORTRAIT_X + COLS * CHAR_W + 34
COMPILE = [
    ("Compiling", "python", "data · ml core"),
    ("Compiling", "pytorch", "deep learning · vision · speech"),
    ("Compiling", "transformers", "llms · rag · ai agents"),
    ("Compiling", "rust", "fast, safe systems"),
    ("Compiling", "ruby-on-rails", "apis that ship"),
    ("Compiling", "react", "interfaces people enjoy"),
    ("Optimizing", "model", "distillation · quantization"),
    ("Linking", "portrait.ascii", ""),
]
INFO = [
    ("Role", "AI Engineer · CentraleSupélec"),
    ("Focus", "Generative AI · LLMs · Agents"),
    ("Research", "Distillation · Quantization · Continual learning"),
    ("Languages", "Python · Rust · Ruby · TypeScript"),
    ("Stack", "PyTorch · Hugging Face · Rails · React"),
    ("Building", "LegalTech · HealthTech · FinTech"),
    ("Uptime", "always shipping"),
]

T_PROMPT = 0.3
T_COMPILE = 1.6
STEP = 0.32
T_PORTRAIT = T_COMPILE + 5 * STEP
T_FINISH = T_COMPILE + len(COMPILE) * STEP + 0.2


def build(path, static):
    rows = build_rows(path)
    n = len(rows)
    row_dur = 3.2 / n
    t_info = max(T_FINISH + 0.5, T_PORTRAIT + n * row_dur - 0.6)

    css = []
    body = []

    # window
    body.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="url(#bg)" stroke="#1f2a44"/>')
    body.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="38" rx="14" fill="#0d1424"/>')
    body.append(f'<rect x="0.5" y="24" width="{W-1}" height="15" fill="#0d1424"/>')
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        body.append(f'<circle cx="{24 + i*20}" cy="19.5" r="6" fill="{c}"/>')
    body.append(f'<text x="{W/2}" y="24" class="mono dim" text-anchor="middle" font-size="12.5">mourad@hammale: ~/profile — zsh</text>')

    # prompt typed
    prompt = "cargo run --release --bin mourad"
    body.append(
        f'<text x="{RX}" y="70" class="mono" font-size="14"><tspan fill="#22d3ee">~/profile</tspan>'
        f'<tspan fill="#a78bfa"> ❯ </tspan><tspan fill="#e5e7eb">{prompt}</tspan></text>'
    )
    body.append(f'<rect class="typer" x="{RX + 96}" y="56" width="300" height="20" fill="#0a0f1c"/>')
    css.append(f".typer{{animation:type 1s steps({len(prompt)}) {T_PROMPT}s both}}")
    css.append("@keyframes type{from{transform:translateX(0);width:300px}to{transform:translateX(300px);width:0}}")

    # compile log
    y = 102
    for i, (verb, name, note) in enumerate(COMPILE):
        cls = f"c{i}"
        verb_col = "#a78bfa" if verb == "Optimizing" else ("#facc15" if verb == "Linking" else "#22c55e")
        body.append(
            f'<text class="mono ln {cls}" x="{RX}" y="{y}" font-size="13.5" xml:space="preserve">'
            f'<tspan fill="{verb_col}" font-weight="700">{verb:>10}</tspan>'
            f'<tspan fill="#e5e7eb">  {escape(name)}</tspan>'
            f'<tspan fill="#64748b">{("  ▸ " + escape(note)) if note else ""}</tspan></text>'
        )
        css.append(f".{cls}{{animation-delay:{T_COMPILE + i*STEP:.2f}s}}")
        y += 21
    # progress bar under the log
    bar_w = 300
    body.append(f'<rect x="{RX}" y="{y-6}" width="{bar_w}" height="6" rx="3" fill="#1e293b"/>')
    body.append(f'<rect class="bar" x="{RX}" y="{y-6}" width="{bar_w}" height="6" rx="3" fill="url(#grad)"/>')
    css.append(f".bar{{transform-origin:{RX}px 0;animation:grow {T_FINISH - T_COMPILE:.2f}s linear {T_COMPILE}s both}}")
    css.append("@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}")
    y += 18
    body.append(
        f'<text class="mono ln fin" x="{RX}" y="{y}" font-size="13.5" xml:space="preserve">'
        f'<tspan fill="#22c55e" font-weight="700">  Finished</tspan>'
        f'<tspan fill="#e5e7eb"> release [optimized] target · 0 warnings</tspan></text>'
    )
    css.append(f".fin{{animation-delay:{T_FINISH:.2f}s}}")

    # neofetch-style card
    y += 40
    body.append(
        f'<text class="mono ln i0" x="{RX}" y="{y}" font-size="17" font-weight="700">'
        f'<tspan fill="#22d3ee">hammale</tspan><tspan fill="#e5e7eb">@</tspan><tspan fill="#a78bfa">mourad</tspan></text>'
    )
    css.append(f".i0{{animation-delay:{t_info:.2f}s}}")
    y += 10
    body.append(f'<rect class="ln i0" x="{RX}" y="{y}" width="{len("hammale@mourad")*10.3:.0f}" height="1.5" fill="#334155"/>')
    y += 26
    for j, (k, v) in enumerate(INFO, start=1):
        body.append(
            f'<text class="mono ln i{j}" x="{RX}" y="{y}" font-size="14" xml:space="preserve">'
            f'<tspan fill="#22d3ee" font-weight="700">{k}:</tspan><tspan fill="#e5e7eb">{" " * (11 - len(k))}{escape(v)}</tspan></text>'
        )
        css.append(f".i{j}{{animation-delay:{t_info + j*0.18:.2f}s}}")
        y += 23
    # colour blocks
    y += 6
    j = len(INFO) + 1
    for k, c in enumerate(("#ef4444", "#f97316", "#facc15", "#22c55e", "#22d3ee", "#3b82f6", "#a78bfa", "#ec4899")):
        body.append(f'<rect class="ln i{j}" x="{RX + k*30}" y="{y}" width="26" height="14" rx="2" fill="{c}"/>')
    css.append(f".i{j}{{animation-delay:{t_info + j*0.18:.2f}s}}")
    t_end = t_info + j * 0.18 + 0.4

    # final prompt + blinking cursor
    y += 46
    body.append(
        f'<text class="mono ln end" x="{RX}" y="{y}" font-size="14"><tspan fill="#22d3ee">~/profile</tspan>'
        f'<tspan fill="#a78bfa"> ❯ </tspan></text>'
    )
    body.append(f'<rect class="ln end cur" x="{RX + 98}" y="{y-13}" width="9" height="16" fill="#e5e7eb"/>')
    css.append(f".end{{animation-delay:{t_end:.2f}s}}")
    css.append(f".cur{{animation:show .3s {t_end:.2f}s both,blink 1s steps(1) {t_end:.2f}s infinite}}")
    css.append("@keyframes blink{50%{opacity:0}}")

    # portrait rows + scan line
    for i, row in enumerate(rows):
        body.append(row_svg(row, PORTRAIT_Y + i * LINE_H, i))
        css.append(f".r{i}{{animation-delay:{T_PORTRAIT + i*row_dur:.2f}s}}")
    ph = n * LINE_H
    body.append(
        f'<rect class="scan" x="{PORTRAIT_X - 6}" y="{PORTRAIT_Y - 10}" width="{COLS*CHAR_W + 12}" height="3" fill="#22d3ee" opacity="0.8"/>'
    )
    css.append(
        f".scan{{animation:scan {n*row_dur:.2f}s linear {T_PORTRAIT}s both}}"
        f"@keyframes scan{{0%{{transform:translateY(0);opacity:0}}2%{{opacity:.9}}97%{{opacity:.9}}100%{{transform:translateY({ph:.0f}px);opacity:0}}}}"
    )
    body.append(
        f'<text x="{PORTRAIT_X + COLS*CHAR_W/2:.0f}" y="{PORTRAIT_Y + ph + 22:.0f}" class="mono ln end" '
        f'text-anchor="middle" font-size="11.5" fill="#64748b">portrait.ascii · {COLS}×{n} · built from pixels</text>'
    )

    css.insert(0, ".ln,.pr{animation:show .25s ease-out both}")
    css.insert(1, "@keyframes show{from{opacity:0}to{opacity:1}}")
    css.insert(2, ".mono{font-family:ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace}")
    css.insert(3, ".pr{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:6.4px;font-weight:800}")
    css.insert(4, ".dim{fill:#94a3b8}")
    if static:
        css = [c for c in css if not c.startswith((".ln,", ".typer", ".bar", ".scan", ".cur")) and "animation-delay" not in c]
        css.append(".typer,.scan{display:none}")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="Terminal: Hammale Mourad\'s portrait compiling into ASCII art, then a profile summary">'
        "<defs>"
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a0f1c"/><stop offset="1" stop-color="#0b1020"/></linearGradient>'
        '<linearGradient id="grad" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>'
        "</defs>"
        f"<style>{''.join(css)}</style>"
        + "".join(body)
        + "</svg>"
    )


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    svg = build(src, "--static" in sys.argv)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(svg)
    print(dst, f"{len(svg)/1024:.0f} KB")

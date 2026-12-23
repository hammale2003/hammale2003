"""Shared drawing helpers for the profile artwork.

GitHub shows README images without web fonts, so every word is drawn from the outlines in
glyphs.json (Newsreader, Geist and Geist Mono, all under the SIL Open Font License).
Plain Python, no dependencies.
"""

import json
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "glyphs.json"), encoding="utf-8") as f:
    FONTS = json.load(f)

BG = "#060A13"
PANEL = "#0B1120"
LINE = "#1D2A45"
DIM = "#17233D"
WHITE = "#F3F7FF"
GREY = "#A3AEC4"
SOFT = "#7C89A3"
BLUE = "#4C93FF"
DEEP = "#1F5FD6"
ICE = "#B9D6FF"


class Svg:
    def __init__(self, w, h, label, css="", radius=20, glow=None):
        self.w, self.h, self.label, self.css, self.radius, self.glow = w, h, label, css, radius, glow
        self.body, self.defs, self.used = [], [], set()

    def add(self, *parts):
        self.body.extend(parts)

    def text(self, s, x, y, size, fill, font="text", anchor="start", track=0):
        """Return a group of glyph outlines; (x, y) is the baseline point."""
        table = FONTS[font]
        pen, uses = 0, []
        for i, c in enumerate(s):
            if c != " ":
                self.used.add((font, c))
                uses.append(f'<use href="#{gid(font, c)}" x="{pen:g}"/>')
            pen += table["g"][c][0] + track + (table["k"].get(s[i : i + 2], 0) if i + 1 < len(s) else 0)
        k = size / 1000
        x -= {"start": 0, "middle": pen * k / 2, "end": pen * k}[anchor]
        return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:g})">{"".join(uses)}</g>'

    def mixed(self, parts, x, y, size):
        """Serif line made of (words, font, colour) parts, for the roman and italic mix."""
        for s, font, fill in parts:
            self.add(self.text(s, x, y, size, fill, font))
            x += width(s, size, font)
        return x

    def render(self):
        glyphs = "".join(f'<path id="{gid(f, c)}" d="{FONTS[f]["g"][c][1]}"/>' for f, c in sorted(self.used))
        calm = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.alt{opacity:0}}"
        ground = f'<rect width="{self.w}" height="{self.h}" fill="{BG}"/>'
        if self.glow:
            cx, cy, r = self.glow
            self.defs.append(
                f'<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r}">'
                '<stop offset="0" stop-color="#1C62E8" stop-opacity=".55"/><stop offset=".45" stop-color="#143F9C" stop-opacity=".26"/>'
                '<stop offset="1" stop-color="#0B1F4D" stop-opacity="0"/></radialGradient>'
            )
            ground += f'<rect width="{self.w}" height="{self.h}" fill="url(#glow)"/>'
        r = self.radius
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.label)}">'
            f"<style>{self.css}{calm}</style><defs>{glyphs}{''.join(self.defs)}"
            f'<clipPath id="card"><rect width="{self.w}" height="{self.h}" rx="{r}"/></clipPath></defs>'
            f'<g clip-path="url(#card)">{ground}{"".join(self.body)}</g>'
            f'<rect x=".75" y=".75" width="{self.w - 1.5}" height="{self.h - 1.5}" rx="{r - .75}" fill="none" stroke="{LINE}" stroke-width="1.5"/></svg>'
        )

    def save(self, path):
        svg = self.render()
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(os.path.basename(path), f"{len(svg) / 1024:.0f} KB")


def gid(font, c):
    return f"{font[0]}{ord(c):x}"


def width(s, size, font="text"):
    table = FONTS[font]
    total = sum(table["g"][c][0] for c in s) + sum(table["k"].get(s[i : i + 2], 0) for i in range(len(s) - 1))
    return total * size / 1000


def wrap(s, size, limit, font="text"):
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if width(trial, size, font) > limit and line:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]

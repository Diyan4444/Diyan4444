"""Shared theme, font embedding and SVG helpers for the Diyan4444 profile README.

Theme: "Midnight Compiler". Every graphic is rendered twice (dark + light) and the
README picks one with <picture> + prefers-color-scheme, which follows GitHub's theme.
Fonts (JetBrains Mono + Inter) are subset per SVG and embedded as base64 woff2, so the
graphics look identical everywhere and never request anything from the network.
"""
from __future__ import annotations

import base64
import html
import io
import os
import re

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")
FONT_DIR = os.path.join(HERE, "fonts")

FONTS = {
    "mono4": ("JBM", 400, "jetbrains-mono-latin-400-normal.woff2"),
    "mono5": ("JBM", 500, "jetbrains-mono-latin-500-normal.woff2"),
    "mono7": ("JBM", 700, "jetbrains-mono-latin-700-normal.woff2"),
    "sans4": ("INTR", 400, "inter-latin-400-normal.woff2"),
    "sans5": ("INTR", 500, "inter-latin-500-normal.woff2"),
    "sans6": ("INTR", 600, "inter-latin-600-normal.woff2"),
}
MONO = "JBM, 'JetBrains Mono', Consolas, 'Courier New', monospace"
SANS = "INTR, Inter, 'Segoe UI', Helvetica, Arial, sans-serif"

THEMES = {
    "dark": {
        "bg": "#07080B", "card": "#0E1015", "card2": "#15171E", "line": "#23262F",
        "text": "#ECE7E1", "muted": "#8C8F99", "faint": "#4B4F5A",
        "coral": "#F2404F", "teal": "#FF8A5B", "gold": "#F6C35B", "violet": "#FF6FA3",
        "glow": 0.22,
    },
    "light": {
        "bg": "#FBF8F7", "card": "#FFFFFF", "card2": "#F7F1F0", "line": "#EADFDD",
        "text": "#17181C", "muted": "#5E616B", "faint": "#A7AAB2",
        "coral": "#D3243A", "teal": "#C2501F", "gold": "#A47A10", "violet": "#C02A6B",
        "glow": 0.12,
    },
}
# coral = crimson (primary), teal = ember orange (secondary), gold = achievements, violet = rose (keywords)

_tt: dict[str, TTFont] = {}


def _font(key: str) -> TTFont:
    if key not in _tt:
        _tt[key] = TTFont(os.path.join(FONT_DIR, FONTS[key][2]))
    return _tt[key]


def text_width(s: str, key: str, size: float) -> float:
    f = _font(key)
    cmap = f.getBestCmap()
    hmtx = f["hmtx"]
    upm = f["head"].unitsPerEm
    w = 0
    for ch in s:
        g = cmap.get(ord(ch))
        w += hmtx[g][0] if g else upm * 0.6
    return w * size / upm


def wrap(s: str, key: str, size: float, maxw: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if cur and text_width(trial, key, size) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def _font_css(svg_body: str, keys) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<style[\s\S]*?</style>", "", svg_body)))
    chars = set(text) | set(" 0123456789")
    rules = []
    for key in keys:
        fam, weight, _ = FONTS[key]
        font = TTFont(os.path.join(FONT_DIR, FONTS[key][2]))
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga", "calt"]
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(chars))
        sub.subset(font)
        font.flavor = "woff2"
        buf = io.BytesIO()
        font.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        rules.append(
            f"@font-face{{font-family:{fam};font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
        )
    return "".join(rules)


BASE_CSS = (
    ".m{font-family:%s}.s{font-family:%s}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}" % (MONO, SANS)
)


def svg_doc(w, h, body, css="", title="", fonts=("mono4", "sans4"), defs=""):
    fcss = _font_css(body, fonts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
        f"<defs><style>{fcss}{BASE_CSS}{css}</style>{defs}</defs>{body}</svg>"
    )


def write(name: str, theme: str, svg: str):
    d = os.path.join(ASSETS, theme)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    if old != svg:
        with open(p, "w", encoding="utf-8") as f:
            f.write(svg)
    return p


def card(w, h, t, rx=16, stroke=None, sw=1, fill=None):
    return (
        f'<rect x="{sw/2}" y="{sw/2}" width="{w-sw}" height="{h-sw}" rx="{rx}" '
        f'fill="{fill or t["card"]}" stroke="{stroke or t["line"]}" stroke-width="{sw}"/>'
    )


def mix(hex1: str, hex2: str, a: float) -> str:
    c1 = [int(hex1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    c2 = [int(hex2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x * (1 - a) + y * a):02X}" for x, y in zip(c1, c2))


def lum(hexc: str) -> float:
    r, g, b = [int(hexc.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

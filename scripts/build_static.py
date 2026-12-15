"""Builds the static animated graphics (hero, headers, code card, toolbox, project cards, buttons, footer).

Run once after editing content:  python scripts/build_static.py
Outputs to assets/dark/*.svg and assets/light/*.svg.
"""
from __future__ import annotations

import json
import math
import os
import random

from profile_kit import HERE, THEMES, card, esc, lum, mix, svg_doc, text_width, wrap, write

W = 840

# --------------------------------------------------------------------------- hero

ROLES = [
    "Full-stack web developer",
    "Browser-tool and extension builder",
    "Game dev in Godot",
    "C++ and DSA, every single day",
    "Open-source contributor",
]



def blackhole(t, cx, cy):
    """Animated black hole: tilted accretion disk with rotating spiral arms, photon ring,
    lensed arc, infalling debris and a twinkling starfield."""
    rnd = random.Random(42)
    tilt, squash, R, r0 = -18, 0.40, 190, 30
    defs = (
        '<filter id="bhb" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>'
        '<filter id="bhs" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter>'
        '<filter id="bhr" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '<radialGradient id="disk"><stop offset="0" stop-color="#FFE3C8" stop-opacity="1"/><stop offset=".16" stop-color="#FFB07A" stop-opacity=".95"/>'
        '<stop offset=".3" stop-color="#FF4A3A" stop-opacity=".7"/><stop offset=".55" stop-color="#B3122A" stop-opacity=".35"/>'
        '<stop offset=".8" stop-color="#5A0712" stop-opacity=".15"/><stop offset="1" stop-color="#2A0208" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="halo"><stop offset="0" stop-color="#FF3B3B" stop-opacity=".35"/><stop offset=".5" stop-color="#9E0F22" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="lens" x1="0" x2="1"><stop offset="0" stop-color="#FF4A3A" stop-opacity="0"/><stop offset=".5" stop-color="#FFD2B0" stop-opacity=".95"/><stop offset="1" stop-color="#FF4A3A" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="front"><rect x="-260" y="0" width="520" height="200"/></clipPath>'
    )
    out = []
    # starfield
    for _ in range(70):
        x, y = rnd.uniform(430, 840), rnd.uniform(4, 280)
        if (x - cx) ** 2 + ((y - cy) * 2.2) ** 2 < 150 ** 2:
            continue
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice((.6, .8, 1, 1.3)):.1f}" fill="#FFE9E2" '
                   f'style="animation:tw {rnd.uniform(2, 5):.1f}s {-rnd.uniform(0, 5):.1f}s ease-in-out infinite"/>')
    # breathing halo
    out.append(f'<circle cx="{cx}" cy="{cy}" r="230" fill="url(#halo)" style="transform-origin:{cx}px {cy}px;animation:br 6s ease-in-out infinite"/>')

    def arm(k, th0, th1, steps=90):
        pts = []
        for i in range(steps + 1):
            th = th0 + (th1 - th0) * i / steps
            r = r0 + 8 + (R - r0) * (th / (2.6 * math.pi)) ** 1.1
            a = th + k * math.pi / 2
            pts.append(f"{r * math.cos(a):.1f},{r * math.sin(a):.1f}")
        return "M" + " L".join(pts)

    full = 2.6 * math.pi
    disk = [f'<circle r="{R}" fill="url(#disk)"/>']
    glow, sharp = [], []
    for k in range(4):
        glow.append(f'<path d="{arm(k, 0, full)}" fill="none" stroke="#FF3B3B" stroke-width="9" stroke-opacity=".55" stroke-linecap="round"/>')
        sharp.append(f'<path d="{arm(k, 0, full * .35)}" fill="none" stroke="#FFD8BA" stroke-width="2.2" stroke-opacity=".9"/>')
        sharp.append(f'<path d="{arm(k, full * .3, full * .7)}" fill="none" stroke="#FF6B4A" stroke-width="2.6" stroke-opacity=".75"/>')
        sharp.append(f'<path d="{arm(k, full * .65, full)}" fill="none" stroke="#C81E32" stroke-width="3" stroke-opacity=".55"/>')
    dust = []
    for _ in range(110):
        th = rnd.uniform(0, full)
        r = r0 + 8 + (R - r0) * (th / full) ** 1.1 + rnd.gauss(0, 9)
        a = th + rnd.randint(0, 3) * math.pi / 2 + rnd.gauss(0, .12)
        col = "#FFE3C8" if r < 80 else ("#FF7A55" if r < 130 else "#E2283C")
        dust.append(f'<circle cx="{r * math.cos(a):.1f}" cy="{r * math.sin(a):.1f}" r="{rnd.uniform(.5, 1.6):.1f}" fill="{col}" '
                    f'style="animation:tw {rnd.uniform(1.5, 4):.1f}s {-rnd.uniform(0, 4):.1f}s ease-in-out infinite"/>')
    infall = []
    for i in range(7):
        k = i % 4
        th0 = full * rnd.uniform(.55, 1)
        dur = rnd.uniform(5, 8)
        infall.append(f'<circle r="1.8" fill="#FFD2B0"><animateMotion dur="{dur:.1f}s" begin="{-i * 1.1:.1f}s" repeatCount="indefinite" '
                      f'keyPoints="1;0" keyTimes="0;1" calcMode="linear" path="{arm(k, 0, th0, 60)}"/>'
                      f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.85;1" dur="{dur:.1f}s" begin="{-i * 1.1:.1f}s" repeatCount="indefinite"/></circle>')
    spin = (f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="38s" repeatCount="indefinite"/>')
    out.append(f'<g transform="translate({cx} {cy}) rotate({tilt}) scale(1 {squash})">'
               f'<g>{spin}{"".join(disk)}<g filter="url(#bhb)">{"".join(glow)}</g>'
               f'<g filter="url(#bhs)">{"".join(sharp)}</g>{"".join(dust)}{"".join(infall)}</g></g>')
    # lensed arc of the far side, bent over the top of the hole
    out.append(f'<g transform="translate({cx} {cy}) rotate({tilt})" filter="url(#bhr)" style="animation:pl 4s ease-in-out infinite">'
               f'<path d="M-64 2 A64 52 0 0 1 64 2" fill="none" stroke="url(#lens)" stroke-width="3.2"/>'
               f'<path d="M-50 4 A50 40 0 0 1 50 4" fill="none" stroke="url(#lens)" stroke-width="1.4" opacity=".6"/></g>')
    # event horizon + photon ring
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r0 + 6}" fill="none" stroke="#FFB07A" stroke-width="2" filter="url(#bhr)" style="animation:pl 3s ease-in-out infinite"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r0 + 4}" fill="#000"/>')
    # near side of the disk passing in front of the hole
    out.append(f'<g transform="translate({cx} {cy}) rotate({tilt})"><g clip-path="url(#front)">'
               f'<ellipse rx="{r0 + 30}" ry="{(r0 + 30) * squash:.1f}" fill="none" stroke="#FF7A55" stroke-width="3" stroke-opacity=".85" filter="url(#bhs)"/>'
               f'<ellipse rx="{r0 + 46}" ry="{(r0 + 46) * squash:.1f}" fill="none" stroke="#E2283C" stroke-width="2" stroke-opacity=".5" filter="url(#bhs)"/></g></g>')
    return "".join(out), defs


def hero(t):
    h = 320
    name = "DIYAN SHAH"
    fs, adv = 64, 64 * 0.6
    x0, base = 34, 182
    cmd = "g++ -std=c++20 diyan.cpp -o diyan && ./diyan"
    rnd = random.Random(7)
    glyphs = "#$%&@*+=<>/{}[]01?~"

    css = f"""
.sweep{{animation:sweep 11s linear infinite}}
@keyframes sweep{{from{{transform:translateX(-320px)}}to{{transform:translateX(1180px)}}}}
.fl{{animation:fl 9s ease-in-out infinite alternate}}
@keyframes fl{{from{{transform:translateY(6px)}}to{{transform:translateY(-8px)}}}}
.pn{{animation:pn 3.2s ease-in-out infinite}}
@keyframes pn{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
.lt{{animation:lt .01s both}}
@keyframes lt{{from{{opacity:0}}to{{opacity:1}}}}
.sc{{opacity:0;animation:sc .085s}}
@keyframes sc{{0%,100%{{opacity:1}}}}
.fi{{animation:fi .9s cubic-bezier(.2,.8,.2,1) both}}
@keyframes fi{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
.cur{{animation:fi .01s 4.2s both,bl 1.1s steps(1) 4.2s infinite}}
@keyframes bl{{50%{{opacity:0}}}}
.role{{opacity:0;animation:role 15s ease-in-out infinite}}
@keyframes role{{0%{{opacity:0;transform:translateY(12px)}}3%{{opacity:1;transform:none}}18%{{opacity:1;transform:none}}21%{{opacity:0;transform:translateY(-12px)}}100%{{opacity:0}}}}
.dt{{animation:dt 1.4s ease-in-out infinite}}
@keyframes dt{{0%,100%{{opacity:.2}}50%{{opacity:1}}}}
.tw{{}}@keyframes tw{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
@keyframes br{{0%,100%{{transform:scale(.94);opacity:.8}}50%{{transform:scale(1.06);opacity:1}}}}
@keyframes pl{{0%,100%{{opacity:.75}}50%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.r0{{opacity:1}}}}
"""
    bh_svg, bh_defs = blackhole(t, 676, 150)
    defs = f"""
<radialGradient id="g1" cx="80%" cy="45%" r="55%"><stop offset="0" stop-color="{t['coral']}" stop-opacity=".16"/><stop offset="1" stop-color="{t['coral']}" stop-opacity="0"/></radialGradient>
<linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="{t['text']}" stop-opacity="0"/><stop offset=".5" stop-color="{t['text']}" stop-opacity=".04"/><stop offset="1" stop-color="{t['text']}" stop-opacity="0"/></linearGradient>
<filter id="nglow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="cl"><rect x="1" y="1" width="{W-2}" height="{h-2}" rx="16"/></clipPath>
<clipPath id="tc"><rect x="34" y="50" height="24" width="0"><animate attributeName="width" begin="0.35s" dur="1.9s" fill="freeze" calcMode="discrete" values="{';'.join(str(round(i * 13 * 0.6 + 16, 1)) for i in range(len(cmd) + 1))}"/></rect></clipPath>
{bh_defs}
"""
    b = [card(W, h, t, fill=t["bg"])]
    b.append('<g clip-path="url(#cl)">')
    b.append(f'<rect width="{W}" height="{h}" fill="url(#g1)"/>')
    b.append(bh_svg)
    b.append(f'<rect class="sweep" x="0" y="0" width="300" height="{h}" fill="url(#sw)"/>')

    # window chrome
    for i, op in enumerate((.95, .75, .55)):
        b.append(f'<circle cx="{30 + i * 16}" cy="26" r="5" fill="{t["coral"]}" fill-opacity="{op}"/>')
    b.append(f'<text class="m" x="88" y="30" font-size="11" fill="{t["muted"]}">diyan@vjti: ~/profile</text>')

    # typed command
    b.append(f'<g clip-path="url(#tc)"><text class="m" x="34" y="67" font-size="13" fill="{t["muted"]}" xml:space="preserve"><tspan fill="{t["coral"]}">$ </tspan>{esc(cmd)}</text></g>')
    # compile progress
    b.append(f'<g class="fi" style="animation-delay:2.3s"><text class="m" x="34" y="94" font-size="12" fill="{t["muted"]}">compiling</text>'
             f'<rect x="114" y="87" width="220" height="4" rx="2" fill="{t["line"]}"/>'
             f'<rect x="114" y="87" width="0" height="4" rx="2" fill="{t["coral"]}"><animate attributeName="width" begin="2.4s" dur="0.9s" fill="freeze" values="0;220" keySplines=".4 0 .2 1" calcMode="spline"/></rect></g>')
    b.append(f'<text class="m fi" style="animation-delay:3.3s" x="346" y="94" font-size="12" fill="{t["coral"]}">✓ built in 0.42s</text>')

    # decoded name
    for i, ch in enumerate(name):
        if ch == " ":
            continue
        x = x0 + i * adv
        tf = 3.35 + i * 0.085
        col = t["coral"] if i > 5 else t["text"]
        for k in range(3):
            g = rnd.choice(glyphs)
            b.append(f'<text class="m sc" style="animation-delay:{tf - 0.26 + k * 0.085:.3f}s" x="{x:.1f}" y="{base}" font-size="{fs}" font-weight="700" fill="{t["coral"]}">{esc(g)}</text>')
        glow = ' filter="url(#nglow)"' if i > 5 else ""
        b.append(f'<text class="m lt" style="animation-delay:{tf:.3f}s" x="{x:.1f}" y="{base}" font-size="{fs}" font-weight="700" fill="{col}"{glow}>{ch}</text>')
    b.append(f'<rect class="cur" x="{x0 + len(name) * adv + 10:.1f}" y="{base - 48}" width="22" height="54" rx="2" fill="{t["coral"]}"/>')

    # rotating roles
    for i, r in enumerate(ROLES):
        b.append(f'<text class="s role r{i}" style="animation-delay:{4.4 + i * 3}s" x="34" y="232" font-size="21" font-weight="500" fill="{t["text"]}"><tspan class="m" fill="{t["coral"]}">› </tspan>{esc(r)}</text>')

    # status bar
    y = h - 36
    b.append(f'<g class="fi" style="animation-delay:4s"><line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{t["line"]}"/>')
    b.append(f'<circle class="dt" cx="40" cy="{y + 18}" r="4" fill="{t["coral"]}"/>')
    items = [("online", t["coral"]), ("VJTI Mumbai", t["muted"]), ("B.Tech IT '29", t["muted"]), ("SIH 2026", t["gold"]), ("C++ · TS · Python", t["muted"])]
    x = 52
    for k, (s, c) in enumerate(items):
        b.append(f'<text class="m" x="{x}" y="{y + 22}" font-size="11.5" fill="{c}">{esc(s)}</text>')
        x += text_width(s, "mono4", 11.5) + 11
        if k < len(items) - 1:
            b.append(f'<text class="m" x="{x:.1f}" y="{y + 22}" font-size="11.5" fill="{t["faint"]}" text-anchor="middle">·</text>')
            x += 12
    b.append(f'<text class="m" x="{W - 54}" y="{y + 22}" font-size="11.5" fill="{t["coral"]}" text-anchor="end">building</text>')
    for k in range(3):
        b.append(f'<circle class="dt" style="animation-delay:{k * 0.2}s" cx="{W - 46 + k * 7}" cy="{y + 18}" r="1.8" fill="{t["coral"]}"/>')
    b.append("</g></g>")
    return svg_doc(W, h, "".join(b), css, "Diyan Shah — B.Tech IT '29 at VJTI Mumbai", ("mono4", "mono7", "sans5"), defs)


# ------------------------------------------------------------------ section headers

HEADERS = [
    ("01", "whoami", "the person behind the commits"),
    ("02", "highlights", "numbers that update themselves"),
    ("03", "toolbox", "what I build with"),
    ("04", "open source", "pull requests I've opened"),
    ("05", "projects", "things I've shipped"),
    ("06", "smart india hackathon 2026", "built under pressure"),
    ("07", "github stats", "refreshed every day"),
    ("08", "let's connect", "say hello"),
]


def header(t, num, title, cap):
    h = 64
    css = """
.cur{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}
.draw{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.6s .2s cubic-bezier(.4,0,.2,1) forwards}
@keyframes draw{to{stroke-dashoffset:0}}
@media (prefers-reduced-motion:reduce){.draw{stroke-dashoffset:0}}
.fi{animation:fi .8s .5s both}@keyframes fi{from{opacity:0}to{opacity:1}}
"""
    parts = [("// ", t["faint"], "mono4"), (num, t["coral"], "mono5"), (" · ", t["faint"], "mono4"), (title, t["text"], "mono5")]
    x = 2
    b = []
    for s, c, f in parts:
        fs = 21 if f == "mono5" and s == title else 17
        b.append(f'<text class="m" x="{x:.1f}" y="36" font-size="{fs}" font-weight="{500 if f == "mono5" else 400}" fill="{c}" xml:space="preserve">{esc(s)}</text>')
        x += text_width(s, f, fs)
    b.append(f'<rect class="cur" x="{x + 5:.1f}" y="20" width="10" height="20" rx="1" fill="{t["teal"]}"/>')
    lx = x + 30
    b.append(f'<line x1="{lx:.1f}" y1="30" x2="{W - 2}" y2="30" stroke="{t["line"]}" stroke-width="1"/>')
    b.append(f'<line class="draw" pathLength="1" x1="{lx:.1f}" y1="30" x2="{W - 2}" y2="30" stroke="{t["teal"]}" stroke-opacity=".7" stroke-width="1.5"/>')
    b.append(f'<circle r="3" fill="{t["coral"]}"><animateMotion dur="7s" repeatCount="indefinite" path="M{lx:.1f},30 L{W - 4},30" keyPoints="0;1;1" keyTimes="0;.6;1" calcMode="linear"/><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.05;.55;.6;1" dur="7s" repeatCount="indefinite"/></circle>')
    b.append(f'<text class="m fi" x="{W - 2}" y="54" font-size="11.5" fill="{t["muted"]}" text-anchor="end">{esc(cap)}</text>')
    return svg_doc(W, h, "".join(b), css, f"{num} · {title}", ("mono4", "mono5"))


# --------------------------------------------------------------------------- code card

def code_card(t):
    h = 420
    K, T, S, C, P, I, N = t["violet"], t["teal"], t["coral"], t["faint"], t["muted"], t["text"], t["gold"]
    lines = [
        [("#include", K), (" <future>", S)],
        [("#include", K), (" <string_view>", S)],
        [("#include", K), (" <vector>", S)],
        [],
        [("struct", K), (" Diyan", T), (" {", P)],
        [("  std::string_view", T), (" name    ", I), ("= ", P), ('"Diyan Shah"', S), (";", P)],
        [("  std::string_view", T), (" studies ", I), ("= ", P), ('"B.Tech IT, VJTI Mumbai"', S), (";", P)],
        [("  std::string_view", T), (" year    ", I), ("= ", P), ('"sophomore, class of \'29"', S), (";", P)],
        [("  std::vector", T), ("<", P), ("std::string_view", T), ("> ", P), ("builds", I), (" {", P)],
        [("      ", I), ('"web apps"', S), (", ", P), ('"browser tools"', S), (", ", P), ('"2D games"', S), (" };", P)],
        [("  std::string_view", T), (" now     ", I), ("= ", P), ('"SIH 2026 + open source"', S), (";", P)],
        [],
        [("  auto", K), (" next", N), ("() ", P), ("const", K), (" {", P)],
        [("    return", K), (" std::async", T), ("(", P), ("ship", N), (");", P), ("  // learn by shipping", C)],
        [("  }", P)],
        [("};", P)],
    ]
    css = """
.ln{animation:ln .45s cubic-bezier(.2,.8,.2,1) both}
@keyframes ln{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}
.cur{animation:ln .01s 2.6s both,bl 1.1s steps(1) 2.6s infinite}@keyframes bl{50%{opacity:0}}
.ok{animation:pop .5s cubic-bezier(.3,1.6,.5,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:none}}
.hl{animation:hl 9s ease-in-out infinite}
@keyframes hl{0%,100%{transform:translateY(0)}20%{transform:translateY(20px)}40%{transform:translateY(100px)}60%{transform:translateY(160px)}80%{transform:translateY(240px)}}
"""
    split = 556
    b = [card(W, h, t)]
    b.append(f'<path d="M1 44 H{W - 1}" stroke="{t["line"]}"/>')
    b.append(f'<path d="M{split} 44 V{h - 30}" stroke="{t["line"]}"/>')
    for i, c in enumerate((t["coral"], t["gold"], t["teal"])):
        b.append(f'<circle cx="{22 + i * 16}" cy="22" r="5" fill="{c}" fill-opacity=".85"/>')
    b.append(f'<rect x="80" y="8" width="104" height="36" rx="6" fill="{t["card2"]}"/><rect x="80" y="8" width="104" height="2" fill="{t["coral"]}"/>')
    b.append(f'<text class="m" x="132" y="31" font-size="12" fill="{t["text"]}" text-anchor="middle">diyan.cpp</text>')
    b.append(f'<text class="m" x="232" y="31" font-size="12" fill="{t["faint"]}" text-anchor="middle">ship.hpp</text>')
    b.append(f'<text class="m" x="{split + 20}" y="30" font-size="12" fill="{t["muted"]}">terminal</text>')
    b.append(f'<text class="m" x="{W - 20}" y="30" font-size="12" fill="{t["faint"]}" text-anchor="end">bash</text>')
    # moving line highlight
    b.append(f'<rect class="hl" x="2" y="57" width="{split - 3}" height="20" fill="{t["text"]}" fill-opacity=".035"/>')
    y0, lh = 72, 20
    for i, segs in enumerate(lines):
        y = y0 + i * lh
        d = 0.25 + i * 0.13
        b.append(f'<g class="ln" style="animation-delay:{d:.2f}s"><text class="m" x="40" y="{y}" font-size="11.5" fill="{t["faint"]}" text-anchor="end">{i + 1}</text>')
        if segs:
            spans = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in segs)
            b.append(f'<text class="m" x="56" y="{y}" font-size="13" xml:space="preserve">{spans}</text>')
        b.append("</g>")
    end_x = 56 + text_width("};", "mono4", 13)
    b.append(f'<rect class="cur" x="{end_x + 3:.1f}" y="{y0 + 15 * lh - 13}" width="8" height="16" fill="{t["coral"]}"/>')

    term = [
        ("$ ", "g++ -std=c++20 diyan.cpp", t["muted"]),
        ("$ ", "./diyan", t["muted"]),
        ("› ", "loading Diyan...", t["text"]),
        ("› ", "studies  B.Tech IT, VJTI", t["text"]),
        ("› ", "builds   web · tools · games", t["text"]),
        ("› ", "stack    C++ · TS · Python", t["text"]),
        ("› ", "now      SIH 2026 + OSS", t["text"]),
        ("› ", "status   shipping", t["teal"]),
    ]
    tx = split + 20
    for i, (p, s, c) in enumerate(term):
        y = 72 + i * 26
        d = 2.4 + i * 0.32
        pc = t["teal"] if p.startswith("$") else t["coral"]
        b.append(f'<text class="m ln" style="animation-delay:{d:.2f}s" x="{tx}" y="{y}" font-size="12.5" xml:space="preserve"><tspan fill="{pc}">{esc(p)}</tspan><tspan fill="{c}">{esc(s)}</tspan></text>')
    yk = 72 + 7 * 26
    okx = tx + text_width("› status   shipping", "mono4", 12.5) + 14
    b.append(f'<g class="ok" style="animation-delay:5.1s;transform-origin:{okx:.0f}px {yk - 4}px"><circle cx="{okx:.1f}" cy="{yk - 4}" r="8" fill="{t["teal"]}" fill-opacity=".18"/><path d="M{okx - 4:.1f} {yk - 4} l3 3 l5 -6" fill="none" stroke="{t["teal"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>')
    b.append(f'<text class="m ln" style="animation-delay:5.4s" x="{tx}" y="{yk + 30}" font-size="12.5" fill="{t["teal"]}">$ <tspan class="cur" fill="{t["coral"]}">▋</tspan></text>')
    # status bar
    b.append(f'<path d="M1 {h - 30} H{W - 1}" stroke="{t["line"]}"/>')
    b.append(f'<text class="m" x="20" y="{h - 11}" font-size="11" fill="{t["muted"]}" xml:space="preserve"><tspan fill="{t["teal"]}">●</tspan> main   C++20   UTF-8   Ln 16, Col 3</text>')
    b.append(f'<text class="m" x="{W - 20}" y="{h - 11}" font-size="11" fill="{t["muted"]}" text-anchor="end">0 errors · 0 warnings</text>')
    return svg_doc(W, h, "".join(b), css, "diyan.cpp — a C++ struct describing Diyan", ("mono4",))


# --------------------------------------------------------------------------- toolbox

TOOLBOX = [
    ("languages", ["cplusplus", "python", "typescript", "javascript", "html5", "css", "postgresql"]),
    ("frontend", ["react", "nextdotjs", "astro", "tailwindcss", "vite", "threedotjs", "leaflet"]),
    ("backend + tools", ["flask", "fastapi", "docker", "gunicorn", "ffmpeg", "godotengine", "googlechrome"]),
    ("data + deploy", ["supabase", "mongodb", "sqlite", "vercel", "netlify", "githubactions", "git"]),
]
LABELS = {"cplusplus": "C++", "postgresql": "SQL", "nextdotjs": "Next.js", "tailwindcss": "Tailwind",
          "threedotjs": "Three.js", "godotengine": "Godot", "googlechrome": "Chrome MV3",
          "githubactions": "Actions", "html5": "HTML5", "javascript": "JavaScript", "typescript": "TypeScript"}
HEX_FIX = {"netlify": "00C7B7"}


def toolbox(t, dark):
    icons = json.load(open(os.path.join(HERE, "icons.json")))
    rowh, top = 104, 22
    h = top + rowh * len(TOOLBOX) + 8
    css = """
.tl{animation:tl .6s cubic-bezier(.2,.8,.2,1) both}
@keyframes tl{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.sh{animation:sh 7s ease-in-out infinite}
@keyframes sh{0%{transform:translateX(-140px)}45%,100%{transform:translateX(860px)}}
"""
    defs = [f'<linearGradient id="shg" x1="0" x2="1"><stop offset="0" stop-color="{t["text"]}" stop-opacity="0"/><stop offset=".5" stop-color="{t["text"]}" stop-opacity="{.10 if dark else .35}"/><stop offset="1" stop-color="{t["text"]}" stop-opacity="0"/></linearGradient>']
    b = [card(W, h, t)]
    tx0, step, ts = 196, 88, 62
    for r, (label, slugs) in enumerate(TOOLBOX):
        y = top + r * rowh
        b.append(f'<text class="m tl" style="animation-delay:{r * .15:.2f}s" x="26" y="{y + 30}" font-size="11" fill="{t["coral"]}">{esc("0" + str(r + 1))}</text>')
        b.append(f'<text class="m tl" style="animation-delay:{r * .15:.2f}s" x="26" y="{y + 50}" font-size="13.5" font-weight="500" fill="{t["text"]}">{esc(label)}</text>')
        b.append(f'<text class="m tl" style="animation-delay:{r * .15:.2f}s" x="26" y="{y + 68}" font-size="11" fill="{t["faint"]}">{len(slugs)} tools</text>')
        clip = []
        for i, s in enumerate(slugs):
            x = tx0 + i * step
            ic = icons[s]
            col = "#" + HEX_FIX.get(s, ic["hex"])
            if dark and lum(col) < 0.28:
                col = mix(col, "#FFFFFF", 0.55) if lum(col) > 0.02 else t["text"]
            if not dark and lum(col) > 0.72:
                col = mix(col, "#000000", 0.3)
            if not dark and lum(col) < 0.02:
                col = t["text"]
            d = r * .15 + i * .06 + .1
            sc = 30 / 24
            b.append(f'<g class="tl" style="animation-delay:{d:.2f}s">'
                     f'<rect x="{x}" y="{y + 8}" width="{ts}" height="{ts}" rx="14" fill="{t["card2"]}" stroke="{t["line"]}"/>'
                     f'<path transform="translate({x + 16} {y + 24}) scale({sc})" d="{ic["path"]}" fill="{col}"/>'
                     f'<text class="s" x="{x + ts / 2}" y="{y + ts + 26}" font-size="11" fill="{t["muted"]}" text-anchor="middle">{esc(LABELS.get(s, ic["title"]))}</text></g>')
            clip.append(f'<rect x="{x}" y="{y + 8}" width="{ts}" height="{ts}" rx="14"/>')
        defs.append(f'<clipPath id="row{r}">{"".join(clip)}</clipPath>')
        b.append(f'<g clip-path="url(#row{r})"><rect class="sh" style="animation-delay:{1.5 + r * .9:.1f}s" x="0" y="{y}" width="120" height="{rowh}" fill="url(#shg)"/></g>')
        if r < len(TOOLBOX) - 1:
            b.append(f'<line x1="26" y1="{y + rowh - 2}" x2="{W - 26}" y2="{y + rowh - 2}" stroke="{t["line"]}" stroke-dasharray="2 6"/>')
    return svg_doc(W, h, "".join(b), css, "Toolbox: languages, frontend, backend and deploy tools", ("mono4", "mono5", "sans4"), "".join(defs))


# --------------------------------------------------------------------------- project scenes
# Each scene draws in a 276 x 226 box.

def scene_quill(t):
    lines = [(96, 92, 176), (96, 108, 166), (96, 124, 180), (96, 146, 150), (96, 162, 172), (96, 178, 160), (96, 194, 140)]
    n, cyc = len(lines), 8
    css = []
    out = [f'<rect x="72" y="30" width="132" height="182" rx="6" fill="{t["card"]}" stroke="{t["line"]}"/>',
           f'<circle cx="98" cy="58" r="12" fill="{t["coral"]}" fill-opacity=".85"/>',
           f'<rect x="118" y="50" width="70" height="7" rx="3.5" fill="{t["text"]}" fill-opacity=".75"/>',
           f'<rect x="118" y="62" width="46" height="5" rx="2.5" fill="{t["muted"]}" fill-opacity=".6"/>',
           f'<rect x="96" y="136" width="40" height="3" rx="1.5" fill="{t["teal"]}"/>',
           f'<rect x="96" y="82" width="40" height="3" rx="1.5" fill="{t["teal"]}"/>']
    qk = []
    for i, (x0, y, x1) in enumerate(lines):
        s, e = i * 9, i * 9 + 8
        css.append(f"@keyframes q{i}{{0%,{s}%{{stroke-dashoffset:1}}{e}%,90%{{stroke-dashoffset:0;opacity:1}}97%,100%{{stroke-dashoffset:0;opacity:0}}}}")
        out.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" pathLength="1" stroke="{t["muted"]}" stroke-width="3.5" stroke-linecap="round" style="stroke-dasharray:1;animation:q{i} {cyc}s linear infinite"/>')
        qk.append(f"{s}%{{transform:translate({x0}px,{y}px)}}{e}%{{transform:translate({x1}px,{y}px)}}")
    css.append("@keyframes quill{" + "".join(qk) + "80%{transform:translate(150px,194px)}92%{transform:translate(220px,40px)}100%{transform:translate(96px,92px)}}")
    out.append(f'<g style="animation:quill {cyc}s ease-in-out infinite"><g transform="rotate(-35)">'
               f'<path d="M0 0 C 4 -18 14 -46 34 -70 C 30 -44 22 -20 4 -2 Z" fill="{t["gold"]}" fill-opacity=".9"/>'
               f'<path d="M0 0 L26 -58" stroke="{t["card"]}" stroke-width="1.2"/></g></g>')
    css.append("@keyframes ats{0%,70%{opacity:0;transform:translateY(6px)}76%,92%{opacity:1;transform:none}100%{opacity:0}}")
    out.append(f'<g style="animation:ats {cyc}s ease-in-out infinite"><rect x="168" y="182" width="84" height="26" rx="13" fill="{t["teal"]}" fill-opacity=".16" stroke="{t["teal"]}"/>'
               f'<text class="m" x="210" y="199" font-size="11" fill="{t["teal"]}" text-anchor="middle">ATS ✓ PDF</text></g>')
    return "".join(out), "".join(css)


def scene_yt(t):
    cyc = 6
    css = [
        f"@keyframes pg{{0%{{transform:scaleX(0)}}70%,92%{{transform:scaleX(1);opacity:1}}100%{{transform:scaleX(1);opacity:0}}}}",
        f"@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(5px)}}}}",
        f"@keyframes pulse{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.08)}}}}",
        f"@keyframes done{{0%,72%{{opacity:0}}78%,94%{{opacity:1}}100%{{opacity:0}}}}",
    ]
    out = [f'<rect x="40" y="28" width="196" height="112" rx="12" fill="{t["card"]}" stroke="{t["line"]}"/>',
           f'<g style="transform-origin:138px 84px;animation:pulse 2s ease-in-out infinite"><circle cx="138" cy="84" r="26" fill="{t["coral"]}" fill-opacity=".16"/>'
           f'<path d="M130 70 L152 84 L130 98 Z" fill="{t["coral"]}"/></g>',
           f'<g style="animation:bob 1.2s ease-in-out infinite"><path d="M218 44 v16 m-6 -6 l6 6 l6 -6" fill="none" stroke="{t["teal"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>',
           f'<rect x="40" y="160" width="196" height="8" rx="4" fill="{t["line"]}"/>',
           f'<rect x="40" y="160" width="196" height="8" rx="4" fill="{t["teal"]}" style="transform-origin:40px 164px;animation:pg {cyc}s cubic-bezier(.4,0,.6,1) infinite"/>']
    steps = 11
    for k in range(steps):
        v = k * 10
        s = k * 70 / (steps - 1)
        e = s + 70 / (steps - 1) if k < steps - 1 else 92
        css.append(f"@keyframes p{k}{{0%,{s:.1f}%{{opacity:0}}{s + .1:.1f}%,{e:.1f}%{{opacity:1}}{e + .1:.1f}%,100%{{opacity:0}}}}")
        out.append(f'<text class="m" x="236" y="190" font-size="12" fill="{t["text"]}" text-anchor="end" style="opacity:0;animation:p{k} {cyc}s linear infinite">{v}%</text>')
    out.append(f'<text class="m" x="40" y="190" font-size="12" fill="{t["muted"]}">video.mp4 · 1080p</text>')
    out.append(f'<text class="m" x="40" y="212" font-size="12" fill="{t["teal"]}" style="animation:done {cyc}s linear infinite">✓ saved  ·  audio.mp3 320k</text>')
    return "".join(out), "".join(css)


def scene_crumbs(t):
    rnd = random.Random(3)
    chars = "{ } ; < > ( ) # * & [ ] :: ++".split()
    cols = [t["coral"], t["teal"], t["violet"], t["gold"]]
    css = ["@keyframes fall{0%{transform:translateY(-30px);opacity:0}10%{opacity:1}75%{opacity:1}100%{transform:translateY(120px);opacity:0}}",
           "@keyframes bl{50%{opacity:0}}"]
    out = []
    for i in range(16):
        x = 30 + rnd.random() * 216
        dur = 2.6 + rnd.random() * 1.8
        d = -rnd.random() * dur
        out.append(f'<text class="m" x="{x:.0f}" y="20" font-size="{14 + rnd.randint(0, 6)}" font-weight="500" fill="{cols[i % 4]}" style="animation:fall {dur:.2f}s {d:.2f}s linear infinite">{esc(rnd.choice(chars))}</text>')
    out.append(f'<rect x="26" y="138" width="224" height="74" rx="10" fill="{t["card"]}" stroke="{t["line"]}"/>')
    out.append(f'<text class="m" x="40" y="164" font-size="12" fill="{t["muted"]}"><tspan fill="{t["teal"]}">$</tspan> g++ grade.cpp -o grade</text>')
    out.append(f'<text class="m" x="40" y="186" font-size="12" fill="{t["text"]}"><tspan fill="{t["coral"]}">›</tspan> grade.exe  ✓ ready</text>')
    out.append(f'<rect x="40" y="194" width="8" height="12" fill="{t["coral"]}" style="animation:bl 1s steps(1) infinite"/>')
    return "".join(out), "".join(css)


def scene_wheels(t):
    css = ["@keyframes city{from{transform:translateX(0)}to{transform:translateX(-276px)}}",
           "@keyframes lane{to{stroke-dashoffset:-64}}",
           "@keyframes bump{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.5px)}}",
           "@keyframes wind{0%{transform:translateX(40px);opacity:0}30%{opacity:.8}100%{transform:translateX(-80px);opacity:0}}"]
    rnd = random.Random(11)
    bld, x = [], 0
    while x < 276:
        w = rnd.randint(18, 34)
        hh = rnd.randint(30, 80)
        bld.append((x, w, hh))
        x += w + rnd.randint(2, 8)
    city = "".join(f'<rect x="{bx + off}" y="{150 - bh}" width="{bw}" height="{bh}" rx="2" fill="{t["line"]}"/>' for off in (0, 276) for bx, bw, bh in bld)
    out = [f'<circle cx="226" cy="40" r="16" fill="{t["gold"]}" fill-opacity=".35"/>',
           f'<g style="animation:city 14s linear infinite">{city}</g>',
           f'<rect x="0" y="150" width="276" height="76" fill="{t["card"]}"/>',
           f'<line x1="0" y1="150" x2="276" y2="150" stroke="{t["faint"]}"/>',
           f'<line x1="0" y1="196" x2="300" y2="196" stroke="{t["faint"]}" stroke-width="3" stroke-dasharray="20 12" style="animation:lane .7s linear infinite"/>']
    for i, y in enumerate((118, 132, 146)):
        out.append(f'<line x1="40" y1="{y}" x2="64" y2="{y}" stroke="{t["muted"]}" stroke-width="2" stroke-linecap="round" style="animation:wind {0.9 + i * .2:.1f}s {i * .3:.1f}s linear infinite"/>')
    car = (f'<g style="animation:bump .45s ease-in-out infinite">'
           f'<path d="M78 160 L80 138 Q84 128 96 126 L118 108 Q124 104 134 104 L170 104 Q180 104 186 110 L204 126 L222 130 Q234 134 234 146 L234 160 Z" fill="{t["coral"]}"/>'
           f'<path d="M124 112 L136 110 L150 110 L150 126 L108 126 Z" fill="{t["bg"]}" fill-opacity=".75"/>'
           f'<path d="M158 110 L176 110 Q182 112 194 126 L158 126 Z" fill="{t["bg"]}" fill-opacity=".75"/>'
           f'<rect x="226" y="136" width="8" height="6" rx="2" fill="{t["gold"]}"/></g>')
    out.append(car)
    for cx in (110, 200):
        out.append(f'<g><circle cx="{cx}" cy="162" r="15" fill="{t["bg"]}" stroke="{t["text"]}" stroke-width="3"/>'
                   f'<g stroke="{t["muted"]}" stroke-width="2"><line x1="{cx - 9}" y1="162" x2="{cx + 9}" y2="162"/><line x1="{cx}" y1="153" x2="{cx}" y2="171"/>'
                   f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} 162" to="360 {cx} 162" dur=".5s" repeatCount="indefinite"/></g>'
                   f'<circle cx="{cx}" cy="162" r="3" fill="{t["text"]}"/></g>')
    return "".join(out), "".join(css)


def _pix(rows, colors, px):
    out = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                out.append(f'<rect x="{x * px}" y="{y * px}" width="{px}" height="{px}" fill="{colors[ch]}"/>')
    return "".join(out)


def scene_rune(t):
    cyc = 3.2
    knight = ["..HHHH..", ".HHHHHH.", ".HFFEFH.", ".HFFFFH.", "..AAAA.S", ".AAAAAAS", ".AAAAAAS", "..AAAA..", "..L..L..", ".BB..BB."]
    slime = ["..GGGG..", ".GGGGGG.", "GGEGGEGG", "GGGGGGGG", "GGGGGGGG"]
    kc = {"H": t["muted"], "F": "#F2C9A0", "E": t["bg"], "A": t["coral"], "S": t["teal"], "L": t["text"], "B": t["faint"]}
    sc = {"G": t["teal"], "E": t["bg"]}
    css = [f"@keyframes jump{{0%,36%{{transform:translateY(0);animation-timing-function:cubic-bezier(.2,.7,.4,1)}}54%{{transform:translateY(-60px);animation-timing-function:cubic-bezier(.6,0,.8,.3)}}72%,100%{{transform:translateY(0)}}}}",
           f"@keyframes slime{{from{{transform:translateX(290px)}}to{{transform:translateX(-60px)}}}}",
           "@keyframes squish{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.82)}}",
           "@keyframes ground{to{transform:translateX(-24px)}}",
           "@keyframes coin{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.15)}}",
           "@keyframes hop{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"]
    gy = 180
    tiles = "".join(f'<rect x="{x}" y="{gy}" width="11" height="11" fill="{t["line"]}"/><rect x="{x + 12}" y="{gy + 12}" width="11" height="11" fill="{t["line"]}"/>' for x in range(0, 310, 24))
    out = [f'<text class="m" x="16" y="26" font-size="11" fill="{t["muted"]}">SCORE <tspan fill="{t["gold"]}">004200</tspan></text>',
           f'<text class="m" x="260" y="26" font-size="12" fill="{t["coral"]}" text-anchor="end">♥ ♥ ♥</text>',
           f'<g style="animation:ground .5s linear infinite">{tiles}</g>',
           f'<line x1="0" y1="{gy}" x2="276" y2="{gy}" stroke="{t["faint"]}"/>']
    for i, x in enumerate((150, 186, 222)):
        out.append(f'<g style="animation:hop 1.6s {i * .2:.1f}s ease-in-out infinite"><g style="transform-origin:{x + 6}px 76px;animation:coin 1s {i * .15:.2f}s linear infinite"><rect x="{x}" y="70" width="12" height="12" rx="6" fill="{t["gold"]}"/></g></g>')
    out.append(f'<g style="animation:slime {cyc}s linear infinite"><g transform="translate(0 {gy - 25})" ><g style="transform-origin:20px 25px;animation:squish .5s ease-in-out infinite">{_pix(slime, sc, 5)}</g></g></g>')
    out.append(f'<g transform="translate(92 {gy - 60})"><g style="animation:jump {cyc}s linear infinite">{_pix(knight, kc, 6)}</g></g>')
    return "".join(out), "".join(css)


def scene_ocean(t):
    cx, cy, r = 138, 116, 92
    blob_ang = -40
    css = ["@keyframes wave{to{transform:translateX(-120px)}}",
                      "@keyframes trail{to{stroke-dashoffset:-20}}"]
    peak = ((blob_ang + 90) % 360) / 360 * 100
    css.append(f"@keyframes slick{{0%{{opacity:.25}}{max(peak - 2, 0):.1f}%{{opacity:.25}}{peak + 2:.1f}%{{opacity:1}}{min(peak + 40, 99):.1f}%{{opacity:.35}}100%{{opacity:.25}}}}")
    css.append(f"@keyframes lab{{0%,{peak:.1f}%{{opacity:0}}{peak + 4:.1f}%,{min(peak + 40, 96):.1f}%{{opacity:1}}100%{{opacity:0}}}}")
    waves = []
    for i, y in enumerate((50, 150, 200)):
        d = "M-20 %d " % y + " ".join(f"q 15 -6 30 0 t 30 0" for _ in range(14))
        waves.append(f'<path d="{d}" fill="none" stroke="{t["teal"]}" stroke-opacity=".18" stroke-width="1.5" style="animation:wave {6 + i * 2}s linear infinite"/>')
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{t["teal"]}" stroke-opacity=".28"/>' for rr in (30, 60, r))
    a = math.radians(-90)
    a2 = math.radians(-90 + 46)
    sector = (f'<path d="M{cx} {cy} L{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f} A{r} {r} 0 0 1 {cx + r * math.cos(a2):.1f} {cy + r * math.sin(a2):.1f} Z" fill="url(#rad)"/>')
    ba = math.radians(blob_ang)
    bx, by = cx + 56 * math.cos(ba), cy + 56 * math.sin(ba)
    out = waves + [rings,
                   f'<line x1="{cx - r}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{t["teal"]}" stroke-opacity=".18"/>',
                   f'<line x1="{cx}" y1="{cy - r}" x2="{cx}" y2="{cy + r}" stroke="{t["teal"]}" stroke-opacity=".18"/>',
                   f'<g style="animation:slick 4s linear infinite"><path d="M{bx - 16:.0f} {by:.0f} q 4 -12 16 -10 q 14 -4 18 8 q 6 12 -8 14 q -10 8 -20 0 q -10 -2 -6 -12 Z" fill="{t["violet"]}" fill-opacity=".55" stroke="{t["violet"]}"/></g>',
                   f'<path d="M{bx:.0f} {by + 14:.0f} C {bx - 10:.0f} {by + 40:.0f}, 96 150, 82 160" fill="none" stroke="{t["coral"]}" stroke-width="1.5" stroke-dasharray="3 5" style="animation:trail 1s linear infinite"/>',
                   f'<g>{sector}<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="4s" repeatCount="indefinite"/></g>',
                   f'<circle cx="{cx}" cy="{cy}" r="3" fill="{t["teal"]}"/>',
                   f'<path d="M70 162 L94 162 L90 170 L74 170 Z" fill="{t["coral"]}"/><rect x="80" y="154" width="6" height="8" fill="{t["coral"]}"/>',
                   *[f'<circle cx="82" cy="158" r="3" fill="none" stroke="{t["coral"]}"><animate attributeName="r" values="3;22" dur="2s" begin="{bg}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="2s" begin="{bg}s" repeatCount="indefinite"/></circle>' for bg in (0, 1)],
                   f'<text class="m" x="{bx + 6:.0f}" y="{by + 34:.0f}" font-size="10" fill="{t["violet"]}" style="animation:lab 4s linear infinite">SLICK 0.94</text>',
                   f'<text class="m" x="16" y="214" font-size="10" fill="{t["muted"]}">SAR · AIS · drift hindcast</text>']
    defs = f'<radialGradient id="rad" cx="{cx}" cy="{cy}" r="{r}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{t["teal"]}" stop-opacity=".05"/><stop offset="1" stop-color="{t["teal"]}" stop-opacity=".45"/></radialGradient>'
    return "".join(out), "".join(css), defs


def scene_well(t):
    cyc = 6
    x = 138
    css = [f"@keyframes risk{{0%,55%{{opacity:0}}62%,92%{{opacity:1}}100%{{opacity:0}}}}",
           "@keyframes bl{50%{opacity:.2}}"]
    layers = [(84, t["gold"], .16), (118, t["coral"], .13), (150, t["violet"], .13), (184, t["teal"], .13)]
    out = []
    for i, (y, c, op) in enumerate(layers):
        nxt = layers[i + 1][0] if i + 1 < len(layers) else 226
        out.append(f'<path d="M0 {y} q 46 -8 92 0 t 92 0 t 92 0 V {nxt + 4} H0 Z" fill="{c}" fill-opacity="{op}"/>')
    for wx in (44, 232):
        out.append(f'<line x1="{wx}" y1="84" x2="{wx}" y2="206" stroke="{t["muted"]}" stroke-dasharray="3 4"/><rect x="{wx - 5}" y="72" width="10" height="10" fill="{t["muted"]}" fill-opacity=".6"/>')
    out.append(f'<text class="m" x="44" y="218" font-size="9.5" fill="{t["faint"]}" text-anchor="middle">offset A</text><text class="m" x="232" y="218" font-size="9.5" fill="{t["faint"]}" text-anchor="middle">offset B</text>')
    out.append(f'<g stroke="{t["text"]}" stroke-width="1.6" fill="none"><path d="M{x - 22} 84 L{x} 24 L{x + 22} 84"/><path d="M{x - 15} 64 H{x + 15} M{x - 8} 44 H{x + 8} M{x - 15} 64 L{x + 8} 44 M{x + 15} 64 L{x - 8} 44"/></g>')
    out.append(f'<line x1="{x}" y1="84" x2="{x}" y2="84" stroke="{t["coral"]}" stroke-width="3"><animate attributeName="y2" values="84;196;196;84" keyTimes="0;.45;.9;1" dur="{cyc}s" repeatCount="indefinite"/></line>')
    out.append(f'<path d="M{x - 6} 84 L{x + 6} 84 L{x} 94 Z" fill="{t["coral"]}"><animateTransform attributeName="transform" type="translate" values="0 0;0 112;0 112;0 0" keyTimes="0;.45;.9;1" dur="{cyc}s" repeatCount="indefinite"/></path>')
    for k in range(2):
        out.append(f'<circle cx="{x}" cy="202" r="4" fill="none" stroke="{t["teal"]}" stroke-width="1.5" opacity="0">'
                   f'<animate attributeName="r" values="4;4;80;80" keyTimes="0;.47;.8;1" dur="{cyc}s" begin="{k * .5}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;.9;0;0" keyTimes="0;.47;.8;1" dur="{cyc}s" begin="{k * .5}s" repeatCount="indefinite"/></circle>')
    out.append(f'<text class="m" x="16" y="22" font-size="10" fill="{t["muted"]}"><tspan fill="{t["teal"]}" style="animation:bl 1s steps(1) infinite">●</tspan> NWIS · live</text>')
    out.append(f'<g style="animation:risk {cyc}s linear infinite"><rect x="176" y="10" width="88" height="22" rx="11" fill="{t["teal"]}" fill-opacity=".16" stroke="{t["teal"]}"/><text class="m" x="220" y="25" font-size="10.5" fill="{t["teal"]}" text-anchor="middle">risk: LOW ✓</text></g>')
    return "".join(out), "".join(css)


def scene_vault(t):
    """Browser tab with an Accepted verdict; the solution flies into a GitHub repo as one commit."""
    cyc = 7
    css = ["@keyframes acc{0%,18%{opacity:0;transform:scale(.6)}24%,90%{opacity:1;transform:none}100%{opacity:0}}",
           "@keyframes fly{0%,30%{opacity:0;transform:translate(0,0)}34%{opacity:1}56%{opacity:1;transform:translate(0,58px)}60%,100%{opacity:0;transform:translate(0,58px)}}",
           "@keyframes f0{0%,58%{opacity:0;transform:translateX(-6px)}62%,92%{opacity:1;transform:none}100%{opacity:0}}",
           "@keyframes f1{0%,64%{opacity:0;transform:translateX(-6px)}68%,92%{opacity:1;transform:none}100%{opacity:0}}",
           "@keyframes f2{0%,70%{opacity:0;transform:translateX(-6px)}74%,92%{opacity:1;transform:none}100%{opacity:0}}",
           "@keyframes cm{0%,74%{opacity:0}78%,92%{opacity:1}100%{opacity:0}}",
           "@keyframes ty{0%{stroke-dashoffset:1}18%,100%{stroke-dashoffset:0}}"]
    out = [f'<rect x="26" y="18" width="224" height="96" rx="10" fill="{t["card"]}" stroke="{t["line"]}"/>',
           f'<path d="M26 40 H250" stroke="{t["line"]}"/>']
    for i, op in enumerate((.9, .6, .4)):
        out.append(f'<circle cx="{40 + i * 11}" cy="29" r="3.5" fill="{t["coral"]}" fill-opacity="{op}"/>')
    out.append(f'<rect x="84" y="23" width="140" height="12" rx="6" fill="{t["card2"]}"/>')
    out.append(f'<text class="m" x="92" y="32.5" font-size="8.5" fill="{t["faint"]}">0912 · sort-an-array</text>')
    for i, (x1, c) in enumerate(((150, t["violet"]), (190, t["muted"]), (170, t["muted"]), (130, t["teal"]))):
        y = 56 + i * 12
        out.append(f'<line x1="42" y1="{y}" x2="{x1}" y2="{y}" pathLength="1" stroke="{c}" stroke-width="3.5" stroke-linecap="round" '
                   f'style="stroke-dasharray:1;animation:ty {cyc}s {i * .12:.2f}s linear infinite"/>')
    out.append(f'<g style="transform-origin:212px 92px;animation:acc {cyc}s ease-out infinite"><rect x="172" y="82" width="70" height="20" rx="10" fill="{t["teal"]}" fill-opacity=".16" stroke="{t["teal"]}"/>'
               f'<text class="m" x="207" y="96" font-size="10" fill="{t["teal"]}" text-anchor="middle">Accepted ✓</text></g>')
    out.append(f'<g style="animation:fly {cyc}s cubic-bezier(.5,0,.3,1) infinite"><rect x="128" y="112" width="20" height="24" rx="3" fill="{t["gold"]}" fill-opacity=".9"/>'
               f'<path d="M132 120 h12 M132 125 h9 M132 130 h11" stroke="{t["card"]}" stroke-width="1.6" stroke-linecap="round"/></g>')
    out.append(f'<rect x="26" y="146" width="224" height="68" rx="10" fill="{t["card"]}" stroke="{t["line"]}"/>')
    out.append(f'<text class="m" x="40" y="164" font-size="10.5" fill="{t["muted"]}"><tspan fill="{t["coral"]}">▣</tspan> your-leetcode-repo</text>')
    for i, f in enumerate(("heap-sort.cpp", "merge-sort.cpp", "README.md")):
        out.append(f'<text class="m" x="{52 + i * 0}" y="{181 + i * 13}" font-size="9.5" fill="{t["text"]}" style="animation:f{i} {cyc}s ease-out infinite">+ {f}</text>')
    out.append(f'<text class="m" x="236" y="207" font-size="9" fill="{t["teal"]}" text-anchor="end" style="animation:cm {cyc}s linear infinite">1 commit ✓</text>')
    return "".join(out), "".join(css)


PROJECTS = [
    dict(slug="quillfolio", scene=scene_quill, kicker="01 · FEATURED · CAREER PLATFORM", title="Quillfolio",
         tagline="A career-profile platform that understands you first, then generates ATS-ready resumes and academic CVs from one master profile.",
         bullets=["One master profile powers every resume, CV and portfolio", "ATS-optimised PDF export with academic CV layouts",
                  "Supabase Postgres with checksum-verified migrations"],
         chips=["Next.js", "Supabase", "React PDF", "TypeScript"], featured=True),
    dict(slug="leet-vault", scene=scene_vault, kicker="02 · BROWSER EXTENSION", title="Leet-Vault",
         tagline="A Chrome extension that saves your accepted LeetCode solutions to a GitHub repo you own, with any number of named solutions per problem.",
         bullets=["Judge-verified: only Accepted submissions get committed", "Solution plus both READMEs land in one atomic commit",
                  "Serverless sign-in with GitHub's OAuth Device Flow"],
         chips=["Chrome MV3", "TypeScript", "GitHub OAuth"]),
    dict(slug="youtube-to-mp4", scene=scene_yt, kicker="03 · MEDIA UTILITY", title="YouTube-to-MP4",
         tagline="StreamVault: a self-hosted downloader that saves videos up to 4K as MP4 or pulls audio as MP3, all on your machine.",
         bullets=["Real format detection up to 2160p, lossless FFmpeg merge", "Live percentage, speed and ETA with one-click cancel",
                  "Dockerised Flask app with zero cloud dependencies"],
         chips=["Python", "Flask", "yt-dlp", "FFmpeg", "Docker"]),
    dict(slug="code-crumbs", scene=scene_crumbs, kicker="04 · C++ PLAYGROUND", title="Code Crumbs",
         tagline="Bite-sized C++ console programs, utilities and logic drills, shipped with source and ready-to-run binaries.",
         bullets=["Student records and grading console utility", "Drills on STL containers, memory and I/O",
                  "Clean cpp/ and exe/ layout for instant runs"],
         chips=["C++", "Python"]),
    dict(slug="rentwheels", scene=scene_wheels, kicker="05 · RENTAL PLATFORM", title="RentWheels",
         tagline="A Mumbai vehicle-rental platform bringing cars, bikes, scooters, coaches and trucks into one browsing and enquiry flow.",
         bullets=["15 vehicles across 5 categories with detail pages", "Exact 24-hour billing in Asia/Kolkata time",
                  "Trip staging cart with a single consolidated enquiry"],
         chips=["Astro", "TypeScript"]),
    dict(slug="rune-striker", scene=scene_rune, kicker="06 · 2D GAME", title="Rune-Striker",
         tagline="A retro action-platformer built in Godot, with tight movement, custom pixel art and a standalone Windows build.",
         bullets=["Coyote time and input buffering for responsive jumps", "Patrolling slime enemies with ledge detection",
                  "Signal-driven HUD and a playable .exe release"],
         chips=["Godot", "GDScript"]),
]
SIH = [
    dict(slug="oceanguard", scene=scene_ocean, kicker="SIH 2026 · PROBLEM SIH26143", title="OceanGuard AI",
         tagline="AI on satellite radar imagery that detects marine oil spills, hindcasts their drift and flags suspect ships via AIS.",
         bullets=["AI segmentation on SAR radar imagery to detect slicks", "Backward drift hindcast pinpoints the spill's origin",
                  "Suspect vessels scored from AIS gaps and trajectories"],
         chips=["React 19", "FastAPI", "NumPy", "SciPy", "Leaflet"], sih=True, role="Frontend"),
    dict(slug="well-whisperer", scene=scene_well, kicker="SIH 2026 · PS 121 · OIL INDIA LIMITED", title="Well-Whisperer",
         tagline="A Nearby Wells Intelligence System that reads historical offset-well logs and advises before the bit drills.",
         bullets=["Flags offset-well trouble at the depth you're about to hit", "Tracks live mud-weight margin for eRTMAC operations",
                  "Recalls what past crews did, and whether it worked"],
         chips=["React 19", "TypeScript", "FastAPI", "Supabase"], sih=True, role="Frontend"),
]


def project_card(t, p):
    h = 252
    res = p["scene"](t)
    scene_svg, scene_css = res[0], res[1]
    scene_defs = res[2] if len(res) > 2 else ""
    accent = t["gold"] if p.get("sih") else t["coral"]
    stroke = accent if (p.get("featured") or p.get("sih")) else t["line"]
    css = scene_css + """
.fi{animation:fi .7s cubic-bezier(.2,.8,.2,1) both}
@keyframes fi{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.ar{animation:ar 2.4s ease-in-out infinite}@keyframes ar{0%,100%{transform:translate(0,0)}50%{transform:translate(2px,-2px)}}
"""
    defs = f'<clipPath id="sc"><rect x="14" y="14" width="276" height="{h - 28}" rx="12"/></clipPath>' + scene_defs
    b = [card(W, h, t, stroke=stroke, sw=1.5 if stroke != t["line"] else 1)]
    b.append(f'<rect x="14" y="14" width="276" height="{h - 28}" rx="12" fill="{t["bg"]}" stroke="{t["line"]}"/>')
    b.append(f'<g clip-path="url(#sc)"><g transform="translate(14 14)">{scene_svg}</g></g>')
    tx, maxw = 318, W - 318 - 30
    b.append(f'<text class="m fi" x="{tx}" y="44" font-size="11" letter-spacing="1.2" fill="{accent}">{esc(p["kicker"])}</text>')
    b.append(f'<text class="s fi" style="animation-delay:.08s" x="{tx}" y="78" font-size="28" font-weight="600" fill="{t["text"]}">{esc(p["title"])}</text>')
    tl = wrap(p["tagline"], "sans4", 13.5, maxw)[:2]
    for i, line in enumerate(tl):
        b.append(f'<text class="s fi" style="animation-delay:.16s" x="{tx}" y="{104 + i * 19}" font-size="13.5" fill="{t["muted"]}">{esc(line)}</text>')
    for i, bl in enumerate(p["bullets"]):
        y = 154 + i * 21
        b.append(f'<g class="fi" style="animation-delay:{.3 + i * .12:.2f}s"><text class="m" x="{tx}" y="{y}" font-size="12" fill="{t["teal"]}">▹</text>'
                 f'<text class="s" x="{tx + 16}" y="{y}" font-size="13" fill="{t["text"]}">{esc(bl)}</text></g>')
    x = tx
    for i, c in enumerate(p["chips"]):
        w = text_width(c, "mono4", 11) + 20
        b.append(f'<g class="fi" style="animation-delay:{.7 + i * .06:.2f}s"><rect x="{x:.1f}" y="{h - 42}" width="{w:.1f}" height="22" rx="11" fill="{t["card2"]}" stroke="{t["line"]}"/>'
                 f'<text class="m" x="{x + w / 2:.1f}" y="{h - 27}" font-size="11" fill="{t["muted"]}" text-anchor="middle">{esc(c)}</text></g>')
        x += w + 8
    b.append(f'<g class="ar"><circle cx="{W - 38}" cy="40" r="15" fill="none" stroke="{t["line"]}"/><path d="M{W - 43} 45 L{W - 33} 35 M{W - 40} 35 H{W - 33} V{W - 840 + 42}" fill="none" stroke="{accent}" stroke-width="1.8" stroke-linecap="round"/></g>')
    if p.get("featured"):
        b.append(f'<rect x="{W - 150}" y="26" width="90" height="26" rx="13" fill="{accent}" fill-opacity=".14" stroke="{accent}"/><text class="m" x="{W - 105}" y="43" font-size="11" fill="{accent}" text-anchor="middle">★ featured</text>')
    if p.get("role"):
        rl = f'role · {p["role"].lower()}'
        rw = text_width(rl, "mono4", 11) + 22
        b.append(f'<rect x="{W - 60 - rw:.1f}" y="26" width="{rw:.1f}" height="26" rx="13" fill="{accent}" fill-opacity=".14" stroke="{accent}"/>'
                 f'<text class="m" x="{W - 60 - rw / 2:.1f}" y="43" font-size="11" fill="{accent}" text-anchor="middle">{esc(rl)}</text>')
    return svg_doc(W, h, "".join(b), css, f'{p["title"]} — {p["tagline"]} Stack: {", ".join(p["chips"])}.', ("mono4", "sans4", "sans6"), defs)


# --------------------------------------------------------------------------- portfolio button

PORTFOLIO_LABEL = "View my portfolio"


def portfolio_button(t):
    w, h = 214, 36
    css = """
.gl{animation:gl 2.4s ease-in-out infinite}@keyframes gl{0%,100%{stroke-opacity:.25}50%{stroke-opacity:.9}}
.sh{animation:sh 4s 1s ease-in-out infinite}@keyframes sh{0%{transform:translateX(-80px)}50%,100%{transform:translateX(300px)}}
.ar{animation:ar 1.6s ease-in-out infinite}@keyframes ar{0%,100%{transform:translate(0,0)}50%{transform:translate(2px,-2px)}}
"""
    defs = ('<linearGradient id="pf" x1="0" x2="1"><stop offset="0" stop-color="#F2404F"/><stop offset="1" stop-color="#B3122A"/></linearGradient>'
            '<linearGradient id="ps" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="pc"><rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="{(h - 6) / 2}"/></clipPath>')
    b = [f'<rect class="gl" x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="none" stroke="#F2404F" stroke-width="2"/>',
         f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="{(h - 6) / 2}" fill="url(#pf)"/>',
         f'<g clip-path="url(#pc)"><rect class="sh" x="0" y="0" width="60" height="{h}" fill="url(#ps)" transform="skewX(-20)"/></g>',
         # tiny black hole
         '<g transform="translate(22 18)"><g><ellipse rx="9.5" ry="3.6" fill="none" stroke="#FFD2B0" stroke-width="1.6" transform="rotate(-18)"/>'
         '<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="5s" repeatCount="indefinite"/></g>'
         '<circle r="4.6" fill="#07080B"/><circle r="5.6" fill="none" stroke="#FFB07A" stroke-width=".8"/></g>',
         f'<text class="s" x="40" y="23" font-size="13.5" font-weight="600" fill="#FFFFFF">{esc(PORTFOLIO_LABEL)}</text>',
         f'<g class="ar"><path d="M{w - 26} 23 L{w - 17} 14 M{w - 23} 14 H{w - 17} V20" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>']
    return svg_doc(w, h, "".join(b), css, "View Diyan's portfolio", ("sans6",), defs)


SOCIALS = [("linkedin", "LinkedIn"), ("email", "Email"), ("github", "GitHub"), ("leetcode", "LeetCode")]


def social_button(t, slug, label):
    """Same pill as the portfolio button, but dark with a crimson comet running round the
    border, so the portfolio button (solid crimson + glow) still stands out."""
    icons = json.load(open(os.path.join(HERE, "icons.json")))
    h = 36
    w = round(44 + text_width(label, "sans6", 13.5) + 36)
    css = """
.cm{stroke-dasharray:.16 .84;animation:cm 5s linear infinite}@keyframes cm{to{stroke-dashoffset:-1}}
.ar{animation:ar 1.6s ease-in-out infinite}@keyframes ar{0%,100%{transform:translate(0,0)}50%{transform:translate(2px,-2px)}}
"""
    rr = (h - 2) / 2
    b = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rr}" fill="#0E1015" stroke="#2A2D37" stroke-width="1.5"/>',
         f'<rect class="cm" pathLength="1" x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rr}" fill="none" stroke="#F2404F" stroke-width="1.8" stroke-linecap="round"/>']
    if slug == "linkedin":
        b.append('<rect x="14" y="10" width="16" height="16" rx="3.5" fill="#F2404F"/>'
                 '<text class="s" x="22" y="22.5" font-size="11.5" font-weight="600" fill="#0E1015" text-anchor="middle">in</text>')
    elif slug == "email":
        b.append('<g fill="none" stroke="#F2404F" stroke-width="1.7" stroke-linejoin="round"><rect x="14" y="11.5" width="16" height="13" rx="2.5"/>'
                 '<path d="M15 13 L22 19 L29 13"/></g>')
    else:
        b.append(f'<path transform="translate(14 10) scale({16 / 24})" d="{icons[slug]["path"]}" fill="#F2404F"/>')
    b.append(f'<text class="s" x="40" y="23" font-size="13.5" font-weight="600" fill="#ECE7E1">{esc(label)}</text>')
    b.append(f'<g class="ar"><path d="M{w - 26} 23 L{w - 17} 14 M{w - 23} 14 H{w - 17} V20" fill="none" stroke="#8C8F99" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return svg_doc(w, h, "".join(b), css, label, ("sans6",))


# --------------------------------------------------------------------------- footer

def footer(t):
    h = 176
    css = """
.fi{animation:fi .6s both}@keyframes fi{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.ekg{stroke-dasharray:1;stroke-dashoffset:1;animation:ekg 4s linear infinite}
@keyframes ekg{0%{stroke-dashoffset:1}60%{stroke-dashoffset:0;opacity:1}85%{stroke-dashoffset:0;opacity:0}100%{opacity:0}}
.cur{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}
"""
    code = "  return 0;   // thanks for scrolling this far"
    defs = (f'<clipPath id="tc"><rect x="20" y="30" height="30" width="0"><animate attributeName="width" begin=".4s" dur="2.2s" fill="freeze" calcMode="discrete" '
            f'values="{";".join(str(round(40 + i * 14 * 0.6 + 4)) for i in range(len(code) + 1))}"/></rect></clipPath>')
    b = [card(W, h, t)]
    b.append(f'<text class="m" x="26" y="34" font-size="11" fill="{t["faint"]}">16</text><text class="m" x="26" y="58" font-size="11" fill="{t["faint"]}">17</text><text class="m" x="26" y="82" font-size="11" fill="{t["faint"]}">18</text>')
    b.append(f'<text class="m" x="60" y="34" font-size="14" fill="{t["muted"]}">int main() {{</text>')
    b.append(f'<g clip-path="url(#tc)"><text class="m" x="60" y="58" font-size="14" xml:space="preserve"><tspan fill="{t["violet"]}">  return</tspan><tspan fill="{t["gold"]}"> 0</tspan><tspan fill="{t["muted"]}">;</tspan><tspan fill="{t["faint"]}">   // thanks for scrolling this far</tspan></text></g>')
    b.append(f'<text class="m fi" style="animation-delay:1.4s" x="60" y="82" font-size="14" fill="{t["muted"]}">}}</text>')
    b.append(f'<line x1="20" y1="100" x2="{W - 20}" y2="100" stroke="{t["line"]}"/>')
    b.append(f'<text class="m fi" style="animation-delay:1.9s" x="26" y="130" font-size="13.5" fill="{t["teal"]}">✓ Process exited with code 0 <tspan fill="{t["muted"]}">· let\'s build something together</tspan></text>')
    b.append(f'<text class="m fi" style="animation-delay:2.3s" x="26" y="154" font-size="12" fill="{t["faint"]}">$ <tspan class="cur" fill="{t["coral"]}">▋</tspan></text>')
    pts = "M600 140 H660 l8 -18 l10 34 l10 -44 l10 40 l8 -12 H740 l6 -8 l6 8 H{0}".format(W - 26)
    b.append(f'<path d="{pts}" pathLength="1" class="ekg" fill="none" stroke="{t["coral"]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    return svg_doc(W, h, "".join(b), css, "return 0; — process exited with code 0", ("mono4",), defs)


def main():
    for name, t in THEMES.items():
        dark = name == "dark"
        write("hero.svg", name, hero(THEMES["dark"]))
        for num, title, cap in HEADERS:
            write(f"h{num}.svg", name, header(t, num, title, cap))
        write("code.svg", name, code_card(t))
        write("toolbox.svg", name, toolbox(t, dark))
        for p in PROJECTS + SIH:
            write(f"project-{p['slug']}.svg", name, project_card(t, p))
        write("footer.svg", name, footer(t))
        write("portfolio.svg", name, portfolio_button(t))
        if dark:
            for slug, label in SOCIALS:
                write(f"social-{slug}.svg", name, social_button(t, slug, label))
    print("static assets built")


if __name__ == "__main__":
    main()

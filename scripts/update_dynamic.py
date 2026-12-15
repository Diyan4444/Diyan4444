"""Daily refresh: contribution stats, streaks, the 30-day graph, highlight tiles and the
open-source pull request tables in README.md (best PR per project + full list, each with a
live Merged / Open / Closed status from the GitHub API).

Runs in GitHub Actions with GITHUB_TOKEN (GraphQL). Locally it works without a token by
reading the public contribution calendar instead.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import urllib.parse
import urllib.request

from profile_kit import ROOT, THEMES, card, esc, svg_doc, text_width, write

USER = "Diyan4444"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
TODAY = dt.datetime.now(IST).date()
W = 840

# Class practicals, friends' and teammates' repos: never counted as open source.
EXCLUDE_REPOS = {
    "dheerchheda77/OSTLAB", "geekcomputers/Python", "Aarya-2601/git_gud",
    "Aryanji4201/SocialSphere", "shaurya212121/OceanGuard", "nihira20/Xplore3.0_ccf2",
}
SIH_BUILDS = 2


# --------------------------------------------------------------------------- fetching

def _req(url, data=None, accept="application/vnd.github+json"):
    h = {"User-Agent": f"{USER}-profile", "Accept": accept}
    if TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    r = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(r, timeout=30) as resp:
        return resp.read().decode("utf-8")


def api(path):
    return json.loads(_req("https://api.github.com" + path))


def gql(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    out = json.loads(_req("https://api.github.com/graphql", data=body))
    if out.get("errors"):
        raise RuntimeError(out["errors"])
    return out["data"]


def calendar() -> dict[dt.date, int]:
    """Every day since the account was created -> contribution count."""
    created = dt.date.fromisoformat(api(f"/users/{USER}")["created_at"][:10])
    days: dict[dt.date, int] = {}
    for year in range(created.year, TODAY.year + 1):
        start = max(dt.date(year, 1, 1), created)
        end = min(dt.date(year, 12, 31), TODAY)
        if TOKEN:
            q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){
                   contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
            d = gql(q, {"u": USER, "f": f"{start}T00:00:00Z", "t": f"{end}T23:59:59Z"})
            for wk in d["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]:
                for day in wk["contributionDays"]:
                    days[dt.date.fromisoformat(day["date"])] = day["contributionCount"]
        else:
            page = _req(f"https://github.com/users/{USER}/contributions?from={start}&to={end}", accept="text/html")
            dates = dict(re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*?id="([^"]+)"', page))
            ids = {v: k for k, v in dates.items()}
            for cid, txt in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
                if cid in ids:
                    m = re.match(r"\s*(\d+|No) contribution", txt)
                    days[dt.date.fromisoformat(ids[cid])] = 0 if not m or m.group(1) == "No" else int(m.group(1))
    return {d: c for d, c in days.items() if created <= d <= TODAY}


def pull_requests():
    """All of Diyan's PRs to other people's repos (any state), minus EXCLUDE_REPOS."""
    q = urllib.parse.quote(f"author:{USER} type:pr -user:{USER}")
    items = api(f"/search/issues?q={q}&per_page=100")["items"]
    stars_cache, prs = {}, []
    for it in items:
        repo = it["repository_url"].split("/repos/")[1]
        if repo in EXCLUDE_REPOS or repo.split("/")[0].lower() == USER.lower():
            continue
        if repo not in stars_cache:
            try:
                stars_cache[repo] = api(f"/repos/{repo}")["stargazers_count"]
            except Exception:
                continue
        pr_info = it.get("pull_request") or {}
        if "merged_at" in pr_info:
            merged = pr_info["merged_at"]
        else:  # older search payloads omit merged_at: ask the pulls API directly
            try:
                merged = api(f"/repos/{repo}/pulls/{it['number']}").get("merged_at")
            except Exception:
                merged = None
        status = "Merged" if merged else ("Open" if it["state"] == "open" else "Closed")
        prs.append(dict(repo=repo, owner=repo.split("/")[0], title=it["title"], url=it["html_url"],
                        number=it["number"], stars=stars_cache[repo], status=status,
                        opened=it["created_at"][:10], merged=(merged or "")[:10]))
    # biggest projects first; within a project, newest PR first
    prs.sort(key=lambda p: (p["stars"], p["opened"]), reverse=True)
    return prs


def best_per_project(prs):
    """One PR per project: the newest merged one, else the newest open one, else the newest closed one."""
    rank = {"Merged": 2, "Open": 1, "Closed": 0}
    best = {}
    for p in prs:
        key = (rank[p["status"]], p["merged"] or p["opened"])
        if p["repo"] not in best or key > best[p["repo"]][0]:
            best[p["repo"]] = (key, p)
    return sorted((p for _, p in best.values()), key=lambda p: (p["stars"], p["opened"]), reverse=True)


# Forks made only to contribute upstream (GSoC / open source): not counted.
# Every other fork (SIH, college, workshops) counts as his own work.
OSS_FORKS = {
    "apap", "cgal", "circuitverse", "concerto", "concerto-conformance",
    "cv-frontend-vue", "gccrs", "git_gud", "hacktoberfest-2023-repo",
    "mariadb-columnstore-engine", "server", "template-playground",
}


def own_repo_count():
    repos, page = [], 1
    while True:
        chunk = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos += chunk
        if len(chunk) < 100:
            break
        page += 1
    return sum(
        1 for r in repos
        if r["name"].lower() != USER.lower()
        and (not r["fork"] or r["name"].lower() not in OSS_FORKS)
    )


# --------------------------------------------------------------------------- stats math

def streaks(days, today):
    seq = sorted(days)
    longest, cur_len, cur_start = (0, None, None), 0, None
    for d in seq:
        if days[d] > 0:
            cur_start = d if cur_len == 0 else cur_start
            cur_len += 1
            if cur_len >= longest[0]:
                longest = (cur_len, cur_start, d)
        else:
            cur_len = 0
    # current streak: today may still be empty without breaking it
    d = today if days.get(today, 0) > 0 else today - dt.timedelta(days=1)
    end, n = d, 0
    while days.get(d, 0) > 0:
        n += 1
        d -= dt.timedelta(days=1)
    current = (n, d + dt.timedelta(days=1) if n else None, end if n else None)
    return current, longest


def fmt(d: dt.date | None, year=False):
    if not d:
        return "—"
    return d.strftime("%b %d, %Y" if year else "%b %d").replace(" 0", " ")


def rng(a, b):
    if not a:
        return "start one today"
    if a == b:
        return fmt(a, True)
    return f"{fmt(a, a.year != b.year)} – {fmt(b, True)}"


# --------------------------------------------------------------------------- svgs

ANIM = """
.fi{animation:fi .8s cubic-bezier(.2,.8,.2,1) both}
@keyframes fi{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.ring{stroke-dasharray:1;stroke-dashoffset:1;animation:ring 1.6s .3s cubic-bezier(.4,0,.2,1) forwards}
@keyframes ring{to{stroke-dashoffset:0}}
@media (prefers-reduced-motion:reduce){.ring{stroke-dashoffset:0}}
.fl{transform-origin:50% 100%;transform-box:fill-box;animation:fl 1.3s ease-in-out infinite alternate}
@keyframes fl{from{transform:scale(1,1) rotate(-2deg)}to{transform:scale(.92,1.08) rotate(2deg)}}
"""


def flame(t, cx, cy, s=1.0):
    return (f'<g transform="translate({cx} {cy}) scale({s})"><path class="fl" d="M0 -22 C 9 -12 14 -4 12 6 C 10 14 4 18 0 18 C -4 18 -10 14 -12 6 C -13 -1 -9 -7 -5 -10 C -4 -4 -2 -1 1 0 C 0 -8 -2 -14 0 -22 Z" fill="{t["coral"]}"/>'
            f'<path class="fl" style="animation-delay:-.4s" d="M0 2 C 4 5 6 9 5 12 C 4 15 2 16 0 16 C -2 16 -5 14 -5 11 C -5 8 -2 6 0 2 Z" fill="{t["gold"]}"/></g>')


def stats_svg(t, total, first, cur, lon):
    h = 220
    b = [card(W, h, t)]
    for x in (280, 560):
        b.append(f'<line x1="{x}" y1="36" x2="{x}" y2="{h - 36}" stroke="{t["line"]}"/>')
    # total
    b.append(f'<g class="fi" style="animation-delay:.1s"><text class="m" x="140" y="104" font-size="40" font-weight="700" fill="{t["text"]}" text-anchor="middle">{total:,}</text>'
             f'<text class="s" x="140" y="142" font-size="14" font-weight="500" fill="{t["text"]}" text-anchor="middle">Total contributions</text>'
             f'<text class="m" x="140" y="166" font-size="11.5" fill="{t["muted"]}" text-anchor="middle">{esc(fmt(first, True) if first else "—")} – present</text></g>')
    # current streak ring
    cx, cy, r = 420, 92, 46
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["line"]}" stroke-width="6"/>')
    b.append(f'<circle class="ring" pathLength="1" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["coral"]}" stroke-width="6" stroke-linecap="round" transform="rotate(-90 {cx} {cy})"/>')
    b.append(f'<rect x="{cx - 16}" y="{cy - r - 22}" width="32" height="30" fill="{t["card"]}"/>')
    b.append(flame(t, cx, cy - r - 6, 0.85))
    b.append(f'<g class="fi" style="animation-delay:.35s"><text class="m" x="{cx}" y="{cy + 13}" font-size="36" font-weight="700" fill="{t["text"]}" text-anchor="middle">{cur[0]}</text>'
             f'<text class="s" x="{cx}" y="{cy + 76}" font-size="14" font-weight="500" fill="{t["coral"]}" text-anchor="middle">Current streak</text>'
             f'<text class="m" x="{cx}" y="{cy + 100}" font-size="11.5" fill="{t["muted"]}" text-anchor="middle">{esc(rng(cur[1], cur[2]))}</text></g>')
    # longest
    b.append(f'<g class="fi" style="animation-delay:.6s"><text class="m" x="700" y="104" font-size="40" font-weight="700" fill="{t["gold"]}" text-anchor="middle">{lon[0]}</text>'
             f'<text class="s" x="700" y="142" font-size="14" font-weight="500" fill="{t["text"]}" text-anchor="middle">Longest streak</text>'
             f'<text class="m" x="700" y="166" font-size="11.5" fill="{t["muted"]}" text-anchor="middle">{esc(rng(lon[1], lon[2]))}</text></g>')
    b.append(f'<text class="m" x="{W - 20}" y="{h - 14}" font-size="10.5" fill="{t["faint"]}" text-anchor="end">updated {TODAY:%d %b %Y} · IST</text>')
    return svg_doc(W, h, "".join(b), ANIM, f"{total} total contributions, current streak {cur[0]} days, longest streak {lon[0]} days", ("mono4", "mono7", "sans5"))


def _smooth(pts):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        lo, hi = min(p1[1], p2[1]), max(p1[1], p2[1])
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(max(p1[1] + (p2[1] - p0[1]) / 6, lo), hi))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(max(p2[1] - (p3[1] - p1[1]) / 6, lo), hi))
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def graph_svg(t, series):
    h = 330
    x0, x1, y0, y1 = 58, W - 30, 96, 270
    vals = [c for _, c in series]
    total, peak = sum(vals), max(vals) if vals else 0
    top = max(4, -(-peak // 4) * 4)
    n = len(series)
    sx = lambda i: x0 + (x1 - x0) * i / (n - 1)
    sy = lambda v: y1 - (y1 - y0) * v / top
    pts = [(sx(i), sy(v)) for i, v in enumerate(vals)]
    line = _smooth(pts)
    area = line + f" L{x1},{y1} L{x0},{y1} Z"
    active = sum(1 for v in vals if v)
    pi = vals.index(peak) if peak else None
    css = ANIM + """
.ln{stroke-dasharray:1;stroke-dashoffset:1;animation:ln 2.2s .3s cubic-bezier(.4,0,.2,1) forwards}
@keyframes ln{to{stroke-dashoffset:0}}
@media (prefers-reduced-motion:reduce){.ln{stroke-dashoffset:0}}
.ar{animation:ar 1.4s 1.2s ease both}@keyframes ar{from{opacity:0}to{opacity:1}}
.dp{animation:dp .4s cubic-bezier(.3,1.6,.5,1) both}@keyframes dp{from{opacity:0;transform:scale(0)}to{opacity:1;transform:none}}
"""
    defs = (f'<linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["teal"]}" stop-opacity=".38"/>'
            f'<stop offset="1" stop-color="{t["teal"]}" stop-opacity="0"/></linearGradient>')
    b = [card(W, h, t)]
    b.append(f'<text class="s" x="28" y="42" font-size="18" font-weight="600" fill="{t["text"]}">Monthly Contribution Graph</text>')
    sub = f"Last 30 days · {total} contributions" + (f" · best day {peak} on {fmt(series[pi][0])}" if peak else "")
    b.append(f'<text class="m" x="28" y="66" font-size="11.5" fill="{t["muted"]}">{esc(sub)}</text>')
    chips = [(f"{total / n:.1f} / day", t["teal"]), (f"{active}/30 active days", t["coral"])]
    x = W - 28
    for s, c in chips:
        w = text_width(s, "mono4", 11) + 22
        x -= w
        b.append(f'<rect x="{x:.1f}" y="28" width="{w:.1f}" height="24" rx="12" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".6"/>'
                 f'<text class="m" x="{x + w / 2:.1f}" y="44" font-size="11" fill="{c}" text-anchor="middle">{esc(s)}</text>')
        x -= 8
    for k in range(5):
        v = top * k / 4
        y = sy(v)
        b.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{t["line"]}" stroke-dasharray="{"0" if k == 0 else "3 5"}"/>')
        b.append(f'<text class="m" x="{x0 - 12}" y="{y + 4:.1f}" font-size="10.5" fill="{t["faint"]}" text-anchor="end">{int(v)}</text>')
    for i, (d, _) in enumerate(series):
        if i % 5 == 0 or i == n - 1:
            b.append(f'<text class="m" x="{sx(i):.1f}" y="{y1 + 22}" font-size="10.5" fill="{t["muted"]}" text-anchor="middle">{esc(fmt(d))}</text>')
    b.append(f'<path class="ar" d="{area}" fill="url(#ga)"/>')
    b.append(f'<path class="ln" pathLength="1" d="{line}" fill="none" stroke="{t["teal"]}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>')
    for i, (px, py) in enumerate(pts):
        if vals[i]:
            b.append(f'<circle class="dp" style="animation-delay:{.4 + i * .06:.2f}s;transform-origin:{px:.1f}px {py:.1f}px" cx="{px:.1f}" cy="{py:.1f}" r="3.6" fill="{t["card"]}" stroke="{t["teal"]}" stroke-width="2"/>')
    if pi is not None:
        px, py = pts[pi]
        b.append(f'<g class="ar"><circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{t["gold"]}"/>'
                 f'<text class="m" x="{px:.1f}" y="{py - 12:.1f}" font-size="11" fill="{t["gold"]}" text-anchor="middle">{peak}</text></g>')
    lx, ly = pts[-1]
    b.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="5" fill="none" stroke="{t["coral"]}" stroke-width="2"><animate attributeName="r" values="5;16" dur="2.2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="2.2s" repeatCount="indefinite"/></circle>'
             f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="5" fill="{t["coral"]}"/>')
    b.append(f'<text class="m" x="{W - 20}" y="{h - 12}" font-size="10.5" fill="{t["faint"]}" text-anchor="end">updated {TODAY:%d %b %Y} · IST</text>')
    return svg_doc(W, h, "".join(b), css, f"Monthly Contribution Graph: {total} contributions in the last 30 days", ("mono4", "sans6"), defs)


def _icon(t, kind, cx, cy):
    c = t["teal"]
    if kind == "pr":
        return (f'<g fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round"><circle cx="{cx - 6}" cy="{cy - 7}" r="2.6"/><circle cx="{cx - 6}" cy="{cy + 7}" r="2.6"/>'
                f'<circle cx="{cx + 6}" cy="{cy + 7}" r="2.6"/><path d="M{cx - 6} {cy - 4.4} V{cy + 4.4} M{cx - 6} {cy - 4} C {cx - 6} {cy + 1} {cx + 6} {cy - 2} {cx + 6} {cy + 4.4}"/></g>')
    if kind == "org":
        return (f'<g fill="none" stroke="{c}" stroke-width="1.8" stroke-linejoin="round"><rect x="{cx - 9}" y="{cy - 8}" width="18" height="16" rx="2"/>'
                f'<path d="M{cx - 4} {cy - 3} h2 M{cx + 2} {cy - 3} h2 M{cx - 4} {cy + 2} h2 M{cx + 2} {cy + 2} h2"/></g>')
    if kind == "trophy":
        return (f'<g fill="none" stroke="{t["gold"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M{cx - 6} {cy - 9} H{cx + 6} V{cy - 2} A6 6 0 0 1 {cx - 6} {cy - 2} Z"/>'
                f'<path d="M{cx - 6} {cy - 6} H{cx - 10} C {cx - 10} {cy - 1} {cx - 7} {cy} {cx - 5} {cy}"/><path d="M{cx + 6} {cy - 6} H{cx + 10} C {cx + 10} {cy - 1} {cx + 7} {cy} {cx + 5} {cy}"/>'
                f'<path d="M{cx} {cy + 4} V{cy + 8} M{cx - 5} {cy + 9} H{cx + 5}"/></g>')
    return (f'<g fill="none" stroke="{c}" stroke-width="1.8" stroke-linejoin="round"><path d="M{cx - 9} {cy - 6} H{cx - 2} L{cx} {cy - 3} H{cx + 9} V{cy + 8} H{cx - 9} Z"/></g>')


def highlights_svg(t, n_prs, n_merged, n_projects, n_repos):
    h = 132
    tiles = [(n_prs, "PRs opened", "pr", t["teal"], f"{n_merged} merged"),
             (n_projects, "open-source projects", "org", t["teal"], "contributed to"),
             (SIH_BUILDS, "SIH 2026 builds", "trophy", t["gold"], ""), (n_repos, "public repos", "repo", t["teal"], "")]
    css = ANIM + "".join(
        f"@keyframes o{d}{{from{{transform:translateY(0)}}to{{transform:translateY(-{d * 40}px)}}}}" for d in range(10))
    tw, gap = 198, 16
    b, defs = [], []
    for i, (val, label, icon, col, sub) in enumerate(tiles):
        x = i * (tw + gap) + 1
        b.append(f'<g class="fi" style="animation-delay:{i * .12:.2f}s">')
        b.append(f'<rect x="{x}" y="1" width="{tw - 2}" height="{h - 2}" rx="14" fill="{t["card"]}" stroke="{t["line"]}"/>')
        cx, cy = x + 36, 42
        b.append(f'<circle cx="{cx}" cy="{cy}" r="19" fill="none" stroke="{t["line"]}" stroke-width="2.5"/>')
        b.append(f'<circle class="ring" style="animation-delay:{.3 + i * .15:.2f}s" pathLength="1" cx="{cx}" cy="{cy}" r="19" fill="none" stroke="{col}" stroke-width="2.5" stroke-linecap="round" transform="rotate(-90 {cx} {cy})"/>')
        b.append(_icon(t, icon, cx, cy))
        digits = str(val)
        dx = x + 18
        defs.append(f'<clipPath id="od{i}"><rect x="{dx}" y="{68}" width="{len(digits) * 22 + 4}" height="44"/></clipPath>')
        b.append(f'<g clip-path="url(#od{i})">')
        for k, ch in enumerate(digits):
            dgt = int(ch)
            col_txt = "".join(f'<text class="m" x="{dx + k * 22}" y="{102 + j * 40}" font-size="36" font-weight="700" fill="{col if icon == "trophy" else t["text"]}">{j}</text>' for j in range(10))
            b.append(f'<g transform="translate(0 {-dgt * 40})" style="animation:o{dgt} 1.4s {.4 + i * .15 + k * .1:.2f}s cubic-bezier(.2,.8,.2,1) both">{col_txt}</g>')
        b.append("</g>")
        lx = dx + len(digits) * 22 + 10
        lines = label.split(" ", 1) if text_width(label, "sans4", 12.5) > tw - (lx - x) - 12 else [label]
        y_top = 93 if (len(lines) == 1 and not sub) else (76 if (sub and len(lines) > 1) else 84)
        for j, ln in enumerate(lines):
            b.append(f'<text class="s" x="{lx}" y="{y_top + j * 17}" font-size="12.5" fill="{t["muted"]}">{esc(ln)}</text>')
        if sub:
            b.append(f'<text class="m" x="{lx}" y="{y_top + len(lines) * 17 + 1}" font-size="11" fill="{col}">{esc(sub)}</text>')
        b.append("</g>")
    return svg_doc(W, h, "".join(b), css, f"{n_prs} pull requests opened ({n_merged} merged), {n_projects} open-source projects, {SIH_BUILDS} SIH builds, {n_repos} public repos", ("mono4", "mono7", "sans4"), "".join(defs))


# --------------------------------------------------------------------------- README table

def k(n):
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def _project_cell(p):
    return (f'<img src="https://github.com/{p["owner"]}.png?size=40" width="20" height="20" align="center"> '
            f'[**{p["repo"]}**](https://github.com/{p["repo"]})')


def _pr_cell(p, limit=54):
    title = p["title"].replace("|", "∣").replace("[", "(").replace("]", ")")
    if len(title) > limit:
        title = title[:limit].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
    if title.count("`") % 2:  # an unpaired backtick would swallow the rest of the row
        title = title.replace("`", "'")
    return f'[{title}]({p["url"]}) `#{p["number"]}`'


def _month(d):
    return dt.date.fromisoformat(d).strftime("%b&nbsp;\'%y")


STATUS = {"Merged": "🟣 Merged", "Open": "🟢 Open", "Closed": "⚪ Closed"}


def oss_table(prs, n_projects):
    if not prs:
        return '<p align="center"><sub>No pull requests yet. The first one is on its way.</sub></p>'
    best = best_per_project(prs)
    n_merged = sum(p["status"] == "Merged" for p in prs)
    out = ['<p><b>Best pull request from each project</b> <sub>· merged first, otherwise the newest open one · projects sorted by stars</sub></p>', "",
           "| Project | Pull request | Status | ⭐ Stars | Opened |", "|:--|:--|:-:|:-:|:-:|"]
    for p in best:
        out.append(f'| {_project_cell(p)} | {_pr_cell(p)} | {STATUS[p["status"]]} | {k(p["stars"])} | {_month(p["opened"])} |')
    out += ["", "<details>", f"<summary><b>All pull requests ({len(prs)})</b></summary>", "",
            "| Project | Pull request | Status | Opened |", "|:--|:--|:-:|:-:|"]
    for p in prs:
        out.append(f'| [{p["repo"]}](https://github.com/{p["repo"]}) | {_pr_cell(p)} | {STATUS[p["status"]]} | {_month(p["opened"])} |')
    out += ["", "</details>", "",
            f'<p align="right"><sub>{len(prs)} pull requests across {n_projects} open-source projects · {n_merged} merged · refreshed daily</sub></p>']
    return "\n".join(out)


def patch_readme(block):
    p = os.path.join(ROOT, "README.md")
    s = open(p, encoding="utf-8").read()
    new = re.sub(r"(<!-- OSS:START -->)[\s\S]*?(<!-- OSS:END -->)", lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}", s)
    if new != s:
        open(p, "w", encoding="utf-8").write(new)


def main():
    days = calendar()
    # The run happens just after midnight IST, so the newest full day in the calendar is "today" for the graph.
    end = max(days) if days else TODAY
    total = sum(days.values())
    first = min((d for d, c in days.items() if c), default=None)
    cur, lon = streaks(days, end)
    series = [(end - dt.timedelta(days=29 - i), days.get(end - dt.timedelta(days=29 - i), 0)) for i in range(30)]
    prs = pull_requests()
    projects = {p["repo"] for p in prs}
    n_merged = sum(p["status"] == "Merged" for p in prs)
    repos = own_repo_count()
    for name, t in THEMES.items():
        write("stats.svg", name, stats_svg(t, total, first, cur, lon))
        write("graph.svg", name, graph_svg(t, series))
        write("highlights.svg", name, highlights_svg(t, len(prs), n_merged, len(projects), repos))
    patch_readme(oss_table(prs, len(projects)))
    print(f"total={total} current={cur[0]} longest={lon[0]} last30={sum(c for _, c in series)} "
          f"prs={len(prs)} merged={n_merged} projects={len(projects)} repos={repos}")


if __name__ == "__main__":
    main()

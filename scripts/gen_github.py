"""Generate assets/github.svg: a GitHub stats card in the profile's own style.

Replaces third-party stats cards (which go down or get rate-limited) with data
pulled straight from GitHub's REST API (stdlib only). Uses $GITHUB_TOKEN when
set (as in Actions) for higher rate limits; works without it locally.
If the API can't be reached, the existing card is left untouched.

    python scripts/gen_github.py
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = "Kartikey-cs"
OUT = Path(__file__).resolve().parent.parent / "assets" / "github.svg"
SKIP_REPOS = {USER}                               # the profile repo itself is just README tooling
SKIP_LANGS = {"Jupyter Notebook", "Makefile"}     # notebook JSON and build files would swamp real code

FONT = "Segoe UI, Ubuntu, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, monospace"
BG, PANEL, BORDER, MUTED, TEXT = "#0d1117", "#161b22", "#30363d", "#8b949e", "#c9d1d9"
TEAL = "#4FD1C5"
LANG_COLOURS = {"C": "#A8B9CC", "C++": "#f34b7d", "Python": "#3572A5", "Go": "#00ADD8",
                "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Java": "#b07219"}
W, H = 880, 210


def api(path: str) -> dict | list:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-card-generator"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request("https://api.github.com" + path, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def search_count(kind: str, query: str) -> int:
    return api(f"/search/{kind}?q={urllib.parse.quote(query)}&per_page=1")["total_count"]


def collect(today: dt.date) -> dict:
    user = api(f"/users/{USER}")
    repos = [r for r in api(f"/users/{USER}/repos?per_page=100&type=owner") if not r["fork"]]
    langs: dict[str, int] = {}
    for r in repos:
        if r["name"] in SKIP_REPOS:
            continue
        for lang, size in api(f"/repos/{USER}/{r['name']}/languages").items():
            if lang not in SKIP_LANGS:
                langs[lang] = langs.get(lang, 0) + size
    year_ago = today - dt.timedelta(days=365)
    return {
        "commits": search_count("commits", f"author:{USER} committer-date:>{year_ago}"),
        "prs": search_count("issues", f"author:{USER} type:pr"),
        "stars": sum(r["stargazers_count"] for r in repos),
        "repos": len(repos),
        "since": dt.date.fromisoformat(user["created_at"][:10]),
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
    }


def kt(*t: float) -> str:
    return ";".join(f"{x:.4f}" for x in t)


def text(x, y, s, size=12, fill=TEXT, weight=400, anchor="start", font=FONT):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(str(s))}</text>')


def card(d: dict) -> str:
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-label="GitHub stats for {USER}: {d["commits"]} commits in the past year, {d["prs"]} pull requests">',
           f'<title>GitHub: {d["commits"]} commits this year, {d["prs"]} PRs, {d["stars"]} stars</title>',
           '<defs><linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
           '<stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
           '</linearGradient><clipPath id="bar"><rect x="24" y="160" width="832" height="10" rx="5"/></clipPath></defs>',
           f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>']

    # header
    out.append(f'<circle cx="32" cy="31" r="6" fill="{TEAL}"><animate attributeName="opacity" '
               f'values="1;.35;1" dur="2s" repeatCount="indefinite"/></circle>')
    out.append(text(46, 37, "GitHub", 19, TEAL, 700))
    out.append(text(114, 37, f"· {USER}", 14, MUTED))
    out.append(text(W - 24, 37, f"coding here since {d['since']:%b %Y}", 12, MUTED, anchor="end"))

    # stat tiles slide up and fade in one after another
    tiles = [(d["commits"], "commits this year"), (d["prs"], "pull requests"),
             (d["stars"], "stars earned"), (d["repos"], "repositories")]
    tw, gap = (W - 48 - 3 * 12) / 4, 12
    for i, (n, label) in enumerate(tiles):
        x = 24 + i * (tw + gap)
        s = (0.15 + i * 0.18) / 1.8
        out.append(f'<g><animate attributeName="opacity" values="0;0;1" keyTimes="{kt(0, s, min(s + .25, 1))}" dur="1.8s" fill="freeze"/>'
                   f'<animateTransform attributeName="transform" type="translate" values="0 8;0 8;0 0" '
                   f'keyTimes="{kt(0, s, min(s + .25, 1))}" dur="1.8s" fill="freeze"/>'
                   f'<rect x="{x:.1f}" y="56" width="{tw:.1f}" height="70" rx="10" fill="{PANEL}" stroke="{BORDER}"/>'
                   + text(f"{x + 16:.1f}", 95, f"{n:,}", 26, "#ffffff", 700, font=MONO)
                   + text(f"{x + 16:.1f}", 114, label, 11.5, MUTED) + '</g>')

    # language bar: segments grow in from the left, then a shine sweeps across on a loop
    total = sum(size for _, size in d["langs"]) or 1
    top = d["langs"][:5]
    out.append(text(24, 150, "languages, by code size", 11.5, MUTED))
    out.append(f'<rect x="24" y="160" width="832" height="10" rx="5" fill="#21262d"/>')
    out.append('<g clip-path="url(#bar)">')
    x = 24.0
    for i, (lang, size) in enumerate(top):
        w = size / total * 832
        s = (0.4 + i * 0.2) / 2.0
        out.append(f'<rect x="{x:.1f}" y="160" width="{w:.1f}" height="10" fill="{LANG_COLOURS.get(lang, TEAL)}">'
                   f'<animate attributeName="width" values="0;0;{w:.1f}" keyTimes="{kt(0, s, min(s + .3, 1))}" dur="2s" fill="freeze"/></rect>')
        x += w
    out.append('<rect x="-60" y="160" width="60" height="10" fill="url(#shine)">'
               '<animateTransform attributeName="transform" type="translate" values="0 0;960 0;960 0" '
               'keyTimes="0;0.6;1" dur="5s" begin="2.2s" repeatCount="indefinite"/></rect></g>')
    lx = 24.0
    for lang, size in top:
        colour = LANG_COLOURS.get(lang, TEAL)
        label = f"{lang} {size / total:.1%}"
        out.append(f'<circle cx="{lx + 5:.1f}" cy="189" r="5" fill="{colour}"/>')
        out.append(text(f"{lx + 15:.1f}", 193, label, 12, TEXT))
        lx += 15 + len(label) * 6.9 + 22
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    today = dt.datetime.now(dt.timezone.utc).date()
    try:
        data = collect(today)
    except Exception as e:  # network hiccup, rate limit, API change…
        print(f"GitHub fetch failed ({e}); keeping the existing card.")
        sys.exit(0)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(card(data), encoding="utf-8")
    print(f"wrote {OUT.name}: {data['commits']} commits, {data['prs']} PRs, {data['stars']} stars, "
          f"{data['repos']} repos, langs={[(l, round(s / sum(v for _, v in data['langs']) * 100, 1)) for l, s in data['langs']]}")


if __name__ == "__main__":
    main()

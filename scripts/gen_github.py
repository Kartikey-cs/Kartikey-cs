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

from cardstyle import HAZE, RULE, figure, header, heat, open_svg

USER = "Kartikey-cs"
OUT = Path(__file__).resolve().parent.parent / "assets" / "github.svg"
SKIP_REPOS = {USER}                               # the profile repo itself is just README tooling
SKIP_LANGS = {"Jupyter Notebook", "Makefile"}     # notebook JSON and build files would swamp real code

W, H = 880, 226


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


def card(d: dict) -> str:
    label = (f"GitHub stats for {USER}: {d['commits']} commits in the past year, {d['prs']} pull requests, "
             f"{d['repos']} repositories, {d['stars']} stars")
    total = sum(size for _, size in d["langs"]) or 1
    top = d["langs"][:5]
    # biggest language runs hottest; the bar fills in once, left to right
    css = ("@keyframes fill{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
           ".seg{transform-box:fill-box;transform-origin:left;animation:fill .9s cubic-bezier(.2,.7,.2,1) both}")
    out = open_svg(W, H, label, css)
    out.append(header("GitHub", USER, f"on GitHub since {d['since']:%B %Y}", W))

    # the stats as a sentence, numerals set large
    out.append(f'<text x="32" y="104" font-size="19">{figure(d["commits"], "commits in the past year")}</text>')
    out.append(f'<text x="32" y="148" font-size="19">{figure(d["prs"], "pull requests,")}'
               f'{figure(d["repos"], "repositories,", 14)}{figure(d["stars"], "stars" if d["stars"] != 1 else "star", 14)}</text>')

    # language scale: share of code, ticked every 10%
    x0, span, y = 32, W - 64, 178
    out.append(f'<rect x="{x0}" y="{y}" width="{span}" height="8" fill="{RULE}"/>')
    shades = [0.9, 0.7, 0.52, 0.4, 0.3]
    x = float(x0)
    legend = []
    for i, (lang, size) in enumerate(top):
        w = size / total * span
        colour = heat(shades[i])
        out.append(f'<rect class="seg" style="animation-delay:{.15 + i * .25:.2f}s" x="{x:.1f}" y="{y}" '
                   f'width="{w:.1f}" height="8" fill="{colour}"/>')
        legend.append(f'<tspan dx="{0 if i == 0 else 22}" fill="{colour}" font-weight="600">{escape(lang)}</tspan>'
                      f'<tspan dx="5" class="haze">{size / total:.0%}</tspan>')
        x += w
    for k in range(11):
        tx = x0 + span * k / 10
        out.append(f'<rect x="{tx - .5:.1f}" y="{y - 5}" width="1" height="{4 if k % 5 else 5}" fill="{HAZE}" opacity=".55"/>')
    out.append(f'<text x="{x0}" y="{y + 30}" font-size="14">{"".join(legend)}</text>')
    out.append(f'<text x="{W - 32}" y="{y + 30}" font-size="13" class="haze" text-anchor="end">share of code</text>')
    out.append("</svg>")
    return "\n".join(l for l in out if l)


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

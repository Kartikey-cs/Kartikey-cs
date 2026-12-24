"""Generate assets/leetcode.svg: a compact animated LeetCode widget.

Pulls public stats for the user from LeetCode's GraphQL API (stdlib only):
solved counts by difficulty, languages and the past year's submission
calendar. If LeetCode can't be reached, the existing card is left untouched
so the README never shows a broken image.

    python scripts/gen_leetcode.py
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = "kartikey_cs"
OUT = Path(__file__).resolve().parent.parent / "assets" / "leetcode.svg"

QUERY = """
query($u: String!) {
  allQuestionsCount { difficulty count }
  matchedUser(username: $u) {
    profile { ranking }
    submitStatsGlobal { acSubmissionNum { difficulty count } }
    languageProblemCount { languageName problemsSolved }
    userCalendar { streak totalActiveDays submissionCalendar }
  }
}"""

FONT = "Segoe UI, Ubuntu, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, monospace"
BG, BORDER, MUTED, TEXT = "#0d1117", "#30363d", "#8b949e", "#c9d1d9"
TEAL, ORANGE = "#4FD1C5", "#FFA116"
DIFF = {"Easy": "#00B8A3", "Medium": "#FFC01E", "Hard": "#FF375F"}  # LeetCode's own difficulty colours
HEAT = ["#161b22", "#0e4f4a", "#138a80", "#2cc5b8", "#7ff2e8"]
W, H = 880, 312


def fetch() -> dict:
    req = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Content-Type": "application/json", "Referer": f"https://leetcode.com/u/{USER}/",
                 "User-Agent": "Mozilla/5.0 (profile-card-generator)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)["data"]
    if not data or not data.get("matchedUser"):
        raise ValueError("user not found or empty response")
    return data


def kt(*t: float) -> str:
    return ";".join(f"{x:.4f}" for x in t)


def grow(start: float, end: float, dur: float) -> str:
    """keyTimes for an animation that starts at 0s (so it never stays hidden) and grows between start..end."""
    return kt(0, start / dur, end / dur)


def text(x, y, s, size=12, fill=TEXT, weight=400, anchor="start", font=FONT):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(str(s))}</text>')


def card(data: dict, today: dt.date) -> str:
    m = data["matchedUser"]
    totals = {d["difficulty"]: d["count"] for d in data["allQuestionsCount"]}
    solved = {d["difficulty"]: d["count"] for d in m["submitStatsGlobal"]["acSubmissionNum"]}
    langs = sorted(m["languageProblemCount"], key=lambda l: -l["problemsSolved"])[:4]
    cal_raw = json.loads(m["userCalendar"]["submissionCalendar"])
    cal = {dt.datetime.fromtimestamp(int(k), dt.timezone.utc).date(): v for k, v in cal_raw.items()}

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-label="LeetCode stats for {USER}: {solved["All"]} problems solved">',
           f'<title>LeetCode: {solved["All"]} solved ({solved["Easy"]} easy, {solved["Medium"]} medium, {solved["Hard"]} hard)</title>',
           '<defs><linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="#4FD1C5" stop-opacity="0"/>'
           '<stop offset=".5" stop-color="#4FD1C5" stop-opacity=".25"/><stop offset="1" stop-color="#4FD1C5" stop-opacity="0"/>'
           '</linearGradient></defs>',
           f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>']

    # header
    out.append(f'<circle cx="32" cy="31" r="6" fill="{ORANGE}"><animate attributeName="opacity" '
               f'values="1;.35;1" dur="2s" repeatCount="indefinite"/></circle>')
    out.append(text(46, 37, "LeetCode", 19, ORANGE, 700))
    out.append(text(132, 37, f"· {USER}", 14, MUTED))
    out.append(text(W - 24, 37, f"rank #{m['profile']['ranking']:,}", 12, MUTED, anchor="end"))

    # ring: solved split by difficulty
    cx, cy, r = 84, 118, 44
    circ = 2 * math.pi * r
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#21262d" stroke-width="10"/>')
    offset = 0.0
    for i, d in enumerate(("Easy", "Medium", "Hard")):
        seg = solved[d] / max(solved["All"], 1) * circ
        start = 0.2 + i * 0.35
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{DIFF[d]}" stroke-width="10" '
                   f'stroke-dasharray="{seg:.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 {cx} {cy})">'
                   f'<animate attributeName="opacity" values="0;0;1" keyTimes="{grow(start, start + .4, 2.0)}" '
                   f'dur="2s" fill="freeze"/></circle>')
        offset += seg
    out.append(text(cx, cy + 5, solved["All"], 26, "#ffffff", 700, "middle", MONO))
    out.append(text(cx, cy + 22, "solved", 11, MUTED, anchor="middle"))
    out.append(text(cx, 184, f"of {totals['All']:,}", 11, MUTED, anchor="middle"))

    # difficulty bars
    bx, bw = 168, 290
    for i, d in enumerate(("Easy", "Medium", "Hard")):
        y = 82 + i * 38
        width = max(solved[d] / max(totals[d], 1) * bw, 3)
        out.append(text(bx, y, d, 12.5, DIFF[d], 700))
        out.append(text(bx + bw, y, f"{solved[d]} / {totals[d]:,}", 11.5, TEXT, anchor="end", font=MONO))
        out.append(f'<rect x="{bx}" y="{y + 7}" width="{bw}" height="6" rx="3" fill="#21262d"/>')
        out.append(f'<rect x="{bx}" y="{y + 7}" width="{width:.1f}" height="6" rx="3" fill="{DIFF[d]}">'
                   f'<animate attributeName="width" values="0;0;{width:.1f}" keyTimes="{grow(.2 + i * .25, 1.2 + i * .25, 2.2)}" '
                   f'dur="2.2s" fill="freeze"/></rect>')

    # languages
    lx = 510
    top_lang = langs[0]["problemsSolved"] if langs else 1
    max_w = W - 24 - (lx + 80) - 34
    for i, lang in enumerate(langs):
        y = 80 + i * 26
        n = lang["problemsSolved"]
        width = max(n / top_lang * max_w, 3)
        first = i == 0
        out.append(text(lx, y, lang["languageName"], 12, TEXT if first else MUTED, 700 if first else 400, font=MONO))
        out.append(f'<rect x="{lx + 80}" y="{y - 9}" width="{width:.1f}" height="10" rx="3" fill="{TEAL if first else "#2c6f69"}">'
                   f'<animate attributeName="width" values="0;0;{width:.1f}" keyTimes="{grow(.3 + i * .15, 1.1 + i * .15, 2.0)}" '
                   f'dur="2s" fill="freeze"/></rect>')
        out.append(text(lx + 86 + width, y, n, 11, MUTED, font=MONO))

    # heatmap: last 53 weeks, Sunday-first columns
    pitch, size, hx, hy = 11.2, 8.6, 24, 222
    row_today = (today.weekday() + 1) % 7
    start = today - dt.timedelta(days=row_today + 52 * 7)
    q = sorted(v for v in cal.values() if v)
    cuts = [q[int(len(q) * f)] for f in (.25, .5, .75)] if q else [1, 2, 3]
    last_month = None
    for i in range((today - start).days + 1):
        d = start + dt.timedelta(days=i)
        col, row = divmod(i, 7)
        x, y = hx + col * pitch, hy + row * pitch
        if row == 0 and d.month != last_month:
            last_month = d.month
            if col < 51 and (col > 0 or d.day <= 7):  # skip a partial first month so labels don't collide
                out.append(text(x, hy - 7, f"{d:%b}", 9.5, MUTED))
        n = cal.get(d, 0)
        level = 0 if n == 0 else 1 + sum(n > c for c in cuts)
        t0 = 0.1 + col * 0.03
        anim = (f'<animate attributeName="opacity" values="0;0;1" keyTimes="{grow(t0, t0 + .3, 2.2)}" dur="2.2s" fill="freeze"/>'
                if n else "")
        stroke = f' stroke="{ORANGE}" stroke-width="1.3"' if d == today else ""
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="2" fill="{HEAT[level]}"{stroke}>'
                   f'<title>{d:%d %b %Y}: {n} submission{"s" if n != 1 else ""}</title>{anim}</rect>')
    span = 53 * pitch
    # clip on a wrapper group: a clip on the moving rect itself would move with it
    out.append(f'<clipPath id="heat"><rect x="{hx}" y="{hy - 3}" width="{span:.0f}" height="{7 * pitch + 3:.0f}"/></clipPath>')
    out.append(f'<g clip-path="url(#heat)"><rect x="{hx - 36}" y="{hy - 3}" width="36" height="{7 * pitch + 3:.0f}" fill="url(#scan)">'
               f'<animateTransform attributeName="transform" type="translate" values="0 0;{span + 36:.0f} 0;{span + 36:.0f} 0" '
               f'keyTimes="0;0.7;1" dur="6s" begin="2.4s" repeatCount="indefinite"/></rect></g>')

    # streak panel beside the heatmap
    current, day = 0, today if cal.get(today) else today - dt.timedelta(days=1)
    while cal.get(day):
        current += 1
        day -= dt.timedelta(days=1)
    sx = hx + span + 30
    out.append(text(sx, 252, current, 30, TEAL, 700, font=MONO))
    out.append(text(sx + len(str(current)) * 18 + 8, 252, f"day streak", 12.5, TEXT))
    out.append(text(sx, 274, f"best {m['userCalendar']['streak']} · {m['userCalendar']['totalActiveDays']} active days", 11.5, MUTED, font=MONO))
    out.append(text(sx, 292, f"{sum(cal.values()):,} submissions / yr", 11.5, MUTED, font=MONO))
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    try:
        data = fetch()
    except Exception as e:  # network hiccup, API change, rate limit…
        print(f"LeetCode fetch failed ({e}); keeping the existing card.")
        sys.exit(0)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(card(data, dt.datetime.now(dt.timezone.utc).date()), encoding="utf-8")
    print(f"wrote {OUT.name}")


if __name__ == "__main__":
    main()

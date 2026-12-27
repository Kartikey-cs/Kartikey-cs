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
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

from cardstyle import COLD, HAZE, INK, NIGHT, RULE, figure, header, heat, open_svg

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

W, H = 880, 302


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


DIFF_HEAT = {"Easy": 0.52, "Medium": 0.7, "Hard": 0.93}   # difficulty as temperature: hard runs hottest


def hottest(cal: dict[dt.date, int], start: dt.date, n: int = 3) -> list[dt.date]:
    """Busiest days, at least four weeks apart so the spot meter visibly moves between them."""
    picked: list[dt.date] = []
    for day, count in sorted(cal.items(), key=lambda kv: -kv[1]):
        if count and day >= start and all(abs((day - p).days) >= 28 for p in picked):
            picked.append(day)
        if len(picked) == n:
            break
    return picked


def card(data: dict, today: dt.date) -> str:
    m = data["matchedUser"]
    totals = {d["difficulty"]: d["count"] for d in data["allQuestionsCount"]}
    solved = {d["difficulty"]: d["count"] for d in m["submitStatsGlobal"]["acSubmissionNum"]}
    langs = sorted(m["languageProblemCount"], key=lambda l: -l["problemsSolved"])
    cal_raw = json.loads(m["userCalendar"]["submissionCalendar"])
    cal = {dt.datetime.fromtimestamp(int(k), dt.timezone.utc).date(): v for k, v in cal_raw.items()}

    # heat image geometry: the past 53 weeks, Sunday-first columns, cells blurred together
    hx, hy, cols = 32, 66, 53
    pitch = 14.0
    hw, hh = cols * pitch, 7 * pitch
    row_today = (today.weekday() + 1) % 7
    start = today - dt.timedelta(days=row_today + (cols - 1) * 7)
    year = {d: n for d, n in cal.items() if start <= d <= today}
    peak = max(year.values(), default=0) or 1
    spots = hottest(year, start)

    hop = len(spots) * 3
    share = 100 / max(len(spots), 1)
    css = ("@keyframes develop{from{opacity:0}to{opacity:1}}"
           ".develop{animation:develop 1.3s ease-out both}.hud{animation:appear .4s 1.1s both}"
           ".spot{opacity:0}.spot.first{opacity:1}"
           f"@keyframes hop{{0%,{share - 3:.1f}%{{opacity:1}}{share:.1f}%,100%{{opacity:0}}}}")
    defs = (f'<filter id="blur" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="{pitch * .42:.1f}"/></filter>'
            f'<clipPath id="frame"><rect x="{hx}" y="{hy}" width="{hw:.0f}" height="{hh:.0f}" rx="4"/></clipPath>'
            '<linearGradient id="scale" x1="0" y1="1" x2="0" y2="0">'
            + "".join(f'<stop offset="{k / 8:.3f}" stop-color="{heat(.12 + .88 * k / 8)}"/>' for k in range(9))
            + "</linearGradient>")
    label = (f"LeetCode stats for {USER}: {solved['All']} problems solved ({solved['Easy']} easy, "
             f"{solved['Medium']} medium, {solved['Hard']} hard), {sum(year.values())} submissions in the past year")
    out = open_svg(W, H, label, css, defs)
    out.append(header("LeetCode", USER, f"global rank {m['profile']['ranking']:,}", W))

    # the year as a thermal image
    out.append(f'<g clip-path="url(#frame)"><rect x="{hx}" y="{hy}" width="{hw:.0f}" height="{hh:.0f}" fill="{COLD}"/>'
               '<g class="develop" filter="url(#blur)">')
    for i in range((today - start).days + 1):
        d = start + dt.timedelta(days=i)
        n = year.get(d, 0)
        if n:
            col, row = divmod(i, 7)
            out.append(f'<rect x="{hx + col * pitch:.1f}" y="{hy + row * pitch:.1f}" width="{pitch}" height="{pitch}" '
                       f'fill="{heat(.18 + .82 * (n / peak) ** .5)}"/>')
    out.append("</g></g>")

    # temperature scale beside it: 0 at the bottom, the busiest day at the top
    sx = hx + hw + 16
    out.append(f'<rect x="{sx:.0f}" y="{hy}" width="7" height="{hh:.0f}" fill="url(#scale)"/>')
    out.append(f'<text x="{sx + 15:.0f}" y="{hy + 9}" font-size="13">{peak}</text>')
    out.append(f'<text x="{sx + 15:.0f}" y="{hy + 25}" font-size="11" class="haze">a day</text>')
    out.append(f'<text x="{sx + 15:.0f}" y="{hy + hh:.0f}" font-size="13" class="haze">0</text>')

    # month ticks under the image
    last = None
    for col in range(cols):
        d = start + dt.timedelta(days=col * 7)
        if d.month != last:
            last = d.month
            if 0 < col < cols - 2:
                out.append(f'<text x="{hx + col * pitch:.1f}" y="{hy + hh + 18:.0f}" font-size="11" class="haze">{d:%b}</text>')

    # spot meter: hops between the busiest days, reading out each one
    out.append('<g class="hud">')
    for k, d in enumerate(spots):
        i = (d - start).days
        col, row = divmod(i, 7)
        cx, cy = hx + (col + .5) * pitch, hy + (row + .5) * pitch
        anim = f' style="animation:hop {hop}s {k * 3}s infinite"' if len(spots) > 1 else ""
        arms = "".join(f'<line x1="{cx + dx * 4:.1f}" y1="{cy + dy * 4:.1f}" x2="{cx + dx * 11:.1f}" y2="{cy + dy * 11:.1f}"/>'
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        right = cx < hx + hw - 150
        tx, anchor = (cx + 16, "start") if right else (cx - 16, "end")
        n = year[d]
        out.append(f'<g class="spot{" first" if k == 0 else ""}"{anim}>'
                   f'<g stroke="{NIGHT}" stroke-width="3.5" stroke-linecap="round" opacity=".7">{arms}</g>'
                   f'<g stroke="{INK}" stroke-width="1.5" stroke-linecap="round">{arms}</g>'
                   f'<text x="{tx:.1f}" y="{cy + 5:.1f}" font-size="15" font-weight="600" text-anchor="{anchor}" '
                   f'stroke="{NIGHT}" stroke-width="3" stroke-opacity=".75" paint-order="stroke">{n}'
                   f'<tspan dx="5" font-size="12" font-weight="400">submission{"s" if n != 1 else ""} on {d.day} {d:%b}</tspan></text></g>')
    out.append("</g>")

    # solved, split by difficulty
    by = 232
    out.append(f'<text x="32" y="{by}" font-size="19">{figure(solved["All"], "solved")}'
               f'<tspan dx="6" class="haze">of {totals["All"]:,} problems</tspan></text>')
    bw, x = 456.0, 32.0
    legend = []
    for i, diff in enumerate(("Easy", "Medium", "Hard")):
        w = solved[diff] / max(solved["All"], 1) * bw
        colour = heat(DIFF_HEAT[diff])
        out.append(f'<rect x="{x:.1f}" y="{by + 16}" width="{max(w - 2, 1):.1f}" height="8" fill="{colour}"/>')
        legend.append(f'<tspan dx="{0 if i == 0 else 20}" fill="{colour}" font-weight="600">{diff}</tspan>'
                      f'<tspan dx="5">{solved[diff]}</tspan>')
        x += w
    out.append(f'<text x="32" y="{by + 48}" font-size="14">{"".join(legend)}</text>')

    # practice habits, right column
    current, day = 0, today if cal.get(today) else today - dt.timedelta(days=1)
    while cal.get(day):
        current += 1
        day -= dt.timedelta(days=1)
    best, active = m["userCalendar"]["streak"], m["userCalendar"]["totalActiveDays"]
    lang_line = ", ".join(f"{l['languageName'].replace('Python3', 'Python')} {l['problemsSolved']}" for l in langs[:3])
    rx = 540

    def line(y: int, *parts: tuple[str, bool]) -> str:
        spans = "".join(f'<tspan{"" if strong else " class=\"haze\""}>{escape(t)}</tspan>' for t, strong in parts)
        return f'<text x="{rx}" y="{y}" font-size="14">{spans}</text>'

    streak = (("Current streak ", False), (f"{current} day{'s' if current != 1 else ''}", True), (", best ", False), (f"{best}", True)) \
        if current else (("Best streak ", False), (f"{best} days", True))
    out.append(line(by - 6, *streak))
    out.append(line(by + 20, (f"{active}", True), (" active days, ", False), (f"{sum(year.values()):,}", True), (" submissions", False)))
    out.append(line(by + 46, ("Solved in ", False), (lang_line, True)))
    out.append("</svg>")
    return "\n".join(l for l in out if l)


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

"""Build the Dwell card: how a minute of screen time travels, and that none of it leaves the computer.

Writes assets/dwell-flow.svg. It wears Dwell's own dusk theme (the viewer's darker browns), so the
card reads as a window into the app; its frame matches the ML cards. Stdlib only:

    python scripts/gen_dwell.py

The footer's numbers were measured on a running copy of Dwell 1.0.0 (Task Manager's figures for
Dwell-Tracker.exe after 43 minutes of tracking); update MEASURED when you measure again.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "dwell-flow.svg"

# Dwell's dusk theme, from viewer.cpp
BG, PANEL, INK, MUTE, ACC, LINE, DIM = "#564230", "#624C37", "#FBF3D0", "#E0CEA6", "#F0A35E", "#806A4C", "#B8A27F"
SITE = "#E3C98F"  # the site packets: a paler amber, so the two flows stay apart
FONT = "Segoe UI, Ubuntu, Helvetica, Arial, sans-serif"
NUMS = "Bahnschrift, 'Roboto Condensed', 'Arial Narrow', sans-serif"
MEASURED = "measured on a running copy: 0.28 s of CPU in 43 minutes, 2.1 MB of private memory"

# (title, line 1, line 2), by (row, column)
BOXES = {
    (0, 0): ("Windows", "the app in front changes,", "you lock it, or it sleeps"),
    (0, 1): ("Dwell-Tracker", "app name, start and end;", "saves once a minute"),
    (0, 2): ("dwell.db", "one SQLite file", "in your user folder"),
    (0, 3): ("Viewer", "day, week, year,", "or any range of days"),
    (1, 0): ("Browser tab", "only the active tab of", "the window in front"),
    (1, 1): ("Extension", "sends the host name", "only, like youtube.com"),
    (1, 2): ("Site helper", "writes the site", "beside the app's time"),
}


def kt(*t: float) -> str:
    return ";".join(f"{x:.4f}" for x in t)


def build() -> str:
    w, h = 880, 392
    bw, bh, gap = 150, 84, 20
    rx0, ry0 = 20, 74  # "your computer": the dashed region
    top, row_gap = 108, 46
    ox = rx0 + 14
    rw = 4 * bw + 3 * gap + 28
    pos = {rc: (ox + rc[1] * (bw + gap), top + rc[0] * (bh + row_gap)) for rc in BOXES}
    centre = {rc: (x + bw / 2, y + bh / 2) for rc, (x, y) in pos.items()}
    rh = top + 2 * bh + row_gap + 18 - ry0

    label = ("How Dwell works: Windows tells the tracker which app is in front, the tracker saves it to dwell.db, "
             "and the viewer reads it. The browser extension sends only the site's host name to a helper that "
             "writes it to the same file. Everything stays on the computer: 0 bytes are sent to the internet.")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'role="img" aria-label="{label}"><title>{label}</title>',
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{BG}" stroke="{LINE}" stroke-width="2"/>',
           f'<text x="24" y="34" font-family="{FONT}" font-size="18" font-weight="700" fill="{ACC}">How Dwell works</text>',
           f'<text x="24" y="53" font-family="{FONT}" font-size="12" fill="{MUTE}">'
           f'follow the dots · amber = apps, pale = websites · nothing crosses the dashed line</text>']

    # the computer, and the internet outside it
    out.append(f'<rect x="{rx0}" y="{ry0}" width="{rw}" height="{rh}" rx="12" fill="none" stroke="{DIM}" '
               f'stroke-width="1.5" stroke-dasharray="6 6"/>'
               f'<text x="{rx0 + 14}" y="{ry0 + 20}" font-family="{FONT}" font-size="12" fill="{DIM}">your computer</text>')
    ix = rx0 + rw + 20
    iw = w - 20 - ix
    icx = ix + iw / 2
    out.append(f'<rect x="{ix}" y="{ry0}" width="{iw}" height="{rh}" rx="12" fill="{PANEL}" opacity=".45"/>'
               f'<text x="{icx}" y="{ry0 + 20}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{DIM}">the internet</text>'
               f'<text x="{icx}" y="{ry0 + rh / 2 + 14}" text-anchor="middle" font-family="{NUMS}" font-size="64" '
               f'font-weight="300" fill="{INK}">0</text>'
               f'<text x="{icx}" y="{ry0 + rh / 2 + 40}" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{MUTE}">bytes sent</text>'
               f'<text x="{icx}" y="{ry0 + rh / 2 + 58}" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{DIM}">no networking code at all</text>')

    # The two routes run along box edges, so the dots (drawn over the boxes) never cross any text:
    # apps along the bottom edge of row 1; sites along the top edge of row 2, then up into dwell.db.
    e1, e2 = top + bh, top + bh + row_gap
    apps = [(centre[(0, c)][0], e1) for c in range(4)]
    sites = [(centre[(1, c)][0], e2) for c in range(3)] + [(centre[(0, 2)][0], e1)]
    total = 7.0
    dots = []

    def route(pts, boxes, colour, begin):
        d = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
        out.append(f'<path d="{d}" stroke="{LINE}" stroke-width="2" fill="none" stroke-dasharray="5 5">'
                   f'<animate attributeName="stroke-dashoffset" values="20;0" dur="1s" repeatCount="indefinite"/></path>')
        seg = [abs(bx - ax) + abs(by - ay) for (ax, ay), (bx, by) in zip(pts, pts[1:])]
        length, travel = sum(seg), 5.0
        arrive = [0.0]
        for s in seg:
            arrive.append(arrive[-1] + s / length * travel)
        key_t = [a / total for a in arrive] + [1.0]
        key_p = [sum(seg[:i]) / length for i in range(len(pts))] + [1.0]
        dots.append(f'<circle r="6" fill="{colour}" stroke="{BG}" stroke-width="2"><animateMotion path="{d}" dur="{total}s" begin="{begin}s" '
                   f'repeatCount="indefinite" keyPoints="{kt(*key_p)}" keyTimes="{kt(*key_t)}" calcMode="linear"/></circle>')
        return [(b, (a + begin) % total / total) for b, a in zip(boxes, arrive)]

    lights = route(apps, [(0, 0), (0, 1), (0, 2), (0, 3)], ACC, 0)
    lights += route(sites, [(1, 0), (1, 1), (1, 2), (0, 2)], SITE, 3.5)
    flash = {}
    for b, t in lights:
        flash.setdefault(b, []).append(t)

    for rc, (x, y) in pos.items():
        title, l1, l2 = BOXES[rc]
        anim = ""
        for t in flash.get(rc, []):
            a, z = max(t - 0.001, 0), min(t + 0.12, 0.999)
            anim += (f'<animate attributeName="stroke" values="{LINE};{LINE};{ACC};{LINE};{LINE}" '
                     f'keyTimes="{kt(0, a, min(t + 0.01, 0.998), z, 1)}" dur="{total}s" repeatCount="indefinite"/>')
        db = rc == (0, 2)
        out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{PANEL}" '
                   f'stroke="{ACC if db else LINE}" stroke-width="2">{"" if db else anim}</rect>')
        out.append(f'<text x="{x + 14}" y="{y + 27}" font-family="{FONT}" font-size="14" font-weight="700" fill="{INK}">{title}</text>')
        for k, line in enumerate((l1, l2)):
            out.append(f'<text x="{x + 14}" y="{y + 52 + k * 17}" font-family="{FONT}" font-size="11.5" fill="{MUTE}">{line}</text>')

    # what the empty corner holds: the rules that keep it private
    nx, ny = pos[(1, 2)][0] + bw + gap, top + bh + row_gap
    for k, line in enumerate(("Never recorded:", "window titles, keystrokes,", "screenshots, full addresses,",
                              "incognito windows")):
        out.append(f'<text x="{nx}" y="{ny + 18 + k * 17}" font-family="{FONT}" font-size="{12 if k == 0 else 11.5}" '
                   f'font-weight="{700 if k == 0 else 400}" fill="{INK if k == 0 else MUTE}">{line}</text>')

    out.extend(dots)  # over the boxes
    out.append(f'<text x="24" y="{h - 20}" font-family="{FONT}" font-size="11.5" fill="{DIM}">{MEASURED}</text>')
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

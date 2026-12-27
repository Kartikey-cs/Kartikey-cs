"""Shared look for the stats cards: a thermal-camera palette and an instrument typeface.

The profile's main project spots phones overheating, so the cards read like a
thermal imager pointed at the year: activity is heat, on the "inferno" ramp.
"""
from __future__ import annotations

from xml.sax.saxutils import escape

NIGHT = "#140c2c"   # card background
COLD = "#1f0f48"    # zero activity in a heat image
INK = "#f3eefa"     # primary text
HAZE = "#9d92bd"    # secondary text
RULE = "#3b2d63"    # ticks, empty tracks
HOT = "#f7d13d"     # numerals

# matplotlib's inferno colormap, sampled at 10 even steps (perceptually uniform, reads as heat)
INFERNO = ["#000004", "#1b0c41", "#4a0c6b", "#781c6d", "#a52c60",
           "#cf4446", "#ed6925", "#fb9b06", "#f7d13d", "#fcffa4"]

FONT = "Bahnschrift, 'Avenir Next Condensed', 'Roboto Condensed', 'Arial Narrow', sans-serif"


def heat(t: float) -> str:
    """Colour at position t (0 = cold, 1 = white-hot) on the inferno ramp."""
    t = min(max(t, 0.0), 1.0) * (len(INFERNO) - 1)
    i = min(int(t), len(INFERNO) - 2)
    f = t - i
    a, b = INFERNO[i], INFERNO[i + 1]
    rgb = [round(int(a[k:k + 2], 16) * (1 - f) + int(b[k:k + 2], 16) * f) for k in (1, 3, 5)]
    return "#" + "".join(f"{c:02x}" for c in rgb)


def open_svg(w: int, h: int, label: str, extra_css: str = "", defs: str = "") -> list[str]:
    """SVG header with the shared stylesheet. Motion is CSS so reduced-motion settings switch it off;
    every element's resting style is its final state, so a viewer without animation sees the full card."""
    css = (f"text{{font-family:{FONT};fill:{INK}}}"
           f".haze{{fill:{HAZE}}}.hot{{fill:{HOT}}}.num{{font-weight:300}}"
           "@keyframes appear{from{opacity:0}to{opacity:1}}"
           + extra_css +
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}">',
            f"<title>{escape(label)}</title>",
            f"<style>{css}</style>",
            f"<defs>{defs}</defs>" if defs else "",
            f'<rect width="{w}" height="{h}" rx="10" fill="{NIGHT}"/>']


def header(title: str, handle: str, right: str, w: int, pad: int = 32) -> str:
    return (f'<text x="{pad}" y="42" font-size="19" font-weight="600">{escape(title)}'
            f'<tspan dx="10" font-size="14" font-weight="400" class="haze">{escape(handle)}</tspan></text>'
            f'<text x="{w - pad}" y="42" font-size="13" class="haze" text-anchor="end">{escape(right)}</text>')


def figure(n: int | str, words: str, gap: int = 0) -> str:
    """A light numeral followed by its words, for use inside a <text> line; gap spaces it from what precedes."""
    n = f"{n:,}" if isinstance(n, int) else n
    return (f'<tspan dx="{gap}" class="hot num" font-size="1.9em">{escape(n)}</tspan>'
            f'<tspan dx="6">{escape(words)}</tspan>')

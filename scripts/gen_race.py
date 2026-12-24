"""Generate assets/race-<solver>.svg: four animated cards that race BFS, DFS,
Dijkstra and A* on the same maze. All four share one loop length so they
start together and restart together.

    python scripts/gen_race.py
"""
from __future__ import annotations

from pathlib import Path

from mazelib import SOLVERS, Maze

SEED, N, BRAID = 1, 13, 0.12
CELL, PAD_X, TOP = 16, 21, 58
STEP = 0.055          # seconds per explored cell
PATH_TIME = 1.2       # seconds to draw the found route
HOLD = 3.0            # seconds to show the result before looping

# Same colours MazeQuest uses for each solver (blue, orange, magenta, white).
CARDS = {
    "bfs":      ("BFS",      "queue · shortest path",    "#60A5FA"),
    "dfs":      ("DFS",      "stack · first path found", "#FB923C"),
    "dijkstra": ("Dijkstra", "min-heap · shortest path", "#E879F9"),
    "astar":    ("A*",       "heuristic · shortest path", "#F8FAFC"),
}
FONT = "Segoe UI, Ubuntu, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, monospace"


def kt(*times: float) -> str:
    return ";".join(f"{t:.4f}" for t in times)


def card(maze: Maze, key: str, explored, path, total: float) -> str:
    name, tagline, colour = CARDS[key]
    side = N * CELL
    width, height = side + 2 * PAD_X, TOP + side + 54
    done_at = len(explored) * STEP
    a_end = (done_at + PATH_TIME) / total
    hold_end = 0.985
    anim = f'dur="{total:.2f}s" repeatCount="indefinite"'

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-label="{name} solving a maze: '
           f'explored {len(explored)} cells, path length {len(path) - 1}">',
           f'<title>{name}: explored {len(explored)} cells, path {len(path) - 1} steps</title>',
           f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" '
           f'fill="#0d1117" stroke="#30363d" stroke-width="2"/>',
           f'<text x="{PAD_X}" y="30" font-family="{FONT}" font-size="20" font-weight="700" '
           f'fill="{colour}">{name}</text>',
           f'<text x="{PAD_X}" y="47" font-family="{FONT}" font-size="12" fill="#8b949e">{tagline}</text>']

    # explored cells fade in one by one
    for i, (x, y) in enumerate(explored):
        t0 = i * STEP / total
        t1 = min(t0 + 0.012, hold_end - 0.001)
        out.append(f'<rect x="{PAD_X + x * CELL + 1}" y="{TOP + y * CELL + 1}" width="{CELL - 2}" '
                   f'height="{CELL - 2}" rx="3" fill="{colour}" opacity="0">'
                   f'<animate attributeName="opacity" values="0;0;.38;.38;0" '
                   f'keyTimes="{kt(0, t0, t1, hold_end, 1)}" {anim}/></rect>')

    # walls on top of the colour
    out.append(f'<path d="{maze.wall_path(CELL, PAD_X, TOP)}" stroke="#8b949e" stroke-width="2" '
               f'stroke-linecap="square" fill="none"/>')

    # start + goal
    half = CELL / 2
    out.append(f'<circle cx="{PAD_X + half}" cy="{TOP + half}" r="4" fill="#8b949e"/>')
    gx, gy = PAD_X + (N - 1) * CELL + half, TOP + (N - 1) * CELL + half
    out.append(f'<circle cx="{gx}" cy="{gy}" r="5" fill="#3FB950">'
               f'<animate attributeName="r" values="4;6;4" dur="1.4s" repeatCount="indefinite"/></circle>')

    # route drawn after exploring finishes
    pts = " ".join(f"{PAD_X + x * CELL + half} {TOP + y * CELL + half}" for x, y in path)
    length = (len(path) - 1) * CELL
    out.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="3" '
               f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{length}" '
               f'stroke-dashoffset="{length}"><animate attributeName="stroke-dashoffset" '
               f'values="{length};{length};0;0;{length}" '
               f'keyTimes="{kt(0, done_at / total, a_end, hold_end, 1)}" {anim}/></polyline>')

    # progress bar: grows with cells explored (full width = every cell in the maze)
    bar_y = TOP + side + 14
    full = len(explored) / (N * N) * side
    out.append(f'<rect x="{PAD_X}" y="{bar_y}" width="{side}" height="6" rx="3" fill="#21262d"/>')
    out.append(f'<rect x="{PAD_X}" y="{bar_y}" width="0" height="6" rx="3" fill="{colour}">'
               f'<animate attributeName="width" values="0;{full:.1f};{full:.1f};0" '
               f'keyTimes="{kt(0, done_at / total, hold_end, 1)}" {anim}/></rect>')

    # result line appears when the route is drawn
    out.append(f'<text x="{PAD_X}" y="{bar_y + 26}" font-family="{MONO}" font-size="12.5" '
               f'fill="#c9d1d9" opacity="0">explored {len(explored):>3} · path {len(path) - 1:>3}'
               f'<animate attributeName="opacity" values="0;0;1;1;0" '
               f'keyTimes="{kt(0, a_end - 0.01, a_end, hold_end, 1)}" {anim}/></text>')
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    maze = Maze(N, N, SEED, BRAID)
    start, goal = (0, 0), (N - 1, N - 1)
    results = {k: SOLVERS[k](maze, start, goal) for k in CARDS}
    longest = max(len(e) for e, _ in results.values())
    total = longest * STEP + PATH_TIME + HOLD

    out_dir = Path(__file__).resolve().parent.parent / "assets"
    out_dir.mkdir(exist_ok=True)
    for key, (explored, path) in results.items():
        (out_dir / f"race-{key}.svg").write_text(card(maze, key, explored, path, total), encoding="utf-8")
        print(f"{key:9s} explored {len(explored):3d}  path {len(path) - 1:3d}")


if __name__ == "__main__":
    main()

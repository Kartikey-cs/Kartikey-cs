"""Community maze played through GitHub issues.

A visitor opens an issue titled `maze|up` (or down/left/right). The
maze-game workflow runs:

    python scripts/maze_game.py move      # reads ISSUE_TITLE and ISSUE_USER from env

which moves the player, redraws the board as game/board-<version>.svg, points
the README at it, refreshes the section between the MAZE markers and writes the
bot's reply to game/reply.md. A new file name per move means GitHub's 5-minute
image cache can never show a stale board.

Other commands:
    python scripts/maze_game.py init      # start fresh (wipes progress)
    python scripts/maze_game.py render    # redraw board + README from state
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from mazelib import DIRS, Maze

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "game" / "state.json"
GAME = ROOT / "game"
REPLY = ROOT / "game" / "reply.md"
README = ROOT / "README.md"
REPO = "Kartikey-cs/Kartikey-cs"

SIZE, BRAID = 10, 0.08
CELL, PAD, TOP = 34, 20, 62
START_MARK, END_MARK = "<!-- MAZE:START -->", "<!-- MAZE:END -->"
TITLE_RE = re.compile(r"^maze\|(up|down|left|right)$")
USER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")  # GitHub login rules
FONT = "Segoe UI, Ubuntu, Helvetica, Arial, sans-serif"
BOARD_SRC = re.compile(r'src="game/board(?:-\d+)?\.svg"')


def plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


def new_round(state: dict) -> None:
    state["pos"] = state["prev"] = [0, 0]
    state["trail"] = [[0, 0]]
    state["moves"] = 0


def load() -> dict:
    return json.loads(STATE.read_text(encoding="utf-8"))


def save(state: dict) -> None:
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def maze_for(state: dict) -> Maze:
    return Maze(SIZE, SIZE, state["seed"], BRAID)


# ----------------------------------------------------------------- moves
def move(state: dict, direction: str, user: str) -> str:
    """Apply one move; return the markdown reply for the issue."""
    state["version"] = state.get("version", 0) + 1
    maze = maze_for(state)
    x, y = state["pos"]
    dx, dy = DIRS[direction]
    target = (x + dx, y + dy)
    state["prev"] = [x, y]
    goal = (SIZE - 1, SIZE - 1)

    if target not in maze.passages[(x, y)]:
        result, reply = "wall", (f"@{user}, there's a wall {direction} of the player — nothing moved. "
                                   f"Look at the board and try another direction!")
    else:
        state["pos"] = list(target)
        state["moves"] += 1
        state["trail"].append(list(target))
        state["contributors"][user] = state["contributors"].get(user, 0) + 1
        if target == goal:
            state["solved"] += 1
            result = "escaped"
            reply = (f"@{user} moved {direction} and **escaped maze #{state['solved']}** "
                     f"after {state['moves']} community moves! A brand-new maze is ready.")
            state["seed"] += 1
            new_round(state)
        else:
            result = "moved"
            reply = f"@{user} moved the player {direction}. Thanks for playing!"

    state["recent"] = ([{"user": user, "dir": direction, "result": result}] + state["recent"])[:5]
    return reply + f"\n\n[Back to the maze →](https://github.com/{REPO.split('/')[0]}#play-the-community-maze)"


# ----------------------------------------------------------------- render
def board_svg(state: dict) -> str:
    maze = maze_for(state)
    side = SIZE * CELL
    w, h = side + 2 * PAD, TOP + side + PAD
    half = CELL / 2
    centre = lambda c: (PAD + c[0] * CELL + half, TOP + c[1] * CELL + half)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'role="img" aria-label="Community maze board">',
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="2"/>',
           f'<text x="{PAD}" y="32" font-family="{FONT}" font-size="19" font-weight="700" fill="#4FD1C5">'
           f'Community maze #{state["solved"] + 1}</text>',
           f'<text x="{PAD}" y="50" font-family="{FONT}" font-size="12.5" fill="#8b949e">'
           f'{plural(state["moves"], "move")} so far · {plural(state["solved"], "maze")} escaped · '
           f'get the dot to the green exit</text>']

    for c in state["trail"][:-1]:
        x, y = c
        out.append(f'<rect x="{PAD + x * CELL + 3}" y="{TOP + y * CELL + 3}" width="{CELL - 6}" '
                   f'height="{CELL - 6}" rx="5" fill="#4FD1C5" opacity=".14"/>')

    out.append(f'<path d="{maze.wall_path(CELL, PAD, TOP)}" stroke="#8b949e" stroke-width="2.5" '
               f'stroke-linecap="square" fill="none"/>')

    gx, gy = centre((SIZE - 1, SIZE - 1))
    out.append(f'<circle cx="{gx}" cy="{gy}" r="9" fill="#3FB950" opacity=".25">'
               f'<animate attributeName="r" values="7;13;7" dur="1.6s" repeatCount="indefinite"/></circle>'
               f'<circle cx="{gx}" cy="{gy}" r="7" fill="#3FB950"/>')

    # player slides in from its previous square every time the image loads
    px, py = centre(state["pos"])
    qx, qy = centre(state["prev"])
    out.append(f'<g><animateTransform attributeName="transform" type="translate" '
               f'values="{qx - px} {qy - py};{qx - px} {qy - py};0 0" keyTimes="0;0.33;1" dur="0.9s" fill="freeze"/>'
               f'<circle cx="{px}" cy="{py}" r="11" fill="none" stroke="#4FD1C5" stroke-width="2">'
               f'<animate attributeName="r" values="10;15;10" dur="1.2s" repeatCount="indefinite"/>'
               f'<animate attributeName="opacity" values="1;0;1" dur="1.2s" repeatCount="indefinite"/></circle>'
               f'<circle cx="{px}" cy="{py}" r="9" fill="#4FD1C5"/></g>')
    out.append("</svg>")
    return "\n".join(out)


def readme_block(state: dict) -> str:
    """One centred line: last move and top movers (kept short so the README stays compact)."""
    if state["recent"]:
        r = state["recent"][0]
        last = f'last: <a href="https://github.com/{r["user"]}">@{r["user"]}</a> {r["dir"]} ({r["result"]})'
    else:
        last = "nobody has moved yet, be the first!"
    top = sorted(state["contributors"].items(), key=lambda kv: (-kv[1], kv[0].lower()))[:3]
    movers = ", ".join(f'<a href="https://github.com/{u}">@{u}</a> {n}' for u, n in top)
    parts = [last] + ([f"top movers: {movers}"] if movers else [])
    return f'{START_MARK}\n<p align="center"><sub>{" &nbsp;·&nbsp; ".join(parts)}</sub></p>\n{END_MARK}'


def render(state: dict) -> None:
    name = f"board-{state.get('version', 0)}.svg"
    for old in GAME.glob("board*.svg"):
        if old.name != name:
            old.unlink()
    (GAME / name).write_text(board_svg(state), encoding="utf-8")
    text = README.read_text(encoding="utf-8")
    text, found = BOARD_SRC.subn(f'src="game/{name}"', text)
    if not found:
        sys.exit("README has no <img src=\"game/board....svg\"> to update")
    pattern = re.compile(re.escape(START_MARK) + r".*?" + re.escape(END_MARK), re.S)
    if not pattern.search(text):
        sys.exit("README is missing the MAZE:START / MAZE:END markers")
    README.write_text(pattern.sub(lambda _: readme_block(state), text), encoding="utf-8")


# ----------------------------------------------------------------- main
def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "init":
        state = {"seed": 2026, "solved": 0, "version": 0, "recent": [], "contributors": {}}
        new_round(state)
        save(state)
        render(state)
    elif cmd == "render":
        render(load())
    elif cmd == "move":
        # Both values come from whoever opened the issue: validate, never trust.
        title = os.environ.get("ISSUE_TITLE", "").strip().lower()
        user = os.environ.get("ISSUE_USER", "").strip()
        m = TITLE_RE.match(title)
        if not m or not USER_RE.match(user):
            REPLY.write_text("I couldn't read that move. Use one of the arrow links in the README "
                             "without changing the issue title.", encoding="utf-8")
            return
        state = load()
        REPLY.write_text(move(state, m.group(1), user), encoding="utf-8")
        save(state)
        render(state)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

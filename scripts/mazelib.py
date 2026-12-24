"""Small maze toolkit shared by the README generators.

A maze is a grid of w x h cells. `passages` maps each cell (x, y) to the set
of neighbouring cells you can walk to (i.e. no wall in between).
"""
from __future__ import annotations

import heapq
import random
from collections import deque

Cell = tuple[int, int]
DIRS = {"up": (0, -1), "right": (1, 0), "down": (0, 1), "left": (-1, 0)}
ORDER = [(0, -1), (1, 0), (0, 1), (-1, 0)]  # N, E, S, W — fixed so runs are repeatable


class Maze:
    def __init__(self, w: int, h: int, seed: int, braid: float = 0.0):
        self.w, self.h = w, h
        self.passages: dict[Cell, set[Cell]] = {(x, y): set() for x in range(w) for y in range(h)}
        rng = random.Random(seed)
        self._carve(rng)
        if braid:
            self._braid(rng, braid)

    def inside(self, c: Cell) -> bool:
        return 0 <= c[0] < self.w and 0 <= c[1] < self.h

    def _link(self, a: Cell, b: Cell) -> None:
        self.passages[a].add(b)
        self.passages[b].add(a)

    def _carve(self, rng: random.Random) -> None:
        """Iterative DFS backtracker: produces a 'perfect' maze (exactly one path)."""
        start = (0, 0)
        seen, stack = {start}, [start]
        while stack:
            x, y = stack[-1]
            options = [(x + dx, y + dy) for dx, dy in ORDER
                       if self.inside((x + dx, y + dy)) and (x + dx, y + dy) not in seen]
            if not options:
                stack.pop()
                continue
            nxt = rng.choice(options)
            self._link((x, y), nxt)
            seen.add(nxt)
            stack.append(nxt)

    def _braid(self, rng: random.Random, fraction: float) -> None:
        """Knock down a fraction of remaining inner walls so there are loops
        (several routes), which is what makes the solvers behave differently."""
        walls = [((x, y), (x + dx, y + dy)) for x in range(self.w) for y in range(self.h)
                 for dx, dy in ((1, 0), (0, 1))
                 if self.inside((x + dx, y + dy)) and (x + dx, y + dy) not in self.passages[(x, y)]]
        for a, b in rng.sample(walls, int(len(walls) * fraction)):
            self._link(a, b)

    def neighbours(self, c: Cell) -> list[Cell]:
        x, y = c
        return [(x + dx, y + dy) for dx, dy in ORDER if (x + dx, y + dy) in self.passages[c]]

    def wall_path(self, size: float, ox: float = 0, oy: float = 0) -> str:
        """SVG path data for every wall segment."""
        segs = []
        for (x, y), links in self.passages.items():
            px, py = ox + x * size, oy + y * size
            if (x, y - 1) not in links:
                segs.append(f"M{px:g} {py:g}h{size:g}")
            if (x - 1, y) not in links:
                segs.append(f"M{px:g} {py:g}v{size:g}")
        segs.append(f"M{ox + self.w * size:g} {oy:g}v{self.h * size:g}")
        segs.append(f"M{ox:g} {oy + self.h * size:g}h{self.w * size:g}")
        return "".join(segs)


# ---------------------------------------------------------------- solvers
# Each returns (explored, path): `explored` is the order cells were expanded,
# `path` is the route found from start to goal.

def _trace(parent: dict[Cell, Cell | None], goal: Cell) -> list[Cell]:
    path, c = [], goal
    while c is not None:
        path.append(c)
        c = parent[c]
    return path[::-1]


def bfs(m: Maze, start: Cell, goal: Cell):
    parent, explored, q = {start: None}, [], deque([start])
    while q:
        c = q.popleft()
        explored.append(c)
        if c == goal:
            break
        for n in m.neighbours(c):
            if n not in parent:
                parent[n] = c
                q.append(n)
    return explored, _trace(parent, goal)


def dfs(m: Maze, start: Cell, goal: Cell):
    parent, explored, stack, done = {start: None}, [], [start], set()
    while stack:
        c = stack.pop()
        if c in done:
            continue
        done.add(c)
        explored.append(c)
        if c == goal:
            break
        for n in reversed(m.neighbours(c)):  # reversed so N is tried first
            if n not in done:
                parent[n] = c
                stack.append(n)
    return explored, _trace(parent, goal)


def _best_first(m: Maze, start: Cell, goal: Cell, heuristic):
    dist, parent, explored, done = {start: 0}, {start: None}, [], set()
    heap = [(heuristic(start), 0, start)]
    counter = 0
    while heap:
        _, _, c = heapq.heappop(heap)
        if c in done:
            continue
        done.add(c)
        explored.append(c)
        if c == goal:
            break
        for n in m.neighbours(c):
            nd = dist[c] + 1  # every step costs 1
            if nd < dist.get(n, 1 << 30):
                dist[n], parent[n] = nd, c
                counter += 1
                heapq.heappush(heap, (nd + heuristic(n), counter, n))
    return explored, _trace(parent, goal)


def dijkstra(m: Maze, start: Cell, goal: Cell):
    return _best_first(m, start, goal, lambda c: 0)


def astar(m: Maze, start: Cell, goal: Cell):
    return _best_first(m, start, goal, lambda c: abs(c[0] - goal[0]) + abs(c[1] - goal[1]))


SOLVERS = {"bfs": bfs, "dfs": dfs, "dijkstra": dijkstra, "astar": astar}

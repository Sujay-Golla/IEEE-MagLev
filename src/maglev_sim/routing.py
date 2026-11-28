"""Tile-to-tile routing with a cellular automaton (Kruhn, Falkenberg & Overmeyer 2010).

Each tile only knows its four neighbours (von Neumann). Per destination it keeps one
number, its distance to that destination, and repeatedly sets

    d(tile) = min over neighbours of d(neighbour) + 1 + penalty(tile),   d(destination) = 0

which converges after (grid diameter) rounds of neighbour messages, with no map and no
central controller. The mover is passed to the neighbour with the smallest distance.
A moving mover adds a penalty on the tiles it is about to use, so an oncoming mover
picks another route (Kruhn's collision avoidance).

    from maglev_sim.routing import route
    tiles = route(3, 3, start=0, dest=8)          # [0, 1, 2, 5, 8]
"""

from __future__ import annotations

import numpy as np


def neighbours4(tile: int, rows: int, cols: int, present=None) -> list[int]:
    r, c = divmod(tile, cols)
    out = [(r + dr) * cols + (c + dc) for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
           if 0 <= r + dr < rows and 0 <= c + dc < cols]
    return [t for t in out if present is None or t in present]


def distance_field(rows: int, cols: int, dest: int, penalty: dict | None = None,
                   present: set | None = None) -> tuple[np.ndarray, int]:
    """Run the automaton to convergence. Returns (distance per tile, rounds needed).
    ``present``: the tiles that exist (default all) - missing tiles model gaps or a
    table that is not rectangular. Unreachable tiles stay at inf."""
    n = rows * cols
    penalty = penalty or {}
    present = set(range(n)) if present is None else set(present)
    d = np.full(n, np.inf)
    d[dest] = 0.0
    for rounds in range(1, 4 * n + 2):
        new = d.copy()  # synchronous update: every tile uses last round's neighbour values
        for t in present - {dest}:
            nb = [d[k] for k in neighbours4(t, rows, cols, present)]
            new[t] = min(nb, default=np.inf) + 1 + penalty.get(t, 0.0)
        if np.array_equal(new, d):
            return d, rounds - 1
        d = new
    return d, rounds


def next_tile(d: np.ndarray, tile: int, rows: int, cols: int, present=None) -> int:
    """Neighbour to hand the mover to (lowest distance; ties go to the lowest index)."""
    nb = neighbours4(tile, rows, cols, present)
    return min(nb, key=lambda k: (d[k], k)) if nb else tile


def route(rows: int, cols: int, start: int, dest: int, penalty: dict | None = None, present=None) -> list[int]:
    d, _ = distance_field(rows, cols, dest, penalty, present)
    if not np.isfinite(d[start]):
        raise ValueError(f"tile {dest} cannot be reached from tile {start}")
    path = [start]
    while path[-1] != dest:
        path.append(next_tile(d, path[-1], rows, cols, present))
        if len(path) > rows * cols:  # cannot happen with a converged field; guard anyway
            raise RuntimeError("routing loop")
    return path


def route_trajectory(system, tiles: list[int], hop_time: float = 0.6, t0: float = 0.2):
    """Waypoints through the centres of ``tiles`` at the operating gap, one hop per ``hop_time``."""
    from .control import Trajectory

    pts = [np.r_[system.grid.tile_center(t), system.gap] for t in tiles]
    return Trajectory([(0.0, pts[0])] + [(t0 + k * hop_time, p) for k, p in enumerate(pts)])

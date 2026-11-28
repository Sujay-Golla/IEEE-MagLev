"""Tile layouts: where the coils sit inside one tile.

A layout builder returns ``TileLayout(coil_xy, size)`` with coil centres
measured from the tile's lower-left corner. Tiles are then repeated
``grid.rows x grid.cols`` times, edge to edge. Keep the coil spacing across a
tile edge the same as inside a tile (Jansen 2008) so the mover sees no seam.

A layout may also give each coil a rotation about z (``coil_yaw``, radians),
e.g. the herringbone pattern of Jansen 2008 where coils point two ways.

Built-in layouts (``tile.layout`` in YAML): square, offset, custom, herringbone
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .materials import mm
from .registry import LAYOUTS, lookup, register_layout


@dataclass
class TileLayout:
    coil_xy: np.ndarray  # (n, 2) coil centres from the tile's lower-left corner [m]
    size: tuple[float, float]  # (width, height) of one tile [m]
    name: str = ""
    coil_yaw: np.ndarray | None = None  # (n,) rotation of each coil about z [rad]; None = all 0


@register_layout("square")
def square(p: dict) -> TileLayout:
    """n x n coils (or nx x ny) on a square pitch, half a pitch in from the tile edges."""
    nx = int(p.get("nx", p.get("n", 4)))
    ny = int(p.get("ny", p.get("n", 4)))
    pitch = mm(p.get("pitch_mm", 35))
    xs = (np.arange(nx) + 0.5) * pitch
    ys = (np.arange(ny) + 0.5) * pitch
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    return TileLayout(np.column_stack([X.ravel(), Y.ravel()]), (nx * pitch, ny * pitch), "square")


@register_layout("offset")
def offset(p: dict) -> TileLayout:
    """Rows shifted by half a pitch on alternate rows (hexagonal-like packing).

    Use an even number of rows so the pattern continues across tile edges.
    """
    nx = int(p.get("nx", p.get("n", 4)))
    ny = int(p.get("ny", p.get("n", 4)))
    pitch = mm(p.get("pitch_mm", 35))
    row = mm(p.get("row_pitch_mm", p.get("pitch_mm", 35) * np.sqrt(3) / 2))
    pts = []
    for j in range(ny):
        shift = 0.25 * pitch if j % 2 == 0 else 0.75 * pitch
        for i in range(nx):
            pts.append([shift + i * pitch, (j + 0.5) * row])
    return TileLayout(np.array(pts), (nx * pitch, ny * row), "offset")


@register_layout("custom")
def custom(p: dict) -> TileLayout:
    """Any coil positions you like: ``positions_mm: [[x, y], ...]`` and ``size_mm: [w, h]``.
    Optional ``yaw_deg: [a0, a1, ...]`` rotates each coil about its axis."""
    pts = np.array(p["positions_mm"], float) * 1e-3
    w, h = p["size_mm"]
    yaw = np.radians(np.array(p["yaw_deg"], float)) if "yaw_deg" in p else None
    return TileLayout(pts, (mm(w), mm(h)), "custom", yaw)


@register_layout("herringbone")
def herringbone(p: dict) -> TileLayout:
    """Jansen 2008 herringbone: long coils (length = 3 x width) in two directions, at
    +/-45 degrees to the table axes. Use with the ``racetrack`` coil (long axis along
    the coil's local y) and a mover whose magnet rows run along x and y.

    The pattern repeats every ``3*sqrt(2)*cw`` in x and ``sqrt(2)*cw`` in y (two coils
    per repeat), so a tile is ``cells_x x cells_y`` repeats and tiles join seamlessly.
    ``coil_width_mm`` (cw) is the spacing of parallel neighbouring coils = coil width.
    """
    cw = mm(p.get("coil_width_mm", 23.57))
    nx, ny = int(p.get("cells_x", 2)), int(p.get("cells_y", 6))
    px, py = 3 * np.sqrt(2) * cw, np.sqrt(2) * cw
    # One repeat, in a frame turned 45 deg: coil 'A' long along v at (0.5, 1.5) cw,
    # coil 'B' long along u at (2.5, 0.5) cw; lattice steps (1, 1) cw and (4, -2) cw.
    c, s_ = np.cos(np.pi / 4), np.sin(np.pi / 4)
    rot = np.array([[c, -s_], [s_, c]])
    base = [(np.array([0.5, 1.5]) * cw, np.pi / 4), (np.array([2.5, 0.5]) * cw, 3 * np.pi / 4)]
    W, H = nx * px, ny * py
    pts, yaws = [], []
    rng = int(np.ceil((W + H) / cw)) + 6
    for a in range(-rng, rng + 1):
        for b in range(-rng, rng + 1):
            for uv, yaw in base:
                q = rot @ (uv + a * np.array([cw, cw]) + b * np.array([4 * cw, -2 * cw]))
                if -1e-9 <= q[0] < W - 1e-9 and -1e-9 <= q[1] < H - 1e-9:
                    pts.append(q)
                    yaws.append(yaw)
    order = np.lexsort((np.array(pts)[:, 0], np.array(pts)[:, 1]))
    return TileLayout(np.array(pts)[order], (W, H), "herringbone", np.array(yaws)[order])


def build_layout(tile_cfg: dict) -> TileLayout:
    builder = lookup(LAYOUTS, "layout", tile_cfg["layout"])
    return builder(dict(tile_cfg.get("params", {})))


@dataclass
class Grid:
    """All coils of the whole table."""

    layout: TileLayout
    rows: int
    cols: int
    coil_xy: np.ndarray  # (C, 2) table coordinates [m]
    coil_tile: np.ndarray  # (C,) tile index = row * cols + col
    tile_size: tuple[float, float]
    coil_yaw: np.ndarray | None = None  # (C,) per-coil rotation about z [rad]

    @property
    def n_coils(self) -> int:
        return len(self.coil_xy)

    @property
    def n_tiles(self) -> int:
        return self.rows * self.cols

    @property
    def extent(self) -> tuple[float, float]:
        return self.cols * self.tile_size[0], self.rows * self.tile_size[1]

    def tile_rc(self, tile: int) -> tuple[int, int]:
        return divmod(int(tile), self.cols)

    def tile_center(self, tile: int) -> np.ndarray:
        r, c = self.tile_rc(tile)
        return np.array([(c + 0.5) * self.tile_size[0], (r + 0.5) * self.tile_size[1]])

    def tile_at(self, xy) -> int:
        """Tile index under a point (clamped to the table)."""
        c = int(np.clip(np.floor(xy[0] / self.tile_size[0]), 0, self.cols - 1))
        r = int(np.clip(np.floor(xy[1] / self.tile_size[1]), 0, self.rows - 1))
        return r * self.cols + c

    def neighbours(self, tile: int) -> list[int]:
        r, c = self.tile_rc(tile)
        out = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if (dr or dc) and 0 <= r + dr < self.rows and 0 <= c + dc < self.cols:
                    out.append((r + dr) * self.cols + (c + dc))
        return out


def build_grid(layout: TileLayout, rows: int, cols: int) -> Grid:
    w, h = layout.size
    xy, tile = [], []
    for r in range(rows):
        for c in range(cols):
            xy.append(layout.coil_xy + [c * w, r * h])
            tile.append(np.full(len(layout.coil_xy), r * cols + c))
    yaw = None if layout.coil_yaw is None else np.tile(np.asarray(layout.coil_yaw, float), rows * cols)
    return Grid(layout, rows, cols, np.vstack(xy), np.concatenate(tile), (w, h), yaw)

"""Checks for rotated coils, racetrack coils, the herringbone layout, the pole-pitch
Halbach mover and footprint-based coil switching (added for Jansen 2008)."""

import magpylib as magpy
import numpy as np
from matplotlib.path import Path

from maglev_sim import build_system, make_config
from maglev_sim.handoff import system_weights
from maglev_sim.magnets import build_mover

MOVER = {"type": "cube_grid", "params": {"nx": 2, "ny": 2, "size_mm": 8, "pitch_mm": 16}}


def _one(coil, yaw_deg=0.0, pos=(20, 20)):
    return build_system(make_config({
        "mover": MOVER,
        "coil": coil,
        "tile": {"layout": "custom", "params": {"positions_mm": [list(pos)], "size_mm": [40, 40], "yaw_deg": [yaw_deg]}},
        "operating": {"gap_mm": 3},
        "analysis": {"cutoff_mm": 80},
    }))


def test_rotating_a_coil_equals_swapping_its_sides():
    rect = {"type": "rect", "params": {"outer_x_mm": 30, "outer_y_mm": 18, "winding_width_mm": 5, "height_mm": 6, "turns": 50},
            "mesh": {"radial": 1, "axial": 1, "segments": 64}}
    swapped = {**rect, "params": {**rect["params"], "outer_x_mm": 18, "outer_y_mm": 30}}
    a, b = _one(rect, 90.0), _one(swapped, 0.0)
    pose = a.pose(17e-3, 24e-3)
    np.testing.assert_allclose(a.wrench_matrix(pose), b.wrench_matrix(pose), rtol=1e-6, atol=1e-9)


def test_racetrack_with_equal_sides_is_a_round_coil():
    common = {"height_mm": 6, "turns": 80}
    rt = {"type": "racetrack", "params": {"outer_width_mm": 24, "outer_length_mm": 24, "winding_width_mm": 6, **common},
          "mesh": {"radial": 3, "axial": 2, "segments": 96}}
    rd = {"type": "round", "params": {"inner_diameter_mm": 12, "outer_diameter_mm": 24, **common},
          "mesh": {"radial": 3, "axial": 2, "segments": 96}}
    a, b = _one(rt), _one(rd)
    pose = a.pose(14e-3, 23e-3)
    Ka, Kb = a.wrench_matrix(pose), b.wrench_matrix(pose)
    assert np.linalg.norm(Ka - Kb) / np.linalg.norm(Kb) < 0.01
    assert abs(a.coil.resistance / b.coil.resistance - 1) < 1e-6


def test_herringbone_tiles_the_plane_without_overlap():
    s = build_system(make_config({
        "coil": {"type": "racetrack", "params": {"outer_width_mm": 20, "outer_length_mm": 60, "winding_width_mm": 6,
                                                 "height_mm": 5, "turns": 50}},
        "tile": {"layout": "herringbone", "params": {"coil_width_mm": 20, "cells_x": 2, "cells_y": 4}},
        "grid": {"rows": 2, "cols": 2},
    }))
    assert s.n_coils == 4 * 2 * 2 * 4
    assert np.isclose(np.mean(np.cos(2 * s.grid.coil_yaw)), 0, atol=1e-9)  # half at +45, half at 135 deg
    ex, ey = s.grid.extent
    xs = np.linspace(0.25 * ex, 0.75 * ex, 151)
    X, Y = np.meshgrid(xs, np.linspace(0.25 * ey, 0.75 * ey, 151))
    P = np.column_stack([X.ravel(), Y.ravel()])
    w, l = 20e-3, 60e-3
    box = np.array([[-w, -l], [w, -l], [w, l], [-w, l]]) / 2
    shrunk, grown = np.zeros(len(P)), np.zeros(len(P))
    for (x, y), yaw in zip(s.grid.coil_xy, s.grid.coil_yaw):
        R = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
        path = Path(box @ R.T + [x, y])
        shrunk += path.contains_points(P, radius=-1e-5)  # Path's radius sign depends on winding;
        grown += path.contains_points(P, radius=1e-5)  # use the min / max of the two
    assert np.minimum(shrunk, grown).max() == 1  # no overlaps
    assert np.maximum(shrunk, grown).min() >= 1  # no gaps


def test_pitch_halbach_matches_equal_cube_halbach():
    a = build_mover({"type": "halbach_2d", "params": {"n": 5, "size_mm": 8, "grade": 1.2}})
    b = build_mover({"type": "halbach_2d_pitch",
                     "params": {"poles": 3, "pole_pitch_mm": 16, "magnet_ratio": 0.5, "height_mm": 8, "br_T": 1.2}})
    assert len(a.magnets) == len(b.magnets)
    pts = np.array([[x, y, -3e-3] for x in np.linspace(-0.02, 0.02, 5) for y in np.linspace(-0.02, 0.02, 5)])
    Ba = magpy.getB(a.sources(np.zeros(6)), pts, sumup=True)
    Bb = magpy.getB(b.sources(np.zeros(6)), pts, sumup=True)
    np.testing.assert_allclose(np.abs(Ba), np.abs(Bb), atol=1e-6)


def test_footprint_weights_switch_off_coils_beyond_the_array():
    s = build_system(make_config({
        "mover": {"type": "cube_grid", "params": {"nx": 6, "ny": 6, "size_mm": 10, "pitch_mm": 10}},
        "coil": {"type": "rect", "params": {"outer_x_mm": 10, "outer_y_mm": 10, "winding_width_mm": 3, "height_mm": 4, "turns": 20}},
        "tile": {"layout": "square", "params": {"n": 12, "pitch_mm": 10}},
        "handoff": {"mode": "footprint", "footprint_margin_mm": 0, "footprint_fade_mm": 5},
    }))
    w = system_weights(s, (0.06, 0.06))  # 60 x 60 mm array centred on a coil corner
    assert (w > 0.999).sum() == 36  # the 6 x 6 coils exactly underneath
    assert (w > 1e-9).sum() == 36  # neighbours stick out by a full coil -> off

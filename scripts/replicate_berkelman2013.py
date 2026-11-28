"""Replicate Berkelman & Dzadovsky 2013 with maglev-sim.

    python scripts/replicate_berkelman2013.py

1. Single magnet + single coil at 2 A over their measured range (magnet centre 10-30 mm
   above the coil top, 0-75 mm radial offset): peak Fz, Fx, Ty vs. their Fig. 5.
2. Coil resistance vs. their ~9 ohm.
3. The full 250 g platform over the 16-coil array with the 3 A limit: where can it hover
   (x, y, height) and how far can it roll / pitch - vs. their 80 x 80 x 25 mm,
   +/-40 deg roll, +/-15 deg pitch.

Outputs: results/berkelman2013_<time>/ summary.md, single_coil_map.png, range.png, CSVs.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from maglev_sim import build_system
from maglev_sim.allocation import allocate
from maglev_sim.config import load_config, save_config, with_changes
from maglev_sim.handoff import system_weights

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "configs/papers/berkelman2013.yaml"
# Read off Fig. 5 (measured and Radia-calculated, 2 A): peak magnitudes
PAPER_PEAKS = {"Fz_N": 1.5, "Fx_N": 2.3, "Ty_Ncm": 10.0}


def single_coil_map(cfg):
    one = with_changes(cfg, {
        "mover.type": "disk", "mover.params": {"diameter_mm": 37.5, "height_mm": 12.5, "grade": 1.2},
        "mover.extra_mass_g": 0, "tile.layout": "custom",
        "tile.params": {"positions_mm": [[0, 0]], "size_mm": [35, 35]},
    })
    s = build_system(one)
    half = 12.5e-3 / 2
    xs, zc = np.arange(0, 76, 1.0) * 1e-3, np.arange(10, 31, 1.0) * 1e-3
    poses = np.array([[x, 0, z - half, 0, 0, 0] for z in zc for x in xs])
    K = s.wrench_matrices(poses)[:, :, 0] * 2.0  # 2 A
    df = pd.DataFrame({"x_mm": poses[:, 0] * 1e3, "z_centre_mm": (poses[:, 2] + half) * 1e3,
                       "Fx_N": K[:, 0], "Fz_N": K[:, 2], "Ty_Ncm": K[:, 4] * 100})
    return df, s.coil.resistance


def hover_ok(s, Ks, xy) -> np.ndarray:
    out = []
    for K, p in zip(Ks, xy):
        a = allocate(K, s.hover_wrench(), s.control_axes, system_weights(s, p), s.max_current, s.mover.size)
        out.append((not a.saturated) and a.error < 0.01 * s.weight)
    return np.array(out)


def lowest_point(mover, pose) -> float:
    """Lowest z of any magnet rim at this pose (cylinders), table frame [m]."""
    from scipy.spatial.transform import Rotation
    R = Rotation.from_euler("xyz", pose[3:6])
    t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    zmin = np.inf
    for m in mover.magnets:
        r, h = m.dimension[0] / 2, m.dimension[1]
        rim = np.vstack([np.column_stack([r * np.cos(t), r * np.sin(t), np.full_like(t, dz)]) for dz in (-h / 2, h / 2)])
        pts = pose[:3] + mover.com + R.apply(m.center + rim - mover.com)
        zmin = min(zmin, pts[:, 2].min())
    return zmin


def span_through_zero(v: np.ndarray, ok: np.ndarray) -> tuple[float, float]:
    """(low, high) ends of the run of True values that contains v == 0 (sorted v)."""
    i0 = int(np.argmin(np.abs(v)))
    if not ok[i0]:
        return 0.0, 0.0
    lo, hi = i0, i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(v) - 1 and ok[hi + 1]:
        hi += 1
    return float(v[lo]), float(v[hi])


def main():
    out = ROOT / "results" / f"berkelman2013_{datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True)
    cfg = load_config(CFG)
    save_config(cfg, out / "config.yaml")

    # 1-2. single coil and magnet
    df, R = single_coil_map(cfg)
    df.to_csv(out / "single_coil_map.csv", index=False)
    peaks = {k: float(df[k].abs().max()) for k in PAPER_PEAKS}
    fig, axs = plt.subplots(1, 3, figsize=(15, 4))
    for ax, k in zip(axs, PAPER_PEAKS):
        piv = df.pivot(index="z_centre_mm", columns="x_mm", values=k)
        lim = np.abs(piv.values).max()
        im = ax.pcolormesh(piv.columns, piv.index, piv.values, shading="nearest", cmap="RdBu_r", vmin=-lim, vmax=lim)
        fig.colorbar(im, ax=ax)
        ax.set_title(f"{k} at 2 A (paper peak ~{PAPER_PEAKS[k]})")
        ax.set_xlabel("radial offset [mm]")
        ax.set_ylabel("magnet centre above coil top [mm]")
    fig.tight_layout()
    fig.savefig(out / "single_coil_map.png", dpi=110)
    plt.close(fig)

    # 3a. translation range: hover feasible within 3 A, all 6 axes controlled
    s = build_system(cfg)
    cx, cy = s.grid.extent[0] / 2, s.grid.extent[1] / 2
    g = np.arange(-60, 61, 5) * 1e-3
    rows = []
    for hc in np.arange(10, 41, 2.5):
        sh = build_system(with_changes(cfg, {"operating.gap_mm": float(hc - 6.25)}))
        xy = np.array([[cx + dx, cy + dy] for dx in g for dy in g])
        poses = np.column_stack([xy, np.full(len(xy), sh.gap), np.zeros((len(xy), 3))])
        ok = hover_ok(sh, sh.wrench_matrices(poses), xy)
        rows += [{"height_mm": hc, "dx_mm": round((p[0] - cx) * 1e3), "dy_mm": round((p[1] - cy) * 1e3), "ok": bool(o)}
                 for p, o in zip(xy, ok)]
    rng = pd.DataFrame(rows)
    rng.to_csv(out / "translation_range.csv", index=False)
    per_h = []
    for h, d in rng.groupby("height_mm"):
        lx = d[d.dy_mm == 0].sort_values("dx_mm")
        ly = d[d.dx_mm == 0].sort_values("dy_mm")
        x0, x1 = span_through_zero(lx.dx_mm.values, lx.ok.values)
        y0, y1 = span_through_zero(ly.dy_mm.values, ly.ok.values)
        per_h.append({"height_mm": h, "x_span_mm": x1 - x0, "y_span_mm": y1 - y0, "feasible_fraction": d.ok.mean()})
    per_h = pd.DataFrame(per_h)
    usable = per_h[(per_h.x_span_mm > 0) & (per_h.y_span_mm > 0)]
    z_range = float(usable.height_mm.max() - usable.height_mm.min()) if len(usable) else 0.0

    # 3b. rotation range at the centre, magnet centres 20 mm up (rotation about the centre of mass)
    s20 = build_system(with_changes(cfg, {"operating.gap_mm": 13.75}))
    deg = np.arange(-60, 61, 2.5)
    rot = {}
    for name, idx in (("roll_deg", 3), ("pitch_deg", 4)):
        poses = np.zeros((len(deg), 6))
        poses[:, :3] = [cx, cy, s20.gap]
        poses[:, idx] = np.radians(deg)
        ok = hover_ok(s20, s20.wrench_matrices(poses), poses[:, :2])
        ok &= np.array([lowest_point(s20.mover, p) > 0 for p in poses])  # must not touch the coils
        lo, hi = span_through_zero(deg, ok)
        rot[name] = min(-lo, hi)

    hs = [10, 15, 20, 25, 30, 35]
    fig, axs = plt.subplots(1, len(hs), figsize=(3 * len(hs), 3.4))
    for ax, h in zip(axs, hs):
        d = rng[np.isclose(rng.height_mm, h)]
        ax.scatter(d.dx_mm, d.dy_mm, c=np.where(d.ok, "tab:green", "lightgray"), s=12)
        ax.add_patch(plt.Rectangle((-40, -40), 80, 80, fill=False, ls="--", ec="k"))
        ax.set_title(f"centre {h} mm up")
        ax.set_aspect("equal")
    fig.suptitle("Where the 250 g platform can hover within 3 A (green); dashed = paper's 80 x 80 mm")
    fig.tight_layout()
    fig.savefig(out / "range.png", dpi=110)
    plt.close(fig)

    res = {"coil_resistance_ohm": R, "peaks": peaks, "per_height": per_h.to_dict("records"),
           "z_range_mm": z_range, "rotation": rot, "platform_mass_g": s.mover.mass * 1e3}
    (out / "summary.json").write_text(json.dumps(res, indent=2, default=float))
    best = per_h.loc[(per_h.x_span_mm * per_h.y_span_mm).idxmax()]
    lines = ["# Berkelman & Dzadovsky 2013 - replication with maglev-sim", "",
             "| Quantity | Paper | maglev-sim |", "|---|---|---|",
             f"| coil resistance | ~9 ohm | {R:.2f} ohm |",
             f"| platform mass | ~250 g | {s.mover.mass * 1e3:.0f} g |"]
    lines += [f"| single coil peak {k} at 2 A | ~{PAPER_PEAKS[k]} | {peaks[k]:.2f} |" for k in PAPER_PEAKS]
    lines += [f"| x by y range (best height, {best.height_mm:g} mm) | 80 x 80 mm | "
              f"{best.x_span_mm:.0f} x {best.y_span_mm:.0f} mm |",
              f"| height range with hover possible | ~25 mm | {z_range:.0f} mm "
              f"({usable.height_mm.min():g}-{usable.height_mm.max():g} mm centre height) |",
              f"| roll range at centre, 20 mm | +/-40 deg | +/-{rot['roll_deg']:.1f} deg |",
              f"| pitch range at centre, 20 mm | +/-15 deg | +/-{rot['pitch_deg']:.1f} deg |",
              "", "Per height (lines through the array centre, 5 mm grid, 3 A limit, 6 axes controlled):", "",
              per_h.to_string(index=False, float_format="%.2f"), "",
              "The paper's ranges were demonstrated in closed loop and capped by coil heating; ours are what the "
              "3 A limit allows statically, so ours should be equal or larger. Magnet polarities are not given in "
              "the paper (we assume both N-up). Rotations count only if no magnet touches the coil tops.",
              "",
              "Single-coil check: our coil-magnet forces agree with Magpylib's independent getFT solver within ~2 % "
              "(tests/test_physics.py and a spot check at x = 20 mm, z = 20 mm). The Fig. 5 peaks are read off a 3D "
              "surface plot whose axis origin is unclear (the plot's Z axis spans 5-20 mm while the text says magnet "
              "centre 10-30 mm), so treat that row as unresolved rather than a model error."]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nResults in {out}")


if __name__ == "__main__":
    main()

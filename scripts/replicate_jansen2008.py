"""Replicate Jansen et al. 2008, Table II (topology 1) with maglev-sim.

    python scripts/replicate_jansen2008.py                      # paper config
    python scripts/replicate_jansen2008.py configs/papers/jansen2008_topology1.yaml --n 40

What the paper computed, and what this script does the same way:
  * 6-DOF minimum-power current allocation with a smooth weighting that switches off
    coils near the edge of the magnet array (their eq. 10-11).
  * The controller's model of the actuator only knows the FIRST HARMONIC of the
    magnet field of an infinitely large array (their ref. [7]). Currents are computed
    from that simple model, then applied to the full field model. The difference is the
    force/torque ripple in Table II.
  * Two static loads: levitation only, and levitation + 10 m/s^2 in x and y (eq. 12-13).
  * Statistics over the xy plane. The stator repeats every 100 x 33.3 mm, so one
    repeat cell covers every distinct mover position (the paper used ~2000 points over
    the stroke; this gives the same min/mean/max).

Our full field model is exact magnet-by-magnet (Magpylib), so it includes the array's
end effects which the paper's harmonic model leaves out.

Outputs go to results/jansen2008_<time>/ : summary.md, positions.csv, figures.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

from maglev_sim.allocation import allocate
from maglev_sim.config import load_config, save_config, with_changes
from maglev_sim.handoff import system_weights
from maglev_sim.harmonic import FirstHarmonic, PlanarField, wrench_matrix
from maglev_sim.materials import G
from maglev_sim.plotting import plot_layout
from maglev_sim.system import AXES, build_system

ROOT = Path(__file__).resolve().parents[1]

# Table II, topology 1 (levitation only / acceleration + levitation)
PAPER = {
    "active coils": "15-24 (4x6)",
    "levitated mass (kg)": 7.95,
    "lev: ohmic loss mean (W)": 50.0,
    "lev: ohmic loss min (W)": 41.4,
    "lev: ohmic loss max (W)": 69.0,
    "lev: Fx rms ripple (N)": 0.049,
    "lev: Fy rms ripple (N)": 0.076,
    "lev: Fz rms ripple (N)": 0.080,
    "lev: Tx rms ripple (Nm)": 0.015,
    "lev: Ty rms ripple (Nm)": 0.014,
    "lev: Tz rms ripple (Nm)": 0.011,
    "acc: ohmic loss mean (W)": 278,
    "acc: ohmic loss min (W)": 217,
    "acc: ohmic loss max (W)": 588,
    "acc: Fx rms ripple (N)": 0.106,
    "acc: Fy rms ripple (N)": 0.218,
    "acc: Fz rms ripple (N)": 0.157,
    "acc: Tx rms ripple (Nm)": 0.029,
    "acc: Ty rms ripple (Nm)": 0.030,
    "acc: Tz rms ripple (Nm)": 0.028,
}


def run(cfg_path: Path, n: int, step_mm: float, out: Path, changes: dict | None = None) -> dict:
    cfg = with_changes(load_config(cfg_path), changes or {})
    sysm = build_system(cfg)
    print(sysm.describe())
    out.mkdir(parents=True, exist_ok=True)
    save_config(cfg, out / "config.yaml")

    print("Sampling the mover field (cached after the first run)...")
    true_f = PlanarField(sysm, step_mm, ROOT / "results" / "_cache")
    model_f = FirstHarmonic(sysm, true_f)
    print(f"First-harmonic fit: {model_f.captured * 100:.1f} % of the field energy; "
          f"peak Bz at the coil surface {model_f.peak_Bz_at_gap:.3f} T")

    # one repeat of the stator, placed mid-table
    cw = sysm.cfg["tile"]["params"]["coil_width_mm"] * 1e-3
    px, py = 3 * np.sqrt(2) * cw, np.sqrt(2) * cw
    ex, ey = sysm.grid.extent
    x0, y0 = ex / 2 - px / 2, ey / 2 - py / 2
    xs = x0 + (np.arange(n) + 0.5) / n * px
    ys = y0 + (np.arange(max(3, round(n * py / px))) + 0.5) / max(3, round(n * py / px)) * py
    m = sysm.mover.mass
    loads = {"lev": np.array([0, 0, m * G, 0, 0, 0]), "acc": np.array([10 * m, 10 * m, m * G, 0, 0, 0])}
    R = sysm.coil.resistance
    rows = []
    t = time.time()
    for x in xs:
        for y in ys:
            w = system_weights(sysm, (x, y))
            act = np.flatnonzero(w > 1e-9)
            Kt = wrench_matrix(sysm, true_f, (x, y), act)
            Km = wrench_matrix(sysm, model_f, (x, y), act)
            row = {"x_mm": x * 1e3, "y_mm": y * 1e3, "coils_full": int((w > 0.999).sum()),
                   "coils_any": len(act), "coils_half": int((w > 0.5).sum())}
            for name, wr in loads.items():
                for tag, Kc in (("", Km), ("ideal_", Kt)):  # paper-style vs. perfect model
                    I = allocate(Kc, wr, list(range(6)), w[act], None, damping=0.0).currents
                    ach = Kt @ I
                    row[f"{name}_{tag}P_W"] = float(np.sum(I**2) * R)
                    row[f"{name}_{tag}Imax_A"] = float(np.abs(I).max())
                    for a in range(6):
                        row[f"{name}_{tag}err_{AXES[a]}"] = float(ach[a] - wr[a])
            rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(out / "positions.csv", index=False)
    print(f"{len(df)} positions in {time.time() - t:.0f} s")

    def rms(col):
        return float(np.sqrt(np.mean((df[col] - df[col].mean()) ** 2)))

    ours = {"active coils": f"{df.coils_half.min()}-{df.coils_half.max()} (weight > 0.5)",
            "levitated mass (kg)": round(m, 2)}
    for name in loads:
        ours[f"{name}: ohmic loss mean (W)"] = df[f"{name}_P_W"].mean()
        ours[f"{name}: ohmic loss min (W)"] = df[f"{name}_P_W"].min()
        ours[f"{name}: ohmic loss max (W)"] = df[f"{name}_P_W"].max()
        for a in AXES:
            unit = "N" if a.startswith("f") else "Nm"
            ours[f"{name}: {a[0].upper()}{a[1]} rms ripple ({unit})"] = rms(f"{name}_err_{a}")
    extra = {
        "coil resistance (ohm, 20 C)": R,
        "turns": sysm.coil.turns,
        "fill factor (assumed)": sysm.coil.fill_factor,
        "first harmonic share of field": model_f.captured,
        "peak Bz at coil top (T)": model_f.peak_Bz_at_gap,
        "lev: mean loss with perfect model (W)": df["lev_ideal_P_W"].mean(),
        "acc: mean loss with perfect model (W)": df["acc_ideal_P_W"].mean(),
        "lev: mean force error, mean over positions (N) Fz": df["lev_err_fz"].mean(),
        "acc: peak coil current (A)": df["acc_Imax_A"].max(),
        "coils with any weight": f"{df.coils_any.min()}-{df.coils_any.max()}",
        "coils fully on": f"{df.coils_full.min()}-{df.coils_full.max()}",
    }
    write_summary(out, cfg_path, ours, extra, len(df))
    make_figures(sysm, df, out, (x0, y0, px, py))
    return {"ours": ours, "extra": extra}


def write_summary(out, cfg_path, ours, extra, npos):
    lines = [f"# Jansen 2008 Table II (topology 1) - replication with maglev-sim",
             "", f"Config: `{cfg_path}`  ", f"Positions evaluated: {npos} (one full stator repeat)", "",
             "| Quantity | Paper | maglev-sim | ratio |", "|---|---|---|---|"]
    for k, v in PAPER.items():
        o = ours[k]
        if isinstance(v, (int, float)) and isinstance(o, (int, float)):
            lines.append(f"| {k} | {v:g} | {o:.3g} | {o / v:.2f} |")
        else:
            lines.append(f"| {k} | {v} | {o} | |")
    lines += ["", "## Other numbers", "", "| Quantity | Value |", "|---|---|"]
    lines += [f"| {k} | {v:.4g} |" if isinstance(v, float) else f"| {k} | {v} |" for k, v in extra.items()]
    lines += ["", "Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents "
              "computed from the first-harmonic model as the paper's controller does. Losses scale as "
              "1 / fill factor (not stated in the paper)."]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "summary.json").write_text(json.dumps({"ours": ours, "extra": extra}, indent=2, default=float))
    print("\n".join(lines))


def make_figures(sysm, df, out, cell):
    x0, y0, px, py = cell
    # 1. Fig. 5/7 analogue: active coils at the centre position and at a transition
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.5))
    best, worst = df.loc[df.lev_P_W.idxmin()], df.loc[df.lev_P_W.idxmax()]
    for ax, (x, y), title in zip(axs, [(best.x_mm, best.y_mm), (worst.x_mm, worst.y_mm)],
                                 ["lowest hover loss", "highest hover loss"]):
        plot_layout(sysm, sysm.pose(x * 1e-3, y * 1e-3), ax=ax)
        ax.set_title(f"{title}: ({x:.0f}, {y:.0f}) mm")
    fig.tight_layout()
    fig.savefig(out / "layout_active_coils.png", dpi=110)
    plt.close(fig)

    # 2. loss and ripple maps over one stator repeat
    xs, ys = np.sort(df.x_mm.unique()), np.sort(df.y_mm.unique())
    def grid(col):
        return df.pivot(index="y_mm", columns="x_mm", values=col).values
    fig, axs = plt.subplots(3, 1, figsize=(10, 9), constrained_layout=True)
    for ax, col, lab in [(axs[0], "lev_P_W", "Ohmic loss, levitation [W]"),
                         (axs[1], "acc_P_W", "Ohmic loss, levitation + 10 m/s^2 in x,y [W]"),
                         (axs[2], "coils_half", "Active coils (weight > 0.5)")]:
        im = ax.pcolormesh(xs, ys, grid(col), shading="nearest", cmap="viridis")
        fig.colorbar(im, ax=ax, label=lab)
        ax.set_aspect("equal")
        ax.set_xlabel("mover x [mm]")
        ax.set_ylabel("mover y [mm]")
        ax.set_title(lab)
    fig.savefig(out / "loss_maps.png", dpi=110)
    plt.close(fig)

    # 3. ripple along x
    fig, ax = plt.subplots(figsize=(9, 4))
    row = df[df.y_mm == ys[len(ys) // 2]]
    for a in ["fx", "fy", "fz"]:
        ax.plot(row.x_mm, row[f"acc_err_{a}"], label=a)
    ax.set_xlabel("mover x [mm]")
    ax.set_ylabel("force error [N]")
    ax.set_title("Force ripple (levitation + acceleration), first-harmonic commutation")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out / "ripple_along_x.png", dpi=110)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", nargs="?", default=str(ROOT / "configs/papers/jansen2008_topology1.yaml"))
    ap.add_argument("--n", type=int, default=45, help="positions along x in one stator repeat")
    ap.add_argument("--step-mm", type=float, default=1.0, help="field grid step")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE",
                    help="config changes, e.g. handoff.footprint_margin_mm=20")
    args = ap.parse_args()
    changes = {k: yaml.safe_load(v) for k, v in (kv.split("=", 1) for kv in args.set)}
    out = ROOT / "results" / f"jansen2008_{datetime.now():%Y%m%d-%H%M%S}"
    run(Path(args.config), args.n, args.step_mm, out, changes)
    print(f"\nResults in {out}")


if __name__ == "__main__":
    main()

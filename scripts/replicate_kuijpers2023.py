"""Replicate Kuijpers, Jansen & Lomonova 2023 (scaling with payload and pole pitch).

    python scripts/replicate_kuijpers2023.py            # ~10-15 min
    python scripts/replicate_kuijpers2023.py --quick    # fewer points, ~2 min

Their method, reproduced: one racetrack coil (width 1.5 tau_n, length 4.7 tau_n, height
0.283 tau_p) under a 45-degree-rotated 2D Halbach array; the first-harmonic field model;
for each pole pitch tau_p and payload, minimise the power to levitate the whole mover
with that one coil,  f1 = (m_t g / Fz_per_amp)^2 * R,  over the magnet ratio alpha,
magnet height h_m and bundle width w_b.

Scenario 1: array limited to 360 x 360 mm, payload 2-20 kg  -> Fig. 3/4 trends
Scenario 2: p x p poles scaled with tau_p, payload = rho_a * array area -> Fig. 6 optima
Not given in the paper (our assumptions): Br 1.24 T, 1 mm air gap, copper fill 0.6, and
a continuous magnet mass (their array has whole magnets, hence their saw-tooth curves).
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from functools import lru_cache
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize

from maglev_sim import build_system, make_config
from maglev_sim.harmonic import FirstHarmonic, wrench_matrix
from maglev_sim.materials import G, NDFEB_DENSITY

ROOT = Path(__file__).resolve().parents[1]
GAP_MM, BR, FILL = 1.0, 1.24, 0.6
# Paper: optimal alpha 0.63-0.67, w_b 0.642-0.645 tau_n (Fig. 4); optimal tau_p 30/40/50 mm
# for rho_a = 10/25/50 kg/m^2 (Fig. 6); h_m grows with payload.
PAPER = {"alpha": (0.63, 0.67), "wb_over_taun": (0.642, 0.645), "best_tau": {10: 30, 25: 40, 50: 50}}


def _system(tau_mm, alpha, mh_mm, wb_over_taun):
    taun = tau_mm / np.sqrt(2)
    return build_system(make_config({
        "mover": {"type": "halbach_2d_pitch",
                  "params": {"poles": 5, "pole_pitch_mm": tau_mm, "magnet_ratio": alpha, "height_mm": mh_mm, "br_T": BR}},
        "coil": {"type": "racetrack",
                 "params": {"outer_width_mm": 1.5 * taun, "outer_length_mm": 4.7 * taun,
                            "winding_width_mm": wb_over_taun * taun, "height_mm": 0.283 * tau_mm,
                            "wire_diameter_mm": 0.5, "fill_factor": FILL, "turns": "auto"},
                 "mesh": {"radial": 3, "axial": 2, "segments": 64}},
        "tile": {"layout": "custom", "params": {"positions_mm": [[0, 0]], "size_mm": [10, 10], "yaw_deg": [45]}},
        "operating": {"gap_mm": GAP_MM},
    }))


def _peak_fz(s, field, tau_mm) -> float:
    """Peak Fz per amp over one period of coil position (the d-axis)."""
    n, taun = np.array([1.0, 1.0]) / np.sqrt(2), tau_mm / np.sqrt(2)
    return float(np.max(np.abs([wrench_matrix(s, field, -t * n * 1e-3, [0])[2, 0]
                                for t in np.linspace(0, 2 * taun, 16, endpoint=False)])))


def coil_force_and_R_direct(tau_mm, alpha, mh_mm, wb_over_taun) -> tuple[float, float]:
    """Reference: fit the first harmonic to the actual magnets for this exact design (slow)."""
    s = _system(tau_mm, alpha, mh_mm, wb_over_taun)
    return _peak_fz(s, FirstHarmonic.from_magnets(s), tau_mm), s.coil.resistance


# The first-harmonic amplitude of an infinite Halbach array is Br * a(alpha) * (1 - exp(-k h_m))
# (each magnet layer adds exp(-k z)), with a(alpha) the same at every pitch. So fit a(alpha)
# once, and tabulate the coil's force per unit amplitude vs. bundle width per pitch.
ALPHAS = np.linspace(0.5, 0.85, 15)
WBS = np.linspace(0.3, 0.74, 23)


@lru_cache(maxsize=None)
def _a_of_alpha() -> np.ndarray:
    tau, mh = 25.0, 7.1
    k = np.sqrt(2) * np.pi / (tau * 1e-3)
    return np.array([abs(FirstHarmonic.from_magnets(_system(tau, a, mh, 0.6)).A) / BR / (1 - np.exp(-k * mh * 1e-3))
                     for a in ALPHAS])


@lru_cache(maxsize=None)
def _coil_table(tau_mm: float):
    """(force per amp per tesla of amplitude, resistance) for each bundle width in WBS."""
    g, r = [], []
    for wb in WBS:
        s = _system(tau_mm, 0.66, 7.1, wb)
        unit = FirstHarmonic.from_magnets(s)
        unit.A = 1.0
        g.append(_peak_fz(s, unit, tau_mm))
        r.append(s.coil.resistance)
    return CubicSpline(WBS, g), CubicSpline(WBS, r)


def coil_force_and_R(tau_mm, alpha, mh_mm, wb_over_taun) -> tuple[float, float]:
    k = np.sqrt(2) * np.pi / (tau_mm * 1e-3)
    amp = BR * float(CubicSpline(ALPHAS, _a_of_alpha())(alpha)) * (1 - np.exp(-k * mh_mm * 1e-3))
    g, r = _coil_table(float(tau_mm))
    return amp * float(g(wb_over_taun)), float(r(wb_over_taun))


def magnet_mass(area_m2: float, alpha: float, mh_mm: float) -> float:
    return NDFEB_DENSITY * mh_mm * 1e-3 * area_m2 * (1 - (1 - alpha) ** 2)


def f1(tau_mm, payload_kg, area_m2, x) -> float:
    alpha, mh, wb = x
    F, R = coil_force_and_R(tau_mm, alpha, mh, wb)
    m_t = payload_kg + magnet_mass(area_m2, alpha, mh)
    return (m_t * G / max(F, 1e-9)) ** 2 * R


def optimise(tau_mm, payload_kg, area_m2):
    bounds = [(0.5, 0.85), (1.0, 30.0), (0.3, 0.74)]
    best = None
    for x0 in ([0.66, 6.0, 0.6], [0.6, 15.0, 0.5]):  # two starts: guard against a local minimum
        r = minimize(lambda x: f1(tau_mm, payload_kg, area_m2, x), x0, method="Powell", bounds=bounds,
                     options={"xtol": 1e-3, "ftol": 1e-5})
        if best is None or r.fun < best.fun:
            best = r
    a, mh, wb = best.x
    taun = tau_mm / np.sqrt(2)
    Ac = (1.5 * taun) * (4.7 * taun) * 1e-6
    return {"tau_mm": tau_mm, "payload_kg": payload_kg, "alpha": a, "mh_mm": mh, "wb_over_taun": wb,
            "f1_W": best.fun, "Ac_m2": Ac, "Am_m2": area_m2,
            "magnet_kg": magnet_mass(area_m2, a, mh)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    taus = [20, 30, 40, 50, 60] if a.quick else list(range(20, 61, 5))
    payloads = [2, 10, 20] if a.quick else [2, 6, 10, 14, 20]
    out = ROOT / "results" / f"kuijpers2023_{datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True)

    # Scenario 1: 360 x 360 mm array
    s1 = pd.DataFrame([optimise(t, m, 0.36**2) for m in payloads for t in taus])
    s1["f_norm1_W"] = 2 * s1.f1_W * s1.Ac_m2 / s1.Am_m2
    s1.to_csv(out / "scenario1.csv", index=False)
    print(s1.round(3).to_string(index=False))

    # Scenario 2: p x p poles scaled with tau, payload = rho_a * area
    rows = []
    combos = [(9, r) for r in (10, 25, 50)] + [(p, 25) for p in (7, 11)]
    for p, rho in combos:
        for t in taus:
            area = (t / np.sqrt(2) * (p + 1) * 1e-3) ** 2
            r = optimise(t, rho * area, area)
            r.update({"poles": p, "rho_a": rho, "f_norm2_W_m2": r["f1_W"] / r["Ac_m2"]})
            rows.append(r)
    s2 = pd.DataFrame(rows)
    s2.to_csv(out / "scenario2.csv", index=False)
    best_tau = {int(rho): float(d.loc[d.f_norm2_W_m2.idxmin(), "tau_mm"]) for rho, d in s2[s2.poles == 9].groupby("rho_a")}
    # Paper: with payload scaled to the array area, 7x7 / 9x9 / 11x11 give the same optimal
    # magnet height (max difference 1.1 %) and the same curve shape.
    mh = s2[s2.rho_a == 25].pivot(index="tau_mm", columns="poles", values="mh_mm")
    spread_pct = float(((mh.max(axis=1) - mh.min(axis=1)) / mh.mean(axis=1)).max() * 100)

    fig, axs = plt.subplots(1, 3, figsize=(16, 4.5))
    for m, d in s1.groupby("payload_kg"):
        axs[0].plot(d.tau_mm, d.f_norm1_W, "o-", label=f"{m:g} kg")
        axs[1].plot(d.tau_mm, d.mh_mm, "o-", label=f"{m:g} kg")
    axs[0].set(xlabel="pole pitch [mm]", ylabel="f_norm1 [W]", title="Scenario 1: normalised levitation power (Fig. 3)")
    axs[1].set(xlabel="pole pitch [mm]", ylabel="optimal magnet height [mm]", title="Scenario 1: optimal h_m (Fig. 4)")
    for (p, rho), d in s2.groupby(["poles", "rho_a"]):
        axs[2].plot(d.tau_mm, d.f_norm2_W_m2 / d.f_norm2_W_m2.min(), "o-", label=f"{p}x{p}, {rho} kg/m2")
    axs[2].set(xlabel="pole pitch [mm]", ylabel="f_norm2 / its minimum", title="Scenario 2: optimal pole pitch (Fig. 6)")
    for ax in axs:
        ax.legend(fontsize=7)
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out / "scaling.png", dpi=110)
    plt.close(fig)

    mh_trend = s1.groupby("payload_kg").mh_mm.mean()
    best1 = {float(m): float(d.loc[d.f_norm1_W.idxmin(), "tau_mm"]) for m, d in s1.groupby("payload_kg")}
    lines = ["# Kuijpers et al. 2023 - replication with maglev-sim", "",
             "| Finding | Paper | maglev-sim |", "|---|---|---|",
             f"| optimal magnet ratio alpha | 0.63-0.67 | {s1.alpha.min():.2f}-{s1.alpha.max():.2f} |",
             f"| optimal bundle width w_b / tau_n | 0.642-0.645 | {s1.wb_over_taun.min():.2f}-{s1.wb_over_taun.max():.2f} |",
             f"| optimal magnet height grows with payload | yes (~4 -> 16 mm) | "
             f"{' -> '.join(f'{v:.1f}' for v in mh_trend.values)} mm for {', '.join(f'{k:g}' for k in mh_trend.index)} kg |",
             f"| power falls with pole pitch at fixed payload (360 mm array) | yes | best pitch per payload: "
             f"{', '.join(f'{k:g} kg: {v:g} mm' for k, v in best1.items())} |",
             f"| optimal pole pitch for rho_a = 10/25/50 kg/m2 (9x9) | 30/40/50 mm | "
             f"{'/'.join(f'{best_tau[r]:g}' for r in (10, 25, 50))} mm |",
             f"| 7x7 / 9x9 / 11x11 give the same optimal magnet height (rho_a 25) | within 1.1 % | within {spread_pct:.1f} % |",
             "", "Assumptions not in the paper: Br 1.24 T, 1 mm air gap, copper fill 0.6, magnet mass continuous in "
             "array area (no whole-magnet steps). Absolute watts depend on the fill factor; compare trends."]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "summary.json").write_text(json.dumps({"best_tau_9x9": best_tau, "spread_pct": spread_pct}, indent=2))
    print("\n".join(lines))
    print(f"\nResults in {out}")


if __name__ == "__main__":
    main()

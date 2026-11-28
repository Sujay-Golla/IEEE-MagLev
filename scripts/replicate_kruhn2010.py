"""Replicate Kruhn, Falkenberg & Overmeyer 2010 (cellular-automaton routing) on our tiles.

    python scripts/replicate_kruhn2010.py

The paper is simulation-only and reports behaviour, not numbers. We check the same claims:
1. Local rule (my distance = min of neighbours' + 1) routes every start to every
   destination with no central map - on 3x3, 5x5 and an irregular table.
2. A tile can be added with no reprogramming: the fields just re-converge.
3. A moving unit penalises the tiles ahead of it, so oncoming units take another route.
4. (Ours) The routed tile sequence drives a full closed-loop levitation run across the
   3x3 demo table with decentralised tile control and handoffs.

Outputs: results/kruhn2010_<time>/ summary.md, route_levitation.png
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np

from maglev_sim import build_system
from maglev_sim.config import load_config
from maglev_sim.dynamics import simulate
from maglev_sim.plotting import plot_simulation
from maglev_sim.routing import distance_field, neighbours4, route, route_trajectory

ROOT = Path(__file__).resolve().parents[1]


def all_pairs(rows, cols, present=None):
    present = set(range(rows * cols)) if present is None else set(present)
    ok, worst_rounds, longest = True, 0, 0
    for dest in present:
        _, rounds = distance_field(rows, cols, dest, present=present)
        worst_rounds = max(worst_rounds, rounds)
        for s in present:
            p = route(rows, cols, s, dest, present=present)
            ok &= p[-1] == dest and all(b in neighbours4(a, rows, cols, present) for a, b in zip(p, p[1:]))
            longest = max(longest, len(p) - 1)
    return ok, worst_rounds, longest


def run_two(a_path, b_path):
    """Both units hop one tile per step. Collision = same tile, or swapping tiles."""
    n = max(len(a_path), len(b_path))
    a = a_path + [a_path[-1]] * (n - len(a_path))
    b = b_path + [b_path[-1]] * (n - len(b_path))
    for k in range(n):
        if a[k] == b[k] or (k and a[k] == b[k - 1] and b[k] == a[k - 1]):
            return True
    return False


def main():
    out = ROOT / "results" / f"kruhn2010_{datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True)
    rows_md = []

    for name, (r, c, present) in {"3x3": (3, 3, None), "5x5": (5, 5, None),
                                  "irregular 4x5 (3 tiles missing)": (4, 5, set(range(20)) - {6, 7, 12})}.items():
        ok, rounds, longest = all_pairs(r, c, present)
        rows_md.append(f"| every start reaches every destination, {name} | yes | {'yes' if ok else 'NO'} "
                       f"(fields settle in <= {rounds} neighbour rounds; longest route {longest} hops) |")

    ok, rounds, _ = all_pairs(3, 4)
    rows_md.append(f"| add a column of tiles (3x3 -> 3x4), no reprogramming | yes | {'yes' if ok else 'NO'} "
                   f"(re-converges in {rounds} rounds) |")

    a = route(3, 3, 3, 5)
    b_plain = route(3, 3, 5, 3)
    b_pen = route(3, 3, 5, 3, penalty={t: 5.0 for t in a[1:]})
    rows_md.append(f"| oncoming units collide without the penalty | (motivation) | "
                   f"{'yes' if run_two(a, b_plain) else 'no'}: A {a}, B {b_plain} |")
    rows_md.append(f"| ... and avoid each other with it | yes (no deadlock guarantee) | "
                   f"{'no collision' if not run_two(a, b_pen) else 'COLLISION'}: A {a}, B {b_pen} |")

    # 4. closed loop across the demo table
    cfg = load_config(ROOT / "configs/examples/demo_3x3.yaml")
    s = build_system(cfg)
    tiles = route(3, 3, 0, 8)
    hop = 0.6
    res = simulate(s, route_trajectory(s, tiles, hop), duration=0.2 + hop * (len(tiles) - 1) + 0.5)
    plot_simulation(res).savefig(out / "route_levitation.png", dpi=110, bbox_inches="tight")
    i = res.info
    rows_md.append(f"| (ours) levitating mover follows the route {tiles} with tile control | - | "
                   f"max error {i['max_error_mm']:.2f} mm, rms {i['rms_error_mm']:.2f} mm, "
                   f"touched down: {i['touchdown']}, handoffs {i.get('handoffs', 'n/a')} |")

    lines = ["# Kruhn et al. 2010 - replication with maglev-sim", "",
             "| Claim | Paper | maglev-sim |", "|---|---|---|"] + rows_md + [
             "", "The paper reports no numbers (MASON simulation, two inputs, two destinations); these rows check "
             "its behavioural claims on our tile grid. Routing lives in src/maglev_sim/routing.py; "
             "`run_simulation.py CFG --to-tile N` uses it."]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nResults in {out}")


if __name__ == "__main__":
    main()

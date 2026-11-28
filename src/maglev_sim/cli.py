"""Command-line entry points (also wrapped by the files in scripts/).

    maglev-design   configs/baseline.yaml [--tolerances]
    maglev-sweep    configs/baseline.yaml --vary coil.params.turns=200:500:100
    maglev-sim      configs/baseline.yaml --to 140,50 [--duration 1.5]

Each run writes to results/<name>_<timestamp>/ : a copy of the config, the
numbers (JSON/CSV), a text report and figures. Keep the folder with your notes so
anyone can see exactly which design produced which result.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from .config import load_config, save_config  # noqa: E402
from .system import build_system  # noqa: E402


def _outdir(cfg, kind: str, root="results") -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    d = Path(root) / f"{cfg['name']}_{kind}_{stamp}"
    d.mkdir(parents=True, exist_ok=True)
    save_config(cfg, d / "config.yaml")
    return d


def _write(d: Path, name: str, text: str):
    (d / name).write_text(text, encoding="utf-8")


def design_main(argv=None):
    ap = argparse.ArgumentParser(description="Standard design report for one config.")
    ap.add_argument("config")
    ap.add_argument("--samples", type=int, default=None, help="positions per tile per direction")
    ap.add_argument("--tolerances", action="store_true", help="also run the tolerance analysis (a few minutes)")
    ap.add_argument("--trials", type=int, default=None, help="random builds per tolerance setting")
    a = ap.parse_args(argv)

    from .metrics import evaluate_design
    from .plotting import plot_layout, plot_report

    cfg = load_config(a.config)
    system = build_system(cfg)
    print(system.describe(), flush=True)
    rep = evaluate_design(system, per_tile=a.samples, progress=True)
    d = _outdir(cfg, "design")
    text = rep.text()
    print(text)
    _write(d, "report.txt", text)
    rep.samples.to_csv(d / "samples.csv", index=False)
    rep.lift_curve.to_csv(d / "lift_vs_gap.csv", index=False)
    (d / "summary.json").write_text(json.dumps(rep.summary, indent=2, default=float), encoding="utf-8")
    plot_layout(system).savefig(d / "layout.png", dpi=130, bbox_inches="tight")
    plot_report(rep).savefig(d / "report.png", dpi=130, bbox_inches="tight")
    if a.tolerances:
        from .plotting import plot_tolerance
        from .tolerance import tolerance_report

        print("\nRunning tolerance analysis...", flush=True)
        tr = tolerance_report(system, trials=a.trials)
        print(tr.text())
        _write(d, "tolerances.txt", tr.text())
        tr.required.to_csv(d / "required_tolerances.csv", index=False)
        tr.curves.to_csv(d / "tolerance_curves.csv", index=False)
        plot_tolerance(tr).savefig(d / "tolerances.png", dpi=130, bbox_inches="tight")
    print(f"\nSaved to {d}")
    return 0


def sweep_main(argv=None):
    ap = argparse.ArgumentParser(description="Evaluate every combination of the varied parameters.")
    ap.add_argument("config")
    ap.add_argument("--vary", action="append", required=True,
                    help="dotted.path=values, e.g. coil.params.turns=200:500:100 or tile.layout=square,offset")
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(argv)

    from .plotting import plot_sweep
    from .sweep import parse_vary, sweep

    cfg = load_config(a.config)
    grid = parse_vary(a.vary)
    df = sweep(cfg, grid, per_tile=a.samples)
    d = _outdir(cfg, "sweep")
    df.to_csv(d / "sweep.csv", index=False)
    import pandas as pd

    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(df.drop(columns=[c for c in ("warnings",) if c in df]).to_string(index=False, float_format="%.3g"))
    if len(grid) == 1 and "error" not in df:
        x = next(iter(grid))
        if all(isinstance(v, (int, float)) for v in df[x]):
            plot_sweep(df, x).savefig(d / "sweep.png", dpi=130, bbox_inches="tight")
    print(f"\nSaved to {d}")
    return 0


def optimize_main(argv=None):
    ap = argparse.ArgumentParser(description="Search designs against hard requirements (configs/optimize/*.yaml).")
    ap.add_argument("study", help="study YAML: base config, search space, constraints, objective")
    ap.add_argument("--samples", type=int, default=None, help="override the study's first-round sample count")
    ap.add_argument("--workers", type=int, default=1, help="parallel processes (try your CPU core count)")
    ap.add_argument("--top", type=int, default=5, help="best feasible designs to save as configs")
    ap.add_argument("--verify", type=int, default=0, help="closed-loop check (move across a tile edge) for the top N")
    a = ap.parse_args(argv)

    import numpy as np
    import pandas as pd
    import yaml

    from .config import with_changes
    from .optimize import run_study
    from .plotting import plot_pareto

    study_path = Path(a.study)
    study = yaml.safe_load(study_path.read_text(encoding="utf-8"))
    if a.samples:
        study["samples"] = a.samples
    base = Path(study["base"])
    if not base.is_absolute() and not base.exists():
        base = study_path.parent / base
    cfg = load_config(base)
    cfg["name"] = study.get("name", study_path.stem)
    df = run_study(cfg, study, workers=a.workers)
    d = _outdir(cfg, "optimize")
    (d / "study.yaml").write_text(yaml.safe_dump(study, sort_keys=False), encoding="utf-8")
    df.to_csv(d / "all_designs.csv", index=False)
    knobs = [k for k in study["space"]]
    obj = study["objective"]
    feas = df[df.feasible.astype(bool)]
    show = knobs + [c for c in [obj] + list(study.get("pareto", [])) + list(study.get("constraints", {}))
                    if c in df and c not in knobs]
    show = list(dict.fromkeys(show))
    lines = [f"Study {study_path.name}: {len(df)} designs, {len(feas)} meet every requirement.", ""]
    if len(feas):
        lines.append(f"Best {min(len(feas), 10)} by {obj} (pareto = no other design is better on all of "
                     f"{study.get('pareto', [obj])}):")
        with pd.option_context("display.width", 250, "display.max_columns", 40):
            lines.append(feas.head(10)[show + ["pareto"]].to_string(index=False, float_format="%.3g"))
    else:
        lines.append("No design met every requirement. Closest misses:")
        near = df.sort_values("miss_score").head(5)
        with pd.option_context("display.width", 250, "display.max_columns", 40):
            lines.append(near[knobs + ["miss_score", "violations"]].to_string(index=False, float_format="%.3g"))
    for i, (_, r) in enumerate(feas.head(a.top).iterrows(), 1):
        cand = with_changes(cfg, {k: (r[k].item() if hasattr(r[k], "item") else r[k]) for k in knobs})
        cand["name"] = f"{cfg['name']}_candidate{i}"
        save_config(cand, d / f"candidate{i}.yaml")
    if a.verify and len(feas):
        from .dynamics import simulate
        from .control import Trajectory

        lines += ["", "Closed-loop check (hover, then move across a tile edge):"]
        for i in range(1, min(a.verify, len(feas), a.top) + 1):
            s = build_system(load_config(d / f"candidate{i}.yaml"))
            c0, c1 = s.grid.tile_center(0), s.grid.tile_center(1 if s.grid.cols > 1 else 0)
            res = simulate(s, Trajectory.move(np.r_[c0, s.gap], np.r_[c1, s.gap], 0.2, 0.8), duration=1.5)
            lines.append(f"  candidate{i}: {res.summary()}")
    pc = study.get("pareto", [obj])
    if len(pc) >= 2 and all(c in df for c in pc[:2]):
        plot_pareto(df, pc[0], pc[1]).savefig(d / "tradeoff.png", dpi=130, bbox_inches="tight")
    text = "\n".join(lines)
    _write(d, "ranked.txt", text)
    print(text)
    print(f"\nSaved to {d}  (candidate*.yaml are ready for run_design.py --tolerances and run_simulation.py)")
    return 0


def simulate_main(argv=None):
    ap = argparse.ArgumentParser(description="Closed-loop simulation: hover, or move to a point.")
    ap.add_argument("config")
    ap.add_argument("--start", default=None, help="x,y in mm (default: centre of tile 0)")
    ap.add_argument("--to", default=None, help="x,y in mm to move to (default: hover in place)")
    ap.add_argument("--to-tile", type=int, default=None,
                    help="tile index to travel to; the route is found tile by tile (routing.py, Kruhn 2010)")
    ap.add_argument("--move-time", type=float, default=0.8, help="seconds for the move (per tile hop with --to-tile)")
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--central", action="store_true", help="one central controller instead of tiles")
    a = ap.parse_args(argv)

    import numpy as np

    from .control import Trajectory
    from .plotting import plot_simulation

    cfg = load_config(a.config)
    system = build_system(cfg)
    gap = system.gap
    start = (np.array([float(v) for v in a.start.split(",")]) * 1e-3 if a.start
             else system.grid.tile_center(0))
    p0 = np.r_[start, gap]
    if a.to_tile is not None:
        from .routing import route, route_trajectory

        rows, cols = system.grid.rows, system.grid.cols
        tiles = route(rows, cols, system.grid.tile_at(start), a.to_tile)
        print(f"Route: tiles {tiles}")
        traj = route_trajectory(system, tiles, a.move_time)
        p0 = traj.wp[0][1]
        duration = a.duration or (0.2 + a.move_time * (len(tiles) - 1) + 0.5)
    elif a.to:
        p1 = np.r_[np.array([float(v) for v in a.to.split(",")]) * 1e-3, gap]
        traj = Trajectory.move(p0, p1, 0.2, a.move_time)
        duration = a.duration or (0.2 + a.move_time + 0.5)
    else:
        traj = Trajectory.hold(p0)
        duration = a.duration
    from .dynamics import simulate

    res = simulate(system, traj, duration=duration, decentralized=not a.central)
    print(res.summary())
    d = _outdir(cfg, "sim")
    _write(d, "summary.txt", res.summary())
    plot_simulation(res).savefig(d / "simulation.png", dpi=130, bbox_inches="tight")
    print(f"Saved to {d}")
    return 0


if __name__ == "__main__":
    sys.exit(design_main())

"""Design optimisation: search many designs, keep the ones that meet every requirement,
rank them, and show the trade-offs.

A study is one YAML file (see ``configs/optimize/``):

    base: configs/baseline.yaml          # everything not searched comes from here
    samples: 48                          # designs in the first round (Latin hypercube)
    refine_rounds: 1                     # extra rounds sampled around the best designs
    objective: hover_power_W_mean        # minimised; any key of the design summary
    pareto: [hover_power_W_mean, cost_usd_table]
    constraints:                         # hard requirements; a design must meet all of them
      lift_margin_worst: ">= 1.5"
      hover_coil_temp_C_worst: "<= 80"
    space:
      operating.gap_mm: [2, 5]                          # continuous range
      coil.params.awg: {int: [24, 30]}                  # whole numbers
      tile.layout: {choice: [square, offset]}           # pick one of
      coil.params.outer_diameter_mm: {ratio_of: tile.params.pitch_mm, range: [0.7, 0.96]}

``ratio_of`` keeps dependent sizes buildable (a coil never wider than its pitch).
Every design is scored with the standard design report (metrics.evaluate_design), so the
numbers are the same ones ``run_design.py`` prints.
"""

from __future__ import annotations

import operator
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import qmc

from .config import with_changes
from .metrics import evaluate_design
from .system import build_system

OPS = {">=": operator.ge, "<=": operator.le, ">": operator.gt, "<": operator.lt, "==": operator.eq}


def _kind(spec):
    if isinstance(spec, dict):
        return next(k for k in ("int", "choice", "ratio_of") if k in spec)
    return "float"


def sample(space: dict, n: int, seed: int = 0, around: dict | None = None, shrink: float = 0.25) -> list[dict]:
    """``n`` designs spread evenly over the space (Latin hypercube). With ``around`` (a
    previous design), numeric ranges shrink to +/- ``shrink`` of their width around it."""
    keys = list(space)
    u = qmc.LatinHypercube(d=len(keys), seed=seed).random(n)
    out = []
    for row in u:
        d = {}
        for k, x in zip(keys, row):
            spec, kind = space[k], _kind(space[k])
            if kind == "choice":
                opts = spec["choice"]
                d[k] = around[k] if around and x < 0.5 else opts[min(int(x * len(opts)), len(opts) - 1)]
                continue
            lo, hi = (spec["range"] if kind == "ratio_of" else spec["int"] if kind == "int" else spec)
            if around is not None:
                c, w = around[k] if kind != "ratio_of" else around[f"{k}#ratio"], (hi - lo) * shrink
                lo, hi = max(lo, c - w), min(hi, c + w)
            v = lo + x * (hi - lo)
            if kind == "int":
                d[k] = int(np.clip(np.floor(lo + x * (hi - lo + 1)), lo, hi))
            elif kind == "ratio_of":
                d[f"{k}#ratio"] = v
            else:
                d[k] = float(v)
        for k in keys:  # dependent sizes last, once what they depend on is known
            if _kind(space[k]) == "ratio_of":
                d[k] = d[f"{k}#ratio"] * float(d.get(space[k]["ratio_of"], np.nan))
        out.append(d)
    return out


def violations(summary: dict, constraints: dict) -> tuple[list[str], float]:
    """(what fails, how far off in total). The score adds each miss relative to its
    limit, so 'nearly there' designs rank ahead of 'far off' ones."""
    bad, score = [], 0.0
    for key, rule in constraints.items():
        op, val = rule.split()[0], float(rule.split()[1])
        v = summary.get(key)
        if v is None or not np.isfinite(v):
            bad.append(f"{key} {'missing' if v is None else v}")
            score += 10.0
        elif not OPS[op](v, val):
            bad.append(f"{key} {v:.3g} not {rule}")
            score += abs(v - val) / max(abs(val), 1e-9)
    return bad, score


def _evaluate(args) -> dict:
    cfg, design, per_tile, constraints = args
    row = dict(design)
    try:
        system = build_system(with_changes(cfg, {k: v for k, v in design.items() if "#" not in k}))
        geom = [w for w in system.coil.notes + system.check_geometry() if w.startswith("WARNING")]
        if geom:  # not buildable: don't waste time scoring it
            row.update(feasible=False, violations=" | ".join(geom), miss_score=100.0)
            return row
        rep = evaluate_design(system, per_tile=per_tile, gaps_mm=[system.gap * 1e3])
        row.update({k: v for k, v in rep.summary.items() if isinstance(v, (int, float))})
        bad, score = violations(rep.summary, constraints)
        row.update(feasible=not bad, violations=" | ".join(bad), miss_score=score)
    except Exception as e:  # one broken design must not stop the study
        row.update(feasible=False, violations=f"error: {type(e).__name__}: {e}", miss_score=1000.0)
    return row


def evaluate_all(cfg, designs, per_tile, constraints, workers: int = 1) -> pd.DataFrame:
    jobs = [(cfg, d, per_tile, constraints) for d in designs]
    if workers > 1:
        with ProcessPoolExecutor(workers) as ex:
            rows = list(ex.map(_evaluate, jobs))
    else:
        rows = [_evaluate(j) for j in jobs]
    return pd.DataFrame(rows)


def pareto_front(df: pd.DataFrame, cols: list[str]) -> pd.Series:
    """True for designs no other design beats on every column (all minimised)."""
    v = df[cols].to_numpy(float)
    keep = np.ones(len(v), bool)
    for i in range(len(v)):
        dominated = np.all(v <= v[i], axis=1) & np.any(v < v[i], axis=1)
        keep[i] = not dominated.any()
    return pd.Series(keep, index=df.index)


def run_study(cfg: dict, study: dict, workers: int = 1, progress=print) -> pd.DataFrame:
    space, cons = study["space"], study.get("constraints", {})
    obj, per_tile = study["objective"], int(study.get("per_tile", 3))
    seed, n = int(study.get("seed", 0)), int(study["samples"])
    progress(f"round 1: {n} designs")
    df = evaluate_all(cfg, sample(space, n, seed), per_tile, cons, workers).assign(round=1)
    for r in range(int(study.get("refine_rounds", 0))):
        feas = df.feasible.astype(bool)
        best = df[feas].sort_values(obj).head(3) if feas.any() else df.sort_values("miss_score").head(3)
        per = max(2, n // (2 * len(best)))
        designs = [d for i, (_, b) in enumerate(best.iterrows())
                   for d in sample(space, per, seed + 100 * (r + 1) + i, around=b.to_dict())]
        progress(f"round {r + 2}: {len(designs)} designs around the best {len(best)}")
        df = pd.concat([df, evaluate_all(cfg, designs, per_tile, cons, workers).assign(round=r + 2)], ignore_index=True)
    feas = df.feasible.astype(bool)
    df["rank"] = np.nan
    df.loc[feas, "rank"] = df.loc[feas, obj].rank(method="first")
    df["pareto"] = False
    pc = study.get("pareto", [obj])
    if feas.any() and all(c in df for c in pc):
        df.loc[feas, "pareto"] = pareto_front(df[feas], pc)
    return df.sort_values(["feasible", "rank"], ascending=[False, True]).reset_index(drop=True)

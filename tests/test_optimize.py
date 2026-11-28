"""Design-optimisation workflow checks (optimize.py, cost in metrics.py)."""

from pathlib import Path

import numpy as np
import pandas as pd

from maglev_sim import build_system
from maglev_sim.config import load_config, with_changes
from maglev_sim.metrics import table_cost
from maglev_sim.optimize import pareto_front, run_study, sample, violations

ROOT = Path(__file__).resolve().parents[1]
QUICK = ROOT / "configs" / "examples" / "single_tile_quick.yaml"
SPACE = {
    "operating.gap_mm": [2, 5],
    "coil.params.awg": {"int": [24, 30]},
    "tile.layout": {"choice": ["square", "offset"]},
    "tile.params.pitch_mm": [20, 30],
    "coil.params.outer_diameter_mm": {"ratio_of": "tile.params.pitch_mm", "range": [0.7, 0.9]},
}


def test_sample_respects_every_kind_of_range():
    ds = sample(SPACE, 40, seed=1)
    assert len(ds) == 40
    for d in ds:
        assert 2 <= d["operating.gap_mm"] <= 5
        assert isinstance(d["coil.params.awg"], int) and 24 <= d["coil.params.awg"] <= 30
        assert d["tile.layout"] in ("square", "offset")
        r = d["coil.params.outer_diameter_mm"] / d["tile.params.pitch_mm"]
        assert 0.7 - 1e-9 <= r <= 0.9 + 1e-9
    assert {d["tile.layout"] for d in ds} == {"square", "offset"}
    assert len({d["coil.params.awg"] for d in ds}) >= 5  # spread over the range


def test_refine_samples_stay_near_the_design():
    centre = sample(SPACE, 1, seed=2)[0]
    for d in sample(SPACE, 20, seed=3, around=centre, shrink=0.1):
        assert abs(d["operating.gap_mm"] - centre["operating.gap_mm"]) <= 0.1 * 3 + 1e-9


def test_violations_score_grows_with_the_miss():
    cons = {"lift_margin_worst": ">= 1.5", "cost_usd_table": "<= 500"}
    assert violations({"lift_margin_worst": 2.0, "cost_usd_table": 300}, cons) == ([], 0.0)
    bad1, s1 = violations({"lift_margin_worst": 1.4, "cost_usd_table": 300}, cons)
    bad2, s2 = violations({"lift_margin_worst": 0.5, "cost_usd_table": 600}, cons)
    assert len(bad1) == 1 and len(bad2) == 2 and 0 < s1 < s2


def test_pareto_front():
    df = pd.DataFrame({"a": [1, 2, 3, 2], "b": [3, 2, 1, 3]})
    assert pareto_front(df, ["a", "b"]).tolist() == [True, True, True, False]


def test_cooling_costs_money():
    cfg = load_config(QUICK)
    still = table_cost(build_system(with_changes(cfg, {"thermal.h_conv_W_m2K": 12})), 10.0)
    fan = table_cost(build_system(with_changes(cfg, {"thermal.h_conv_W_m2K": 40})), 10.0)
    assert fan["cost_usd_table"] - still["cost_usd_table"] == 9 * 8.0


def test_small_study_runs_end_to_end():
    cfg = load_config(QUICK)
    study = {"samples": 3, "refine_rounds": 1, "per_tile": 2, "objective": "hover_power_W_mean",
             "pareto": ["hover_power_W_mean", "cost_usd_table"],
             "constraints": {"lift_margin_worst": ">= 0.1"},
             "space": {"operating.gap_mm": [3, 5]}}
    df = run_study(cfg, study)
    assert len(df) >= 5 and {"feasible", "rank", "pareto", "miss_score", "cost_usd_table"} <= set(df.columns)
    feas = df[df.feasible.astype(bool)]
    assert feas.empty or np.isclose(feas["rank"].min(), 1)

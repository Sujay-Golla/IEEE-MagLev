"""Search for the best design that meets every requirement.

    python scripts/run_optimize.py configs/optimize/final_design.yaml --workers 4
    python scripts/run_optimize.py configs/optimize/final_design.yaml --samples 12   # quick try

See docs/design_selection_plan.md for how this fits into picking the final design.
"""
import sys

from maglev_sim.cli import optimize_main

if __name__ == "__main__":  # needed on Windows for --workers > 1
    sys.exit(optimize_main())

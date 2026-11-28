# How we pick the final design

A step-by-step plan for choosing the mover, coils, tiles and cooling we will build, using this repo.
Each stage ends in something concrete (a file, a number, a decision) so we always know where we are.

**Timeline:** about 8 weeks, from late November to a design freeze in late January, leaving
February to April for building the 3×3 table.

## What "the design" is

The search decides these. Everything else (sensors, microcontroller, tile link) is chosen by the
electronics and control subteams in parallel.

| Decision | Config key(s) |
|---|---|
| Mover magnets: type, size, spacing, grade | `mover.*` |
| Coil: diameter, height, wire gauge, turns | `coil.*` |
| Coils per tile and their spacing (sets tile size) | `tile.params.n`, `tile.params.pitch_mm` |
| Air gap, including any cover plate | `operating.gap_mm` |
| Cooling: still air, aluminium heat-spreader plate, or fan | `thermal.h_conv_W_m2K` |
| Driver current limit and supply voltage | `electrical.*` |

## Stage 0: Agree on the requirements (week 1, whole team, 1 meeting)

The requirements are the `constraints:` in `configs/optimize/final_design.yaml`. A design that
fails any one of them is out, however good it looks otherwise. The current values:

| Requirement | Value | Why |
|---|---|---|
| floats everywhere on the table | `hover_ok_fraction >= 1.0` | no dead spots |
| lift margin | `>= 1.5×` weight | headroom for control and a small payload |
| hottest coil at continuous hover | `<= 80 °C` | enamel and PCB survive; hover is continuous |
| sideways acceleration | `>= 0.1 g` | it has to move |
| condition number | `<= 150` | can push in every controlled direction |
| table cost | `<= $500` | hard budget. The $200 target is read off the trade-off plot |

Also in this meeting: replace the guessed prices in the `cost:` section of `configs/baseline.yaml`
(or the defaults in `src/maglev_sim/config.py`) with real quotes for magnets, wire, H-bridges, MCU
and PCB. The cost ranking is only as good as those numbers.

**Done when:** the constraints and prices are committed, with the date in the commit message.

## Stage 1: Calibrate the model on the bench (weeks 1–3, magnetics subteam)

Heat decides most designs: the first study found that almost every design fails on coil
temperature in still air. So the most valuable number to measure is the cooling coefficient `h`.
Use the bench tests in `docs/validation.md`:

1. **Coil heating.** Wind one coil. Run it at 0.5, 1 and 1.5 A, log its temperature, and fit
   `thermal.h_conv_W_m2K`. Do it three ways: in still air, on an aluminium plate, and with a fan.
   These replace the guesses 12 / 25 / 40 in `cost.cooling_usd_per_tile` and in the study's
   `thermal.h_conv_W_m2K` choices.
2. **Force on a kitchen scale.** Put one coil and one magnet on a scale and measure force against
   current at 3–4 gaps. Compare with `lift_vs_gap` for a `disk` mover over a 1×1 layout.
3. **Resistance and fill factor.** Measure the coil's resistance and turn count. Update `fill_factor`
   if hand winding gives less than 0.55.

**Done when:** measured values are in the configs, and each measurement is within 20 % of the
model's prediction (or we know why it isn't), recorded in `docs/validation.md`.

## Stage 2: Broad search (weeks 3–5, anyone can run it)

```powershell
python scripts/run_optimize.py configs/optimize/final_design.yaml --workers 4 --verify 3
```

The search tries about 100 designs spread over the whole space, then refines around the best ones.
Everything lands in `results/final_design_optimize_<time>/`:

- `ranked.txt`: the designs that meet every requirement, best first. If none do, it lists the
  closest misses and what each one misses.
- `tradeoff.png`: power against cost. The red line is the set of designs where you can't
  improve one without worsening the other. Pick from the red line.
- `candidate1.yaml` … `candidate5.yaml`: the best designs as ordinary configs.
- `all_designs.csv`: every design and every number, for your own plots.

Run one study per mover family, because their parameters differ:

1. Copy `final_design.yaml` for each family (`cube_grid`, `halbach_2d`, `disk_grid`) and change the
   `mover.*` lines under `space:`.
2. Use the lit review to choose sensible ranges:
   - Kuijpers 2023: a light mover wants a small pole pitch, and the best magnet height grows
     with payload.
   - Jansen 2008: the magnet array must extend past the active coils.
3. If nothing passes, read the misses and change one thing: cooling, the gap range, or the
   coil size range. Don't loosen a requirement without the team agreeing.

**Done when:** 3–5 finalists, taken from the red line of one or more studies, with their YAML files
committed under `configs/finalists/`.

## Stage 3: Stress-test the finalists (weeks 5–7, all subteams)

Run each check on every finalist:

| Check | Command | Pass if |
|---|---|---|
| Full design report | `python scripts/run_design.py configs/finalists/X.yaml` | every verdict OK |
| Build tolerances | `... run_design.py configs/finalists/X.yaml --tolerances` | the required tolerances are ones we can hold (3D-printed jig about ±0.2 mm; hand-placed coils about ±0.5 mm) |
| Corner-to-corner move with tile control | `python scripts/run_simulation.py configs/finalists/X.yaml --to-tile 8` | no touchdown, max error < 1 mm |
| Cooling worse than measured | `python scripts/run_sweep.py configs/finalists/X.yaml --vary thermal.h_conv_W_m2K=<0.7×h>,<h>` | still under 80 °C at 0.7× the measured h |
| Slow tile link | set `handoff.link_delay_steps` to what the electronics subteam expects, then rerun the move | still no touchdown |
| Noisy sensor | set `simulation.sensor_noise_mm` to the Hall-sensor estimate, then rerun the move | mean coil power still OK |

**Done when:** a table of finalists × checks, with pass/fail and the key numbers, is in the Drive folder.

## Stage 4: Decide (week 7, 1 meeting)

Only finalists that passed every Stage 3 check go in. Score them on what the simulator can't decide:

| Criterion | Weight | Measured by |
|---|---|---|
| Cost against the $200 target | 3 | `cost_usd_table` |
| Heat margin | 3 | 80 °C minus `hover_coil_temp_C_worst` |
| Ease of building (coil count, winding effort, parts lead time) | 2 | team judgement |
| Tolerance difficulty | 2 | Stage 3 tolerance report |
| Control robustness (link delay, sensor noise) | 2 | Stage 3 simulations |

The highest total wins. Record the choice and the runner-up, with reasons, in the decision log.
Freeze the winner as `configs/final.yaml` and tag the commit (`git tag design-freeze`).

## Stage 5: One tile first (weeks 8–12, before building nine)

1. Build one tile and the mover from `configs/final.yaml`.
2. Measure lift against current, coil temperature at hover, and the gap.
3. Compare with `run_design.py` on the same config.
4. If any number is more than 20 % off, recalibrate (Stage 1) and rerun Stage 2 for that design
   family before ordering parts for the other eight tiles. That takes about a day of computer time.

## First run of the study (22 Nov 2026, guessed prices and cooling)

96 designs, and **1 met every requirement**: 8.4 mm cubes at 16.9 mm pitch, 4×4 coils at 27 mm pitch,
25 mm wide × 8 mm tall coils of AWG 25, 2.5 mm gap, heat-spreader plate (h = 25).

| Number | Value |
|---|---|
| mean hover power | 2.9 W |
| hottest coil | 78 °C (limit 80) |
| lift margin | 3.1× |
| table cost | $395 |
| move across a tile edge | 0.38 mm max error |

During the move it hit the 3 A limit in 37 control steps, so check that in Stage 3.

What this tells us:
- The search space is right, but the requirements are tight: heat is binding.
- Under guessed prices, nothing reached the $200 target.

Rerun after Stage 0 and Stage 1; don't build from this result.

## What the literature replications told us

- **The method reproduces published systems.** Jansen 2008 hover power within 2 %. Berkelman 2013
  coil resistance, height range and pitch range match. Kuijpers 2023 scaling trends match. Details
  are in `docs/validation.md`.
- **Heat is the limit everywhere.** Berkelman capped currents to protect coils, Jansen and Kuijpers
  used water cooling. Our search shows the same, so Stage 1's cooling measurement matters most.
- **Routing between tiles is solved.** `routing.py` is Kruhn's neighbour-only rule. The simulator
  already moves the mover tile to tile with it, so routing needs no further design work.
- **Big-mover techniques** (herringbone racetrack coils, Halbach arrays turned 45°) are available
  in the toolkit. They pay off for movers much larger than ours, so treat them as an option for a
  second study, not the default.

# Validation: how we know the numbers are sensible

Simulation results are only as good as their checks. Here is what has been checked so far and
what still needs checking against hardware.

## Automated checks (`python -m pytest`)

| Check | Result |
|---|---|
| Force and torque on the mover from one coil vs Magpylib's **independent** `getFT` solver (force on the magnet, meshed) | agree within ~0.1 % (test tolerance 1–2 %) |
| Force is linear in current (wrench = K·I) | exact |
| Disk centred over a coil: no sideways force or torque (symmetry) | exact |
| Force falls with gap | yes |
| Batched and single-pose K identical | exact |
| Fast field-grid model vs exact model (random poses incl. yaw) | < 2 % (typically 0.4 %) |
| Halbach builders put the strong side towards the coils | bottom/top field ratio > 1.5 |
| Allocation hits the wanted wrench, respects the current limit, consistent with max-lift LP | yes |
| Handoff: currents repeat every coil pitch, so crossing a tile edge looks the same as crossing a coil boundary inside a tile | exact |
| Closed loop: hover + small move without touchdown, final error < 0.2 mm | yes |
| Every config in `configs/` loads and builds | yes |

## Literature ballpark: Berkelman & Dzadovsky 2013 (paper 1)

`configs/examples/berkelman_like.yaml` approximates their setup from the numbers in our lit review:
250 g platform, two disk magnets, 16 coils at 35 mm pitch, ~9 Ω coils, 3 A limit, ~25 mm
levitation range. **Coil and magnet dimensions are our guesses**, so only the order of magnitude
is comparable.

Our model of that setup gives (1×1 tile, all 16 coils active, 5-axis control, 3 A limit, 36 V supply),
at the table centre:

| Gap | Max lift / weight | Peak hover current | Hover power |
|---|---|---|---|
| 5 mm | 3.5× | 1.1 A | 93 W |
| 10 mm | 3.0× | 1.5 A | 119 W |
| 15 mm | 2.3× | 1.9 A | 181 W |
| 20 mm | 1.7× | 2.5 A | 285 W |
| 25 mm | 1.25× | 3.0 A (at the limit) | 462 W |

Coils come out at ~10.8 Ω. This matches the paper's picture: a 250 g platform can be levitated with
~9 Ω coils over a ~25 mm height range, reaching the 3 A limit near the top of that range, and
heating is the limit (hundreds of watts).
Rerun with `python scripts/run_design.py configs/examples/berkelman_like.yaml`.

## Paper replications (all four lit-review papers)

Each paper has a script in `scripts/` and, where it describes hardware, an exact config in
`configs/papers/`. Results go to `results/<paper>_<time>/summary.md`.

| Paper | What we reproduce | Matches | Doesn't match (and why) |
|---|---|---|---|
| **Jansen 2008** (`replicate_jansen2008.py`) | Table II, topology 1: herringbone racetrack coils at 45° under an 11×11-pole Halbach array, 6-DOF min-power allocation with first-harmonic commutation | mass 7.95 kg; mean hover loss **49 W vs 50 W**; with 10 m/s² **247 W vs 278 W** | loss spread wider (24–80 vs 41–69 W): their edge window isn't published. Force ripple 10–20× theirs: higher field harmonics our round-ended coils don't cancel (torque ripple drops to their level with an infinite array, so edges explain the torque part) |
| **Berkelman 2013** (`replicate_berkelman2013.py`) | their exact coils (1000 turns, 12.5/25 × 30 mm), 37.5 mm disks, 250 g platform, 3 A limit | coil **8.9 Ω vs ~9 Ω**; height range **25 mm vs ~25 mm**; x-y range **≥ 80 × 80 mm**; pitch **±15° vs ±15°** (magnets touch the coils beyond that) | roll ±60° vs ±40° (theirs is capped by coil heating, ours is the static 3 A limit). Single-coil peaks read off their 3D Fig. 5 don't match (Fz 4.6 vs 1.5 N); our forces agree with Magpylib's independent solver within 2 %, so we suspect the plot's axis reference |
| **Kuijpers 2023** (`replicate_kuijpers2023.py`) | one racetrack coil under a 45° Halbach array, first-harmonic model, levitation power minimised over magnet ratio, magnet height and bundle width for 2–20 kg and 20–60 mm pole pitch | bundle width **0.65 vs 0.642 τn**; magnet ratio 0.57–0.66 vs 0.63–0.67; optimal magnet height **grows with payload, 5.9 → 14.8 mm vs ~4 → 16 mm**; best pole pitch for 10/25/50 kg/m² **25/35/50 vs 30/40/50 mm** (5 mm grid); scale invariance across 7×7/9×9/11×11 | absolute watts depend on copper fill and gap (not published); we use continuous magnet mass, so no saw-tooth |
| **Kruhn 2010** (`replicate_kruhn2010.py`) | cellular-automaton routing (my distance = min of neighbours + 1) on our tile grid | every start reaches every destination on 3×3, 5×5 and an irregular table; adding tiles needs no reprogramming; oncoming movers reroute with the penalty; **plus** a levitating mover follows the routed path 0→1→2→5→8 with tile control (max error 0.45 mm, 4 handoffs) | the paper has no numbers to compare |

What the replications mean for us: the force model, current allocation and coil-switching method
reproduce published systems to within about 10 % where the papers give enough detail. The
remaining gaps come from details the papers leave out, not from the toolkit.

## Still to validate with hardware (suggested first bench tests)

1. **One coil + one magnet on a kitchen scale**: measure the force vs current at 3–4 gaps and
   compare with `lift_vs_gap` for a `disk` mover over a 1×1 layout with your real coil dimensions.
   Cheapest, most valuable check.
2. **Coil heating**: run one coil at 0.5/1/1.5 A, log temperature with a thermocouple, and fit
   `thermal.h_conv_W_m2K` (our default 12 W/m²K, natural convection, is probably pessimistic once
   coils sit on a PCB or aluminium plate).
3. **Coil resistance and inductance** with a multimeter / LCR meter vs the `describe()` numbers.
4. **Hall sensor reading** of the mover field at known offsets (for the future `sensing.py`).

Record results in `docs/validation.md` with date, setup photo and the config used.

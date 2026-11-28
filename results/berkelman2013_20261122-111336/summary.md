# Berkelman & Dzadovsky 2013 - replication with maglev-sim

| Quantity | Paper | maglev-sim |
|---|---|---|
| coil resistance | ~9 ohm | 8.93 ohm |
| platform mass | ~250 g | 250 g |
| single coil peak Fz_N at 2 A | ~1.5 | 4.64 |
| single coil peak Fx_N at 2 A | ~2.3 | 2.83 |
| single coil peak Ty_Ncm at 2 A | ~10.0 | 2.14 |
| x by y range (best height, 10 mm) | 80 x 80 mm | 90 x 100 mm |
| height range with hover possible | ~25 mm | 25 mm (10-35 mm centre height) |
| roll range at centre, 20 mm | +/-40 deg | +/-60.0 deg |
| pitch range at centre, 20 mm | +/-15 deg | +/-15.0 deg |

Per height (lines through the array centre, 5 mm grid, 3 A limit, 6 axes controlled):

 height_mm  x_span_mm  y_span_mm  feasible_fraction
     10.00      90.00     100.00               0.62
     12.50      80.00     100.00               0.58
     15.00      80.00     100.00               0.56
     17.50      80.00     100.00               0.54
     20.00      70.00     100.00               0.54
     22.50      70.00     100.00               0.54
     25.00      70.00     100.00               0.52
     27.50      70.00     100.00               0.51
     30.00      70.00     100.00               0.47
     32.50      60.00      90.00               0.37
     35.00      50.00      80.00               0.28
     37.50      40.00       0.00               0.08
     40.00      20.00       0.00               0.01

The paper's ranges were demonstrated in closed loop and capped by coil heating; ours are what the 3 A limit allows statically, so ours should be equal or larger. Magnet polarities are not given in the paper (we assume both N-up). Rotations count only if no magnet touches the coil tops.

Single-coil check: our coil-magnet forces agree with Magpylib's independent getFT solver within ~2 % (tests/test_physics.py and a spot check at x = 20 mm, z = 20 mm). The Fig. 5 peaks are read off a 3D surface plot whose axis origin is unclear (the plot's Z axis spans 5-20 mm while the text says magnet centre 10-30 mm), so treat that row as unresolved rather than a model error.
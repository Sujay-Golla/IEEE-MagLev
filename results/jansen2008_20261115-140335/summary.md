# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 300 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 24-33 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 57.2 | 1.14 |
| lev: ohmic loss min (W) | 41.4 | 37.7 | 0.91 |
| lev: ohmic loss max (W) | 69 | 84.8 | 1.23 |
| lev: Fx rms ripple (N) | 0.049 | 0.972 | 19.84 |
| lev: Fy rms ripple (N) | 0.076 | 0.197 | 2.59 |
| lev: Fz rms ripple (N) | 0.08 | 1.01 | 12.65 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.0113 | 0.75 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0249 | 1.78 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.0142 | 1.29 |
| acc: ohmic loss mean (W) | 278 | 302 | 1.08 |
| acc: ohmic loss min (W) | 217 | 171 | 0.79 |
| acc: ohmic loss max (W) | 588 | 432 | 0.74 |
| acc: Fx rms ripple (N) | 0.106 | 1.71 | 16.13 |
| acc: Fy rms ripple (N) | 0.218 | 0.535 | 2.45 |
| acc: Fz rms ripple (N) | 0.157 | 1.79 | 11.37 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0398 | 1.37 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.0516 | 1.72 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.0374 | 1.33 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 2.536 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9679 |
| peak Bz at coil top (T) | 0.8123 |
| lev: mean loss with perfect model (W) | 55.96 |
| acc: mean loss with perfect model (W) | 298.2 |
| lev: mean force error, mean over positions (N) Fz | 0.6048 |
| acc: peak coil current (A) | 6.568 |
| coils with any weight | 26-35 |
| coils fully on | 16-24 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
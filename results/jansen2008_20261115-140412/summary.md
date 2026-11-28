# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 300 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 16-24 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 75.8 | 1.52 |
| lev: ohmic loss min (W) | 41.4 | 39.8 | 0.96 |
| lev: ohmic loss max (W) | 69 | 147 | 2.13 |
| lev: Fx rms ripple (N) | 0.049 | 0.918 | 18.74 |
| lev: Fy rms ripple (N) | 0.076 | 0.128 | 1.69 |
| lev: Fz rms ripple (N) | 0.08 | 0.979 | 12.23 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.0113 | 0.75 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0213 | 1.52 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.0109 | 0.99 |
| acc: ohmic loss mean (W) | 278 | 391 | 1.41 |
| acc: ohmic loss min (W) | 217 | 231 | 1.06 |
| acc: ohmic loss max (W) | 588 | 777 | 1.32 |
| acc: Fx rms ripple (N) | 0.106 | 1.68 | 15.89 |
| acc: Fy rms ripple (N) | 0.218 | 0.455 | 2.09 |
| acc: Fz rms ripple (N) | 0.157 | 1.81 | 11.50 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0372 | 1.28 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.05 | 1.67 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.032 | 1.14 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 2.536 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9679 |
| peak Bz at coil top (T) | 0.8123 |
| lev: mean loss with perfect model (W) | 73.98 |
| acc: mean loss with perfect model (W) | 385.6 |
| lev: mean force error, mean over positions (N) Fz | 0.5985 |
| acc: peak coil current (A) | 10.27 |
| coils with any weight | 24-24 |
| coils fully on | 15-22 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
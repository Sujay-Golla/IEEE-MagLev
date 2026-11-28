# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 300 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 15-22 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 76.6 | 1.53 |
| lev: ohmic loss min (W) | 41.4 | 40.6 | 0.98 |
| lev: ohmic loss max (W) | 69 | 139 | 2.01 |
| lev: Fx rms ripple (N) | 0.049 | 0.922 | 18.82 |
| lev: Fy rms ripple (N) | 0.076 | 0.149 | 1.95 |
| lev: Fz rms ripple (N) | 0.08 | 0.992 | 12.39 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.0103 | 0.69 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0213 | 1.52 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.01 | 0.91 |
| acc: ohmic loss mean (W) | 278 | 395 | 1.42 |
| acc: ohmic loss min (W) | 217 | 232 | 1.07 |
| acc: ohmic loss max (W) | 588 | 720 | 1.23 |
| acc: Fx rms ripple (N) | 0.106 | 1.68 | 15.89 |
| acc: Fy rms ripple (N) | 0.218 | 0.476 | 2.18 |
| acc: Fz rms ripple (N) | 0.157 | 1.8 | 11.49 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0318 | 1.10 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.0461 | 1.54 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.0303 | 1.08 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 2.536 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9679 |
| peak Bz at coil top (T) | 0.8123 |
| lev: mean loss with perfect model (W) | 74.68 |
| acc: mean loss with perfect model (W) | 389.5 |
| lev: mean force error, mean over positions (N) Fz | 0.6176 |
| acc: peak coil current (A) | 10.42 |
| coils with any weight | 24-33 |
| coils fully on | 13-20 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
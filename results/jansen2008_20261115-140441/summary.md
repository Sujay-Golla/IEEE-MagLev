# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 300 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 15-20 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 92.6 | 1.85 |
| lev: ohmic loss min (W) | 41.4 | 52.3 | 1.26 |
| lev: ohmic loss max (W) | 69 | 151 | 2.18 |
| lev: Fx rms ripple (N) | 0.049 | 0.933 | 19.04 |
| lev: Fy rms ripple (N) | 0.076 | 0.226 | 2.98 |
| lev: Fz rms ripple (N) | 0.08 | 1.02 | 12.80 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.00909 | 0.61 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0215 | 1.54 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.00942 | 0.86 |
| acc: ohmic loss mean (W) | 278 | 491 | 1.76 |
| acc: ohmic loss min (W) | 217 | 249 | 1.15 |
| acc: ohmic loss max (W) | 588 | 1.03e+03 | 1.75 |
| acc: Fx rms ripple (N) | 0.106 | 1.69 | 15.93 |
| acc: Fy rms ripple (N) | 0.218 | 0.572 | 2.62 |
| acc: Fz rms ripple (N) | 0.157 | 1.82 | 11.61 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0251 | 0.87 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.0397 | 1.32 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.031 | 1.11 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 2.536 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9679 |
| peak Bz at coil top (T) | 0.8123 |
| lev: mean loss with perfect model (W) | 90.33 |
| acc: mean loss with perfect model (W) | 483.6 |
| lev: mean force error, mean over positions (N) Fz | 0.6338 |
| acc: peak coil current (A) | 13.93 |
| coils with any weight | 15-22 |
| coils fully on | 13-20 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
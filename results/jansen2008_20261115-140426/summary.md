# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 300 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 24-24 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 59.1 | 1.18 |
| lev: ohmic loss min (W) | 41.4 | 37.9 | 0.91 |
| lev: ohmic loss max (W) | 69 | 84.2 | 1.22 |
| lev: Fx rms ripple (N) | 0.049 | 0.953 | 19.45 |
| lev: Fy rms ripple (N) | 0.076 | 0.144 | 1.90 |
| lev: Fz rms ripple (N) | 0.08 | 1 | 12.56 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.011 | 0.73 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0246 | 1.76 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.0124 | 1.13 |
| acc: ohmic loss mean (W) | 278 | 307 | 1.11 |
| acc: ohmic loss min (W) | 217 | 183 | 0.84 |
| acc: ohmic loss max (W) | 588 | 425 | 0.72 |
| acc: Fx rms ripple (N) | 0.106 | 1.7 | 16.01 |
| acc: Fy rms ripple (N) | 0.218 | 0.491 | 2.25 |
| acc: Fz rms ripple (N) | 0.157 | 1.79 | 11.41 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0375 | 1.29 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.0493 | 1.64 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.0349 | 1.25 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 2.536 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9679 |
| peak Bz at coil top (T) | 0.8123 |
| lev: mean loss with perfect model (W) | 57.81 |
| acc: mean loss with perfect model (W) | 304 |
| lev: mean force error, mean over positions (N) Fz | 0.5828 |
| acc: peak coil current (A) | 6.462 |
| coils with any weight | 26-35 |
| coils fully on | 15-22 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
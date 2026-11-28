# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 300 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 26-35 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 50.9 | 1.02 |
| lev: ohmic loss min (W) | 41.4 | 25.3 | 0.61 |
| lev: ohmic loss max (W) | 69 | 80.4 | 1.17 |
| lev: Fx rms ripple (N) | 0.049 | 0.989 | 20.18 |
| lev: Fy rms ripple (N) | 0.076 | 0.255 | 3.36 |
| lev: Fz rms ripple (N) | 0.08 | 1.12 | 14.02 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.022 | 1.47 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0546 | 3.90 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.0215 | 1.95 |
| acc: ohmic loss mean (W) | 278 | 259 | 0.93 |
| acc: ohmic loss min (W) | 217 | 125 | 0.58 |
| acc: ohmic loss max (W) | 588 | 416 | 0.71 |
| acc: Fx rms ripple (N) | 0.106 | 1.72 | 16.27 |
| acc: Fy rms ripple (N) | 0.218 | 0.753 | 3.45 |
| acc: Fz rms ripple (N) | 0.157 | 1.82 | 11.58 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0632 | 2.18 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.0631 | 2.10 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.0874 | 3.12 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 2.536 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9605 |
| peak Bz at coil top (T) | 0.8117 |
| lev: mean loss with perfect model (W) | 50.03 |
| acc: mean loss with perfect model (W) | 257.3 |
| lev: mean force error, mean over positions (N) Fz | 0.2354 |
| acc: peak coil current (A) | 5.908 |
| coils with any weight | 28-35 |
| coils fully on | 24-33 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
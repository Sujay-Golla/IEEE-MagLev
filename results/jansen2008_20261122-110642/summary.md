# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 48 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 28-35 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 48.2 | 0.96 |
| lev: ohmic loss min (W) | 41.4 | 25.4 | 0.61 |
| lev: ohmic loss max (W) | 69 | 69 | 1.00 |
| lev: Fx rms ripple (N) | 0.049 | 1.48 | 30.25 |
| lev: Fy rms ripple (N) | 0.076 | 0.331 | 4.36 |
| lev: Fz rms ripple (N) | 0.08 | 0.228 | 2.85 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.0403 | 2.68 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0685 | 4.89 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.0264 | 2.40 |
| acc: ohmic loss mean (W) | 278 | 240 | 0.86 |
| acc: ohmic loss min (W) | 217 | 140 | 0.64 |
| acc: ohmic loss max (W) | 588 | 376 | 0.64 |
| acc: Fx rms ripple (N) | 0.106 | 2.43 | 22.91 |
| acc: Fy rms ripple (N) | 0.218 | 0.726 | 3.33 |
| acc: Fz rms ripple (N) | 0.157 | 1.07 | 6.79 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0846 | 2.92 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.0788 | 2.63 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.107 | 3.81 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 2.536 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9683 |
| peak Bz at coil top (T) | 0.8184 |
| lev: mean loss with perfect model (W) | 48.26 |
| acc: mean loss with perfect model (W) | 244.3 |
| lev: mean force error, mean over positions (N) Fz | -0.8145 |
| acc: peak coil current (A) | 5.585 |
| coils with any weight | 28-35 |
| coils fully on | 26-33 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
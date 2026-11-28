# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 675 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 26-35 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 48.9 | 0.98 |
| lev: ohmic loss min (W) | 41.4 | 24.3 | 0.59 |
| lev: ohmic loss max (W) | 69 | 80.3 | 1.16 |
| lev: Fx rms ripple (N) | 0.049 | 1.04 | 21.28 |
| lev: Fy rms ripple (N) | 0.076 | 0.27 | 3.56 |
| lev: Fz rms ripple (N) | 0.08 | 1.22 | 15.23 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.0279 | 1.86 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0603 | 4.31 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.0238 | 2.16 |
| acc: ohmic loss mean (W) | 278 | 247 | 0.89 |
| acc: ohmic loss min (W) | 217 | 122 | 0.56 |
| acc: ohmic loss max (W) | 588 | 405 | 0.69 |
| acc: Fx rms ripple (N) | 0.106 | 1.82 | 17.18 |
| acc: Fy rms ripple (N) | 0.218 | 0.819 | 3.76 |
| acc: Fz rms ripple (N) | 0.157 | 1.9 | 12.11 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0772 | 2.66 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.0723 | 2.41 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.0996 | 3.56 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 2.536 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9679 |
| peak Bz at coil top (T) | 0.8123 |
| lev: mean loss with perfect model (W) | 48.17 |
| acc: mean loss with perfect model (W) | 246 |
| lev: mean force error, mean over positions (N) Fz | 0.08209 |
| acc: peak coil current (A) | 5.808 |
| coils with any weight | 28-38 |
| coils fully on | 24-33 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
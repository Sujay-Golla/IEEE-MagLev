# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 300 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 24-33 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 37.8 | 0.76 |
| lev: ohmic loss min (W) | 41.4 | 19.6 | 0.47 |
| lev: ohmic loss max (W) | 69 | 56 | 0.81 |
| lev: Fx rms ripple (N) | 0.049 | 0.599 | 12.22 |
| lev: Fy rms ripple (N) | 0.076 | 0.182 | 2.39 |
| lev: Fz rms ripple (N) | 0.08 | 0.862 | 10.77 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.0339 | 2.26 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0318 | 2.27 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.0184 | 1.67 |
| acc: ohmic loss mean (W) | 278 | 194 | 0.70 |
| acc: ohmic loss min (W) | 217 | 95.7 | 0.44 |
| acc: ohmic loss max (W) | 588 | 272 | 0.46 |
| acc: Fx rms ripple (N) | 0.106 | 1.05 | 9.90 |
| acc: Fy rms ripple (N) | 0.218 | 0.725 | 3.33 |
| acc: Fz rms ripple (N) | 0.157 | 1.19 | 7.60 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0711 | 2.45 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.052 | 1.73 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.046 | 1.64 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 3.408 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9679 |
| peak Bz at coil top (T) | 0.8123 |
| lev: mean loss with perfect model (W) | 37.46 |
| acc: mean loss with perfect model (W) | 192.8 |
| lev: mean force error, mean over positions (N) Fz | 0.09469 |
| acc: peak coil current (A) | 4.391 |
| coils with any weight | 26-35 |
| coils fully on | 24-24 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
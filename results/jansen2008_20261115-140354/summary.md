# Jansen 2008 Table II (topology 1) - replication with maglev-sim

Config: `C:\Users\sujay\OneDrive\Documents\maglev_tiles\maglev-sim\configs\papers\jansen2008_topology1.yaml`  
Positions evaluated: 300 (one full stator repeat)

| Quantity | Paper | maglev-sim | ratio |
|---|---|---|---|
| active coils | 15-24 (4x6) | 26-35 (weight > 0.5) | |
| levitated mass (kg) | 7.95 | 7.95 | 1.00 |
| lev: ohmic loss mean (W) | 50 | 49.3 | 0.99 |
| lev: ohmic loss min (W) | 41.4 | 25.6 | 0.62 |
| lev: ohmic loss max (W) | 69 | 80.3 | 1.16 |
| lev: Fx rms ripple (N) | 0.049 | 1.01 | 20.65 |
| lev: Fy rms ripple (N) | 0.076 | 0.245 | 3.23 |
| lev: Fz rms ripple (N) | 0.08 | 1.16 | 14.54 |
| lev: Tx rms ripple (Nm) | 0.015 | 0.0209 | 1.39 |
| lev: Ty rms ripple (Nm) | 0.014 | 0.0501 | 3.58 |
| lev: Tz rms ripple (Nm) | 0.011 | 0.0215 | 1.95 |
| acc: ohmic loss mean (W) | 278 | 250 | 0.90 |
| acc: ohmic loss min (W) | 217 | 126 | 0.58 |
| acc: ohmic loss max (W) | 588 | 386 | 0.66 |
| acc: Fx rms ripple (N) | 0.106 | 1.75 | 16.51 |
| acc: Fy rms ripple (N) | 0.218 | 0.735 | 3.37 |
| acc: Fz rms ripple (N) | 0.157 | 1.83 | 11.66 |
| acc: Tx rms ripple (Nm) | 0.029 | 0.0654 | 2.26 |
| acc: Ty rms ripple (Nm) | 0.03 | 0.061 | 2.03 |
| acc: Tz rms ripple (Nm) | 0.028 | 0.084 | 3.00 |

## Other numbers

| Quantity | Value |
|---|---|
| coil resistance (ohm, 20 C) | 2.536 |
| turns | 211 |
| fill factor (assumed) | 0.5978 |
| first harmonic share of field | 0.9679 |
| peak Bz at coil top (T) | 0.8123 |
| lev: mean loss with perfect model (W) | 48.61 |
| acc: mean loss with perfect model (W) | 249.7 |
| lev: mean force error, mean over positions (N) Fz | 0.1941 |
| acc: peak coil current (A) | 5.45 |
| coils with any weight | 28-38 |
| coils fully on | 16-24 |

Ripple = rms over positions of (wrench actually produced - wrench wanted), with currents computed from the first-harmonic model as the paper's controller does. Losses scale as 1 / fill factor (not stated in the paper).
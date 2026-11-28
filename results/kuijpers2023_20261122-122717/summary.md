# Kuijpers et al. 2023 - replication with maglev-sim

| Finding | Paper | maglev-sim |
|---|---|---|
| optimal magnet ratio alpha | 0.63-0.67 | 0.57-0.66 |
| optimal bundle width w_b / tau_n | 0.642-0.645 | 0.65-0.66 |
| optimal magnet height grows with payload | yes (~4 -> 16 mm) | 5.9 -> 9.3 -> 11.4 -> 12.9 -> 14.8 mm for 2, 6, 10, 14, 20 kg |
| power falls with pole pitch at fixed payload (360 mm array) | yes | best pitch per payload: 2 kg: 30 mm, 6 kg: 50 mm, 10 kg: 60 mm, 14 kg: 60 mm, 20 kg: 60 mm |
| optimal pole pitch for rho_a = 10/25/50 kg/m2 (9x9) | 30/40/50 mm | 25/35/50 mm |
| 7x7 / 9x9 / 11x11 give the same optimal magnet height (rho_a 25) | within 1.1 % | within 0.0 % |

Assumptions not in the paper: Br 1.24 T, 1 mm air gap, copper fill 0.6, magnet mass continuous in array area (no whole-magnet steps). Absolute watts depend on the fill factor; compare trends.
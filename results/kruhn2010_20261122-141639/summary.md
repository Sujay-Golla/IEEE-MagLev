# Kruhn et al. 2010 - replication with maglev-sim

| Claim | Paper | maglev-sim |
|---|---|---|
| every start reaches every destination, 3x3 | yes | yes (fields settle in <= 4 neighbour rounds; longest route 4 hops) |
| every start reaches every destination, 5x5 | yes | yes (fields settle in <= 8 neighbour rounds; longest route 8 hops) |
| every start reaches every destination, irregular 4x5 (3 tiles missing) | yes | yes (fields settle in <= 7 neighbour rounds; longest route 7 hops) |
| add a column of tiles (3x3 -> 3x4), no reprogramming | yes | yes (re-converges in 5 rounds) |
| oncoming units collide without the penalty | (motivation) | yes: A [3, 4, 5], B [5, 4, 3] |
| ... and avoid each other with it | yes (no deadlock guarantee) | no collision: A [3, 4, 5], B [5, 2, 1, 0, 3] |
| (ours) levitating mover follows the route [0, 1, 2, 5, 8] with tile control | - | max error 0.45 mm, rms 0.22 mm, touched down: False, handoffs 4 |

The paper reports no numbers (MASON simulation, two inputs, two destinations); these rows check its behavioural claims on our tile grid. Routing lives in src/maglev_sim/routing.py; `run_simulation.py CFG --to-tile N` uses it.
# Damped fictitious play (general CRRA) against the four-player FD reference

Game: low-wealth penalty M = 10 below L = 0.2. Costs 0.2/0.3/0.25/0.35, risk aversions 0.2/0.4/0.6/0.8. FD-active players (FD action RMS above 0.01): P1, P2, P3, P4; "active" pools them.

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_m1s05_pen10_p61.pt` (64000 states, 0 with some wealth below 0.05), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_p31_m64_v1` | 31 | 64 | 5.53%, 7.23%, 3.16%, 27.09% | 5.43% |
| `fd_general_4p_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_p41_m64_v1` | 41 | 64 | 2.47%, 2.48%, 1.16%, 11.95% | 2.29% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | active | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---:|---|---:|---:|
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 2.80%, 1.76%, 1.68%, 17.89% | 2.60% | 2.48% | 2.60% | 0.0337, 0.0087, 0.0122, 0.0119 | n/a | 2.70% |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 2.52%, 1.83%, 1.64%, 18.94% | 2.42% | 2.27% | 2.42% | 0.0304, 0.0090, 0.0119, 0.0126 | n/a | 2.63% |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 3.20%, 1.86%, 1.93%, 17.02% | 2.92% | 2.82% | 2.92% | 0.0385, 0.0091, 0.0141, 0.0114 | n/a | 2.97% |

FD action RMS on these states (players 1-4): 1.2046, 0.4915, 0.7276, 0.0668.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | active | all | P4 abs. RMS |
|---|---:|---:|---:|---:|---:|
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 1 | 264.86% | 275.81% | 275.81% | 1.1620 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 2 | 109.72% | 115.93% | 115.93% | 0.5634 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 3 | 53.36% | 56.30% | 56.30% | 0.2703 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 4 | 31.69% | 33.18% | 33.18% | 0.1482 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 5 | 18.61% | 19.67% | 19.67% | 0.0962 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 6 | 11.49% | 12.24% | 12.24% | 0.0636 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 7 | 7.69% | 8.27% | 8.27% | 0.0455 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 8 | 5.53% | 5.99% | 5.99% | 0.0343 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 9 | 4.48% | 4.80% | 4.80% | 0.0262 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 10 | 4.02% | 4.24% | 4.24% | 0.0202 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 11 | 3.83% | 4.02% | 4.02% | 0.0183 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 12 | 3.53% | 3.71% | 3.71% | 0.0172 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 13 | 3.03% | 3.24% | 3.24% | 0.0171 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 14 | 3.06% | 3.21% | 3.21% | 0.0147 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 15 | 3.15% | 3.29% | 3.29% | 0.0140 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 16 | 3.23% | 3.36% | 3.36% | 0.0141 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 17 | 2.84% | 2.99% | 2.99% | 0.0142 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 18 | 2.98% | 3.09% | 3.09% | 0.0124 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 19 | 3.32% | 3.41% | 3.41% | 0.0119 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 20 | 3.70% | 3.77% | 3.77% | 0.0115 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 21 | 3.51% | 3.60% | 3.60% | 0.0124 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 22 | 3.38% | 3.48% | 3.48% | 0.0122 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 23 | 2.67% | 2.80% | 2.80% | 0.0124 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 24 | 3.14% | 3.21% | 3.21% | 0.0105 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 25 | 3.04% | 3.12% | 3.12% | 0.0109 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 26 | 2.80% | 2.90% | 2.90% | 0.0113 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 27 | 2.82% | 2.90% | 2.90% | 0.0107 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 28 | 2.61% | 2.71% | 2.71% | 0.0108 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 29 | 2.73% | 2.81% | 2.81% | 0.0104 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 30 | 3.01% | 3.09% | 3.09% | 0.0111 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 31 | 2.95% | 3.05% | 3.05% | 0.0118 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 32 | 2.64% | 2.75% | 2.75% | 0.0115 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 33 | 2.74% | 2.83% | 2.83% | 0.0104 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 34 | 2.66% | 2.75% | 2.75% | 0.0101 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 35 | 2.71% | 2.79% | 2.79% | 0.0103 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 36 | 2.54% | 2.64% | 2.64% | 0.0110 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 37 | 3.08% | 3.15% | 3.15% | 0.0105 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 38 | 2.81% | 2.91% | 2.91% | 0.0118 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 39 | 3.19% | 3.28% | 3.28% | 0.0120 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 40 | 2.97% | 3.08% | 3.08% | 0.0126 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 41 | 3.03% | 3.12% | 3.12% | 0.0114 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 42 | 2.81% | 2.91% | 2.91% | 0.0111 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 43 | 2.28% | 2.40% | 2.40% | 0.0110 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 44 | 2.51% | 2.60% | 2.60% | 0.0102 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 45 | 2.47% | 2.57% | 2.57% | 0.0108 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 46 | 2.30% | 2.41% | 2.41% | 0.0109 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 47 | 2.42% | 2.51% | 2.51% | 0.0102 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 48 | 2.50% | 2.59% | 2.59% | 0.0102 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 49 | 2.31% | 2.41% | 2.41% | 0.0105 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 50 | 2.55% | 2.64% | 2.64% | 0.0100 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 51 | 2.60% | 2.69% | 2.69% | 0.0103 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 52 | 2.37% | 2.47% | 2.47% | 0.0105 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 53 | 2.19% | 2.29% | 2.29% | 0.0101 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 54 | 2.29% | 2.42% | 2.42% | 0.0117 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 55 | 2.39% | 2.50% | 2.50% | 0.0112 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 56 | 2.68% | 2.79% | 2.79% | 0.0116 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 57 | 2.27% | 2.42% | 2.42% | 0.0127 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 58 | 2.41% | 2.53% | 2.53% | 0.0115 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 59 | 2.82% | 2.92% | 2.92% | 0.0114 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | 60 | 2.48% | 2.60% | 2.60% | 0.0119 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.05, 0.2) | FD active | 210 | 0.1855 | 49.09% | 0.4838 / 0.3325 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.2, 0.5) | FD active | 7963 | 0.0487 | 4.67% | 1.0006 / 1.0293 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.5, inf) | FD active | 55827 | 0.0289 | 2.36% | 1.2025 / 1.2278 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.05, 0.2) | FD active | 56 | 0.0804 | 100.07% | 0.1452 / 0.0732 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8677 | 0.0115 | 3.31% | 0.3411 / 0.3405 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.5, inf) | FD active | 55267 | 0.0077 | 1.51% | 0.5036 / 0.5063 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD active | 100 | 0.1108 | 118.22% | 0.1870 / 0.0826 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 48 | 0.1387 | - | 0.1358 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.2, 0.5) | FD active | 8340 | 0.0153 | 2.97% | 0.5034 / 0.5069 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.5, inf) | FD active | 55512 | 0.0099 | 1.31% | 0.7497 / 0.7514 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD active | 150 | 0.0466 | 57.80% | 0.0274 / 0.0546 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 6678 | 0.0003 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD active | 30802 | 0.0169 | 17.54% | 0.0819 / 0.0715 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD inactive | 26322 | 0.0014 | - | 0.0005 / 0.0000 |


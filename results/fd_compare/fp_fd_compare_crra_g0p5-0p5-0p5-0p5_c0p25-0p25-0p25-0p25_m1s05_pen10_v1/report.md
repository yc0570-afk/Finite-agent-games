# Damped fictitious play (general CRRA) against the four-player FD reference

Game: low-wealth penalty M = 10 below L = 0.2. Costs 0.25/0.25/0.25/0.25, risk aversions 0.5/0.5/0.5/0.5. FD-active players (FD action RMS above 0.01): P1, P2, P3, P4; "active" pools them.

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_m1s05_pen10_p61.pt` (64000 states, 0 with some wealth below 0.05), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_p31_m64_v1` | 31 | 64 | 4.65%, 4.73%, 4.77%, 4.73% | 4.72% |
| `fd_general_4p_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_p41_m64_v1` | 41 | 64 | 1.55%, 1.59%, 1.58%, 1.54% | 1.57% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | active | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---:|---|---:|---:|
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 1.89%, 1.37%, 2.50%, 1.98% | 1.97% | 1.97% | 1.97% | 0.0128, 0.0092, 0.0169, 0.0133 | n/a | 2.28% |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 1.78%, 1.61%, 2.77%, 2.25% | 2.15% | 2.11% | 2.15% | 0.0120, 0.0109, 0.0187, 0.0151 | n/a | 2.44% |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 2.35%, 1.68%, 2.28%, 1.79% | 2.05% | 2.13% | 2.05% | 0.0159, 0.0114, 0.0154, 0.0120 | n/a | 2.42% |

FD action RMS on these states (players 1-4): 0.6771, 0.6766, 0.6750, 0.6725.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | active | all | P4 abs. RMS |
|---|---:|---:|---:|---:|---:|
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 1 | 329.37% | 302.08% | 302.08% | 1.3277 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 2 | 129.87% | 120.04% | 120.04% | 0.5609 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 3 | 54.02% | 53.44% | 53.44% | 0.3472 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 4 | 32.78% | 33.36% | 33.36% | 0.2358 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 5 | 20.89% | 21.63% | 21.63% | 0.1597 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 6 | 13.93% | 14.37% | 14.37% | 0.1051 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 7 | 9.76% | 10.13% | 10.13% | 0.0752 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 8 | 6.94% | 7.21% | 7.21% | 0.0535 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 9 | 5.56% | 5.56% | 5.56% | 0.0372 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 10 | 4.64% | 4.59% | 4.59% | 0.0298 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 11 | 3.94% | 3.91% | 3.91% | 0.0258 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 12 | 3.60% | 3.57% | 3.57% | 0.0233 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 13 | 3.36% | 3.32% | 3.32% | 0.0214 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 14 | 3.31% | 3.27% | 3.27% | 0.0210 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 15 | 3.24% | 3.14% | 3.14% | 0.0188 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 16 | 3.05% | 2.88% | 2.88% | 0.0155 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 17 | 3.09% | 2.87% | 2.87% | 0.0136 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 18 | 3.12% | 2.90% | 2.90% | 0.0140 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 19 | 3.11% | 2.87% | 2.87% | 0.0133 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 20 | 3.03% | 2.82% | 2.82% | 0.0138 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 21 | 2.92% | 2.76% | 2.76% | 0.0150 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 22 | 2.86% | 2.71% | 2.71% | 0.0147 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 23 | 2.62% | 2.48% | 2.48% | 0.0133 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 24 | 2.59% | 2.42% | 2.42% | 0.0123 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 25 | 2.74% | 2.56% | 2.56% | 0.0130 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 26 | 2.74% | 2.53% | 2.53% | 0.0118 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 27 | 2.60% | 2.46% | 2.46% | 0.0131 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 28 | 2.69% | 2.51% | 2.51% | 0.0125 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 29 | 2.53% | 2.37% | 2.37% | 0.0123 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 30 | 2.47% | 2.38% | 2.38% | 0.0141 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 31 | 2.58% | 2.45% | 2.45% | 0.0135 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 32 | 2.71% | 2.51% | 2.51% | 0.0119 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 33 | 2.48% | 2.31% | 2.31% | 0.0112 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 34 | 2.47% | 2.34% | 2.34% | 0.0128 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 35 | 2.40% | 2.24% | 2.24% | 0.0114 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 36 | 2.42% | 2.25% | 2.25% | 0.0110 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 37 | 2.57% | 2.36% | 2.36% | 0.0104 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 38 | 2.39% | 2.20% | 2.20% | 0.0102 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 39 | 2.26% | 2.09% | 2.09% | 0.0099 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 40 | 2.24% | 2.10% | 2.10% | 0.0107 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 41 | 2.22% | 2.13% | 2.13% | 0.0123 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 42 | 2.22% | 2.05% | 2.05% | 0.0093 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 43 | 2.38% | 2.28% | 2.28% | 0.0131 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 44 | 2.33% | 2.22% | 2.22% | 0.0125 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 45 | 2.17% | 2.07% | 2.07% | 0.0117 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 46 | 2.18% | 2.06% | 2.06% | 0.0110 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 47 | 2.27% | 2.14% | 2.14% | 0.0115 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 48 | 2.27% | 2.12% | 2.12% | 0.0107 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 49 | 1.93% | 1.87% | 1.87% | 0.0113 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 50 | 1.98% | 1.92% | 1.92% | 0.0118 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 51 | 1.96% | 1.95% | 1.95% | 0.0128 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 52 | 1.87% | 1.87% | 1.87% | 0.0125 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 53 | 2.00% | 1.95% | 1.95% | 0.0121 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 54 | 2.03% | 1.96% | 1.96% | 0.0118 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 55 | 1.82% | 1.81% | 1.81% | 0.0120 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 56 | 2.17% | 2.11% | 2.11% | 0.0129 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 57 | 1.82% | 1.77% | 1.77% | 0.0108 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 58 | 1.86% | 1.79% | 1.79% | 0.0102 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 59 | 2.13% | 2.05% | 2.05% | 0.0120 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | 60 | 1.97% | 1.97% | 1.97% | 0.0133 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.05, 0.2) | FD active | 74 | 0.1086 | 116.62% | 0.1726 / 0.0783 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.05, 0.2) | FD inactive | 29 | 0.0999 | - | 0.0950 / 0.0000 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.2, 0.5) | FD active | 8069 | 0.0158 | 3.33% | 0.4704 / 0.4657 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.5, inf) | FD active | 55828 | 0.0114 | 1.63% | 0.6900 / 0.6977 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.05, 0.2) | FD active | 64 | 0.1191 | 115.96% | 0.2043 / 0.0949 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8780 | 0.0127 | 2.70% | 0.4597 / 0.4605 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.5, inf) | FD active | 55156 | 0.0076 | 1.07% | 0.6989 / 0.6999 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD active | 94 | 0.0762 | 92.75% | 0.1417 / 0.0728 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 48 | 0.1056 | - | 0.1024 / 0.0000 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.2, 0.5) | FD active | 8394 | 0.0267 | 5.68% | 0.4396 / 0.4613 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.5, inf) | FD active | 55464 | 0.0142 | 2.02% | 0.6859 / 0.6969 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.05, 0.2) | FD active | 111 | 0.0711 | 80.90% | 0.1291 / 0.0810 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 16 | 0.0958 | - | 0.0920 / 0.0000 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD active | 8590 | 0.0197 | 4.18% | 0.4494 / 0.4623 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD active | 55283 | 0.0115 | 1.65% | 0.6850 / 0.6948 |


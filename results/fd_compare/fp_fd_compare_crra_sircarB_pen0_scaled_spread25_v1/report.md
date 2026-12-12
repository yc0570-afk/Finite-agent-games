# Damped fictitious play (general CRRA) against the four-player FD reference

Game: no low-wealth penalty. Costs 18/27/22.5/58.5, risk aversions 0.2/0.4/0.6/0.8. Reward 3, block rate 51.3772. FD-active players (FD action RMS above 0.01): P1, P2, P3; "active" pools them.

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_sircarB_pen0_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_sircarB_pen0_p61.pt` (64000 states, 0 with some wealth below 0.05; blocks sampled poisson), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_sircarB_pen0_p31_m64_v1` | 31 | 64 | 1.01%, 0.44%, 0.39%, n/a | 0.82% |
| `fd_general_4p_sircarB_pen0_p41_m64_v1` | 41 | 64 | 0.45%, 0.33%, 0.24%, n/a | 0.38% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | active | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---:|---|---:|---:|
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.45%, 1.22%, 0.67%, n/a | 0.64% | 0.64% | 0.64% | 0.0096, 0.0111, 0.0100, 0.0000 | n/a | 1.03% |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.52%, 1.21%, 0.86%, n/a | 0.73% | 0.73% | 0.73% | 0.0110, 0.0110, 0.0130, 0.0000 | n/a | 1.20% |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.50%, 1.23%, 0.55%, n/a | 0.63% | 0.63% | 0.63% | 0.0106, 0.0112, 0.0083, 0.0000 | n/a | 0.96% |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.40%, 1.16%, 0.53%, n/a | 0.57% | 0.57% | 0.57% | 0.0086, 0.0105, 0.0080, 0.0000 | n/a | 0.88% |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.68%, 1.42%, 0.57%, n/a | 0.76% | 0.76% | 0.76% | 0.0144, 0.0129, 0.0085, 0.0000 | n/a | 0.91% |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.38%, 1.07%, 0.50%, n/a | 0.53% | 0.53% | 0.53% | 0.0081, 0.0097, 0.0076, 0.0000 | n/a | 0.96% |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.41%, 0.25%, 0.41%, n/a | 0.40% | 0.40% | 0.40% | 0.0088, 0.0023, 0.0062, 0.0000 | n/a | 0.56% |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.42%, 0.45%, 0.47%, n/a | 0.44% | 0.44% | 0.44% | 0.0090, 0.0041, 0.0071, 0.0000 | n/a | 0.67% |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.41%, 0.52%, 0.36%, n/a | 0.41% | 0.41% | 0.41% | 0.0088, 0.0047, 0.0054, 0.0000 | n/a | 0.55% |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.34%, 0.97%, 0.50%, n/a | 0.50% | 0.50% | 0.50% | 0.0073, 0.0088, 0.0076, 0.0000 | n/a | 0.78% |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.52%, 1.03%, 0.88%, n/a | 0.71% | 0.71% | 0.71% | 0.0111, 0.0093, 0.0133, 0.0000 | n/a | 1.12% |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.26%, 0.95%, 0.89%, n/a | 0.61% | 0.61% | 0.61% | 0.0055, 0.0086, 0.0135, 0.0000 | n/a | 0.98% |

FD action RMS on these states (players 1-4): 2.1320, 0.9081, 1.5063, 0.0000.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | active | all | P4 abs. RMS |
|---|---:|---:|---:|---:|---:|
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 1 | 74.50% | 74.50% | 75.01% | 0.2395 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 2 | 31.23% | 31.23% | 34.63% | 0.4137 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 3 | 13.92% | 13.92% | 15.82% | 0.2079 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 4 | 8.49% | 8.49% | 9.29% | 0.1040 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 5 | 6.26% | 6.26% | 6.53% | 0.0521 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 6 | 5.45% | 5.45% | 5.53% | 0.0261 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 7 | 5.24% | 5.24% | 5.26% | 0.0131 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 8 | 4.89% | 4.89% | 4.89% | 0.0066 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 9 | 4.44% | 4.44% | 4.44% | 0.0033 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 10 | 4.30% | 4.30% | 4.30% | 0.0017 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 11 | 4.00% | 4.00% | 4.00% | 0.0008 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 12 | 3.93% | 3.93% | 3.93% | 0.0004 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 13 | 3.90% | 3.90% | 3.90% | 0.0002 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 14 | 3.81% | 3.81% | 3.81% | 0.0001 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 15 | 3.43% | 3.43% | 3.43% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 16 | 3.10% | 3.10% | 3.10% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 17 | 2.87% | 2.87% | 2.87% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 18 | 2.78% | 2.78% | 2.78% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 19 | 2.71% | 2.71% | 2.71% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 20 | 2.40% | 2.40% | 2.40% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 21 | 2.19% | 2.19% | 2.19% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 22 | 2.08% | 2.08% | 2.08% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 23 | 1.87% | 1.87% | 1.87% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 24 | 1.87% | 1.87% | 1.87% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 25 | 1.69% | 1.69% | 1.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 26 | 1.67% | 1.67% | 1.67% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 27 | 1.64% | 1.64% | 1.64% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 28 | 1.65% | 1.65% | 1.65% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 29 | 1.44% | 1.44% | 1.44% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 30 | 1.47% | 1.47% | 1.47% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 31 | 1.58% | 1.58% | 1.58% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 32 | 1.33% | 1.33% | 1.33% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 33 | 1.28% | 1.28% | 1.28% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 34 | 1.16% | 1.16% | 1.16% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 35 | 1.25% | 1.25% | 1.25% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 36 | 1.27% | 1.27% | 1.27% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 37 | 1.20% | 1.20% | 1.20% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 38 | 1.25% | 1.25% | 1.25% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 39 | 1.20% | 1.20% | 1.20% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 40 | 1.13% | 1.13% | 1.13% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 41 | 1.16% | 1.16% | 1.16% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 42 | 0.90% | 0.90% | 0.90% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 43 | 1.06% | 1.06% | 1.06% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 44 | 0.93% | 0.93% | 0.93% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 45 | 1.03% | 1.03% | 1.03% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 46 | 0.89% | 0.89% | 0.89% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 47 | 1.23% | 1.23% | 1.23% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 48 | 1.39% | 1.39% | 1.39% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 49 | 0.97% | 0.97% | 0.97% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 50 | 0.99% | 0.99% | 0.99% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 51 | 0.96% | 0.96% | 0.96% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 52 | 0.78% | 0.78% | 0.78% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 53 | 0.64% | 0.64% | 0.64% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 54 | 0.62% | 0.62% | 0.62% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 55 | 0.57% | 0.57% | 0.57% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 56 | 0.59% | 0.59% | 0.59% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 57 | 0.68% | 0.68% | 0.68% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 58 | 0.61% | 0.61% | 0.61% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 59 | 0.63% | 0.63% | 0.63% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | 60 | 0.64% | 0.64% | 0.64% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 1 | 66.53% | 66.53% | 67.13% | 0.2461 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 2 | 27.70% | 27.70% | 30.33% | 0.3415 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 3 | 13.20% | 13.20% | 14.58% | 0.1709 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 4 | 8.51% | 8.51% | 9.05% | 0.0856 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 5 | 6.15% | 6.15% | 6.34% | 0.0429 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 6 | 5.30% | 5.30% | 5.35% | 0.0215 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 7 | 4.65% | 4.65% | 4.67% | 0.0108 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 8 | 4.37% | 4.37% | 4.38% | 0.0054 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 9 | 4.13% | 4.13% | 4.14% | 0.0027 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 10 | 3.93% | 3.93% | 3.93% | 0.0014 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 11 | 3.63% | 3.63% | 3.63% | 0.0007 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 12 | 3.46% | 3.46% | 3.46% | 0.0003 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 13 | 3.35% | 3.35% | 3.35% | 0.0002 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 14 | 3.05% | 3.05% | 3.05% | 0.0001 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 15 | 2.86% | 2.86% | 2.86% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 16 | 2.76% | 2.76% | 2.76% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 17 | 2.65% | 2.65% | 2.65% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 18 | 2.16% | 2.16% | 2.16% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 19 | 1.93% | 1.93% | 1.93% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 20 | 2.04% | 2.04% | 2.04% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 21 | 1.89% | 1.89% | 1.89% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 22 | 1.71% | 1.71% | 1.71% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 23 | 1.62% | 1.62% | 1.62% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 24 | 1.47% | 1.47% | 1.47% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 25 | 1.27% | 1.27% | 1.27% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 26 | 1.35% | 1.35% | 1.35% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 27 | 1.32% | 1.32% | 1.32% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 28 | 1.22% | 1.22% | 1.22% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 29 | 1.38% | 1.38% | 1.38% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 30 | 1.16% | 1.16% | 1.16% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 31 | 0.97% | 0.97% | 0.97% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 32 | 1.06% | 1.06% | 1.06% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 33 | 1.01% | 1.01% | 1.01% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 34 | 0.96% | 0.96% | 0.96% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 35 | 1.06% | 1.06% | 1.06% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 36 | 0.97% | 0.97% | 0.97% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 37 | 0.86% | 0.86% | 0.86% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 38 | 0.90% | 0.90% | 0.90% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 39 | 0.85% | 0.85% | 0.85% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 40 | 0.82% | 0.82% | 0.82% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 41 | 0.91% | 0.91% | 0.91% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 42 | 0.93% | 0.93% | 0.93% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 43 | 0.97% | 0.97% | 0.97% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 44 | 0.84% | 0.84% | 0.84% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 45 | 0.77% | 0.77% | 0.77% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 46 | 0.70% | 0.70% | 0.70% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 47 | 0.83% | 0.83% | 0.83% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 48 | 0.70% | 0.70% | 0.70% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 49 | 0.69% | 0.69% | 0.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 50 | 0.73% | 0.73% | 0.73% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 51 | 0.69% | 0.69% | 0.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 52 | 0.67% | 0.67% | 0.67% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 53 | 0.59% | 0.59% | 0.59% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 54 | 0.65% | 0.65% | 0.65% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 55 | 0.89% | 0.89% | 0.89% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 56 | 0.88% | 0.88% | 0.88% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 57 | 0.85% | 0.85% | 0.85% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 58 | 0.65% | 0.65% | 0.65% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 59 | 0.53% | 0.53% | 0.53% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | 60 | 0.57% | 0.57% | 0.57% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 1 | 73.29% | 73.29% | 73.84% | 0.2492 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 2 | 35.37% | 35.37% | 38.39% | 0.4126 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 3 | 16.40% | 16.40% | 18.02% | 0.2066 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 4 | 9.33% | 9.33% | 10.05% | 0.1034 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 5 | 5.73% | 5.73% | 6.02% | 0.0518 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 6 | 3.74% | 3.74% | 3.86% | 0.0260 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 7 | 2.67% | 2.67% | 2.71% | 0.0130 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 8 | 2.16% | 2.16% | 2.18% | 0.0065 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 9 | 1.72% | 1.72% | 1.72% | 0.0033 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 10 | 1.49% | 1.49% | 1.49% | 0.0016 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 11 | 1.45% | 1.45% | 1.45% | 0.0008 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 12 | 1.35% | 1.35% | 1.35% | 0.0004 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 13 | 1.36% | 1.36% | 1.36% | 0.0002 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 14 | 1.26% | 1.26% | 1.26% | 0.0001 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 15 | 1.26% | 1.26% | 1.26% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 16 | 1.27% | 1.27% | 1.27% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 17 | 1.25% | 1.25% | 1.25% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 18 | 1.21% | 1.21% | 1.21% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 19 | 1.05% | 1.05% | 1.05% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 20 | 1.09% | 1.09% | 1.09% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 21 | 1.26% | 1.26% | 1.26% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 22 | 1.11% | 1.11% | 1.11% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 23 | 0.86% | 0.86% | 0.86% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 24 | 0.80% | 0.80% | 0.80% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 25 | 0.78% | 0.78% | 0.78% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 26 | 0.77% | 0.77% | 0.77% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 27 | 0.78% | 0.78% | 0.78% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 28 | 0.74% | 0.74% | 0.74% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 29 | 0.73% | 0.73% | 0.73% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 30 | 1.15% | 1.15% | 1.15% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 31 | 1.09% | 1.09% | 1.09% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 32 | 1.02% | 1.02% | 1.02% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 33 | 1.07% | 1.07% | 1.07% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 34 | 0.92% | 0.92% | 0.92% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 35 | 1.10% | 1.10% | 1.10% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 36 | 1.00% | 1.00% | 1.00% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 37 | 0.89% | 0.89% | 0.89% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 38 | 0.79% | 0.79% | 0.79% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 39 | 0.89% | 0.89% | 0.89% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 40 | 0.74% | 0.74% | 0.74% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 41 | 0.86% | 0.86% | 0.86% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 42 | 0.73% | 0.73% | 0.73% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 43 | 0.79% | 0.79% | 0.79% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 44 | 0.77% | 0.77% | 0.77% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 45 | 0.84% | 0.84% | 0.84% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 46 | 0.69% | 0.69% | 0.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 47 | 0.76% | 0.76% | 0.76% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 48 | 0.80% | 0.80% | 0.80% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 49 | 0.65% | 0.65% | 0.65% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 50 | 0.73% | 0.73% | 0.73% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 51 | 0.78% | 0.78% | 0.78% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 52 | 0.67% | 0.67% | 0.67% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 53 | 0.77% | 0.77% | 0.77% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 54 | 0.52% | 0.52% | 0.52% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 55 | 0.62% | 0.62% | 0.62% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 56 | 0.66% | 0.66% | 0.66% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 57 | 0.53% | 0.53% | 0.53% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 58 | 0.46% | 0.46% | 0.46% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 59 | 0.41% | 0.41% | 0.41% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | 60 | 0.40% | 0.40% | 0.40% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 1 | 68.56% | 68.56% | 69.12% | 0.2432 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 2 | 28.33% | 28.33% | 31.37% | 0.3720 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 3 | 12.31% | 12.31% | 14.03% | 0.1862 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 4 | 7.61% | 7.61% | 8.32% | 0.0931 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 5 | 5.58% | 5.58% | 5.83% | 0.0466 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 6 | 4.72% | 4.72% | 4.80% | 0.0233 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 7 | 4.24% | 4.24% | 4.26% | 0.0117 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 8 | 3.98% | 3.98% | 3.99% | 0.0058 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 9 | 3.84% | 3.84% | 3.84% | 0.0029 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 10 | 3.59% | 3.59% | 3.59% | 0.0015 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 11 | 3.29% | 3.29% | 3.29% | 0.0007 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 12 | 3.24% | 3.24% | 3.24% | 0.0004 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 13 | 2.87% | 2.87% | 2.87% | 0.0002 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 14 | 3.01% | 3.01% | 3.01% | 0.0001 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 15 | 2.77% | 2.77% | 2.77% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 16 | 2.57% | 2.57% | 2.57% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 17 | 2.18% | 2.18% | 2.18% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 18 | 2.15% | 2.15% | 2.15% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 19 | 2.11% | 2.11% | 2.11% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 20 | 1.95% | 1.95% | 1.95% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 21 | 1.81% | 1.81% | 1.81% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 22 | 1.69% | 1.69% | 1.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 23 | 1.60% | 1.60% | 1.60% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 24 | 1.55% | 1.55% | 1.55% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 25 | 1.36% | 1.36% | 1.36% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 26 | 1.30% | 1.30% | 1.30% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 27 | 1.19% | 1.19% | 1.19% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 28 | 1.18% | 1.18% | 1.18% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 29 | 1.41% | 1.41% | 1.41% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 30 | 1.39% | 1.39% | 1.39% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 31 | 1.00% | 1.00% | 1.00% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 32 | 1.08% | 1.08% | 1.08% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 33 | 0.91% | 0.91% | 0.91% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 34 | 0.94% | 0.94% | 0.94% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 35 | 1.01% | 1.01% | 1.01% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 36 | 0.87% | 0.87% | 0.87% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 37 | 0.77% | 0.77% | 0.77% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 38 | 0.73% | 0.73% | 0.73% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 39 | 0.80% | 0.80% | 0.80% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 40 | 0.83% | 0.83% | 0.83% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 41 | 1.02% | 1.02% | 1.02% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 42 | 1.00% | 1.00% | 1.00% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 43 | 0.84% | 0.84% | 0.84% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 44 | 0.91% | 0.91% | 0.91% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 45 | 1.06% | 1.06% | 1.06% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 46 | 0.98% | 0.98% | 0.98% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 47 | 0.73% | 0.73% | 0.73% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 48 | 0.69% | 0.69% | 0.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 49 | 0.59% | 0.59% | 0.59% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 50 | 0.69% | 0.69% | 0.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 51 | 0.74% | 0.74% | 0.74% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 52 | 0.85% | 0.85% | 0.85% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 53 | 0.74% | 0.74% | 0.74% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 54 | 0.66% | 0.66% | 0.66% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 55 | 0.60% | 0.60% | 0.60% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 56 | 0.50% | 0.50% | 0.50% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 57 | 0.74% | 0.74% | 0.74% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 58 | 0.61% | 0.61% | 0.61% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 59 | 0.61% | 0.61% | 0.61% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | 60 | 0.50% | 0.50% | 0.50% | 0.0000 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 2737 | 0.0189 | 0.89% | 2.1165 / 2.1331 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 5769 | 0.0164 | 0.77% | 2.1202 / 2.1337 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 8391 | 0.0083 | 0.39% | 2.1355 / 2.1336 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 47103 | 0.0076 | 0.36% | 2.1320 / 2.1314 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 10154 | 0.0139 | 1.53% | 0.8958 / 0.9061 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 13663 | 0.0119 | 1.31% | 0.8989 / 0.9075 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 16085 | 0.0106 | 1.17% | 0.9007 / 0.9083 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 24098 | 0.0094 | 1.04% | 0.9036 / 0.9091 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 5816 | 0.0070 | 0.46% | 1.5030 / 1.5030 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 9525 | 0.0076 | 0.50% | 1.5099 / 1.5050 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 12525 | 0.0092 | 0.61% | 1.5131 / 1.5060 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 36134 | 0.0112 | 0.74% | 1.5161 / 1.5073 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD inactive | 10016 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD inactive | 22512 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD inactive | 21440 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD inactive | 10032 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 2737 | 0.0109 | 0.51% | 2.1300 / 2.1331 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 5769 | 0.0098 | 0.46% | 2.1304 / 2.1337 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 8391 | 0.0090 | 0.42% | 2.1314 / 2.1336 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 47103 | 0.0082 | 0.38% | 2.1358 / 2.1314 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 10154 | 0.0093 | 1.03% | 0.9096 / 0.9061 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 13663 | 0.0105 | 1.16% | 0.9118 / 0.9075 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 16085 | 0.0111 | 1.22% | 0.9123 / 0.9083 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 24098 | 0.0106 | 1.17% | 0.9140 / 0.9091 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 5816 | 0.0090 | 0.60% | 1.5016 / 1.5030 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 9525 | 0.0070 | 0.47% | 1.5048 / 1.5050 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 12525 | 0.0064 | 0.42% | 1.5045 / 1.5060 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 36134 | 0.0085 | 0.56% | 1.5028 / 1.5073 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD inactive | 10016 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD inactive | 22512 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD inactive | 21440 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD inactive | 10032 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 2737 | 0.0104 | 0.49% | 2.1356 / 2.1331 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 5769 | 0.0105 | 0.49% | 2.1329 / 2.1337 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 8391 | 0.0110 | 0.52% | 2.1313 / 2.1336 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 47103 | 0.0080 | 0.38% | 2.1299 / 2.1314 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 10154 | 0.0026 | 0.29% | 0.9070 / 0.9061 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 13663 | 0.0021 | 0.23% | 0.9075 / 0.9075 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 16085 | 0.0020 | 0.23% | 0.9074 / 0.9083 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 24098 | 0.0023 | 0.25% | 0.9076 / 0.9091 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 5816 | 0.0038 | 0.25% | 1.5028 / 1.5030 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 9525 | 0.0044 | 0.29% | 1.5022 / 1.5050 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 12525 | 0.0060 | 0.40% | 1.5011 / 1.5060 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 36134 | 0.0069 | 0.46% | 1.5016 / 1.5073 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD inactive | 10016 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD inactive | 22512 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD inactive | 21440 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD inactive | 10032 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 2737 | 0.0076 | 0.35% | 2.1318 / 2.1331 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 5769 | 0.0074 | 0.35% | 2.1301 / 2.1337 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 8391 | 0.0080 | 0.38% | 2.1287 / 2.1336 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 47103 | 0.0071 | 0.33% | 2.1256 / 2.1314 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 10154 | 0.0078 | 0.86% | 0.9073 / 0.9061 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 13663 | 0.0088 | 0.97% | 0.9090 / 0.9075 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 16085 | 0.0094 | 1.04% | 0.9094 / 0.9083 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 24098 | 0.0088 | 0.97% | 0.9112 / 0.9091 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 5816 | 0.0100 | 0.67% | 1.5028 / 1.5030 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 9525 | 0.0082 | 0.54% | 1.5071 / 1.5050 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 12525 | 0.0068 | 0.45% | 1.5068 / 1.5060 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 36134 | 0.0072 | 0.48% | 1.5044 / 1.5073 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD inactive | 10016 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD inactive | 22512 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD inactive | 21440 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD inactive | 10032 | 0.0000 | - | 0.0000 / 0.0000 |


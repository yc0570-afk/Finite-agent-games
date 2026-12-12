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
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.28%, 1.40%, 0.64%, n/a | 0.62% | 0.62% | 0.62% | 0.0060, 0.0127, 0.0097, 0.0000 | n/a | 0.98% |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.52%, 1.47%, 0.60%, n/a | 0.71% | 0.71% | 0.71% | 0.0111, 0.0134, 0.0091, 0.0000 | n/a | 1.14% |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.32%, 1.34%, 0.69%, n/a | 0.63% | 0.63% | 0.63% | 0.0067, 0.0121, 0.0105, 0.0000 | n/a | 0.98% |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.37%, 0.37%, 0.19%, n/a | 0.32% | 0.32% | 0.32% | 0.0078, 0.0034, 0.0028, 0.0000 | n/a | 0.54% |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.34%, 0.40%, 0.23%, n/a | 0.32% | 0.32% | 0.32% | 0.0072, 0.0036, 0.0035, 0.0000 | n/a | 0.50% |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.41%, 0.35%, 0.15%, n/a | 0.35% | 0.35% | 0.35% | 0.0087, 0.0032, 0.0023, 0.0000 | n/a | 0.58% |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.30%, 1.44%, 0.78%, n/a | 0.68% | 0.68% | 0.68% | 0.0064, 0.0131, 0.0117, 0.0000 | n/a | 1.19% |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.26%, 1.53%, 0.86%, n/a | 0.72% | 0.72% | 0.72% | 0.0056, 0.0139, 0.0129, 0.0000 | n/a | 1.23% |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.35%, 1.37%, 0.73%, n/a | 0.66% | 0.66% | 0.66% | 0.0074, 0.0124, 0.0109, 0.0000 | n/a | 1.17% |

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
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 1 | 68.02% | 68.02% | 68.51% | 0.2276 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 2 | 28.52% | 28.52% | 31.27% | 0.3543 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 3 | 12.36% | 12.36% | 13.92% | 0.1774 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 4 | 7.59% | 7.59% | 8.24% | 0.0888 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 5 | 5.38% | 5.38% | 5.61% | 0.0445 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 6 | 4.31% | 4.31% | 4.39% | 0.0223 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 7 | 3.79% | 3.79% | 3.81% | 0.0112 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 8 | 3.48% | 3.48% | 3.49% | 0.0056 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 9 | 3.46% | 3.46% | 3.46% | 0.0028 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 10 | 3.28% | 3.28% | 3.28% | 0.0014 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 11 | 3.12% | 3.12% | 3.12% | 0.0007 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 12 | 3.02% | 3.02% | 3.02% | 0.0004 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 13 | 2.78% | 2.78% | 2.78% | 0.0002 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 14 | 2.68% | 2.68% | 2.68% | 0.0001 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 15 | 2.70% | 2.70% | 2.70% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 16 | 2.61% | 2.61% | 2.61% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 17 | 2.33% | 2.33% | 2.33% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 18 | 2.17% | 2.17% | 2.17% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 19 | 2.11% | 2.11% | 2.11% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 20 | 2.02% | 2.02% | 2.02% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 21 | 2.04% | 2.04% | 2.04% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 22 | 1.79% | 1.79% | 1.79% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 23 | 1.82% | 1.82% | 1.82% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 24 | 1.69% | 1.69% | 1.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 25 | 1.69% | 1.69% | 1.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 26 | 1.55% | 1.55% | 1.55% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 27 | 1.58% | 1.58% | 1.58% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 28 | 1.67% | 1.67% | 1.67% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 29 | 1.66% | 1.66% | 1.66% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 30 | 1.64% | 1.64% | 1.64% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 31 | 1.44% | 1.44% | 1.44% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 32 | 1.36% | 1.36% | 1.36% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 33 | 1.30% | 1.30% | 1.30% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 34 | 1.21% | 1.21% | 1.21% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 35 | 1.16% | 1.16% | 1.16% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 36 | 1.01% | 1.01% | 1.01% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 37 | 1.10% | 1.10% | 1.10% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 38 | 1.19% | 1.19% | 1.19% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 39 | 1.13% | 1.13% | 1.13% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 40 | 1.01% | 1.01% | 1.01% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 41 | 1.13% | 1.13% | 1.13% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 42 | 1.17% | 1.17% | 1.17% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 43 | 1.05% | 1.05% | 1.05% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 44 | 1.04% | 1.04% | 1.04% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 45 | 1.21% | 1.21% | 1.21% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 46 | 1.18% | 1.18% | 1.18% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 47 | 1.00% | 1.00% | 1.00% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 48 | 0.92% | 0.92% | 0.92% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 49 | 0.88% | 0.88% | 0.88% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 50 | 0.82% | 0.82% | 0.82% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 51 | 0.90% | 0.90% | 0.90% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 52 | 0.76% | 0.76% | 0.76% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 53 | 0.82% | 0.82% | 0.82% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 54 | 0.70% | 0.70% | 0.70% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 55 | 0.64% | 0.64% | 0.64% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 56 | 0.62% | 0.62% | 0.62% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 57 | 0.63% | 0.63% | 0.63% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 58 | 0.61% | 0.61% | 0.61% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 59 | 0.63% | 0.63% | 0.63% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 60 | 0.62% | 0.62% | 0.62% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 1 | 73.77% | 73.77% | 74.34% | 0.2525 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 2 | 34.96% | 34.96% | 38.00% | 0.4114 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 3 | 16.06% | 16.06% | 17.71% | 0.2061 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 4 | 9.42% | 9.42% | 10.14% | 0.1032 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 5 | 5.92% | 5.92% | 6.21% | 0.0517 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 6 | 3.79% | 3.79% | 3.91% | 0.0259 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 7 | 2.59% | 2.59% | 2.63% | 0.0130 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 8 | 1.85% | 1.85% | 1.87% | 0.0065 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 9 | 1.46% | 1.46% | 1.46% | 0.0033 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 10 | 1.14% | 1.14% | 1.14% | 0.0016 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 11 | 0.82% | 0.82% | 0.82% | 0.0008 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 12 | 0.63% | 0.63% | 0.63% | 0.0004 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 13 | 0.67% | 0.67% | 0.67% | 0.0002 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 14 | 0.59% | 0.59% | 0.59% | 0.0001 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 15 | 0.64% | 0.64% | 0.64% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 16 | 0.56% | 0.56% | 0.56% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 17 | 0.48% | 0.48% | 0.48% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 18 | 0.41% | 0.41% | 0.41% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 19 | 0.47% | 0.47% | 0.47% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 20 | 0.48% | 0.48% | 0.48% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 21 | 0.52% | 0.52% | 0.52% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 22 | 0.41% | 0.41% | 0.41% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 23 | 0.37% | 0.37% | 0.37% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 24 | 0.35% | 0.35% | 0.35% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 25 | 0.36% | 0.36% | 0.36% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 26 | 0.54% | 0.54% | 0.54% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 27 | 0.46% | 0.46% | 0.46% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 28 | 0.37% | 0.37% | 0.37% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 29 | 0.52% | 0.52% | 0.52% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 30 | 0.54% | 0.54% | 0.54% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 31 | 0.64% | 0.64% | 0.64% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 32 | 0.48% | 0.48% | 0.48% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 33 | 0.53% | 0.53% | 0.53% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 34 | 0.53% | 0.53% | 0.53% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 35 | 0.43% | 0.43% | 0.43% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 36 | 0.36% | 0.36% | 0.36% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 37 | 0.35% | 0.35% | 0.35% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 38 | 0.37% | 0.37% | 0.37% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 39 | 0.50% | 0.50% | 0.50% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 40 | 0.41% | 0.41% | 0.41% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 41 | 0.51% | 0.51% | 0.51% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 42 | 0.49% | 0.49% | 0.49% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 43 | 0.48% | 0.48% | 0.48% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 44 | 0.44% | 0.44% | 0.44% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 45 | 0.52% | 0.52% | 0.52% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 46 | 0.42% | 0.42% | 0.42% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 47 | 0.45% | 0.45% | 0.45% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 48 | 0.48% | 0.48% | 0.48% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 49 | 0.33% | 0.33% | 0.33% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 50 | 0.53% | 0.53% | 0.53% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 51 | 0.48% | 0.48% | 0.48% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 52 | 0.51% | 0.51% | 0.51% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 53 | 0.58% | 0.58% | 0.58% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 54 | 0.41% | 0.41% | 0.41% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 55 | 0.39% | 0.39% | 0.39% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 56 | 0.40% | 0.40% | 0.40% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 57 | 0.45% | 0.45% | 0.45% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 58 | 0.61% | 0.61% | 0.61% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 59 | 0.35% | 0.35% | 0.35% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 60 | 0.32% | 0.32% | 0.32% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 1 | 68.98% | 68.98% | 69.46% | 0.2267 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 2 | 28.77% | 28.77% | 31.61% | 0.3620 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 3 | 12.27% | 12.27% | 13.92% | 0.1813 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 4 | 7.33% | 7.33% | 8.04% | 0.0908 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 5 | 5.40% | 5.40% | 5.65% | 0.0454 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 6 | 4.51% | 4.51% | 4.58% | 0.0228 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 7 | 3.92% | 3.92% | 3.94% | 0.0114 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 8 | 3.57% | 3.57% | 3.57% | 0.0057 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 9 | 3.40% | 3.40% | 3.40% | 0.0029 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 10 | 3.27% | 3.27% | 3.27% | 0.0014 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 11 | 3.14% | 3.14% | 3.14% | 0.0007 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 12 | 3.06% | 3.06% | 3.06% | 0.0004 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 13 | 2.91% | 2.91% | 2.91% | 0.0002 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 14 | 2.98% | 2.98% | 2.98% | 0.0001 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 15 | 2.97% | 2.97% | 2.97% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 16 | 2.69% | 2.69% | 2.69% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 17 | 2.58% | 2.58% | 2.58% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 18 | 2.43% | 2.43% | 2.43% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 19 | 2.43% | 2.43% | 2.43% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 20 | 2.32% | 2.32% | 2.32% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 21 | 2.27% | 2.27% | 2.27% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 22 | 2.33% | 2.33% | 2.33% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 23 | 2.11% | 2.11% | 2.11% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 24 | 2.13% | 2.13% | 2.13% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 25 | 2.08% | 2.08% | 2.08% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 26 | 1.71% | 1.71% | 1.71% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 27 | 1.57% | 1.57% | 1.57% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 28 | 1.43% | 1.43% | 1.43% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 29 | 1.33% | 1.33% | 1.33% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 30 | 1.49% | 1.49% | 1.49% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 31 | 1.39% | 1.39% | 1.39% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 32 | 1.38% | 1.38% | 1.38% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 33 | 1.31% | 1.31% | 1.31% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 34 | 1.22% | 1.22% | 1.22% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 35 | 1.17% | 1.17% | 1.17% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 36 | 1.04% | 1.04% | 1.04% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 37 | 1.13% | 1.13% | 1.13% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 38 | 1.02% | 1.02% | 1.02% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 39 | 1.09% | 1.09% | 1.09% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 40 | 1.00% | 1.00% | 1.00% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 41 | 1.14% | 1.14% | 1.14% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 42 | 1.07% | 1.07% | 1.07% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 43 | 0.95% | 0.95% | 0.95% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 44 | 0.82% | 0.82% | 0.82% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 45 | 0.88% | 0.88% | 0.88% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 46 | 0.73% | 0.73% | 0.73% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 47 | 0.84% | 0.84% | 0.84% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 48 | 0.80% | 0.80% | 0.80% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 49 | 0.88% | 0.88% | 0.88% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 50 | 0.64% | 0.64% | 0.64% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 51 | 0.66% | 0.66% | 0.66% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 52 | 0.71% | 0.71% | 0.71% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 53 | 0.77% | 0.77% | 0.77% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 54 | 0.60% | 0.60% | 0.60% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 55 | 0.65% | 0.65% | 0.65% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 56 | 0.63% | 0.63% | 0.63% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 57 | 0.79% | 0.79% | 0.79% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 58 | 0.67% | 0.67% | 0.67% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 59 | 0.66% | 0.66% | 0.66% | 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | 60 | 0.68% | 0.68% | 0.68% | 0.0000 |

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
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 2737 | 0.0111 | 0.52% | 2.1423 / 2.1331 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 5769 | 0.0089 | 0.42% | 2.1403 / 2.1337 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 8391 | 0.0075 | 0.35% | 2.1382 / 2.1336 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 47103 | 0.0048 | 0.22% | 2.1318 / 2.1314 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 10154 | 0.0112 | 1.24% | 0.9056 / 0.9061 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 13663 | 0.0131 | 1.44% | 0.9069 / 0.9075 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 16085 | 0.0135 | 1.49% | 0.9087 / 0.9083 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 24098 | 0.0125 | 1.37% | 0.9130 / 0.9091 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 5816 | 0.0108 | 0.72% | 1.5046 / 1.5030 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 9525 | 0.0110 | 0.73% | 1.5066 / 1.5050 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 12525 | 0.0106 | 0.71% | 1.5062 / 1.5060 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 36134 | 0.0088 | 0.58% | 1.5042 / 1.5073 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD inactive | 10016 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD inactive | 22512 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD inactive | 21440 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD inactive | 10032 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 2737 | 0.0076 | 0.36% | 2.1309 / 2.1331 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 5769 | 0.0091 | 0.43% | 2.1289 / 2.1337 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 8391 | 0.0099 | 0.46% | 2.1280 / 2.1336 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 47103 | 0.0072 | 0.34% | 2.1283 / 2.1314 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 10154 | 0.0049 | 0.54% | 0.9099 / 0.9061 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 13663 | 0.0041 | 0.45% | 0.9107 / 0.9075 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 16085 | 0.0032 | 0.35% | 0.9106 / 0.9083 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 24098 | 0.0020 | 0.22% | 0.9103 / 0.9091 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 5816 | 0.0021 | 0.14% | 1.5013 / 1.5030 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 9525 | 0.0027 | 0.18% | 1.5026 / 1.5050 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 12525 | 0.0032 | 0.21% | 1.5031 / 1.5060 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 36134 | 0.0028 | 0.18% | 1.5050 / 1.5073 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD inactive | 10016 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD inactive | 22512 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD inactive | 21440 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD inactive | 10032 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 2737 | 0.0081 | 0.38% | 2.1353 / 2.1331 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 5769 | 0.0074 | 0.35% | 2.1342 / 2.1337 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 8391 | 0.0073 | 0.34% | 2.1338 / 2.1336 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 47103 | 0.0059 | 0.28% | 2.1332 / 2.1314 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 10154 | 0.0126 | 1.39% | 0.8986 / 0.9061 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 13663 | 0.0143 | 1.58% | 0.8996 / 0.9075 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 16085 | 0.0144 | 1.58% | 0.9012 / 0.9083 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 24098 | 0.0116 | 1.27% | 0.9052 / 0.9091 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 5816 | 0.0132 | 0.88% | 1.5077 / 1.5030 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 9525 | 0.0136 | 0.90% | 1.5099 / 1.5050 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 12525 | 0.0129 | 0.86% | 1.5090 / 1.5060 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 36134 | 0.0104 | 0.69% | 1.5049 / 1.5073 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD inactive | 10016 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD inactive | 22512 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD inactive | 21440 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_sircarB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD inactive | 10032 | 0.0000 | - | 0.0000 / 0.0000 |


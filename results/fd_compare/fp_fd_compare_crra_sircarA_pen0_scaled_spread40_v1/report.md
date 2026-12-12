# Damped fictitious play (general CRRA) against the four-player FD reference

Game: no low-wealth penalty. Costs 18/18/18/18, risk aversions 0.8/0.8/0.8/0.8. Reward 3, block rate 51.3772. FD-active players (FD action RMS above 0.01): P1, P2, P3, P4; "active" pools them.

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_sircarA_pen0_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_sircarA_pen0_p61.pt` (64000 states, 0 with some wealth below 0.05; blocks sampled poisson), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_sircarA_pen0_p31_m64_v1` | 31 | 64 | 0.23%, 0.23%, 0.23%, 0.23% | 0.23% |
| `fd_general_4p_sircarA_pen0_p41_m64_v1` | 41 | 64 | 0.11%, 0.11%, 0.11%, 0.11% | 0.11% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | active | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---:|---|---:|---:|
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.80%, 0.36%, 0.46%, 0.52% | 0.56% | 0.57% | 0.56% | 0.0127, 0.0057, 0.0072, 0.0082 | n/a | 0.66% |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 1.35%, 0.45%, 0.68%, 0.57% | 0.84% | 0.91% | 0.84% | 0.0215, 0.0071, 0.0108, 0.0090 | n/a | 0.94% |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.58%, 0.44%, 0.33%, 0.55% | 0.49% | 0.46% | 0.49% | 0.0093, 0.0071, 0.0052, 0.0088 | n/a | 0.64% |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.51%, 0.40%, 0.28%, 0.34% | 0.39% | 0.41% | 0.39% | 0.0080, 0.0064, 0.0045, 0.0053 | n/a | 0.48% |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.43%, 0.40%, 0.42%, 0.36% | 0.40% | 0.42% | 0.40% | 0.0069, 0.0063, 0.0067, 0.0057 | n/a | 0.65% |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.69%, 0.42%, 0.27%, 0.52% | 0.50% | 0.49% | 0.50% | 0.0110, 0.0067, 0.0043, 0.0083 | n/a | 0.50% |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.28%, 0.56%, 0.33%, 0.25% | 0.37% | 0.41% | 0.37% | 0.0044, 0.0088, 0.0052, 0.0039 | n/a | 0.56% |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.42%, 0.45%, 0.24%, 0.33% | 0.37% | 0.38% | 0.37% | 0.0066, 0.0072, 0.0038, 0.0053 | n/a | 0.47% |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.20%, 0.66%, 0.55%, 0.46% | 0.50% | 0.51% | 0.50% | 0.0031, 0.0105, 0.0088, 0.0073 | n/a | 0.78% |

FD action RMS on these states (players 1-4): 1.5880, 1.5881, 1.5881, 1.5881.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | active | all | P4 abs. RMS |
|---|---:|---:|---:|---:|---:|
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 1 | 68.65% | 67.68% | 67.68% | 1.0272 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 2 | 30.06% | 29.86% | 29.86% | 0.4646 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 3 | 19.05% | 18.12% | 18.12% | 0.2379 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 4 | 10.77% | 9.96% | 9.96% | 0.1108 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 5 | 7.49% | 7.15% | 7.15% | 0.0957 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 6 | 5.72% | 5.53% | 5.53% | 0.0775 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 7 | 4.48% | 4.46% | 4.46% | 0.0699 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 8 | 3.98% | 3.97% | 3.97% | 0.0625 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 9 | 3.86% | 3.92% | 3.92% | 0.0646 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 10 | 2.85% | 3.11% | 3.11% | 0.0601 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 11 | 2.91% | 3.00% | 3.00% | 0.0515 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 12 | 3.15% | 3.09% | 3.09% | 0.0460 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 13 | 2.38% | 2.44% | 2.44% | 0.0416 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 14 | 2.36% | 2.38% | 2.38% | 0.0386 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 15 | 2.11% | 2.21% | 2.21% | 0.0394 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 16 | 1.93% | 2.01% | 2.01% | 0.0353 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 17 | 1.57% | 1.70% | 1.70% | 0.0326 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 18 | 1.50% | 1.71% | 1.71% | 0.0353 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 19 | 1.80% | 2.00% | 2.00% | 0.0397 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 20 | 1.64% | 1.73% | 1.73% | 0.0314 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 21 | 1.71% | 1.71% | 1.71% | 0.0269 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 22 | 1.47% | 1.74% | 1.74% | 0.0375 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 23 | 1.64% | 1.62% | 1.62% | 0.0247 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 24 | 1.03% | 1.17% | 1.17% | 0.0242 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 25 | 1.24% | 1.30% | 1.30% | 0.0232 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 26 | 1.09% | 1.31% | 1.31% | 0.0287 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 27 | 1.12% | 1.17% | 1.17% | 0.0208 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 28 | 0.98% | 1.15% | 1.15% | 0.0247 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 29 | 0.77% | 0.85% | 0.85% | 0.0164 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 30 | 0.92% | 0.99% | 0.99% | 0.0185 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 31 | 0.81% | 0.86% | 0.86% | 0.0159 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 32 | 0.92% | 0.91% | 0.91% | 0.0141 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 33 | 0.78% | 0.85% | 0.85% | 0.0165 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 34 | 0.70% | 0.85% | 0.85% | 0.0189 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 35 | 0.67% | 0.68% | 0.68% | 0.0111 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 36 | 0.69% | 0.70% | 0.70% | 0.0116 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 37 | 0.71% | 0.73% | 0.73% | 0.0126 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 38 | 0.66% | 0.66% | 0.66% | 0.0103 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 39 | 0.62% | 0.65% | 0.65% | 0.0116 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 40 | 0.64% | 0.65% | 0.65% | 0.0108 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 41 | 0.71% | 0.69% | 0.69% | 0.0099 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 42 | 0.77% | 0.73% | 0.73% | 0.0090 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 43 | 0.79% | 0.72% | 0.72% | 0.0075 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 44 | 0.86% | 0.78% | 0.78% | 0.0077 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 45 | 0.63% | 0.58% | 0.58% | 0.0065 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 46 | 0.67% | 0.64% | 0.64% | 0.0083 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 47 | 0.69% | 0.65% | 0.65% | 0.0081 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 48 | 0.53% | 0.50% | 0.50% | 0.0061 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 49 | 0.63% | 0.59% | 0.59% | 0.0069 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 50 | 0.62% | 0.57% | 0.57% | 0.0061 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 51 | 0.78% | 0.76% | 0.76% | 0.0116 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 52 | 0.79% | 0.70% | 0.70% | 0.0058 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 53 | 0.79% | 0.71% | 0.71% | 0.0062 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 54 | 0.73% | 0.67% | 0.67% | 0.0070 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 55 | 0.70% | 0.65% | 0.65% | 0.0067 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 56 | 0.66% | 0.60% | 0.60% | 0.0053 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 57 | 0.61% | 0.61% | 0.61% | 0.0094 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 58 | 0.49% | 0.45% | 0.45% | 0.0051 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 59 | 0.46% | 0.49% | 0.49% | 0.0088 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | 60 | 0.57% | 0.56% | 0.56% | 0.0082 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 1 | 63.10% | 62.33% | 62.33% | 0.9522 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 2 | 23.68% | 24.72% | 24.72% | 0.4383 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 3 | 15.64% | 14.15% | 14.15% | 0.1306 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 4 | 9.19% | 8.20% | 8.20% | 0.0629 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 5 | 6.76% | 6.09% | 6.09% | 0.0534 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 6 | 5.45% | 4.80% | 4.80% | 0.0287 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 7 | 4.80% | 4.21% | 4.21% | 0.0205 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 8 | 4.27% | 3.74% | 3.74% | 0.0183 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 9 | 3.93% | 3.44% | 3.44% | 0.0157 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 10 | 3.74% | 3.27% | 3.27% | 0.0140 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 11 | 3.29% | 2.91% | 2.91% | 0.0194 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 12 | 3.20% | 2.83% | 2.83% | 0.0182 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 13 | 2.98% | 2.61% | 2.61% | 0.0116 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 14 | 2.70% | 2.36% | 2.36% | 0.0105 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 15 | 2.44% | 2.14% | 2.14% | 0.0106 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 16 | 2.36% | 2.07% | 2.07% | 0.0092 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 17 | 2.29% | 2.01% | 2.01% | 0.0105 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 18 | 1.89% | 1.69% | 1.69% | 0.0127 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 19 | 1.71% | 1.54% | 1.54% | 0.0132 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 20 | 1.66% | 1.46% | 1.46% | 0.0077 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 21 | 1.75% | 1.55% | 1.55% | 0.0093 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 22 | 1.50% | 1.32% | 1.32% | 0.0072 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 23 | 1.14% | 1.03% | 1.03% | 0.0093 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 24 | 1.24% | 1.18% | 1.18% | 0.0155 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 25 | 1.18% | 1.06% | 1.06% | 0.0089 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 26 | 1.02% | 0.95% | 0.95% | 0.0108 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 27 | 1.10% | 1.12% | 1.12% | 0.0189 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 28 | 1.00% | 1.04% | 1.04% | 0.0182 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 29 | 1.19% | 1.07% | 1.07% | 0.0090 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 30 | 1.18% | 1.06% | 1.06% | 0.0088 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 31 | 0.97% | 0.87% | 0.87% | 0.0068 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 32 | 0.69% | 0.64% | 0.64% | 0.0069 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 33 | 0.72% | 0.67% | 0.67% | 0.0084 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 34 | 0.73% | 0.80% | 0.80% | 0.0159 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 35 | 1.00% | 1.05% | 1.05% | 0.0189 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 36 | 0.79% | 0.82% | 0.82% | 0.0145 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 37 | 0.98% | 0.90% | 0.90% | 0.0090 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 38 | 0.97% | 0.86% | 0.86% | 0.0057 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 39 | 0.71% | 0.65% | 0.65% | 0.0067 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 40 | 0.67% | 0.64% | 0.64% | 0.0081 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 41 | 0.52% | 0.51% | 0.51% | 0.0081 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 42 | 0.58% | 0.56% | 0.56% | 0.0075 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 43 | 0.50% | 0.54% | 0.54% | 0.0105 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 44 | 0.75% | 0.70% | 0.70% | 0.0081 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 45 | 0.68% | 0.63% | 0.63% | 0.0065 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 46 | 0.47% | 0.54% | 0.54% | 0.0111 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 47 | 0.46% | 0.54% | 0.54% | 0.0114 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 48 | 0.55% | 0.72% | 0.72% | 0.0171 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 49 | 0.45% | 0.43% | 0.43% | 0.0063 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 50 | 0.54% | 0.50% | 0.50% | 0.0058 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 51 | 0.52% | 0.49% | 0.49% | 0.0056 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 52 | 0.59% | 0.57% | 0.57% | 0.0080 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 53 | 0.48% | 0.46% | 0.46% | 0.0063 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 54 | 0.55% | 0.51% | 0.51% | 0.0065 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 55 | 0.54% | 0.53% | 0.53% | 0.0078 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 56 | 0.45% | 0.45% | 0.45% | 0.0072 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 57 | 0.56% | 0.52% | 0.52% | 0.0058 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 58 | 0.57% | 0.54% | 0.54% | 0.0073 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 59 | 0.49% | 0.50% | 0.50% | 0.0083 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | 60 | 0.41% | 0.39% | 0.39% | 0.0053 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 1 | 65.20% | 64.96% | 64.96% | 1.0200 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 2 | 14.37% | 14.43% | 14.43% | 0.2321 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 3 | 1.52% | 1.38% | 1.38% | 0.0135 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 4 | 1.11% | 0.99% | 0.99% | 0.0077 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 5 | 0.78% | 0.77% | 0.77% | 0.0122 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 6 | 0.54% | 0.55% | 0.55% | 0.0091 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 7 | 0.50% | 0.48% | 0.48% | 0.0063 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 8 | 0.51% | 0.47% | 0.47% | 0.0052 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 9 | 0.61% | 0.59% | 0.59% | 0.0080 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 10 | 0.85% | 0.80% | 0.80% | 0.0100 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 11 | 0.89% | 0.78% | 0.78% | 0.0052 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 12 | 0.96% | 0.87% | 0.87% | 0.0078 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 13 | 0.80% | 0.71% | 0.71% | 0.0046 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 14 | 0.68% | 0.60% | 0.60% | 0.0044 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 15 | 0.75% | 0.67% | 0.67% | 0.0051 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 16 | 0.76% | 0.67% | 0.67% | 0.0043 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 17 | 0.45% | 0.43% | 0.43% | 0.0056 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 18 | 0.59% | 0.53% | 0.53% | 0.0044 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 19 | 0.52% | 0.47% | 0.47% | 0.0042 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 20 | 0.48% | 0.44% | 0.44% | 0.0041 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 21 | 0.45% | 0.41% | 0.41% | 0.0041 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 22 | 0.51% | 0.50% | 0.50% | 0.0075 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 23 | 0.81% | 0.93% | 0.93% | 0.0193 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 24 | 0.76% | 0.67% | 0.67% | 0.0042 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 25 | 0.49% | 0.60% | 0.60% | 0.0136 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 26 | 0.30% | 0.29% | 0.29% | 0.0040 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 27 | 0.32% | 0.32% | 0.32% | 0.0050 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 28 | 0.32% | 0.59% | 0.59% | 0.0166 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 29 | 0.26% | 0.28% | 0.28% | 0.0051 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 30 | 0.48% | 0.43% | 0.43% | 0.0038 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 31 | 0.62% | 0.55% | 0.55% | 0.0039 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 32 | 0.40% | 0.37% | 0.37% | 0.0039 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 33 | 0.36% | 0.34% | 0.34% | 0.0039 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 34 | 0.26% | 0.25% | 0.25% | 0.0037 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 35 | 0.63% | 0.59% | 0.59% | 0.0072 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 36 | 0.28% | 0.53% | 0.53% | 0.0149 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 37 | 0.40% | 0.64% | 0.64% | 0.0172 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 38 | 0.35% | 0.43% | 0.43% | 0.0098 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 39 | 0.35% | 0.35% | 0.35% | 0.0055 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 40 | 0.66% | 0.59% | 0.59% | 0.0039 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 41 | 0.58% | 0.54% | 0.54% | 0.0062 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 42 | 0.53% | 0.50% | 0.50% | 0.0064 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 43 | 0.51% | 0.47% | 0.47% | 0.0055 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 44 | 0.43% | 0.39% | 0.39% | 0.0041 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 45 | 0.32% | 0.32% | 0.32% | 0.0046 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 46 | 0.24% | 0.25% | 0.25% | 0.0042 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 47 | 0.29% | 0.34% | 0.34% | 0.0071 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 48 | 0.39% | 0.40% | 0.40% | 0.0071 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 49 | 0.24% | 0.30% | 0.30% | 0.0067 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 50 | 0.26% | 0.45% | 0.45% | 0.0124 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 51 | 0.40% | 0.41% | 0.41% | 0.0073 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 52 | 0.41% | 0.43% | 0.43% | 0.0080 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 53 | 0.35% | 0.51% | 0.51% | 0.0131 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 54 | 0.31% | 0.32% | 0.32% | 0.0056 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 55 | 0.49% | 0.46% | 0.46% | 0.0053 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 56 | 0.29% | 0.29% | 0.29% | 0.0046 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 57 | 0.56% | 0.50% | 0.50% | 0.0038 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 58 | 0.70% | 0.63% | 0.63% | 0.0051 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 59 | 0.51% | 0.50% | 0.50% | 0.0073 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | 60 | 0.41% | 0.37% | 0.37% | 0.0039 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 8893 | 0.0100 | 0.63% | 1.5859 / 1.5810 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 12094 | 0.0113 | 0.71% | 1.5937 / 1.5856 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 14584 | 0.0124 | 0.78% | 1.5978 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 28429 | 0.0141 | 0.89% | 1.6035 / 1.5913 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 8478 | 0.0072 | 0.45% | 1.5851 / 1.5811 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 12311 | 0.0057 | 0.36% | 1.5877 / 1.5856 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 14562 | 0.0054 | 0.34% | 1.5894 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 28649 | 0.0053 | 0.33% | 1.5932 / 1.5914 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 8480 | 0.0076 | 0.48% | 1.5796 / 1.5811 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 12152 | 0.0073 | 0.46% | 1.5861 / 1.5856 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 14646 | 0.0075 | 0.48% | 1.5895 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 28722 | 0.0069 | 0.44% | 1.5925 / 1.5913 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD active | 8794 | 0.0096 | 0.61% | 1.5740 / 1.5811 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD active | 12259 | 0.0094 | 0.59% | 1.5788 / 1.5857 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD active | 14538 | 0.0087 | 0.55% | 1.5819 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD active | 28409 | 0.0068 | 0.43% | 1.5874 / 1.5913 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 8893 | 0.0074 | 0.47% | 1.5786 / 1.5810 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 12094 | 0.0069 | 0.43% | 1.5829 / 1.5856 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 14584 | 0.0071 | 0.44% | 1.5839 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 28429 | 0.0091 | 0.57% | 1.5838 / 1.5913 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 8478 | 0.0069 | 0.44% | 1.5824 / 1.5811 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 12311 | 0.0066 | 0.42% | 1.5862 / 1.5856 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 14562 | 0.0064 | 0.40% | 1.5891 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 28649 | 0.0061 | 0.38% | 1.5941 / 1.5914 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 8480 | 0.0045 | 0.29% | 1.5803 / 1.5811 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 12152 | 0.0045 | 0.28% | 1.5836 / 1.5856 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 14646 | 0.0050 | 0.31% | 1.5857 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 28722 | 0.0042 | 0.26% | 1.5897 / 1.5913 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD active | 8794 | 0.0058 | 0.36% | 1.5844 / 1.5811 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD active | 12259 | 0.0042 | 0.26% | 1.5862 / 1.5857 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD active | 14538 | 0.0045 | 0.28% | 1.5862 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD active | 28409 | 0.0060 | 0.38% | 1.5871 / 1.5913 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 8893 | 0.0040 | 0.25% | 1.5785 / 1.5810 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 12094 | 0.0043 | 0.27% | 1.5826 / 1.5856 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 14584 | 0.0045 | 0.28% | 1.5846 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 28429 | 0.0045 | 0.29% | 1.5877 / 1.5913 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 8478 | 0.0110 | 0.69% | 1.5907 / 1.5811 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 12311 | 0.0104 | 0.66% | 1.5947 / 1.5856 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 14562 | 0.0094 | 0.59% | 1.5961 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 28649 | 0.0068 | 0.43% | 1.5968 / 1.5914 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 8480 | 0.0077 | 0.49% | 1.5745 / 1.5811 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 12152 | 0.0062 | 0.39% | 1.5807 / 1.5856 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 14646 | 0.0051 | 0.32% | 1.5845 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 28722 | 0.0036 | 0.23% | 1.5899 / 1.5913 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD active | 8794 | 0.0065 | 0.41% | 1.5862 / 1.5811 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD active | 12259 | 0.0044 | 0.28% | 1.5886 / 1.5857 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD active | 14538 | 0.0033 | 0.21% | 1.5892 / 1.5880 |
| `fpg4_crra_sircarA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD active | 28409 | 0.0028 | 0.18% | 1.5908 / 1.5913 |


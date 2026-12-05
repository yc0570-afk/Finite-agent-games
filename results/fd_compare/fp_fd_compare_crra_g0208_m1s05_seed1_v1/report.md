# Damped fictitious play (general CRRA) against the four-player FD reference

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_g0208_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_g0208_m1s05_p61.pt` (64000 states, 1 with some wealth below 0.05), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_g0208_p31_m64_v1` | 31 | 64 | 4.84%, 4.59%, 2.13%, n/a | 4.32% |
| `fd_general_4p_g0208_p41_m64_v1` | 41 | 64 | 1.98%, 1.85%, 0.81%, n/a | 1.76% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---|---:|---:|
| `fpg4_crra_eta05_mixed_phys_seed1_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 6.75%, 5.25%, 2.33%, n/a | 5.84% | 5.84% | 0.0821, 0.0261, 0.0171, 0.0000 | 21.26% | 8.49% |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 6.76%, 5.08%, 2.31%, n/a | 5.82% | 5.82% | 0.0822, 0.0252, 0.0169, 0.0000 | 21.02% | 8.23% |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 6.76%, 5.45%, 2.91%, n/a | 5.92% | 5.92% | 0.0822, 0.0270, 0.0213, 0.0000 | 21.53% | 8.78% |

FD action RMS on these states (players 1-4): 1.2160, 0.4965, 0.7320, 0.0000.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | all | P4 abs. RMS |
|---|---:|---:|---:|---:|
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 1 | 340.78% | 342.59% | 0.5298 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 2 | 147.19% | 148.24% | 0.2650 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 3 | 73.26% | 73.79% | 0.1326 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 4 | 43.47% | 43.69% | 0.0663 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 5 | 26.36% | 26.45% | 0.0332 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 6 | 16.45% | 16.48% | 0.0166 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 7 | 11.26% | 11.27% | 0.0083 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 8 | 8.63% | 8.63% | 0.0042 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 9 | 7.36% | 7.36% | 0.0021 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 10 | 6.50% | 6.50% | 0.0015 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 11 | 6.67% | 6.68% | 0.0007 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 12 | 6.47% | 6.47% | 0.0005 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 13 | 6.41% | 6.41% | 0.0007 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 14 | 6.66% | 6.66% | 0.0005 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 15 | 6.78% | 6.78% | 0.0004 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 16 | 6.86% | 6.86% | 0.0003 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 17 | 6.93% | 6.93% | 0.0002 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 18 | 7.02% | 7.02% | 0.0002 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 19 | 7.37% | 7.37% | 0.0002 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 20 | 7.35% | 7.35% | 0.0001 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 21 | 7.57% | 7.57% | 0.0001 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 22 | 7.66% | 7.66% | 0.0001 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 23 | 7.59% | 7.59% | 0.0001 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 24 | 7.76% | 7.76% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 25 | 8.08% | 8.08% | 0.0006 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 26 | 8.16% | 8.16% | 0.0004 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 27 | 8.23% | 8.23% | 0.0002 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 28 | 8.34% | 8.34% | 0.0002 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 29 | 8.35% | 8.35% | 0.0001 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 30 | 8.52% | 8.52% | 0.0001 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 31 | 8.36% | 8.36% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 32 | 8.34% | 8.34% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 33 | 8.43% | 8.43% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 34 | 8.29% | 8.29% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 35 | 8.39% | 8.39% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 36 | 8.09% | 8.09% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 37 | 7.78% | 7.78% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 38 | 7.87% | 7.87% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 39 | 8.20% | 8.20% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 40 | 8.00% | 8.00% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 41 | 7.71% | 7.71% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 42 | 7.62% | 7.62% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 43 | 7.52% | 7.52% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 44 | 7.61% | 7.61% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 45 | 7.30% | 7.30% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 46 | 7.33% | 7.33% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 47 | 7.43% | 7.43% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 48 | 7.09% | 7.09% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 49 | 6.70% | 6.70% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 50 | 6.53% | 6.53% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 51 | 6.57% | 6.57% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 52 | 6.50% | 6.50% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 53 | 6.78% | 6.78% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 54 | 6.40% | 6.40% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 55 | 6.00% | 6.00% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 56 | 6.07% | 6.07% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 57 | 5.77% | 5.77% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 58 | 6.08% | 6.08% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 59 | 5.92% | 5.92% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | 60 | 5.84% | 5.84% | 0.0000 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P1 | [0, 0.05) | FD active | 1 | 0.2678 | 34.29% | 0.5132 / 0.7810 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P1 | [0.05, 0.2) | FD active | 461 | 0.1839 | 18.76% | 0.7963 / 0.9762 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P1 | [0.2, 0.5) | FD active | 7336 | 0.1477 | 13.01% | 0.9989 / 1.1343 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P1 | [0.5, inf) | FD active | 56202 | 0.0674 | 5.49% | 1.1706 / 1.2277 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P2 | [0.05, 0.2) | FD active | 109 | 0.0498 | 23.92% | 0.2439 / 0.2027 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P2 | [0.2, 0.5) | FD active | 8630 | 0.0357 | 9.85% | 0.3837 / 0.3580 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P2 | [0.5, inf) | FD active | 55261 | 0.0241 | 4.69% | 0.5212 / 0.5108 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P3 | [0.05, 0.2) | FD active | 206 | 0.0460 | 17.12% | 0.3074 / 0.2646 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P3 | [0.2, 0.5) | FD active | 8231 | 0.0336 | 6.32% | 0.5545 / 0.5268 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P3 | [0.5, inf) | FD active | 55563 | 0.0127 | 1.67% | 0.7600 / 0.7548 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P4 | [0.2, 0.5) | FD inactive | 6832 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed1_v1` | P4 | [0.5, inf) | FD inactive | 57120 | 0.0000 | - | 0.0000 / 0.0000 |


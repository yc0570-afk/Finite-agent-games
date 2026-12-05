# Damped fictitious play (general CRRA) against the four-player FD reference

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_g0208_pen10_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_g0208_m1s05_pen10_p61.pt` (64000 states, 0 with some wealth below 0.05), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_g0208_pen10_p31_m64_v1` | 31 | 64 | 5.56%, 6.60%, 3.08%, 278.01% | 5.21% |
| `fd_general_4p_g0208_pen10_p41_m64_v1` | 41 | 64 | 2.43%, 2.47%, 1.34%, 103.75% | 2.22% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---|---:|---:|
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 2.32%, 3.11%, 2.17%, 100.00% | 2.39% | 2.39% | 0.0280, 0.0156, 0.0159, 0.0001 | n/a | 2.83% |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 2.66%, 2.91%, 2.41%, 100.00% | 2.63% | 2.63% | 0.0321, 0.0146, 0.0177, 0.0001 | n/a | 2.97% |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 2.16%, 3.34%, 2.02%, 100.00% | 2.29% | 2.29% | 0.0261, 0.0167, 0.0149, 0.0001 | n/a | 2.81% |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 5.46%, 3.49%, 2.38%, 100.00% | 4.70% | 4.70% | 0.0659, 0.0175, 0.0175, 0.0001 | n/a | 5.44% |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 5.91%, 3.66%, 2.90%, 100.00% | 5.11% | 5.11% | 0.0714, 0.0184, 0.0213, 0.0001 | n/a | 5.78% |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 5.14%, 3.40%, 2.15%, 100.00% | 4.42% | 4.42% | 0.0621, 0.0170, 0.0158, 0.0001 | n/a | 5.21% |

FD action RMS on these states (players 1-4): 1.2074, 0.5008, 0.7349, 0.0001.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | all | P4 abs. RMS |
|---|---:|---:|---:|---:|
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 1 | 263.27% | 266.77% | 0.6460 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 2 | 109.87% | 111.96% | 0.3231 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 3 | 53.81% | 54.88% | 0.1616 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 4 | 31.45% | 31.91% | 0.0809 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 5 | 19.02% | 19.21% | 0.0405 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 6 | 11.94% | 12.02% | 0.0202 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 7 | 8.20% | 8.23% | 0.0101 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 8 | 6.57% | 6.58% | 0.0051 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 9 | 5.42% | 5.42% | 0.0025 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 10 | 4.69% | 4.69% | 0.0013 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 11 | 4.11% | 4.11% | 0.0006 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 12 | 3.78% | 3.78% | 0.0003 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 13 | 3.43% | 3.43% | 0.0002 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 14 | 3.43% | 3.43% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 15 | 3.40% | 3.40% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 16 | 3.31% | 3.31% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 17 | 3.32% | 3.32% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 18 | 3.15% | 3.15% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 19 | 3.10% | 3.10% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 20 | 2.83% | 2.83% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 21 | 2.71% | 2.71% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 22 | 2.88% | 2.88% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 23 | 2.80% | 2.80% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 24 | 2.81% | 2.81% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 25 | 2.67% | 2.67% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 26 | 2.60% | 2.60% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 27 | 2.71% | 2.71% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 28 | 2.68% | 2.68% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 29 | 2.73% | 2.73% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 30 | 2.63% | 2.63% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 31 | 2.56% | 2.56% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 32 | 2.46% | 2.46% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 33 | 3.03% | 3.03% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 34 | 2.66% | 2.66% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 35 | 2.71% | 2.71% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 36 | 3.05% | 3.05% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 37 | 2.50% | 2.50% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 38 | 2.52% | 2.52% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 39 | 2.76% | 2.76% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 40 | 2.42% | 2.42% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 41 | 2.25% | 2.25% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 42 | 2.47% | 2.47% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 43 | 2.68% | 2.68% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 44 | 2.40% | 2.40% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 45 | 2.57% | 2.57% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 46 | 2.68% | 2.68% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 47 | 2.29% | 2.29% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 48 | 2.38% | 2.38% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 49 | 2.25% | 2.25% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 50 | 2.25% | 2.25% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 51 | 2.68% | 2.68% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 52 | 2.46% | 2.46% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 53 | 2.72% | 2.72% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 54 | 2.46% | 2.46% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 55 | 2.66% | 2.66% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 56 | 2.92% | 2.92% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 57 | 2.34% | 2.34% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 58 | 2.34% | 2.34% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 59 | 2.29% | 2.29% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | 60 | 2.39% | 2.39% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 1 | 263.26% | 266.76% | 0.6460 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 2 | 109.68% | 111.77% | 0.3231 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 3 | 53.46% | 54.54% | 0.1616 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 4 | 30.94% | 31.41% | 0.0809 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 5 | 18.16% | 18.36% | 0.0405 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 6 | 11.05% | 11.13% | 0.0202 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 7 | 7.47% | 7.50% | 0.0101 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 8 | 5.84% | 5.85% | 0.0051 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 9 | 5.29% | 5.30% | 0.0025 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 10 | 4.99% | 4.99% | 0.0013 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 11 | 4.97% | 4.98% | 0.0006 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 12 | 5.09% | 5.09% | 0.0003 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 13 | 4.74% | 4.74% | 0.0002 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 14 | 4.66% | 4.66% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 15 | 4.57% | 4.57% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 16 | 4.99% | 4.99% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 17 | 4.68% | 4.68% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 18 | 4.62% | 4.62% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 19 | 4.64% | 4.64% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 20 | 4.65% | 4.65% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 21 | 4.51% | 4.51% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 22 | 4.45% | 4.45% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 23 | 4.35% | 4.35% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 24 | 4.35% | 4.35% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 25 | 4.58% | 4.58% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 26 | 4.59% | 4.59% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 27 | 4.51% | 4.51% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 28 | 4.20% | 4.20% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 29 | 4.39% | 4.39% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 30 | 4.36% | 4.36% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 31 | 4.39% | 4.39% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 32 | 4.45% | 4.45% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 33 | 4.33% | 4.33% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 34 | 4.40% | 4.40% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 35 | 4.25% | 4.25% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 36 | 4.18% | 4.18% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 37 | 4.22% | 4.22% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 38 | 4.30% | 4.30% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 39 | 4.25% | 4.25% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 40 | 4.35% | 4.35% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 41 | 4.31% | 4.31% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 42 | 4.15% | 4.15% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 43 | 4.26% | 4.26% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 44 | 4.32% | 4.32% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 45 | 4.33% | 4.33% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 46 | 4.35% | 4.35% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 47 | 4.41% | 4.41% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 48 | 4.32% | 4.32% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 49 | 4.30% | 4.30% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 50 | 4.33% | 4.33% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 51 | 4.44% | 4.44% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 52 | 4.42% | 4.42% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 53 | 4.21% | 4.21% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 54 | 4.20% | 4.20% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 55 | 4.17% | 4.17% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 56 | 4.26% | 4.26% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 57 | 4.14% | 4.14% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 58 | 4.23% | 4.23% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 59 | 4.42% | 4.42% | 0.0001 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | 60 | 4.70% | 4.70% | 0.0001 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.05, 0.2) | FD active | 235 | 0.1836 | 44.43% | 0.5176 / 0.3670 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.2, 0.5) | FD active | 7871 | 0.0423 | 4.02% | 1.0329 / 1.0426 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.5, inf) | FD active | 55894 | 0.0225 | 1.83% | 1.2111 / 1.2294 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.05, 0.2) | FD active | 63 | 0.0921 | 103.86% | 0.1648 / 0.0807 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8661 | 0.0191 | 5.22% | 0.3477 / 0.3600 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.5, inf) | FD active | 55276 | 0.0146 | 2.82% | 0.5032 / 0.5145 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD active | 167 | 0.1226 | 113.43% | 0.2071 / 0.0889 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.2, 0.5) | FD active | 8311 | 0.0181 | 3.38% | 0.5188 / 0.5280 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.5, inf) | FD active | 55522 | 0.0141 | 1.85% | 0.7525 / 0.7577 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 6832 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD active | 8 | 0.0098 | 100.00% | 0.0000 / 0.0089 |
| `fpg4_crra_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD inactive | 57112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P1 | [0.05, 0.2) | FD active | 235 | 0.2553 | 61.79% | 0.5824 / 0.3670 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P1 | [0.2, 0.5) | FD active | 7871 | 0.1420 | 13.47% | 1.0985 / 1.0426 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P1 | [0.5, inf) | FD active | 55894 | 0.0432 | 3.51% | 1.1881 / 1.2294 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P2 | [0.05, 0.2) | FD active | 63 | 0.0852 | 96.14% | 0.1581 / 0.0807 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8661 | 0.0180 | 4.91% | 0.3634 / 0.3600 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P2 | [0.5, inf) | FD active | 55276 | 0.0172 | 3.31% | 0.5116 / 0.5145 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P3 | [0.05, 0.2) | FD active | 167 | 0.1359 | 125.82% | 0.2216 / 0.0889 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P3 | [0.2, 0.5) | FD active | 8311 | 0.0275 | 5.14% | 0.5440 / 0.5280 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P3 | [0.5, inf) | FD active | 55522 | 0.0135 | 1.78% | 0.7629 / 0.7577 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 6832 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P4 | [0.5, inf) | FD active | 8 | 0.0098 | 100.00% | 0.0000 / 0.0089 |
| `fpg4_crra_pen10_eta05_mixed_vo_seed0_v1` | P4 | [0.5, inf) | FD inactive | 57112 | 0.0000 | - | 0.0000 / 0.0000 |


# Damped fictitious play (general CRRA) against the four-player FD reference

Game: low-wealth penalty M = 10 below L = 0.2. Costs 0.2/0.25/1.2/1.2, risk aversions 0.2/0.4/0.6/0.8. FD-active players (FD action RMS above 0.01): P1, P2; "active" pools them.

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_m1s05_pen10_p61.pt` (64000 states, 0 with some wealth below 0.05), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_p31_m64_v1` | 31 | 64 | 5.51%, 4.58%, 238.35%, 60.84% | 5.19% |
| `fd_general_4p_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_p41_m64_v1` | 41 | 64 | 2.37%, 1.96%, 244.39%, 97.26% | 2.23% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | active | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---:|---|---:|---:|
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 3.51%, 3.53%, 100.00%, 100.00% | 3.52% | 3.52% | 3.52% | 0.0419, 0.0319, 0.0003, 0.0003 | n/a | 4.19% |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 4.09%, 4.33%, 100.00%, 100.00% | 4.18% | 4.18% | 4.18% | 0.0488, 0.0391, 0.0003, 0.0003 | n/a | 4.65% |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 3.02%, 3.25%, 100.00%, 100.00% | 3.10% | 3.10% | 3.10% | 0.0360, 0.0294, 0.0003, 0.0003 | n/a | 3.98% |

FD action RMS on these states (players 1-4): 1.1933, 0.9037, 0.0003, 0.0003.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | active | all | P4 abs. RMS |
|---|---:|---:|---:|---:|---:|
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 1 | 224.08% | 220.22% | 225.17% | 0.3301 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 2 | 95.09% | 92.80% | 95.72% | 0.1652 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 3 | 45.35% | 44.15% | 45.68% | 0.0827 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 4 | 24.06% | 23.50% | 24.22% | 0.0414 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 5 | 13.34% | 13.09% | 13.41% | 0.0207 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 6 | 8.00% | 7.90% | 8.03% | 0.0104 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 7 | 5.47% | 5.43% | 5.48% | 0.0052 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 8 | 4.59% | 4.58% | 4.60% | 0.0026 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 9 | 4.38% | 4.37% | 4.38% | 0.0013 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 10 | 4.57% | 4.57% | 4.57% | 0.0007 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 11 | 4.19% | 4.19% | 4.19% | 0.0005 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 12 | 3.99% | 3.99% | 3.99% | 0.0004 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 13 | 3.89% | 3.89% | 3.89% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 14 | 3.72% | 3.72% | 3.72% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 15 | 3.87% | 3.87% | 3.87% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 16 | 3.76% | 3.76% | 3.76% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 17 | 3.62% | 3.62% | 3.62% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 18 | 3.80% | 3.80% | 3.80% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 19 | 3.61% | 3.61% | 3.61% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 20 | 3.93% | 3.93% | 3.93% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 21 | 3.71% | 3.71% | 3.71% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 22 | 3.42% | 3.42% | 3.42% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 23 | 3.41% | 3.41% | 3.41% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 24 | 3.63% | 3.63% | 3.63% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 25 | 3.83% | 3.83% | 3.83% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 26 | 3.73% | 3.73% | 3.73% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 27 | 3.50% | 3.50% | 3.50% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 28 | 3.65% | 3.65% | 3.65% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 29 | 3.66% | 3.66% | 3.66% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 30 | 3.55% | 3.55% | 3.55% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 31 | 3.44% | 3.44% | 3.44% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 32 | 3.80% | 3.80% | 3.80% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 33 | 3.83% | 3.83% | 3.83% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 34 | 3.77% | 3.77% | 3.77% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 35 | 3.70% | 3.70% | 3.70% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 36 | 3.36% | 3.36% | 3.36% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 37 | 3.52% | 3.52% | 3.52% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 38 | 3.74% | 3.74% | 3.74% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 39 | 3.37% | 3.37% | 3.37% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 40 | 3.19% | 3.19% | 3.19% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 41 | 3.28% | 3.28% | 3.28% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 42 | 3.47% | 3.47% | 3.47% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 43 | 3.46% | 3.46% | 3.46% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 44 | 3.66% | 3.66% | 3.66% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 45 | 3.40% | 3.40% | 3.40% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 46 | 3.70% | 3.70% | 3.70% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 47 | 3.50% | 3.50% | 3.50% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 48 | 3.55% | 3.55% | 3.55% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 49 | 3.46% | 3.46% | 3.46% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 50 | 3.57% | 3.57% | 3.57% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 51 | 3.12% | 3.12% | 3.12% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 52 | 3.27% | 3.27% | 3.27% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 53 | 3.41% | 3.41% | 3.41% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 54 | 3.25% | 3.25% | 3.25% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 55 | 3.35% | 3.35% | 3.35% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 56 | 3.20% | 3.20% | 3.20% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 57 | 3.22% | 3.22% | 3.22% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 58 | 2.94% | 2.94% | 2.94% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 59 | 3.10% | 3.10% | 3.10% | 0.0003 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | 60 | 3.52% | 3.52% | 3.52% | 0.0003 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.05, 0.2) | FD active | 264 | 0.1322 | 26.07% | 0.5595 / 0.4700 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.2, 0.5) | FD active | 7175 | 0.0480 | 4.44% | 1.0510 / 1.0735 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.5, inf) | FD active | 56561 | 0.0402 | 3.33% | 1.1767 / 1.2088 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.05, 0.2) | FD active | 237 | 0.0917 | 23.75% | 0.4452 / 0.3744 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8075 | 0.0602 | 7.70% | 0.7245 / 0.7779 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.5, inf) | FD active | 55688 | 0.0247 | 2.68% | 0.9075 / 0.9208 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.2, 0.5) | FD active | 9 | 0.0053 | 100.00% | 0.0000 / 0.0045 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 6631 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.5, inf) | FD active | 11 | 0.0238 | 100.00% | 0.0000 / 0.0202 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.5, inf) | FD inactive | 57253 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 6832 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD active | 24 | 0.0171 | 100.00% | 0.0000 / 0.0144 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD inactive | 57096 | 0.0000 | - | 0.0000 / 0.0000 |


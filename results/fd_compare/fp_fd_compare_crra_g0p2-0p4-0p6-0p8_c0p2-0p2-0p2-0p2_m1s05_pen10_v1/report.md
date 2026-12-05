# Damped fictitious play (general CRRA) against the four-player FD reference

Game: low-wealth penalty M = 10 below L = 0.2. Costs 0.2/0.2/0.2/0.2, risk aversions 0.2/0.4/0.6/0.8. FD-active players (FD action RMS above 0.01): P1, P2, P3, P4; "active" pools them.

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_m1s05_pen10_p61.pt` (64000 states, 0 with some wealth below 0.05), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_p31_m64_v1` | 31 | 64 | 8.55%, 6.22%, 4.00%, 6.28% | 6.83% |
| `fd_general_4p_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_p41_m64_v1` | 41 | 64 | 3.29%, 2.19%, 1.27%, 2.11% | 2.51% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | active | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---:|---|---:|---:|
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 3.62%, 2.28%, 2.56%, 3.34% | 3.04% | 2.98% | 3.04% | 0.0375, 0.0207, 0.0200, 0.0220 | n/a | 3.06% |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 3.48%, 2.20%, 2.70%, 4.30% | 3.16% | 2.92% | 3.16% | 0.0360, 0.0200, 0.0211, 0.0283 | n/a | 3.01% |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 3.79%, 2.46%, 2.54%, 2.67% | 3.05% | 3.12% | 3.05% | 0.0392, 0.0224, 0.0199, 0.0176 | n/a | 3.21% |

FD action RMS on these states (players 1-4): 1.0348, 0.9085, 0.7825, 0.6575.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | active | all | P4 abs. RMS |
|---|---:|---:|---:|---:|---:|
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 1 | 303.05% | 297.00% | 297.00% | 1.7039 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 2 | 120.78% | 118.61% | 118.61% | 0.6914 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 3 | 53.65% | 53.27% | 53.27% | 0.3352 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 4 | 34.01% | 33.70% | 33.70% | 0.2093 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 5 | 22.42% | 22.16% | 22.16% | 0.1354 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 6 | 15.76% | 15.45% | 15.45% | 0.0889 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 7 | 11.83% | 11.42% | 11.42% | 0.0569 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 8 | 9.73% | 9.32% | 9.32% | 0.0424 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 9 | 8.48% | 8.08% | 8.08% | 0.0342 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 10 | 7.39% | 7.08% | 7.08% | 0.0323 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 11 | 6.88% | 6.58% | 6.58% | 0.0296 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 12 | 6.78% | 6.48% | 6.48% | 0.0282 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 13 | 6.42% | 6.14% | 6.14% | 0.0272 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 14 | 6.13% | 5.97% | 5.97% | 0.0322 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 15 | 5.97% | 5.76% | 5.76% | 0.0283 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 16 | 5.85% | 5.63% | 5.63% | 0.0276 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 17 | 5.76% | 5.57% | 5.57% | 0.0282 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 18 | 5.29% | 5.09% | 5.09% | 0.0247 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 19 | 5.19% | 5.03% | 5.03% | 0.0260 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 20 | 5.13% | 5.00% | 5.00% | 0.0276 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 21 | 4.79% | 4.72% | 4.72% | 0.0283 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 22 | 4.54% | 4.48% | 4.48% | 0.0272 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 23 | 4.46% | 4.41% | 4.41% | 0.0272 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 24 | 4.33% | 4.23% | 4.23% | 0.0239 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 25 | 4.01% | 3.98% | 3.98% | 0.0249 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 26 | 4.06% | 4.14% | 4.14% | 0.0300 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 27 | 3.91% | 3.90% | 3.90% | 0.0251 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 28 | 3.93% | 3.85% | 3.85% | 0.0217 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 29 | 3.79% | 3.69% | 3.69% | 0.0202 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 30 | 4.02% | 3.88% | 3.88% | 0.0196 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 31 | 4.02% | 3.88% | 3.88% | 0.0196 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 32 | 4.12% | 3.96% | 3.96% | 0.0187 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 33 | 3.88% | 3.77% | 3.77% | 0.0196 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 34 | 3.85% | 3.78% | 3.78% | 0.0219 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 35 | 3.63% | 3.59% | 3.59% | 0.0223 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 36 | 3.57% | 3.55% | 3.55% | 0.0228 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 37 | 3.20% | 3.33% | 3.33% | 0.0262 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 38 | 3.43% | 3.42% | 3.42% | 0.0222 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 39 | 3.17% | 3.15% | 3.15% | 0.0200 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 40 | 3.01% | 3.01% | 3.01% | 0.0199 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 41 | 3.09% | 3.03% | 3.03% | 0.0176 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 42 | 3.08% | 3.04% | 3.04% | 0.0186 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 43 | 3.07% | 3.08% | 3.08% | 0.0205 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 44 | 2.98% | 2.99% | 2.99% | 0.0200 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 45 | 3.09% | 3.10% | 3.10% | 0.0211 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 46 | 2.77% | 2.90% | 2.90% | 0.0235 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 47 | 2.97% | 2.98% | 2.98% | 0.0200 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 48 | 3.24% | 3.20% | 3.20% | 0.0191 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 49 | 3.18% | 3.20% | 3.20% | 0.0215 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 50 | 2.94% | 2.94% | 2.94% | 0.0194 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 51 | 2.96% | 2.95% | 2.95% | 0.0189 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 52 | 2.92% | 2.97% | 2.97% | 0.0215 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 53 | 2.87% | 2.90% | 2.90% | 0.0202 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 54 | 2.67% | 2.77% | 2.77% | 0.0217 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 55 | 2.73% | 2.74% | 2.74% | 0.0183 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 56 | 3.43% | 3.34% | 3.34% | 0.0179 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 57 | 3.10% | 3.07% | 3.07% | 0.0189 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 58 | 3.48% | 3.37% | 3.37% | 0.0175 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 59 | 3.12% | 3.05% | 3.05% | 0.0176 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | 60 | 2.98% | 3.04% | 3.04% | 0.0220 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.05, 0.2) | FD active | 131 | 0.2159 | 101.11% | 0.3704 / 0.1794 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.05, 0.2) | FD inactive | 22 | 0.1614 | - | 0.1534 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.2, 0.5) | FD active | 8620 | 0.0584 | 6.66% | 0.8226 / 0.8646 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.5, inf) | FD active | 55227 | 0.0312 | 2.95% | 1.0285 / 1.0573 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.05, 0.2) | FD active | 93 | 0.1655 | 99.10% | 0.3051 / 0.1542 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8892 | 0.0289 | 4.21% | 0.6567 / 0.6762 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.5, inf) | FD active | 55015 | 0.0179 | 1.90% | 0.9220 / 0.9362 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD active | 73 | 0.0455 | 72.60% | 0.0674 / 0.0572 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 48 | 0.0454 | - | 0.0345 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.2, 0.5) | FD active | 8207 | 0.0327 | 6.66% | 0.4853 / 0.4778 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.5, inf) | FD active | 55672 | 0.0173 | 2.12% | 0.8138 / 0.8088 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0021 | - | 0.0015 / 0.0000 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD active | 8074 | 0.0327 | 10.41% | 0.3072 / 0.2929 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 103 | 0.0051 | - | 0.0038 / 0.0001 |
| `fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD active | 55775 | 0.0200 | 2.88% | 0.6968 / 0.6794 |


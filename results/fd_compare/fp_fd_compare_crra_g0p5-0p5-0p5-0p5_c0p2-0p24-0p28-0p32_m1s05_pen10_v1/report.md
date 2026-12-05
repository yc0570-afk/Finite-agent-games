# Damped fictitious play (general CRRA) against the four-player FD reference

Game: low-wealth penalty M = 10 below L = 0.2. Costs 0.2/0.24/0.28/0.32, risk aversions 0.5/0.5/0.5/0.5. FD-active players (FD action RMS above 0.01): P1, P2, P3, P4; "active" pools them.

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_m1s05_pen10_p61.pt` (64000 states, 0 with some wealth below 0.05), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_p31_m64_v1` | 31 | 64 | 3.59%, 4.26%, 6.03%, 13.18% | 4.59% |
| `fd_general_4p_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_p41_m64_v1` | 41 | 64 | 1.62%, 1.51%, 1.82%, 3.87% | 1.70% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | active | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---:|---|---:|---:|
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 2.01%, 2.77%, 2.41%, 4.25% | 2.38% | 2.31% | 2.38% | 0.0219, 0.0220, 0.0121, 0.0096 | n/a | 2.83% |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 2.21%, 3.05%, 2.73%, 4.76% | 2.63% | 2.56% | 2.63% | 0.0241, 0.0242, 0.0137, 0.0107 | n/a | 3.04% |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 1.87%, 2.55%, 2.24%, 4.37% | 2.22% | 2.14% | 2.22% | 0.0204, 0.0202, 0.0113, 0.0098 | n/a | 2.68% |

FD action RMS on these states (players 1-4): 1.0917, 0.7941, 0.5025, 0.2247.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | active | all | P4 abs. RMS |
|---|---:|---:|---:|---:|---:|
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 1 | 276.29% | 284.16% | 284.16% | 1.1500 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 2 | 110.85% | 114.86% | 114.86% | 0.5041 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 3 | 50.88% | 52.31% | 52.31% | 0.2105 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 4 | 30.67% | 31.39% | 31.39% | 0.1195 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 5 | 19.54% | 20.05% | 20.05% | 0.0786 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 6 | 12.97% | 13.27% | 13.27% | 0.0503 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 7 | 8.96% | 9.21% | 9.21% | 0.0371 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 8 | 6.90% | 7.11% | 7.11% | 0.0293 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 9 | 5.55% | 5.72% | 5.72% | 0.0235 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 10 | 5.01% | 5.19% | 5.19% | 0.0227 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 11 | 4.57% | 4.73% | 4.73% | 0.0204 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 12 | 4.17% | 4.33% | 4.33% | 0.0195 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 13 | 4.11% | 4.24% | 4.24% | 0.0181 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 14 | 3.92% | 4.06% | 4.06% | 0.0177 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 15 | 3.93% | 4.08% | 4.08% | 0.0180 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 16 | 3.85% | 3.97% | 3.97% | 0.0166 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 17 | 3.77% | 3.88% | 3.88% | 0.0157 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 18 | 3.80% | 3.90% | 3.90% | 0.0153 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 19 | 3.80% | 3.88% | 3.88% | 0.0146 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 20 | 3.56% | 3.65% | 3.65% | 0.0139 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 21 | 3.49% | 3.58% | 3.58% | 0.0142 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 22 | 3.38% | 3.47% | 3.47% | 0.0139 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 23 | 3.28% | 3.38% | 3.38% | 0.0137 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 24 | 3.29% | 3.38% | 3.38% | 0.0135 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 25 | 3.13% | 3.22% | 3.22% | 0.0130 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 26 | 3.16% | 3.24% | 3.24% | 0.0126 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 27 | 2.79% | 2.90% | 2.90% | 0.0132 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 28 | 2.83% | 2.93% | 2.93% | 0.0129 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 29 | 2.70% | 2.79% | 2.79% | 0.0121 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 30 | 2.75% | 2.83% | 2.83% | 0.0117 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 31 | 2.64% | 2.73% | 2.73% | 0.0118 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 32 | 2.74% | 2.83% | 2.83% | 0.0122 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 33 | 2.69% | 2.80% | 2.80% | 0.0130 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 34 | 2.63% | 2.74% | 2.74% | 0.0125 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 35 | 2.39% | 2.51% | 2.51% | 0.0121 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 36 | 2.40% | 2.52% | 2.52% | 0.0123 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 37 | 2.40% | 2.52% | 2.52% | 0.0122 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 38 | 2.73% | 2.82% | 2.82% | 0.0118 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 39 | 2.69% | 2.76% | 2.76% | 0.0107 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 40 | 2.80% | 2.86% | 2.86% | 0.0104 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 41 | 2.57% | 2.64% | 2.64% | 0.0106 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 42 | 2.44% | 2.51% | 2.51% | 0.0104 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 43 | 2.37% | 2.44% | 2.44% | 0.0101 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 44 | 2.29% | 2.36% | 2.36% | 0.0098 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 45 | 2.28% | 2.34% | 2.34% | 0.0095 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 46 | 2.50% | 2.55% | 2.55% | 0.0094 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 47 | 2.79% | 2.83% | 2.83% | 0.0096 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 48 | 2.40% | 2.46% | 2.46% | 0.0095 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 49 | 2.17% | 2.24% | 2.24% | 0.0092 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 50 | 2.13% | 2.20% | 2.20% | 0.0095 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 51 | 2.45% | 2.51% | 2.51% | 0.0099 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 52 | 2.69% | 2.74% | 2.74% | 0.0098 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 53 | 2.16% | 2.23% | 2.23% | 0.0095 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 54 | 2.11% | 2.18% | 2.18% | 0.0090 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 55 | 2.35% | 2.40% | 2.40% | 0.0092 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 56 | 2.30% | 2.37% | 2.37% | 0.0097 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 57 | 2.15% | 2.23% | 2.23% | 0.0098 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 58 | 2.12% | 2.19% | 2.19% | 0.0094 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 59 | 2.14% | 2.22% | 2.22% | 0.0098 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | 60 | 2.31% | 2.38% | 2.38% | 0.0096 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.05, 0.2) | FD active | 153 | 0.1503 | 56.33% | 0.3644 / 0.2295 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.2, 0.5) | FD active | 8027 | 0.0397 | 4.58% | 0.8313 / 0.8567 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P1 | [0.5, inf) | FD active | 55820 | 0.0162 | 1.44% | 1.1090 / 1.1201 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.05, 0.2) | FD active | 93 | 0.1406 | 101.37% | 0.2612 / 0.1284 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8833 | 0.0234 | 3.99% | 0.5684 / 0.5783 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P2 | [0.5, inf) | FD active | 55074 | 0.0210 | 2.55% | 0.8054 / 0.8200 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD active | 67 | 0.0236 | 71.78% | 0.0489 / 0.0310 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 48 | 0.0342 | - | 0.0323 / 0.0000 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.2, 0.5) | FD active | 8086 | 0.0158 | 5.00% | 0.3106 / 0.3051 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P3 | [0.5, inf) | FD active | 55799 | 0.0114 | 2.18% | 0.5204 / 0.5181 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD active | 5777 | 0.0126 | 13.57% | 0.0651 / 0.0680 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 1625 | 0.0005 | - | 0.0003 / 0.0001 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD active | 56521 | 0.0093 | 3.94% | 0.2198 / 0.2202 |
| `fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD inactive | 29 | 0.0018 | - | 0.0018 / 0.0003 |


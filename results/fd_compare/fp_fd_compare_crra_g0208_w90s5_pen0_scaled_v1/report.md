# Damped fictitious play (general CRRA) against the four-player FD reference

Game: no low-wealth penalty. Costs 0.2/0.3/0.25/0.65, risk aversions 0.2/0.4/0.6/0.8. FD-active players (FD action RMS above 0.01): P1, P2, P3; "active" pools them.

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_g0208_pen0_w90s5_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_g0208_w90s5_pen0_p61.pt` (64000 states, 0 with some wealth below 0.05), the same states for every comparison with this FD reference.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players 1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_g0208_pen0_w90s5_p31_m64_v1` | 31 | 64 | 0.52%, 0.40%, 0.13%, n/a | 0.43% |
| `fd_general_4p_g0208_pen0_w90s5_p41_m64_v1` | 41 | 64 | 0.26%, 0.20%, 0.06%, n/a | 0.21% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | active | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---:|---|---:|---:|
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.40%, 0.56%, 0.24%, n/a | 0.38% | 0.38% | 0.38% | 0.0049, 0.0030, 0.0021, 0.0000 | n/a | 0.43% |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.45%, 0.95%, 0.23%, n/a | 0.48% | 0.48% | 0.48% | 0.0057, 0.0050, 0.0020, 0.0000 | n/a | 0.50% |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.58%, 0.48%, 0.26%, n/a | 0.49% | 0.49% | 0.49% | 0.0072, 0.0026, 0.0023, 0.0000 | n/a | 0.52% |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 0.45%, 0.44%, 0.26%, n/a | 0.40% | 0.40% | 0.40% | 0.0056, 0.0023, 0.0023, 0.0000 | n/a | 0.49% |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 0.65%, 0.55%, 0.22%, n/a | 0.54% | 0.54% | 0.54% | 0.0081, 0.0030, 0.0020, 0.0000 | n/a | 0.61% |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 0.31%, 0.38%, 0.41%, n/a | 0.35% | 0.35% | 0.35% | 0.0039, 0.0020, 0.0036, 0.0000 | n/a | 0.45% |

FD action RMS on these states (players 1-4): 1.2474, 0.5340, 0.8876, 0.0000.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | active | all | P4 abs. RMS |
|---|---:|---:|---:|---:|---:|
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 1 | 249.32% | 249.32% | 254.50% | 0.8285 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 2 | 109.64% | 109.64% | 112.58% | 0.4143 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 3 | 62.36% | 62.36% | 63.66% | 0.2072 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 4 | 37.84% | 37.84% | 38.38% | 0.1037 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 5 | 22.75% | 22.75% | 22.97% | 0.0519 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 6 | 14.00% | 14.00% | 14.09% | 0.0259 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 7 | 8.58% | 8.58% | 8.62% | 0.0130 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 8 | 5.47% | 5.47% | 5.49% | 0.0065 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 9 | 3.44% | 3.44% | 3.45% | 0.0033 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 10 | 2.27% | 2.27% | 2.27% | 0.0016 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 11 | 1.58% | 1.58% | 1.58% | 0.0008 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 12 | 1.23% | 1.23% | 1.23% | 0.0004 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 13 | 1.00% | 1.00% | 1.00% | 0.0002 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 14 | 0.89% | 0.89% | 0.89% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 15 | 0.83% | 0.83% | 0.83% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 16 | 0.69% | 0.69% | 0.69% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 17 | 0.65% | 0.65% | 0.65% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 18 | 0.62% | 0.62% | 0.62% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 19 | 0.58% | 0.58% | 0.58% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 20 | 0.59% | 0.59% | 0.59% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 21 | 0.56% | 0.56% | 0.56% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 22 | 0.68% | 0.68% | 0.68% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 23 | 0.59% | 0.59% | 0.59% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 24 | 0.76% | 0.76% | 0.76% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 25 | 0.64% | 0.64% | 0.64% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 26 | 0.62% | 0.62% | 0.62% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 27 | 0.52% | 0.52% | 0.52% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 28 | 0.55% | 0.55% | 0.55% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 29 | 0.87% | 0.87% | 0.87% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 30 | 0.90% | 0.90% | 0.90% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 31 | 0.68% | 0.68% | 0.68% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 32 | 0.59% | 0.59% | 0.59% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 33 | 0.62% | 0.62% | 0.62% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 34 | 0.54% | 0.54% | 0.54% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 35 | 0.56% | 0.56% | 0.56% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 36 | 0.48% | 0.48% | 0.48% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 37 | 0.46% | 0.46% | 0.46% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 38 | 0.41% | 0.41% | 0.41% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 39 | 0.40% | 0.40% | 0.40% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 40 | 0.36% | 0.36% | 0.36% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 41 | 0.39% | 0.39% | 0.39% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 42 | 0.40% | 0.40% | 0.40% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 43 | 0.35% | 0.35% | 0.35% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 44 | 0.45% | 0.45% | 0.45% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 45 | 0.39% | 0.39% | 0.39% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 46 | 0.39% | 0.39% | 0.39% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 47 | 0.39% | 0.39% | 0.39% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 48 | 0.40% | 0.40% | 0.40% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 49 | 0.40% | 0.40% | 0.40% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 50 | 0.36% | 0.36% | 0.36% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 51 | 0.34% | 0.34% | 0.34% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 52 | 0.43% | 0.43% | 0.43% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 53 | 0.43% | 0.43% | 0.43% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 54 | 0.50% | 0.50% | 0.50% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 55 | 0.38% | 0.38% | 0.38% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 56 | 0.49% | 0.49% | 0.49% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 57 | 0.55% | 0.55% | 0.55% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 58 | 0.57% | 0.57% | 0.57% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 59 | 0.49% | 0.49% | 0.49% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | 60 | 0.38% | 0.38% | 0.38% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 1 | 249.32% | 249.32% | 254.51% | 0.8285 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 2 | 109.61% | 109.61% | 112.55% | 0.4143 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 3 | 62.35% | 62.35% | 63.65% | 0.2072 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 4 | 37.83% | 37.83% | 38.37% | 0.1037 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 5 | 22.82% | 22.82% | 23.04% | 0.0519 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 6 | 13.96% | 13.96% | 14.06% | 0.0259 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 7 | 8.78% | 8.78% | 8.82% | 0.0130 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 8 | 5.57% | 5.57% | 5.58% | 0.0065 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 9 | 3.52% | 3.52% | 3.53% | 0.0033 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 10 | 2.34% | 2.34% | 2.34% | 0.0016 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 11 | 1.66% | 1.66% | 1.66% | 0.0008 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 12 | 1.19% | 1.19% | 1.19% | 0.0004 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 13 | 0.99% | 0.99% | 0.99% | 0.0002 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 14 | 0.83% | 0.83% | 0.83% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 15 | 0.77% | 0.77% | 0.77% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 16 | 0.67% | 0.67% | 0.67% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 17 | 0.58% | 0.58% | 0.58% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 18 | 0.60% | 0.60% | 0.60% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 19 | 0.57% | 0.57% | 0.57% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 20 | 0.53% | 0.53% | 0.53% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 21 | 0.61% | 0.61% | 0.61% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 22 | 0.50% | 0.50% | 0.50% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 23 | 0.52% | 0.52% | 0.52% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 24 | 0.53% | 0.53% | 0.53% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 25 | 0.55% | 0.55% | 0.55% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 26 | 0.52% | 0.52% | 0.52% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 27 | 0.53% | 0.53% | 0.53% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 28 | 0.50% | 0.50% | 0.50% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 29 | 0.64% | 0.64% | 0.64% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 30 | 0.56% | 0.56% | 0.56% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 31 | 0.46% | 0.46% | 0.46% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 32 | 0.42% | 0.42% | 0.42% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 33 | 0.43% | 0.43% | 0.43% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 34 | 0.74% | 0.74% | 0.74% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 35 | 0.62% | 0.62% | 0.62% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 36 | 0.46% | 0.46% | 0.46% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 37 | 0.41% | 0.41% | 0.41% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 38 | 0.47% | 0.47% | 0.47% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 39 | 0.39% | 0.39% | 0.39% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 40 | 0.36% | 0.36% | 0.36% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 41 | 0.41% | 0.41% | 0.41% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 42 | 0.50% | 0.50% | 0.50% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 43 | 0.59% | 0.59% | 0.59% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 44 | 0.41% | 0.41% | 0.41% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 45 | 0.51% | 0.51% | 0.51% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 46 | 0.89% | 0.89% | 0.89% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 47 | 0.73% | 0.73% | 0.73% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 48 | 0.52% | 0.52% | 0.52% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 49 | 0.42% | 0.42% | 0.42% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 50 | 0.43% | 0.43% | 0.43% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 51 | 0.45% | 0.45% | 0.45% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 52 | 0.52% | 0.52% | 0.52% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 53 | 0.55% | 0.55% | 0.55% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 54 | 0.43% | 0.43% | 0.43% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 55 | 0.32% | 0.32% | 0.32% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 56 | 0.50% | 0.50% | 0.50% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 57 | 0.34% | 0.34% | 0.34% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 58 | 0.36% | 0.36% | 0.36% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 59 | 0.35% | 0.35% | 0.35% | 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | 60 | 0.40% | 0.40% | 0.40% | 0.0000 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 9028 | 0.0059 | 0.47% | 1.2474 / 1.2470 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 21871 | 0.0038 | 0.30% | 1.2466 / 1.2473 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 22494 | 0.0046 | 0.37% | 1.2449 / 1.2475 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 10607 | 0.0066 | 0.53% | 1.2438 / 1.2477 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 10084 | 0.0040 | 0.75% | 0.5363 / 0.5336 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 20940 | 0.0028 | 0.53% | 0.5351 / 0.5338 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 22153 | 0.0026 | 0.48% | 0.5343 / 0.5341 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 10823 | 0.0032 | 0.59% | 0.5332 / 0.5343 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 9672 | 0.0025 | 0.29% | 0.8875 / 0.8872 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 21788 | 0.0016 | 0.19% | 0.8882 / 0.8875 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 21903 | 0.0019 | 0.22% | 0.8891 / 0.8877 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 10637 | 0.0027 | 0.31% | 0.8893 / 0.8879 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD inactive | 10016 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD inactive | 22512 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD inactive | 21440 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD inactive | 10032 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P1 | [0, 85) | FD active | 9028 | 0.0064 | 0.52% | 1.2429 / 1.2470 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P1 | [85, 90) | FD active | 21871 | 0.0048 | 0.38% | 1.2434 / 1.2473 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P1 | [90, 95) | FD active | 22494 | 0.0054 | 0.43% | 1.2429 / 1.2475 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P1 | [95, inf) | FD active | 10607 | 0.0069 | 0.55% | 1.2428 / 1.2477 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P2 | [0, 85) | FD active | 10084 | 0.0022 | 0.42% | 0.5323 / 0.5336 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P2 | [85, 90) | FD active | 20940 | 0.0022 | 0.42% | 0.5321 / 0.5338 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P2 | [90, 95) | FD active | 22153 | 0.0023 | 0.44% | 0.5321 / 0.5341 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P2 | [95, inf) | FD active | 10823 | 0.0027 | 0.50% | 0.5322 / 0.5343 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P3 | [0, 85) | FD active | 9672 | 0.0031 | 0.35% | 0.8885 / 0.8872 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P3 | [85, 90) | FD active | 21788 | 0.0019 | 0.22% | 0.8879 / 0.8875 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P3 | [90, 95) | FD active | 21903 | 0.0018 | 0.20% | 0.8876 / 0.8877 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P3 | [95, inf) | FD active | 10637 | 0.0029 | 0.32% | 0.8871 / 0.8879 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P4 | [0, 85) | FD inactive | 10016 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P4 | [85, 90) | FD inactive | 22512 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P4 | [90, 95) | FD inactive | 21440 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1` | P4 | [95, inf) | FD inactive | 10032 | 0.0000 | - | 0.0000 / 0.0000 |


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
| `fpg4_crra_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 2.58%, 9.04%, 10.35%, n/a | 6.22% | 6.22% | 0.0314, 0.0449, 0.0758, 0.0000 | 15.75% | 10.15% |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 2.29%, 9.16%, 10.65%, n/a | 6.28% | 6.28% | 0.0279, 0.0455, 0.0779, 0.0000 | 16.06% | 10.21% |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 2.95%, 8.92%, 10.06%, n/a | 6.19% | 6.19% | 0.0358, 0.0443, 0.0736, 0.0000 | 15.47% | 10.12% |
| `fpg4_crra_eta05_mixed_log_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, log coordinates, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 1.69%, 2.05%, 1.54%, n/a | 1.70% | 1.70% | 0.0206, 0.0102, 0.0112, 0.0000 | 3.86% | 2.13% |
| `fpg4_crra_eta05_mixed_log_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, log coordinates, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 1.69%, 1.99%, 1.60%, n/a | 1.71% | 1.71% | 0.0206, 0.0099, 0.0117, 0.0000 | 4.49% | 2.20% |
| `fpg4_crra_eta05_mixed_log_seed0_v1` (eta 0.5, exp actors, Sobolev beta 0.1, log coordinates, validated score, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 1.72%, 2.14%, 1.61%, n/a | 1.75% | 1.75% | 0.0209, 0.0106, 0.0118, 0.0000 | 3.34% | 2.13% |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_final | 1.72%, 2.26%, 1.54%, n/a | 1.75% | 1.75% | 0.0209, 0.0112, 0.0113, 0.0000 | 3.74% | 2.18% |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_last_best_responses | 1.64%, 2.52%, 1.66%, n/a | 1.76% | 1.76% | 0.0199, 0.0125, 0.0122, 0.0000 | 3.51% | 2.25% |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 60 rounds, complete) | simultaneous_previous_round | 1.82%, 2.10%, 1.58%, n/a | 1.80% | 1.80% | 0.0221, 0.0104, 0.0116, 0.0000 | 4.02% | 2.19% |

FD action RMS on these states (players 1-4): 1.2160, 0.4965, 0.7320, 0.0000.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | all | P4 abs. RMS |
|---|---:|---:|---:|---:|
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 1 | 262.54% | 266.02% | 0.6454 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 2 | 109.82% | 111.90% | 0.3228 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 3 | 53.99% | 55.05% | 0.1615 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 4 | 31.09% | 31.56% | 0.0808 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 5 | 17.79% | 17.99% | 0.0404 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 6 | 12.02% | 12.09% | 0.0202 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 7 | 8.95% | 8.98% | 0.0101 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 8 | 8.05% | 8.06% | 0.0051 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 9 | 7.63% | 7.63% | 0.0025 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 10 | 5.95% | 5.96% | 0.0013 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 11 | 6.09% | 6.09% | 0.0006 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 12 | 6.04% | 6.04% | 0.0003 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 13 | 7.42% | 7.42% | 0.0002 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 14 | 9.23% | 9.23% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 15 | 12.63% | 12.63% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 16 | 10.52% | 10.52% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 17 | 10.04% | 10.04% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 18 | 10.52% | 10.52% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 19 | 9.79% | 9.79% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 20 | 9.92% | 9.92% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 21 | 10.29% | 10.29% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 22 | 10.78% | 10.78% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 23 | 10.91% | 10.91% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 24 | 11.60% | 11.60% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 25 | 11.54% | 11.54% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 26 | 11.83% | 11.83% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 27 | 11.82% | 11.82% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 28 | 11.89% | 11.89% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 29 | 12.00% | 12.00% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 30 | 11.99% | 11.99% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 31 | 11.90% | 11.90% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 32 | 11.48% | 11.48% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 33 | 11.54% | 11.54% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 34 | 11.36% | 11.36% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 35 | 10.83% | 10.83% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 36 | 10.50% | 10.50% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 37 | 10.22% | 10.22% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 38 | 10.14% | 10.14% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 39 | 9.81% | 9.81% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 40 | 8.94% | 8.94% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 41 | 8.42% | 8.42% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 42 | 7.85% | 7.85% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 43 | 7.64% | 7.64% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 44 | 7.24% | 7.24% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 45 | 6.69% | 6.69% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 46 | 6.13% | 6.13% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 47 | 5.62% | 5.62% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 48 | 5.27% | 5.27% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 49 | 4.85% | 4.85% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 50 | 4.81% | 4.81% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 51 | 4.84% | 4.84% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 52 | 4.92% | 4.92% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 53 | 4.98% | 4.98% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 54 | 5.16% | 5.16% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 55 | 5.38% | 5.38% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 56 | 5.73% | 5.73% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 57 | 5.89% | 5.89% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 58 | 6.02% | 6.02% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 59 | 6.19% | 6.19% | 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | 60 | 6.22% | 6.22% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 1 | 262.53% | 266.02% | 0.6454 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 2 | 109.80% | 111.88% | 0.3228 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 3 | 53.76% | 54.82% | 0.1615 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 4 | 31.16% | 31.62% | 0.0808 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 5 | 18.03% | 18.23% | 0.0404 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 6 | 10.48% | 10.56% | 0.0202 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 7 | 6.61% | 6.64% | 0.0101 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 8 | 4.45% | 4.46% | 0.0051 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 9 | 3.22% | 3.23% | 0.0025 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 10 | 2.51% | 2.51% | 0.0013 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 11 | 2.50% | 2.50% | 0.0006 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 12 | 2.39% | 2.39% | 0.0003 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 13 | 2.09% | 2.09% | 0.0002 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 14 | 1.95% | 1.95% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 15 | 2.07% | 2.07% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 16 | 1.93% | 1.93% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 17 | 2.43% | 2.43% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 18 | 2.34% | 2.34% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 19 | 1.97% | 1.97% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 20 | 2.00% | 2.00% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 21 | 2.28% | 2.28% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 22 | 2.05% | 2.05% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 23 | 2.21% | 2.21% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 24 | 2.27% | 2.27% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 25 | 2.19% | 2.19% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 26 | 2.29% | 2.29% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 27 | 1.85% | 1.85% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 28 | 1.97% | 1.97% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 29 | 1.62% | 1.62% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 30 | 1.68% | 1.68% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 31 | 1.57% | 1.57% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 32 | 1.64% | 1.64% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 33 | 1.82% | 1.82% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 34 | 1.94% | 1.94% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 35 | 2.02% | 2.02% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 36 | 2.07% | 2.07% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 37 | 1.66% | 1.66% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 38 | 1.70% | 1.70% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 39 | 1.55% | 1.55% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 40 | 1.56% | 1.56% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 41 | 2.40% | 2.40% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 42 | 2.13% | 2.13% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 43 | 2.16% | 2.16% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 44 | 1.48% | 1.48% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 45 | 1.94% | 1.94% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 46 | 2.09% | 2.09% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 47 | 1.82% | 1.82% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 48 | 1.68% | 1.68% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 49 | 1.77% | 1.77% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 50 | 2.11% | 2.11% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 51 | 1.82% | 1.82% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 52 | 1.87% | 1.87% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 53 | 1.96% | 1.96% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 54 | 1.47% | 1.47% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 55 | 1.55% | 1.55% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 56 | 1.68% | 1.68% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 57 | 1.76% | 1.76% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 58 | 1.87% | 1.87% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 59 | 1.75% | 1.75% | 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | 60 | 1.70% | 1.70% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 1 | 262.53% | 266.02% | 0.6454 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 2 | 109.69% | 111.77% | 0.3228 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 3 | 53.60% | 54.67% | 0.1615 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 4 | 30.94% | 31.41% | 0.0808 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 5 | 17.75% | 17.95% | 0.0404 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 6 | 10.29% | 10.37% | 0.0202 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 7 | 6.38% | 6.41% | 0.0101 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 8 | 4.27% | 4.28% | 0.0051 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 9 | 3.20% | 3.20% | 0.0025 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 10 | 2.74% | 2.74% | 0.0013 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 11 | 2.43% | 2.43% | 0.0006 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 12 | 2.34% | 2.34% | 0.0003 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 13 | 2.01% | 2.01% | 0.0002 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 14 | 2.21% | 2.21% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 15 | 2.40% | 2.40% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 16 | 2.54% | 2.54% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 17 | 2.17% | 2.17% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 18 | 1.96% | 1.96% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 19 | 2.15% | 2.15% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 20 | 2.42% | 2.42% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 21 | 2.06% | 2.06% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 22 | 2.31% | 2.31% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 23 | 2.43% | 2.43% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 24 | 2.05% | 2.05% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 25 | 2.00% | 2.00% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 26 | 2.15% | 2.15% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 27 | 2.38% | 2.38% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 28 | 2.28% | 2.28% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 29 | 1.89% | 1.89% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 30 | 1.87% | 1.87% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 31 | 1.83% | 1.83% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 32 | 1.54% | 1.54% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 33 | 1.65% | 1.65% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 34 | 1.82% | 1.82% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 35 | 1.77% | 1.77% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 36 | 1.93% | 1.93% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 37 | 1.79% | 1.79% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 38 | 1.85% | 1.85% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 39 | 1.86% | 1.86% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 40 | 2.07% | 2.07% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 41 | 1.87% | 1.87% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 42 | 1.79% | 1.79% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 43 | 1.94% | 1.94% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 44 | 2.10% | 2.10% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 45 | 1.95% | 1.95% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 46 | 1.92% | 1.92% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 47 | 1.78% | 1.78% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 48 | 2.56% | 2.56% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 49 | 2.23% | 2.23% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 50 | 2.92% | 2.92% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 51 | 2.57% | 2.57% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 52 | 2.29% | 2.29% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 53 | 2.71% | 2.71% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 54 | 2.70% | 2.70% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 55 | 2.28% | 2.28% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 56 | 2.17% | 2.17% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 57 | 2.03% | 2.03% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 58 | 1.81% | 1.81% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 59 | 1.80% | 1.80% | 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | 60 | 1.75% | 1.75% | 0.0000 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P1 | [0, 0.05) | FD active | 1 | 0.1697 | 21.73% | 0.6113 / 0.7810 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P1 | [0.05, 0.2) | FD active | 461 | 0.0745 | 7.60% | 0.9155 / 0.9762 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P1 | [0.2, 0.5) | FD active | 7336 | 0.0212 | 1.87% | 1.1271 / 1.1343 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P1 | [0.5, inf) | FD active | 56202 | 0.0319 | 2.59% | 1.2483 / 1.2277 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P2 | [0.05, 0.2) | FD active | 109 | 0.0921 | 44.26% | 0.2832 / 0.2027 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8630 | 0.0778 | 21.44% | 0.4199 / 0.3580 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P2 | [0.5, inf) | FD active | 55261 | 0.0370 | 7.20% | 0.5217 / 0.5108 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P3 | [0.05, 0.2) | FD active | 206 | 0.0749 | 27.90% | 0.3349 / 0.2646 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P3 | [0.2, 0.5) | FD active | 8231 | 0.0373 | 7.01% | 0.5448 / 0.5268 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P3 | [0.5, inf) | FD active | 55563 | 0.0799 | 10.54% | 0.7040 / 0.7548 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 6832 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_phys_seed0_v1` | P4 | [0.5, inf) | FD inactive | 57120 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P1 | [0, 0.05) | FD active | 1 | 0.0446 | 5.71% | 0.8256 / 0.7810 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P1 | [0.05, 0.2) | FD active | 461 | 0.1036 | 10.56% | 1.0446 / 0.9762 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P1 | [0.2, 0.5) | FD active | 7336 | 0.0317 | 2.79% | 1.1481 / 1.1343 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P1 | [0.5, inf) | FD active | 56202 | 0.0162 | 1.32% | 1.2132 / 1.2277 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P2 | [0.05, 0.2) | FD active | 109 | 0.0166 | 8.00% | 0.2173 / 0.2027 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8630 | 0.0080 | 2.19% | 0.3620 / 0.3580 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P2 | [0.5, inf) | FD active | 55261 | 0.0105 | 2.04% | 0.5035 / 0.5108 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P3 | [0.05, 0.2) | FD active | 206 | 0.0464 | 17.30% | 0.3090 / 0.2646 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P3 | [0.2, 0.5) | FD active | 8231 | 0.0204 | 3.84% | 0.5435 / 0.5268 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P3 | [0.5, inf) | FD active | 55563 | 0.0087 | 1.15% | 0.7514 / 0.7548 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 6832 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_log_seed0_v1` | P4 | [0.5, inf) | FD inactive | 57120 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P1 | [0, 0.05) | FD active | 1 | 0.0453 | 5.81% | 0.8263 / 0.7810 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P1 | [0.05, 0.2) | FD active | 461 | 0.1019 | 10.40% | 1.0403 / 0.9762 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P1 | [0.2, 0.5) | FD active | 7336 | 0.0304 | 2.68% | 1.1452 / 1.1343 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P1 | [0.5, inf) | FD active | 56202 | 0.0171 | 1.39% | 1.2121 / 1.2277 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P2 | [0.05, 0.2) | FD active | 109 | 0.0178 | 8.57% | 0.2191 / 0.2027 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P2 | [0.2, 0.5) | FD active | 8630 | 0.0102 | 2.81% | 0.3653 / 0.3580 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P2 | [0.5, inf) | FD active | 55261 | 0.0114 | 2.21% | 0.5036 / 0.5108 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P3 | [0.05, 0.2) | FD active | 206 | 0.0472 | 17.59% | 0.3098 / 0.2646 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P3 | [0.2, 0.5) | FD active | 8231 | 0.0216 | 4.06% | 0.5445 / 0.5268 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P3 | [0.5, inf) | FD active | 55563 | 0.0083 | 1.10% | 0.7527 / 0.7548 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 48 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 6832 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpg4_crra_eta05_mixed_vo_seed0_v1` | P4 | [0.5, inf) | FD inactive | 57120 | 0.0000 | - | 0.0000 / 0.0000 |


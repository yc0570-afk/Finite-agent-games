# Damped fictitious play (general CRRA) against the four-player FD reference

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_p61.pt` (64000 states, 801 with some wealth below 0.05), the same states as every earlier FD comparison.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players. Player 4 barely mines in the FD equilibrium, so read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_p31_m64_v1` | 31 | 64 | 1.66%, 1.40%, 4.11%, 53.68% | 2.24% |
| `fd_general_4p_p41_m64_v1` | 41 | 64 | 0.72%, 0.67%, 1.81%, 30.88% | 0.99% |

## Damped fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---|---:|---:|
| `fpdamp4_crra_eta05_seed0_v1` (eta 0.5, 40 rounds, complete) | simultaneous_final | 2.96%, 4.19%, 5.24%, 71.32% | 3.62% | 3.61% | 0.0299, 0.0185, 0.0257, 0.0015 | 6.80% | 5.00% |
| `fpdamp4_crra_eta05_seed0_v1` (eta 0.5, 40 rounds, complete) | simultaneous_last_best_responses | 2.96%, 4.17%, 5.90%, 81.14% | 3.78% | 3.78% | 0.0299, 0.0184, 0.0290, 0.0017 | 7.21% | 5.11% |
| `fpdamp4_crra_eta05_seed0_v1` (eta 0.5, 40 rounds, complete) | simultaneous_previous_round | 3.04%, 4.37%, 4.78%, 66.48% | 3.58% | 3.58% | 0.0306, 0.0193, 0.0235, 0.0014 | 6.57% | 4.98% |
| `fpd4_crra_eta05_sob0025_seed0_v1` (eta 0.5, Sobolev beta 0.025, 40 rounds, complete) | simultaneous_final | 5.61%, 6.40%, 5.59%, 7353.81% | 14.30% | 5.72% | 0.0566, 0.0282, 0.0274, 0.1579 | 15.50% | 8.26% |
| `fpd4_crra_eta05_sob0025_seed0_v1` (eta 0.5, Sobolev beta 0.025, 40 rounds, complete) | simultaneous_last_best_responses | 5.64%, 6.58%, 5.90%, 8295.64% | 15.89% | 5.82% | 0.0569, 0.0290, 0.0289, 0.1781 | 15.49% | 8.41% |
| `fpd4_crra_eta05_sob0025_seed0_v1` (eta 0.5, Sobolev beta 0.025, 40 rounds, complete) | simultaneous_previous_round | 5.67%, 6.59%, 5.59%, 6578.34% | 13.07% | 5.79% | 0.0571, 0.0291, 0.0274, 0.1412 | 15.60% | 8.28% |
| `fpd4_crra_eta05_sobfix_seed0_v1` (eta 0.5, Sobolev beta 0.025, log coordinates, validated score, 40 rounds, complete) | simultaneous_final | 2.90%, 4.20%, 4.56%, 79.63% | 3.42% | 3.42% | 0.0292, 0.0185, 0.0224, 0.0017 | 6.52% | 4.73% |
| `fpd4_crra_eta05_sobfix_seed0_v1` (eta 0.5, Sobolev beta 0.025, log coordinates, validated score, 40 rounds, complete) | simultaneous_last_best_responses | 2.96%, 4.15%, 4.46%, 83.79% | 3.43% | 3.43% | 0.0298, 0.0183, 0.0219, 0.0018 | 6.40% | 4.66% |
| `fpd4_crra_eta05_sobfix_seed0_v1` (eta 0.5, Sobolev beta 0.025, log coordinates, validated score, 40 rounds, complete) | simultaneous_previous_round | 2.87%, 4.36%, 4.84%, 75.85% | 3.49% | 3.49% | 0.0289, 0.0192, 0.0237, 0.0016 | 6.70% | 4.87% |
| `fpd4_crra_eta05_soblog_seed0_v1` (eta 0.5, Sobolev beta 0.025, log coordinates, 40 rounds, complete) | simultaneous_final | 2.65%, 4.33%, 5.11%, 72.27% | 3.43% | 3.43% | 0.0268, 0.0191, 0.0251, 0.0016 | 6.51% | 4.64% |
| `fpd4_crra_eta05_soblog_seed0_v1` (eta 0.5, Sobolev beta 0.025, log coordinates, 40 rounds, complete) | simultaneous_last_best_responses | 2.71%, 4.46%, 5.05%, 68.53% | 3.47% | 3.47% | 0.0273, 0.0197, 0.0248, 0.0015 | 6.75% | 4.55% |
| `fpd4_crra_eta05_soblog_seed0_v1` (eta 0.5, Sobolev beta 0.025, log coordinates, 40 rounds, complete) | simultaneous_previous_round | 2.64%, 4.29%, 5.26%, 77.56% | 3.46% | 3.46% | 0.0266, 0.0189, 0.0258, 0.0017 | 6.41% | 4.77% |
| `fpd4_crra_eta05_sobval_seed0_v1` (eta 0.5, Sobolev beta 0.025, validated score, 40 rounds, complete) | simultaneous_final | 1.89%, 4.65%, 4.12%, 700.47% | 3.13% | 2.87% | 0.0191, 0.0205, 0.0202, 0.0150 | 5.94% | 3.86% |
| `fpd4_crra_eta05_sobval_seed0_v1` (eta 0.5, Sobolev beta 0.025, validated score, 40 rounds, complete) | simultaneous_last_best_responses | 1.95%, 4.99%, 4.04%, 410.03% | 3.04% | 2.95% | 0.0197, 0.0220, 0.0198, 0.0088 | 6.22% | 3.85% |
| `fpd4_crra_eta05_sobval_seed0_v1` (eta 0.5, Sobolev beta 0.025, validated score, 40 rounds, complete) | simultaneous_previous_round | 1.90%, 4.60%, 4.81%, 996.87% | 3.52% | 3.03% | 0.0192, 0.0203, 0.0236, 0.0214 | 5.92% | 4.22% |

FD action RMS on these states (players 1-4): 1.0081, 0.4410, 0.4907, 0.0021.

## The mixture profile after every round

| Run | Round | players 1-3 rel. error | all | P4 abs. RMS |
|---|---:|---:|---:|---:|
| `fpdamp4_crra_eta05_seed0_v1` | 1 | 73.59% | 171.24% | 1.8628 |
| `fpdamp4_crra_eta05_seed0_v1` | 2 | 41.46% | 87.73% | 0.9314 |
| `fpdamp4_crra_eta05_seed0_v1` | 3 | 25.04% | 46.06% | 0.4658 |
| `fpdamp4_crra_eta05_seed0_v1` | 4 | 14.71% | 24.29% | 0.2329 |
| `fpdamp4_crra_eta05_seed0_v1` | 5 | 9.29% | 13.41% | 0.1164 |
| `fpdamp4_crra_eta05_seed0_v1` | 6 | 7.40% | 8.84% | 0.0582 |
| `fpdamp4_crra_eta05_seed0_v1` | 7 | 5.76% | 6.25% | 0.0292 |
| `fpdamp4_crra_eta05_seed0_v1` | 8 | 5.25% | 5.39% | 0.0147 |
| `fpdamp4_crra_eta05_seed0_v1` | 9 | 5.17% | 5.20% | 0.0076 |
| `fpdamp4_crra_eta05_seed0_v1` | 10 | 5.06% | 5.07% | 0.0040 |
| `fpdamp4_crra_eta05_seed0_v1` | 11 | 4.95% | 4.95% | 0.0025 |
| `fpdamp4_crra_eta05_seed0_v1` | 12 | 4.80% | 4.80% | 0.0019 |
| `fpdamp4_crra_eta05_seed0_v1` | 13 | 4.79% | 4.80% | 0.0016 |
| `fpdamp4_crra_eta05_seed0_v1` | 14 | 4.70% | 4.70% | 0.0017 |
| `fpdamp4_crra_eta05_seed0_v1` | 15 | 4.57% | 4.58% | 0.0016 |
| `fpdamp4_crra_eta05_seed0_v1` | 16 | 4.41% | 4.41% | 0.0018 |
| `fpdamp4_crra_eta05_seed0_v1` | 17 | 4.46% | 4.46% | 0.0014 |
| `fpdamp4_crra_eta05_seed0_v1` | 18 | 4.78% | 4.78% | 0.0015 |
| `fpdamp4_crra_eta05_seed0_v1` | 19 | 4.64% | 4.64% | 0.0012 |
| `fpdamp4_crra_eta05_seed0_v1` | 20 | 4.49% | 4.49% | 0.0011 |
| `fpdamp4_crra_eta05_seed0_v1` | 21 | 4.56% | 4.56% | 0.0012 |
| `fpdamp4_crra_eta05_seed0_v1` | 22 | 4.46% | 4.46% | 0.0010 |
| `fpdamp4_crra_eta05_seed0_v1` | 23 | 4.53% | 4.53% | 0.0012 |
| `fpdamp4_crra_eta05_seed0_v1` | 24 | 4.26% | 4.26% | 0.0011 |
| `fpdamp4_crra_eta05_seed0_v1` | 25 | 4.06% | 4.07% | 0.0014 |
| `fpdamp4_crra_eta05_seed0_v1` | 26 | 3.89% | 3.89% | 0.0012 |
| `fpdamp4_crra_eta05_seed0_v1` | 27 | 3.89% | 3.89% | 0.0015 |
| `fpdamp4_crra_eta05_seed0_v1` | 28 | 4.09% | 4.09% | 0.0012 |
| `fpdamp4_crra_eta05_seed0_v1` | 29 | 4.05% | 4.05% | 0.0015 |
| `fpdamp4_crra_eta05_seed0_v1` | 30 | 4.07% | 4.08% | 0.0015 |
| `fpdamp4_crra_eta05_seed0_v1` | 31 | 4.16% | 4.16% | 0.0013 |
| `fpdamp4_crra_eta05_seed0_v1` | 32 | 4.05% | 4.05% | 0.0012 |
| `fpdamp4_crra_eta05_seed0_v1` | 33 | 3.95% | 3.95% | 0.0016 |
| `fpdamp4_crra_eta05_seed0_v1` | 34 | 3.77% | 3.77% | 0.0012 |
| `fpdamp4_crra_eta05_seed0_v1` | 35 | 3.87% | 3.88% | 0.0013 |
| `fpdamp4_crra_eta05_seed0_v1` | 36 | 3.93% | 3.93% | 0.0016 |
| `fpdamp4_crra_eta05_seed0_v1` | 37 | 4.15% | 4.16% | 0.0017 |
| `fpdamp4_crra_eta05_seed0_v1` | 38 | 3.87% | 3.87% | 0.0016 |
| `fpdamp4_crra_eta05_seed0_v1` | 39 | 3.58% | 3.58% | 0.0014 |
| `fpdamp4_crra_eta05_seed0_v1` | 40 | 3.61% | 3.62% | 0.0015 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 1 | 73.60% | 109.72% | 0.9803 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 2 | 42.06% | 94.69% | 1.0221 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 3 | 26.65% | 135.57% | 1.6015 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 4 | 17.61% | 122.78% | 1.4639 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 5 | 12.74% | 127.07% | 1.5231 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 6 | 10.36% | 136.52% | 1.6400 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 7 | 9.30% | 112.73% | 1.3535 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 8 | 8.02% | 62.68% | 0.7490 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 9 | 6.88% | 32.39% | 0.3813 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 10 | 6.15% | 18.12% | 0.2053 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 11 | 5.15% | 10.46% | 0.1097 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 12 | 4.29% | 6.95% | 0.0659 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 13 | 3.78% | 5.10% | 0.0412 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 14 | 3.70% | 4.08% | 0.0206 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 15 | 3.68% | 4.16% | 0.0233 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 16 | 3.81% | 3.96% | 0.0129 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 17 | 3.98% | 4.02% | 0.0066 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 18 | 3.73% | 3.91% | 0.0138 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 19 | 3.84% | 3.89% | 0.0070 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 20 | 4.07% | 4.08% | 0.0039 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 21 | 3.77% | 3.78% | 0.0027 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 22 | 3.91% | 4.13% | 0.0160 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 23 | 4.04% | 4.10% | 0.0082 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 24 | 4.17% | 4.19% | 0.0045 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 25 | 4.20% | 4.89% | 0.0303 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 26 | 4.42% | 5.59% | 0.0412 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 27 | 4.44% | 7.73% | 0.0763 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 28 | 4.44% | 8.91% | 0.0931 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 29 | 4.54% | 16.18% | 0.1871 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 30 | 4.76% | 23.74% | 0.2802 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 31 | 4.84% | 22.38% | 0.2632 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 32 | 5.07% | 21.55% | 0.2524 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 33 | 5.42% | 18.21% | 0.2094 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 34 | 5.56% | 14.63% | 0.1631 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 35 | 5.83% | 16.90% | 0.1912 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 36 | 5.66% | 16.47% | 0.1864 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 37 | 5.55% | 18.48% | 0.2124 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 38 | 5.67% | 14.64% | 0.1626 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 39 | 5.79% | 13.07% | 0.1412 |
| `fpd4_crra_eta05_sob0025_seed0_v1` | 40 | 5.72% | 14.30% | 0.1579 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 1 | 73.54% | 94.76% | 0.7198 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 2 | 41.09% | 51.86% | 0.3813 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 3 | 24.50% | 29.22% | 0.1917 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 4 | 14.19% | 16.28% | 0.0962 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 5 | 8.85% | 9.71% | 0.0481 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 6 | 6.47% | 6.77% | 0.0240 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 7 | 5.67% | 5.76% | 0.0121 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 8 | 5.37% | 5.39% | 0.0063 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 9 | 5.20% | 5.21% | 0.0036 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 10 | 5.01% | 5.01% | 0.0025 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 11 | 4.88% | 4.88% | 0.0022 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 12 | 5.00% | 5.01% | 0.0022 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 13 | 4.93% | 4.93% | 0.0021 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 14 | 4.73% | 4.73% | 0.0021 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 15 | 4.53% | 4.54% | 0.0021 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 16 | 4.41% | 4.41% | 0.0021 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 17 | 4.37% | 4.38% | 0.0018 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 18 | 4.60% | 4.60% | 0.0015 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 19 | 4.50% | 4.50% | 0.0015 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 20 | 4.48% | 4.48% | 0.0015 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 21 | 4.35% | 4.35% | 0.0014 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 22 | 4.16% | 4.16% | 0.0018 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 23 | 4.07% | 4.07% | 0.0019 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 24 | 4.26% | 4.26% | 0.0016 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 25 | 4.08% | 4.08% | 0.0016 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 26 | 4.02% | 4.02% | 0.0016 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 27 | 3.86% | 3.86% | 0.0014 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 28 | 3.77% | 3.77% | 0.0013 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 29 | 3.81% | 3.81% | 0.0013 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 30 | 3.89% | 3.89% | 0.0015 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 31 | 3.75% | 3.75% | 0.0016 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 32 | 3.76% | 3.76% | 0.0018 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 33 | 3.98% | 3.98% | 0.0016 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 34 | 4.44% | 4.44% | 0.0018 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 35 | 4.08% | 4.08% | 0.0017 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 36 | 4.03% | 4.03% | 0.0015 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 37 | 3.82% | 3.83% | 0.0016 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 38 | 3.70% | 3.71% | 0.0014 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 39 | 3.49% | 3.49% | 0.0016 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | 40 | 3.42% | 3.42% | 0.0017 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 1 | 73.73% | 102.71% | 0.8616 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 2 | 41.40% | 71.17% | 0.6974 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 3 | 25.15% | 39.58% | 0.3682 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 4 | 15.06% | 25.23% | 0.2439 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 5 | 9.41% | 20.37% | 0.2177 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 6 | 6.89% | 12.61% | 0.1272 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 7 | 5.70% | 7.77% | 0.0636 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 8 | 5.50% | 6.16% | 0.0334 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 9 | 5.14% | 5.38% | 0.0189 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 10 | 5.08% | 5.14% | 0.0096 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 11 | 4.94% | 4.96% | 0.0053 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 12 | 4.79% | 4.80% | 0.0036 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 13 | 4.96% | 4.96% | 0.0026 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 14 | 4.69% | 4.69% | 0.0019 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 15 | 4.79% | 4.79% | 0.0017 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 16 | 4.63% | 4.63% | 0.0013 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 17 | 4.60% | 4.60% | 0.0013 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 18 | 4.41% | 4.41% | 0.0013 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 19 | 4.45% | 4.46% | 0.0011 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 20 | 4.48% | 4.48% | 0.0015 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 21 | 4.21% | 4.21% | 0.0013 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 22 | 4.16% | 4.16% | 0.0012 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 23 | 4.13% | 4.13% | 0.0013 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 24 | 4.14% | 4.14% | 0.0014 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 25 | 4.05% | 4.06% | 0.0013 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 26 | 3.84% | 3.84% | 0.0016 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 27 | 3.76% | 3.76% | 0.0017 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 28 | 3.78% | 3.78% | 0.0015 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 29 | 3.73% | 3.73% | 0.0013 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 30 | 3.70% | 3.71% | 0.0016 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 31 | 3.65% | 3.65% | 0.0016 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 32 | 3.53% | 3.53% | 0.0016 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 33 | 3.95% | 3.96% | 0.0018 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 34 | 3.66% | 3.66% | 0.0018 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 35 | 3.50% | 3.50% | 0.0017 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 36 | 4.06% | 4.07% | 0.0017 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 37 | 3.75% | 3.75% | 0.0015 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 38 | 3.58% | 3.58% | 0.0016 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 39 | 3.46% | 3.46% | 0.0017 |
| `fpd4_crra_eta05_soblog_seed0_v1` | 40 | 3.43% | 3.43% | 0.0016 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 1 | 73.63% | 93.80% | 0.7001 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 2 | 41.20% | 50.41% | 0.3500 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 3 | 24.62% | 28.59% | 0.1749 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 4 | 14.29% | 16.03% | 0.0874 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 5 | 8.75% | 9.47% | 0.0437 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 6 | 6.25% | 6.51% | 0.0219 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 7 | 5.41% | 5.48% | 0.0110 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 8 | 4.40% | 4.43% | 0.0058 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 9 | 4.23% | 4.24% | 0.0034 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 10 | 4.09% | 4.10% | 0.0025 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 11 | 4.23% | 4.23% | 0.0022 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 12 | 4.47% | 4.47% | 0.0021 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 13 | 4.00% | 4.00% | 0.0025 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 14 | 3.81% | 3.82% | 0.0025 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 15 | 3.56% | 3.57% | 0.0022 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 16 | 3.67% | 3.67% | 0.0021 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 17 | 3.56% | 3.56% | 0.0020 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 18 | 4.10% | 4.10% | 0.0021 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 19 | 3.79% | 3.98% | 0.0147 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 20 | 4.63% | 4.71% | 0.0105 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 21 | 4.06% | 4.41% | 0.0207 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 22 | 3.92% | 4.25% | 0.0199 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 23 | 3.63% | 4.40% | 0.0300 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 24 | 3.41% | 3.73% | 0.0182 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 25 | 3.15% | 3.41% | 0.0156 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 26 | 3.15% | 7.73% | 0.0851 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 27 | 3.13% | 6.59% | 0.0699 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 28 | 3.32% | 6.64% | 0.0693 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 29 | 3.13% | 8.06% | 0.0895 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 30 | 2.97% | 6.63% | 0.0714 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 31 | 3.00% | 5.51% | 0.0556 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 32 | 3.25% | 4.51% | 0.0376 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 33 | 3.11% | 3.94% | 0.0291 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 34 | 3.06% | 4.98% | 0.0474 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 35 | 3.07% | 3.89% | 0.0287 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 36 | 3.03% | 3.44% | 0.0196 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 37 | 3.29% | 3.96% | 0.0267 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 38 | 2.95% | 3.67% | 0.0263 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 39 | 3.03% | 3.52% | 0.0214 |
| `fpd4_crra_eta05_sobval_seed0_v1` | 40 | 2.87% | 3.13% | 0.0150 |


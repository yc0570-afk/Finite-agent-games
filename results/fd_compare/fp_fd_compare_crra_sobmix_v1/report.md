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
| `fpd4_crra_eta05_sobval_seed0_v1` (eta 0.5, Sobolev beta 0.025, validated score, 40 rounds, complete) | simultaneous_final | 1.89%, 4.65%, 4.12%, 700.47% | 3.13% | 2.87% | 0.0191, 0.0205, 0.0202, 0.0150 | 5.94% | 3.86% |
| `fpd4_crra_eta05_sobval_seed0_v1` (eta 0.5, Sobolev beta 0.025, validated score, 40 rounds, complete) | simultaneous_last_best_responses | 1.95%, 4.99%, 4.04%, 410.03% | 3.04% | 2.95% | 0.0197, 0.0220, 0.0198, 0.0088 | 6.22% | 3.85% |
| `fpd4_crra_eta05_sobval_seed0_v1` (eta 0.5, Sobolev beta 0.025, validated score, 40 rounds, complete) | simultaneous_previous_round | 1.90%, 4.60%, 4.81%, 996.87% | 3.52% | 3.03% | 0.0192, 0.0203, 0.0236, 0.0214 | 5.92% | 4.22% |
| `fpd4_crra_eta05_sobfix_seed0_v1` (eta 0.5, Sobolev beta 0.025, log coordinates, validated score, 40 rounds, complete) | simultaneous_final | 2.90%, 4.20%, 4.56%, 79.63% | 3.42% | 3.42% | 0.0292, 0.0185, 0.0224, 0.0017 | 6.52% | 4.73% |
| `fpd4_crra_eta05_sobfix_seed0_v1` (eta 0.5, Sobolev beta 0.025, log coordinates, validated score, 40 rounds, complete) | simultaneous_last_best_responses | 2.96%, 4.15%, 4.46%, 83.79% | 3.43% | 3.43% | 0.0298, 0.0183, 0.0219, 0.0018 | 6.40% | 4.66% |
| `fpd4_crra_eta05_sobfix_seed0_v1` (eta 0.5, Sobolev beta 0.025, log coordinates, validated score, 40 rounds, complete) | simultaneous_previous_round | 2.87%, 4.36%, 4.84%, 75.85% | 3.49% | 3.49% | 0.0289, 0.0192, 0.0237, 0.0016 | 6.70% | 4.87% |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` (eta 0.5, Sobolev beta 0.1, log coordinates, validated score, 40 rounds, complete) | simultaneous_final | 2.44%, 3.80%, 3.92%, 72.91% | 2.94% | 2.94% | 0.0246, 0.0168, 0.0192, 0.0016 | 6.15% | 3.87% |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` (eta 0.5, Sobolev beta 0.1, log coordinates, validated score, 40 rounds, complete) | simultaneous_last_best_responses | 2.45%, 3.62%, 4.12%, 71.30% | 2.97% | 2.97% | 0.0247, 0.0160, 0.0202, 0.0015 | 6.34% | 3.85% |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` (eta 0.5, Sobolev beta 0.1, log coordinates, validated score, 40 rounds, complete) | simultaneous_previous_round | 2.46%, 4.11%, 3.83%, 74.85% | 2.99% | 2.99% | 0.0248, 0.0181, 0.0188, 0.0016 | 6.07% | 3.98% |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` (eta 0.5, Sobolev beta 0.2, log coordinates, validated score, 40 rounds, complete) | simultaneous_final | 2.31%, 4.98%, 4.22%, 79.18% | 3.17% | 3.17% | 0.0233, 0.0220, 0.0207, 0.0017 | 6.12% | 3.96% |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` (eta 0.5, Sobolev beta 0.2, log coordinates, validated score, 40 rounds, complete) | simultaneous_last_best_responses | 2.31%, 5.57%, 4.29%, 95.44% | 3.32% | 3.31% | 0.0233, 0.0246, 0.0211, 0.0020 | 6.05% | 4.10% |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` (eta 0.5, Sobolev beta 0.2, log coordinates, validated score, 40 rounds, complete) | simultaneous_previous_round | 2.35%, 4.52%, 4.24%, 66.11% | 3.10% | 3.10% | 0.0237, 0.0199, 0.0208, 0.0014 | 6.29% | 3.92% |
| `fpd4_crra_eta05_sobmix3_seed0_v1` (eta 0.5, Sobolev beta 0.025, coordinates P1-P3 physical, P4 log, validated score, 40 rounds, complete) | simultaneous_final | 2.02%, 5.19%, 4.31%, 66.99% | 3.09% | 3.09% | 0.0203, 0.0229, 0.0212, 0.0014 | 5.96% | 4.14% |
| `fpd4_crra_eta05_sobmix3_seed0_v1` (eta 0.5, Sobolev beta 0.025, coordinates P1-P3 physical, P4 log, validated score, 40 rounds, complete) | simultaneous_last_best_responses | 2.09%, 5.53%, 4.22%, 64.05% | 3.18% | 3.18% | 0.0211, 0.0244, 0.0207, 0.0014 | 6.48% | 4.32% |
| `fpd4_crra_eta05_sobmix3_seed0_v1` (eta 0.5, Sobolev beta 0.025, coordinates P1-P3 physical, P4 log, validated score, 40 rounds, complete) | simultaneous_previous_round | 2.12%, 4.93%, 4.56%, 70.80% | 3.14% | 3.14% | 0.0214, 0.0217, 0.0224, 0.0015 | 5.63% | 4.09% |
| `fpd4_crra_eta05_sobmix2_seed0_v1` (eta 0.5, Sobolev beta 0.025, coordinates P1-P2 physical, P3-P4 log, validated score, 40 rounds, complete) | simultaneous_final | 1.81%, 4.09%, 4.89%, 74.50% | 2.92% | 2.92% | 0.0183, 0.0180, 0.0240, 0.0016 | 5.69% | 3.86% |
| `fpd4_crra_eta05_sobmix2_seed0_v1` (eta 0.5, Sobolev beta 0.025, coordinates P1-P2 physical, P3-P4 log, validated score, 40 rounds, complete) | simultaneous_last_best_responses | 1.89%, 4.37%, 5.97%, 71.61% | 3.31% | 3.31% | 0.0190, 0.0193, 0.0293, 0.0015 | 5.84% | 4.04% |
| `fpd4_crra_eta05_sobmix2_seed0_v1` (eta 0.5, Sobolev beta 0.025, coordinates P1-P2 physical, P3-P4 log, validated score, 40 rounds, complete) | simultaneous_previous_round | 1.97%, 4.24%, 4.29%, 78.19% | 2.86% | 2.86% | 0.0198, 0.0187, 0.0210, 0.0017 | 5.92% | 3.99% |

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
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 1 | 73.74% | 93.89% | 0.7001 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 2 | 41.40% | 50.58% | 0.3500 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 3 | 24.74% | 28.69% | 0.1749 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 4 | 14.35% | 16.08% | 0.0874 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 5 | 8.87% | 9.58% | 0.0437 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 6 | 6.38% | 6.63% | 0.0219 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 7 | 5.49% | 5.56% | 0.0110 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 8 | 5.13% | 5.16% | 0.0058 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 9 | 5.08% | 5.09% | 0.0034 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 10 | 5.08% | 5.08% | 0.0022 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 11 | 4.80% | 4.80% | 0.0021 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 12 | 4.53% | 4.54% | 0.0019 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 13 | 4.66% | 4.66% | 0.0017 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 14 | 4.51% | 4.52% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 15 | 4.42% | 4.42% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 16 | 4.22% | 4.22% | 0.0014 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 17 | 4.21% | 4.21% | 0.0013 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 18 | 4.16% | 4.16% | 0.0013 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 19 | 3.98% | 3.98% | 0.0014 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 20 | 3.94% | 3.94% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 21 | 4.01% | 4.01% | 0.0013 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 22 | 3.62% | 3.62% | 0.0013 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 23 | 3.50% | 3.50% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 24 | 3.53% | 3.54% | 0.0013 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 25 | 3.57% | 3.57% | 0.0013 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 26 | 3.49% | 3.49% | 0.0013 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 27 | 3.40% | 3.40% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 28 | 3.36% | 3.36% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 29 | 3.27% | 3.27% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 30 | 3.19% | 3.19% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 31 | 3.51% | 3.51% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 32 | 3.41% | 3.41% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 33 | 3.38% | 3.38% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 34 | 3.23% | 3.23% | 0.0017 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 35 | 3.12% | 3.12% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 36 | 3.21% | 3.21% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 37 | 3.15% | 3.15% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 38 | 3.02% | 3.02% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 39 | 2.99% | 2.99% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | 40 | 2.94% | 2.94% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 1 | 73.72% | 94.63% | 0.7148 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 2 | 41.54% | 51.14% | 0.3594 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 3 | 24.51% | 28.99% | 0.1865 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 4 | 14.20% | 16.31% | 0.0966 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 5 | 8.90% | 9.85% | 0.0509 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 6 | 6.65% | 7.00% | 0.0262 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 7 | 5.29% | 5.40% | 0.0133 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 8 | 4.88% | 4.92% | 0.0068 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 9 | 4.90% | 4.91% | 0.0036 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 10 | 4.83% | 4.83% | 0.0025 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 11 | 4.62% | 4.63% | 0.0018 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 12 | 4.58% | 4.58% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 13 | 4.39% | 4.40% | 0.0019 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 14 | 4.38% | 4.38% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 15 | 3.95% | 3.95% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 16 | 3.90% | 3.90% | 0.0014 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 17 | 3.84% | 3.85% | 0.0012 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 18 | 3.83% | 3.83% | 0.0013 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 19 | 3.52% | 3.52% | 0.0012 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 20 | 3.42% | 3.42% | 0.0010 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 21 | 3.42% | 3.42% | 0.0012 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 22 | 3.43% | 3.44% | 0.0012 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 23 | 3.34% | 3.34% | 0.0012 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 24 | 3.21% | 3.21% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 25 | 3.19% | 3.19% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 26 | 3.27% | 3.27% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 27 | 3.16% | 3.17% | 0.0014 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 28 | 3.13% | 3.14% | 0.0014 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 29 | 3.15% | 3.16% | 0.0015 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 30 | 3.24% | 3.24% | 0.0017 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 31 | 3.07% | 3.07% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 32 | 3.04% | 3.04% | 0.0017 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 33 | 2.98% | 2.99% | 0.0017 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 34 | 3.06% | 3.07% | 0.0022 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 35 | 3.17% | 3.17% | 0.0017 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 36 | 3.26% | 3.26% | 0.0013 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 37 | 3.06% | 3.06% | 0.0014 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 38 | 3.03% | 3.03% | 0.0016 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 39 | 3.10% | 3.10% | 0.0014 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | 40 | 3.17% | 3.17% | 0.0017 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 1 | 73.63% | 94.82% | 0.7198 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 2 | 41.10% | 50.89% | 0.3614 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 3 | 24.78% | 29.22% | 0.1865 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 4 | 14.19% | 16.17% | 0.0933 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 5 | 8.48% | 9.34% | 0.0471 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 6 | 6.08% | 6.39% | 0.0236 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 7 | 5.19% | 5.28% | 0.0119 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 8 | 4.96% | 4.98% | 0.0062 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 9 | 4.88% | 4.89% | 0.0034 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 10 | 4.44% | 4.44% | 0.0021 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 11 | 3.94% | 3.95% | 0.0025 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 12 | 4.18% | 4.18% | 0.0021 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 13 | 4.24% | 4.24% | 0.0016 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 14 | 3.97% | 3.98% | 0.0016 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 15 | 3.65% | 3.65% | 0.0016 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 16 | 3.75% | 3.76% | 0.0012 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 17 | 3.41% | 3.41% | 0.0023 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 18 | 3.32% | 3.32% | 0.0017 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 19 | 3.46% | 3.46% | 0.0015 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 20 | 3.63% | 3.63% | 0.0013 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 21 | 3.56% | 3.57% | 0.0012 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 22 | 3.50% | 3.50% | 0.0015 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 23 | 3.34% | 3.34% | 0.0012 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 24 | 3.57% | 3.57% | 0.0013 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 25 | 3.32% | 3.32% | 0.0012 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 26 | 3.06% | 3.06% | 0.0015 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 27 | 3.06% | 3.06% | 0.0013 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 28 | 3.29% | 3.29% | 0.0013 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 29 | 3.04% | 3.05% | 0.0014 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 30 | 2.94% | 2.95% | 0.0014 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 31 | 3.16% | 3.16% | 0.0014 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 32 | 3.14% | 3.14% | 0.0015 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 33 | 3.07% | 3.07% | 0.0018 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 34 | 3.29% | 3.29% | 0.0018 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 35 | 3.37% | 3.38% | 0.0018 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 36 | 3.15% | 3.16% | 0.0016 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 37 | 3.01% | 3.02% | 0.0017 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 38 | 2.96% | 2.96% | 0.0014 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 39 | 3.14% | 3.14% | 0.0015 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | 40 | 3.09% | 3.09% | 0.0014 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 1 | 73.57% | 94.78% | 0.7198 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 2 | 40.98% | 51.78% | 0.3813 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 3 | 24.68% | 29.89% | 0.2030 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 4 | 14.66% | 16.93% | 0.1019 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 5 | 9.01% | 9.96% | 0.0510 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 6 | 6.36% | 6.71% | 0.0255 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 7 | 5.77% | 5.87% | 0.0128 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 8 | 4.85% | 4.88% | 0.0066 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 9 | 4.91% | 4.92% | 0.0037 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 10 | 5.00% | 5.00% | 0.0025 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 11 | 4.76% | 4.76% | 0.0020 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 12 | 4.38% | 4.38% | 0.0018 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 13 | 4.37% | 4.37% | 0.0017 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 14 | 4.01% | 4.01% | 0.0016 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 15 | 3.83% | 3.83% | 0.0013 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 16 | 3.56% | 3.56% | 0.0011 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 17 | 3.29% | 3.29% | 0.0011 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 18 | 3.32% | 3.32% | 0.0011 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 19 | 3.54% | 3.54% | 0.0012 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 20 | 3.51% | 3.51% | 0.0010 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 21 | 3.53% | 3.53% | 0.0013 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 22 | 4.27% | 4.27% | 0.0014 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 23 | 3.96% | 3.96% | 0.0014 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 24 | 3.76% | 3.77% | 0.0012 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 25 | 3.91% | 3.91% | 0.0015 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 26 | 3.61% | 3.61% | 0.0016 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 27 | 3.33% | 3.34% | 0.0017 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 28 | 3.05% | 3.06% | 0.0015 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 29 | 2.98% | 2.99% | 0.0015 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 30 | 3.09% | 3.09% | 0.0015 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 31 | 3.21% | 3.21% | 0.0018 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 32 | 3.04% | 3.04% | 0.0020 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 33 | 3.24% | 3.24% | 0.0018 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 34 | 3.15% | 3.15% | 0.0017 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 35 | 3.09% | 3.10% | 0.0015 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 36 | 3.22% | 3.22% | 0.0017 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 37 | 2.88% | 2.89% | 0.0016 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 38 | 3.10% | 3.10% | 0.0015 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 39 | 2.86% | 2.86% | 0.0017 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | 40 | 2.92% | 2.92% | 0.0016 |

## Final mixture by player, own wealth and FD participation

FD active: FD effort of that player above 0.001 at the state. Relative error = RMS(a - a_FD) / RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).

| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |
|---|---:|---|---|---:|---:|---:|---|
| `fpdamp4_crra_eta05_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0595 | 18.44% | 0.3457 / 0.3080 |
| `fpdamp4_crra_eta05_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0700 | 10.69% | 0.6976 / 0.6424 |
| `fpdamp4_crra_eta05_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0216 | 2.32% | 0.9322 / 0.9296 |
| `fpdamp4_crra_eta05_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0146 | 1.33% | 1.0937 / 1.0955 |
| `fpdamp4_crra_eta05_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpdamp4_crra_eta05_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0275 | 20.23% | 0.0987 / 0.1063 |
| `fpdamp4_crra_eta05_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0008 | - | 0.0001 / 0.0000 |
| `fpdamp4_crra_eta05_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0226 | 8.18% | 0.2423 / 0.2436 |
| `fpdamp4_crra_eta05_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0006 | - | 0.0002 / 0.0001 |
| `fpdamp4_crra_eta05_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0150 | 2.68% | 0.5434 / 0.5452 |
| `fpdamp4_crra_eta05_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpdamp4_crra_eta05_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0241 | 26.49% | 0.0534 / 0.0690 |
| `fpdamp4_crra_eta05_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0009 | - | 0.0001 / 0.0000 |
| `fpdamp4_crra_eta05_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0241 | 9.44% | 0.2253 / 0.2223 |
| `fpdamp4_crra_eta05_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0019 | - | 0.0011 / 0.0001 |
| `fpdamp4_crra_eta05_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0289 | 4.46% | 0.6444 / 0.6314 |
| `fpdamp4_crra_eta05_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpdamp4_crra_eta05_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpdamp4_crra_eta05_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0257 | 97.31% | 0.0007 / 0.0251 |
| `fpdamp4_crra_eta05_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpdamp4_crra_eta05_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0283 | 70.30% | 0.0095 / 0.0258 |
| `fpdamp4_crra_eta05_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0003 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0423 | 13.11% | 0.2845 / 0.3080 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0261 | 3.99% | 0.6496 / 0.6424 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0131 | 1.41% | 0.9296 / 0.9296 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0188 | 1.72% | 1.0986 / 1.0955 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0243 | 17.91% | 0.0990 / 0.1063 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0009 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0189 | 6.85% | 0.2433 / 0.2436 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0007 | - | 0.0004 / 0.0001 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0221 | 3.95% | 0.5407 / 0.5452 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0228 | 25.05% | 0.0535 / 0.0690 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0008 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0209 | 8.20% | 0.2252 / 0.2223 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0019 | - | 0.0011 / 0.0001 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0212 | 3.26% | 0.6328 / 0.6314 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0262 | 99.34% | 0.0002 / 0.0251 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0390 | 97.04% | 0.0042 / 0.0258 |
| `fpd4_crra_eta05_sobval_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0213 | - | 0.0007 / 0.0000 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0565 | 17.49% | 0.3403 / 0.3080 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0677 | 10.34% | 0.6948 / 0.6424 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0216 | 2.31% | 0.9304 / 0.9296 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0149 | 1.36% | 1.0883 / 1.0955 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0279 | 20.52% | 0.0980 / 0.1063 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0008 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0226 | 8.19% | 0.2418 / 0.2436 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0005 | - | 0.0002 / 0.0001 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0150 | 2.67% | 0.5430 / 0.5452 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0255 | 28.02% | 0.0522 / 0.0690 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0009 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0248 | 9.70% | 0.2227 / 0.2223 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0016 | - | 0.0009 / 0.0001 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0223 | 3.44% | 0.6378 / 0.6314 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0256 | 96.75% | 0.0008 / 0.0251 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0316 | 78.64% | 0.0055 / 0.0258 |
| `fpd4_crra_eta05_sobfix_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0004 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0513 | 15.88% | 0.3358 / 0.3080 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0558 | 8.52% | 0.6833 / 0.6424 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0182 | 1.95% | 0.9262 / 0.9296 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0133 | 1.22% | 1.0938 / 1.0955 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0265 | 19.56% | 0.0975 / 0.1063 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0008 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0195 | 7.07% | 0.2442 / 0.2436 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0007 | - | 0.0003 / 0.0001 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0141 | 2.51% | 0.5440 / 0.5452 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0261 | 28.64% | 0.0517 / 0.0690 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0008 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0241 | 9.44% | 0.2229 / 0.2223 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0015 | - | 0.0008 / 0.0001 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0162 | 2.50% | 0.6355 / 0.6314 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0245 | 92.72% | 0.0019 / 0.0251 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0271 | 67.30% | 0.0092 / 0.0258 |
| `fpd4_crra_eta05_sobfix_b01_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0008 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0475 | 14.70% | 0.3309 / 0.3080 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0482 | 7.36% | 0.6754 / 0.6424 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0188 | 2.01% | 0.9206 / 0.9296 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0154 | 1.40% | 1.0860 / 1.0955 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0250 | 18.44% | 0.0985 / 0.1063 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0009 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0177 | 6.41% | 0.2410 / 0.2436 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0007 | - | 0.0004 / 0.0001 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0251 | 4.47% | 0.5289 / 0.5452 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0239 | 26.24% | 0.0537 / 0.0690 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0010 | - | 0.0002 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0222 | 8.67% | 0.2260 / 0.2223 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0024 | - | 0.0015 / 0.0001 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0211 | 3.26% | 0.6336 / 0.6314 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0256 | 96.85% | 0.0008 / 0.0251 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0317 | 78.82% | 0.0053 / 0.0258 |
| `fpd4_crra_eta05_sobfix_b02_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0002 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0445 | 13.78% | 0.2811 / 0.3080 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0255 | 3.90% | 0.6425 / 0.6424 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0177 | 1.90% | 0.9191 / 0.9296 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0196 | 1.78% | 1.0866 / 1.0955 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0247 | 18.18% | 0.1011 / 0.1063 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0010 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0192 | 6.94% | 0.2461 / 0.2436 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0009 | - | 0.0004 / 0.0001 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0260 | 4.63% | 0.5367 / 0.5452 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0217 | 23.82% | 0.0547 / 0.0690 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0010 | - | 0.0002 / 0.0000 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0222 | 8.70% | 0.2290 / 0.2223 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0024 | - | 0.0015 / 0.0001 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0222 | 3.42% | 0.6380 / 0.6314 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0247 | 93.49% | 0.0016 / 0.0251 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0264 | 65.58% | 0.0099 / 0.0258 |
| `fpd4_crra_eta05_sobmix3_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0004 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0399 | 12.37% | 0.2884 / 0.3080 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0295 | 4.50% | 0.6548 / 0.6424 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0139 | 1.50% | 0.9314 / 0.9296 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0162 | 1.48% | 1.0942 / 1.0955 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0254 | 18.73% | 0.0988 / 0.1063 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0009 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0188 | 6.80% | 0.2436 / 0.2436 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0008 | - | 0.0004 / 0.0001 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0175 | 3.13% | 0.5448 / 0.5452 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0256 | 28.17% | 0.0515 / 0.0690 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0009 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0242 | 9.46% | 0.2234 / 0.2223 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0017 | - | 0.0009 / 0.0001 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0257 | 3.97% | 0.6447 / 0.6314 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0253 | 95.69% | 0.0011 / 0.0251 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0297 | 73.77% | 0.0072 / 0.0258 |
| `fpd4_crra_eta05_sobmix2_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0003 | - | 0.0000 / 0.0000 |


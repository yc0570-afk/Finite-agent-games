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
| `fpd4_crra_eta05_expfix_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, 40 rounds, complete) | simultaneous_final | 2.99%, 4.13%, 4.20%, 75.57% | 3.39% | 3.39% | 0.0302, 0.0182, 0.0206, 0.0016 | 6.66% | 4.66% |
| `fpd4_crra_eta05_expfix_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, 40 rounds, complete) | simultaneous_last_best_responses | 3.12%, 4.21%, 4.31%, 85.58% | 3.51% | 3.50% | 0.0315, 0.0185, 0.0211, 0.0018 | 6.87% | 4.78% |
| `fpd4_crra_eta05_expfix_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, 40 rounds, complete) | simultaneous_previous_round | 3.09%, 4.18%, 4.16%, 68.37% | 3.45% | 3.45% | 0.0311, 0.0184, 0.0204, 0.0015 | 6.59% | 4.65% |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, perturbed start, 40 rounds, complete) | simultaneous_final | 3.08%, 4.56%, 4.06%, 69.16% | 3.49% | 3.49% | 0.0311, 0.0201, 0.0199, 0.0015 | 7.22% | 4.65% |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, perturbed start, 40 rounds, complete) | simultaneous_last_best_responses | 3.00%, 5.20%, 4.06%, 68.56% | 3.56% | 3.56% | 0.0303, 0.0229, 0.0199, 0.0015 | 7.23% | 4.68% |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, perturbed start, 40 rounds, complete) | simultaneous_previous_round | 3.24%, 4.20%, 4.45%, 72.11% | 3.61% | 3.60% | 0.0326, 0.0185, 0.0218, 0.0015 | 7.52% | 4.75% |
| `fpd4_crra_eta05_expfix_random_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 40 rounds, complete) | simultaneous_final | 3.42%, 4.95%, 6.15%, 90.35% | 4.22% | 4.21% | 0.0345, 0.0218, 0.0302, 0.0019 | 7.66% | 5.71% |
| `fpd4_crra_eta05_expfix_random_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 40 rounds, complete) | simultaneous_last_best_responses | 3.37%, 5.05%, 6.41%, 89.55% | 4.27% | 4.26% | 0.0339, 0.0223, 0.0315, 0.0019 | 7.95% | 5.74% |
| `fpd4_crra_eta05_expfix_random_seed0_v1` (eta 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, 40 rounds, complete) | simultaneous_previous_round | 3.54%, 4.95%, 6.09%, 91.50% | 4.27% | 4.27% | 0.0357, 0.0218, 0.0299, 0.0020 | 7.46% | 5.77% |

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
| `fpd4_crra_eta05_expfix_seed0_v1` | 1 | 73.38% | 93.65% | 0.7010 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 2 | 41.68% | 50.87% | 0.3513 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 3 | 24.66% | 28.97% | 0.1833 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 4 | 14.39% | 16.34% | 0.0932 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 5 | 9.17% | 9.97% | 0.0472 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 6 | 6.60% | 6.89% | 0.0239 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 7 | 5.77% | 5.87% | 0.0125 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 8 | 5.20% | 5.23% | 0.0064 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 9 | 5.28% | 5.29% | 0.0035 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 10 | 5.20% | 5.20% | 0.0022 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 11 | 4.95% | 4.96% | 0.0017 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 12 | 4.87% | 4.87% | 0.0014 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 13 | 4.91% | 4.91% | 0.0012 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 14 | 4.92% | 4.92% | 0.0013 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 15 | 4.66% | 4.66% | 0.0014 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 16 | 4.48% | 4.48% | 0.0014 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 17 | 4.45% | 4.45% | 0.0014 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 18 | 4.47% | 4.47% | 0.0014 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 19 | 4.46% | 4.46% | 0.0013 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 20 | 4.39% | 4.39% | 0.0017 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 21 | 4.36% | 4.36% | 0.0019 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 22 | 4.39% | 4.39% | 0.0017 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 23 | 4.36% | 4.37% | 0.0018 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 24 | 4.29% | 4.29% | 0.0019 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 25 | 4.22% | 4.22% | 0.0018 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 26 | 4.06% | 4.06% | 0.0013 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 27 | 4.10% | 4.10% | 0.0012 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 28 | 4.04% | 4.04% | 0.0013 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 29 | 3.99% | 3.99% | 0.0016 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 30 | 3.88% | 3.88% | 0.0017 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 31 | 3.85% | 3.85% | 0.0016 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 32 | 3.84% | 3.84% | 0.0014 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 33 | 3.77% | 3.77% | 0.0013 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 34 | 3.81% | 3.81% | 0.0014 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 35 | 3.86% | 3.87% | 0.0013 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 36 | 3.73% | 3.73% | 0.0015 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 37 | 3.65% | 3.65% | 0.0015 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 38 | 3.60% | 3.60% | 0.0017 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 39 | 3.45% | 3.45% | 0.0015 |
| `fpd4_crra_eta05_expfix_seed0_v1` | 40 | 3.39% | 3.39% | 0.0016 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 1 | 108.39% | 118.32% | 0.5718 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 2 | 57.18% | 62.78% | 0.3121 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 3 | 32.38% | 36.52% | 0.2034 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 4 | 18.56% | 28.25% | 0.2566 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 5 | 11.56% | 27.43% | 0.2997 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 6 | 9.26% | 29.54% | 0.3380 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 7 | 8.47% | 31.71% | 0.3682 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 8 | 8.15% | 33.01% | 0.3853 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 9 | 8.33% | 18.64% | 0.2009 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 10 | 6.89% | 11.57% | 0.1119 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 11 | 5.99% | 8.00% | 0.0639 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 12 | 5.37% | 6.08% | 0.0344 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 13 | 5.04% | 5.35% | 0.0216 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 14 | 4.89% | 4.98% | 0.0112 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 15 | 4.86% | 4.88% | 0.0060 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 16 | 4.76% | 4.77% | 0.0033 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 17 | 4.71% | 4.71% | 0.0022 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 18 | 4.59% | 4.60% | 0.0017 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 19 | 4.51% | 4.52% | 0.0016 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 20 | 4.43% | 4.44% | 0.0018 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 21 | 4.30% | 4.30% | 0.0017 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 22 | 4.17% | 4.17% | 0.0018 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 23 | 4.06% | 4.06% | 0.0016 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 24 | 4.03% | 4.03% | 0.0014 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 25 | 4.03% | 4.03% | 0.0017 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 26 | 3.97% | 3.97% | 0.0016 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 27 | 4.01% | 4.01% | 0.0016 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 28 | 3.97% | 3.98% | 0.0016 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 29 | 3.99% | 3.99% | 0.0015 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 30 | 3.84% | 3.84% | 0.0014 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 31 | 3.90% | 3.90% | 0.0014 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 32 | 3.90% | 3.91% | 0.0016 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 33 | 3.81% | 3.81% | 0.0015 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 34 | 3.86% | 3.86% | 0.0017 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 35 | 3.71% | 3.71% | 0.0015 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 36 | 3.72% | 3.72% | 0.0016 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 37 | 3.54% | 3.54% | 0.0014 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 38 | 3.70% | 3.70% | 0.0013 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 39 | 3.60% | 3.61% | 0.0015 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | 40 | 3.49% | 3.49% | 0.0015 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 1 | 340.81% | 343.95% | 0.5587 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 2 | 212.44% | 213.96% | 0.3062 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 3 | 124.03% | 126.61% | 0.3067 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 4 | 75.50% | 76.88% | 0.1748 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 5 | 44.48% | 51.27% | 0.3072 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 6 | 27.43% | 34.70% | 0.2561 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 7 | 18.57% | 28.20% | 0.2558 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 8 | 14.11% | 20.28% | 0.1754 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 9 | 11.44% | 15.75% | 0.1305 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 10 | 10.07% | 14.36% | 0.1233 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 11 | 9.31% | 11.76% | 0.0867 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 12 | 9.12% | 10.92% | 0.0725 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 13 | 8.82% | 10.83% | 0.0757 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 14 | 8.58% | 9.95% | 0.0606 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 15 | 7.87% | 8.82% | 0.0478 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 16 | 7.44% | 8.04% | 0.0367 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 17 | 7.06% | 7.45% | 0.0287 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 18 | 6.91% | 7.13% | 0.0212 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 19 | 7.03% | 7.15% | 0.0155 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 20 | 6.65% | 6.69% | 0.0092 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 21 | 6.39% | 6.40% | 0.0056 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 22 | 5.96% | 5.96% | 0.0037 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 23 | 5.49% | 5.49% | 0.0025 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 24 | 5.29% | 5.29% | 0.0021 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 25 | 5.10% | 5.10% | 0.0020 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 26 | 5.04% | 5.04% | 0.0018 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 27 | 4.93% | 4.93% | 0.0019 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 28 | 4.84% | 4.84% | 0.0018 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 29 | 4.76% | 4.76% | 0.0019 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 30 | 4.65% | 4.66% | 0.0019 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 31 | 4.56% | 4.56% | 0.0018 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 32 | 4.53% | 4.54% | 0.0019 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 33 | 4.39% | 4.39% | 0.0018 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 34 | 4.41% | 4.41% | 0.0019 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 35 | 4.43% | 4.43% | 0.0018 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 36 | 4.35% | 4.35% | 0.0017 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 37 | 4.25% | 4.25% | 0.0019 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 38 | 4.21% | 4.21% | 0.0020 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 39 | 4.27% | 4.27% | 0.0020 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | 40 | 4.21% | 4.22% | 0.0019 |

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
| `fpd4_crra_eta05_expfix_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0570 | 17.66% | 0.3419 / 0.3080 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0709 | 10.82% | 0.6992 / 0.6424 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0230 | 2.46% | 0.9315 / 0.9296 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0141 | 1.28% | 1.0904 / 1.0955 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0290 | 21.33% | 0.1011 / 0.1063 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0004 | - | 0.0002 / 0.0000 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0204 | 7.40% | 0.2465 / 0.2436 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0008 | - | 0.0006 / 0.0001 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0159 | 2.84% | 0.5492 / 0.5452 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0297 | 32.60% | 0.0525 / 0.0690 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0004 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0223 | 8.74% | 0.2237 / 0.2223 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0010 | - | 0.0008 / 0.0001 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0203 | 3.13% | 0.6324 / 0.6314 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0241 | 91.28% | 0.0023 / 0.0251 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0301 | 74.74% | 0.0078 / 0.0258 |
| `fpd4_crra_eta05_expfix_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0003 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0610 | 18.91% | 0.3424 / 0.3080 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0701 | 10.70% | 0.6990 / 0.6424 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0249 | 2.67% | 0.9321 / 0.9296 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0164 | 1.50% | 1.0848 / 1.0955 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0300 | 22.08% | 0.1023 / 0.1063 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0004 | - | 0.0002 / 0.0000 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0219 | 7.91% | 0.2487 / 0.2436 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0009 | - | 0.0007 / 0.0001 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0186 | 3.31% | 0.5529 / 0.5452 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0294 | 32.28% | 0.0529 / 0.0690 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0004 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0250 | 9.78% | 0.2273 / 0.2223 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0014 | - | 0.0010 / 0.0001 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0165 | 2.55% | 0.6357 / 0.6314 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0248 | 93.96% | 0.0016 / 0.0251 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0267 | 66.34% | 0.0109 / 0.0258 |
| `fpd4_crra_eta05_expfix_perturbed_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0006 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P1 | [0, 0.05) | FD active | 577 | 0.0593 | 18.37% | 0.3507 / 0.3080 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P1 | [0.05, 0.2) | FD active | 8001 | 0.0691 | 10.55% | 0.6968 / 0.6424 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P1 | [0.2, 0.5) | FD active | 15492 | 0.0283 | 3.04% | 0.9251 / 0.9296 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P1 | [0.5, inf) | FD active | 39930 | 0.0241 | 2.20% | 1.0763 / 1.0955 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P2 | [0, 0.05) | FD inactive | 16 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P2 | [0.05, 0.2) | FD active | 4426 | 0.0304 | 22.43% | 0.1000 / 0.1063 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P2 | [0.05, 0.2) | FD inactive | 3563 | 0.0006 | - | 0.0003 / 0.0000 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P2 | [0.2, 0.5) | FD active | 21233 | 0.0229 | 8.29% | 0.2496 / 0.2436 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P2 | [0.2, 0.5) | FD inactive | 635 | 0.0028 | - | 0.0020 / 0.0001 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P2 | [0.5, inf) | FD active | 34127 | 0.0212 | 3.77% | 0.5463 / 0.5452 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P3 | [0, 0.05) | FD inactive | 112 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P3 | [0.05, 0.2) | FD active | 2550 | 0.0297 | 32.65% | 0.0540 / 0.0690 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P3 | [0.05, 0.2) | FD inactive | 4635 | 0.0005 | - | 0.0001 / 0.0000 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P3 | [0.2, 0.5) | FD active | 22677 | 0.0255 | 9.99% | 0.2274 / 0.2223 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P3 | [0.2, 0.5) | FD inactive | 953 | 0.0016 | - | 0.0012 / 0.0001 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P3 | [0.5, inf) | FD active | 33073 | 0.0354 | 5.45% | 0.6367 / 0.6314 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P4 | [0, 0.05) | FD inactive | 96 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P4 | [0.05, 0.2) | FD inactive | 6896 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P4 | [0.2, 0.5) | FD active | 3 | 0.0261 | 98.92% | 0.0003 / 0.0251 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P4 | [0.2, 0.5) | FD inactive | 25533 | 0.0000 | - | 0.0000 / 0.0000 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P4 | [0.5, inf) | FD active | 181 | 0.0362 | 89.93% | 0.0031 / 0.0258 |
| `fpd4_crra_eta05_expfix_random_seed0_v1` | P4 | [0.5, inf) | FD inactive | 31291 | 0.0002 | - | 0.0000 / 0.0000 |


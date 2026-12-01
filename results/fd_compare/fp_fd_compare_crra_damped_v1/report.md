# Fictitious play (general CRRA) against the four-player FD reference

Finest FD run: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_general_4p_p61_m128_v1`. Query states: `/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fd_query_states_p61.pt` (64000 states, 801 with some wealth below 0.05), the same states as every earlier FD comparison.

Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players. Player 4 barely mines in the FD equilibrium, so read its absolute RMS.

## FD self-convergence (difference to the finest run)

| FD run | points | steps | action rel. error (players 1-4) | all |
|---|---:|---:|---|---:|
| `fd_general_4p_p31_m64_v1` | 31 | 64 | 1.66%, 1.40%, 4.11%, 53.68% | 2.24% |
| `fd_general_4p_p41_m64_v1` | 41 | 64 | 0.72%, 0.67%, 1.81%, 30.88% | 0.99% |

## Fictitious play against the finest FD run

| Run | Policy | action rel. error (players 1-4) | all | 1-3 | abs. RMS (players 1-4) | low wealth: 1-3 | t = 0: 1-3 |
|---|---|---|---:|---:|---|---:|---:|
| `fpdamp4_crra_eta05_seed0_v1` (40 rounds, complete) | simultaneous_final | 2.96%, 4.19%, 5.24%, 71.32% | 3.62% | 3.61% | 0.0299, 0.0185, 0.0257, 0.0015 | 6.80% | 5.00% |
| `fpdamp4_crra_eta05_seed0_v1` (40 rounds, complete) | simultaneous_last_best_responses | 2.96%, 4.17%, 5.90%, 81.14% | 3.78% | 3.78% | 0.0299, 0.0184, 0.0290, 0.0017 | 7.21% | 5.11% |
| `fpdamp4_crra_eta05_seed0_v1` (40 rounds, complete) | simultaneous_previous_round | 3.04%, 4.37%, 4.78%, 66.48% | 3.58% | 3.58% | 0.0306, 0.0193, 0.0235, 0.0014 | 6.57% | 4.98% |
| `fpsim_crra_latent_seed0_v1` (20 rounds, complete) | simultaneous_final | 3.98%, 5.42%, 5.61%, 83.15% | 4.50% | 4.50% | 0.0402, 0.0239, 0.0275, 0.0018 | 8.01% | 6.00% |
| `fpsim_crra_latent_seed0_v1` (20 rounds, complete) | simultaneous_previous_round | 3.91%, 5.26%, 8.39%, 83.15% | 5.11% | 5.11% | 0.0395, 0.0232, 0.0412, 0.0018 | 8.16% | 7.12% |
| `fp_crra_secant_seed0_v1` (100 iterations, complete) | fp_average_exact | 3.14%, 5.33%, 4.78%, 1712.16% | 4.88% | 3.81% | 0.0317, 0.0235, 0.0234, 0.0368 | 6.51% | 4.96% |
| `fp_crra_secant_seed0_v1` (100 iterations, complete) | fp_average_distilled | 3.19%, 5.52%, 4.87%, 1323.41% | 4.55% | 3.89% | 0.0322, 0.0243, 0.0239, 0.0284 | 7.04% | 5.02% |
| `fp_crra_secant_seed0_v1` (100 iterations, complete) | fp_last_best_responses | 2.08%, 4.01%, 4.32%, 66.40% | 2.88% | 2.88% | 0.0210, 0.0177, 0.0212, 0.0014 | 5.78% | 3.86% |
| `fp_crra_secant_seed0_v1` (100 iterations, complete) | fp_average_last_half | 2.39%, 4.38%, 4.40%, 103.03% | 3.13% | 3.13% | 0.0241, 0.0193, 0.0216, 0.0022 | 6.05% | 4.31% |

FD action RMS on these states (players 1-4): 1.0081, 0.4410, 0.4907, 0.0021.

## Alternating and simultaneous runs: the profile after every round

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
| `fpsim_crra_latent_seed0_v1` | 1 | 68.24% | 266.99% | 3.1098 |
| `fpsim_crra_latent_seed0_v1` | 2 | 68.58% | 69.15% | 0.1062 |
| `fpsim_crra_latent_seed0_v1` | 3 | 23.06% | 23.36% | 0.0451 |
| `fpsim_crra_latent_seed0_v1` | 4 | 9.85% | 9.92% | 0.0145 |
| `fpsim_crra_latent_seed0_v1` | 5 | 8.15% | 8.15% | 0.0021 |
| `fpsim_crra_latent_seed0_v1` | 6 | 6.51% | 6.51% | 0.0021 |
| `fpsim_crra_latent_seed0_v1` | 7 | 5.34% | 5.35% | 0.0020 |
| `fpsim_crra_latent_seed0_v1` | 8 | 5.31% | 5.34% | 0.0061 |
| `fpsim_crra_latent_seed0_v1` | 9 | 5.21% | 5.21% | 0.0018 |
| `fpsim_crra_latent_seed0_v1` | 10 | 4.68% | 4.68% | 0.0019 |
| `fpsim_crra_latent_seed0_v1` | 11 | 4.96% | 4.96% | 0.0018 |
| `fpsim_crra_latent_seed0_v1` | 12 | 6.29% | 6.29% | 0.0015 |
| `fpsim_crra_latent_seed0_v1` | 13 | 4.78% | 4.78% | 0.0017 |
| `fpsim_crra_latent_seed0_v1` | 14 | 4.89% | 4.89% | 0.0014 |
| `fpsim_crra_latent_seed0_v1` | 15 | 4.73% | 4.73% | 0.0015 |
| `fpsim_crra_latent_seed0_v1` | 16 | 4.74% | 4.74% | 0.0011 |
| `fpsim_crra_latent_seed0_v1` | 17 | 4.51% | 4.51% | 0.0015 |
| `fpsim_crra_latent_seed0_v1` | 18 | 5.49% | 5.49% | 0.0026 |
| `fpsim_crra_latent_seed0_v1` | 19 | 5.11% | 5.11% | 0.0018 |
| `fpsim_crra_latent_seed0_v1` | 20 | 4.50% | 4.50% | 0.0018 |


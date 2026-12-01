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
| `fpsim_crra_latent_seed0_v1` (20 rounds, complete) | simultaneous_final | 3.98%, 5.42%, 5.61%, 83.15% | 4.50% | 4.50% | 0.0402, 0.0239, 0.0275, 0.0018 | 8.01% | 6.00% |
| `fpsim_crra_latent_seed0_v1` (20 rounds, complete) | simultaneous_previous_round | 3.91%, 5.26%, 8.39%, 83.15% | 5.11% | 5.11% | 0.0395, 0.0232, 0.0412, 0.0018 | 8.16% | 7.12% |
| `fpsim_crra_nblatent_seed0_v1` (20 rounds, complete) | simultaneous_final | 3.71%, 3.71%, 4.70%, 82.90% | 3.90% | 3.89% | 0.0374, 0.0164, 0.0230, 0.0018 | 7.35% | 5.59% |
| `fpsim_crra_nblatent_seed0_v1` (20 rounds, complete) | simultaneous_previous_round | 3.69%, 3.50%, 4.42%, 74.13% | 3.80% | 3.80% | 0.0372, 0.0154, 0.0217, 0.0016 | 7.12% | 5.63% |
| `fpsim_crra_nbexp_seed0_v1` (20 rounds, complete) | simultaneous_final | 3.69%, 5.14%, 4.37%, 180.16% | 4.04% | 4.03% | 0.0371, 0.0227, 0.0214, 0.0039 | 8.82% | 5.41% |
| `fpsim_crra_nbexp_seed0_v1` (20 rounds, complete) | simultaneous_previous_round | 3.39%, 3.62%, 5.07%, 114.06% | 3.76% | 3.75% | 0.0342, 0.0160, 0.0249, 0.0024 | 6.75% | 5.60% |
| `fpalt_crra_latent_seed0_v2` (20 rounds, complete) | alternating_final | 3.60%, 5.11%, 8.35%, 55.91% | 4.91% | 4.91% | 0.0363, 0.0225, 0.0410, 0.0012 | 7.90% | 6.01% |
| `fpalt_crra_latent_seed0_v2` (20 rounds, complete) | alternating_previous_round | 3.87%, 4.77%, 5.49%, 68.87% | 4.31% | 4.31% | 0.0390, 0.0211, 0.0269, 0.0015 | 8.19% | 5.99% |
| `fpalt_crra_nblatent_seed0_v2` (20 rounds, complete) | alternating_final | 3.33%, 3.08%, 4.21%, 67.79% | 3.46% | 3.46% | 0.0335, 0.0136, 0.0206, 0.0015 | 6.75% | 5.09% |
| `fpalt_crra_nblatent_seed0_v2` (20 rounds, complete) | alternating_previous_round | 3.78%, 3.71%, 3.60%, 74.29% | 3.74% | 3.74% | 0.0381, 0.0164, 0.0177, 0.0016 | 7.47% | 5.42% |
| `fpalt_crra_nbexp_seed0_v2` (20 rounds, complete) | alternating_final | 3.24%, 4.44%, 4.59%, 1874.25% | 4.96% | 3.67% | 0.0327, 0.0196, 0.0225, 0.0402 | 6.85% | 5.34% |
| `fpalt_crra_nbexp_seed0_v2` (20 rounds, complete) | alternating_previous_round | 3.35%, 4.29%, 4.11%, 2533.47% | 5.79% | 3.62% | 0.0337, 0.0189, 0.0201, 0.0544 | 6.96% | 5.25% |
| `fp_crra_secant_seed0_v1` (100 iterations, complete) | fp_average_exact | 3.14%, 5.33%, 4.78%, 1712.16% | 4.88% | 3.81% | 0.0317, 0.0235, 0.0234, 0.0368 | 6.51% | 4.96% |
| `fp_crra_secant_seed0_v1` (100 iterations, complete) | fp_average_distilled | 3.19%, 5.52%, 4.87%, 1323.41% | 4.55% | 3.89% | 0.0322, 0.0243, 0.0239, 0.0284 | 7.04% | 5.02% |
| `fp_crra_secant_seed0_v1` (100 iterations, complete) | fp_last_best_responses | 2.08%, 4.01%, 4.32%, 66.40% | 2.88% | 2.88% | 0.0210, 0.0177, 0.0212, 0.0014 | 5.78% | 3.86% |
| `fp_crra_secant_seed0_v1` (100 iterations, complete) | fp_average_last_half | 2.39%, 4.38%, 4.40%, 103.03% | 3.13% | 3.13% | 0.0241, 0.0193, 0.0216, 0.0022 | 6.05% | 4.31% |

FD action RMS on these states (players 1-4): 1.0081, 0.4410, 0.4907, 0.0021.

## Alternating and simultaneous runs: the profile after every round

| Run | Round | players 1-3 rel. error | all | P4 abs. RMS |
|---|---:|---:|---:|---:|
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
| `fpsim_crra_nblatent_seed0_v1` | 1 | 54.57% | 56.42% | 0.1724 |
| `fpsim_crra_nblatent_seed0_v1` | 2 | 22.99% | 22.99% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 3 | 9.68% | 9.68% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 4 | 7.98% | 7.98% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 5 | 5.95% | 5.95% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 6 | 5.12% | 5.12% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 7 | 4.64% | 4.65% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 8 | 4.42% | 4.43% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 9 | 4.85% | 4.85% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 10 | 4.14% | 4.14% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 11 | 4.73% | 4.73% | 0.0021 |
| `fpsim_crra_nblatent_seed0_v1` | 12 | 4.04% | 4.04% | 0.0020 |
| `fpsim_crra_nblatent_seed0_v1` | 13 | 4.36% | 4.37% | 0.0020 |
| `fpsim_crra_nblatent_seed0_v1` | 14 | 4.24% | 4.24% | 0.0019 |
| `fpsim_crra_nblatent_seed0_v1` | 15 | 4.29% | 4.29% | 0.0018 |
| `fpsim_crra_nblatent_seed0_v1` | 16 | 4.09% | 4.09% | 0.0015 |
| `fpsim_crra_nblatent_seed0_v1` | 17 | 3.69% | 3.70% | 0.0017 |
| `fpsim_crra_nblatent_seed0_v1` | 18 | 3.66% | 3.66% | 0.0019 |
| `fpsim_crra_nblatent_seed0_v1` | 19 | 3.80% | 3.80% | 0.0016 |
| `fpsim_crra_nblatent_seed0_v1` | 20 | 3.89% | 3.90% | 0.0018 |
| `fpsim_crra_nbexp_seed0_v1` | 1 | 94.48% | 94.48% | 0.0021 |
| `fpsim_crra_nbexp_seed0_v1` | 2 | 93.32% | 93.45% | 0.0584 |
| `fpsim_crra_nbexp_seed0_v1` | 3 | 39.98% | 42.62% | 0.1781 |
| `fpsim_crra_nbexp_seed0_v1` | 4 | 14.76% | 14.82% | 0.0161 |
| `fpsim_crra_nbexp_seed0_v1` | 5 | 7.30% | 7.31% | 0.0035 |
| `fpsim_crra_nbexp_seed0_v1` | 6 | 5.75% | 5.77% | 0.0060 |
| `fpsim_crra_nbexp_seed0_v1` | 7 | 5.07% | 5.08% | 0.0032 |
| `fpsim_crra_nbexp_seed0_v1` | 8 | 4.24% | 4.24% | 0.0021 |
| `fpsim_crra_nbexp_seed0_v1` | 9 | 4.27% | 4.27% | 0.0019 |
| `fpsim_crra_nbexp_seed0_v1` | 10 | 4.71% | 4.73% | 0.0052 |
| `fpsim_crra_nbexp_seed0_v1` | 11 | 4.38% | 4.38% | 0.0022 |
| `fpsim_crra_nbexp_seed0_v1` | 12 | 3.98% | 3.98% | 0.0019 |
| `fpsim_crra_nbexp_seed0_v1` | 13 | 4.41% | 4.83% | 0.0236 |
| `fpsim_crra_nbexp_seed0_v1` | 14 | 4.40% | 4.41% | 0.0029 |
| `fpsim_crra_nbexp_seed0_v1` | 15 | 4.32% | 4.33% | 0.0020 |
| `fpsim_crra_nbexp_seed0_v1` | 16 | 4.34% | 4.36% | 0.0051 |
| `fpsim_crra_nbexp_seed0_v1` | 17 | 4.57% | 10.02% | 0.1075 |
| `fpsim_crra_nbexp_seed0_v1` | 18 | 3.50% | 3.55% | 0.0066 |
| `fpsim_crra_nbexp_seed0_v1` | 19 | 3.75% | 3.76% | 0.0024 |
| `fpsim_crra_nbexp_seed0_v1` | 20 | 4.03% | 4.04% | 0.0039 |
| `fpalt_crra_latent_seed0_v2` | 1 | 59.84% | 59.89% | 0.0290 |
| `fpalt_crra_latent_seed0_v2` | 2 | 33.31% | 33.32% | 0.0084 |
| `fpalt_crra_latent_seed0_v2` | 3 | 7.23% | 7.23% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 4 | 6.20% | 6.20% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 5 | 5.04% | 5.05% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 6 | 4.90% | 4.91% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 7 | 4.65% | 4.65% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 8 | 4.81% | 4.81% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 9 | 4.99% | 4.99% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 10 | 4.86% | 4.86% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 11 | 4.73% | 4.73% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 12 | 4.66% | 4.67% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 13 | 5.24% | 5.24% | 0.0021 |
| `fpalt_crra_latent_seed0_v2` | 14 | 4.18% | 4.18% | 0.0019 |
| `fpalt_crra_latent_seed0_v2` | 15 | 4.01% | 4.01% | 0.0016 |
| `fpalt_crra_latent_seed0_v2` | 16 | 4.46% | 4.46% | 0.0017 |
| `fpalt_crra_latent_seed0_v2` | 17 | 4.30% | 4.31% | 0.0018 |
| `fpalt_crra_latent_seed0_v2` | 18 | 4.09% | 4.09% | 0.0015 |
| `fpalt_crra_latent_seed0_v2` | 19 | 4.31% | 4.31% | 0.0015 |
| `fpalt_crra_latent_seed0_v2` | 20 | 4.91% | 4.91% | 0.0012 |
| `fpalt_crra_nblatent_seed0_v2` | 1 | 52.65% | 52.65% | 0.0021 |
| `fpalt_crra_nblatent_seed0_v2` | 2 | 7.85% | 7.85% | 0.0021 |
| `fpalt_crra_nblatent_seed0_v2` | 3 | 6.49% | 6.49% | 0.0021 |
| `fpalt_crra_nblatent_seed0_v2` | 4 | 5.01% | 5.01% | 0.0021 |
| `fpalt_crra_nblatent_seed0_v2` | 5 | 5.01% | 5.01% | 0.0020 |
| `fpalt_crra_nblatent_seed0_v2` | 6 | 4.71% | 4.71% | 0.0019 |
| `fpalt_crra_nblatent_seed0_v2` | 7 | 4.48% | 4.48% | 0.0021 |
| `fpalt_crra_nblatent_seed0_v2` | 8 | 4.85% | 4.85% | 0.0018 |
| `fpalt_crra_nblatent_seed0_v2` | 9 | 5.16% | 5.17% | 0.0015 |
| `fpalt_crra_nblatent_seed0_v2` | 10 | 4.57% | 4.57% | 0.0015 |
| `fpalt_crra_nblatent_seed0_v2` | 11 | 4.45% | 4.45% | 0.0014 |
| `fpalt_crra_nblatent_seed0_v2` | 12 | 6.83% | 6.84% | 0.0015 |
| `fpalt_crra_nblatent_seed0_v2` | 13 | 4.97% | 4.98% | 0.0017 |
| `fpalt_crra_nblatent_seed0_v2` | 14 | 4.36% | 4.36% | 0.0017 |
| `fpalt_crra_nblatent_seed0_v2` | 15 | 4.45% | 4.45% | 0.0015 |
| `fpalt_crra_nblatent_seed0_v2` | 16 | 4.10% | 4.10% | 0.0015 |
| `fpalt_crra_nblatent_seed0_v2` | 17 | 3.84% | 3.84% | 0.0014 |
| `fpalt_crra_nblatent_seed0_v2` | 18 | 3.67% | 3.67% | 0.0015 |
| `fpalt_crra_nblatent_seed0_v2` | 19 | 3.74% | 3.74% | 0.0016 |
| `fpalt_crra_nblatent_seed0_v2` | 20 | 3.46% | 3.46% | 0.0015 |
| `fpalt_crra_nbexp_seed0_v2` | 1 | 85.90% | 116.87% | 0.9547 |
| `fpalt_crra_nbexp_seed0_v2` | 2 | 29.16% | 30.57% | 0.1106 |
| `fpalt_crra_nbexp_seed0_v2` | 3 | 7.30% | 9.82% | 0.0791 |
| `fpalt_crra_nbexp_seed0_v2` | 4 | 6.63% | 8.06% | 0.0551 |
| `fpalt_crra_nbexp_seed0_v2` | 5 | 4.36% | 4.85% | 0.0256 |
| `fpalt_crra_nbexp_seed0_v2` | 6 | 4.33% | 4.62% | 0.0195 |
| `fpalt_crra_nbexp_seed0_v2` | 7 | 3.52% | 3.56% | 0.0069 |
| `fpalt_crra_nbexp_seed0_v2` | 8 | 4.44% | 4.49% | 0.0081 |
| `fpalt_crra_nbexp_seed0_v2` | 9 | 3.88% | 4.34% | 0.0235 |
| `fpalt_crra_nbexp_seed0_v2` | 10 | 4.19% | 9.97% | 0.1090 |
| `fpalt_crra_nbexp_seed0_v2` | 11 | 4.38% | 13.52% | 0.1542 |
| `fpalt_crra_nbexp_seed0_v2` | 12 | 4.01% | 12.35% | 0.1407 |
| `fpalt_crra_nbexp_seed0_v2` | 13 | 4.10% | 9.53% | 0.1036 |
| `fpalt_crra_nbexp_seed0_v2` | 14 | 4.16% | 12.96% | 0.1479 |
| `fpalt_crra_nbexp_seed0_v2` | 15 | 3.60% | 12.86% | 0.1488 |
| `fpalt_crra_nbexp_seed0_v2` | 16 | 3.81% | 10.74% | 0.1210 |
| `fpalt_crra_nbexp_seed0_v2` | 17 | 3.84% | 8.98% | 0.0978 |
| `fpalt_crra_nbexp_seed0_v2` | 18 | 5.11% | 8.34% | 0.0794 |
| `fpalt_crra_nbexp_seed0_v2` | 19 | 3.62% | 5.79% | 0.0544 |
| `fpalt_crra_nbexp_seed0_v2` | 20 | 3.67% | 4.96% | 0.0402 |


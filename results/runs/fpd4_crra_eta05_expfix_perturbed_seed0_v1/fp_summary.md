# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, exp actors, label weight 0.03, one-sided near-zero, perturbed start)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; exponential output q = exp(min(f, log 50)) > 0 (never exactly zero), labels log(clip(q*, 0.0001, 50)), inactive at effort <= 0.001, start at initial action 0.8 (as the latent actors); one-sided near-zero label term: rows with effort target <= 0.001 only penalise f above log(native quantity at effort 0.001); label-term weight 0.03; perturbed start: the constant start plus the last layer at PyTorch's default random initialization (drawn from the seed). Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use fresh value-only critics.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 45, 53, 59, 20 | P1, P2, P3, P4 | P4: 1.07e+00 (2.5e-02) | 1.68e+00 (3.0e-02) | - | 93.96% | 710.15% | 494 |
| 2 | 35, 38, 35, 13 | P1, P2, P3, P4 | P4: 4.89e-01 (1.7e-02) | 6.81e-01 (2.1e-02) | - | 79.19% | 381.76% | 255 |
| 3 | 15, 29, 32, 13 | P1, P2, P3, P4 | P4: 2.13e-01 (8.7e-03) | 2.89e-01 (1.2e-02) | - | 57.50% | 171.00% | 238 |
| 4 | 33, 24, 23, 35 | P1, P3, P4 | P4: 8.76e-02 (7.2e-03) | 1.30e-01 (9.9e-03) | - | 41.27% | 64.81% | 265 |
| 5 | 13, 22, 17, 17 | none | P4: 4.90e-02 (2.8e-03) | 7.09e-02 (6.3e-03) | P4 | 18.32% | 32.41% | 196 |
| 6 | 16, 20, 19, 16 | P4 | P4: 2.22e-02 (2.7e-03) | 3.15e-02 (5.1e-03) | - | 29.34% | 49.21% | 193 |
| 7 | 10, 12, 16, 20 | none | P4: 1.07e-02 (1.9e-03) | 1.52e-02 (3.9e-03) | P4 | 13.45% | 24.60% | 199 |
| 8 | 12, 11, 10, 16 | none | P4: 8.62e-03 (4.5e-04) | 9.30e-03 (2.9e-03) | P4 (fresh critic) | 6.43% | 12.30% | 441 |
| 9 | 12, 15, 10, 20 | P4 | P4: 4.42e-03 (7.5e-04) | 7.28e-03 (2.3e-03) | - | 93.73% | 519.33% | 217 |
| 10 | 11, 17, 18, 17 | none | P4: 1.77e-03 (1.2e-03) | -1.49e-03 (2.4e-03) | - | 82.54% | 251.16% | 226 |
| 11 | 10, 13, 10, 12 | none | P3: 1.03e-03 (1.6e-03) | 4.82e-04 (2.2e-03) | - | 68.99% | 137.98% | 180 |
| 12 | 15, 18, 10, 10 | none | P4: 4.94e-04 (2.0e-04) | -9.60e-04 (1.8e-03) | - | 37.94% | 75.89% | 248 |
| 13 | 10, 14, 12, 15 | none | P2: 8.37e-04 (9.1e-04) | 1.35e-04 (1.6e-03) | - | 19.35% | 38.70% | 230 |
| 14 | 10, 10, 13, 26 | none | P3: 7.87e-04 (7.0e-04) | 6.10e-04 (1.4e-03) | - | 12.79% | 25.50% | 370 |
| 15 | 13, 14, 10, 10 | none | P3: 2.82e-04 (1.0e-03) | -2.75e-04 (1.5e-03) | - | 6.54% | 13.07% | 212 |
| 16 | 12, 11, 11, 10 | none | P3: 4.60e-04 (6.7e-04) | -7.50e-04 (1.2e-03) | - | 3.99% | 7.96% | 192 |
| 17 | 12, 13, 10, 11 | none | P1: 5.01e-04 (6.3e-04) | -1.24e-04 (1.1e-03) | - | 1.88% | 3.72% | 200 |
| 18 | 13, 13, 10, 11 | none | P3: 6.16e-04 (1.1e-03) | 3.22e-04 (1.7e-03) | - | 1.87% | 3.67% | 201 |
| 19 | 12, 12, 11, 12 | none | P3: 1.42e-03 (1.3e-03) | 1.28e-03 (1.7e-03) | - | 0.96% | 1.88% | 191 |
| 20 | 11, 10, 11, 10 | none | P1: 7.87e-04 (7.3e-04) | 2.11e-03 (1.2e-03) | - | 1.34% | 2.70% | 174 |
| 21 | 10, 11, 10, 10 | none | P3: 1.07e-03 (1.1e-03) | 1.78e-03 (1.4e-03) | - | 1.44% | 2.91% | 162 |
| 22 | 13, 13, 10, 14 | none | P4: 2.95e-05 (1.3e-05) | -1.39e-03 (1.2e-03) | - | 1.33% | 2.66% | 202 |
| 23 | 13, 32, 10, 13 | none | P3: 8.91e-04 (1.1e-03) | 1.01e-03 (1.5e-03) | - | 1.86% | 3.79% | 364 |
| 24 | 10, 12, 10, 10 | none | P3: 1.18e-03 (1.1e-03) | 5.70e-04 (1.5e-03) | - | 1.76% | 3.52% | 172 |
| 25 | 12, 14, 13, 14 | none | P3: 6.00e-04 (8.0e-04) | 8.16e-04 (1.2e-03) | - | 2.03% | 4.06% | 200 |
| 26 | 10, 13, 10, 15 | none | P1: 5.39e-04 (6.5e-04) | -5.38e-04 (1.3e-03) | - | 1.18% | 2.36% | 204 |
| 27 | 10, 10, 12, 13 | none | P3: 7.38e-04 (1.5e-03) | 1.22e-04 (2.0e-03) | - | 1.12% | 2.21% | 185 |
| 28 | 10, 10, 13, 10 | none | P3: 1.09e-03 (9.4e-04) | 2.46e-03 (1.4e-03) | - | 1.37% | 2.75% | 182 |
| 29 | 11, 10, 16, 10 | none | P3: 2.54e-04 (8.5e-04) | -5.29e-04 (1.4e-03) | - | 1.47% | 2.99% | 230 |
| 30 | 14, 16, 13, 10 | none | P1: 5.61e-04 (3.6e-04) | -1.09e-04 (1.4e-03) | - | 1.71% | 3.46% | 217 |
| 31 | 12, 10, 10, 10 | none | P4: 1.98e-05 (6.7e-06) | -1.88e-03 (1.2e-03) | - | 1.51% | 3.00% | 180 |
| 32 | 11, 10, 11, 10 | none | P2: 4.38e-04 (5.1e-04) | 8.78e-04 (1.1e-03) | - | 1.55% | 3.10% | 168 |
| 33 | 10, 12, 14, 13 | none | P3: 1.96e-03 (7.2e-04) | 1.98e-03 (1.3e-03) | - | 1.09% | 2.19% | 206 |
| 34 | 12, 12, 16, 15 | none | P4: 1.09e-05 (3.1e-06) | -1.22e-03 (1.5e-03) | - | 0.83% | 1.66% | 217 |
| 35 | 15, 12, 10, 17 | none | P3: 1.17e-03 (1.4e-03) | 7.34e-04 (1.8e-03) | - | 1.79% | 3.52% | 221 |
| 36 | 10, 10, 13, 10 | none | P1: 1.01e-03 (6.3e-04) | 7.98e-04 (1.4e-03) | - | 1.45% | 2.86% | 185 |
| 37 | 12, 10, 11, 11 | none | P3: 1.61e-03 (9.0e-04) | 3.03e-03 (1.2e-03) | - | 1.65% | 3.31% | 171 |
| 38 | 10, 13, 10, 12 | none | P4: 3.15e-05 (3.0e-05) | -2.46e-03 (1.7e-03) | - | 1.18% | 2.38% | 183 |
| 39 | 11, 11, 12, 14 | none | P2: 7.23e-04 (1.0e-03) | -7.83e-04 (1.4e-03) | - | 1.30% | 2.60% | 192 |
| 40 | 11, 10, 10, 10 | none | P4: -2.76e-05 (1.2e-05) | -9.91e-04 (1.3e-03) | - | 1.33% | 2.69% | 163 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.975, 0.886, 1.5, 0.386.

## Exp actors, one-sided near-zero rule: actor fit in the last inner round of each search

Per player (P1, P2, ...): effort-fit RMSE on rows with effort target > tolerance (positive) and on near-zero rows; share of near-zero rows; share of all rows whose positive target was labelled at the label floor; share of all rows that are near-zero but fitted above the one-sided threshold.

| Round | Positive-row RMSE | Near-zero-row RMSE | Near-zero share | Positive rows at label floor | Near-zero rows above threshold |
|---:|---|---|---|---|---|
| 1 | 0.0485 / 0.0291 / 0.0281 / 0.0478 | 0.0154 / 0.0054 / 0.0088 / 0.0069 | 0.198 / 0.599 / 0.391 / 0.913 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.082 / 0.120 / 0.115 / 0.273 |
| 2 | 0.0323 / 0.0276 / 0.0473 / 0.0530 | 0.0126 / 0.0082 / 0.0105 / 0.0102 | 0.044 / 0.368 / 0.235 / 0.910 | 0.0e+00 / 0.0e+00 / 6.1e-05 / 0.0e+00 | 0.024 / 0.136 / 0.087 / 0.234 |
| 3 | 0.0240 / 0.0196 / 0.0214 / 0.0589 | 0.0108 / 0.0063 / 0.0135 / 0.0061 | 0.011 / 0.185 / 0.174 / 0.917 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.011 / 0.077 / 0.058 / 0.141 |
| 4 | 0.0215 / 0.0200 / 0.0197 / 0.7132 | 0.0503 / 0.0060 / 0.0051 / 0.0039 | 0.000 / 0.121 / 0.134 / 0.921 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.063 / 0.058 / 0.088 |
| 5 | 0.0171 / 0.0165 / 0.0222 / 0.8305 | 0.0739 / 0.0070 / 0.0114 / 0.0072 | 0.001 / 0.077 / 0.128 / 0.929 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.039 / 0.051 / 0.111 |
| 6 | 0.0193 / 0.0209 / 0.0295 / 2.0226 | 0.1662 / 0.0201 / 0.0078 / 0.0025 | 0.000 / 0.091 / 0.112 / 0.917 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.041 / 0.044 / 0.063 |
| 7 | 0.0163 / 0.0163 / 0.0172 / 0.9296 | 0.0637 / 0.0146 / 0.0234 / 0.0092 | 0.001 / 0.096 / 0.121 / 0.938 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.042 / 0.042 / 0.093 |
| 8 | 0.0200 / 0.0135 / 0.0167 / 0.2990 | 0.2134 / 0.0094 / 0.0155 / 0.0057 | 0.001 / 0.081 / 0.106 / 0.910 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.034 / 0.037 / 0.097 |
| 9 | 0.0197 / 0.0165 / 0.0196 / 0.0339 | 0.1455 / 0.0114 / 0.0212 / 0.0019 | 0.002 / 0.095 / 0.111 / 0.982 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.002 / 0.039 / 0.044 / 0.042 |
| 10 | 0.0138 / 0.0126 / 0.0128 / 0.0175 | 0.0765 / 0.0094 / 0.0154 / 0.0012 | 0.000 / 0.096 / 0.114 / 0.983 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.041 / 0.025 / 0.033 |
| 11 | 0.0162 / 0.0141 / 0.0117 / 0.0266 | - / 0.0035 / 0.0067 / 0.0011 | 0.000 / 0.088 / 0.142 / 0.989 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.034 / 0.035 / 0.027 |
| 12 | 0.0100 / 0.0099 / 0.0124 / 0.0227 | 0.0684 / 0.0022 / 0.0024 / 0.0004 | 0.000 / 0.091 / 0.127 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.028 / 0.036 / 0.016 |
| 13 | 0.0129 / 0.0152 / 0.0104 / 0.0072 | - / 0.0022 / 0.0024 / 0.0003 | 0.000 / 0.076 / 0.102 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.034 / 0.032 / 0.009 |
| 14 | 0.0099 / 0.0090 / 0.0107 / 0.0175 | - / 0.0020 / 0.0015 / 0.0005 | 0.000 / 0.090 / 0.117 / 0.995 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.030 / 0.033 / 0.014 |
| 15 | 0.0141 / 0.0086 / 0.0099 / 0.0133 | - / 0.0019 / 0.0019 / 0.0003 | 0.000 / 0.096 / 0.115 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.035 / 0.035 / 0.011 |
| 16 | 0.0155 / 0.0106 / 0.0100 / 0.0211 | 0.0705 / 0.0016 / 0.0020 / 0.0003 | 0.000 / 0.081 / 0.134 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.023 / 0.034 / 0.012 |
| 17 | 0.0121 / 0.0079 / 0.0098 / 0.0111 | - / 0.0023 / 0.0021 / 0.0005 | 0.000 / 0.079 / 0.122 / 0.992 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.031 / 0.035 / 0.013 |
| 18 | 0.0091 / 0.0156 / 0.0101 / 0.0235 | - / 0.0020 / 0.0020 / 0.0006 | 0.000 / 0.091 / 0.122 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.032 / 0.027 / 0.019 |
| 19 | 0.0090 / 0.0110 / 0.0092 / 0.0131 | 0.0317 / 0.0022 / 0.0018 / 0.0003 | 0.001 / 0.075 / 0.124 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.024 / 0.032 / 0.010 |
| 20 | 0.0081 / 0.0087 / 0.0091 / 0.0127 | - / 0.0140 / 0.0025 / 0.0006 | 0.000 / 0.087 / 0.094 / 0.993 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.025 / 0.028 / 0.017 |
| 21 | 0.0106 / 0.0087 / 0.0090 / 0.0114 | - / 0.0017 / 0.0018 / 0.0002 | 0.000 / 0.101 / 0.120 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.030 / 0.033 / 0.008 |
| 22 | 0.0086 / 0.0071 / 0.0085 / 0.0153 | - / 0.0019 / 0.0015 / 0.0002 | 0.000 / 0.085 / 0.126 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.024 / 0.034 / 0.006 |
| 23 | 0.0106 / 0.0093 / 0.0138 / 0.0148 | - / 0.0021 / 0.0018 / 0.0003 | 0.000 / 0.073 / 0.110 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.021 / 0.024 / 0.012 |
| 24 | 0.0129 / 0.0069 / 0.0089 / 0.0055 | - / 0.0019 / 0.0024 / 0.0004 | 0.000 / 0.066 / 0.104 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.019 / 0.032 / 0.006 |
| 25 | 0.0114 / 0.0076 / 0.0091 / 0.0404 | - / 0.0042 / 0.0021 / 0.0003 | 0.000 / 0.072 / 0.105 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.021 / 0.035 / 0.015 |
| 26 | 0.0087 / 0.0090 / 0.0118 / 0.0091 | - / 0.0019 / 0.0017 / 0.0003 | 0.000 / 0.076 / 0.130 / 0.995 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.019 / 0.027 / 0.008 |
| 27 | 0.0101 / 0.0080 / 0.0100 / 0.0128 | - / 0.0049 / 0.0018 / 0.0003 | 0.000 / 0.095 / 0.119 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.025 / 0.024 / 0.010 |
| 28 | 0.0074 / 0.0062 / 0.0084 / 0.0081 | - / 0.0019 / 0.0018 / 0.0004 | 0.000 / 0.092 / 0.096 / 0.993 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.030 / 0.020 / 0.012 |
| 29 | 0.0094 / 0.0098 / 0.0101 / 0.0112 | - / 0.0014 / 0.0017 / 0.0003 | 0.000 / 0.105 / 0.122 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.029 / 0.026 / 0.011 |
| 30 | 0.0079 / 0.0060 / 0.0129 / 0.0122 | 0.0342 / 0.0013 / 0.0267 / 0.0004 | 0.000 / 0.086 / 0.094 / 0.992 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.019 / 0.021 / 0.009 |
| 31 | 0.0098 / 0.0084 / 0.0085 / 0.0159 | - / 0.0015 / 0.0019 / 0.0005 | 0.000 / 0.083 / 0.102 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.020 / 0.018 / 0.010 |
| 32 | 0.0060 / 0.0085 / 0.0125 / 0.0097 | - / 0.0015 / 0.0015 / 0.0002 | 0.000 / 0.091 / 0.113 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.022 / 0.022 / 0.002 |
| 33 | 0.0082 / 0.0069 / 0.0071 / 0.0083 | - / 0.0017 / 0.0017 / 0.0003 | 0.000 / 0.100 / 0.126 / 0.993 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.029 / 0.030 / 0.010 |
| 34 | 0.0078 / 0.0089 / 0.0088 / 0.0126 | - / 0.0015 / 0.0021 / 0.0005 | 0.000 / 0.070 / 0.120 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.017 / 0.029 / 0.010 |
| 35 | 0.0067 / 0.0104 / 0.0080 / 0.0098 | - / 0.0017 / 0.0019 / 0.0002 | 0.000 / 0.083 / 0.111 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.026 / 0.034 / 0.007 |
| 36 | 0.0076 / 0.0062 / 0.0160 / 0.0193 | 0.0544 / 0.0014 / 0.0015 / 0.0002 | 0.001 / 0.085 / 0.140 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.026 / 0.030 / 0.007 |
| 37 | 0.0086 / 0.0068 / 0.0075 / 0.0073 | - / 0.0017 / 0.0014 / 0.0004 | 0.000 / 0.099 / 0.129 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.023 / 0.034 / 0.013 |
| 38 | 0.0126 / 0.0070 / 0.0070 / 0.0109 | - / 0.0017 / 0.0020 / 0.0007 | 0.000 / 0.088 / 0.083 / 0.989 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.029 / 0.014 / 0.022 |
| 39 | 0.0093 / 0.0068 / 0.0085 / 0.0169 | - / 0.0014 / 0.0013 / 0.0003 | 0.000 / 0.084 / 0.125 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.022 / 0.022 / 0.006 |
| 40 | 0.0079 / 0.0110 / 0.0075 / 0.0072 | 0.0626 / 0.0019 / 0.0014 / 0.0004 | 0.000 / 0.086 / 0.104 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.019 / 0.021 / 0.007 |

(4 players per cell, in player order.)

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 3 | 0 | 3 | 1 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 5 | 4 | worse than the start | 2.206e-03 | 1.6e-03 | 0 | 4.32e-01 |
| 7 | 4 | worse than the start | 2.211e-03 | 1.6e-03 | 0 | 2.81e-01 |
| 8 | 4 | worse than the start | 2.792e-03 | 1.7e-03 | 0 | 1.92e-01 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 10 | 64 | 6.15e-04 [-4.1e-04, 1.6e-03] |
| 1 | 10 | 128 | 6.30e-04 [-4.0e-04, 1.7e-03] |
| 2 | 12 | 64 | -7.49e-06 [-6.8e-04, 6.7e-04] |
| 2 | 12 | 128 | -7.74e-05 [-7.6e-04, 6.0e-04] |
| 3 | 10 | 64 | -1.57e-05 [-7.8e-04, 7.5e-04] |
| 3 | 10 | 128 | -3.21e-05 [-7.9e-04, 7.3e-04] |
| 4 | 10 | 64 | 1.44e-05 [-2.8e-05, 5.7e-05] |
| 4 | 10 | 128 | 1.46e-05 [-2.8e-05, 5.7e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


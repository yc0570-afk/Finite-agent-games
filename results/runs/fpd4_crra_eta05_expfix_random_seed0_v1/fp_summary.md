# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, exp actors, label weight 0.03, one-sided near-zero, random start)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; exponential output q = exp(min(f, log 50)) > 0 (never exactly zero), labels log(clip(q*, 0.0001, 50)), inactive at effort <= 0.001, start at initial action 0.8 (as the latent actors); one-sided near-zero label term: rows with effort target <= 0.001 only penalise f above log(native quantity at effort 0.001); label-term weight 0.03; random start: the last layer at PyTorch's default random initialization and no constant (q = exp(N) near 1; drawn from the seed), instead of the constant start above. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use fresh value-only critics.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 52, 44, 27, 20 | P1, P2, P3, P4 | P3: 1.93e+00 (3.7e-02) | 3.73e+00 (4.3e-02) | - | 99.45% | 3567.43% | 371 |
| 2 | 26, 52, 48, 23 | P1, P2, P3 | P3: 5.48e-01 (1.9e-02) | 1.38e+00 (2.4e-02) | P4 | 91.58% | 671.30% | 312 |
| 3 | 37, 45, 54, 12 | P1, P2, P3, P4 | P4: 2.19e-01 (6.4e-03) | 5.24e-01 (1.5e-02) | - | 66.29% | 246.02% | 328 |
| 4 | 31, 37, 18, 13 | P1, P2, P3, P4 | P4: 1.06e-01 (1.0e-02) | 2.32e-01 (1.4e-02) | - | 66.57% | 225.44% | 232 |
| 5 | 21, 51, 21, 22 | P1, P3, P4 | P4: 4.87e-02 (2.6e-03) | 1.10e-01 (7.6e-03) | - | 73.23% | 105.33% | 361 |
| 6 | 17, 16, 23, 13 | P1, P2, P4 | P4: 2.17e-02 (2.4e-03) | 5.97e-02 (7.7e-03) | - | 25.18% | 57.99% | 204 |
| 7 | 13, 34, 29, 15 | P4 | P4: 1.06e-02 (1.8e-03) | 2.02e-02 (6.2e-03) | - | 36.08% | 85.06% | 263 |
| 8 | 14, 16, 21, 37 | P4 | P4: 8.77e-03 (4.0e-04) | 1.84e-02 (4.0e-03) | - | 57.51% | 238.58% | 295 |
| 9 | 12, 10, 29, 12 | P4 | P4: 3.29e-03 (5.8e-04) | 3.15e-03 (3.3e-03) | - | 45.39% | 140.96% | 280 |
| 10 | 12, 10, 29, 11 | none | P3: 2.87e-03 (1.9e-03) | 2.76e-03 (2.9e-03) | - | 28.15% | 69.93% | 320 |
| 11 | 10, 20, 13, 12 | none | P3: 2.08e-03 (1.3e-03) | 2.51e-04 (2.1e-03) | - | 37.42% | 74.84% | 254 |
| 12 | 11, 10, 14, 11 | none | P1: 9.54e-04 (8.6e-04) | -8.73e-04 (2.4e-03) | - | 22.55% | 45.09% | 189 |
| 13 | 10, 10, 10, 16 | none | P4: 2.91e-04 (4.3e-05) | -3.19e-03 (2.1e-03) | - | 10.51% | 21.03% | 193 |
| 14 | 10, 14, 12, 10 | none | P2: 4.05e-04 (1.0e-03) | -1.24e-03 (1.9e-03) | - | 11.07% | 22.08% | 176 |
| 15 | 12, 12, 11, 13 | none | P3: 1.34e-03 (9.6e-04) | 2.44e-03 (1.4e-03) | - | 12.76% | 25.52% | 200 |
| 16 | 10, 12, 15, 14 | none | P3: 3.01e-04 (9.7e-04) | 4.45e-04 (1.6e-03) | - | 10.54% | 21.06% | 233 |
| 17 | 10, 11, 10, 10 | none | P4: -1.15e-06 (2.7e-05) | -7.42e-04 (1.5e-03) | - | 7.66% | 15.32% | 186 |
| 18 | 10, 14, 10, 10 | none | P2: 2.51e-05 (1.2e-03) | -8.28e-04 (2.0e-03) | - | 6.55% | 13.05% | 201 |
| 19 | 11, 14, 10, 15 | none | P2: 5.49e-04 (8.2e-04) | -1.78e-04 (1.5e-03) | - | 4.74% | 9.44% | 249 |
| 20 | 11, 11, 15, 10 | none | P3: 9.04e-04 (9.8e-04) | -4.70e-04 (1.8e-03) | - | 4.38% | 8.73% | 196 |
| 21 | 11, 12, 10, 11 | none | P2: 8.08e-04 (7.5e-04) | 6.93e-04 (1.4e-03) | - | 2.41% | 4.81% | 196 |
| 22 | 10, 10, 15, 10 | none | P1: 2.13e-04 (7.0e-04) | -1.34e-03 (1.7e-03) | - | 1.71% | 3.41% | 180 |
| 23 | 12, 13, 14, 10 | none | P3: 8.87e-04 (8.7e-04) | -3.30e-04 (1.4e-03) | - | 1.81% | 3.66% | 180 |
| 24 | 10, 11, 12, 10 | none | P2: 1.84e-03 (9.3e-04) | 6.67e-04 (1.3e-03) | - | 2.01% | 4.09% | 156 |
| 25 | 13, 10, 10, 10 | none | P3: 2.23e-03 (1.3e-03) | 3.94e-03 (1.8e-03) | - | 1.89% | 3.82% | 205 |
| 26 | 10, 10, 14, 11 | none | P3: 1.28e-03 (9.0e-04) | -9.08e-04 (1.7e-03) | - | 1.85% | 3.65% | 226 |
| 27 | 10, 10, 10, 11 | none | P2: 6.04e-04 (1.2e-03) | -6.90e-04 (2.0e-03) | - | 1.75% | 3.46% | 284 |
| 28 | 10, 10, 10, 10 | none | P3: 1.18e-03 (8.7e-04) | 2.29e-03 (1.3e-03) | - | 0.88% | 1.78% | 228 |
| 29 | 20, 10, 12, 14 | none | P4: 6.26e-06 (1.9e-06) | -1.35e-03 (1.5e-03) | - | 0.89% | 1.78% | 252 |
| 30 | 10, 13, 10, 10 | none | P2: 6.89e-04 (9.2e-04) | -7.06e-04 (1.8e-03) | - | 2.01% | 4.08% | 200 |
| 31 | 10, 13, 11, 15 | none | P4: -1.49e-05 (1.5e-05) | -1.41e-03 (1.5e-03) | - | 1.33% | 2.66% | 163 |
| 32 | 13, 10, 10, 21 | none | P1: 3.66e-04 (4.7e-04) | 4.32e-04 (1.3e-03) | - | 1.22% | 2.46% | 234 |
| 33 | 11, 12, 16, 10 | none | P2: 1.55e-03 (1.2e-03) | 2.43e-03 (1.6e-03) | - | 1.19% | 2.36% | 185 |
| 34 | 14, 17, 10, 12 | none | P2: 1.29e-03 (7.8e-04) | 5.04e-04 (1.2e-03) | - | 1.36% | 2.74% | 231 |
| 35 | 10, 10, 10, 13 | none | P3: 1.29e-03 (1.4e-03) | 2.17e-03 (1.6e-03) | - | 0.82% | 1.64% | 155 |
| 36 | 10, 13, 14, 16 | none | P2: 5.43e-04 (7.1e-04) | 5.65e-04 (1.4e-03) | - | 1.16% | 2.31% | 164 |
| 37 | 10, 10, 12, 13 | none | P3: 1.40e-03 (9.0e-04) | 1.08e-03 (1.5e-03) | - | 1.09% | 2.15% | 169 |
| 38 | 11, 14, 13, 10 | none | P3: 6.36e-04 (9.5e-04) | -2.92e-04 (1.5e-03) | - | 1.18% | 2.35% | 149 |
| 39 | 11, 13, 13, 10 | none | P3: 9.89e-04 (1.0e-03) | 6.01e-04 (1.5e-03) | - | 0.96% | 1.92% | 169 |
| 40 | 10, 12, 11, 10 | none | P2: 7.63e-04 (7.6e-04) | 4.15e-05 (1.3e-03) | - | 1.13% | 2.25% | 142 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 3.05, 1.85, 3.74, 0.371.

## Exp actors, one-sided near-zero rule: actor fit in the last inner round of each search

Per player (P1, P2, ...): effort-fit RMSE on rows with effort target > tolerance (positive) and on near-zero rows; share of near-zero rows; share of all rows whose positive target was labelled at the label floor; share of all rows that are near-zero but fitted above the one-sided threshold.

| Round | Positive-row RMSE | Near-zero-row RMSE | Near-zero share | Positive rows at label floor | Near-zero rows above threshold |
|---:|---|---|---|---|---|
| 1 | 0.0539 / 0.0333 / 1.2022 / 2.6748 | 0.0089 / 0.0061 / 0.0428 / 0.0227 | 0.459 / 0.884 / 0.664 / 0.975 | 6.1e-05 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.108 / 0.118 / 0.288 / 0.241 |
| 2 | 0.0459 / 0.0264 / 1.0144 / 1.4836 | 0.0116 / 0.0056 / 0.0681 / 0.0271 | 0.247 / 0.756 / 0.428 / 0.947 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.068 / 0.126 / 0.143 / 0.208 |
| 3 | 0.0420 / 0.0268 / 0.1297 / 5.0011 | 0.0289 / 0.0077 / 0.0553 / 0.0051 | 0.112 / 0.516 / 0.361 / 0.924 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.050 / 0.133 / 0.140 / 0.115 |
| 4 | 0.0317 / 0.0260 / 0.1986 / 2.7803 | 0.0317 / 0.0112 / 0.0751 / 0.0015 | 0.031 / 0.308 / 0.217 / 0.932 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.019 / 0.116 / 0.121 / 0.117 |
| 5 | 0.0303 / 0.0245 / 0.0432 / 1.1556 | 0.0586 / 0.0121 / 0.0267 / 0.0068 | 0.011 / 0.152 / 0.141 / 0.957 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.011 / 0.094 / 0.087 / 0.096 |
| 6 | 0.0293 / 0.0224 / 0.0326 / 0.3576 | 0.2018 / 0.0189 / 0.0354 / 0.0092 | 0.005 / 0.077 / 0.109 / 0.972 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.005 / 0.057 / 0.063 / 0.098 |
| 7 | 0.0230 / 0.0174 / 0.0232 / 0.4563 | 0.2068 / 0.0218 / 0.0113 / 0.0084 | 0.001 / 0.063 / 0.116 / 0.971 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.038 / 0.054 / 0.074 |
| 8 | 0.0200 / 0.0160 / 0.0243 / 0.1675 | 0.1837 / 0.0099 / 0.0372 / 0.0071 | 0.001 / 0.073 / 0.110 / 0.968 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.038 / 0.051 / 0.080 |
| 9 | 0.0187 / 0.0149 / 0.0206 / 0.1722 | - / 0.0155 / 0.0108 / 0.0074 | 0.000 / 0.084 / 0.124 / 0.975 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.041 / 0.045 / 0.060 |
| 10 | 0.0148 / 0.0133 / 0.0177 / 0.5551 | 0.0577 / 0.0080 / 0.0077 / 0.0070 | 0.000 / 0.084 / 0.131 / 0.976 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.042 / 0.048 / 0.054 |
| 11 | 0.0175 / 0.0135 / 0.0151 / 0.2517 | 0.0623 / 0.0089 / 0.0220 / 0.0048 | 0.002 / 0.086 / 0.119 / 0.975 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.002 / 0.046 / 0.037 / 0.066 |
| 12 | 0.0139 / 0.0131 / 0.0139 / 0.0346 | 0.0756 / 0.0072 / 0.0028 / 0.0025 | 0.000 / 0.071 / 0.115 / 0.992 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.042 / 0.035 / 0.023 |
| 13 | 0.0170 / 0.0118 / 0.0134 / 0.0787 | - / 0.0030 / 0.0020 / 0.0028 | 0.000 / 0.079 / 0.132 / 0.989 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.032 / 0.039 / 0.038 |
| 14 | 0.0115 / 0.0135 / 0.0167 / 0.0321 | - / 0.0061 / 0.0043 / 0.0037 | 0.000 / 0.082 / 0.119 / 0.986 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.036 / 0.043 / 0.042 |
| 15 | 0.0109 / 0.0141 / 0.0140 / 0.0327 | - / 0.0040 / 0.0024 / 0.0027 | 0.000 / 0.093 / 0.123 / 0.990 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.049 / 0.039 / 0.032 |
| 16 | 0.0109 / 0.0148 / 0.0131 / 0.0471 | 0.0880 / 0.0027 / 0.0019 / 0.0018 | 0.000 / 0.082 / 0.156 / 0.991 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.032 / 0.044 / 0.025 |
| 17 | 0.0105 / 0.0122 / 0.0139 / 0.0237 | - / 0.0029 / 0.0020 / 0.0010 | 0.000 / 0.077 / 0.131 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.038 / 0.040 / 0.025 |
| 18 | 0.0134 / 0.0149 / 0.0127 / 0.0229 | 0.0528 / 0.0027 / 0.0020 / 0.0013 | 0.001 / 0.067 / 0.112 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.031 / 0.036 / 0.023 |
| 19 | 0.0142 / 0.0109 / 0.0161 / 0.0393 | - / 0.0034 / 0.0039 / 0.0028 | 0.000 / 0.076 / 0.131 / 0.991 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.030 / 0.036 / 0.028 |
| 20 | 0.0118 / 0.0105 / 0.0113 / 0.0100 | 0.1111 / 0.0025 / 0.0022 / 0.0004 | 0.000 / 0.083 / 0.126 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.035 / 0.034 / 0.018 |
| 21 | 0.0091 / 0.0106 / 0.0132 / 0.0390 | - / 0.0022 / 0.0019 / 0.0006 | 0.000 / 0.088 / 0.154 / 0.993 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.038 / 0.045 / 0.047 |
| 22 | 0.0109 / 0.0141 / 0.0128 / 0.0220 | - / 0.0022 / 0.0022 / 0.0005 | 0.000 / 0.082 / 0.124 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.033 / 0.043 / 0.031 |
| 23 | 0.0106 / 0.0086 / 0.0116 / 0.0152 | - / 0.0023 / 0.0018 / 0.0003 | 0.000 / 0.083 / 0.124 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.026 / 0.033 / 0.012 |
| 24 | 0.0126 / 0.0140 / 0.0115 / 0.0145 | 0.0418 / 0.0021 / 0.0020 / 0.0004 | 0.000 / 0.062 / 0.124 / 0.995 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.027 / 0.032 / 0.014 |
| 25 | 0.0179 / 0.0100 / 0.0147 / 0.0197 | - / 0.0026 / 0.0027 / 0.0005 | 0.000 / 0.065 / 0.131 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.024 / 0.035 / 0.013 |
| 26 | 0.0139 / 0.0097 / 0.0111 / 0.0042 | - / 0.0018 / 0.0018 / 0.0002 | 0.000 / 0.110 / 0.127 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.038 / 0.032 / 0.004 |
| 27 | 0.0147 / 0.0131 / 0.0106 / 0.0128 | 0.0497 / 0.0020 / 0.0018 / 0.0001 | 0.001 / 0.086 / 0.098 / 0.999 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.025 / 0.021 / 0.003 |
| 28 | 0.0110 / 0.0095 / 0.0097 / 0.0081 | 0.0982 / 0.0023 / 0.0017 / 0.0003 | 0.000 / 0.090 / 0.136 / 0.995 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.032 / 0.030 / 0.008 |
| 29 | 0.0089 / 0.0107 / 0.0114 / 0.0186 | - / 0.0026 / 0.0019 / 0.0003 | 0.000 / 0.078 / 0.144 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.036 / 0.037 / 0.010 |
| 30 | 0.0078 / 0.0098 / 0.0102 / 0.0083 | - / 0.0021 / 0.0017 / 0.0002 | 0.000 / 0.087 / 0.122 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.026 / 0.031 / 0.004 |
| 31 | 0.0092 / 0.0093 / 0.0118 / 0.0090 | - / 0.0017 / 0.0017 / 0.0003 | 0.000 / 0.084 / 0.091 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.026 / 0.022 / 0.005 |
| 32 | 0.0086 / 0.0087 / 0.0088 / 0.0174 | - / 0.0026 / 0.0021 / 0.0003 | 0.000 / 0.081 / 0.118 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.023 / 0.027 / 0.005 |
| 33 | 0.0089 / 0.0076 / 0.0103 / 0.0098 | - / 0.0020 / 0.0018 / 0.0002 | 0.000 / 0.084 / 0.114 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.027 / 0.031 / 0.003 |
| 34 | 0.0100 / 0.0093 / 0.0102 / 0.0105 | 0.0605 / 0.0019 / 0.0023 / 0.0001 | 0.000 / 0.083 / 0.104 / 1.000 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.029 / 0.029 / 0.001 |
| 35 | 0.0096 / 0.0092 / 0.0102 / 0.0083 | - / 0.0020 / 0.0017 / 0.0002 | 0.000 / 0.083 / 0.112 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.024 / 0.027 / 0.002 |
| 36 | 0.0143 / 0.0109 / 0.0087 / 0.0093 | - / 0.0024 / 0.0019 / 0.0002 | 0.000 / 0.085 / 0.097 / 0.999 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.033 / 0.026 / 0.005 |
| 37 | 0.0137 / 0.0093 / 0.0105 / 0.0115 | 0.0144 / 0.0019 / 0.0056 / 0.0002 | 0.000 / 0.086 / 0.121 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.031 / 0.029 / 0.002 |
| 38 | 0.0102 / 0.0079 / 0.0089 / 0.0377 | - / 0.0017 / 0.0022 / 0.0004 | 0.000 / 0.096 / 0.113 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.035 / 0.029 / 0.006 |
| 39 | 0.0208 / 0.0081 / 0.0098 / 0.0139 | - / 0.0022 / 0.0015 / 0.0003 | 0.000 / 0.088 / 0.124 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.030 / 0.029 / 0.004 |
| 40 | 0.0080 / 0.0081 / 0.0123 / 0.0826 | - / 0.0018 / 0.0017 / 0.0002 | 0.000 / 0.100 / 0.133 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.033 / 0.037 / 0.006 |

(4 players per cell, in player order.)

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 1 | 0 | 1 | 0 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 2 | 4 | worse than the start | 3.985e-03 | 1.6e-03 | 0 | 3.91e-01 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 10 | 64 | 3.18e-04 [-5.7e-04, 1.2e-03] |
| 1 | 10 | 128 | 3.56e-04 [-5.5e-04, 1.3e-03] |
| 2 | 10 | 64 | 2.65e-04 [-3.5e-04, 8.8e-04] |
| 2 | 10 | 128 | 1.44e-04 [-4.6e-04, 7.5e-04] |
| 3 | 14 | 64 | -1.80e-04 [-1.1e-03, 7.6e-04] |
| 3 | 14 | 128 | -2.01e-04 [-1.1e-03, 7.4e-04] |
| 4 | 10 | 64 | 4.74e-05 [-1.8e-05, 1.1e-04] |
| 4 | 10 | 128 | 4.79e-05 [-1.7e-05, 1.1e-04] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


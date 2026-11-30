# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, log coordinates)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in log-wealth coordinates (derivatives in z = log x, the log-coordinate score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (2048 fresh games, 500 steps) and frozen during the search. Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 29, 31, 34, 23 | P1, P2, P3, P4 | P4: 3.89e+00 (7.3e-02) | 4.39e+00 (7.4e-02) | - | 90.17% | 799.34% | 560 |
| 2 | 26, 39, 21, 26 | P1, P2, P3, P4 | P4: 1.35e+00 (3.0e-02) | 1.48e+00 (3.2e-02) | - | 83.49% | 415.31% | 207 |
| 3 | 20, 35, 22, 34 | P4 | P4: 5.39e-01 (1.6e-02) | 5.63e-01 (1.8e-02) | - | 94.06% | 604.83% | 195 |
| 4 | 13, 15, 16, 14 | P4 | P4: 2.47e-01 (9.9e-03) | 2.69e-01 (1.2e-02) | - | 96.42% | 315.82% | 105 |
| 5 | 14, 11, 14, 10 | P4 | P4: 1.19e-01 (5.9e-03) | 1.28e-01 (7.6e-03) | - | 81.23% | 162.45% | 102 |
| 6 | 10, 13, 10, 11 | P4 | P4: 6.06e-02 (3.7e-03) | 6.80e-02 (5.8e-03) | - | 41.26% | 82.52% | 111 |
| 7 | 18, 12, 11, 12 | P4 | P4: 2.79e-02 (2.7e-03) | 2.71e-02 (4.2e-03) | - | 20.66% | 41.31% | 138 |
| 8 | 11, 11, 11, 10 | P4 | P4: 1.91e-02 (9.5e-04) | 1.84e-02 (2.3e-03) | - | 10.33% | 20.66% | 107 |
| 9 | 10, 10, 10, 10 | P4 | P4: 6.46e-03 (1.2e-03) | 6.59e-03 (2.0e-03) | - | 5.16% | 10.33% | 111 |
| 10 | 10, 12, 14, 10 | P4 | P4: 4.27e-03 (1.2e-03) | 2.26e-03 (2.3e-03) | - | 2.58% | 5.16% | 135 |
| 11 | 26, 16, 13, 10 | none | P4: 1.11e-03 (8.8e-04) | 1.15e-03 (1.7e-03) | - | 2.05% | 4.03% | 219 |
| 12 | 12, 11, 14, 14 | none | P4: 1.06e-03 (1.7e-04) | 1.22e-04 (1.4e-03) | - | 0.83% | 1.66% | 143 |
| 13 | 10, 13, 10, 12 | none | P4: 6.44e-04 (2.3e-05) | 1.35e-05 (1.4e-03) | - | 1.94% | 3.81% | 162 |
| 14 | 10, 15, 10, 13 | none | P2: 7.43e-04 (5.2e-04) | 1.85e-04 (9.4e-04) | - | 1.70% | 3.43% | 167 |
| 15 | 12, 15, 11, 11 | none | P2: 9.69e-04 (1.4e-03) | 3.25e-04 (1.8e-03) | - | 3.87% | 7.46% | 156 |
| 16 | 12, 13, 11, 10 | none | P3: 8.14e-04 (1.1e-03) | 1.54e-03 (1.5e-03) | - | 1.46% | 2.95% | 150 |
| 17 | 10, 10, 15, 10 | none | P4: 3.07e-05 (2.0e-05) | -2.71e-03 (1.6e-03) | - | 0.90% | 1.80% | 156 |
| 18 | 14, 10, 11, 10 | none | P2: 1.74e-04 (5.6e-04) | -7.27e-04 (7.7e-04) | - | 0.97% | 1.96% | 148 |
| 19 | 18, 12, 11, 12 | none | P2: 1.11e-03 (1.1e-03) | -7.98e-04 (1.9e-03) | - | 4.36% | 8.76% | 175 |
| 20 | 11, 14, 12, 10 | none | P3: 4.07e-03 (2.1e-03) | 6.03e-03 (2.5e-03) | - | 7.62% | 16.09% | 152 |
| 21 | 10, 12, 12, 12 | none | P2: 1.18e-03 (1.3e-03) | 1.56e-03 (2.2e-03) | - | 3.84% | 7.44% | 146 |
| 22 | 12, 11, 10, 10 | none | P3: 1.97e-03 (1.6e-03) | 3.05e-03 (2.0e-03) | - | 1.85% | 3.65% | 133 |
| 23 | 10, 10, 10, 12 | none | P3: 4.39e-05 (4.4e-04) | -1.67e-03 (1.3e-03) | - | 1.26% | 2.52% | 133 |
| 24 | 10, 18, 11, 12 | none | P2: 1.22e-03 (6.0e-04) | 1.71e-03 (1.3e-03) | - | 1.23% | 2.46% | 182 |
| 25 | 10, 12, 12, 10 | none | P3: 8.14e-04 (6.2e-04) | 1.16e-03 (1.1e-03) | - | 0.82% | 1.64% | 144 |
| 26 | 10, 11, 12, 10 | none | P3: 1.02e-03 (1.0e-03) | 1.07e-03 (1.3e-03) | - | 2.56% | 5.22% | 134 |
| 27 | 13, 10, 10, 10 | none | P1: 1.35e-03 (6.5e-04) | 1.93e-03 (1.3e-03) | - | 1.33% | 2.65% | 136 |
| 28 | 12, 14, 13, 15 | none | P2: 2.01e-04 (7.1e-04) | -1.53e-03 (1.0e-03) | - | 2.41% | 4.82% | 160 |
| 29 | 10, 13, 10, 10 | none | P1: 2.51e-04 (5.0e-04) | -4.12e-04 (1.3e-03) | - | 1.09% | 2.17% | 141 |
| 30 | 15, 11, 11, 11 | none | P2: 1.21e-03 (8.0e-04) | 2.30e-03 (1.5e-03) | - | 2.23% | 4.47% | 157 |
| 31 | 10, 10, 10, 12 | none | P4: 6.06e-04 (9.6e-05) | 1.14e-03 (1.1e-03) | - | 0.75% | 1.51% | 133 |
| 32 | 12, 10, 13, 10 | none | P3: 8.64e-04 (1.3e-03) | 1.61e-03 (1.4e-03) | - | 1.17% | 2.35% | 158 |
| 33 | 15, 11, 13, 16 | none | P4: 1.35e-04 (2.7e-05) | -4.57e-03 (2.3e-03) | - | 4.04% | 8.02% | 184 |
| 34 | 10, 10, 13, 16 | none | P3: 2.87e-03 (1.5e-03) | 3.64e-03 (1.8e-03) | - | 2.47% | 4.93% | 171 |
| 35 | 10, 10, 10, 10 | none | P1: 2.09e-04 (4.1e-04) | -7.72e-04 (1.6e-03) | - | 1.12% | 2.25% | 136 |
| 36 | 12, 10, 11, 12 | none | P1: 2.38e-04 (6.3e-04) | -2.10e-03 (1.6e-03) | - | 3.36% | 6.52% | 152 |
| 37 | 10, 13, 10, 10 | none | P3: 1.42e-03 (9.5e-04) | 1.83e-03 (1.3e-03) | - | 1.91% | 3.82% | 145 |
| 38 | 14, 10, 14, 10 | P3 | P3: 1.85e-03 (6.0e-04) | 1.99e-03 (8.8e-04) | - | 1.55% | 3.10% | 170 |
| 39 | 11, 10, 16, 13 | none | P4: -5.85e-06 (2.1e-05) | -2.54e-04 (1.4e-03) | - | 0.90% | 1.81% | 158 |
| 40 | 12, 14, 10, 11 | none | P4: 3.08e-05 (4.2e-05) | -1.42e-03 (1.1e-03) | - | 0.72% | 1.43% | 159 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1766 -> -3.592, 46 s.

| Round | Score refit loss, first -> last (mean over players) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | 0.05332 | 0.08344 |
| 2 | -2.655 -> -4.403 | 7 | 0.05424 | 0.003944 |
| 3 | -2.854 -> -4.697 | 6 | 0.07461 | -0.004781 |
| 4 | -2.795 -> -5.369 | 6 | 0.07286 | -0.001377 |
| 5 | -2.482 -> -5.483 | 6 | 0.08773 | -0.002727 |
| 6 | -2.643 -> -5.982 | 6 | 0.09268 | -0.001311 |
| 7 | -2.39 -> -6.51 | 6 | 0.09859 | -0.00133 |
| 8 | -2.491 -> -6.802 | 7 | 0.1056 | -0.003942 |
| 9 | -2.672 -> -7.32 | 7 | 0.08867 | -0.001541 |
| 10 | -2.313 -> -7.475 | 7 | 0.1068 | -0.004407 |
| 11 | -1.527 -> -6.878 | 7 | 0.1023 | 0.001915 |
| 12 | -2.278 -> -8.134 | 7 | 0.09713 | -0.004872 |
| 13 | -1.809 -> -9.62 | 8 | 0.08769 | -0.004829 |
| 14 | -1.42 -> -10.13 | 8 | 0.09409 | -0.004108 |
| 15 | -1.385 -> -8.742 | 8 | 0.09066 | -0.002641 |
| 16 | -2.042 -> -9.748 | 8 | 0.09668 | -0.00263 |
| 17 | -0.5424 -> -10.76 | 7 | 0.08235 | 0.0001763 |
| 18 | -1.001 -> -11.69 | 8 | 0.09721 | -0.005022 |
| 19 | 1.06 -> -12.52 | 7 | 0.09735 | -0.003191 |
| 20 | -0.7534 -> -12.54 | 8 | 0.1011 | -0.002353 |
| 21 | 0.7565 -> -12.24 | 7 | 0.09598 | -0.007089 |
| 22 | 0.3842 -> -14.08 | 7 | 0.1005 | -0.0008503 |
| 23 | 0.3683 -> -14.05 | 8 | 0.09246 | -0.005569 |
| 24 | -0.658 -> -13.71 | 7 | 0.09173 | -0.0024 |
| 25 | 0.3155 -> -16.43 | 7 | 0.09128 | -0.01169 |
| 26 | 0.464 -> -15.56 | 8 | 0.08682 | -0.007385 |
| 27 | 2.212 -> -16.88 | 8 | 0.08645 | -0.003679 |
| 28 | 1.732 -> -18.75 | 7 | 0.09664 | -0.004956 |
| 29 | 2.698 -> -19.1 | 7 | 0.09668 | -0.003941 |
| 30 | 1.89 -> -19.39 | 7 | 0.09083 | -0.0111 |
| 31 | 0.8323 -> -17.83 | 7 | 0.08991 | -0.005526 |
| 32 | 2.266 -> -21.97 | 7 | 0.1088 | -0.000764 |
| 33 | 2.481 -> -23.54 | 7 | 0.0987 | -0.001085 |
| 34 | 3.215 -> -22.76 | 8 | 0.1005 | -0.01022 |
| 35 | 3.738 -> -27.43 | 8 | 0.1028 | -0.007745 |
| 36 | 4.679 -> -26.01 | 8 | 0.1089 | -0.002406 |
| 37 | 3.092 -> -23.15 | 8 | 0.1103 | -0.009661 |
| 38 | 1.172 -> -26.26 | 8 | 0.1028 | -0.009552 |
| 39 | 1.318 -> -28.54 | 8 | 0.09898 | -0.01013 |
| 40 | 1.539 -> -29.97 | 8 | 0.09357 | -0.002323 |

Score-matching loss: mean of |s|^2 / 2 + div s (lower is better; it has no fixed zero). S is the unweighted Sobolev term; the critic loss is MSE + beta S.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 0 | 0 | 0 | 0 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 19 | 64 | 4.33e-04 [-4.3e-04, 1.3e-03] |
| 1 | 19 | 128 | 4.09e-04 [-4.6e-04, 1.3e-03] |
| 2 | 11 | 64 | 6.66e-06 [-5.7e-04, 5.8e-04] |
| 2 | 11 | 128 | 4.76e-05 [-5.2e-04, 6.1e-04] |
| 3 | 10 | 64 | 4.11e-04 [-4.4e-04, 1.3e-03] |
| 3 | 10 | 128 | 3.87e-04 [-4.7e-04, 1.2e-03] |
| 4 | 10 | 64 | -1.08e-05 [-4.7e-05, 2.5e-05] |
| 4 | 10 | 128 | -1.07e-05 [-4.7e-05, 2.6e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


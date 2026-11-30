# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (2048 fresh games, 500 steps) and frozen during the search. Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 21, 37, 54, 21 | P1, P2, P3, P4 | P4: 3.88e+00 (7.3e-02) | 4.38e+00 (7.4e-02) | - | 80.18% | 517.80% | 698 |
| 2 | 34, 21, 24, 21 | P1, P2, P3, P4 | P4: 1.35e+00 (3.0e-02) | 1.48e+00 (3.2e-02) | - | 52.72% | 134.63% | 188 |
| 3 | 22, 28, 29, 39 | P4 | P4: 5.42e-01 (1.6e-02) | 5.69e-01 (1.8e-02) | - | 33.54% | 66.36% | 222 |
| 4 | 38, 26, 18, 13 | P1, P4 | P4: 2.48e-01 (9.9e-03) | 2.77e-01 (1.2e-02) | - | 30.50% | 78.48% | 222 |
| 5 | 20, 11, 16, 10 | P4 | P4: 1.20e-01 (5.9e-03) | 1.31e-01 (7.7e-03) | - | 17.19% | 38.48% | 137 |
| 6 | 15, 14, 10, 14 | P4 | P4: 6.03e-02 (3.7e-03) | 6.58e-02 (5.6e-03) | - | 8.84% | 17.40% | 110 |
| 7 | 10, 10, 10, 16 | P4 | P4: 2.86e-02 (2.7e-03) | 3.19e-02 (4.2e-03) | - | 48.63% | 148.69% | 122 |
| 8 | 19, 11, 24, 31 | P4 | P4: 2.07e-02 (9.8e-04) | 2.51e-02 (2.4e-03) | - | 89.71% | 400.85% | 222 |
| 9 | 18, 16, 10, 11 | P4 | P4: 7.49e-03 (1.2e-03) | 9.81e-03 (2.7e-03) | - | 88.24% | 209.78% | 146 |
| 10 | 11, 10, 24, 12 | P4 | P4: 4.78e-03 (1.2e-03) | 4.62e-03 (2.2e-03) | - | 51.92% | 103.85% | 194 |
| 11 | 17, 19, 11, 10 | none | P4: 1.31e-03 (8.8e-04) | 8.39e-04 (2.5e-03) | - | 27.54% | 55.07% | 169 |
| 12 | 14, 13, 22, 10 | none | P3: 2.46e-03 (1.3e-03) | 1.49e-03 (1.8e-03) | - | 17.04% | 34.07% | 188 |
| 13 | 10, 18, 10, 10 | none | P4: 6.41e-04 (1.2e-04) | 1.17e-03 (1.7e-03) | - | 9.18% | 18.35% | 173 |
| 14 | 12, 15, 12, 16 | none | P2: 1.41e-03 (9.7e-04) | 1.75e-03 (2.0e-03) | - | 7.71% | 15.29% | 163 |
| 15 | 10, 18, 10, 10 | none | P1: 5.72e-04 (6.4e-04) | -7.42e-04 (1.6e-03) | - | 3.00% | 5.96% | 170 |
| 16 | 10, 13, 15, 10 | none | P2: 9.69e-04 (1.4e-03) | -5.88e-04 (2.2e-03) | - | 3.64% | 7.27% | 146 |
| 17 | 13, 11, 10, 10 | none | P1: 4.18e-04 (9.4e-04) | -2.12e-03 (1.9e-03) | - | 5.72% | 11.43% | 130 |
| 18 | 14, 10, 12, 10 | none | P1: 1.71e-04 (7.0e-04) | -1.27e-03 (1.3e-03) | - | 1.50% | 3.01% | 137 |
| 19 | 10, 14, 21, 10 | none | P4: 9.51e-06 (2.8e-06) | -2.40e-03 (1.7e-03) | - | 2.76% | 5.49% | 192 |
| 20 | 14, 10, 11, 10 | none | P3: 1.17e-03 (8.2e-04) | -4.42e-04 (1.4e-03) | - | 1.36% | 2.76% | 137 |
| 21 | 11, 10, 10, 11 | none | P2: -2.14e-04 (9.3e-04) | -2.58e-03 (1.7e-03) | - | 1.69% | 3.42% | 119 |
| 22 | 10, 11, 11, 11 | none | P2: 9.30e-04 (9.2e-04) | -2.18e-03 (2.6e-03) | - | 3.56% | 7.12% | 121 |
| 23 | 24, 12, 10, 10 | none | P4: -1.14e-04 (5.2e-05) | -1.32e-03 (1.6e-03) | - | 2.13% | 4.25% | 214 |
| 24 | 13, 12, 13, 10 | none | P2: 2.38e-04 (7.1e-04) | -9.46e-04 (1.9e-03) | - | 4.01% | 8.30% | 131 |
| 25 | 18, 12, 11, 12 | none | P2: 1.34e-03 (7.5e-04) | 7.31e-04 (1.5e-03) | - | 4.39% | 8.79% | 169 |
| 26 | 11, 11, 16, 11 | none | P2: 7.24e-05 (7.7e-04) | 2.80e-05 (1.6e-03) | - | 2.60% | 5.10% | 158 |
| 27 | 15, 15, 15, 11 | none | P2: 1.42e-03 (8.3e-04) | 3.14e-03 (1.5e-03) | - | 2.71% | 5.49% | 144 |
| 28 | 10, 18, 13, 10 | none | P2: 2.92e-03 (1.5e-03) | 1.22e-04 (1.9e-03) | - | 2.70% | 5.40% | 168 |
| 29 | 11, 13, 15, 10 | none | P3: 8.80e-04 (1.7e-03) | -4.37e-04 (2.2e-03) | - | 4.00% | 8.27% | 145 |
| 30 | 15, 11, 10, 17 | none | P2: 9.13e-04 (9.8e-04) | -4.37e-05 (2.0e-03) | - | 3.56% | 6.90% | 157 |
| 31 | 31, 10, 11, 10 | none | P2: 8.82e-04 (7.2e-04) | 1.82e-03 (1.5e-03) | - | 1.73% | 3.47% | 266 |
| 32 | 12, 11, 10, 10 | none | P4: 3.36e-06 (8.4e-07) | -1.59e-03 (1.6e-03) | - | 1.73% | 3.50% | 121 |
| 33 | 20, 10, 10, 10 | none | P3: 1.57e-03 (1.5e-03) | 2.87e-03 (2.2e-03) | - | 2.49% | 4.87% | 179 |
| 34 | 11, 12, 10, 11 | none | P3: 8.06e-04 (1.2e-03) | 8.48e-04 (1.8e-03) | - | 2.42% | 4.93% | 125 |
| 35 | 15, 17, 11, 10 | none | P1: 2.47e-03 (8.9e-04) | 1.97e-03 (2.3e-03) | - | 1.73% | 3.45% | 161 |
| 36 | 11, 13, 10, 10 | none | P1: 1.16e-03 (1.0e-03) | -1.16e-04 (2.1e-03) | - | 2.39% | 4.87% | 127 |
| 37 | 10, 10, 20, 10 | none | P2: 4.97e-04 (6.2e-04) | -2.11e-03 (1.4e-03) | - | 2.41% | 4.82% | 180 |
| 38 | 14, 10, 11, 10 | none | P1: 1.04e-03 (9.2e-04) | 4.51e-04 (1.7e-03) | - | 1.63% | 3.25% | 138 |
| 39 | 11, 16, 13, 14 | none | P3: 2.29e-04 (1.2e-03) | -4.43e-04 (2.0e-03) | - | 2.11% | 4.25% | 154 |
| 40 | 12, 11, 10, 15 | none | P3: 2.93e-03 (1.8e-03) | 4.56e-03 (2.2e-03) | - | 1.40% | 2.78% | 147 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1766 -> -3.592, 45 s.

| Round | Score refit loss, first -> last (mean over players) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | 0.2505 | 11.64 |
| 2 | -2.713 -> -4.49 | 5 | 0.1019 | 2.719 |
| 3 | -2.891 -> -4.757 | 5 | 0.07558 | 0.5966 |
| 4 | -2.959 -> -5.241 | 6 | 0.1084 | 1.273 |
| 5 | -2.596 -> -5.702 | 6 | 0.1057 | 0.2149 |
| 6 | -2.746 -> -6.139 | 6 | 0.09046 | -2.642 |
| 7 | -2.465 -> -6.093 | 6 | 0.1098 | -0.6122 |
| 8 | -2.212 -> -6.437 | 6 | 0.09621 | -0.03062 |
| 9 | -2.352 -> -6.985 | 6 | 0.09697 | -0.1548 |
| 10 | -2.087 -> -7.032 | 6 | 0.09656 | -0.1724 |
| 11 | -2.162 -> -7.177 | 6 | 0.1032 | 0.009886 |
| 12 | -2.363 -> -7.937 | 6 | 0.09572 | -0.06597 |
| 13 | -1.879 -> -8.331 | 7 | 0.09774 | -0.1482 |
| 14 | -1.585 -> -8.471 | 7 | 0.0991 | 0.009556 |
| 15 | -1.8 -> -8.784 | 7 | 0.09152 | -0.1617 |
| 16 | -1.461 -> -10.22 | 7 | 0.08848 | -0.2093 |
| 17 | -1.097 -> -9.322 | 7 | 0.1037 | 0.0497 |
| 18 | -0.4178 -> -9.552 | 7 | 0.0984 | -0.0773 |
| 19 | -0.9979 -> -10.89 | 7 | 0.09828 | 0.2887 |
| 20 | -1.67 -> -12.73 | 7 | 0.09118 | -0.08096 |
| 21 | -0.2287 -> -12.82 | 8 | 0.09831 | -0.2396 |
| 22 | 0.1679 -> -12.35 | 7 | 0.1033 | -0.4957 |
| 23 | 0.6999 -> -13.64 | 7 | 0.09684 | -0.164 |
| 24 | 0.4273 -> -13.81 | 7 | 0.1044 | -0.1409 |
| 25 | 0.7785 -> -12.87 | 7 | 0.09331 | -0.2758 |
| 26 | 1.036 -> -15.1 | 7 | 0.08725 | -0.06393 |
| 27 | 0.8016 -> -14.57 | 7 | 0.1041 | -0.2635 |
| 28 | 1.984 -> -15.36 | 7 | 0.1024 | -0.2629 |
| 29 | 0.2778 -> -16.92 | 7 | 0.09473 | -0.1434 |
| 30 | 0.2018 -> -18.19 | 7 | 0.09876 | -0.2256 |
| 31 | 3.662 -> -18.69 | 7 | 0.08979 | -0.1172 |
| 32 | 2.547 -> -18.73 | 6 | 0.09275 | 0.1902 |
| 33 | 2.386 -> -19.64 | 7 | 0.1037 | -0.1268 |
| 34 | 1.921 -> -17.21 | 7 | 0.08773 | 0.1016 |
| 35 | 1.852 -> -21.92 | 6 | 0.1033 | -0.05864 |
| 36 | 2.84 -> -21.97 | 6 | 0.09469 | -0.3528 |
| 37 | 3.483 -> -24.47 | 8 | 0.08946 | -0.1927 |
| 38 | 3.523 -> -24.21 | 8 | 0.08452 | -0.1017 |
| 39 | 6.321 -> -19.02 | 7 | 0.09889 | -0.1878 |
| 40 | 1.619 -> -25.82 | 7 | 0.1016 | -0.2746 |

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
| 1 | 17 | 64 | 8.90e-05 [-1.5e-03, 1.7e-03] |
| 1 | 17 | 128 | 3.59e-05 [-1.6e-03, 1.7e-03] |
| 2 | 21 | 64 | -4.09e-04 [-1.3e-03, 4.5e-04] |
| 2 | 21 | 128 | -2.44e-04 [-1.1e-03, 6.3e-04] |
| 3 | 12 | 64 | 4.46e-04 [-4.9e-04, 1.4e-03] |
| 3 | 12 | 128 | 4.04e-04 [-5.2e-04, 1.3e-03] |
| 4 | 12 | 64 | -9.34e-06 [-1.7e-05, -1.9e-06] |
| 4 | 12 | 128 | -9.12e-06 [-1.7e-05, -1.7e-06] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


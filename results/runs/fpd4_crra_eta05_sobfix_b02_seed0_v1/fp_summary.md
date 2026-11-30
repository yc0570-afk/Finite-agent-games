# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, Sobolev critic beta = 0.2, log coordinates, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.2: MSE + beta x the residual Sobolev term in log-wealth coordinates (derivatives in z = log x, the log-coordinate score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 23, 37, 30, 71 | P1, P2, P3, P4 | P4: 3.89e+00 (7.3e-02) | 4.39e+00 (7.4e-02) | - | 99.96% | 2119.23% | 751 |
| 2 | 30, 27, 19, 11 | P1, P2, P3, P4 | P4: 1.35e+00 (3.0e-02) | 1.48e+00 (3.2e-02) | - | 98.05% | 1049.73% | 179 |
| 3 | 21, 38, 19, 17 | P4 | P4: 5.43e-01 (1.6e-02) | 5.64e-01 (1.8e-02) | - | 91.80% | 513.51% | 238 |
| 4 | 14, 12, 14, 10 | P4 | P4: 2.46e-01 (9.9e-03) | 2.69e-01 (1.2e-02) | - | 93.45% | 270.85% | 108 |
| 5 | 14, 15, 10, 10 | P4 | P4: 1.20e-01 (5.9e-03) | 1.29e-01 (7.5e-03) | - | 68.70% | 137.40% | 118 |
| 6 | 10, 10, 10, 10 | P4 | P4: 6.04e-02 (3.7e-03) | 7.01e-02 (5.8e-03) | - | 35.41% | 70.83% | 98 |
| 7 | 12, 17, 10, 11 | P4 | P4: 2.82e-02 (2.7e-03) | 2.79e-02 (4.4e-03) | - | 19.09% | 38.19% | 147 |
| 8 | 12, 13, 10, 10 | P4 | P4: 1.91e-02 (9.6e-04) | 2.23e-02 (2.3e-03) | - | 10.23% | 20.46% | 138 |
| 9 | 10, 12, 10, 10 | P4 | P4: 6.47e-03 (1.2e-03) | 5.66e-03 (2.2e-03) | - | 7.05% | 14.09% | 139 |
| 10 | 11, 15, 15, 14 | P4 | P4: 4.27e-03 (1.2e-03) | 2.37e-03 (2.1e-03) | - | 3.97% | 7.94% | 153 |
| 11 | 23, 13, 12, 10 | none | P3: 1.32e-03 (1.0e-03) | 1.82e-03 (1.6e-03) | - | 3.67% | 7.35% | 224 |
| 12 | 17, 11, 10, 10 | none | P4: 1.05e-03 (1.7e-04) | 1.52e-03 (1.5e-03) | - | 1.43% | 2.86% | 195 |
| 13 | 11, 10, 10, 15 | none | P2: 1.06e-03 (9.4e-04) | 1.72e-03 (1.3e-03) | - | 2.34% | 4.69% | 189 |
| 14 | 10, 16, 10, 15 | none | P2: 3.70e-04 (9.7e-04) | -7.49e-04 (1.4e-03) | - | 2.63% | 5.19% | 209 |
| 15 | 12, 14, 11, 12 | none | P3: 1.16e-03 (1.3e-03) | 1.12e-03 (1.5e-03) | - | 2.53% | 5.17% | 175 |
| 16 | 13, 10, 10, 12 | none | P2: 4.25e-04 (5.4e-04) | 3.28e-04 (7.5e-04) | - | 2.17% | 4.35% | 166 |
| 17 | 10, 10, 12, 10 | none | P3: 1.04e-03 (7.7e-04) | 6.01e-04 (1.3e-03) | - | 1.44% | 2.88% | 178 |
| 18 | 11, 13, 10, 10 | none | P2: 4.99e-05 (6.6e-04) | -6.41e-04 (9.0e-04) | - | 1.49% | 2.98% | 169 |
| 19 | 18, 10, 10, 10 | none | P3: 1.89e-04 (7.6e-04) | -8.92e-04 (1.5e-03) | - | 2.93% | 5.87% | 209 |
| 20 | 10, 10, 10, 13 | none | P2: 1.76e-03 (1.0e-03) | 2.27e-03 (1.7e-03) | - | 1.51% | 3.01% | 172 |
| 21 | 11, 13, 10, 13 | none | P1: 2.93e-04 (5.0e-04) | -2.85e-04 (1.2e-03) | - | 1.48% | 3.00% | 162 |
| 22 | 10, 14, 12, 14 | none | P2: 7.40e-04 (7.1e-04) | 1.49e-03 (1.4e-03) | - | 2.80% | 5.61% | 169 |
| 23 | 10, 13, 10, 10 | none | P1: 5.41e-04 (5.1e-04) | 3.30e-04 (1.3e-03) | - | 1.37% | 2.73% | 173 |
| 24 | 11, 16, 13, 11 | none | P2: 6.39e-04 (5.7e-04) | -1.23e-04 (1.3e-03) | - | 3.31% | 6.62% | 207 |
| 25 | 10, 10, 10, 10 | none | P1: 5.23e-04 (6.1e-04) | 1.91e-04 (1.4e-03) | - | 0.89% | 1.78% | 156 |
| 26 | 11, 11, 11, 11 | none | P4: 3.13e-06 (2.6e-05) | -1.33e-03 (1.4e-03) | - | 1.32% | 2.65% | 157 |
| 27 | 10, 10, 11, 12 | none | P3: 1.07e-03 (7.2e-04) | -6.25e-04 (1.2e-03) | - | 1.25% | 2.51% | 159 |
| 28 | 10, 10, 10, 16 | none | P2: 1.24e-03 (1.0e-03) | 1.03e-03 (1.3e-03) | - | 2.07% | 4.18% | 191 |
| 29 | 10, 10, 11, 10 | none | P1: 7.16e-04 (4.2e-04) | 7.45e-04 (1.4e-03) | - | 1.37% | 2.75% | 150 |
| 30 | 10, 11, 10, 10 | none | P4: 1.15e-05 (1.6e-05) | -1.28e-03 (1.3e-03) | - | 2.28% | 4.56% | 162 |
| 31 | 13, 10, 13, 10 | none | P2: 3.30e-05 (9.1e-04) | -1.20e-04 (1.4e-03) | - | 1.39% | 2.82% | 173 |
| 32 | 13, 10, 11, 10 | none | P4: 1.01e-05 (2.2e-06) | -1.71e-03 (1.1e-03) | - | 0.92% | 1.85% | 173 |
| 33 | 15, 12, 10, 10 | none | P3: 9.65e-04 (1.0e-03) | 5.41e-04 (1.2e-03) | - | 0.96% | 1.93% | 193 |
| 34 | 11, 12, 10, 10 | none | P1: 4.93e-04 (3.3e-04) | -2.03e-03 (1.4e-03) | - | 1.35% | 2.67% | 162 |
| 35 | 11, 11, 10, 10 | none | P4: -3.05e-05 (1.8e-05) | -2.47e-03 (9.7e-04) | - | 1.11% | 2.21% | 153 |
| 36 | 11, 13, 15, 10 | none | P3: 1.52e-03 (1.2e-03) | 1.28e-03 (1.4e-03) | - | 1.64% | 3.27% | 186 |
| 37 | 13, 11, 18, 11 | none | P2: 1.42e-03 (5.7e-04) | 1.99e-03 (1.4e-03) | - | 1.96% | 3.98% | 216 |
| 38 | 10, 10, 10, 14 | none | P2: 8.67e-04 (8.6e-04) | 1.69e-03 (1.4e-03) | - | 0.83% | 1.66% | 184 |
| 39 | 13, 11, 11, 10 | none | P4: -7.57e-06 (2.7e-06) | -2.71e-03 (1.3e-03) | - | 1.62% | 3.25% | 177 |
| 40 | 14, 11, 14, 11 | none | P1: 3.02e-04 (3.1e-04) | -8.54e-04 (9.8e-04) | - | 1.92% | 3.84% | 198 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1766 -> -3.592; validation 0.1754 -> best -3.107 (kept step 1450), 52 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.03091 | -0.0005936 |
| 2 | -2.752 -> -3.293 | -2.878 -> -3.215 | 200-400 | 9 | 0.05939 | 0.00013 |
| 3 | -3.106 -> -3.383 | -3.127 -> -3.22 | 150-450 | 11 | 0.07357 | -0.0005904 |
| 4 | -3.194 -> -3.343 | -3.242 -> -3.319 | 300-500 | 11 | 0.07448 | -0.0009666 |
| 5 | -3.286 -> -3.438 | -3.34 -> -3.41 | 450-500 | 11 | 0.08267 | -0.0007535 |
| 6 | -3.537 -> -3.667 | -3.405 -> -3.475 | 250-500 | 12 | 0.1042 | -0.00205 |
| 7 | -3.469 -> -3.826 | -3.52 -> -3.579 | 0-500 | 12 | 0.09484 | 0.001157 |
| 8 | -3.394 -> -3.834 | -3.459 -> -3.512 | 50-500 | 15 | 0.09107 | 0.0003491 |
| 9 | -3.568 -> -4.031 | -3.569 -> -3.592 | 0-300 | 15 | 0.1044 | -0.0007947 |
| 10 | -3.624 -> -3.886 | -3.537 -> -3.596 | 50-400 | 14 | 0.09244 | -0.001774 |
| 11 | -3.517 -> -3.973 | -3.651 -> -3.725 | 0-500 | 15 | 0.1028 | -0.0006284 |
| 12 | -3.551 -> -3.866 | -3.55 -> -3.59 | 0-400 | 17 | 0.09651 | -0.00156 |
| 13 | -3.621 -> -3.868 | -3.685 -> -3.757 | 0-400 | 16 | 0.09103 | -0.002215 |
| 14 | -3.561 -> -4.07 | -3.753 -> -3.765 | 0-400 | 19 | 0.09252 | -0.0006886 |
| 15 | -3.486 -> -4.041 | -3.644 -> -3.699 | 0-350 | 17 | 0.09275 | -0.001129 |
| 16 | -3.8 -> -4.092 | -3.699 -> -3.771 | 0-400 | 16 | 0.08214 | -0.001868 |
| 17 | -3.74 -> -4.148 | -3.829 -> -3.906 | 0-500 | 22 | 0.09193 | -0.001364 |
| 18 | -3.871 -> -3.999 | -3.771 -> -3.791 | 0-50 | 18 | 0.09999 | -0.001948 |
| 19 | -3.712 -> -4.019 | -3.677 -> -3.765 | 0-200 | 16 | 0.09462 | -0.001013 |
| 20 | -3.544 -> -4.329 | -3.561 -> -3.673 | 50-500 | 16 | 0.09163 | -0.00133 |
| 21 | -3.723 -> -4.103 | -3.739 -> -3.782 | 0-150 | 17 | 0.0843 | -0.001191 |
| 22 | -3.801 -> -4.048 | -3.766 -> -3.867 | 0-250 | 16 | 0.08808 | -0.002492 |
| 23 | -3.769 -> -4.119 | -3.608 -> -3.701 | 150-500 | 17 | 0.108 | -0.005365 |
| 24 | -3.83 -> -4.121 | -3.685 -> -3.722 | 0-500 | 19 | 0.1002 | -0.002027 |
| 25 | -3.617 -> -4.429 | -3.723 -> -3.855 | 0-200 | 22 | 0.1058 | -0.00105 |
| 26 | -3.826 -> -4.193 | -3.584 -> -3.694 | 50-250 | 16 | 0.09594 | 5.156e-05 |
| 27 | -3.768 -> -4.147 | -3.705 -> -3.761 | 0-450 | 18 | 0.09071 | -0.005221 |
| 28 | -3.345 -> -4.351 | -3.624 -> -3.725 | 0-200 | 16 | 0.09571 | -0.004927 |
| 29 | -3.496 -> -4.294 | -3.625 -> -3.697 | 100-350 | 16 | 0.09876 | -0.003021 |
| 30 | -3.773 -> -4.324 | -3.729 -> -3.767 | 0-500 | 19 | 0.0989 | -0.001296 |
| 31 | -3.668 -> -4.295 | -3.42 -> -3.563 | 0-350 | 18 | 0.1052 | -0.000261 |
| 32 | -3.392 -> -4.277 | -3.608 -> -3.802 | 50-400 | 18 | 0.09973 | -0.003707 |
| 33 | -3.484 -> -4.183 | -3.662 -> -3.779 | 0-500 | 17 | 0.1008 | -0.007595 |
| 34 | -3.725 -> -4.572 | -3.658 -> -3.761 | 50-450 | 17 | 0.08766 | -0.002223 |
| 35 | -3.633 -> -4.137 | -3.709 -> -3.834 | 0-400 | 16 | 0.08692 | -0.00124 |
| 36 | -3.422 -> -4.423 | -3.584 -> -3.666 | 0-300 | 16 | 0.09497 | -0.002996 |
| 37 | -3.748 -> -4.135 | -3.787 -> -3.82 | 0-100 | 18 | 0.09548 | -0.0004879 |
| 38 | -4.089 -> -4.248 | -3.796 -> -3.801 | 0-300 | 17 | 0.1083 | -0.002863 |
| 39 | -3.707 -> -4.162 | -3.537 -> -3.579 | 0-100 | 19 | 0.0951 | 0.000745 |
| 40 | -3.553 -> -4.237 | -3.733 -> -3.822 | 0-200 | 18 | 0.09424 | -0.003326 |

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
| 1 | 11 | 64 | 9.87e-04 [-4.7e-05, 2.0e-03] |
| 1 | 11 | 128 | 1.04e-03 [8.0e-06, 2.1e-03] |
| 2 | 10 | 64 | -2.88e-05 [-8.6e-04, 8.0e-04] |
| 2 | 10 | 128 | 1.06e-04 [-7.1e-04, 9.2e-04] |
| 3 | 14 | 64 | 8.21e-04 [-5.7e-05, 1.7e-03] |
| 3 | 14 | 128 | 7.32e-04 [-1.4e-04, 1.6e-03] |
| 4 | 10 | 64 | -1.44e-05 [-4.7e-05, 1.8e-05] |
| 4 | 10 | 128 | -1.42e-05 [-4.7e-05, 1.9e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


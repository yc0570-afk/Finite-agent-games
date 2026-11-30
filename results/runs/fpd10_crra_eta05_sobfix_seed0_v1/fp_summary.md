# Damped simultaneous fictitious play (crra, 10 players, eta = 0.5, Sobolev critic beta = 0.025, log coordinates, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: none: no finite-difference reference exists for ten players; exploitability estimates and final probes only.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in log-wealth coordinates (derivatives in z = log x, the log-coordinate score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 23, 31, 29, 23, 51, 34, 25, 20, 20, 26 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P10: 3.91e-01 (1.3e-02) | 1.29e+00 (2.1e-02) | - | 97.95% | 1067.29% | 4375 |
| 2 | 24, 49, 28, 21, 60*, 22, 28, 56, 33, 28 | P1, P2, P3, P6, P7, P8, P9, P10 | P10: 1.47e-01 (8.3e-03) | 4.17e-01 (1.7e-02) | - | 54.28% | 177.24% | 1315 |
| 3 | 23, 19, 49, 25, 42, 37, 24, 39, 15, 16 | P6, P7, P8, P9, P10 | P10: 6.90e-02 (6.1e-03) | 2.15e-01 (1.2e-02) | - | 57.10% | 197.79% | 1119 |
| 4 | 28, 14, 12, 19, 12, 29, 20, 14, 22, 11 | P6, P7, P8, P9, P10 | P10: 2.45e-02 (5.6e-03) | 9.23e-02 (9.4e-03) | - | 38.85% | 95.05% | 751 |
| 5 | 11, 13, 14, 11, 12, 20, 15, 31, 14, 13 | P9, P10 | P10: 1.83e-02 (2.5e-03) | 4.09e-02 (6.4e-03) | - | 44.57% | 117.41% | 848 |
| 6 | 13, 17, 10, 10, 10, 14, 17, 14, 10, 14 | P5, P8, P9, P10 | P10: 1.09e-02 (1.5e-03) | 2.93e-02 (4.1e-03) | - | 65.82% | 131.64% | 594 |
| 7 | 12, 18, 19, 18, 13, 53, 13, 16, 10, 10 | P9, P10 | P10: 5.28e-03 (8.6e-04) | 8.31e-03 (3.4e-03) | P2 | 17.49% | 34.98% | 1446 |
| 8 | 17, 10, 11, 13, 13, 19, 10, 14, 10, 11 | P9, P10 | P10: 3.18e-03 (4.5e-04) | 9.96e-03 (2.6e-03) | - | 12.08% | 25.81% | 714 |
| 9 | 10, 10, 11, 33, 10, 17, 12, 12, 10, 10 | none | P7: 1.14e-03 (4.6e-04) | 2.58e-03 (2.1e-03) | - | 13.64% | 29.97% | 1093 |
| 10 | 10, 10, 13, 15, 23, 10, 10, 15, 12, 10 | none | P10: 1.02e-03 (1.1e-04) | 2.01e-03 (1.7e-03) | - | 33.70% | 94.54% | 896 |
| 11 | 11, 11, 14, 16, 15, 19, 15, 17, 10, 13 | none | P3: 1.09e-03 (8.5e-04) | 1.32e-03 (1.9e-03) | - | 11.38% | 23.04% | 850 |
| 12 | 10, 11, 17, 13, 20, 10, 10, 10, 10, 12 | none | P1: 4.14e-04 (7.6e-04) | -2.46e-04 (1.9e-03) | - | 13.74% | 28.10% | 888 |
| 13 | 11, 13, 14, 17, 11, 17, 10, 15, 12, 11 | none | P5: 6.43e-04 (4.7e-04) | 1.31e-03 (1.9e-03) | - | 10.79% | 21.57% | 895 |
| 14 | 10, 10, 10, 28, 18, 12, 10, 11, 16, 13 | none | P2: 1.98e-03 (7.7e-04) | 1.17e-03 (1.7e-03) | - | 12.20% | 24.41% | 1196 |
| 15 | 13, 14, 10, 13, 10, 10, 13, 17, 12, 13 | none | P5: 4.10e-04 (4.0e-04) | 1.59e-03 (1.3e-03) | - | 36.45% | 57.18% | 874 |
| 16 | 10, 13, 13, 10, 10, 60*, 12, 16, 23, 10 | none | P4: 6.28e-04 (7.5e-04) | -7.31e-04 (1.9e-03) | - | 37.38% | 74.75% | 2039 |
| 17 | 14, 10, 10, 11, 12, 10, 15, 12, 12, 18 | none | P4: 8.99e-04 (1.0e-03) | 2.92e-03 (2.0e-03) | - | 22.69% | 45.39% | 862 |
| 18 | 10, 10, 10, 36, 10, 12, 10, 24, 23, 20 | none | P1: 7.57e-04 (4.8e-04) | 1.74e-03 (1.8e-03) | - | 9.36% | 18.72% | 1388 |
| 19 | 13, 11, 12, 13, 32, 16, 11, 12, 10, 11 | none | P6: 6.68e-04 (3.7e-04) | 1.60e-03 (1.3e-03) | - | 9.59% | 19.17% | 1318 |
| 20 | 15, 10, 11, 11, 12, 12, 14, 17, 20, 10 | none | P10: 7.30e-05 (5.7e-05) | -2.90e-03 (1.4e-03) | - | 8.68% | 17.31% | 908 |
| 21 | 12, 11, 12, 12, 12, 16, 11, 11, 11, 13 | none | P2: 1.28e-03 (6.0e-04) | 6.15e-04 (1.3e-03) | - | 8.30% | 16.59% | 782 |
| 22 | 11, 10, 13, 10, 11, 11, 13, 37, 12, 22 | none | P6: 6.74e-04 (6.6e-04) | 1.18e-03 (1.5e-03) | - | 21.87% | 54.88% | 1456 |
| 23 | 10, 17, 19, 10, 12, 22, 24, 12, 17, 10 | none | P6: 5.21e-04 (4.6e-04) | -2.03e-03 (1.6e-03) | - | 14.01% | 27.89% | 1020 |
| 24 | 15, 13, 23, 10, 11, 14, 12, 10, 11, 10 | none | P3: 8.94e-04 (6.6e-04) | 8.16e-04 (1.7e-03) | - | 9.69% | 19.37% | 1032 |
| 25 | 12, 17, 11, 12, 23, 16, 10, 10, 10, 12 | none | P2: 6.30e-04 (8.2e-04) | -3.57e-04 (1.7e-03) | - | 8.78% | 17.55% | 1007 |
| 26 | 10, 12, 10, 12, 17, 10, 10, 15, 10, 10 | none | P7: 8.32e-04 (1.8e-04) | 8.55e-04 (1.7e-03) | - | 11.69% | 23.38% | 794 |
| 27 | 20, 21, 17, 23, 22, 25, 14, 10, 10, 12 | none | P2: 8.01e-04 (5.0e-04) | 3.08e-05 (1.3e-03) | - | 9.53% | 18.73% | 1147 |
| 28 | 11, 10, 12, 13, 13, 36, 10, 11, 13, 10 | P5 | P5: 7.77e-04 (2.4e-04) | 1.09e-03 (1.1e-03) | - | 11.71% | 23.42% | 1324 |
| 29 | 13, 10, 11, 10, 10, 11, 18, 19, 13, 10 | none | P2: 6.80e-04 (9.0e-04) | 1.15e-03 (1.5e-03) | P5 | 10.25% | 20.50% | 917 |
| 30 | 11, 14, 17, 17, 15, 11, 19, 13, 11, 12 | none | P2: 1.27e-03 (7.9e-04) | 3.87e-04 (1.7e-03) | - | 10.33% | 20.67% | 890 |
| 31 | 18, 10, 10, 20, 11, 10, 13, 38, 11, 13 | none | P3: 1.08e-03 (8.3e-04) | -4.56e-04 (1.8e-03) | - | 9.46% | 18.93% | 1195 |
| 32 | 10, 22, 10, 10, 15, 11, 14, 16, 10, 12 | none | P2: 1.27e-03 (9.6e-04) | 5.90e-03 (1.7e-03) | - | 12.95% | 25.90% | 763 |
| 33 | 13, 15, 18, 11, 34, 18, 10, 15, 15, 11 | none | P1: 3.35e-04 (4.7e-04) | -1.55e-03 (1.4e-03) | - | 10.31% | 20.61% | 1072 |
| 34 | 11, 10, 14, 18, 12, 30, 18, 28, 13, 16 | none | P3: 6.14e-04 (4.4e-04) | -9.28e-04 (1.4e-03) | - | 9.49% | 18.98% | 954 |
| 35 | 16, 10, 10, 14, 15, 15, 12, 11, 14, 10 | none | P3: 5.22e-04 (6.6e-04) | 1.20e-03 (1.5e-03) | - | 16.80% | 33.59% | 583 |
| 36 | 11, 15, 12, 10, 48, 18, 23, 11, 10, 10 | none | P8: 1.21e-04 (1.5e-04) | -2.51e-03 (1.3e-03) | - | 10.93% | 21.45% | 1331 |
| 37 | 17, 11, 12, 14, 26, 10, 16, 22, 12, 11 | none | P1: 5.39e-04 (6.0e-04) | -1.61e-03 (1.5e-03) | - | 6.98% | 13.96% | 804 |
| 38 | 11, 10, 11, 11, 17, 12, 14, 14, 16, 11 | none | P3: 9.76e-04 (6.3e-04) | -1.29e-04 (1.4e-03) | - | 7.43% | 14.85% | 601 |
| 39 | 18, 14, 10, 12, 10, 33, 14, 17, 18, 11 | none | P1: 1.04e-03 (7.3e-04) | -1.68e-04 (1.6e-03) | - | 13.18% | 24.21% | 946 |
| 40 | 12, 12, 12, 14, 25, 12, 10, 11, 19, 12 | none | P4: 8.76e-04 (8.6e-04) | 1.04e-03 (1.6e-03) | - | 16.41% | 32.82% | 757 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.421, 0.413, 0.426, 0.461, 0.38, 0.426, 0.406, 0.435, 0.414, 0.405.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.3356 -> -10.57; validation 0.3297 -> best -8.051 (kept step 1350), 165 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.006942 | -6.684e-05 |
| 2 | -8.001 -> -8.452 | -8 -> -8.109 | 100-350 | 35 | 0.0301 | -0.0002818 |
| 3 | -8.093 -> -8.384 | -8.008 -> -8.071 | 50-400 | 38 | 0.02148 | -0.000319 |
| 4 | -8.191 -> -8.434 | -8.211 -> -8.256 | 100-450 | 40 | 0.02956 | 2.089e-05 |
| 5 | -8.19 -> -8.57 | -8.213 -> -8.243 | 50-500 | 44 | 0.02904 | -0.0003586 |
| 6 | -8.334 -> -8.657 | -8.294 -> -8.337 | 100-450 | 49 | 0.02712 | 0.0001402 |
| 7 | -8.326 -> -8.729 | -8.273 -> -8.319 | 0-500 | 52 | 0.02903 | 0.0003441 |
| 8 | -8.389 -> -8.708 | -8.35 -> -8.418 | 100-500 | 55 | 0.03125 | -0.0003677 |
| 9 | -8.376 -> -8.773 | -8.363 -> -8.435 | 50-500 | 60 | 0.02702 | -0.0001925 |
| 10 | -8.46 -> -8.837 | -8.413 -> -8.466 | 50-500 | 63 | 0.02593 | -2.581e-05 |
| 11 | -8.456 -> -9.015 | -8.459 -> -8.504 | 50-500 | 70 | 0.03114 | -0.0003467 |
| 12 | -8.593 -> -8.97 | -8.54 -> -8.586 | 0-300 | 71 | 0.02857 | -0.0005478 |
| 13 | -8.502 -> -9.014 | -8.579 -> -8.614 | 0-350 | 73 | 0.03221 | -0.0005579 |
| 14 | -8.438 -> -8.957 | -8.556 -> -8.587 | 0-250 | 78 | 0.02809 | -0.0001326 |
| 15 | -8.661 -> -9.017 | -8.542 -> -8.568 | 0-450 | 74 | 0.02996 | -0.0007439 |
| 16 | -8.655 -> -8.938 | -8.592 -> -8.619 | 0-350 | 75 | 0.02804 | -0.0004168 |
| 17 | -8.716 -> -9.049 | -8.594 -> -8.64 | 0-500 | 75 | 0.03009 | 0.0002069 |
| 18 | -8.496 -> -9.123 | -8.619 -> -8.645 | 0-200 | 69 | 0.02905 | 5.978e-05 |
| 19 | -8.686 -> -9.018 | -8.673 -> -8.699 | 0-450 | 72 | 0.03053 | -0.0003571 |
| 20 | -8.561 -> -9.035 | -8.641 -> -8.683 | 0-400 | 72 | 0.02771 | -0.0002921 |
| 21 | -8.602 -> -9.087 | -8.654 -> -8.702 | 0-300 | 71 | 0.02775 | -0.0001205 |
| 22 | -8.559 -> -9.083 | -8.657 -> -8.678 | 0-150 | 70 | 0.02663 | -0.0002425 |
| 23 | -8.602 -> -9.021 | -8.677 -> -8.694 | 0-100 | 71 | 0.02764 | -4.27e-05 |
| 24 | -8.561 -> -9.017 | -8.59 -> -8.613 | 0-150 | 72 | 0.02986 | -0.0002556 |
| 25 | -8.747 -> -9.165 | -8.689 -> -8.71 | 0-350 | 74 | 0.03075 | 0.0001436 |
| 26 | -8.75 -> -9.081 | -8.68 -> -8.701 | 0-150 | 70 | 0.02608 | -0.0002357 |
| 27 | -8.694 -> -9.135 | -8.683 -> -8.711 | 0-400 | 71 | 0.02963 | -0.0002521 |
| 28 | -8.629 -> -9.179 | -8.649 -> -8.692 | 0-300 | 71 | 0.02898 | -7.459e-05 |
| 29 | -8.699 -> -9.142 | -8.655 -> -8.688 | 0-150 | 74 | 0.02859 | -0.0002672 |
| 30 | -8.71 -> -9.093 | -8.743 -> -8.777 | 0-300 | 71 | 0.02875 | -0.0004629 |
| 31 | -8.63 -> -9.123 | -8.685 -> -8.723 | 0-200 | 54 | 0.02859 | -0.0002096 |
| 32 | -8.805 -> -9.134 | -8.773 -> -8.791 | 0-250 | 55 | 0.03128 | -0.0001453 |
| 33 | -8.768 -> -9.103 | -8.727 -> -8.74 | 0-250 | 60 | 0.02642 | -0.0003193 |
| 34 | -8.661 -> -9.137 | -8.732 -> -8.759 | 0-150 | 55 | 0.03062 | -0.0003136 |
| 35 | -8.713 -> -9.252 | -8.611 -> -8.652 | 0-250 | 51 | 0.02722 | -0.0008006 |
| 36 | -8.73 -> -9.196 | -8.767 -> -8.805 | 0-200 | 49 | 0.03046 | -0.0001552 |
| 37 | -8.757 -> -9.236 | -8.736 -> -8.761 | 0-300 | 49 | 0.03001 | -0.0004365 |
| 38 | -8.672 -> -9.159 | -8.775 -> -8.807 | 0-450 | 48 | 0.02933 | -0.0001154 |
| 39 | -8.783 -> -9.272 | -8.768 -> -8.801 | 0-400 | 48 | 0.02878 | -1.684e-05 |
| 40 | -8.74 -> -9.317 | -8.708 -> -8.748 | 0-200 | 49 | 0.03444 | -0.0006879 |

Score-matching loss: mean of |s|^2 / 2 + div s (lower is better; it has no fixed zero). S is the unweighted Sobolev term; the critic loss is MSE + beta S.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 1 | 0 | 1 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 0 | 0 | 0 | 0 |
| 5 | 40 | 1 | 0 | 1 | 0 |
| 6 | 40 | 0 | 0 | 0 | 0 |
| 7 | 40 | 0 | 0 | 0 | 0 |
| 8 | 40 | 0 | 0 | 0 | 0 |
| 9 | 40 | 0 | 0 | 0 | 0 |
| 10 | 40 | 0 | 0 | 0 | 0 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 7 | 2 | worse than the start | 2.299e-03 | 2.1e-03 | 0 | 1.35e+00 |
| 29 | 5 | worse than the start | 1.116e-03 | 9.8e-04 | 0 | 6.87e-01 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 17 | 64 | -2.47e-04 [-8.6e-04, 3.6e-04] |
| 1 | 17 | 128 | -2.55e-04 [-8.8e-04, 3.7e-04] |
| 2 | 10 | 64 | -5.76e-04 [-1.3e-03, 1.2e-04] |
| 2 | 10 | 128 | -5.62e-04 [-1.3e-03, 1.3e-04] |
| 3 | 16 | 64 | -1.53e-04 [-7.3e-04, 4.2e-04] |
| 3 | 16 | 128 | -2.51e-04 [-8.3e-04, 3.3e-04] |
| 4 | 12 | 64 | -1.72e-04 [-7.7e-04, 4.3e-04] |
| 4 | 12 | 128 | -1.74e-04 [-7.8e-04, 4.3e-04] |
| 5 | 12 | 64 | -6.65e-05 [-4.4e-04, 3.1e-04] |
| 5 | 12 | 128 | -6.64e-05 [-4.4e-04, 3.1e-04] |
| 6 | 13 | 64 | 1.06e-04 [-1.3e-04, 3.5e-04] |
| 6 | 13 | 128 | 1.06e-04 [-1.3e-04, 3.5e-04] |
| 7 | 12 | 64 | 1.69e-09 [-1.7e-04, 1.7e-04] |
| 7 | 12 | 128 | -5.70e-07 [-1.7e-04, 1.7e-04] |
| 8 | 22 | 64 | 2.77e-05 [-8.7e-05, 1.4e-04] |
| 8 | 22 | 128 | 2.78e-05 [-8.7e-05, 1.4e-04] |
| 9 | 15 | 64 | -1.61e-05 [-1.4e-04, 1.1e-04] |
| 9 | 15 | 128 | -1.62e-05 [-1.5e-04, 1.1e-04] |
| 10 | 13 | 64 | -1.65e-05 [-6.5e-05, 3.2e-05] |
| 10 | 13 | 128 | -1.66e-05 [-6.5e-05, 3.2e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No reference exists for this model with ten players: gains, policy changes and probes only.


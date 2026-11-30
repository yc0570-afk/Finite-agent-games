# Damped simultaneous fictitious play (crra, 10 players, eta = 0.5, Sobolev critic beta = 0.1, log coordinates, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: none: no finite-difference reference exists for ten players; exploitability estimates and final probes only.

Critic: Sobolev, beta = 0.1: MSE + beta x the residual Sobolev term in log-wealth coordinates (derivatives in z = log x, the log-coordinate score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 27, 30, 29, 21, 37, 34, 25, 20, 20, 20 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P10: 3.91e-01 (1.3e-02) | 1.29e+00 (2.1e-02) | - | 97.23% | 1069.46% | 3988 |
| 2 | 20, 52, 33, 23, 24, 33, 28, 55, 25, 16 | P1, P2, P3, P5, P6, P7, P8, P9, P10 | P10: 1.46e-01 (8.3e-03) | 4.27e-01 (1.7e-02) | - | 52.11% | 161.35% | 1185 |
| 3 | 35, 17, 26, 18, 29, 46, 25, 27, 14, 16 | P6, P7, P8, P9, P10 | P10: 6.80e-02 (6.2e-03) | 2.12e-01 (1.2e-02) | - | 52.86% | 172.81% | 1015 |
| 4 | 22, 19, 22, 15, 37, 26, 23, 10, 26, 11 | P6, P7, P8, P9, P10 | P10: 2.44e-02 (5.6e-03) | 9.77e-02 (9.4e-03) | - | 38.61% | 101.63% | 834 |
| 5 | 11, 42, 26, 11, 24, 14, 20, 21, 14, 10 | P9, P10 | P10: 1.84e-02 (2.5e-03) | 4.77e-02 (6.3e-03) | - | 100.00% | 225.43% | 1028 |
| 6 | 11, 10, 18, 11, 20, 18, 10, 12, 19, 10 | P8, P9, P10 | P10: 1.10e-02 (1.5e-03) | 2.60e-02 (4.3e-03) | - | 26.10% | 62.56% | 666 |
| 7 | 13, 10, 10, 10, 10, 10, 17, 10, 10, 10 | P10 | P10: 5.14e-03 (8.8e-04) | 1.17e-02 (3.3e-03) | - | 20.08% | 42.74% | 552 |
| 8 | 12, 11, 10, 18, 24, 11, 10, 14, 10, 24 | P9, P10 | P10: 3.17e-03 (4.4e-04) | 2.96e-03 (2.7e-03) | - | 13.84% | 27.68% | 753 |
| 9 | 11, 10, 11, 10, 11, 15, 16, 10, 12, 10 | none | P2: 1.33e-03 (7.5e-04) | 4.10e-03 (2.0e-03) | - | 10.47% | 23.04% | 615 |
| 10 | 15, 11, 10, 10, 11, 32, 20, 10, 11, 13 | none | P10: 8.97e-04 (1.5e-04) | 2.62e-03 (1.9e-03) | - | 9.08% | 18.17% | 1162 |
| 11 | 15, 10, 15, 25, 12, 11, 14, 20, 14, 10 | none | P7: 8.77e-04 (3.0e-04) | 2.00e-03 (1.5e-03) | - | 10.00% | 19.82% | 883 |
| 12 | 10, 12, 22, 13, 22, 15, 10, 11, 10, 12 | none | P10: 2.67e-04 (4.3e-05) | -3.32e-03 (2.1e-03) | - | 8.89% | 17.78% | 832 |
| 13 | 22, 10, 10, 19, 10, 27, 13, 26, 10, 14 | none | P1: 1.41e-03 (1.1e-03) | 3.08e-03 (2.1e-03) | - | 13.08% | 26.17% | 1003 |
| 14 | 12, 12, 12, 14, 10, 11, 28, 17, 13, 10 | none | P1: 3.79e-04 (1.1e-03) | 1.09e-04 (1.8e-03) | - | 13.26% | 26.49% | 1092 |
| 15 | 11, 13, 14, 17, 11, 15, 21, 10, 13, 13 | none | P4: 5.89e-04 (7.1e-04) | -6.92e-04 (1.6e-03) | - | 10.06% | 20.12% | 763 |
| 16 | 10, 10, 13, 14, 17, 11, 12, 10, 19, 15 | none | P4: 7.73e-04 (4.8e-04) | -1.70e-04 (1.4e-03) | - | 8.60% | 17.19% | 757 |
| 17 | 10, 10, 11, 15, 12, 12, 11, 14, 11, 13 | none | P1: 1.62e-03 (7.2e-04) | 1.40e-03 (1.5e-03) | - | 9.59% | 19.18% | 595 |
| 18 | 12, 10, 14, 21, 10, 17, 10, 23, 14, 11 | none | P3: 7.01e-04 (5.4e-04) | 5.43e-04 (1.2e-03) | - | 11.75% | 23.49% | 848 |
| 19 | 11, 10, 10, 11, 14, 14, 20, 11, 13, 10 | none | P5: 8.35e-04 (4.3e-04) | -1.35e-03 (1.5e-03) | - | 8.51% | 17.03% | 748 |
| 20 | 21, 16, 14, 23, 13, 15, 15, 10, 13, 11 | none | P4: 9.21e-04 (6.1e-04) | 1.73e-03 (1.4e-03) | - | 10.60% | 21.20% | 810 |
| 21 | 10, 10, 11, 13, 33, 10, 16, 18, 14, 11 | none | P7: 2.16e-04 (1.8e-04) | -2.74e-03 (1.2e-03) | - | 6.42% | 12.84% | 1038 |
| 22 | 17, 15, 19, 11, 15, 26, 13, 10, 12, 10 | none | P3: 5.58e-04 (5.4e-04) | -1.33e-03 (1.6e-03) | - | 12.76% | 24.58% | 847 |
| 23 | 10, 17, 16, 13, 10, 10, 10, 13, 14, 15 | none | P5: 5.20e-04 (6.2e-04) | 2.43e-03 (1.7e-03) | - | 8.22% | 16.45% | 688 |
| 24 | 10, 17, 17, 10, 10, 12, 17, 10, 10, 12 | none | P1: 6.92e-04 (6.7e-04) | 2.54e-04 (1.6e-03) | - | 8.82% | 17.65% | 704 |
| 25 | 10, 12, 12, 20, 17, 17, 18, 14, 14, 13 | none | P2: 5.79e-04 (7.7e-04) | -8.69e-04 (1.4e-03) | - | 7.22% | 14.44% | 799 |
| 26 | 11, 13, 12, 15, 23, 12, 26, 18, 10, 12 | none | P1: 9.19e-04 (6.1e-04) | 1.37e-04 (1.5e-03) | - | 11.58% | 22.21% | 899 |
| 27 | 10, 15, 10, 21, 15, 11, 12, 11, 15, 11 | none | P4: 5.99e-04 (5.2e-04) | -9.77e-04 (1.4e-03) | - | 12.04% | 24.07% | 671 |
| 28 | 16, 10, 11, 10, 12, 14, 19, 26, 12, 14 | none | P3: 5.68e-04 (8.2e-04) | -4.66e-04 (1.7e-03) | - | 11.19% | 22.39% | 905 |
| 29 | 14, 13, 10, 12, 11, 12, 32, 21, 12, 10 | none | P6: 1.40e-03 (6.3e-04) | -2.13e-04 (1.6e-03) | - | 10.98% | 21.96% | 953 |
| 30 | 14, 10, 15, 15, 27, 10, 13, 10, 15, 10 | none | P2: 1.41e-03 (8.1e-04) | 2.59e-03 (1.3e-03) | - | 10.91% | 21.83% | 923 |
| 31 | 13, 13, 14, 23, 13, 13, 10, 26, 15, 12 | none | P3: 1.85e-04 (4.5e-04) | -7.75e-04 (1.3e-03) | - | 9.80% | 19.60% | 885 |
| 32 | 13, 10, 16, 16, 10, 32, 10, 12, 10, 12 | none | P1: 7.75e-04 (7.6e-04) | -6.82e-04 (1.6e-03) | - | 6.43% | 12.65% | 1056 |
| 33 | 11, 12, 12, 27, 13, 17, 16, 14, 13, 12 | none | P6: 5.36e-04 (4.7e-04) | 4.14e-04 (1.3e-03) | - | 12.40% | 23.19% | 947 |
| 34 | 12, 10, 11, 10, 36, 21, 15, 29, 10, 12 | none | P2: 4.76e-04 (5.5e-04) | 9.14e-04 (1.3e-03) | - | 8.70% | 16.66% | 1154 |
| 35 | 27, 15, 22, 13, 10, 34, 22, 12, 11, 12 | none | P3: 7.06e-04 (8.3e-04) | -5.57e-04 (1.5e-03) | - | 11.06% | 22.12% | 1137 |
| 36 | 10, 17, 13, 13, 13, 35, 49, 14, 10, 15 | none | P5: 6.91e-04 (5.5e-04) | 1.39e-03 (1.5e-03) | - | 9.16% | 18.32% | 1385 |
| 37 | 10, 10, 10, 12, 10, 10, 27, 13, 11, 11 | none | P1: 8.35e-04 (4.5e-04) | -9.45e-04 (1.3e-03) | - | 21.31% | 42.61% | 804 |
| 38 | 10, 10, 10, 18, 18, 16, 14, 17, 14, 10 | none | P4: 1.74e-03 (7.9e-04) | 1.51e-03 (1.5e-03) | - | 10.26% | 20.51% | 661 |
| 39 | 10, 18, 14, 10, 12, 12, 20, 14, 12, 11 | none | P5: 4.25e-04 (8.0e-04) | -1.52e-03 (1.5e-03) | - | 10.33% | 20.23% | 757 |
| 40 | 10, 11, 10, 14, 12, 10, 10, 29, 10, 11 | none | P4: 7.44e-04 (4.5e-04) | 7.99e-04 (1.5e-03) | - | 7.50% | 14.99% | 934 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.421, 0.413, 0.426, 0.461, 0.38, 0.426, 0.406, 0.435, 0.414, 0.405.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.3356 -> -10.57; validation 0.3297 -> best -8.051 (kept step 1350), 141 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.005766 | 1.921e-05 |
| 2 | -8.004 -> -8.453 | -8 -> -8.11 | 100-350 | 27 | 0.02934 | -0.0005365 |
| 3 | -8.093 -> -8.383 | -8.008 -> -8.071 | 100-400 | 27 | 0.022 | -0.0005185 |
| 4 | -8.189 -> -8.438 | -8.211 -> -8.258 | 100-450 | 31 | 0.03111 | -0.0002843 |
| 5 | -8.193 -> -8.565 | -8.216 -> -8.246 | 0-500 | 33 | 0.02579 | -0.0003239 |
| 6 | -8.343 -> -8.664 | -8.291 -> -8.331 | 100-450 | 36 | 0.0327 | -0.0001458 |
| 7 | -8.322 -> -8.733 | -8.272 -> -8.317 | 200-500 | 40 | 0.02707 | -0.0003238 |
| 8 | -8.386 -> -8.726 | -8.346 -> -8.425 | 100-500 | 42 | 0.02969 | -9.903e-05 |
| 9 | -8.39 -> -8.784 | -8.378 -> -8.443 | 150-500 | 49 | 0.02487 | 1.891e-05 |
| 10 | -8.473 -> -8.86 | -8.415 -> -8.466 | 50-450 | 48 | 0.03255 | -0.0002858 |
| 11 | -8.462 -> -9.014 | -8.458 -> -8.502 | 50-400 | 53 | 0.03018 | -0.0002503 |
| 12 | -8.593 -> -8.966 | -8.53 -> -8.583 | 50-300 | 55 | 0.02858 | 8.419e-05 |
| 13 | -8.519 -> -9.032 | -8.587 -> -8.621 | 0-350 | 52 | 0.02896 | 6.19e-07 |
| 14 | -8.436 -> -8.956 | -8.558 -> -8.592 | 0-350 | 59 | 0.0258 | 0.0001483 |
| 15 | -8.652 -> -9.024 | -8.548 -> -8.587 | 0-450 | 54 | 0.03131 | -0.0004355 |
| 16 | -8.684 -> -8.964 | -8.619 -> -8.646 | 0-350 | 59 | 0.02948 | 0.0001207 |
| 17 | -8.734 -> -9.063 | -8.623 -> -8.665 | 0-350 | 54 | 0.03084 | 4.44e-05 |
| 18 | -8.511 -> -9.105 | -8.643 -> -8.659 | 0-100 | 52 | 0.02769 | 0.0001961 |
| 19 | -8.687 -> -9.039 | -8.673 -> -8.7 | 0-400 | 50 | 0.02822 | -6.138e-05 |
| 20 | -8.597 -> -9.029 | -8.64 -> -8.669 | 0-150 | 52 | 0.02868 | -0.0002305 |
| 21 | -8.622 -> -9.075 | -8.658 -> -8.694 | 0-150 | 48 | 0.02912 | -0.0002955 |
| 22 | -8.578 -> -9.068 | -8.64 -> -8.658 | 0-50 | 47 | 0.02932 | -0.0002985 |
| 23 | -8.617 -> -8.994 | -8.67 -> -8.691 | 0-300 | 49 | 0.02933 | -0.00036 |
| 24 | -8.593 -> -9.003 | -8.606 -> -8.621 | 0-150 | 52 | 0.02783 | -0.0005635 |
| 25 | -8.73 -> -9.162 | -8.707 -> -8.719 | 0-100 | 55 | 0.02718 | -0.0004521 |
| 26 | -8.765 -> -9.06 | -8.71 -> -8.729 | 0-200 | 51 | 0.02808 | -0.0002048 |
| 27 | -8.717 -> -9.134 | -8.692 -> -8.711 | 0-150 | 50 | 0.02996 | -0.0003589 |
| 28 | -8.623 -> -9.183 | -8.665 -> -8.697 | 0-300 | 54 | 0.03092 | -0.0004222 |
| 29 | -8.686 -> -9.126 | -8.636 -> -8.669 | 0-150 | 54 | 0.03021 | -0.0001318 |
| 30 | -8.724 -> -9.096 | -8.766 -> -8.786 | 0-150 | 54 | 0.03281 | -0.0002136 |
| 31 | -8.627 -> -9.103 | -8.7 -> -8.721 | 0-200 | 48 | 0.0245 | -0.0003353 |
| 32 | -8.792 -> -9.13 | -8.766 -> -8.786 | 0-250 | 49 | 0.03094 | -0.0005138 |
| 33 | -8.783 -> -9.09 | -8.723 -> -8.741 | 0-300 | 52 | 0.02818 | -0.0002636 |
| 34 | -8.662 -> -9.139 | -8.736 -> -8.763 | 0-300 | 51 | 0.03241 | -0.0002256 |
| 35 | -8.71 -> -9.245 | -8.599 -> -8.652 | 0-250 | 51 | 0.03388 | -8.335e-05 |
| 36 | -8.759 -> -9.153 | -8.757 -> -8.793 | 0-200 | 52 | 0.03161 | 3.418e-05 |
| 37 | -8.739 -> -9.198 | -8.737 -> -8.764 | 0-300 | 66 | 0.02974 | -8.484e-05 |
| 38 | -8.659 -> -9.146 | -8.781 -> -8.819 | 0-400 | 68 | 0.02959 | 9.107e-05 |
| 39 | -8.77 -> -9.289 | -8.767 -> -8.796 | 50-250 | 68 | 0.02672 | -0.0001575 |
| 40 | -8.727 -> -9.293 | -8.688 -> -8.733 | 0-150 | 73 | 0.02994 | -0.00034 |

Score-matching loss: mean of |s|^2 / 2 + div s (lower is better; it has no fixed zero). S is the unweighted Sobolev term; the critic loss is MSE + beta S.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 0 | 0 | 0 | 0 |
| 5 | 40 | 0 | 0 | 0 | 0 |
| 6 | 40 | 0 | 0 | 0 | 0 |
| 7 | 40 | 0 | 0 | 0 | 0 |
| 8 | 40 | 0 | 0 | 0 | 0 |
| 9 | 40 | 0 | 0 | 0 | 0 |
| 10 | 40 | 0 | 0 | 0 | 0 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 10 | 64 | -7.06e-04 [-1.6e-03, 1.9e-04] |
| 1 | 10 | 128 | -6.99e-04 [-1.6e-03, 1.9e-04] |
| 2 | 16 | 64 | -9.03e-04 [-1.6e-03, -1.7e-04] |
| 2 | 16 | 128 | -9.72e-04 [-1.7e-03, -2.4e-04] |
| 3 | 21 | 64 | 1.63e-04 [-5.6e-04, 8.8e-04] |
| 3 | 21 | 128 | 1.54e-04 [-5.6e-04, 8.7e-04] |
| 4 | 15 | 64 | -2.35e-04 [-8.4e-04, 3.7e-04] |
| 4 | 15 | 128 | -2.07e-04 [-8.1e-04, 3.9e-04] |
| 5 | 12 | 64 | -5.47e-05 [-5.4e-04, 4.3e-04] |
| 5 | 12 | 128 | -5.50e-05 [-5.4e-04, 4.3e-04] |
| 6 | 19 | 64 | -3.84e-05 [-3.9e-04, 3.2e-04] |
| 6 | 19 | 128 | -5.88e-05 [-4.2e-04, 3.0e-04] |
| 7 | 31 | 64 | 1.68e-04 [-2.0e-05, 3.6e-04] |
| 7 | 31 | 128 | 1.70e-04 [-1.8e-05, 3.6e-04] |
| 8 | 13 | 64 | 1.29e-04 [8.3e-06, 2.5e-04] |
| 8 | 13 | 128 | 1.30e-04 [8.9e-06, 2.5e-04] |
| 9 | 13 | 64 | -8.20e-06 [-8.9e-05, 7.2e-05] |
| 9 | 13 | 128 | -7.65e-06 [-8.8e-05, 7.3e-05] |
| 10 | 10 | 64 | 2.82e-06 [-3.3e-05, 3.9e-05] |
| 10 | 10 | 128 | 2.73e-06 [-3.3e-05, 3.9e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No reference exists for this model with ten players: gains, policy changes and probes only.


# Damped simultaneous fictitious play (linear, 10 players, eta = 0.5, Sobolev critic beta = 0.025, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic Tullock Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in physical coordinates in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 23, 28, 21, 23, 22, 20, 20, 20, 20 | P1, P2, P3 | P1: 2.64e-02 (4.2e-03) | 6.89e-02 (8.6e-03) | - | 48.38% | 65.21% | 48.69% | 48.76% | 42.51% | 2361 |
| 2 | 17, 18, 18, 24, 21, 19, 10, 10, 10, 10 | P8, P9, P10 | P10: 2.21e-02 (2.7e-03) | 7.90e-02 (8.3e-03) | - | 100.00% | 763.87% | 39.02% | 39.08% | 46.05% | 393 |
| 3 | 17, 15, 18, 18, 17, 16, 35, 14, 36, 21 | P1 | P1: 1.08e-02 (3.4e-03) | 5.81e-02 (9.3e-03) | - | 40.44% | 57.59% | 30.24% | 30.18% | 45.27% | 576 |
| 4 | 15, 17, 15, 21, 26, 10, 10, 10, 10, 10 | P5, P6, P7, P8, P9, P10 | P8: 1.25e-02 (2.6e-03) | 8.10e-02 (8.6e-03) | - | 100.00% | 733.66% | 29.72% | 29.68% | 48.85% | 471 |
| 5 | 16, 15, 18, 24, 15, 33, 44, 38, 37, 34 | P1, P2 | P2: 1.15e-02 (3.3e-03) | 6.74e-02 (9.3e-03) | - | 45.60% | 62.64% | 24.10% | 24.06% | 42.65% | 809 |
| 6 | 16, 19, 19, 22, 27, 10, 10, 10, 15, 10 | P6, P7, P8, P9, P10 | P9: 1.50e-02 (2.1e-03) | 7.49e-02 (8.2e-03) | - | 100.00% | 659.37% | 25.32% | 25.32% | 45.48% | 570 |
| 7 | 20, 17, 19, 19, 15, 37, 16, 14, 26, 19 | P4 | P4: 1.28e-02 (3.2e-03) | 4.38e-02 (8.7e-03) | - | 47.57% | 64.47% | 20.59% | 20.63% | 38.62% | 782 |
| 8 | 15, 16, 20, 22, 24, 11, 10, 10, 12, 10 | P5, P7, P8, P9, P10 | P7: 1.10e-02 (2.6e-03) | 5.77e-02 (7.9e-03) | - | 100.00% | 610.96% | 22.16% | 22.16% | 41.19% | 579 |
| 9 | 20, 16, 19, 27, 21, 15, 16, 30, 30, 14 | P2, P3, P5 | P3: 1.12e-02 (2.9e-03) | 4.17e-02 (8.3e-03) | - | 46.92% | 63.87% | 17.97% | 17.91% | 34.84% | 736 |
| 10 | 15, 15, 27, 19, 27, 11, 10, 10, 10, 10 | P6, P8, P9 | P8: 1.12e-02 (2.2e-03) | 6.28e-02 (7.4e-03) | - | 100.00% | 575.43% | 19.45% | 19.43% | 36.95% | 702 |
| 11 | 17, 14, 14, 23, 23, 16, 15, 14, 23, 18 | none | P5: 8.99e-03 (3.0e-03) | 3.35e-02 (7.8e-03) | - | 46.75% | 63.71% | 15.43% | 15.52% | 30.76% | 690 |
| 12 | 16, 14, 15, 20, 18, 20, 10, 10, 10, 10 | P9 | P9: 5.81e-03 (1.7e-03) | 3.57e-02 (7.1e-03) | - | 100.00% | 539.60% | 16.89% | 16.99% | 32.71% | 643 |
| 13 | 15, 20, 15, 19, 15, 16, 17, 30, 19, 14 | none | P5: 6.59e-03 (2.9e-03) | 2.87e-02 (7.3e-03) | - | 46.61% | 63.59% | 13.30% | 13.39% | 27.37% | 886 |
| 14 | 16, 17, 19, 30, 21, 23, 10, 10, 10, 10 | P8 | P8: 7.34e-03 (1.9e-03) | 3.06e-02 (6.6e-03) | - | 100.09% | 458.75% | 14.40% | 14.57% | 28.39% | 974 |
| 15 | 14, 15, 15, 15, 19, 14, 32, 27, 22, 18 | none | P5: 5.25e-03 (2.6e-03) | 1.47e-02 (6.7e-03) | - | 44.42% | 61.51% | 11.06% | 11.25% | 23.27% | 959 |
| 16 | 15, 13, 20, 14, 15, 18, 10, 10, 10, 10 | P2, P6 | P6: 6.85e-03 (2.2e-03) | 1.63e-02 (6.1e-03) | - | 100.05% | 354.14% | 11.58% | 11.93% | 23.16% | 670 |
| 17 | 15, 14, 14, 16, 14, 15, 15, 23, 14, 10 | none | P6: 5.94e-03 (2.5e-03) | 8.82e-03 (6.0e-03) | - | 43.08% | 60.22% | 8.50% | 9.01% | 18.58% | 742 |
| 18 | 14, 14, 14, 16, 20, 17, 11, 10, 10, 10 | none | P1: 3.04e-03 (1.4e-03) | 1.64e-02 (5.3e-03) | - | 100.05% | 310.94% | 8.55% | 9.18% | 17.73% | 673 |
| 19 | 13, 17, 15, 18, 14, 24, 33, 18, 14, 10 | none | P4: 2.02e-03 (1.9e-03) | 3.82e-03 (5.1e-03) | - | 41.73% | 58.88% | 6.12% | 6.76% | 14.26% | 973 |
| 20 | 18, 17, 14, 16, 14, 16, 25, 10, 10, 10 | none | P6: 3.17e-03 (1.7e-03) | 5.30e-03 (4.7e-03) | - | 98.85% | 265.09% | 6.02% | 6.72% | 13.30% | 791 |
| 21 | 14, 15, 14, 14, 13, 15, 24, 18, 10, 10 | none | P7: 2.54e-03 (1.8e-03) | 4.15e-03 (4.5e-03) | - | 40.61% | 57.76% | 4.27% | 4.78% | 10.79% | 763 |
| 22 | 14, 14, 13, 25, 13, 20, 16, 10, 10, 10 | none | P5: 1.29e-03 (1.4e-03) | 1.73e-03 (4.0e-03) | - | 72.01% | 189.00% | 4.06% | 4.57% | 9.51% | 762 |
| 23 | 13, 13, 14, 13, 14, 15, 21, 13, 10, 10 | none | P3: 1.56e-03 (1.4e-03) | 4.24e-03 (3.7e-03) | - | 33.14% | 49.78% | 2.74% | 3.14% | 7.32% | 693 |
| 24 | 14, 12, 15, 16, 15, 17, 14, 10, 10, 10 | none | P5: 1.67e-03 (1.1e-03) | 1.96e-03 (3.2e-03) | - | 45.38% | 122.53% | 2.56% | 2.99% | 6.22% | 605 |
| 25 | 11, 13, 14, 12, 14, 16, 14, 17, 10, 10 | none | P7: 1.40e-03 (1.2e-03) | -2.39e-03 (2.8e-03) | - | 23.91% | 38.59% | 1.47% | 1.84% | 4.50% | 606 |
| 26 | 15, 13, 13, 15, 12, 14, 13, 10, 10, 10 | none | P3: 8.28e-04 (7.6e-04) | -3.72e-03 (2.5e-03) | - | 24.33% | 64.06% | 1.32% | 1.75% | 3.47% | 566 |
| 27 | 13, 15, 13, 13, 13, 16, 12, 10, 10, 10 | none | P3: 1.09e-03 (8.5e-04) | -4.47e-04 (2.1e-03) | - | 13.55% | 23.90% | 0.68% | 0.94% | 2.37% | 587 |
| 28 | 10, 13, 12, 13, 11, 14, 14, 10, 10, 10 | none | P2: 7.50e-04 (4.4e-04) | 4.10e-04 (1.6e-03) | - | 11.24% | 25.19% | 0.55% | 0.81% | 1.58% | 545 |
| 29 | 18, 11, 10, 12, 11, 14, 14, 10, 10, 10 | none | P7: 5.92e-04 (6.1e-04) | -6.59e-04 (1.4e-03) | - | 6.14% | 11.58% | 0.34% | 0.52% | 1.09% | 623 |
| 30 | 10, 14, 12, 12, 12, 11, 12, 10, 10, 10 | none | P3: 5.37e-04 (2.1e-04) | -1.13e-03 (1.1e-03) | - | 5.70% | 12.01% | 0.24% | 0.41% | 0.72% | 536 |
| 31 | 10, 11, 11, 12, 12, 12, 11, 10, 10, 10 | none | P3: 4.95e-04 (3.4e-04) | 9.42e-04 (9.0e-04) | - | 3.65% | 7.05% | 0.20% | 0.29% | 0.53% | 495 |
| 32 | 10, 13, 12, 11, 10, 12, 15, 10, 10, 10 | none | P6: 2.03e-04 (2.4e-04) | -4.54e-04 (7.5e-04) | - | 1.80% | 3.61% | 0.19% | 0.21% | 0.37% | 551 |
| 33 | 10, 10, 12, 10, 10, 14, 12, 10, 10, 10 | none | P2: 6.16e-04 (3.7e-04) | -6.98e-04 (6.7e-04) | - | 1.47% | 2.96% | 0.16% | 0.15% | 0.30% | 523 |
| 34 | 11, 13, 10, 13, 13, 11, 10, 10, 10, 10 | none | P7: 2.18e-04 (1.7e-04) | 2.97e-04 (5.2e-04) | - | 1.44% | 2.90% | 0.14% | 0.11% | 0.22% | 503 |
| 35 | 12, 10, 12, 10, 11, 12, 14, 10, 10, 10 | none | P6: 4.25e-05 (2.1e-04) | -4.07e-04 (4.7e-04) | - | 0.69% | 1.38% | 0.11% | 0.08% | 0.18% | 503 |
| 36 | 10, 10, 10, 14, 12, 10, 13, 10, 10, 10 | none | P1: 1.29e-04 (1.7e-04) | -5.36e-04 (4.6e-04) | - | 1.39% | 2.80% | 0.11% | 0.06% | 0.21% | 522 |
| 37 | 14, 10, 13, 10, 10, 12, 10, 10, 10, 10 | none | P5: 1.32e-04 (1.7e-04) | -1.85e-04 (3.5e-04) | - | 0.49% | 0.97% | 0.12% | 0.04% | 0.18% | 524 |
| 38 | 10, 10, 12, 10, 10, 10, 10, 10, 10, 10 | none | P2: 9.66e-05 (2.5e-07) | -8.35e-04 (5.2e-04) | - | 1.07% | 2.15% | 0.10% | 0.03% | 0.16% | 476 |
| 39 | 10, 10, 10, 10, 13, 10, 10, 10, 10, 10 | none | P8: -0.00e+00 (0.0e+00) | -7.04e-04 (4.2e-04) | - | 0.58% | 1.14% | 0.09% | 0.02% | 0.14% | 496 |
| 40 | 10, 10, 10, 13, 13, 10, 11, 10, 10, 10 | none | P6: 1.68e-04 (2.1e-04) | 1.85e-04 (3.9e-04) | - | 0.65% | 1.30% | 0.07% | 0.02% | 0.11% | 507 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.2714 -> -20.22; validation 0.2728 -> best -18.02 (kept step 450), 139 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.03971 | 0.0001532 |
| 2 | -17.96 -> -18.57 | -18.03 -> -18.11 | 150-450 | 25 | 0.01133 | -2.402e-05 |
| 3 | -18.01 -> -18.43 | -17.84 -> -17.93 | 50-400 | 27 | 0.04306 | 0.000389 |
| 4 | -18.05 -> -18.3 | -18.09 -> -18.2 | 100-350 | 29 | 0.01158 | 0.0001321 |
| 5 | -18.05 -> -18.6 | -18.12 -> -18.22 | 50-500 | 32 | 0.04201 | -7.644e-05 |
| 6 | -18.22 -> -18.68 | -18.13 -> -18.22 | 100-450 | 36 | 0.0103 | -5.637e-05 |
| 7 | -18.18 -> -18.7 | -18.07 -> -18.14 | 50-400 | 38 | 0.04071 | -0.0001122 |
| 8 | -18.26 -> -18.62 | -18.13 -> -18.21 | 50-450 | 43 | 0.0126 | -2.284e-05 |
| 9 | -18.17 -> -18.65 | -18.19 -> -18.26 | 0-350 | 44 | 0.03898 | -3.382e-05 |
| 10 | -18.25 -> -18.58 | -18.14 -> -18.2 | 0-250 | 48 | 0.01116 | -0.00016 |
| 11 | -18.24 -> -18.81 | -18.21 -> -18.25 | 0-250 | 53 | 0.04241 | 0.0002568 |
| 12 | -18.43 -> -18.72 | -18.26 -> -18.31 | 0-300 | 53 | 0.01467 | 9.813e-06 |
| 13 | -18.25 -> -18.68 | -18.32 -> -18.38 | 50-300 | 55 | 0.03688 | 8.401e-05 |
| 14 | -18.08 -> -18.63 | -18.28 -> -18.32 | 50-250 | 59 | 0.01931 | 0.0001429 |
| 15 | -18.4 -> -18.7 | -18.19 -> -18.23 | 0-250 | 55 | 0.0362 | -0.0001075 |
| 16 | -18.31 -> -18.55 | -18.31 -> -18.34 | 0-300 | 57 | 0.01691 | -3.427e-05 |
| 17 | -18.5 -> -18.69 | -18.35 -> -18.38 | 0-400 | 58 | 0.03204 | 5.244e-05 |
| 18 | -18.1 -> -18.74 | -18.36 -> -18.41 | 0-200 | 57 | 0.0211 | -9.367e-05 |
| 19 | -18.46 -> -18.71 | -18.35 -> -18.38 | 0-200 | 57 | 0.02999 | 7.257e-05 |
| 20 | -18.32 -> -18.61 | -18.33 -> -18.35 | 0-350 | 57 | 0.02095 | 7.545e-05 |
| 21 | -18.25 -> -18.81 | -18.4 -> -18.42 | 0-450 | 57 | 0.02933 | -0.0001192 |
| 22 | -18.09 -> -18.71 | -18.33 -> -18.35 | 0-150 | 56 | 0.02189 | 5.27e-05 |
| 23 | -18.26 -> -18.58 | -18.32 -> -18.34 | 0-250 | 57 | 0.03059 | -5.368e-06 |
| 24 | -18.25 -> -18.71 | -18.29 -> -18.31 | 0-300 | 57 | 0.02506 | 0.000109 |
| 25 | -18.31 -> -18.83 | -18.37 -> -18.41 | 50-400 | 57 | 0.02812 | -4.861e-05 |
| 26 | -18.45 -> -18.88 | -18.39 -> -18.41 | 0-200 | 57 | 0.02067 | 4.942e-05 |
| 27 | -18.37 -> -18.74 | -18.34 -> -18.36 | 0-200 | 56 | 0.02653 | 3.555e-05 |
| 28 | -18.31 -> -18.73 | -18.24 -> -18.26 | 0-300 | 55 | 0.02486 | -0.0001053 |
| 29 | -18.36 -> -18.63 | -18.33 -> -18.35 | 0-200 | 57 | 0.02601 | 3.41e-05 |
| 30 | -18.39 -> -18.73 | -18.41 -> -18.44 | 0-150 | 57 | 0.02588 | 4.811e-05 |
| 31 | -18.39 -> -18.8 | -18.35 -> -18.37 | 0-300 | 56 | 0.02551 | -6.988e-05 |
| 32 | -18.4 -> -18.75 | -18.48 -> -18.5 | 0-200 | 55 | 0.02403 | -1.012e-05 |
| 33 | -18.43 -> -18.6 | -18.37 -> -18.39 | 0-300 | 54 | 0.02647 | -5.414e-05 |
| 34 | -18.3 -> -18.66 | -18.32 -> -18.35 | 0-200 | 53 | 0.02552 | -1.685e-06 |
| 35 | -18.31 -> -18.83 | -18.26 -> -18.28 | 0-250 | 52 | 0.03 | 9.791e-06 |
| 36 | -18.44 -> -18.74 | -18.44 -> -18.45 | 0-200 | 53 | 0.02781 | 2.165e-05 |
| 37 | -18.38 -> -18.69 | -18.29 -> -18.33 | 0-400 | 55 | 0.02876 | 2.737e-05 |
| 38 | -18.27 -> -18.62 | -18.41 -> -18.43 | 0-300 | 53 | 0.02792 | -4.16e-05 |
| 39 | -18.33 -> -18.81 | -18.33 -> -18.35 | 0-300 | 55 | 0.02753 | -4.608e-06 |
| 40 | -18.43 -> -18.85 | -18.27 -> -18.29 | 50-200 | 55 | 0.02427 | 3.286e-05 |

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

## Final accuracy on held-out Nash-law states (24000 games, 64 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.07% | 100.0% |
| simultaneous_previous_round | 0.10% | 100.0% |
| simultaneous_last_best_responses | 0.11% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.05% | 0.0% | 0.11% | 0.0% | 0.06% | 0.0% |
| 2 | 0.8247 | 0.08% | 0.0% | 0.08% | 0.0% | 0.07% | 0.0% |
| 3 | 0.6747 | 0.08% | 0.0% | 0.06% | 0.0% | 0.11% | 0.0% |
| 4 | 0.5248 | 0.03% | 0.0% | 0.07% | 0.0% | 0.13% | 0.0% |
| 5 | 0.3748 | 0.04% | 0.0% | 0.07% | 0.0% | 0.05% | 0.0% |
| 6 | 0.2249 | 0.03% | 0.0% | 0.21% | 0.0% | 0.27% | 0.0% |
| 7 | 0.0750 | 0.72% | 0.0% | 0.64% | 0.0% | 1.20% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.07% | 100.0% |
| simultaneous_previous_round | 0.10% | 100.0% |
| simultaneous_last_best_responses | 0.11% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.05% | 0.0% | 0.11% | 0.0% | 0.05% | 0.0% |
| 2 | 0.8247 | 0.08% | 0.0% | 0.08% | 0.0% | 0.07% | 0.0% |
| 3 | 0.6747 | 0.08% | 0.0% | 0.06% | 0.0% | 0.11% | 0.0% |
| 4 | 0.5248 | 0.03% | 0.0% | 0.07% | 0.0% | 0.13% | 0.0% |
| 5 | 0.3748 | 0.04% | 0.0% | 0.07% | 0.0% | 0.05% | 0.0% |
| 6 | 0.2249 | 0.03% | 0.0% | 0.21% | 0.0% | 0.27% | 0.0% |
| 7 | 0.0750 | 0.72% | 0.0% | 0.64% | 0.0% | 1.19% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | -7.51e-05 [-2.4e-04, 9.3e-05] |
| 1 | 14 | 128 | -7.68e-05 [-2.5e-04, 9.2e-05] |
| 2 | 10 | 64 | -8.74e-05 [-1.7e-04, -5.8e-06] |
| 2 | 10 | 128 | -8.62e-05 [-1.7e-04, -4.6e-06] |
| 3 | 10 | 64 | 8.23e-05 [-2.5e-04, 4.1e-04] |
| 3 | 10 | 128 | 7.19e-05 [-2.6e-04, 4.0e-04] |
| 4 | 13 | 64 | 3.93e-06 [-7.8e-05, 8.6e-05] |
| 4 | 13 | 128 | 5.21e-06 [-7.6e-05, 8.7e-05] |
| 5 | 10 | 64 | 3.39e-05 [-1.8e-04, 2.5e-04] |
| 5 | 10 | 128 | 2.99e-05 [-1.9e-04, 2.5e-04] |
| 6 | 11 | 64 | 9.14e-05 [-5.0e-05, 2.3e-04] |
| 6 | 11 | 128 | 9.31e-05 [-4.8e-05, 2.3e-04] |
| 7 | 10 | 64 | 7.51e-05 [-2.5e-05, 1.8e-04] |
| 7 | 10 | 128 | 7.67e-05 [-2.3e-05, 1.8e-04] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


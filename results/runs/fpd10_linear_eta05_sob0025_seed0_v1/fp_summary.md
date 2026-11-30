# Damped simultaneous fictitious play (linear, 10 players, eta = 0.5, Sobolev critic beta = 0.025)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic Tullock Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (2048 fresh games, 500 steps) and frozen during the search. Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 23, 22, 29, 21, 20, 20, 24, 20, 22, 20 | P1, P2, P3 | P1: 2.64e-02 (4.2e-03) | 6.90e-02 (8.6e-03) | - | 48.30% | 65.14% | 48.72% | 48.76% | 42.47% | 3489 |
| 2 | 17, 19, 18, 24, 24, 29, 10, 10, 10, 10 | P8, P9, P10 | P10: 2.21e-02 (2.7e-03) | 8.01e-02 (8.2e-03) | - | 100.00% | 760.43% | 39.02% | 39.08% | 45.94% | 628 |
| 3 | 16, 15, 17, 18, 17, 24, 34, 14, 32, 21 | P1 | P1: 1.12e-02 (3.4e-03) | 5.86e-02 (9.3e-03) | - | 40.43% | 57.58% | 30.33% | 30.18% | 45.35% | 778 |
| 4 | 16, 17, 15, 21, 30, 10, 10, 10, 13, 10 | P5, P6, P7, P8, P9, P10 | P8: 1.31e-02 (2.6e-03) | 8.08e-02 (8.6e-03) | - | 100.00% | 774.84% | 29.80% | 29.68% | 48.98% | 576 |
| 5 | 15, 15, 18, 27, 19, 35, 17, 36, 27, 35 | P1, P2 | P2: 1.14e-02 (3.3e-03) | 6.83e-02 (9.4e-03) | - | 46.44% | 63.43% | 24.28% | 24.06% | 43.14% | 999 |
| 6 | 21, 20, 18, 19, 30, 10, 10, 10, 15, 11 | P6, P7, P8, P9, P10 | P9: 1.43e-02 (2.1e-03) | 7.47e-02 (8.3e-03) | - | 100.00% | 721.98% | 25.58% | 25.32% | 46.11% | 846 |
| 7 | 16, 16, 20, 19, 15, 22, 14, 14, 30, 17 | P4 | P4: 1.12e-02 (3.2e-03) | 3.91e-02 (8.7e-03) | - | 46.62% | 63.60% | 20.77% | 20.63% | 38.92% | 800 |
| 8 | 16, 17, 20, 19, 17, 11, 10, 18, 11, 10 | P5, P7, P8, P9, P10 | P7: 1.13e-02 (2.6e-03) | 5.90e-02 (7.9e-03) | - | 100.00% | 610.08% | 22.30% | 22.16% | 41.38% | 762 |
| 9 | 18, 16, 19, 19, 23, 34, 18, 24, 14, 14 | P2, P3 | P3: 1.19e-02 (2.9e-03) | 4.30e-02 (8.3e-03) | - | 47.09% | 64.03% | 17.96% | 17.91% | 34.75% | 1295 |
| 10 | 14, 15, 30, 16, 16, 11, 10, 10, 12, 10 | P6, P8, P9 | P8: 1.09e-02 (2.2e-03) | 6.30e-02 (7.4e-03) | - | 100.00% | 576.55% | 19.49% | 19.43% | 36.97% | 1225 |
| 11 | 17, 14, 18, 16, 29, 25, 28, 15, 15, 18 | none | P5: 8.40e-03 (3.0e-03) | 3.22e-02 (7.8e-03) | - | 46.65% | 63.63% | 15.60% | 15.52% | 31.01% | 1158 |
| 12 | 17, 14, 18, 22, 18, 16, 10, 10, 10, 10 | P9 | P9: 5.87e-03 (1.8e-03) | 3.42e-02 (7.2e-03) | - | 100.00% | 540.36% | 17.09% | 16.99% | 33.04% | 941 |
| 13 | 15, 19, 18, 20, 14, 17, 17, 25, 25, 13 | none | P5: 7.11e-03 (2.9e-03) | 3.01e-02 (7.4e-03) | - | 46.98% | 63.93% | 13.38% | 13.39% | 27.60% | 1295 |
| 14 | 15, 16, 15, 17, 21, 17, 10, 10, 10, 10 | P7, P8 | P8: 8.63e-03 (1.9e-03) | 3.32e-02 (6.7e-03) | - | 100.09% | 465.64% | 14.52% | 14.57% | 28.67% | 1094 |
| 15 | 14, 16, 16, 16, 33, 16, 15, 20, 23, 13 | none | P5: 5.32e-03 (2.6e-03) | 1.42e-02 (6.7e-03) | - | 44.37% | 61.46% | 11.25% | 11.25% | 23.58% | 1340 |
| 16 | 15, 13, 16, 17, 26, 15, 10, 10, 10, 10 | P2 | P2: 6.38e-03 (1.7e-03) | 1.12e-02 (6.2e-03) | - | 100.05% | 354.67% | 11.90% | 11.93% | 23.78% | 1173 |
| 17 | 15, 14, 16, 16, 15, 19, 26, 15, 14, 10 | none | P6: 6.42e-03 (2.5e-03) | 8.72e-03 (6.1e-03) | - | 43.82% | 60.93% | 8.97% | 9.01% | 19.46% | 1153 |
| 18 | 13, 16, 15, 17, 17, 16, 10, 10, 10, 10 | none | P7: 4.08e-03 (2.1e-03) | 2.27e-02 (5.4e-03) | - | 100.06% | 315.52% | 9.09% | 9.18% | 18.73% | 811 |
| 19 | 13, 15, 14, 15, 15, 18, 26, 19, 13, 10 | none | P6: 2.62e-03 (2.2e-03) | 5.89e-03 (5.3e-03) | - | 41.44% | 58.59% | 6.38% | 6.76% | 14.84% | 1103 |
| 20 | 20, 17, 15, 16, 18, 17, 13, 10, 10, 10 | none | P6: 3.13e-03 (1.8e-03) | 4.89e-03 (4.8e-03) | - | 100.05% | 269.30% | 6.40% | 6.72% | 14.03% | 944 |
| 21 | 14, 15, 16, 17, 16, 14, 15, 13, 10, 10 | none | P1: 1.72e-03 (1.4e-03) | 1.64e-03 (4.5e-03) | - | 41.25% | 58.40% | 4.38% | 4.78% | 11.09% | 1000 |
| 22 | 14, 15, 14, 18, 13, 15, 16, 10, 10, 10 | P9 | P5: 1.54e-03 (1.4e-03) | -7.46e-04 (4.1e-03) | - | 71.56% | 191.07% | 4.16% | 4.57% | 9.60% | 978 |
| 23 | 12, 13, 15, 14, 17, 16, 21, 15, 10, 10 | none | P4: 1.50e-03 (1.4e-03) | 4.29e-03 (3.7e-03) | - | 31.50% | 47.91% | 2.70% | 3.14% | 7.22% | 987 |
| 24 | 14, 16, 14, 14, 13, 17, 15, 10, 10, 10 | none | P5: 1.06e-03 (1.1e-03) | -1.22e-03 (3.3e-03) | - | 45.04% | 121.04% | 2.52% | 2.99% | 6.07% | 894 |
| 25 | 11, 15, 13, 13, 13, 15, 16, 16, 10, 10 | none | P7: 1.96e-03 (1.3e-03) | -1.27e-03 (2.8e-03) | - | 24.17% | 38.94% | 1.42% | 1.84% | 4.44% | 877 |
| 26 | 14, 19, 17, 16, 16, 16, 14, 10, 10, 10 | none | P5: 6.17e-04 (8.7e-04) | -2.94e-03 (2.5e-03) | - | 25.30% | 67.41% | 1.31% | 1.75% | 3.50% | 989 |
| 27 | 13, 14, 14, 11, 14, 16, 12, 10, 10, 10 | none | P7: 5.12e-04 (8.4e-04) | -2.23e-03 (2.1e-03) | - | 12.58% | 22.37% | 0.66% | 0.94% | 2.42% | 856 |
| 28 | 10, 11, 13, 15, 14, 14, 15, 10, 10, 10 | none | P2: 1.00e-03 (4.2e-04) | 1.91e-04 (1.7e-03) | - | 12.81% | 29.28% | 0.58% | 0.81% | 1.72% | 826 |
| 29 | 18, 13, 13, 13, 12, 14, 13, 10, 10, 10 | none | P7: 7.26e-04 (7.0e-04) | -2.14e-03 (1.4e-03) | - | 8.08% | 14.95% | 0.37% | 0.52% | 1.24% | 909 |
| 30 | 10, 13, 11, 11, 12, 18, 12, 10, 10, 10 | none | P6: 4.99e-04 (4.6e-04) | -1.01e-03 (1.2e-03) | - | 6.02% | 12.77% | 0.27% | 0.41% | 0.85% | 835 |
| 31 | 10, 11, 11, 10, 12, 14, 11, 10, 10, 10 | none | P7: 7.43e-04 (5.2e-04) | 1.44e-03 (1.1e-03) | - | 3.71% | 7.16% | 0.26% | 0.29% | 0.73% | 771 |
| 32 | 10, 10, 11, 11, 12, 14, 11, 10, 10, 10 | none | P7: 4.08e-04 (3.0e-04) | -4.64e-04 (9.1e-04) | - | 2.96% | 6.07% | 0.18% | 0.21% | 0.46% | 677 |
| 33 | 10, 11, 10, 11, 11, 10, 10, 10, 10, 10 | none | P2: 5.92e-04 (3.9e-04) | 9.04e-04 (7.1e-04) | - | 1.19% | 2.36% | 0.17% | 0.15% | 0.27% | 662 |
| 34 | 13, 10, 10, 10, 11, 12, 13, 10, 10, 10 | none | P7: 1.66e-04 (2.1e-04) | -8.34e-04 (5.2e-04) | - | 1.27% | 2.54% | 0.18% | 0.11% | 0.27% | 721 |
| 35 | 10, 10, 10, 13, 11, 11, 12, 10, 10, 10 | none | P2: 8.44e-05 (1.2e-04) | -6.28e-04 (4.9e-04) | - | 1.47% | 2.99% | 0.16% | 0.08% | 0.24% | 672 |
| 36 | 10, 14, 11, 10, 12, 11, 11, 10, 10, 10 | none | P6: 1.60e-04 (2.1e-04) | -1.05e-03 (5.6e-04) | - | 0.77% | 1.53% | 0.20% | 0.06% | 0.32% | 678 |
| 37 | 13, 10, 10, 11, 13, 17, 10, 10, 10, 10 | none | P6: 2.19e-04 (1.7e-04) | 2.11e-04 (3.9e-04) | - | 1.28% | 2.60% | 0.19% | 0.04% | 0.24% | 491 |
| 38 | 10, 10, 10, 10, 11, 11, 12, 10, 10, 10 | none | P6: 2.83e-04 (2.4e-04) | 5.63e-04 (4.9e-04) | - | 0.98% | 1.96% | 0.15% | 0.03% | 0.16% | 364 |
| 39 | 11, 10, 10, 10, 10, 10, 12, 10, 10, 10 | none | P3: 2.63e-04 (2.1e-04) | 4.33e-04 (3.2e-04) | - | 0.29% | 0.58% | 0.15% | 0.02% | 0.19% | 377 |
| 40 | 10, 12, 10, 10, 11, 14, 10, 10, 10, 10 | none | P5: 3.13e-04 (3.0e-04) | -1.49e-04 (4.0e-04) | - | 0.76% | 1.52% | 0.14% | 0.02% | 0.19% | 397 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.2714 -> -20.22, 185 s.

| Round | Score refit loss, first -> last (mean over players) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | 0.03542 | 4.946e-05 |
| 2 | -16.9 -> -22.46 | 28 | 0.01018 | -0.0001936 |
| 3 | -16.12 -> -22.67 | 29 | 0.04189 | -1.069e-06 |
| 4 | -15.68 -> -22.96 | 28 | 0.009157 | 8.138e-05 |
| 5 | -15.64 -> -23.15 | 29 | 0.0436 | -0.0002195 |
| 6 | -15.08 -> -23.38 | 30 | 0.0104 | 1.808e-05 |
| 7 | -15.04 -> -23.76 | 31 | 0.04249 | -1.884e-05 |
| 8 | -14.73 -> -24.17 | 34 | 0.01081 | -2.994e-05 |
| 9 | -14.8 -> -24.41 | 34 | 0.03842 | -6.173e-05 |
| 10 | -14.78 -> -25.45 | 35 | 0.01462 | -8.963e-05 |
| 11 | -14.38 -> -25.19 | 36 | 0.03886 | -0.0001722 |
| 12 | -14.28 -> -26.56 | 43 | 0.01645 | -1.35e-05 |
| 13 | -14.13 -> -26.81 | 41 | 0.03479 | 7.237e-05 |
| 14 | -13.68 -> -26.96 | 44 | 0.01621 | 4.737e-05 |
| 15 | -14.32 -> -27.56 | 42 | 0.04006 | -6.076e-05 |
| 16 | -13.74 -> -28.93 | 41 | 0.01636 | -4.587e-05 |
| 17 | -12.49 -> -29.89 | 39 | 0.03447 | 5.941e-05 |
| 18 | -13.09 -> -30.28 | 42 | 0.02186 | -2.481e-05 |
| 19 | -12.84 -> -31.23 | 43 | 0.03219 | 8.028e-05 |
| 20 | -13.3 -> -33.15 | 43 | 0.01939 | -4.042e-05 |
| 21 | -12.04 -> -33.46 | 42 | 0.03007 | -3.442e-05 |
| 22 | -11.89 -> -32.9 | 42 | 0.02087 | 0.0001099 |
| 23 | -12.15 -> -35.43 | 42 | 0.03069 | -6.602e-05 |
| 24 | -10.73 -> -35.08 | 42 | 0.02269 | 6.906e-05 |
| 25 | -12.17 -> -38.32 | 42 | 0.02457 | 6.674e-06 |
| 26 | -10.81 -> -37.87 | 39 | 0.02269 | 0.0001171 |
| 27 | -11.38 -> -37.38 | 41 | 0.02715 | 2.313e-05 |
| 28 | -10.88 -> -39.6 | 41 | 0.02208 | 4.205e-05 |
| 29 | -10.82 -> -44.93 | 40 | 0.025 | -6.615e-05 |
| 30 | -10.19 -> -43.78 | 41 | 0.02344 | -4.184e-05 |
| 31 | -7.205 -> -43.32 | 40 | 0.02551 | 0.0001021 |
| 32 | -8.922 -> -45.38 | 41 | 0.02698 | -1.397e-05 |
| 33 | -8.414 -> -46.6 | 39 | 0.02823 | 5.666e-05 |
| 34 | -7.959 -> -50.35 | 43 | 0.02646 | 6.566e-05 |
| 35 | -9.381 -> -50.87 | 44 | 0.02493 | 1.262e-05 |
| 36 | -6.461 -> -53.96 | 41 | 0.02503 | -1.902e-06 |
| 37 | -7.26 -> -52.51 | 22 | 0.0262 | -9.909e-06 |
| 38 | -6.086 -> -51.47 | 24 | 0.02492 | 1.895e-05 |
| 39 | -3.509 -> -51.73 | 24 | 0.02776 | 0.000106 |
| 40 | -5.473 -> -60.53 | 24 | 0.0239 | 2.404e-06 |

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
| simultaneous_final | 0.14% | 100.0% |
| simultaneous_previous_round | 0.15% | 100.0% |
| simultaneous_last_best_responses | 0.19% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.04% | 0.0% | 0.08% | 0.0% | 0.08% | 0.0% |
| 2 | 0.8247 | 0.02% | 0.0% | 0.04% | 0.0% | 0.06% | 0.0% |
| 3 | 0.6747 | 0.20% | 0.0% | 0.18% | 0.0% | 0.23% | 0.0% |
| 4 | 0.5248 | 0.12% | 0.0% | 0.02% | 0.0% | 0.25% | 0.0% |
| 5 | 0.3748 | 0.22% | 0.0% | 0.06% | 0.0% | 0.48% | 0.0% |
| 6 | 0.2249 | 0.06% | 0.0% | 0.10% | 0.0% | 0.18% | 0.0% |
| 7 | 0.0750 | 1.77% | 0.0% | 2.45% | 0.0% | 1.17% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.14% | 100.0% |
| simultaneous_previous_round | 0.15% | 100.0% |
| simultaneous_last_best_responses | 0.19% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.04% | 0.0% | 0.08% | 0.0% | 0.08% | 0.0% |
| 2 | 0.8247 | 0.02% | 0.0% | 0.03% | 0.0% | 0.06% | 0.0% |
| 3 | 0.6747 | 0.20% | 0.0% | 0.18% | 0.0% | 0.23% | 0.0% |
| 4 | 0.5248 | 0.12% | 0.0% | 0.02% | 0.0% | 0.25% | 0.0% |
| 5 | 0.3748 | 0.22% | 0.0% | 0.06% | 0.0% | 0.48% | 0.0% |
| 6 | 0.2249 | 0.06% | 0.0% | 0.10% | 0.0% | 0.18% | 0.0% |
| 7 | 0.0750 | 1.77% | 0.0% | 2.45% | 0.0% | 1.17% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | -2.93e-05 [-1.4e-04, 7.9e-05] |
| 1 | 14 | 128 | -3.03e-05 [-1.4e-04, 7.8e-05] |
| 2 | 10 | 64 | -1.82e-05 [-1.7e-04, 1.3e-04] |
| 2 | 10 | 128 | -1.57e-05 [-1.7e-04, 1.4e-04] |
| 3 | 10 | 64 | 1.22e-04 [-1.7e-04, 4.2e-04] |
| 3 | 10 | 128 | 1.13e-04 [-1.8e-04, 4.1e-04] |
| 4 | 13 | 64 | 1.09e-04 [-6.8e-05, 2.9e-04] |
| 4 | 13 | 128 | 1.12e-04 [-6.6e-05, 2.9e-04] |
| 5 | 10 | 64 | 2.87e-05 [-1.3e-04, 1.9e-04] |
| 5 | 10 | 128 | 2.63e-05 [-1.3e-04, 1.8e-04] |
| 6 | 11 | 64 | 4.15e-05 [-1.4e-04, 2.2e-04] |
| 6 | 11 | 128 | 4.44e-05 [-1.3e-04, 2.2e-04] |
| 7 | 10 | 64 | -9.26e-05 [-1.8e-04, -1.2e-06] |
| 7 | 10 | 128 | -9.05e-05 [-1.8e-04, 8.0e-07] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


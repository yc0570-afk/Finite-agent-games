# Damped simultaneous fictitious play (linear, 10 players, eta = 0.5, Sobolev critic beta = 0.1, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic Tullock Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: Sobolev, beta = 0.1: MSE + beta x the residual Sobolev term in physical coordinates in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 22, 23, 20, 20, 20, 20, 20, 20, 20, 20 | P1, P2, P3 | P1: 2.66e-02 (4.2e-03) | 6.91e-02 (8.6e-03) | - | 48.24% | 65.08% | 48.71% | 48.76% | 42.50% | 1603 |
| 2 | 16, 18, 14, 16, 16, 21, 10, 10, 10, 11 | P8, P9, P10 | P10: 2.21e-02 (2.7e-03) | 7.91e-02 (8.2e-03) | - | 100.00% | 762.10% | 39.03% | 39.08% | 46.01% | 243 |
| 3 | 16, 15, 16, 20, 16, 16, 41, 15, 40, 15 | P1 | P1: 1.12e-02 (3.5e-03) | 5.85e-02 (9.3e-03) | - | 40.38% | 57.53% | 30.13% | 30.18% | 45.12% | 483 |
| 4 | 15, 17, 18, 17, 35, 10, 10, 10, 10, 10 | P5, P6, P7, P8, P9, P10 | P8: 1.30e-02 (2.6e-03) | 7.99e-02 (8.5e-03) | - | 100.00% | 720.45% | 29.58% | 29.68% | 48.67% | 440 |
| 5 | 16, 14, 19, 27, 15, 32, 15, 39, 30, 13 | P1, P2 | P1: 1.10e-02 (3.1e-03) | 6.85e-02 (9.3e-03) | - | 45.99% | 63.00% | 24.02% | 24.06% | 42.63% | 549 |
| 6 | 16, 20, 20, 26, 36, 10, 10, 10, 18, 10 | P6, P7, P8, P9, P10 | P9: 1.43e-02 (2.1e-03) | 7.47e-02 (8.2e-03) | - | 100.00% | 663.91% | 25.30% | 25.32% | 45.59% | 544 |
| 7 | 19, 17, 17, 22, 16, 35, 21, 35, 26, 22 | P4 | P4: 1.28e-02 (3.2e-03) | 4.25e-02 (8.7e-03) | - | 46.72% | 63.68% | 20.71% | 20.63% | 38.80% | 596 |
| 8 | 15, 17, 15, 24, 22, 11, 10, 10, 11, 11 | P5, P7, P8, P9, P10 | P7: 1.09e-02 (2.6e-03) | 6.16e-02 (7.8e-03) | - | 100.00% | 605.43% | 22.22% | 22.16% | 41.22% | 486 |
| 9 | 21, 16, 24, 26, 19, 17, 32, 35, 23, 26 | P2, P3, P5 | P3: 1.21e-02 (2.9e-03) | 4.08e-02 (8.3e-03) | - | 47.18% | 64.11% | 18.19% | 17.91% | 35.14% | 698 |
| 10 | 19, 15, 24, 19, 16, 11, 10, 10, 13, 10 | P6, P8, P9 | P8: 1.14e-02 (2.2e-03) | 6.47e-02 (7.4e-03) | - | 100.00% | 573.02% | 19.72% | 19.43% | 37.39% | 499 |
| 11 | 15, 14, 16, 18, 28, 28, 18, 31, 14, 20 | P5 | P5: 9.64e-03 (3.1e-03) | 3.58e-02 (7.8e-03) | - | 47.17% | 64.11% | 15.73% | 15.52% | 31.24% | 731 |
| 12 | 17, 13, 35, 17, 18, 14, 10, 10, 12, 10 | P9 | P9: 6.30e-03 (1.8e-03) | 3.77e-02 (7.2e-03) | - | 100.00% | 542.33% | 17.18% | 16.99% | 33.18% | 816 |
| 13 | 16, 20, 21, 17, 15, 15, 29, 29, 23, 13 | none | P5: 7.61e-03 (2.9e-03) | 3.28e-02 (7.4e-03) | - | 46.81% | 63.77% | 13.33% | 13.39% | 27.40% | 805 |
| 14 | 15, 17, 15, 18, 18, 17, 10, 10, 11, 10 | P8 | P8: 7.38e-03 (2.0e-03) | 3.04e-02 (6.6e-03) | - | 100.09% | 460.14% | 14.37% | 14.57% | 28.27% | 621 |
| 15 | 13, 15, 15, 20, 14, 14, 22, 18, 21, 13 | none | P5: 5.28e-03 (2.6e-03) | 1.54e-02 (6.6e-03) | - | 45.33% | 62.38% | 11.06% | 11.25% | 23.20% | 653 |
| 16 | 14, 13, 16, 20, 22, 25, 10, 10, 10, 10 | P2 | P6: 6.73e-03 (2.3e-03) | 1.69e-02 (6.1e-03) | - | 100.06% | 358.46% | 11.59% | 11.93% | 23.19% | 698 |
| 17 | 14, 14, 16, 16, 14, 17, 26, 19, 11, 10 | none | P6: 6.18e-03 (2.5e-03) | 1.08e-02 (6.0e-03) | - | 42.21% | 59.36% | 8.49% | 9.01% | 18.61% | 632 |
| 18 | 14, 14, 15, 16, 20, 17, 11, 10, 10, 10 | none | P3: 3.31e-03 (1.7e-03) | 1.50e-02 (5.4e-03) | - | 100.05% | 310.06% | 8.59% | 9.18% | 17.81% | 607 |
| 19 | 13, 16, 14, 20, 15, 17, 22, 26, 24, 10 | none | P6: 2.07e-03 (2.2e-03) | 1.88e-03 (5.1e-03) | - | 40.43% | 57.58% | 6.21% | 6.76% | 14.34% | 646 |
| 20 | 20, 18, 15, 15, 14, 16, 14, 10, 10, 10 | none | P7: 2.97e-03 (2.0e-03) | 3.05e-03 (4.8e-03) | - | 100.06% | 260.15% | 6.13% | 6.72% | 13.43% | 612 |
| 21 | 14, 15, 16, 15, 13, 14, 28, 13, 10, 10 | none | P2: 1.74e-03 (1.5e-03) | 3.71e-03 (4.4e-03) | - | 40.77% | 57.93% | 4.10% | 4.78% | 10.50% | 745 |
| 22 | 13, 14, 14, 15, 13, 21, 19, 10, 10, 10 | P9 | P9: 1.06e-03 (2.4e-04) | 1.44e-03 (3.9e-03) | - | 68.84% | 178.97% | 3.92% | 4.57% | 9.11% | 579 |
| 23 | 13, 14, 15, 14, 14, 16, 24, 13, 10, 10 | none | P4: 1.41e-03 (1.4e-03) | 4.09e-03 (3.6e-03) | - | 32.97% | 49.59% | 2.54% | 3.14% | 6.92% | 685 |
| 24 | 13, 13, 14, 14, 15, 17, 15, 10, 10, 10 | none | P5: 1.24e-03 (1.1e-03) | -1.06e-04 (3.2e-03) | - | 42.15% | 115.01% | 2.38% | 2.99% | 5.81% | 547 |
| 25 | 11, 13, 13, 14, 14, 16, 13, 12, 10, 10 | none | P7: 1.53e-03 (1.2e-03) | -1.85e-03 (2.8e-03) | - | 23.14% | 37.58% | 1.34% | 1.84% | 4.23% | 522 |
| 26 | 12, 13, 17, 19, 12, 13, 15, 10, 10, 10 | none | P5: 6.09e-04 (8.1e-04) | -3.23e-03 (2.4e-03) | - | 22.84% | 59.01% | 1.19% | 1.75% | 3.21% | 578 |
| 27 | 11, 13, 13, 20, 13, 16, 19, 10, 10, 10 | none | P7: 7.71e-04 (8.7e-04) | -1.49e-03 (2.0e-03) | - | 12.75% | 22.63% | 0.67% | 0.94% | 2.27% | 596 |
| 28 | 12, 14, 13, 14, 11, 13, 17, 10, 10, 10 | none | P2: 8.00e-04 (4.4e-04) | -1.49e-04 (1.6e-03) | - | 10.13% | 22.46% | 0.56% | 0.81% | 1.59% | 540 |
| 29 | 11, 10, 14, 12, 11, 14, 12, 10, 10, 10 | none | P4: 5.70e-04 (6.0e-04) | -8.97e-04 (1.3e-03) | - | 4.64% | 8.88% | 0.32% | 0.52% | 1.04% | 488 |
| 30 | 13, 14, 11, 11, 15, 11, 11, 10, 10, 10 | none | P3: 5.03e-04 (2.1e-04) | -9.27e-04 (1.1e-03) | - | 4.72% | 9.87% | 0.22% | 0.41% | 0.62% | 481 |
| 31 | 10, 11, 11, 11, 11, 13, 11, 10, 10, 10 | none | P7: 7.08e-04 (4.0e-04) | 6.37e-04 (8.5e-04) | - | 2.10% | 4.13% | 0.20% | 0.29% | 0.51% | 462 |
| 32 | 10, 13, 10, 11, 12, 11, 10, 10, 10, 10 | none | P3: 3.75e-04 (1.7e-04) | -5.08e-04 (7.4e-04) | - | 1.96% | 3.97% | 0.17% | 0.21% | 0.35% | 473 |
| 33 | 10, 10, 10, 13, 14, 10, 11, 10, 10, 10 | none | P2: 1.62e-04 (3.0e-04) | -3.74e-04 (6.3e-04) | - | 1.98% | 3.89% | 0.19% | 0.15% | 0.35% | 495 |
| 34 | 10, 13, 10, 11, 10, 12, 11, 10, 10, 10 | none | P4: 1.66e-04 (2.1e-04) | -6.63e-04 (7.1e-04) | - | 1.97% | 4.00% | 0.15% | 0.11% | 0.28% | 469 |
| 35 | 10, 10, 10, 13, 12, 10, 10, 10, 10, 10 | none | P7: 1.19e-04 (2.7e-04) | -4.15e-04 (5.2e-04) | - | 1.23% | 2.42% | 0.13% | 0.08% | 0.22% | 463 |
| 36 | 12, 10, 13, 12, 10, 12, 10, 10, 10, 10 | none | P6: 1.02e-04 (1.7e-04) | -1.52e-05 (4.7e-04) | - | 0.31% | 0.61% | 0.16% | 0.06% | 0.24% | 453 |
| 37 | 13, 10, 12, 11, 15, 12, 10, 10, 10, 10 | none | P4: 2.55e-04 (1.7e-04) | 2.73e-04 (4.4e-04) | - | 1.01% | 1.99% | 0.16% | 0.04% | 0.20% | 510 |
| 38 | 14, 10, 13, 13, 10, 10, 11, 10, 10, 10 | none | P7: 3.06e-04 (1.2e-04) | 3.37e-04 (3.0e-04) | - | 1.06% | 2.14% | 0.12% | 0.03% | 0.10% | 486 |
| 39 | 10, 10, 10, 11, 10, 12, 10, 10, 10, 10 | none | P1: 2.38e-04 (1.2e-04) | -4.12e-04 (4.6e-04) | - | 0.51% | 1.03% | 0.16% | 0.02% | 0.24% | 458 |
| 40 | 10, 10, 10, 10, 17, 10, 12, 10, 10, 10 | none | P2: 1.35e-04 (1.7e-04) | 1.42e-04 (5.5e-04) | - | 0.74% | 1.47% | 0.14% | 0.02% | 0.25% | 544 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.2714 -> -20.22; validation 0.2728 -> best -18.02 (kept step 450), 124 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.0391 | 0.0003686 |
| 2 | -17.97 -> -18.57 | -18.03 -> -18.11 | 150-450 | 26 | 0.01041 | 3.335e-05 |
| 3 | -18.01 -> -18.43 | -17.84 -> -17.93 | 50-400 | 29 | 0.04363 | 0.0006158 |
| 4 | -18.05 -> -18.3 | -18.09 -> -18.2 | 100-350 | 32 | 0.01087 | 9.793e-05 |
| 5 | -18.04 -> -18.6 | -18.13 -> -18.23 | 50-500 | 36 | 0.04639 | 0.0002279 |
| 6 | -18.23 -> -18.68 | -18.14 -> -18.22 | 100-450 | 40 | 0.009854 | -5.223e-05 |
| 7 | -18.18 -> -18.7 | -18.08 -> -18.14 | 50-400 | 44 | 0.04616 | 5.395e-05 |
| 8 | -18.27 -> -18.61 | -18.14 -> -18.21 | 50-350 | 47 | 0.01324 | -2.533e-05 |
| 9 | -18.17 -> -18.65 | -18.19 -> -18.26 | 0-350 | 51 | 0.03993 | 0.0001757 |
| 10 | -18.25 -> -18.58 | -18.14 -> -18.2 | 0-300 | 56 | 0.01219 | -1.17e-05 |
| 11 | -18.24 -> -18.81 | -18.21 -> -18.26 | 0-250 | 59 | 0.03792 | -0.0001018 |
| 12 | -18.42 -> -18.72 | -18.26 -> -18.31 | 50-300 | 60 | 0.01481 | 3.733e-05 |
| 13 | -18.27 -> -18.69 | -18.31 -> -18.37 | 50-300 | 67 | 0.03617 | 4.344e-05 |
| 14 | -18.1 -> -18.63 | -18.29 -> -18.33 | 50-250 | 72 | 0.01755 | 5.801e-05 |
| 15 | -18.41 -> -18.7 | -18.2 -> -18.24 | 0-250 | 66 | 0.03769 | -6.284e-05 |
| 16 | -18.31 -> -18.55 | -18.31 -> -18.34 | 0-300 | 68 | 0.01651 | -4.721e-05 |
| 17 | -18.5 -> -18.69 | -18.34 -> -18.38 | 50-400 | 67 | 0.03438 | 7.623e-05 |
| 18 | -18.09 -> -18.73 | -18.35 -> -18.4 | 0-200 | 66 | 0.02067 | -1.262e-05 |
| 19 | -18.45 -> -18.71 | -18.35 -> -18.39 | 0-300 | 64 | 0.03145 | 1.743e-05 |
| 20 | -18.31 -> -18.61 | -18.33 -> -18.35 | 0-150 | 69 | 0.02018 | -4.203e-06 |
| 21 | -18.25 -> -18.81 | -18.4 -> -18.42 | 0-450 | 66 | 0.03122 | -1.086e-05 |
| 22 | -18.09 -> -18.72 | -18.33 -> -18.35 | 0-150 | 66 | 0.02141 | 4.7e-05 |
| 23 | -18.27 -> -18.58 | -18.32 -> -18.34 | 0-250 | 67 | 0.03167 | -2.816e-05 |
| 24 | -18.25 -> -18.73 | -18.28 -> -18.31 | 0-300 | 64 | 0.02486 | 4.349e-06 |
| 25 | -18.32 -> -18.82 | -18.37 -> -18.42 | 50-400 | 65 | 0.02706 | -0.0001297 |
| 26 | -18.45 -> -18.88 | -18.39 -> -18.41 | 0-200 | 65 | 0.02442 | -7.79e-05 |
| 27 | -18.37 -> -18.74 | -18.34 -> -18.37 | 0-200 | 65 | 0.02725 | 6.614e-05 |
| 28 | -18.32 -> -18.74 | -18.24 -> -18.26 | 0-300 | 66 | 0.02513 | -5.375e-05 |
| 29 | -18.35 -> -18.63 | -18.33 -> -18.35 | 0-200 | 63 | 0.0252 | -2.602e-06 |
| 30 | -18.38 -> -18.73 | -18.41 -> -18.44 | 0-150 | 65 | 0.02363 | -3.493e-05 |
| 31 | -18.39 -> -18.8 | -18.35 -> -18.38 | 0-300 | 65 | 0.0231 | 7.128e-06 |
| 32 | -18.4 -> -18.75 | -18.48 -> -18.5 | 0-200 | 68 | 0.0247 | -5.882e-05 |
| 33 | -18.42 -> -18.6 | -18.37 -> -18.39 | 0-300 | 66 | 0.02641 | -4.554e-06 |
| 34 | -18.3 -> -18.66 | -18.32 -> -18.35 | 0-200 | 67 | 0.02425 | -6.872e-05 |
| 35 | -18.32 -> -18.83 | -18.26 -> -18.27 | 0-250 | 67 | 0.02865 | 3.491e-05 |
| 36 | -18.45 -> -18.74 | -18.44 -> -18.45 | 0-200 | 68 | 0.02604 | 7.875e-05 |
| 37 | -18.38 -> -18.69 | -18.3 -> -18.33 | 0-400 | 66 | 0.02818 | 6.89e-05 |
| 38 | -18.27 -> -18.62 | -18.41 -> -18.43 | 0-300 | 70 | 0.02817 | 4.38e-06 |
| 39 | -18.33 -> -18.81 | -18.34 -> -18.36 | 0-300 | 66 | 0.02731 | 3.564e-05 |
| 40 | -18.43 -> -18.84 | -18.27 -> -18.3 | 0-200 | 66 | 0.02425 | -1.294e-05 |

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
| simultaneous_previous_round | 0.16% | 100.0% |
| simultaneous_last_best_responses | 0.25% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.08% | 0.0% | 0.22% | 0.0% | 0.08% | 0.0% |
| 2 | 0.8247 | 0.06% | 0.0% | 0.10% | 0.0% | 0.03% | 0.0% |
| 3 | 0.6747 | 0.09% | 0.0% | 0.04% | 0.0% | 0.14% | 0.0% |
| 4 | 0.5248 | 0.20% | 0.0% | 0.02% | 0.0% | 0.42% | 0.0% |
| 5 | 0.3748 | 0.31% | 0.0% | 0.04% | 0.0% | 0.65% | 0.0% |
| 6 | 0.2249 | 0.12% | 0.0% | 0.24% | 0.0% | 0.46% | 0.0% |
| 7 | 0.0750 | 1.43% | 0.0% | 1.27% | 0.0% | 1.89% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.14% | 100.0% |
| simultaneous_previous_round | 0.16% | 100.0% |
| simultaneous_last_best_responses | 0.25% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.08% | 0.0% | 0.21% | 0.0% | 0.08% | 0.0% |
| 2 | 0.8247 | 0.06% | 0.0% | 0.10% | 0.0% | 0.03% | 0.0% |
| 3 | 0.6747 | 0.09% | 0.0% | 0.04% | 0.0% | 0.14% | 0.0% |
| 4 | 0.5248 | 0.20% | 0.0% | 0.02% | 0.0% | 0.42% | 0.0% |
| 5 | 0.3748 | 0.31% | 0.0% | 0.04% | 0.0% | 0.65% | 0.0% |
| 6 | 0.2249 | 0.12% | 0.0% | 0.24% | 0.0% | 0.46% | 0.0% |
| 7 | 0.0750 | 1.42% | 0.0% | 1.27% | 0.0% | 1.88% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | -4.72e-05 [-1.8e-04, 8.8e-05] |
| 1 | 14 | 128 | -4.79e-05 [-1.8e-04, 8.7e-05] |
| 2 | 10 | 64 | 1.33e-04 [-4.5e-05, 3.1e-04] |
| 2 | 10 | 128 | 1.35e-04 [-4.3e-05, 3.1e-04] |
| 3 | 10 | 64 | 1.25e-04 [-1.7e-04, 4.2e-04] |
| 3 | 10 | 128 | 1.16e-04 [-1.8e-04, 4.2e-04] |
| 4 | 12 | 64 | -1.25e-05 [-1.7e-04, 1.5e-04] |
| 4 | 12 | 128 | -9.17e-06 [-1.7e-04, 1.5e-04] |
| 5 | 10 | 64 | -4.53e-05 [-1.9e-04, 1.0e-04] |
| 5 | 10 | 128 | -4.60e-05 [-1.9e-04, 1.0e-04] |
| 6 | 11 | 64 | 8.47e-05 [-1.3e-04, 3.0e-04] |
| 6 | 11 | 128 | 8.89e-05 [-1.3e-04, 3.0e-04] |
| 7 | 10 | 64 | 2.12e-04 [-4.9e-05, 4.7e-04] |
| 7 | 10 | 128 | 2.16e-04 [-4.5e-05, 4.8e-04] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


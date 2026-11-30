# Damped simultaneous fictitious play (crra, 10 players, eta = 0.5, Sobolev critic beta = 0.025)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: none: no finite-difference reference exists for ten players; exploitability estimates and final probes only.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (2048 fresh games, 500 steps) and frozen during the search. Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 23, 30, 66, 24, 32, 34, 25, 20, 31, 32 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P10: 3.90e-01 (1.3e-02) | 1.29e+00 (2.1e-02) | - | 94.70% | 1068.66% | 2952 |
| 2 | 27, 38, 25, 31, 29, 36, 27, 33, 17, 29 | P1, P2, P3, P5, P6, P7, P8, P9, P10 | P10: 1.47e-01 (8.3e-03) | 4.17e-01 (1.7e-02) | - | 53.81% | 167.41% | 515 |
| 3 | 13, 37, 19, 19, 56, 15, 26, 30, 26, 20 | P6, P7, P8, P9, P10 | P10: 6.91e-02 (6.1e-03) | 2.22e-01 (1.2e-02) | - | 51.64% | 163.88% | 793 |
| 4 | 17, 17, 23, 20, 42, 35, 19, 19, 17, 21 | P6, P7, P8, P9, P10 | P10: 2.49e-02 (5.6e-03) | 1.01e-01 (9.4e-03) | - | 34.54% | 84.77% | 666 |
| 5 | 18, 13, 14, 15, 12, 19, 11, 10, 13, 31 | P9, P10 | P10: 1.84e-02 (2.5e-03) | 5.08e-02 (6.2e-03) | - | 34.87% | 94.74% | 551 |
| 6 | 13, 10, 14, 18, 12, 17, 11, 11, 14, 10 | P8, P9, P10 | P10: 1.11e-02 (1.5e-03) | 2.85e-02 (4.4e-03) | - | 24.03% | 58.03% | 383 |
| 7 | 13, 10, 17, 12, 23, 10, 12, 14, 15, 10 | P7, P9, P10 | P10: 5.18e-03 (8.8e-04) | 1.08e-02 (3.5e-03) | - | 21.60% | 48.82% | 494 |
| 8 | 11, 10, 11, 16, 22, 10, 17, 15, 10, 20 | P9, P10 | P10: 3.08e-03 (4.5e-04) | 1.12e-02 (2.8e-03) | - | 15.24% | 31.86% | 513 |
| 9 | 10, 15, 21, 10, 11, 11, 15, 10, 15, 12 | P8 | P8: 1.21e-03 (2.6e-04) | 2.14e-04 (2.4e-03) | - | 21.10% | 42.20% | 489 |
| 10 | 14, 10, 12, 12, 26, 20, 11, 13, 10, 14 | none | P3: 1.76e-03 (1.1e-03) | 2.34e-03 (2.0e-03) | - | 22.33% | 44.65% | 644 |
| 11 | 13, 13, 23, 10, 12, 25, 19, 14, 10, 14 | P4 | P4: 2.06e-03 (5.9e-04) | 6.04e-03 (1.8e-03) | - | 18.93% | 39.29% | 684 |
| 12 | 12, 10, 17, 21, 18, 18, 19, 15, 10, 10 | none | P4: 4.96e-04 (7.2e-04) | -3.10e-03 (1.8e-03) | - | 13.97% | 27.95% | 620 |
| 13 | 15, 13, 34, 24, 15, 17, 26, 10, 13, 11 | none | P3: 1.37e-03 (9.2e-04) | 2.66e-03 (1.7e-03) | - | 37.59% | 75.19% | 945 |
| 14 | 12, 14, 15, 20, 18, 10, 19, 17, 10, 10 | none | P3: 2.03e-03 (9.5e-04) | 2.33e-04 (1.6e-03) | - | 17.71% | 35.35% | 682 |
| 15 | 18, 10, 10, 15, 28, 24, 13, 11, 10, 15 | none | P5: 6.68e-04 (4.8e-04) | 1.46e-03 (1.6e-03) | - | 22.86% | 45.73% | 769 |
| 16 | 10, 11, 11, 14, 10, 23, 10, 15, 30, 11 | none | P4: 5.96e-04 (6.5e-04) | 4.55e-04 (1.6e-03) | - | 12.35% | 23.32% | 808 |
| 17 | 14, 12, 10, 17, 17, 24, 18, 11, 10, 10 | P4 | P4: 1.16e-03 (3.7e-04) | 7.15e-05 (1.7e-03) | - | 13.39% | 26.33% | 704 |
| 18 | 11, 10, 26, 21, 12, 17, 20, 21, 11, 14 | none | P1: 1.48e-03 (9.4e-04) | 2.44e-03 (1.7e-03) | - | 11.12% | 22.24% | 764 |
| 19 | 10, 10, 12, 15, 19, 18, 10, 12, 10, 13 | none | P5: 5.44e-04 (5.2e-04) | 9.26e-04 (1.4e-03) | - | 10.07% | 20.14% | 596 |
| 20 | 10, 12, 16, 10, 10, 17, 14, 13, 11, 13 | none | P1: 9.21e-04 (7.2e-04) | -6.84e-04 (1.4e-03) | - | 12.12% | 24.23% | 555 |
| 21 | 25, 13, 12, 12, 11, 19, 31, 14, 10, 11 | none | P3: 1.02e-03 (5.5e-04) | 1.39e-03 (1.6e-03) | - | 8.42% | 16.57% | 870 |
| 22 | 10, 10, 11, 10, 11, 11, 10, 12, 14, 12 | none | P2: 1.11e-03 (8.4e-04) | -6.13e-04 (1.5e-03) | - | 14.84% | 29.67% | 439 |
| 23 | 19, 18, 10, 10, 13, 10, 20, 19, 10, 11 | none | P3: 4.57e-04 (6.6e-04) | -6.61e-04 (1.4e-03) | - | 8.90% | 17.80% | 612 |
| 24 | 13, 11, 12, 16, 20, 26, 15, 10, 12, 10 | none | P1: 5.19e-04 (3.7e-04) | 3.94e-05 (1.4e-03) | - | 12.34% | 22.41% | 728 |
| 25 | 10, 12, 10, 10, 19, 39, 10, 18, 10, 10 | none | P2: 5.49e-04 (6.1e-04) | -3.35e-04 (1.5e-03) | - | 9.91% | 19.83% | 976 |
| 26 | 17, 18, 15, 10, 10, 18, 18, 11, 10, 10 | none | P7: 1.43e-04 (2.3e-04) | -1.53e-04 (1.4e-03) | - | 10.59% | 20.60% | 553 |
| 27 | 10, 10, 22, 12, 15, 40, 10, 25, 14, 10 | none | P3: 1.05e-03 (6.0e-04) | -1.99e-03 (1.2e-03) | - | 12.61% | 25.15% | 1010 |
| 28 | 12, 14, 10, 12, 19, 44, 12, 10, 12, 19 | none | P1: 9.22e-04 (7.7e-04) | 7.27e-04 (1.6e-03) | - | 7.44% | 14.88% | 1151 |
| 29 | 10, 12, 10, 15, 11, 12, 10, 19, 12, 12 | none | P5: 8.04e-04 (5.4e-04) | 3.64e-05 (1.7e-03) | - | 8.66% | 17.31% | 538 |
| 30 | 32, 11, 10, 16, 26, 25, 12, 22, 20, 10 | none | P6: 6.50e-04 (3.9e-04) | -1.51e-03 (1.3e-03) | - | 8.40% | 16.41% | 837 |
| 31 | 10, 10, 12, 10, 35, 25, 15, 10, 12, 10 | none | P5: 8.75e-04 (6.8e-04) | -2.49e-04 (1.3e-03) | - | 8.77% | 17.53% | 884 |
| 32 | 10, 11, 16, 10, 17, 13, 22, 14, 10, 10 | none | P1: 7.82e-04 (5.1e-04) | -1.21e-03 (1.5e-03) | - | 10.17% | 20.55% | 657 |
| 33 | 11, 10, 10, 15, 27, 16, 13, 15, 23, 13 | none | P2: 9.23e-04 (5.7e-04) | 1.61e-03 (1.3e-03) | - | 8.11% | 16.22% | 771 |
| 34 | 14, 10, 12, 13, 25, 14, 15, 10, 10, 13 | none | P3: 7.72e-04 (6.1e-04) | 3.16e-04 (1.4e-03) | - | 31.09% | 62.19% | 731 |
| 35 | 11, 10, 13, 11, 11, 23, 14, 24, 13, 12 | none | P2: 9.17e-04 (1.3e-03) | 1.42e-03 (2.0e-03) | - | 15.55% | 31.09% | 693 |
| 36 | 10, 10, 10, 13, 10, 10, 14, 15, 14, 13 | none | P3: 6.55e-04 (7.2e-04) | 1.15e-03 (1.5e-03) | - | 21.46% | 42.92% | 489 |
| 37 | 10, 15, 10, 10, 21, 17, 22, 16, 14, 10 | P3 | P3: 1.51e-03 (4.7e-04) | 2.01e-03 (1.3e-03) | - | 16.71% | 33.42% | 651 |
| 38 | 13, 10, 28, 12, 17, 55, 12, 11, 10, 10 | none | P3: 1.15e-03 (7.3e-04) | 1.10e-04 (1.4e-03) | - | 9.56% | 18.63% | 1429 |
| 39 | 11, 13, 10, 10, 27, 19, 16, 13, 26, 10 | none | P5: 1.64e-04 (3.9e-04) | -2.47e-03 (1.4e-03) | - | 7.05% | 14.10% | 724 |
| 40 | 11, 13, 12, 12, 31, 12, 10, 10, 13, 11 | none | P3: 7.02e-04 (7.4e-04) | 2.89e-03 (1.6e-03) | P10 | 6.81% | 13.14% | 818 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.421, 0.413, 0.426, 0.461, 0.38, 0.426, 0.406, 0.435, 0.414, 0.405.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.3356 -> -10.57, 127 s.

| Round | Score refit loss, first -> last (mean over players) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | 0.006378 | 0.02121 |
| 2 | -6.66 -> -13.08 | 20 | 0.03173 | -0.01407 |
| 3 | -5.48 -> -13.62 | 16 | 0.02284 | 0.002908 |
| 4 | -4.995 -> -15.01 | 17 | 0.03015 | -0.01097 |
| 5 | -5.161 -> -16.37 | 21 | 0.02765 | 0.008252 |
| 6 | -4.277 -> -17.07 | 19 | 0.03266 | -0.009029 |
| 7 | -4.398 -> -18.98 | 20 | 0.02834 | -0.04847 |
| 8 | -3.771 -> -21.16 | 20 | 0.03156 | -0.0185 |
| 9 | -4.072 -> -21.93 | 20 | 0.02867 | -0.02934 |
| 10 | -2.519 -> -23.98 | 21 | 0.03049 | 0.007075 |
| 11 | -2.617 -> -25.59 | 22 | 0.02917 | 0.002423 |
| 12 | -2.197 -> -27.65 | 22 | 0.02882 | -0.02392 |
| 13 | -1.409 -> -28.45 | 22 | 0.03103 | -0.006874 |
| 14 | -1.03 -> -31.63 | 23 | 0.03057 | -0.01661 |
| 15 | -0.02257 -> -33.61 | 23 | 0.03235 | -0.0164 |
| 16 | 0.4886 -> -33.7 | 36 | 0.02909 | -0.002826 |
| 17 | 0.6165 -> -35.7 | 22 | 0.02852 | -0.02162 |
| 18 | 0.6294 -> -37.43 | 22 | 0.02941 | -0.01355 |
| 19 | 2.484 -> -40.34 | 22 | 0.02839 | -0.001191 |
| 20 | 0.357 -> -40.82 | 22 | 0.02756 | -0.007701 |
| 21 | 1.399 -> -42.76 | 24 | 0.02983 | -0.005224 |
| 22 | 2.625 -> -44.56 | 22 | 0.02869 | -0.006401 |
| 23 | 3.318 -> -44.55 | 26 | 0.03139 | -0.007293 |
| 24 | 4.981 -> -45.67 | 22 | 0.03113 | -0.006378 |
| 25 | 5.725 -> -45.94 | 24 | 0.02882 | 0.00433 |
| 26 | 3.397 -> -51.27 | 23 | 0.02817 | -0.001057 |
| 27 | 7.305 -> -50.64 | 22 | 0.03104 | -0.01068 |
| 28 | 3.504 -> -53.76 | 23 | 0.02576 | 0.005356 |
| 29 | 4.81 -> -58.28 | 22 | 0.02679 | 0.00042 |
| 30 | 7.387 -> -62.35 | 22 | 0.028 | 0.01757 |
| 31 | 6.946 -> -63.35 | 22 | 0.03002 | -0.02484 |
| 32 | 10.45 -> -57.76 | 22 | 0.03102 | 0.009855 |
| 33 | 10.71 -> -66.93 | 23 | 0.02688 | -0.001058 |
| 34 | 7.452 -> -65.12 | 24 | 0.0317 | 0.009355 |
| 35 | 9.05 -> -67.34 | 23 | 0.02775 | -0.009738 |
| 36 | 9.877 -> -73.5 | 22 | 0.02947 | -0.01827 |
| 37 | 14.72 -> -74.77 | 22 | 0.02836 | 0.001805 |
| 38 | 9.498 -> -72.46 | 23 | 0.0276 | -0.0006202 |
| 39 | 8.15 -> -71.46 | 23 | 0.02968 | -0.002676 |
| 40 | 10.38 -> -85.23 | 22 | 0.03123 | -0.01796 |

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
| 10 | 40 | 1 | 0 | 1 | 0 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 40 | 10 | worse than the start | 1.492e-02 | 6.2e-03 | 0 | 5.32e+00 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 10 | 64 | -3.35e-04 [-1.3e-03, 6.6e-04] |
| 1 | 10 | 128 | -3.34e-04 [-1.3e-03, 6.6e-04] |
| 2 | 12 | 64 | 4.81e-04 [-2.4e-04, 1.2e-03] |
| 2 | 12 | 128 | 4.64e-04 [-2.6e-04, 1.2e-03] |
| 3 | 13 | 64 | 3.80e-05 [-5.1e-04, 5.9e-04] |
| 3 | 13 | 128 | 7.48e-05 [-4.8e-04, 6.3e-04] |
| 4 | 15 | 64 | -1.72e-04 [-6.1e-04, 2.6e-04] |
| 4 | 15 | 128 | -1.79e-04 [-5.8e-04, 2.2e-04] |
| 5 | 11 | 64 | 1.39e-04 [-1.9e-04, 4.7e-04] |
| 5 | 11 | 128 | 1.43e-04 [-1.9e-04, 4.7e-04] |
| 6 | 13 | 64 | -1.43e-04 [-3.4e-04, 5.6e-05] |
| 6 | 13 | 128 | -1.43e-04 [-3.4e-04, 5.5e-05] |
| 7 | 11 | 64 | -1.13e-04 [-2.6e-04, 3.6e-05] |
| 7 | 11 | 128 | -1.13e-04 [-2.6e-04, 3.6e-05] |
| 8 | 13 | 64 | 1.61e-05 [-1.1e-04, 1.5e-04] |
| 8 | 13 | 128 | 1.53e-05 [-1.2e-04, 1.5e-04] |
| 9 | 15 | 64 | -1.06e-04 [-2.2e-04, 9.2e-06] |
| 9 | 15 | 128 | -1.06e-04 [-2.2e-04, 9.5e-06] |
| 10 | 13 | 64 | 1.22e-05 [-2.9e-05, 5.4e-05] |
| 10 | 13 | 128 | 6.01e-06 [-3.3e-05, 4.6e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No reference exists for this model with ten players: gains, policy changes and probes only.


# Damped simultaneous fictitious play (crra, 10 players, eta = 0.5, exp actors)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; exponential output q = exp(min(f, log 50)) > 0 (never exactly zero), labels log(clip(q*, 0.0001, 50)), inactive at effort <= 0.001, start at initial action 0.32 (as the latent actors). Benchmark: none: no finite-difference reference exists for ten players; exploitability estimates and final probes only.

Critic: value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use fresh value-only critics.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 36, 26, 46, 38, 45, 36, 20, 35, 29, 29 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P10: 3.91e-01 (1.3e-02) | 1.29e+00 (2.1e-02) | - | 98.82% | 1095.60% | 481 |
| 2 | 44, 60*, 60*, 39, 60*, 37, 55, 36, 47, 47 | P1, P2, P3, P7, P8, P9, P10 | P10: 1.43e-01 (8.4e-03) | 3.97e-01 (1.8e-02) | - | 56.56% | 172.29% | 443 |
| 3 | 41, 21, 20, 30, 24, 21, 16, 19, 23, 16 | P2, P7, P8, P9, P10 | P10: 6.78e-02 (6.1e-03) | 2.17e-01 (1.2e-02) | - | 52.92% | 136.43% | 349 |
| 4 | 41, 31, 34, 55, 26, 44, 22, 20, 14, 19 | P6, P7, P8, P9, P10 | P10: 2.41e-02 (5.6e-03) | 8.57e-02 (1.0e-02) | - | 43.39% | 121.80% | 519 |
| 5 | 33, 22, 32, 15, 32, 18, 15, 23, 12, 16 | P9, P10 | P10: 1.90e-02 (2.4e-03) | 5.29e-02 (6.8e-03) | - | 30.36% | 70.78% | 363 |
| 6 | 10, 42, 22, 12, 15, 50, 31, 19, 15, 11 | P8, P9, P10 | P10: 9.85e-03 (1.6e-03) | 2.79e-02 (5.0e-03) | - | 26.84% | 63.76% | 588 |
| 7 | 16, 32, 13, 22, 26, 14, 12, 26, 10, 23 | P7, P9, P10 | P10: 5.64e-03 (7.7e-04) | 1.73e-02 (4.2e-03) | - | 19.66% | 41.41% | 435 |
| 8 | 17, 18, 13, 20, 42, 60*, 18, 25, 12, 10 | P8, P9, P10 | P10: 2.83e-03 (4.7e-04) | 7.77e-03 (3.7e-03) | - | 24.86% | 59.89% | 822 |
| 9 | 20, 15, 10, 10, 11, 11, 32, 10, 13, 10 | none | P4: 1.79e-03 (1.4e-03) | 7.48e-03 (3.7e-03) | - | 16.73% | 33.47% | 508 |
| 10 | 11, 12, 34, 13, 16, 13, 39, 30, 17, 13 | none | P4: 2.86e-03 (1.4e-03) | 5.90e-03 (3.4e-03) | - | 22.36% | 43.29% | 692 |
| 11 | 33, 11, 21, 23, 17, 17, 18, 14, 14, 28 | none | P1: 1.47e-03 (1.2e-03) | -3.09e-03 (3.2e-03) | - | 14.99% | 33.25% | 661 |
| 12 | 10, 29, 17, 21, 26, 12, 12, 30, 10, 10 | none | P2: 1.57e-03 (1.6e-03) | 2.66e-03 (3.3e-03) | - | 18.27% | 33.40% | 644 |
| 13 | 11, 13, 10, 11, 25, 21, 11, 14, 15, 22 | none | P4: 1.66e-03 (1.3e-03) | 5.43e-04 (3.1e-03) | - | 10.35% | 21.51% | 591 |
| 14 | 18, 30, 13, 15, 25, 28, 12, 11, 10, 10 | none | P3: 1.23e-03 (1.7e-03) | 1.56e-03 (3.4e-03) | - | 10.74% | 20.95% | 737 |
| 15 | 18, 33, 12, 21, 33, 22, 18, 10, 20, 13 | none | P1: 6.58e-04 (1.4e-03) | -5.19e-03 (3.0e-03) | - | 21.89% | 42.46% | 744 |
| 16 | 11, 25, 17, 21, 10, 16, 12, 11, 16, 12 | none | P1: 2.36e-03 (1.3e-03) | 6.50e-04 (3.1e-03) | - | 22.62% | 51.06% | 604 |
| 17 | 10, 26, 18, 36, 38, 44, 14, 26, 11, 14 | none | P1: 3.45e-04 (1.4e-03) | -3.10e-03 (3.3e-03) | - | 11.27% | 21.19% | 894 |
| 18 | 12, 22, 11, 34, 33, 15, 18, 30, 13, 18 | none | P3: 2.68e-03 (1.7e-03) | 9.19e-05 (3.1e-03) | - | 13.83% | 27.69% | 677 |
| 19 | 46, 12, 20, 13, 13, 23, 29, 20, 14, 12 | none | P3: 2.09e-03 (1.4e-03) | 3.96e-03 (3.0e-03) | - | 10.41% | 21.41% | 871 |
| 20 | 10, 11, 14, 39, 26, 24, 10, 17, 13, 10 | none | P5: 1.04e-03 (9.3e-04) | -5.75e-03 (3.0e-03) | - | 9.96% | 19.16% | 847 |
| 21 | 48, 10, 10, 17, 13, 37, 14, 16, 10, 11 | none | P7: 9.68e-04 (4.4e-04) | -6.43e-03 (3.0e-03) | - | 10.65% | 20.58% | 924 |
| 22 | 10, 11, 18, 12, 19, 55, 34, 10, 16, 19 | none | P6: 6.37e-04 (4.9e-04) | 8.01e-04 (2.7e-03) | - | 13.53% | 25.35% | 1028 |
| 23 | 16, 10, 13, 12, 16, 16, 41, 12, 12, 10 | none | P6: 1.48e-03 (5.7e-04) | -1.48e-03 (3.2e-03) | - | 16.01% | 34.07% | 834 |
| 24 | 15, 38, 20, 18, 30, 47, 10, 10, 24, 11 | none | P5: 9.30e-04 (1.1e-03) | -3.11e-03 (2.8e-03) | - | 9.93% | 19.65% | 930 |
| 25 | 15, 17, 13, 19, 27, 10, 10, 17, 11, 32 | none | P5: 1.89e-03 (8.9e-04) | -5.59e-04 (2.8e-03) | - | 10.20% | 20.54% | 654 |
| 26 | 15, 23, 12, 52, 12, 28, 28, 12, 14, 10 | none | P2: 1.97e-03 (1.5e-03) | 3.31e-03 (2.9e-03) | - | 9.33% | 18.66% | 1031 |
| 27 | 10, 24, 16, 10, 12, 11, 10, 17, 15, 11 | none | P1: 1.38e-03 (1.2e-03) | -5.62e-05 (2.8e-03) | - | 8.30% | 16.43% | 557 |
| 28 | 17, 22, 25, 22, 60*, 27, 18, 38, 10, 10 | none | P6: 7.17e-04 (4.2e-04) | -3.23e-03 (3.2e-03) | - | 8.98% | 17.33% | 1221 |
| 29 | 20, 24, 10, 17, 10, 60*, 24, 48, 23, 14 | none | P5: 1.06e-03 (9.5e-04) | 6.93e-04 (3.0e-03) | - | 14.35% | 25.77% | 1212 |
| 30 | 11, 21, 10, 13, 47, 10, 15, 23, 10, 13 | none | P1: 1.31e-03 (1.2e-03) | -5.64e-04 (2.7e-03) | - | 9.42% | 18.57% | 1001 |
| 31 | 10, 11, 14, 20, 41, 21, 13, 18, 11, 12 | none | P5: 4.79e-04 (7.9e-04) | -2.94e-03 (2.8e-03) | - | 9.76% | 19.01% | 840 |
| 32 | 11, 60*, 16, 25, 37, 10, 16, 24, 29, 15 | none | P5: 2.51e-03 (1.2e-03) | 1.48e-03 (3.3e-03) | - | 8.77% | 17.20% | 1174 |
| 33 | 15, 13, 12, 22, 15, 42, 17, 10, 13, 15 | none | P3: 1.43e-03 (1.3e-03) | -5.00e-04 (3.0e-03) | - | 8.68% | 17.53% | 873 |
| 34 | 15, 20, 11, 23, 14, 16, 34, 16, 11, 14 | none | P2: 7.09e-04 (1.4e-03) | -2.77e-03 (3.0e-03) | - | 10.13% | 19.87% | 780 |
| 35 | 17, 28, 18, 25, 22, 12, 11, 10, 14, 13 | none | P2: 2.25e-03 (1.6e-03) | -2.63e-03 (3.1e-03) | - | 17.06% | 31.58% | 684 |
| 36 | 10, 12, 13, 32, 25, 20, 20, 52, 10, 11 | none | P6: 8.62e-04 (5.0e-04) | -1.67e-03 (2.8e-03) | - | 10.30% | 19.46% | 1104 |
| 37 | 13, 22, 16, 21, 21, 13, 22, 45, 12, 12 | none | P5: 8.61e-04 (9.4e-04) | -1.08e-03 (2.7e-03) | - | 12.07% | 23.07% | 1041 |
| 38 | 11, 10, 14, 22, 25, 22, 11, 14, 14, 14 | none | P1: 1.70e-03 (1.2e-03) | -1.53e-03 (3.0e-03) | - | 9.80% | 20.19% | 614 |
| 39 | 11, 21, 29, 28, 16, 10, 16, 14, 13, 18 | none | P2: 1.78e-03 (1.5e-03) | 1.17e-03 (2.9e-03) | - | 13.77% | 29.06% | 718 |
| 40 | 13, 12, 10, 16, 14, 12, 14, 18, 13, 10 | none | P4: 2.16e-03 (1.2e-03) | 1.65e-03 (2.8e-03) | - | 13.06% | 24.76% | 473 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.421, 0.413, 0.426, 0.461, 0.38, 0.426, 0.406, 0.435, 0.414, 0.405.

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
| 1 | 15 | 64 | 7.30e-04 [-3.9e-04, 1.8e-03] |
| 1 | 15 | 128 | 7.38e-04 [-3.8e-04, 1.9e-03] |
| 2 | 38 | 64 | -7.61e-05 [-1.2e-03, 1.1e-03] |
| 2 | 38 | 128 | -6.47e-06 [-1.1e-03, 1.1e-03] |
| 3 | 11 | 64 | -3.33e-04 [-1.4e-03, 7.3e-04] |
| 3 | 11 | 128 | -3.62e-04 [-1.4e-03, 7.1e-04] |
| 4 | 18 | 64 | 1.05e-03 [1.6e-04, 1.9e-03] |
| 4 | 18 | 128 | 9.94e-04 [9.5e-05, 1.9e-03] |
| 5 | 13 | 64 | 2.01e-04 [-4.6e-04, 8.6e-04] |
| 5 | 13 | 128 | 2.69e-04 [-4.0e-04, 9.4e-04] |
| 6 | 22 | 64 | -1.23e-04 [-5.8e-04, 3.3e-04] |
| 6 | 22 | 128 | -1.42e-04 [-6.0e-04, 3.2e-04] |
| 7 | 17 | 64 | 6.92e-05 [-1.8e-04, 3.1e-04] |
| 7 | 17 | 128 | 7.02e-05 [-1.7e-04, 3.2e-04] |
| 8 | 25 | 64 | -1.12e-05 [-2.1e-04, 1.9e-04] |
| 8 | 25 | 128 | -9.57e-06 [-2.1e-04, 1.9e-04] |
| 9 | 15 | 64 | -2.04e-06 [-7.7e-05, 7.3e-05] |
| 9 | 15 | 128 | -1.19e-06 [-7.7e-05, 7.4e-05] |
| 10 | 10 | 64 | 3.36e-05 [-1.2e-05, 7.9e-05] |
| 10 | 10 | 128 | 3.37e-05 [-1.2e-05, 7.9e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No reference exists for this model with ten players: gains, policy changes and probes only.


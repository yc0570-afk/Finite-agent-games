# Damped simultaneous fictitious play (linear, 10 players, eta = 0.5, exp actors)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: effort actor, Euler drift; exponential output q = exp(min(f, log 50)) > 0 (never exactly zero), labels log(clip(q*, 0.0001, 50)), inactive at effort <= 0.001, start at initial action 0.32 (as the latent actors). Benchmark: analytic Tullock Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use fresh value-only critics.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 28, 24, 20, 23, 20, 22, 20, 20, 20, 20 | P1, P2, P3 | P1: 2.66e-02 (4.2e-03) | 6.90e-02 (8.6e-03) | - | 48.15% | 65.00% | 48.78% | 48.76% | 42.53% | 449 |
| 2 | 21, 17, 14, 16, 23, 19, 10, 10, 10, 12 | P8, P9, P10 | P10: 2.21e-02 (2.7e-03) | 8.08e-02 (8.2e-03) | - | 99.94% | 760.90% | 39.04% | 39.08% | 45.88% | 316 |
| 3 | 19, 15, 16, 17, 18, 16, 52, 19, 28, 19 | P1, P3 | P1: 1.09e-02 (3.5e-03) | 5.69e-02 (9.3e-03) | - | 40.15% | 57.29% | 30.14% | 30.18% | 45.03% | 431 |
| 4 | 15, 17, 18, 17, 56, 10, 10, 10, 14, 11 | P5, P6, P7, P8, P9, P10 | P8: 1.42e-02 (2.6e-03) | 8.19e-02 (8.5e-03) | - | 99.94% | 738.41% | 29.59% | 29.68% | 48.64% | 543 |
| 5 | 19, 15, 18, 18, 48, 46, 24, 25, 28, 21 | P1, P2 | P2: 1.11e-02 (3.3e-03) | 6.79e-02 (9.3e-03) | - | 45.79% | 62.81% | 23.97% | 24.06% | 42.61% | 643 |
| 6 | 16, 19, 21, 17, 31, 10, 10, 10, 13, 12 | P6, P7, P8, P9, P10 | P9: 1.43e-02 (2.1e-03) | 7.47e-02 (8.2e-03) | - | 99.94% | 680.64% | 25.22% | 25.32% | 45.48% | 395 |
| 7 | 17, 17, 17, 15, 44, 19, 21, 32, 22, 20 | P4, P6 | P4: 1.20e-02 (3.2e-03) | 4.27e-02 (8.7e-03) | - | 46.72% | 63.69% | 20.53% | 20.63% | 38.46% | 581 |
| 8 | 16, 16, 15, 15, 37, 11, 10, 10, 12, 11 | P5, P7, P8, P9, P10 | P7: 1.14e-02 (2.6e-03) | 6.04e-02 (7.8e-03) | - | 99.93% | 603.90% | 22.03% | 22.16% | 40.89% | 622 |
| 9 | 15, 15, 23, 23, 42, 45, 29, 26, 17, 18 | P3, P5 | P3: 1.19e-02 (2.9e-03) | 4.23e-02 (8.3e-03) | - | 46.89% | 63.84% | 17.77% | 17.91% | 34.38% | 834 |
| 10 | 19, 16, 16, 15, 17, 12, 10, 10, 12, 10 | P3, P6, P8, P9 | P8: 1.03e-02 (2.2e-03) | 6.27e-02 (7.4e-03) | - | 99.93% | 568.60% | 19.26% | 19.43% | 36.52% | 658 |
| 11 | 17, 14, 16, 16, 33, 21, 20, 22, 17, 15 | none | P5: 7.33e-03 (3.0e-03) | 2.93e-02 (7.7e-03) | - | 46.93% | 63.88% | 15.30% | 15.52% | 30.59% | 774 |
| 12 | 28, 14, 19, 18, 22, 60*, 10, 10, 11, 10 | P9 | P4: 5.87e-03 (2.4e-03) | 3.50e-02 (7.1e-03) | - | 99.91% | 534.46% | 16.78% | 16.99% | 32.57% | 1362 |
| 13 | 16, 20, 16, 22, 21, 60*, 17, 23, 22, 16 | none | P7: 6.24e-03 (2.5e-03) | 2.83e-02 (7.3e-03) | - | 47.12% | 64.08% | 13.21% | 13.39% | 27.19% | 1767 |
| 14 | 13, 16, 21, 22, 17, 24, 10, 10, 10, 10 | P8 | P8: 7.69e-03 (1.9e-03) | 2.54e-02 (6.7e-03) | - | 99.96% | 457.76% | 14.30% | 14.57% | 28.17% | 1111 |
| 15 | 15, 16, 15, 13, 17, 29, 22, 20, 17, 18 | none | P5: 5.54e-03 (2.6e-03) | 1.51e-02 (6.7e-03) | - | 44.89% | 61.97% | 10.99% | 11.25% | 23.24% | 934 |
| 16 | 14, 13, 18, 17, 16, 19, 10, 10, 10, 10 | P2 | P2: 6.97e-03 (1.7e-03) | 1.23e-02 (6.1e-03) | - | 99.93% | 353.27% | 11.55% | 11.93% | 23.23% | 583 |
| 17 | 13, 14, 15, 18, 16, 28, 20, 22, 15, 10 | none | P6: 5.62e-03 (2.4e-03) | 6.21e-03 (6.0e-03) | - | 43.16% | 60.30% | 8.65% | 9.01% | 18.66% | 782 |
| 18 | 16, 16, 25, 16, 15, 22, 11, 10, 10, 10 | none | P7: 2.83e-03 (2.2e-03) | 1.48e-02 (5.4e-03) | - | 99.92% | 310.83% | 8.69% | 9.18% | 17.83% | 750 |
| 19 | 17, 15, 14, 17, 16, 19, 20, 17, 17, 10 | none | P6: 2.52e-03 (2.2e-03) | 6.49e-03 (5.2e-03) | - | 41.51% | 58.67% | 6.30% | 6.76% | 14.32% | 803 |
| 20 | 13, 17, 16, 18, 21, 16, 20, 10, 10, 10 | none | P7: 2.71e-03 (2.0e-03) | 4.58e-03 (4.7e-03) | - | 97.91% | 263.16% | 6.19% | 6.72% | 13.38% | 558 |
| 21 | 13, 15, 15, 21, 17, 16, 16, 18, 10, 10 | none | P1: 1.92e-03 (1.4e-03) | 4.19e-03 (4.4e-03) | - | 39.87% | 57.01% | 4.33% | 4.78% | 10.68% | 771 |
| 22 | 13, 14, 14, 14, 18, 14, 18, 10, 10, 10 | none | P3: 1.33e-03 (1.3e-03) | -3.45e-05 (4.0e-03) | - | 69.92% | 183.93% | 4.12% | 4.57% | 9.40% | 452 |
| 23 | 14, 13, 15, 15, 16, 18, 18, 16, 10, 10 | none | P6: 1.80e-03 (1.6e-03) | 5.53e-03 (3.7e-03) | - | 32.64% | 49.22% | 2.74% | 3.14% | 7.23% | 439 |
| 24 | 14, 17, 16, 14, 14, 16, 16, 10, 10, 10 | none | P5: 1.29e-03 (1.1e-03) | 3.88e-04 (3.2e-03) | - | 44.80% | 120.82% | 2.60% | 2.99% | 6.22% | 414 |
| 25 | 13, 16, 14, 14, 17, 18, 19, 19, 10, 10 | none | P7: 2.05e-03 (1.3e-03) | -2.54e-03 (2.8e-03) | - | 24.49% | 39.36% | 1.51% | 1.84% | 4.54% | 507 |
| 26 | 13, 18, 13, 14, 17, 13, 17, 10, 10, 10 | none | P3: 4.42e-04 (8.0e-04) | -3.94e-03 (2.5e-03) | - | 25.17% | 66.89% | 1.41% | 1.75% | 3.61% | 829 |
| 27 | 11, 13, 13, 14, 20, 13, 12, 10, 10, 10 | none | P7: 1.15e-03 (9.5e-04) | -7.59e-04 (2.2e-03) | - | 14.46% | 25.29% | 0.77% | 0.94% | 2.56% | 625 |
| 28 | 17, 11, 12, 15, 15, 14, 14, 10, 10, 10 | none | P7: 9.14e-04 (7.2e-04) | 5.92e-04 (1.7e-03) | - | 13.39% | 30.79% | 0.66% | 0.81% | 1.81% | 542 |
| 29 | 12, 15, 10, 11, 11, 11, 14, 10, 10, 10 | none | P4: 1.30e-03 (6.6e-04) | 1.59e-03 (1.5e-03) | - | 7.58% | 14.11% | 0.45% | 0.52% | 1.17% | 584 |
| 30 | 10, 12, 11, 19, 12, 14, 13, 10, 10, 10 | none | P4: 2.60e-04 (3.2e-04) | -1.80e-03 (1.0e-03) | - | 5.16% | 10.80% | 0.34% | 0.41% | 0.65% | 645 |
| 31 | 10, 11, 10, 16, 15, 10, 20, 10, 10, 10 | none | P6: 5.42e-04 (4.4e-04) | 1.26e-03 (9.0e-04) | - | 2.26% | 4.46% | 0.26% | 0.29% | 0.45% | 561 |
| 32 | 11, 10, 13, 11, 10, 12, 11, 10, 10, 10 | none | P2: 5.23e-04 (3.0e-04) | -7.14e-05 (8.3e-04) | - | 2.21% | 4.42% | 0.30% | 0.21% | 0.53% | 742 |
| 33 | 10, 11, 12, 10, 13, 11, 12, 10, 10, 10 | none | P6: 4.50e-04 (4.2e-04) | -2.06e-04 (7.7e-04) | - | 1.77% | 3.51% | 0.29% | 0.15% | 0.45% | 511 |
| 34 | 13, 10, 11, 12, 10, 13, 11, 10, 10, 10 | none | P4: 2.13e-04 (1.7e-04) | -2.50e-05 (5.9e-04) | - | 1.57% | 3.15% | 0.27% | 0.11% | 0.36% | 594 |
| 35 | 17, 11, 10, 13, 10, 11, 13, 10, 10, 10 | none | P3: 1.54e-04 (1.7e-04) | -5.97e-04 (5.2e-04) | - | 1.21% | 2.43% | 0.23% | 0.08% | 0.28% | 530 |
| 36 | 10, 13, 10, 10, 11, 10, 11, 10, 10, 10 | none | P2: 2.42e-04 (2.1e-04) | -1.67e-04 (4.6e-04) | - | 1.06% | 2.12% | 0.22% | 0.06% | 0.26% | 679 |
| 37 | 10, 10, 14, 12, 10, 10, 13, 10, 10, 10 | none | P7: 3.10e-04 (1.2e-04) | -3.24e-04 (4.0e-04) | - | 0.97% | 1.94% | 0.22% | 0.04% | 0.31% | 508 |
| 38 | 10, 13, 12, 10, 11, 11, 11, 10, 10, 10 | none | P1: 1.85e-04 (2.7e-04) | 1.29e-04 (6.5e-04) | - | 1.07% | 2.16% | 0.20% | 0.03% | 0.31% | 580 |
| 39 | 11, 10, 10, 15, 10, 11, 12, 10, 10, 10 | none | P2: 2.29e-04 (2.1e-04) | -8.82e-05 (5.7e-04) | - | 1.22% | 2.40% | 0.17% | 0.02% | 0.24% | 545 |
| 40 | 10, 10, 13, 12, 10, 10, 10, 10, 10, 10 | none | P3: 2.77e-04 (1.2e-06) | 1.69e-05 (5.2e-04) | - | 0.81% | 1.62% | 0.20% | 0.02% | 0.29% | 683 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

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
| simultaneous_final | 0.22% | 100.0% |
| simultaneous_previous_round | 0.20% | 100.0% |
| simultaneous_last_best_responses | 0.31% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below 0.001 (exp actors are never exactly zero; active set judged at this level).

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.09% | 0.0% | 0.08% | 0.0% | 0.12% | 0.0% |
| 2 | 0.8247 | 0.11% | 0.0% | 0.09% | 0.0% | 0.15% | 0.0% |
| 3 | 0.6747 | 0.04% | 0.0% | 0.11% | 0.0% | 0.10% | 0.0% |
| 4 | 0.5248 | 0.05% | 0.0% | 0.08% | 0.0% | 0.12% | 0.0% |
| 5 | 0.3748 | 0.16% | 0.0% | 0.18% | 0.0% | 0.34% | 0.0% |
| 6 | 0.2249 | 1.43% | 0.0% | 1.21% | 0.0% | 1.93% | 0.0% |
| 7 | 0.0750 | 0.85% | 0.0% | 1.32% | 0.0% | 1.03% | 0.0% |
| 8 | 0.0000 | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% |
| 9 | 0.0000 | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% |
| 10 | 0.0000 | abs 9.99e-05 | 100.0% | abs 1.00e-04 | 100.0% | abs 9.99e-05 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.22% | 100.0% |
| simultaneous_previous_round | 0.20% | 100.0% |
| simultaneous_last_best_responses | 0.31% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below 0.001 (exp actors are never exactly zero; active set judged at this level).

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.09% | 0.0% | 0.08% | 0.0% | 0.12% | 0.0% |
| 2 | 0.8247 | 0.11% | 0.0% | 0.09% | 0.0% | 0.15% | 0.0% |
| 3 | 0.6747 | 0.04% | 0.0% | 0.11% | 0.0% | 0.10% | 0.0% |
| 4 | 0.5248 | 0.05% | 0.0% | 0.08% | 0.0% | 0.12% | 0.0% |
| 5 | 0.3748 | 0.16% | 0.0% | 0.18% | 0.0% | 0.35% | 0.0% |
| 6 | 0.2249 | 1.43% | 0.0% | 1.21% | 0.0% | 1.93% | 0.0% |
| 7 | 0.0750 | 0.85% | 0.0% | 1.32% | 0.0% | 1.03% | 0.0% |
| 8 | 0.0000 | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% |
| 9 | 0.0000 | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% |
| 10 | 0.0000 | abs 9.99e-05 | 100.0% | abs 1.00e-04 | 100.0% | abs 9.99e-05 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | -4.91e-05 [-2.5e-04, 1.5e-04] |
| 1 | 14 | 128 | -5.08e-05 [-2.5e-04, 1.5e-04] |
| 2 | 10 | 64 | -4.71e-05 [-1.8e-04, 8.2e-05] |
| 2 | 10 | 128 | -4.60e-05 [-1.8e-04, 8.3e-05] |
| 3 | 10 | 64 | 6.82e-05 [-3.0e-04, 4.4e-04] |
| 3 | 10 | 128 | 5.70e-05 [-3.1e-04, 4.3e-04] |
| 4 | 13 | 64 | 8.27e-05 [-2.5e-05, 1.9e-04] |
| 4 | 13 | 128 | 8.36e-05 [-2.4e-05, 1.9e-04] |
| 5 | 15 | 64 | -7.59e-05 [-4.1e-04, 2.6e-04] |
| 5 | 15 | 128 | -8.28e-05 [-4.2e-04, 2.5e-04] |
| 6 | 11 | 64 | -2.96e-05 [-2.5e-04, 1.9e-04] |
| 6 | 11 | 128 | -2.89e-05 [-2.5e-04, 1.9e-04] |
| 7 | 10 | 64 | -8.12e-06 [-1.7e-04, 1.5e-04] |
| 7 | 10 | 128 | -7.31e-06 [-1.7e-04, 1.5e-04] |
| 8 | 10 | 64 | 7.39e-08 [7.4e-08, 7.4e-08] |
| 8 | 10 | 128 | 7.40e-08 [7.4e-08, 7.4e-08] |
| 9 | 10 | 64 | 1.08e-07 [1.1e-07, 1.1e-07] |
| 9 | 10 | 128 | 1.08e-07 [1.1e-07, 1.1e-07] |
| 10 | 10 | 64 | 2.81e-07 [2.8e-07, 2.8e-07] |
| 10 | 10 | 128 | 2.81e-07 [2.8e-07, 2.8e-07] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


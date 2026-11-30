# Simultaneous fictitious play (linear, 10 players)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of at most 40.

Simultaneous fictitious play (Han, Hu and Long 2020) with outer damping eta = 0.5 (package 20261125a): in every round each player computes a converged best response against the profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every player's policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta; eta = 1 is the undamped scheme. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the other schemes. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic Tullock Nash (evaluation only); ideal simultaneous scheme (exact best responses from the initial mean efforts) for comparison.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 23, 20, 22, 20, 22, 20, 20, 20, 20 | P1, P2, P3 | P1: 2.64e-02 (4.2e-03) | 6.90e-02 (8.6e-03) | - | 48.29% | 65.12% | 48.69% | 48.76% | 42.48% | 609 |
| 2 | 17, 18, 14, 16, 16, 19, 10, 10, 10, 11 | P8, P9, P10 | P10: 2.21e-02 (2.7e-03) | 8.00e-02 (8.2e-03) | - | 100.00% | 763.80% | 39.00% | 39.08% | 45.99% | 262 |
| 3 | 17, 15, 16, 18, 15, 16, 40, 14, 36, 20 | P1 | P1: 1.09e-02 (3.4e-03) | 5.77e-02 (9.3e-03) | - | 40.32% | 57.47% | 30.16% | 30.18% | 45.14% | 537 |
| 4 | 15, 17, 18, 17, 24, 10, 10, 10, 11, 10 | P5, P6, P7, P8, P9, P10 | P8: 1.27e-02 (2.6e-03) | 8.06e-02 (8.6e-03) | - | 100.00% | 742.41% | 29.63% | 29.68% | 48.74% | 423 |
| 5 | 16, 15, 19, 30, 15, 40, 15, 40, 32, 32 | P1, P2 | P2: 1.13e-02 (3.3e-03) | 6.95e-02 (9.3e-03) | - | 46.14% | 63.15% | 24.03% | 24.06% | 42.58% | 757 |
| 6 | 16, 19, 20, 18, 27, 10, 10, 10, 17, 11 | P6, P7, P8, P9, P10 | P9: 1.44e-02 (2.1e-03) | 7.55e-02 (8.2e-03) | - | 100.00% | 686.42% | 25.33% | 25.32% | 45.56% | 518 |
| 7 | 19, 17, 16, 15, 31, 33, 14, 14, 28, 20 | P4 | P4: 1.28e-02 (3.2e-03) | 4.28e-02 (8.7e-03) | - | 46.10% | 63.11% | 20.45% | 20.63% | 38.29% | 678 |
| 8 | 15, 16, 15, 15, 32, 11, 10, 10, 15, 10 | P5, P7, P8, P9, P10 | P7: 1.10e-02 (2.6e-03) | 6.08e-02 (7.8e-03) | - | 100.00% | 600.61% | 21.94% | 22.16% | 40.64% | 765 |
| 9 | 21, 16, 24, 15, 19, 14, 15, 15, 26, 21 | P2, P3 | P3: 1.09e-02 (2.9e-03) | 3.71e-02 (8.2e-03) | - | 47.04% | 63.98% | 17.62% | 17.91% | 34.17% | 678 |
| 10 | 15, 15, 16, 19, 28, 12, 10, 10, 10, 10 | P6, P8, P9 | P8: 1.11e-02 (2.2e-03) | 6.13e-02 (7.3e-03) | - | 100.00% | 566.97% | 19.05% | 19.43% | 36.17% | 618 |
| 11 | 17, 14, 16, 18, 15, 24, 15, 14, 21, 17 | none | P5: 8.41e-03 (3.0e-03) | 2.85e-02 (7.6e-03) | - | 46.90% | 63.85% | 15.17% | 15.52% | 30.26% | 841 |
| 12 | 16, 14, 19, 15, 16, 18, 10, 10, 12, 10 | P9 | P4: 6.44e-03 (2.3e-03) | 3.23e-02 (7.1e-03) | - | 100.00% | 527.57% | 16.56% | 16.99% | 32.10% | 732 |
| 13 | 15, 20, 16, 15, 15, 20, 26, 14, 22, 13 | none | P5: 6.34e-03 (2.8e-03) | 2.95e-02 (7.3e-03) | - | 46.49% | 63.47% | 13.08% | 13.39% | 26.90% | 1008 |
| 14 | 16, 17, 23, 16, 18, 17, 10, 10, 10, 10 | P8 | P8: 7.87e-03 (1.9e-03) | 3.00e-02 (6.6e-03) | - | 100.08% | 449.13% | 14.08% | 14.57% | 27.76% | 873 |
| 15 | 14, 15, 21, 15, 14, 17, 27, 21, 22, 12 | none | P5: 5.71e-03 (2.6e-03) | 1.60e-02 (6.6e-03) | - | 45.25% | 62.31% | 10.84% | 11.25% | 22.86% | 893 |
| 16 | 15, 13, 15, 18, 21, 19, 10, 10, 10, 10 | P2, P6 | P2: 7.21e-03 (1.6e-03) | 1.37e-02 (6.1e-03) | - | 100.06% | 356.78% | 11.30% | 11.93% | 22.71% | 726 |
| 17 | 15, 13, 20, 20, 14, 20, 27, 17, 13, 10 | none | P6: 6.12e-03 (2.5e-03) | 9.37e-03 (6.0e-03) | - | 42.96% | 60.10% | 8.59% | 9.01% | 18.65% | 867 |
| 18 | 14, 16, 16, 16, 17, 16, 11, 10, 10, 10 | none | P8: 3.59e-03 (1.7e-03) | 1.60e-02 (5.4e-03) | - | 100.05% | 312.65% | 8.63% | 9.18% | 17.91% | 668 |
| 19 | 13, 16, 15, 17, 17, 16, 24, 15, 13, 10 | none | P4: 2.12e-03 (2.0e-03) | 3.05e-03 (5.1e-03) | - | 40.47% | 57.62% | 6.20% | 6.76% | 14.27% | 767 |
| 20 | 18, 17, 15, 15, 15, 17, 24, 10, 10, 10 | P9 | P7: 2.85e-03 (2.0e-03) | 4.54e-03 (4.7e-03) | - | 98.47% | 260.44% | 6.10% | 6.72% | 13.31% | 760 |
| 21 | 14, 15, 15, 18, 14, 14, 22, 13, 10, 10 | none | P1: 2.24e-03 (1.4e-03) | 5.91e-03 (4.5e-03) | - | 39.61% | 56.75% | 4.27% | 4.78% | 10.65% | 765 |
| 22 | 14, 14, 13, 17, 13, 15, 16, 10, 10, 10 | none | P5: 1.47e-03 (1.4e-03) | -8.84e-04 (4.0e-03) | - | 71.10% | 181.97% | 4.11% | 4.57% | 9.46% | 609 |
| 23 | 13, 13, 14, 18, 13, 20, 23, 17, 10, 10 | none | P3: 1.56e-03 (1.4e-03) | 4.99e-03 (3.7e-03) | - | 33.65% | 50.36% | 2.70% | 3.14% | 7.24% | 935 |
| 24 | 14, 17, 16, 14, 15, 16, 15, 10, 10, 10 | none | P1: 9.32e-04 (8.6e-04) | -7.21e-04 (3.3e-03) | - | 44.19% | 118.25% | 2.55% | 2.99% | 6.14% | 695 |
| 25 | 12, 16, 14, 14, 14, 14, 12, 11, 10, 10 | none | P7: 1.55e-03 (1.2e-03) | -1.93e-03 (2.8e-03) | - | 22.92% | 37.32% | 1.37% | 1.84% | 4.39% | 648 |
| 26 | 14, 18, 13, 14, 12, 19, 12, 10, 10, 10 | none | P5: 1.08e-03 (8.1e-04) | -2.82e-03 (2.5e-03) | - | 22.97% | 59.30% | 1.28% | 1.75% | 3.39% | 737 |
| 27 | 13, 14, 13, 14, 13, 13, 16, 10, 10, 10 | none | P7: 9.37e-04 (9.0e-04) | -8.78e-04 (2.1e-03) | - | 13.53% | 23.87% | 0.66% | 0.94% | 2.38% | 600 |
| 28 | 10, 11, 12, 18, 11, 15, 19, 10, 10, 10 | none | P2: 1.03e-03 (4.0e-04) | 6.90e-04 (1.6e-03) | - | 10.71% | 23.87% | 0.54% | 0.81% | 1.62% | 673 |
| 29 | 18, 13, 10, 12, 11, 13, 14, 10, 10, 10 | none | P7: 3.10e-04 (5.8e-04) | -1.77e-03 (1.3e-03) | - | 6.19% | 11.67% | 0.32% | 0.52% | 1.04% | 555 |
| 30 | 10, 13, 12, 15, 12, 13, 12, 10, 10, 10 | none | P1: 5.65e-04 (2.1e-04) | -3.01e-03 (1.2e-03) | - | 5.45% | 11.46% | 0.25% | 0.41% | 0.71% | 548 |
| 31 | 10, 11, 11, 16, 12, 11, 11, 10, 10, 10 | none | P7: 5.64e-04 (3.9e-04) | 8.47e-04 (8.9e-04) | - | 2.25% | 4.41% | 0.15% | 0.29% | 0.46% | 624 |
| 32 | 10, 10, 12, 17, 10, 14, 11, 10, 10, 10 | none | P4: 3.22e-04 (1.7e-04) | 3.51e-04 (6.6e-04) | - | 2.44% | 4.97% | 0.15% | 0.21% | 0.35% | 619 |
| 33 | 10, 11, 12, 10, 11, 10, 10, 10, 10, 10 | none | P2: 2.50e-04 (2.7e-04) | -7.40e-04 (6.8e-04) | - | 2.12% | 4.18% | 0.15% | 0.15% | 0.32% | 495 |
| 34 | 13, 10, 11, 10, 11, 12, 10, 10, 10, 10 | none | P4: 2.28e-04 (1.2e-04) | 3.43e-04 (6.3e-04) | - | 2.71% | 5.54% | 0.15% | 0.11% | 0.30% | 491 |
| 35 | 10, 11, 10, 10, 12, 10, 11, 10, 10, 10 | none | P3: 2.03e-04 (2.1e-04) | -2.22e-04 (4.6e-04) | - | 1.33% | 2.63% | 0.11% | 0.08% | 0.19% | 518 |
| 36 | 10, 13, 10, 12, 13, 11, 10, 10, 10, 10 | none | P4: 1.77e-04 (6.5e-07) | -2.43e-04 (5.2e-04) | - | 0.96% | 1.91% | 0.17% | 0.06% | 0.29% | 525 |
| 37 | 13, 10, 14, 10, 10, 11, 13, 10, 10, 10 | none | P4: 1.31e-04 (2.1e-04) | -2.40e-04 (5.0e-04) | - | 0.77% | 1.53% | 0.14% | 0.04% | 0.21% | 563 |
| 38 | 10, 13, 12, 19, 10, 10, 10, 10, 10, 10 | none | P2: 3.82e-04 (1.7e-04) | -7.27e-04 (5.5e-04) | - | 0.31% | 0.62% | 0.11% | 0.03% | 0.19% | 643 |
| 39 | 11, 10, 10, 11, 13, 16, 11, 10, 10, 10 | none | P4: 2.48e-04 (2.4e-04) | 5.68e-04 (5.3e-04) | - | 0.80% | 1.58% | 0.10% | 0.02% | 0.14% | 640 |
| 40 | 10, 10, 12, 13, 12, 12, 10, 10, 10, 10 | none | P5: 1.86e-04 (4.2e-07) | 3.20e-04 (3.5e-04) | - | 0.90% | 1.79% | 0.10% | 0.02% | 0.13% | 498 |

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
| simultaneous_final | 0.10% | 100.0% |
| simultaneous_previous_round | 0.10% | 100.0% |
| simultaneous_last_best_responses | 0.13% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.06% | 0.0% | 0.10% | 0.0% | 0.04% | 0.0% |
| 2 | 0.8247 | 0.07% | 0.0% | 0.08% | 0.0% | 0.06% | 0.0% |
| 3 | 0.6747 | 0.07% | 0.0% | 0.05% | 0.0% | 0.09% | 0.0% |
| 4 | 0.5248 | 0.02% | 0.0% | 0.03% | 0.0% | 0.04% | 0.0% |
| 5 | 0.3748 | 0.02% | 0.0% | 0.09% | 0.0% | 0.12% | 0.0% |
| 6 | 0.2249 | 0.36% | 0.0% | 0.23% | 0.0% | 0.50% | 0.0% |
| 7 | 0.0750 | 1.38% | 0.0% | 1.14% | 0.0% | 2.03% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.10% | 100.0% |
| simultaneous_previous_round | 0.10% | 100.0% |
| simultaneous_last_best_responses | 0.13% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.06% | 0.0% | 0.10% | 0.0% | 0.04% | 0.0% |
| 2 | 0.8247 | 0.07% | 0.0% | 0.08% | 0.0% | 0.06% | 0.0% |
| 3 | 0.6747 | 0.07% | 0.0% | 0.05% | 0.0% | 0.09% | 0.0% |
| 4 | 0.5248 | 0.02% | 0.0% | 0.03% | 0.0% | 0.04% | 0.0% |
| 5 | 0.3748 | 0.02% | 0.0% | 0.09% | 0.0% | 0.12% | 0.0% |
| 6 | 0.2249 | 0.36% | 0.0% | 0.23% | 0.0% | 0.50% | 0.0% |
| 7 | 0.0750 | 1.37% | 0.0% | 1.14% | 0.0% | 2.02% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | -8.72e-05 [-2.4e-04, 6.6e-05] |
| 1 | 14 | 128 | -8.90e-05 [-2.4e-04, 6.4e-05] |
| 2 | 10 | 64 | 1.75e-05 [-1.0e-04, 1.4e-04] |
| 2 | 10 | 128 | 1.89e-05 [-1.0e-04, 1.4e-04] |
| 3 | 10 | 64 | 2.32e-04 [-6.7e-05, 5.3e-04] |
| 3 | 10 | 128 | 2.22e-04 [-7.7e-05, 5.2e-04] |
| 4 | 13 | 64 | 5.27e-05 [-7.6e-05, 1.8e-04] |
| 4 | 13 | 128 | 5.40e-05 [-7.5e-05, 1.8e-04] |
| 5 | 10 | 64 | -1.06e-04 [-3.3e-04, 1.2e-04] |
| 5 | 10 | 128 | -1.10e-04 [-3.3e-04, 1.1e-04] |
| 6 | 11 | 64 | 2.69e-05 [-1.5e-04, 2.0e-04] |
| 6 | 11 | 128 | 2.95e-05 [-1.5e-04, 2.1e-04] |
| 7 | 10 | 64 | -3.50e-05 [-1.2e-04, 4.7e-05] |
| 7 | 10 | 128 | -3.35e-05 [-1.2e-04, 4.8e-05] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


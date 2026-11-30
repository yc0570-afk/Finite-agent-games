# Simultaneous fictitious play (cara, 10 players)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of at most 40.

Simultaneous fictitious play (Han, Hu and Long 2020) with outer damping eta = 0.4 (package 20261125a): in every round each player computes a converged best response against the profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every player's policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta; eta = 1 is the undamped scheme. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the other schemes. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic constant Nash (evaluation only); ideal simultaneous scheme (exact best responses from the initial mean efforts) for comparison.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.4 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.4) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 20, 21, 20, 20, 20, 22, 20, 20, 20 | P1, P2, P10 | P1: 1.70e-02 (2.9e-03) | 4.02e-02 (5.3e-03) | - | 66.67% | 640.00% | 51.79% | 51.90% | 22.86% | 277 |
| 2 | 11, 12, 10, 10, 11, 13, 15, 15, 10, 10 | P10 | P10: 7.32e-03 (1.1e-03) | 2.25e-02 (4.4e-03) | - | 66.67% | 441.36% | 37.03% | 37.07% | 16.45% | 124 |
| 3 | 12, 14, 12, 11, 11, 10, 11, 10, 10, 10 | none | P1: 4.08e-03 (2.0e-03) | 1.51e-02 (3.7e-03) | - | 66.67% | 285.66% | 26.53% | 26.47% | 12.39% | 144 |
| 4 | 11, 10, 10, 11, 12, 13, 13, 10, 10, 10 | P1 | P1: 5.54e-03 (1.7e-03) | 9.72e-03 (3.1e-03) | - | 66.67% | 171.40% | 19.37% | 19.13% | 9.25% | 177 |
| 5 | 10, 11, 12, 10, 13, 13, 14, 10, 10, 10 | none | P1: 2.38e-03 (1.4e-03) | 4.53e-03 (2.6e-03) | - | 41.14% | 166.19% | 14.19% | 13.85% | 6.84% | 222 |
| 6 | 10, 15, 11, 12, 11, 15, 14, 10, 10, 10 | none | P2: 2.13e-03 (1.0e-03) | 4.69e-03 (2.2e-03) | - | 46.54% | 140.52% | 10.29% | 10.02% | 4.78% | 226 |
| 7 | 13, 11, 10, 10, 10, 11, 20, 10, 10, 10 | none | P7: 7.20e-04 (7.6e-04) | 3.07e-04 (1.8e-03) | - | 47.15% | 117.89% | 7.42% | 7.23% | 3.49% | 277 |
| 8 | 10, 11, 10, 16, 11, 10, 10, 10, 10, 10 | none | P2: 7.09e-04 (7.2e-04) | 1.80e-03 (1.6e-03) | - | 29.45% | 73.63% | 5.49% | 5.30% | 2.87% | 235 |
| 9 | 10, 14, 11, 12, 10, 12, 10, 10, 10, 10 | none | P3: 8.80e-04 (5.3e-04) | 2.99e-03 (1.3e-03) | - | 17.67% | 44.18% | 4.12% | 3.94% | 2.22% | 252 |
| 10 | 10, 11, 10, 12, 11, 10, 10, 10, 10, 10 | none | P3: 4.50e-04 (4.2e-04) | 1.32e-03 (1.0e-03) | - | 10.60% | 26.51% | 3.15% | 2.96% | 1.79% | 261 |
| 11 | 10, 14, 10, 12, 10, 12, 10, 10, 10, 10 | none | P1: 1.91e-04 (4.2e-04) | 9.88e-05 (9.3e-04) | - | 6.36% | 15.90% | 2.48% | 2.24% | 1.52% | 324 |
| 12 | 10, 10, 12, 12, 10, 10, 10, 10, 10, 10 | none | P1: 9.44e-04 (4.9e-04) | -2.13e-04 (8.6e-04) | - | 3.82% | 10.08% | 1.93% | 1.71% | 1.15% | 351 |
| 13 | 10, 10, 10, 10, 12, 11, 10, 10, 10, 10 | none | P2: 4.67e-04 (3.9e-04) | 3.52e-04 (7.7e-04) | - | 2.99% | 7.84% | 1.49% | 1.30% | 0.90% | 376 |
| 14 | 10, 11, 16, 10, 10, 10, 10, 10, 10, 10 | none | P2: 4.75e-04 (3.5e-04) | 7.89e-05 (6.3e-04) | - | 2.72% | 7.09% | 1.17% | 1.00% | 0.70% | 410 |
| 15 | 12, 11, 10, 12, 10, 10, 10, 10, 10, 10 | none | P3: 8.04e-05 (1.5e-04) | -1.67e-04 (4.2e-04) | - | 1.75% | 4.50% | 1.02% | 0.77% | 0.84% | 479 |
| 16 | 13, 12, 12, 11, 10, 13, 10, 10, 10, 10 | none | P1: 1.60e-04 (2.8e-04) | -5.94e-04 (4.4e-04) | - | 1.42% | 3.62% | 0.83% | 0.59% | 0.57% | 464 |
| 17 | 10, 12, 10, 10, 10, 10, 10, 10, 10, 10 | none | P4: 3.35e-04 (2.7e-04) | 2.90e-04 (4.7e-04) | - | 1.07% | 2.73% | 0.68% | 0.46% | 0.53% | 501 |
| 18 | 13, 17, 10, 11, 10, 10, 10, 10, 10, 10 | none | P3: 1.24e-04 (1.2e-04) | -9.93e-05 (4.0e-04) | - | 0.90% | 2.25% | 0.56% | 0.35% | 0.42% | 564 |
| 19 | 14, 10, 11, 10, 13, 10, 10, 10, 10, 10 | none | P6: 2.47e-04 (1.4e-04) | 1.56e-04 (2.8e-04) | - | 1.23% | 3.10% | 0.45% | 0.27% | 0.32% | 538 |
| 20 | 10, 11, 10, 14, 11, 14, 10, 10, 10, 10 | none | P4: 1.72e-04 (2.0e-04) | -8.16e-05 (3.6e-04) | - | 1.05% | 2.64% | 0.42% | 0.21% | 0.46% | 511 |
| 21 | 10, 10, 10, 11, 10, 10, 10, 10, 10, 10 | none | P1: 2.76e-04 (2.1e-04) | 1.51e-04 (3.2e-04) | - | 0.30% | 0.75% | 0.37% | 0.16% | 0.32% | 435 |
| 22 | 10, 10, 10, 10, 14, 12, 10, 10, 10, 10 | none | P4: 1.09e-04 (1.8e-04) | -5.48e-04 (3.1e-04) | - | 0.48% | 1.21% | 0.28% | 0.13% | 0.23% | 407 |
| 23 | 13, 10, 10, 10, 10, 12, 10, 10, 10, 10 | none | P4: 8.62e-05 (8.9e-05) | -1.94e-04 (2.5e-04) | - | 0.31% | 0.77% | 0.28% | 0.10% | 0.29% | 451 |
| 24 | 14, 10, 10, 12, 10, 10, 10, 10, 10, 10 | none | P6: 3.07e-05 (3.0e-07) | -2.42e-04 (2.9e-04) | - | 0.16% | 0.39% | 0.25% | 0.08% | 0.27% | 453 |
| 25 | 12, 10, 10, 14, 12, 10, 10, 10, 10, 10 | none | P4: 5.36e-05 (1.4e-04) | -3.83e-04 (3.2e-04) | - | 0.49% | 1.23% | 0.25% | 0.06% | 0.33% | 489 |
| 26 | 10, 12, 12, 10, 10, 10, 10, 10, 10, 10 | none | P1: 1.82e-04 (1.8e-04) | 9.92e-05 (2.9e-04) | - | 0.66% | 1.63% | 0.25% | 0.05% | 0.30% | 422 |
| 27 | 10, 10, 12, 10, 10, 10, 10, 10, 10, 10 | none | P6: 7.33e-05 (5.3e-07) | 1.07e-07 (1.6e-04) | - | 0.17% | 0.42% | 0.25% | 0.04% | 0.29% | 432 |
| 28 | 10, 10, 15, 10, 10, 10, 10, 10, 10, 10 | none | P2: 1.10e-04 (7.3e-05) | -1.20e-04 (2.5e-04) | - | 0.25% | 0.62% | 0.24% | 0.03% | 0.25% | 471 |
| 29 | 10, 12, 10, 10, 10, 10, 10, 10, 10, 10 | none | P1: 1.13e-04 (4.4e-07) | 2.91e-04 (1.7e-04) | - | 0.11% | 0.27% | 0.24% | 0.02% | 0.26% | 410 |
| 30 | 14, 10, 10, 10, 14, 10, 10, 10, 10, 10 | none | P3: 2.13e-04 (1.9e-04) | -5.22e-05 (2.9e-04) | - | 0.27% | 0.69% | 0.19% | 0.02% | 0.22% | 481 |
| 31 | 14, 17, 11, 10, 11, 10, 10, 10, 10, 10 | none | P6: 8.83e-05 (9.4e-07) | -4.48e-05 (2.6e-04) | - | 0.20% | 0.51% | 0.20% | 0.01% | 0.27% | 509 |
| 32 | 10, 10, 12, 10, 11, 11, 10, 10, 10, 10 | none | P2: 6.45e-05 (1.1e-04) | -1.79e-04 (3.4e-04) | - | 0.40% | 1.01% | 0.29% | 0.01% | 0.48% | 421 |
| 33 | 11, 17, 10, 15, 10, 10, 10, 10, 10, 10 | none | P6: 6.21e-05 (1.0e-04) | -3.22e-04 (2.4e-04) | - | 0.29% | 0.73% | 0.21% | 0.01% | 0.18% | 540 |
| 34 | 15, 10, 10, 10, 10, 12, 10, 10, 10, 10 | none | P2: 5.36e-05 (4.0e-07) | 5.84e-05 (1.6e-04) | - | 0.25% | 0.61% | 0.19% | 0.01% | 0.18% | 545 |
| 35 | 10, 11, 10, 14, 10, 11, 10, 10, 10, 10 | none | P2: 5.97e-05 (2.9e-07) | -1.06e-04 (1.8e-04) | - | 0.12% | 0.31% | 0.18% | 0.00% | 0.21% | 501 |
| 36 | 10, 10, 10, 17, 10, 12, 10, 10, 10, 10 | none | P3: 1.10e-04 (9.4e-05) | 5.42e-05 (2.1e-04) | - | 0.19% | 0.47% | 0.17% | 0.00% | 0.20% | 569 |
| 37 | 14, 10, 11, 11, 10, 11, 10, 10, 10, 10 | none | P3: 1.75e-04 (1.7e-04) | 3.72e-04 (2.1e-04) | - | 0.10% | 0.25% | 0.19% | 0.00% | 0.24% | 495 |
| 38 | 10, 13, 14, 11, 12, 10, 10, 10, 10, 10 | none | P2: 1.65e-04 (1.4e-04) | -6.03e-04 (3.5e-04) | - | 0.39% | 0.98% | 0.19% | 0.00% | 0.25% | 470 |
| 39 | 10, 12, 10, 10, 10, 10, 10, 10, 10, 10 | none | P6: 1.11e-04 (1.2e-04) | -4.89e-05 (1.8e-04) | - | 0.16% | 0.40% | 0.19% | 0.00% | 0.20% | 481 |
| 40 | 10, 10, 10, 12, 10, 11, 10, 10, 10, 10 | none | P6: 1.13e-04 (1.2e-04) | 1.26e-04 (2.8e-04) | - | 0.20% | 0.51% | 0.17% | 0.00% | 0.19% | 441 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 17, 17, 17, 17, 17, 17, 17, 17, 17, 17.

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
| simultaneous_final | 0.17% | 100.0% |
| simultaneous_previous_round | 0.19% | 100.0% |
| simultaneous_last_best_responses | 0.19% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.17% | 0.0% | 0.22% | 0.0% | 0.15% | 0.0% |
| 2 | 0.8118 | 0.06% | 0.0% | 0.09% | 0.0% | 0.04% | 0.0% |
| 3 | 0.6441 | 0.07% | 0.0% | 0.07% | 0.0% | 0.08% | 0.0% |
| 4 | 0.4724 | 0.22% | 0.0% | 0.17% | 0.0% | 0.31% | 0.0% |
| 5 | 0.2968 | 0.26% | 0.0% | 0.31% | 0.0% | 0.20% | 0.0% |
| 6 | 0.1171 | 1.25% | 0.0% | 1.06% | 0.0% | 1.53% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.17% | 100.0% |
| simultaneous_previous_round | 0.19% | 100.0% |
| simultaneous_last_best_responses | 0.19% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.16% | 0.0% | 0.22% | 0.0% | 0.15% | 0.0% |
| 2 | 0.8118 | 0.06% | 0.0% | 0.09% | 0.0% | 0.04% | 0.0% |
| 3 | 0.6441 | 0.07% | 0.0% | 0.07% | 0.0% | 0.08% | 0.0% |
| 4 | 0.4724 | 0.22% | 0.0% | 0.17% | 0.0% | 0.30% | 0.0% |
| 5 | 0.2968 | 0.26% | 0.0% | 0.31% | 0.0% | 0.20% | 0.0% |
| 6 | 0.1171 | 1.24% | 0.0% | 1.06% | 0.0% | 1.52% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | 2.41e-05 [-4.7e-05, 9.5e-05] |
| 1 | 14 | 128 | 2.34e-05 [-4.7e-05, 9.4e-05] |
| 2 | 10 | 64 | -9.54e-05 [-1.6e-04, -3.1e-05] |
| 2 | 10 | 128 | -9.43e-05 [-1.6e-04, -2.9e-05] |
| 3 | 10 | 64 | 5.82e-05 [-1.2e-04, 2.4e-04] |
| 3 | 10 | 128 | 5.27e-05 [-1.2e-04, 2.3e-04] |
| 4 | 10 | 64 | 2.44e-05 [-4.2e-05, 9.1e-05] |
| 4 | 10 | 128 | 2.35e-05 [-4.3e-05, 9.0e-05] |
| 5 | 10 | 64 | -4.10e-05 [-1.4e-04, 5.3e-05] |
| 5 | 10 | 128 | -3.95e-05 [-1.3e-04, 5.5e-05] |
| 6 | 11 | 64 | -4.02e-05 [-1.5e-04, 6.8e-05] |
| 6 | 11 | 128 | -4.25e-05 [-1.5e-04, 6.6e-05] |
| 7 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 7 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


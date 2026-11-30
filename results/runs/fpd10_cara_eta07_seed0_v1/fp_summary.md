# Damped simultaneous fictitious play (cara, 10 players, eta = 0.7)

Mode **formal**, seed 0, status **complete**, 20 completed rounds of 20.

Damped simultaneous fictitious play, eta = 0.7: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 20 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic constant Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use fresh value-only critics.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.7 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.7) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 20, 21, 20, 20, 20, 22, 20, 20, 20 | P1, P2, P10 | P1: 1.70e-02 (2.9e-03) | 4.02e-02 (5.3e-03) | - | 233.33% | 640.00% | 36.50% | 36.69% | 22.86% | 245 |
| 2 | 13, 11, 10, 13, 19, 19, 14, 10, 10, 10 | P10 | P10: 5.23e-03 (7.2e-04) | 1.31e-02 (3.5e-03) | - | 230.21% | 328.87% | 19.36% | 19.35% | 12.75% | 122 |
| 3 | 14, 21, 18, 13, 14, 13, 17, 10, 10, 10 | P8 | P2: 1.96e-03 (1.4e-03) | 1.38e-03 (2.9e-03) | - | 69.06% | 98.66% | 11.11% | 11.04% | 10.42% | 151 |
| 4 | 12, 12, 13, 13, 17, 19, 10, 10, 10, 10 | none | P7: 1.73e-03 (9.5e-04) | 2.20e-03 (2.4e-03) | - | 133.30% | 190.43% | 8.03% | 8.05% | 9.98% | 166 |
| 5 | 15, 12, 14, 13, 15, 13, 14, 10, 10, 10 | none | P4: 3.09e-03 (1.2e-03) | 7.89e-03 (3.0e-03) | - | 56.76% | 65.23% | 7.63% | 7.82% | 11.87% | 150 |
| 6 | 12, 14, 14, 17, 16, 15, 10, 10, 10, 10 | none | P6: 1.61e-03 (1.3e-03) | 4.90e-03 (3.1e-03) | - | 150.32% | 326.86% | 8.67% | 9.14% | 14.36% | 195 |
| 7 | 13, 13, 18, 14, 16, 15, 14, 12, 10, 10 | none | P3: 2.82e-03 (1.4e-03) | 5.72e-03 (3.5e-03) | - | 78.19% | 83.67% | 10.13% | 10.96% | 17.12% | 219 |
| 8 | 14, 15, 20, 15, 16, 10, 10, 10, 10, 10 | none | P6: 2.31e-03 (1.4e-03) | 7.84e-03 (3.8e-03) | - | 233.43% | 379.73% | 13.34% | 14.55% | 22.17% | 265 |
| 9 | 14, 14, 16, 15, 17, 17, 16, 16, 15, 10 | P2, P7 | P2: 5.96e-03 (1.7e-03) | 2.05e-02 (4.6e-03) | - | 91.59% | 93.96% | 16.32% | 18.07% | 27.06% | 241 |
| 10 | 20, 15, 24, 19, 19, 10, 10, 10, 10, 10 | P7, P8 | P3: 5.58e-03 (1.9e-03) | 3.07e-02 (4.8e-03) | - | 233.35% | 705.79% | 23.29% | 26.01% | 37.43% | 308 |
| 11 | 15, 16, 15, 15, 21, 29, 17, 14, 14, 17 | P3, P5, P6 | P5: 1.36e-02 (2.4e-03) | 5.56e-02 (6.1e-03) | - | 100.00% | 100.00% | 29.65% | 33.46% | 47.26% | 368 |
| 12 | 39, 24, 50, 19, 10, 29, 15, 13, 10, 10 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P4: 1.61e-02 (2.4e-03) | 9.52e-02 (6.2e-03) | - | 233.33% | 1136.48% | 43.28% | 48.43% | 66.86% | 588 |
| 13 | 17, 18, 37, 16, 42, 33, 16, 14, 35, 15 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P4: 2.99e-02 (3.1e-03) | 2.04e-01 (8.4e-03) | - | 90.89% | 93.45% | 53.17% | 58.69% | 81.24% | 504 |
| 14 | 50, 23, 10, 10, 24, 33, 18, 18, 16, 12 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P7: 3.12e-02 (1.5e-03) | 2.77e-01 (6.9e-03) | - | 233.34% | 1760.88% | 64.73% | 67.69% | 96.35% | 586 |
| 15 | 38, 38, 36, 39, 32, 33, 36, 19, 31, 17 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P1: 5.88e-02 (4.0e-03) | 3.65e-01 (9.7e-03) | - | 79.65% | 84.84% | 68.95% | 70.53% | 100.86% | 476 |
| 16 | 10, 10, 10, 10, 38, 10, 25, 10, 20, 16 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P4: 4.36e-02 (2.3e-03) | 3.66e-01 (7.0e-03) | - | 233.36% | 1845.15% | 69.49% | 69.79% | 99.99% | 441 |
| 17 | 41, 44, 40, 25, 34, 60, 34, 52, 33, 36 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P1: 6.02e-02 (4.1e-03) | 3.14e-01 (9.5e-03) | - | 70.40% | 77.26% | 68.57% | 68.76% | 97.68% | 700 |
| 18 | 10, 10, 10, 11, 10, 26, 11, 10, 10, 17 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P5: 3.91e-02 (2.1e-03) | 3.50e-01 (7.0e-03) | - | 233.36% | 1783.36% | 70.24% | 70.27% | 99.99% | 312 |
| 19 | 33, 36, 17, 49, 46, 35, 18, 25, 18, 14 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P1: 6.68e-02 (4.2e-03) | 3.19e-01 (9.5e-03) | - | 71.33% | 78.04% | 69.00% | 69.82% | 98.36% | 560 |
| 20 | 10, 10, 10, 10, 10, 33, 15, 10, 31, 17 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P5: 4.31e-02 (2.1e-03) | 3.47e-01 (7.0e-03) | - | 233.35% | 1780.58% | 70.30% | 70.24% | 100.00% | 379 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 8, 8, 8, 8, 8, 8, 8, 8, 8, 8.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 20 | 0 | 0 | 0 | 0 |
| 2 | 20 | 0 | 0 | 0 | 0 |
| 3 | 20 | 0 | 0 | 0 | 0 |
| 4 | 20 | 0 | 0 | 0 | 0 |
| 5 | 20 | 0 | 0 | 0 | 0 |
| 6 | 20 | 0 | 0 | 0 | 0 |
| 7 | 20 | 0 | 0 | 0 | 0 |
| 8 | 20 | 0 | 0 | 0 | 0 |
| 9 | 20 | 0 | 0 | 0 | 0 |
| 10 | 20 | 0 | 0 | 0 | 0 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final accuracy on held-out Nash-law states (24000 games, 64 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 70.29% | 0.0% |
| simultaneous_previous_round | 69.03% | 0.0% |
| simultaneous_last_best_responses | 99.99% | 0.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 72.64% | 0.0% | 8.85% | 0.0% | 100.00% | 97.6% |
| 2 | 0.8118 | 70.22% | 0.0% | 1.26% | 0.0% | 99.99% | 92.0% |
| 3 | 0.6441 | 65.37% | 0.0% | 15.64% | 0.0% | 100.00% | 95.8% |
| 4 | 0.4724 | 56.96% | 0.0% | 43.48% | 0.0% | 99.98% | 92.3% |
| 5 | 0.2968 | 38.15% | 0.0% | 106.16% | 0.0% | 99.94% | 89.2% |
| 6 | 0.1171 | 42.40% | 0.0% | 374.52% | 0.0% | 100.00% | 100.0% |
| 7 | 0.0000 | abs 1.53e-01 | 0.0% | abs 5.09e-01 | 0.0% | abs 7.99e-05 | 99.2% |
| 8 | 0.0000 | abs 1.38e-01 | 0.0% | abs 4.60e-01 | 0.0% | abs 4.03e-04 | 92.1% |
| 9 | 0.0000 | abs 1.22e-01 | 0.0% | abs 4.08e-01 | 0.0% | abs 2.89e-05 | 99.5% |
| 10 | 0.0000 | abs 1.09e-01 | 0.0% | abs 3.64e-01 | 0.0% | abs 5.96e-06 | 99.3% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 70.29% | 0.0% |
| simultaneous_previous_round | 69.04% | 0.0% |
| simultaneous_last_best_responses | 99.99% | 0.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 72.64% | 0.0% | 8.85% | 0.0% | 100.00% | 97.6% |
| 2 | 0.8118 | 70.22% | 0.0% | 1.26% | 0.0% | 99.99% | 92.1% |
| 3 | 0.6441 | 65.37% | 0.0% | 15.64% | 0.0% | 100.00% | 95.8% |
| 4 | 0.4724 | 56.96% | 0.0% | 43.49% | 0.0% | 99.98% | 92.3% |
| 5 | 0.2968 | 38.15% | 0.0% | 106.17% | 0.0% | 99.95% | 89.3% |
| 6 | 0.1171 | 42.41% | 0.0% | 374.54% | 0.0% | 100.00% | 100.0% |
| 7 | 0.0000 | abs 1.53e-01 | 0.0% | abs 5.09e-01 | 0.0% | abs 7.97e-05 | 99.2% |
| 8 | 0.0000 | abs 1.38e-01 | 0.0% | abs 4.60e-01 | 0.0% | abs 4.01e-04 | 92.1% |
| 9 | 0.0000 | abs 1.22e-01 | 0.0% | abs 4.08e-01 | 0.0% | abs 2.88e-05 | 99.5% |
| 10 | 0.0000 | abs 1.09e-01 | 0.0% | abs 3.64e-01 | 0.0% | abs 5.97e-06 | 99.3% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 24 | 64 | -6.57e-02 [-6.9e-02, -6.2e-02] |
| 1 | 24 | 128 | -6.57e-02 [-6.9e-02, -6.2e-02] |
| 2 | 23 | 64 | -5.59e-02 [-5.9e-02, -5.3e-02] |
| 2 | 23 | 128 | -5.59e-02 [-5.9e-02, -5.3e-02] |
| 3 | 20 | 64 | -4.73e-02 [-5.0e-02, -4.4e-02] |
| 3 | 20 | 128 | -4.73e-02 [-5.0e-02, -4.4e-02] |
| 4 | 21 | 64 | -3.80e-02 [-4.1e-02, -3.5e-02] |
| 4 | 21 | 128 | -3.80e-02 [-4.1e-02, -3.5e-02] |
| 5 | 19 | 64 | -3.23e-02 [-3.5e-02, -3.0e-02] |
| 5 | 19 | 128 | -3.23e-02 [-3.5e-02, -3.0e-02] |
| 6 | 15 | 64 | -2.61e-02 [-2.8e-02, -2.4e-02] |
| 6 | 15 | 128 | -2.61e-02 [-2.8e-02, -2.4e-02] |
| 7 | 15 | 64 | -2.21e-02 [-2.4e-02, -2.0e-02] |
| 7 | 15 | 128 | -2.21e-02 [-2.4e-02, -2.0e-02] |
| 8 | 15 | 64 | -1.85e-02 [-2.0e-02, -1.7e-02] |
| 8 | 15 | 128 | -1.85e-02 [-2.0e-02, -1.7e-02] |
| 9 | 21 | 64 | -1.48e-02 [-1.7e-02, -1.3e-02] |
| 9 | 21 | 128 | -1.48e-02 [-1.7e-02, -1.3e-02] |
| 10 | 20 | 64 | -1.03e-02 [-1.2e-02, -8.8e-03] |
| 10 | 20 | 128 | -1.03e-02 [-1.2e-02, -8.8e-03] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


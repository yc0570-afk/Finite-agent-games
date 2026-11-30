# Damped simultaneous fictitious play (linear, 10 players, eta = 0.55)

Mode **formal**, seed 0, status **complete**, 20 completed rounds of 20.

Damped simultaneous fictitious play, eta = 0.55: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 20 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic Tullock Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use fresh value-only critics.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.55 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.55) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 23, 20, 22, 20, 22, 20, 20, 20, 20 | P1, P2, P3 | P1: 2.64e-02 (4.2e-03) | 6.90e-02 (8.6e-03) | - | 50.67% | 65.12% | 47.22% | 47.29% | 42.48% | 260 |
| 2 | 17, 18, 15, 16, 23, 11, 10, 10, 10, 11 | P5, P8, P9, P10 | P10: 2.35e-02 (2.6e-03) | 9.68e-02 (8.7e-03) | - | 122.22% | 813.99% | 40.26% | 40.32% | 51.54% | 145 |
| 3 | 19, 15, 16, 26, 18, 24, 40, 15, 35, 36 | P1, P2, P3, P4, P8 | P3: 1.81e-02 (3.8e-03) | 1.01e-01 (1.1e-02) | - | 52.96% | 67.18% | 34.93% | 34.90% | 57.98% | 487 |
| 4 | 33, 17, 24, 20, 10, 10, 22, 26, 12, 10 | P3, P4, P5, P6, P7, P8, P9, P10 | P6: 2.02e-02 (3.2e-03) | 1.53e-01 (9.8e-03) | - | 122.22% | 1115.17% | 40.10% | 40.14% | 68.82% | 339 |
| 5 | 18, 18, 16, 16, 23, 43, 34, 30, 35, 32 | P1, P2, P3, P4, P5, P8 | P5: 2.91e-02 (4.2e-03) | 1.60e-01 (1.2e-02) | - | 58.87% | 72.24% | 37.42% | 37.37% | 67.27% | 501 |
| 6 | 20, 29, 34, 11, 10, 10, 10, 10, 14, 14 | P1, P3, P4, P5, P6, P7, P8, P9, P10 | P7: 2.92e-02 (2.9e-03) | 2.06e-01 (1.0e-02) | - | 122.22% | 1098.18% | 43.12% | 43.12% | 75.75% | 510 |
| 7 | 21, 17, 22, 37, 42, 16, 16, 44, 36, 35 | P1, P2, P3, P4, P5, P6, P8, P9 | P2: 2.49e-02 (4.1e-03) | 1.81e-01 (1.2e-02) | - | 57.71% | 71.28% | 39.51% | 39.67% | 69.72% | 656 |
| 8 | 23, 43, 38, 10, 10, 10, 10, 34, 15, 13 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P8: 3.05e-02 (2.8e-03) | 2.11e-01 (1.0e-02) | - | 122.22% | 1230.52% | 45.11% | 45.36% | 78.11% | 652 |
| 9 | 22, 37, 36, 33, 16, 36, 46, 30, 28, 30 | P1, P2, P3, P4, P5, P6, P8, P10 | P4: 2.91e-02 (4.4e-03) | 1.72e-01 (1.2e-02) | - | 57.63% | 71.21% | 41.10% | 41.34% | 71.79% | 808 |
| 10 | 35, 16, 46, 10, 10, 10, 36, 19, 14, 15 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P8: 3.30e-02 (2.7e-03) | 2.32e-01 (1.0e-02) | - | 122.22% | 1256.86% | 46.65% | 47.01% | 80.16% | 746 |
| 11 | 30, 16, 35, 41, 34, 33, 26, 34, 20, 21 | P1, P2, P3, P4, P5, P6, P7, P8, P9 | P3: 3.20e-02 (4.5e-03) | 1.93e-01 (1.3e-02) | - | 56.72% | 70.44% | 42.25% | 42.57% | 73.27% | 872 |
| 12 | 33, 35, 15, 10, 10, 10, 10, 20, 18, 18 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P6: 3.33e-02 (3.2e-03) | 2.49e-01 (1.0e-02) | - | 122.27% | 1268.04% | 47.80% | 48.02% | 81.71% | 746 |
| 13 | 36, 36, 16, 44, 33, 32, 43, 27, 29, 27 | P1, P2, P3, P4, P5, P6, P7, P8, P10 | P2: 3.29e-02 (4.4e-03) | 2.03e-01 (1.3e-02) | - | 56.70% | 70.42% | 42.92% | 43.26% | 73.67% | 821 |
| 14 | 17, 33, 14, 10, 10, 10, 28, 23, 18, 10 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P7: 3.42e-02 (2.9e-03) | 2.46e-01 (1.0e-02) | - | 122.26% | 1251.84% | 48.21% | 48.54% | 81.75% | 643 |
| 15 | 19, 35, 34, 16, 31, 32, 33, 28, 35, 17 | P1, P2, P3, P4, P5, P6, P7, P8 | P3: 3.86e-02 (4.7e-03) | 2.10e-01 (1.3e-02) | - | 56.11% | 69.91% | 43.17% | 43.60% | 74.00% | 791 |
| 16 | 16, 41, 13, 10, 10, 10, 19, 22, 16, 27 | P1, P2, P4, P5, P6, P7, P8, P9, P10 | P10: 3.57e-02 (2.3e-03) | 2.40e-01 (1.0e-02) | - | 122.26% | 1254.45% | 48.42% | 48.81% | 82.08% | 790 |
| 17 | 33, 37, 19, 15, 33, 30, 16, 31, 36, 25 | P1, P2, P3, P4, P5, P6, P7, P8, P9 | P3: 3.73e-02 (4.7e-03) | 2.10e-01 (1.3e-02) | - | 56.16% | 69.96% | 43.18% | 43.79% | 74.02% | 873 |
| 18 | 19, 28, 14, 10, 10, 10, 28, 24, 15, 16 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P9: 3.12e-02 (2.6e-03) | 2.34e-01 (1.0e-02) | - | 122.26% | 1251.40% | 48.42% | 48.96% | 82.13% | 588 |
| 19 | 23, 18, 37, 17, 35, 16, 21, 15, 31, 16 | P1, P2, P3, P4, P5, P6, P7, P8 | P1: 2.67e-02 (4.1e-03) | 2.01e-01 (1.3e-02) | - | 55.72% | 69.58% | 43.46% | 43.89% | 74.65% | 726 |
| 20 | 21, 32, 13, 10, 10, 10, 21, 10, 10, 17 | P3, P4, P5, P6, P7, P8, P9, P10 | P5: 3.70e-02 (3.3e-03) | 2.35e-01 (1.0e-02) | - | 122.26% | 1253.35% | 48.73% | 49.05% | 82.74% | 667 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 11, 11, 11, 11, 11, 11, 11, 11, 11, 11.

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
| simultaneous_final | 48.71% | 0.0% |
| simultaneous_previous_round | 43.43% | 0.0% |
| simultaneous_last_best_responses | 82.71% | 0.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 37.67% | 0.0% | 6.39% | 0.0% | 63.26% | 0.0% |
| 2 | 0.8247 | 47.44% | 0.0% | 6.90% | 0.0% | 80.63% | 0.0% |
| 3 | 0.6747 | 58.21% | 0.0% | 7.14% | 0.0% | 100.00% | 100.0% |
| 4 | 0.5248 | 51.52% | 0.0% | 7.95% | 0.0% | 100.00% | 98.0% |
| 5 | 0.3748 | 38.47% | 0.0% | 36.84% | 0.0% | 100.00% | 97.2% |
| 6 | 0.2249 | 9.19% | 0.0% | 102.36% | 0.0% | 99.99% | 94.4% |
| 7 | 0.0750 | 142.34% | 0.0% | 438.54% | 0.0% | 100.00% | 99.1% |
| 8 | 0.0000 | abs 1.60e-01 | 0.0% | abs 3.56e-01 | 0.0% | abs 7.55e-04 | 89.1% |
| 9 | 0.0000 | abs 1.37e-01 | 0.0% | abs 3.04e-01 | 0.0% | abs 4.11e-04 | 93.5% |
| 10 | 0.0000 | abs 1.20e-01 | 0.0% | abs 2.67e-01 | 0.0% | abs 6.37e-05 | 99.6% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 48.71% | 0.0% |
| simultaneous_previous_round | 43.43% | 0.0% |
| simultaneous_last_best_responses | 82.71% | 0.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 37.67% | 0.0% | 6.39% | 0.0% | 63.26% | 0.0% |
| 2 | 0.8247 | 47.44% | 0.0% | 6.90% | 0.0% | 80.63% | 0.0% |
| 3 | 0.6747 | 58.22% | 0.0% | 7.14% | 0.0% | 100.00% | 100.0% |
| 4 | 0.5248 | 51.52% | 0.0% | 7.95% | 0.0% | 100.00% | 98.0% |
| 5 | 0.3748 | 38.47% | 0.0% | 36.84% | 0.0% | 100.00% | 97.3% |
| 6 | 0.2249 | 9.19% | 0.0% | 102.36% | 0.0% | 99.99% | 94.4% |
| 7 | 0.0750 | 142.34% | 0.0% | 438.54% | 0.0% | 100.00% | 99.1% |
| 8 | 0.0000 | abs 1.60e-01 | 0.0% | abs 3.56e-01 | 0.0% | abs 7.54e-04 | 89.1% |
| 9 | 0.0000 | abs 1.37e-01 | 0.0% | abs 3.04e-01 | 0.0% | abs 4.09e-04 | 93.5% |
| 10 | 0.0000 | abs 1.20e-01 | 0.0% | abs 2.67e-01 | 0.0% | abs 6.35e-05 | 99.6% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 21 | 64 | -2.28e-02 [-2.6e-02, -2.0e-02] |
| 1 | 21 | 128 | -2.28e-02 [-2.6e-02, -2.0e-02] |
| 2 | 36 | 64 | -2.92e-02 [-3.3e-02, -2.6e-02] |
| 2 | 36 | 128 | -2.92e-02 [-3.3e-02, -2.6e-02] |
| 3 | 37 | 64 | -3.63e-02 [-4.0e-02, -3.3e-02] |
| 3 | 37 | 128 | -3.63e-02 [-4.0e-02, -3.3e-02] |
| 4 | 26 | 64 | -2.89e-02 [-3.2e-02, -2.5e-02] |
| 4 | 26 | 128 | -2.89e-02 [-3.2e-02, -2.5e-02] |
| 5 | 15 | 64 | -2.49e-02 [-2.8e-02, -2.1e-02] |
| 5 | 15 | 128 | -2.49e-02 [-2.8e-02, -2.1e-02] |
| 6 | 17 | 64 | -1.97e-02 [-2.3e-02, -1.6e-02] |
| 6 | 17 | 128 | -1.97e-02 [-2.3e-02, -1.6e-02] |
| 7 | 25 | 64 | -1.87e-02 [-2.2e-02, -1.6e-02] |
| 7 | 25 | 128 | -1.87e-02 [-2.2e-02, -1.6e-02] |
| 8 | 16 | 64 | -1.46e-02 [-1.8e-02, -1.2e-02] |
| 8 | 16 | 128 | -1.46e-02 [-1.8e-02, -1.2e-02] |
| 9 | 20 | 64 | -1.14e-02 [-1.4e-02, -8.4e-03] |
| 9 | 20 | 128 | -1.14e-02 [-1.4e-02, -8.4e-03] |
| 10 | 18 | 64 | -7.89e-03 [-1.0e-02, -5.3e-03] |
| 10 | 18 | 128 | -7.89e-03 [-1.0e-02, -5.3e-03] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


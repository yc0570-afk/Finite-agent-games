# Simultaneous fictitious play (cara, 10 players)

Mode **formal**, seed 0, status **complete**, 20 completed rounds of at most 20.

Simultaneous fictitious play without averaging (Han, Hu and Long 2020): in every round each player computes a converged best response against the profile of the previous round, frozen, and all players move at once at the end of the round. Nothing is averaged: the output is the latest profile. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the other schemes. 20 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic constant Nash (evaluation only); ideal simultaneous scheme (exact best responses from the initial mean efforts) for comparison.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(S) - J_i(C) against the profile of round k - 1, S its policy of round k - 1 and C the search result: its exploitability of the previous profile. Sum of gains = the sum over players of the gain of the policy each keeps (0 if its search is rejected): the exploitability of the previous profile found by the searches, a lower estimate because a search is not an exact best response; SE from the independent per-player games; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of the player's policy in the round on the monitor states, relative.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Profile vs Nash | Ideal simultaneous | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|
| 1 | 20, 20, 21, 20, 20, 20, 22, 20, 20, 20 | P1, P10 | P1: 1.52e-02 (2.9e-03) | 3.84e-02 (5.4e-03) | - | 640.00% | 22.86% | 23.11% | 241 |
| 2 | 13, 13, 10, 14, 14, 15, 22, 10, 10, 10 | P9 | P6: 1.91e-03 (1.1e-03) | 6.26e-03 (2.7e-03) | - | 357.50% | 10.48% | 10.15% | 83 |
| 3 | 14, 13, 18, 13, 13, 13, 20, 15, 10, 10 | none | P2: 2.81e-03 (1.5e-03) | 8.59e-03 (3.7e-03) | - | 97.94% | 18.61% | 17.91% | 76 |
| 4 | 13, 14, 14, 18, 33, 10, 10, 10, 10, 10 | P1, P3, P4, P7, P8 | P3: 8.13e-03 (2.0e-03) | 4.13e-02 (4.9e-03) | - | 840.34% | 40.26% | 38.73% | 119 |
| 5 | 14, 14, 15, 20, 22, 16, 24, 19, 16, 15 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P5: 4.52e-02 (3.3e-03) | 2.80e-01 (9.0e-03) | - | 100.00% | 90.41% | 88.37% | 89 |
| 6 | 10, 10, 10, 10, 28, 19, 10, 15, 10, 11 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P3: 7.30e-02 (2.7e-03) | 5.83e-01 (7.2e-03) | - | 2334.24% | 99.99% | 100.00% | 104 |
| 7 | 15, 21, 17, 26, 29, 16, 25, 43, 24, 20 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P1: 3.73e-01 (6.1e-03) | 2.77e+00 (1.4e-02) | - | 78.70% | 98.54% | 99.99% | 155 |
| 8 | 22, 12, 12, 11, 36, 12, 12, 19, 33, 12 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P1: 5.37e-01 (6.8e-03) | 3.56e+00 (1.5e-02) | - | 93.85% | 81.88% | 91.73% | 132 |
| 9 | 51, 28, 23, 33, 14, 12, 14, 23, 19, 23 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P1: 1.22e-01 (4.6e-03) | 7.72e-01 (1.0e-02) | - | 102.25% | 75.26% | 116.82% | 179 |
| 10 | 25, 46, 27, 25, 11, 13, 12, 13, 22, 17 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P1: 5.01e-02 (3.4e-03) | 3.97e-01 (7.5e-03) | - | 199.64% | 82.57% | 100.00% | 163 |
| 11 | 18, 13, 15, 17, 13, 28, 14, 11, 14, 16 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P2: 2.27e-01 (5.2e-03) | 1.74e+00 (1.3e-02) | - | 122.41% | 66.35% | 99.99% | 102 |
| 12 | 26, 22, 25, 30, 27, 18, 14, 18, 19, 18 | P2, P3, P4, P5, P6, P7, P8, P9, P10 | P2: 4.26e-02 (2.8e-03) | 1.85e-01 (6.2e-03) | P1 | 228.18% | 54.41% | 91.73% | 109 |
| 13 | 39, 21, 23, 23, 21, 25, 24, 23, 16, 22 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P3: 2.30e-02 (2.5e-03) | 1.64e-01 (7.3e-03) | - | 96.77% | 66.65% | 116.82% | 138 |
| 14 | 49, 23, 12, 30, 10, 13, 21, 10, 25, 12 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P4: 3.80e-02 (2.5e-03) | 2.93e-01 (6.9e-03) | - | 1208.31% | 88.22% | 100.00% | 167 |
| 15 | 24, 18, 24, 30, 24, 41, 30, 46, 23, 31 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P2: 3.31e-01 (5.8e-03) | 2.38e+00 (1.4e-02) | - | 99.99% | 81.23% | 99.99% | 157 |
| 16 | 35, 32, 41, 26, 28, 27, 33, 27, 29, 31 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P6: 2.96e-02 (1.9e-03) | 2.71e-01 (6.9e-03) | - | 1189.35% | 86.27% | 91.73% | 147 |
| 17 | 49, 10, 28, 20, 40, 28, 40, 50, 40, 25 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P3: 2.30e-01 (4.9e-03) | 1.83e+00 (1.3e-02) | - | 102.26% | 85.02% | 116.82% | 178 |
| 18 | 29, 28, 28, 15, 20, 32, 27, 24, 21, 32 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P5: 5.62e-02 (2.5e-03) | 4.57e-01 (7.9e-03) | - | 271.73% | 84.07% | 100.00% | 122 |
| 19 | 37, 24, 22, 19, 16, 25, 17, 17, 10, 18 | P2, P3, P4, P5, P6, P7, P8, P9, P10 | P2: 2.04e-01 (4.8e-03) | 1.41e+00 (1.2e-02) | - | 104.04% | 88.31% | 99.99% | 135 |
| 20 | 15, 23, 33, 42, 37, 26, 33, 26, 26, 30 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P3: 6.24e-02 (2.9e-03) | 5.37e-01 (7.9e-03) | - | 333.90% | 88.51% | 91.73% | 156 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 20 | 1 | 0 | 1 | 0 |
| 2 | 20 | 0 | 0 | 0 | 0 |
| 3 | 20 | 0 | 0 | 0 | 0 |
| 4 | 20 | 0 | 0 | 0 | 0 |
| 5 | 20 | 0 | 0 | 0 | 0 |
| 6 | 20 | 0 | 0 | 0 | 0 |
| 7 | 20 | 0 | 0 | 0 | 0 |
| 8 | 20 | 0 | 0 | 0 | 0 |
| 9 | 20 | 0 | 0 | 0 | 0 |
| 10 | 20 | 0 | 0 | 0 | 0 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 12 | 1 | worse than the start | 2.934e-02 | 9.5e-03 | 0 | 1.41e+00 |

A rejected search is undone; the player keeps its policy of the previous round.

## Final accuracy on held-out Nash-law states (24000 games, 64 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 88.36% | 0.4% |
| simultaneous_previous_round | 88.45% | 0.1% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 83.54% | 35.1% | 63.87% | 5.7% |
| 2 | 0.8118 | 83.62% | 36.1% | 33.70% | 1.3% |
| 3 | 0.6441 | 85.56% | 41.9% | 36.77% | 2.1% |
| 4 | 0.4724 | 86.88% | 43.5% | 60.94% | 1.8% |
| 5 | 0.2968 | 93.00% | 46.9% | 112.37% | 2.7% |
| 6 | 0.1171 | 187.56% | 45.0% | 402.30% | 3.5% |
| 7 | 0.0000 | abs 1.90e-01 | 50.0% | abs 5.17e-01 | 3.8% |
| 8 | 0.0000 | abs 1.99e-01 | 46.8% | abs 4.87e-01 | 4.1% |
| 9 | 0.0000 | abs 1.36e-01 | 51.8% | abs 4.34e-01 | 3.6% |
| 10 | 0.0000 | abs 1.41e-01 | 52.4% | abs 4.60e-01 | 4.5% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 88.43% | 0.4% |
| simultaneous_previous_round | 88.63% | 0.1% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 83.68% | 35.4% | 63.95% | 5.7% |
| 2 | 0.8118 | 83.76% | 36.4% | 33.53% | 1.3% |
| 3 | 0.6441 | 85.69% | 42.2% | 36.65% | 2.0% |
| 4 | 0.4724 | 86.98% | 43.8% | 61.05% | 1.8% |
| 5 | 0.2968 | 93.00% | 47.2% | 112.71% | 2.6% |
| 6 | 0.1171 | 186.53% | 45.3% | 403.46% | 3.4% |
| 7 | 0.0000 | abs 1.88e-01 | 50.3% | abs 5.18e-01 | 3.8% |
| 8 | 0.0000 | abs 1.97e-01 | 47.0% | abs 4.88e-01 | 4.0% |
| 9 | 0.0000 | abs 1.35e-01 | 52.0% | abs 4.36e-01 | 3.6% |
| 10 | 0.0000 | abs 1.40e-01 | 52.7% | abs 4.61e-01 | 4.5% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 13 | 64 | -2.25e-01 [-2.3e-01, -2.2e-01] |
| 1 | 13 | 128 | -2.25e-01 [-2.3e-01, -2.2e-01] |
| 2 | 11 | 64 | -2.48e-01 [-2.5e-01, -2.4e-01] |
| 2 | 11 | 128 | -2.47e-01 [-2.5e-01, -2.4e-01] |
| 3 | 17 | 64 | -2.84e-01 [-2.9e-01, -2.8e-01] |
| 3 | 17 | 128 | -2.84e-01 [-2.9e-01, -2.8e-01] |
| 4 | 13 | 64 | -2.50e-01 [-2.5e-01, -2.5e-01] |
| 4 | 13 | 128 | -2.50e-01 [-2.5e-01, -2.5e-01] |
| 5 | 11 | 64 | -2.60e-01 [-2.6e-01, -2.6e-01] |
| 5 | 11 | 128 | -2.60e-01 [-2.6e-01, -2.6e-01] |
| 6 | 22 | 64 | -2.33e-01 [-2.4e-01, -2.3e-01] |
| 6 | 22 | 128 | -2.33e-01 [-2.4e-01, -2.3e-01] |
| 7 | 20 | 64 | -2.19e-01 [-2.2e-01, -2.2e-01] |
| 7 | 20 | 128 | -2.19e-01 [-2.2e-01, -2.2e-01] |
| 8 | 22 | 64 | -1.93e-01 [-2.0e-01, -1.9e-01] |
| 8 | 22 | 128 | -1.93e-01 [-2.0e-01, -1.9e-01] |
| 9 | 22 | 64 | -1.70e-01 [-1.7e-01, -1.7e-01] |
| 9 | 22 | 128 | -1.70e-01 [-1.7e-01, -1.7e-01] |
| 10 | 20 | 64 | -1.82e-01 [-1.8e-01, -1.8e-01] |
| 10 | 20 | 128 | -1.82e-01 [-1.8e-01, -1.8e-01] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


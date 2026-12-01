# Simultaneous fictitious play (linear, 10 players)

Mode **formal**, seed 0, status **complete**, 20 completed rounds of at most 20.

Simultaneous fictitious play without averaging (Han, Hu and Long 2020): in every round each player computes a converged best response against the profile of the previous round, frozen, and all players move at once at the end of the round. Nothing is averaged: the output is the latest profile. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the other schemes. 20 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic Tullock Nash (evaluation only); ideal simultaneous scheme (exact best responses from the initial mean efforts) for comparison.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(S) - J_i(C) against the profile of round k - 1, S its policy of round k - 1 and C the search result: its exploitability of the previous profile. Sum of gains = the sum over players of the gain of the policy each keeps (0 if its search is rejected): the exploitability of the previous profile found by the searches, a lower estimate because a search is not an exact best response; SE from the independent per-player games; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of the player's policy in the round on the monitor states, relative.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Profile vs Nash | Ideal simultaneous | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|
| 1 | 20, 23, 20, 22, 20, 22, 20, 20, 20, 20 | P1, P2, P4 | P1: 2.83e-02 (4.3e-03) | 6.14e-02 (8.7e-03) | - | 65.12% | 42.48% | 42.53% | 258 |
| 2 | 19, 20, 11, 10, 10, 18, 20, 11, 10, 10 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P6: 2.99e-02 (3.3e-03) | 2.50e-01 (1.1e-02) | - | 1454.34% | 87.32% | 87.30% | 86 |
| 3 | 19, 23, 38, 15, 43, 17, 32, 30, 29, 34 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P3: 5.04e-01 (9.2e-03) | 4.20e+00 (2.7e-02) | - | 100.00% | 112.37% | 112.23% | 172 |
| 4 | 22, 34, 10, 12, 31, 33, 10, 10, 18, 20 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P10: 1.32e-01 (3.3e-03) | 1.01e+00 (1.1e-02) | - | 1845.10% | 100.00% | 100.00% | 132 |
| 5 | 29, 22, 20, 29, 43, 34, 21, 22, 39, 19 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P1: 5.49e-01 (8.7e-03) | 4.98e+00 (2.7e-02) | - | 87.46% | 98.31% | 99.99% | 159 |
| 6 | 12, 20, 10, 57, 15, 35, 16, 10, 24, 10 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P3: 8.08e-01 (1.1e-02) | 7.71e+00 (3.4e-02) | - | 93.95% | 82.41% | 91.24% | 218 |
| 7 | 38, 42, 39, 14, 28, 35, 49, 16, 36, 15 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P6: 2.16e-01 (7.5e-03) | 1.93e+00 (2.2e-02) | - | 97.30% | 74.74% | 123.41% | 193 |
| 8 | 21, 15, 19, 34, 11, 23, 27, 14, 16, 18 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P7: 8.30e-02 (3.9e-03) | 7.30e-01 (1.2e-02) | - | 211.08% | 85.42% | 100.00% | 137 |
| 9 | 17, 14, 13, 15, 10, 10, 16, 13, 13, 25 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P4: 4.60e-01 (9.4e-03) | 4.27e+00 (2.9e-02) | - | 134.49% | 64.29% | 99.99% | 106 |
| 10 | 33, 26, 36, 26, 32, 45, 21, 16, 15, 26 | P1, P2, P3, P4, P5, P6, P7, P9, P10 | P2: 8.57e-02 (4.4e-03) | 5.54e-01 (1.3e-02) | - | 116.94% | 47.43% | 91.24% | 178 |
| 11 | 20, 25, 22, 29, 35, 18, 25, 26, 19, 39 | P2, P3, P4, P5, P6, P7, P8, P9, P10 | P10: 2.13e-02 (2.8e-03) | 1.72e-01 (9.9e-03) | - | 136.82% | 61.96% | 123.41% | 159 |
| 12 | 14, 23, 22, 20, 20, 28, 18, 16, 17, 29 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P6: 1.15e-01 (5.3e-03) | 1.00e+00 (1.6e-02) | - | 168.17% | 82.51% | 100.00% | 128 |
| 13 | 25, 26, 19, 31, 32, 30, 37, 25, 24, 23 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P8: 3.41e-01 (9.4e-03) | 2.82e+00 (2.4e-02) | - | 114.77% | 87.86% | 99.99% | 158 |
| 14 | 13, 13, 18, 24, 15, 14, 18, 16, 15, 14 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P6: 1.75e-01 (5.9e-03) | 1.41e+00 (1.8e-02) | - | 338.10% | 82.58% | 91.24% | 101 |
| 15 | 17, 10, 10, 26, 20, 12, 10, 19, 20, 18 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P8: 3.84e-01 (9.1e-03) | 3.30e+00 (2.5e-02) | - | 96.97% | 83.04% | 123.41% | 101 |
| 16 | 48, 59, 38, 25, 48, 39, 39, 23, 36, 31 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P4: 1.51e-01 (5.9e-03) | 9.85e-01 (1.5e-02) | - | 165.33% | 85.37% | 100.00% | 228 |
| 17 | 10, 26, 22, 17, 15, 25, 19, 18, 24, 15 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P3: 2.83e-01 (7.5e-03) | 2.30e+00 (2.2e-02) | - | 107.83% | 97.82% | 99.99% | 132 |
| 18 | 33, 25, 26, 35, 26, 37, 28, 36, 47, 29 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P8: 1.70e-01 (5.7e-03) | 1.45e+00 (1.6e-02) | - | 250.96% | 90.33% | 91.24% | 241 |
| 19 | 14, 19, 15, 15, 23, 20, 12, 20, 22, 16 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P8: 4.45e-01 (9.1e-03) | 4.04e+00 (2.5e-02) | - | 133.97% | 78.49% | 123.41% | 115 |
| 20 | 14, 46, 23, 14, 17, 18, 19, 10, 11, 10 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P3: 2.94e-01 (8.0e-03) | 2.40e+00 (2.2e-02) | - | 127.14% | 71.21% | 100.00% | 176 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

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

A rejected search is undone; the player keeps its policy of the previous round.

## Final accuracy on held-out Nash-law states (24000 games, 64 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 71.74% | 0.0% |
| simultaneous_previous_round | 79.24% | 0.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 61.25% | 0.8% | 70.81% | 10.3% |
| 2 | 0.8247 | 59.52% | 1.5% | 74.11% | 15.6% |
| 3 | 0.6747 | 61.55% | 1.3% | 73.37% | 19.8% |
| 4 | 0.5248 | 71.49% | 15.8% | 71.16% | 18.3% |
| 5 | 0.3748 | 67.00% | 3.0% | 75.28% | 20.7% |
| 6 | 0.2249 | 112.82% | 8.0% | 106.91% | 20.7% |
| 7 | 0.0750 | 307.88% | 15.1% | 283.81% | 18.9% |
| 8 | 0.0000 | abs 3.12e-01 | 17.1% | abs 2.52e-01 | 20.5% |
| 9 | 0.0000 | abs 2.90e-01 | 5.5% | abs 2.54e-01 | 20.3% |
| 10 | 0.0000 | abs 2.09e-01 | 15.5% | abs 2.46e-01 | 19.8% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 71.76% | 0.0% |
| simultaneous_previous_round | 79.27% | 0.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 61.22% | 0.8% | 70.86% | 10.3% |
| 2 | 0.8247 | 59.50% | 1.5% | 74.15% | 15.6% |
| 3 | 0.6747 | 61.50% | 1.3% | 73.42% | 19.8% |
| 4 | 0.5248 | 71.36% | 15.7% | 71.20% | 18.3% |
| 5 | 0.3748 | 66.97% | 3.0% | 75.32% | 20.7% |
| 6 | 0.2249 | 112.94% | 8.0% | 106.89% | 20.8% |
| 7 | 0.0750 | 308.73% | 15.0% | 283.59% | 19.0% |
| 8 | 0.0000 | abs 3.12e-01 | 16.9% | abs 2.52e-01 | 20.5% |
| 9 | 0.0000 | abs 2.91e-01 | 5.5% | abs 2.54e-01 | 20.3% |
| 10 | 0.0000 | abs 2.10e-01 | 15.4% | abs 2.46e-01 | 19.8% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 35 | 64 | -6.09e-02 [-6.4e-02, -5.7e-02] |
| 1 | 35 | 128 | -6.14e-02 [-6.5e-02, -5.8e-02] |
| 2 | 44 | 64 | -9.78e-02 [-1.0e-01, -9.4e-02] |
| 2 | 44 | 128 | -9.84e-02 [-1.0e-01, -9.4e-02] |
| 3 | 35 | 64 | -1.33e-01 [-1.4e-01, -1.3e-01] |
| 3 | 35 | 128 | -1.34e-01 [-1.4e-01, -1.3e-01] |
| 4 | 39 | 64 | -1.53e-01 [-1.6e-01, -1.5e-01] |
| 4 | 39 | 128 | -1.54e-01 [-1.6e-01, -1.5e-01] |
| 5 | 21 | 64 | -1.28e-01 [-1.3e-01, -1.2e-01] |
| 5 | 21 | 128 | -1.29e-01 [-1.3e-01, -1.2e-01] |
| 6 | 35 | 64 | -1.28e-01 [-1.3e-01, -1.2e-01] |
| 6 | 35 | 128 | -1.29e-01 [-1.3e-01, -1.2e-01] |
| 7 | 24 | 64 | -1.28e-01 [-1.3e-01, -1.2e-01] |
| 7 | 24 | 128 | -1.29e-01 [-1.3e-01, -1.2e-01] |
| 8 | 29 | 64 | -1.19e-01 [-1.2e-01, -1.1e-01] |
| 8 | 29 | 128 | -1.20e-01 [-1.2e-01, -1.1e-01] |
| 9 | 24 | 64 | -1.10e-01 [-1.1e-01, -1.1e-01] |
| 9 | 24 | 128 | -1.11e-01 [-1.2e-01, -1.1e-01] |
| 10 | 28 | 64 | -1.14e-01 [-1.2e-01, -1.1e-01] |
| 10 | 28 | 128 | -1.15e-01 [-1.2e-01, -1.1e-01] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


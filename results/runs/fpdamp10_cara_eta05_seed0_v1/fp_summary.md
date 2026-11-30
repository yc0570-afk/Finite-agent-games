# Simultaneous fictitious play (cara, 10 players)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of at most 40.

Simultaneous fictitious play (Han, Hu and Long 2020) with outer damping eta = 0.5 (package 20261125a): in every round each player computes a converged best response against the profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every player's policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta; eta = 1 is the undamped scheme. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the other schemes. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic constant Nash (evaluation only); ideal simultaneous scheme (exact best responses from the initial mean efforts) for comparison.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 20, 21, 20, 20, 20, 22, 20, 20, 20 | P1, P2, P10 | P1: 1.70e-02 (2.9e-03) | 4.02e-02 (5.3e-03) | - | 100.00% | 640.00% | 46.61% | 46.75% | 22.86% | 267 |
| 2 | 13, 13, 10, 10, 11, 13, 15, 11, 10, 10 | P10 | P10: 7.03e-03 (1.0e-03) | 1.46e-02 (4.0e-03) | - | 100.00% | 417.76% | 30.31% | 30.27% | 15.27% | 110 |
| 3 | 16, 14, 12, 11, 13, 11, 10, 10, 10, 10 | P9 | P9: 2.37e-03 (7.9e-04) | 8.72e-03 (3.4e-03) | - | 100.00% | 208.88% | 19.74% | 19.59% | 10.96% | 143 |
| 4 | 15, 10, 11, 11, 12, 13, 22, 10, 10, 10 | P8 | P8: 1.90e-03 (5.9e-04) | 3.24e-03 (2.5e-03) | - | 68.02% | 214.64% | 13.16% | 12.95% | 6.93% | 201 |
| 5 | 14, 12, 12, 10, 10, 10, 10, 10, 10, 10 | none | P1: 1.26e-03 (1.1e-03) | 2.35e-03 (2.2e-03) | - | 53.00% | 109.32% | 8.70% | 8.50% | 4.86% | 147 |
| 6 | 11, 13, 11, 12, 11, 13, 10, 10, 10, 10 | none | P1: 9.71e-04 (8.7e-04) | 3.41e-03 (1.7e-03) | - | 51.57% | 103.13% | 5.81% | 5.67% | 3.15% | 157 |
| 7 | 10, 11, 10, 12, 15, 10, 10, 10, 10, 10 | none | P3: 1.10e-03 (6.1e-04) | 2.93e-03 (1.4e-03) | - | 25.78% | 51.57% | 3.98% | 3.82% | 2.45% | 210 |
| 8 | 11, 10, 10, 13, 17, 15, 10, 10, 10, 10 | none | P5: 3.88e-04 (3.0e-04) | 1.14e-03 (1.1e-03) | - | 12.89% | 25.78% | 2.73% | 2.64% | 1.57% | 267 |
| 9 | 10, 15, 12, 10, 17, 12, 10, 10, 10, 10 | none | P6: 2.92e-04 (3.6e-04) | -2.98e-04 (8.1e-04) | - | 6.45% | 12.89% | 1.99% | 1.85% | 1.27% | 300 |
| 10 | 12, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P1: 6.62e-04 (4.4e-04) | -8.67e-05 (7.9e-04) | - | 3.61% | 7.49% | 1.47% | 1.30% | 1.00% | 255 |
| 11 | 11, 15, 13, 10, 12, 12, 10, 10, 10, 10 | none | P6: 1.21e-04 (2.6e-04) | -4.59e-05 (5.4e-04) | - | 2.87% | 5.91% | 1.09% | 0.93% | 0.74% | 325 |
| 12 | 17, 10, 10, 11, 12, 11, 10, 10, 10, 10 | none | P1: 2.93e-04 (2.5e-04) | 1.15e-04 (5.2e-04) | - | 3.26% | 6.73% | 0.82% | 0.66% | 0.60% | 374 |
| 13 | 13, 10, 11, 10, 11, 10, 10, 10, 10, 10 | none | P3: 7.00e-05 (1.2e-04) | -5.32e-04 (4.3e-04) | - | 1.28% | 2.59% | 0.64% | 0.47% | 0.49% | 338 |
| 14 | 14, 11, 11, 12, 15, 10, 10, 10, 10, 10 | none | P6: 2.10e-04 (1.5e-04) | 1.73e-04 (3.7e-04) | - | 1.59% | 3.20% | 0.47% | 0.34% | 0.34% | 407 |
| 15 | 10, 10, 12, 10, 10, 10, 10, 10, 10, 10 | none | P2: 1.17e-04 (1.1e-04) | 1.13e-04 (2.7e-04) | - | 0.74% | 1.48% | 0.45% | 0.24% | 0.47% | 317 |
| 16 | 15, 10, 11, 10, 10, 14, 10, 10, 10, 10 | none | P3: 1.57e-04 (6.2e-07) | -4.95e-05 (2.8e-04) | - | 0.76% | 1.51% | 0.34% | 0.17% | 0.33% | 386 |
| 17 | 12, 10, 10, 14, 10, 12, 10, 10, 10, 10 | none | P2: 1.62e-04 (1.5e-04) | 1.69e-04 (3.1e-04) | - | 0.79% | 1.59% | 0.33% | 0.12% | 0.35% | 357 |
| 18 | 10, 14, 10, 12, 10, 12, 10, 10, 10, 10 | none | P1: 2.17e-04 (1.0e-06) | -4.55e-05 (2.2e-04) | - | 0.53% | 1.06% | 0.33% | 0.09% | 0.35% | 500 |
| 19 | 10, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P1: 1.11e-04 (2.0e-04) | -4.98e-04 (4.2e-04) | - | 0.54% | 1.08% | 0.32% | 0.06% | 0.39% | 453 |
| 20 | 10, 10, 10, 13, 10, 10, 10, 10, 10, 10 | none | P5: 2.14e-04 (1.4e-04) | 7.71e-05 (2.5e-04) | - | 0.20% | 0.40% | 0.33% | 0.05% | 0.36% | 405 |
| 21 | 13, 11, 11, 10, 12, 13, 10, 10, 10, 10 | none | P4: 1.94e-04 (2.0e-04) | 3.13e-04 (3.9e-04) | - | 0.31% | 0.62% | 0.27% | 0.03% | 0.30% | 294 |
| 22 | 14, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P3: 4.79e-05 (1.2e-04) | 3.77e-05 (3.0e-04) | - | 0.46% | 0.93% | 0.23% | 0.02% | 0.26% | 323 |
| 23 | 12, 16, 10, 10, 10, 10, 10, 10, 10, 10 | none | P4: 3.04e-04 (1.2e-04) | 4.47e-04 (3.2e-04) | - | 0.59% | 1.19% | 0.24% | 0.02% | 0.35% | 412 |
| 24 | 10, 10, 10, 10, 11, 10, 10, 10, 10, 10 | none | P3: 3.11e-04 (2.3e-04) | 4.88e-04 (3.2e-04) | - | 0.49% | 0.99% | 0.19% | 0.01% | 0.19% | 335 |
| 25 | 10, 13, 10, 10, 11, 10, 10, 10, 10, 10 | none | P5: 1.04e-04 (4.8e-07) | 1.49e-04 (2.2e-04) | - | 0.39% | 0.79% | 0.22% | 0.01% | 0.27% | 365 |
| 26 | 10, 10, 12, 10, 10, 10, 10, 10, 10, 10 | none | P6: 1.14e-04 (1.7e-04) | 1.96e-04 (2.5e-04) | - | 0.96% | 1.91% | 0.24% | 0.01% | 0.30% | 330 |
| 27 | 10, 10, 12, 10, 10, 10, 10, 10, 10, 10 | none | P3: 4.79e-05 (8.4e-05) | -1.17e-05 (2.1e-04) | - | 0.10% | 0.19% | 0.26% | 0.00% | 0.28% | 320 |
| 28 | 14, 10, 15, 10, 13, 10, 10, 10, 10, 10 | none | P5: 1.74e-04 (5.9e-05) | 5.65e-05 (2.6e-04) | - | 0.31% | 0.61% | 0.18% | 0.00% | 0.18% | 447 |
| 29 | 14, 10, 11, 10, 10, 10, 10, 10, 10, 10 | none | P2: 2.01e-04 (6.6e-05) | 2.71e-04 (1.6e-04) | - | 0.15% | 0.30% | 0.20% | 0.00% | 0.27% | 346 |
| 30 | 10, 10, 15, 10, 10, 10, 10, 10, 10, 10 | none | P4: 1.05e-04 (1.5e-04) | -8.55e-05 (3.4e-04) | - | 0.24% | 0.48% | 0.30% | 0.00% | 0.44% | 384 |
| 31 | 11, 10, 10, 10, 10, 11, 10, 10, 10, 10 | none | P1: 1.53e-04 (2.5e-04) | 3.43e-04 (3.6e-04) | - | 0.41% | 0.81% | 0.22% | 0.00% | 0.21% | 335 |
| 32 | 15, 15, 10, 10, 11, 10, 10, 10, 10, 10 | none | P3: 1.88e-04 (9.0e-05) | 3.19e-04 (1.8e-04) | - | 0.57% | 1.14% | 0.21% | 0.00% | 0.23% | 368 |
| 33 | 10, 14, 10, 10, 10, 10, 10, 10, 10, 10 | none | P5: 6.59e-05 (4.3e-07) | -5.28e-05 (1.5e-04) | - | 0.25% | 0.50% | 0.18% | 0.00% | 0.16% | 368 |
| 34 | 10, 10, 10, 14, 13, 12, 10, 10, 10, 10 | none | P4: 8.94e-05 (1.8e-07) | 1.64e-04 (2.0e-04) | - | 0.17% | 0.34% | 0.14% | 0.00% | 0.15% | 355 |
| 35 | 13, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P3: 1.46e-04 (1.3e-04) | -2.07e-04 (2.7e-04) | - | 0.28% | 0.56% | 0.14% | 0.00% | 0.15% | 349 |
| 36 | 10, 13, 10, 15, 13, 10, 10, 10, 10, 10 | none | P4: 1.76e-04 (1.4e-04) | 3.86e-04 (3.2e-04) | - | 0.20% | 0.40% | 0.12% | 0.00% | 0.14% | 384 |
| 37 | 11, 10, 10, 10, 13, 10, 10, 10, 10, 10 | none | P6: 1.10e-04 (1.0e-04) | 4.01e-04 (1.3e-04) | - | 0.27% | 0.54% | 0.13% | 0.00% | 0.17% | 307 |
| 38 | 10, 10, 11, 13, 12, 10, 10, 10, 10, 10 | none | P4: 2.67e-04 (1.8e-04) | 3.17e-04 (2.2e-04) | - | 0.16% | 0.33% | 0.16% | 0.00% | 0.20% | 343 |
| 39 | 10, 11, 11, 10, 10, 10, 10, 10, 10, 10 | none | P3: 2.16e-04 (3.3e-07) | 2.16e-04 (1.7e-04) | - | 0.13% | 0.26% | 0.19% | 0.00% | 0.26% | 295 |
| 40 | 14, 10, 11, 10, 10, 10, 10, 10, 10, 10 | none | P2: 1.43e-04 (1.8e-04) | 2.21e-04 (3.2e-04) | - | 0.23% | 0.46% | 0.12% | 0.00% | 0.12% | 336 |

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
| simultaneous_final | 0.12% | 100.0% |
| simultaneous_previous_round | 0.19% | 100.0% |
| simultaneous_last_best_responses | 0.12% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.15% | 0.0% | 0.24% | 0.0% | 0.06% | 0.0% |
| 2 | 0.8118 | 0.04% | 0.0% | 0.12% | 0.0% | 0.10% | 0.0% |
| 3 | 0.6441 | 0.07% | 0.0% | 0.11% | 0.0% | 0.03% | 0.0% |
| 4 | 0.4724 | 0.04% | 0.0% | 0.16% | 0.0% | 0.12% | 0.0% |
| 5 | 0.2968 | 0.12% | 0.0% | 0.14% | 0.0% | 0.34% | 0.0% |
| 6 | 0.1171 | 0.88% | 0.0% | 0.86% | 0.0% | 0.91% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.12% | 100.0% |
| simultaneous_previous_round | 0.19% | 100.0% |
| simultaneous_last_best_responses | 0.12% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.14% | 0.0% | 0.24% | 0.0% | 0.06% | 0.0% |
| 2 | 0.8118 | 0.04% | 0.0% | 0.12% | 0.0% | 0.09% | 0.0% |
| 3 | 0.6441 | 0.07% | 0.0% | 0.11% | 0.0% | 0.03% | 0.0% |
| 4 | 0.4724 | 0.04% | 0.0% | 0.16% | 0.0% | 0.12% | 0.0% |
| 5 | 0.2968 | 0.12% | 0.0% | 0.14% | 0.0% | 0.34% | 0.0% |
| 6 | 0.1171 | 0.87% | 0.0% | 0.85% | 0.0% | 0.91% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 13 | 64 | -4.34e-05 [-1.7e-04, 8.5e-05] |
| 1 | 13 | 128 | -4.10e-05 [-1.7e-04, 8.7e-05] |
| 2 | 10 | 64 | -4.76e-05 [-1.5e-04, 5.1e-05] |
| 2 | 10 | 128 | -4.57e-05 [-1.4e-04, 5.3e-05] |
| 3 | 10 | 64 | 1.10e-04 [-4.7e-05, 2.7e-04] |
| 3 | 10 | 128 | 1.05e-04 [-5.2e-05, 2.6e-04] |
| 4 | 10 | 64 | 1.17e-05 [-2.1e-05, 4.4e-05] |
| 4 | 10 | 128 | 1.20e-05 [-2.0e-05, 4.4e-05] |
| 5 | 10 | 64 | -1.29e-04 [-2.0e-04, -6.0e-05] |
| 5 | 10 | 128 | -1.27e-04 [-2.0e-04, -5.8e-05] |
| 6 | 11 | 64 | -3.28e-05 [-1.4e-04, 7.6e-05] |
| 6 | 11 | 128 | -3.46e-05 [-1.4e-04, 7.4e-05] |
| 7 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 7 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


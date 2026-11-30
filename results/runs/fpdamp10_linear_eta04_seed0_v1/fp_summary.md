# Simultaneous fictitious play (linear, 10 players)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of at most 40.

Simultaneous fictitious play (Han, Hu and Long 2020) with outer damping eta = 0.4 (package 20261125a): in every round each player computes a converged best response against the profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every player's policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta; eta = 1 is the undamped scheme. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the other schemes. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic Tullock Nash (evaluation only); ideal simultaneous scheme (exact best responses from the initial mean efforts) for comparison.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.4 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.4) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 23, 20, 22, 20, 22, 20, 20, 20, 20 | P1, P2, P3 | P1: 2.64e-02 (4.2e-03) | 6.90e-02 (8.6e-03) | - | 42.76% | 65.12% | 52.04% | 52.10% | 42.48% | 302 |
| 2 | 20, 19, 14, 16, 19, 23, 19, 10, 10, 11 | P8, P9, P10 | P10: 1.76e-02 (2.8e-03) | 5.19e-02 (7.7e-03) | - | 66.67% | 666.53% | 39.92% | 39.96% | 34.24% | 154 |
| 3 | 16, 15, 17, 17, 19, 14, 15, 14, 31, 23 | P2 | P2: 1.08e-02 (3.0e-03) | 3.07e-02 (6.8e-03) | - | 33.57% | 169.04% | 29.29% | 29.31% | 24.29% | 253 |
| 4 | 13, 17, 16, 15, 19, 17, 16, 10, 10, 10 | none | P10: 4.68e-03 (2.0e-03) | 1.56e-02 (5.8e-03) | - | 66.67% | 398.96% | 22.15% | 22.18% | 17.66% | 187 |
| 5 | 14, 14, 13, 15, 14, 17, 17, 13, 15, 10 | none | P2: 3.59e-03 (2.1e-03) | 5.18e-03 (5.1e-03) | - | 60.21% | 160.06% | 15.74% | 15.80% | 11.68% | 196 |
| 6 | 12, 19, 12, 14, 13, 15, 16, 10, 10, 10 | none | P10: 2.93e-03 (1.1e-03) | 7.37e-03 (4.0e-03) | - | 66.67% | 220.06% | 11.59% | 11.69% | 7.09% | 218 |
| 7 | 15, 14, 17, 12, 12, 16, 13, 23, 10, 10 | none | P3: 1.56e-03 (1.3e-03) | 3.83e-03 (3.5e-03) | - | 36.09% | 90.23% | 8.35% | 8.40% | 4.80% | 286 |
| 8 | 11, 19, 11, 16, 18, 13, 13, 10, 10, 10 | none | P8: 1.37e-03 (1.2e-03) | 4.32e-03 (2.7e-03) | - | 38.39% | 95.97% | 6.15% | 6.22% | 3.15% | 268 |
| 9 | 10, 13, 11, 11, 12, 16, 12, 10, 10, 10 | none | P8: 6.79e-04 (9.4e-04) | -7.15e-04 (2.3e-03) | - | 23.03% | 57.58% | 4.55% | 4.58% | 2.45% | 239 |
| 10 | 10, 10, 12, 12, 10, 10, 13, 10, 10, 10 | none | P3: 1.41e-03 (7.3e-04) | 1.39e-03 (2.0e-03) | - | 13.82% | 34.55% | 3.43% | 3.45% | 1.84% | 274 |
| 11 | 10, 13, 13, 17, 10, 15, 12, 10, 10, 10 | none | P8: 8.04e-04 (5.0e-04) | -4.35e-04 (1.7e-03) | - | 8.29% | 20.73% | 2.57% | 2.62% | 1.35% | 321 |
| 12 | 10, 10, 11, 10, 10, 10, 13, 10, 10, 10 | none | P5: 5.13e-04 (1.2e-06) | 1.43e-03 (1.3e-03) | - | 5.71% | 15.62% | 2.01% | 2.00% | 1.20% | 289 |
| 13 | 10, 13, 10, 10, 10, 11, 15, 10, 10, 10 | none | P9: 5.26e-04 (5.8e-08) | 5.38e-05 (1.2e-03) | - | 4.35% | 11.64% | 1.52% | 1.53% | 0.84% | 346 |
| 14 | 10, 10, 10, 11, 12, 11, 12, 10, 10, 10 | none | P7: 5.50e-04 (4.7e-04) | 3.16e-04 (9.2e-04) | - | 4.02% | 10.70% | 1.19% | 1.18% | 0.71% | 347 |
| 15 | 10, 10, 15, 10, 10, 11, 11, 10, 10, 10 | none | P7: 5.89e-04 (4.2e-04) | 1.26e-03 (8.4e-04) | - | 3.61% | 9.53% | 0.97% | 0.91% | 0.67% | 401 |
| 16 | 14, 15, 10, 15, 10, 10, 10, 10, 10, 10 | none | P5: 1.98e-04 (1.7e-04) | -1.32e-03 (8.4e-04) | - | 2.59% | 6.74% | 0.73% | 0.70% | 0.42% | 426 |
| 17 | 10, 10, 12, 13, 10, 10, 10, 10, 10, 10 | none | P3: 2.39e-04 (2.4e-04) | -1.90e-04 (6.6e-04) | - | 2.36% | 6.11% | 0.58% | 0.55% | 0.36% | 411 |
| 18 | 10, 13, 11, 10, 10, 13, 10, 10, 10, 10 | none | P3: 3.67e-04 (3.2e-04) | 5.79e-04 (7.8e-04) | - | 1.81% | 4.57% | 0.42% | 0.42% | 0.27% | 426 |
| 19 | 11, 10, 10, 14, 12, 10, 10, 10, 10, 10 | none | P7: 2.77e-04 (3.4e-04) | -2.80e-04 (6.1e-04) | - | 2.49% | 6.41% | 0.32% | 0.33% | 0.37% | 460 |
| 20 | 11, 16, 14, 11, 12, 10, 10, 10, 10, 10 | none | P1: 1.92e-04 (2.4e-04) | -8.58e-05 (4.7e-04) | - | 0.98% | 2.45% | 0.25% | 0.25% | 0.23% | 472 |
| 21 | 10, 10, 13, 10, 10, 10, 10, 10, 10, 10 | none | P5: 8.27e-05 (5.9e-07) | -9.65e-04 (5.9e-04) | - | 1.25% | 3.20% | 0.22% | 0.20% | 0.24% | 366 |
| 22 | 12, 14, 16, 10, 12, 13, 10, 10, 10, 10 | none | P3: 3.66e-04 (3.4e-04) | -3.12e-04 (5.6e-04) | - | 0.42% | 1.05% | 0.16% | 0.15% | 0.28% | 505 |
| 23 | 10, 11, 12, 10, 10, 14, 10, 10, 10, 10 | none | P6: 1.78e-04 (1.2e-04) | -8.87e-06 (3.2e-04) | - | 0.57% | 1.43% | 0.14% | 0.12% | 0.15% | 433 |
| 24 | 13, 10, 10, 11, 10, 10, 11, 10, 10, 10 | none | P2: 2.86e-04 (3.2e-07) | 1.15e-04 (4.2e-04) | - | 0.91% | 2.29% | 0.12% | 0.09% | 0.18% | 417 |
| 25 | 10, 11, 10, 13, 10, 11, 10, 10, 10, 10 | none | P7: 1.74e-04 (1.7e-04) | 1.14e-04 (3.9e-04) | - | 0.30% | 0.76% | 0.14% | 0.07% | 0.21% | 440 |
| 26 | 10, 12, 10, 10, 10, 12, 10, 10, 10, 10 | none | P2: 1.80e-04 (1.7e-04) | 7.53e-04 (4.0e-04) | - | 0.53% | 1.32% | 0.09% | 0.06% | 0.15% | 393 |
| 27 | 10, 11, 12, 10, 13, 10, 10, 10, 10, 10 | none | P3: 1.42e-04 (4.3e-07) | -4.12e-04 (4.0e-04) | - | 0.44% | 1.10% | 0.11% | 0.04% | 0.23% | 390 |
| 28 | 10, 10, 10, 11, 10, 13, 12, 10, 10, 10 | none | P5: 3.24e-04 (2.4e-07) | 9.53e-04 (3.5e-04) | - | 0.56% | 1.41% | 0.14% | 0.03% | 0.23% | 398 |
| 29 | 12, 10, 10, 12, 13, 10, 10, 10, 10, 10 | none | P5: 2.19e-04 (1.2e-04) | -8.31e-04 (4.9e-04) | - | 0.35% | 0.88% | 0.10% | 0.03% | 0.20% | 398 |
| 30 | 15, 10, 11, 10, 11, 10, 10, 10, 10, 10 | none | P3: 4.03e-05 (1.7e-04) | -1.95e-04 (3.2e-04) | - | 0.14% | 0.35% | 0.11% | 0.02% | 0.16% | 430 |
| 31 | 10, 14, 10, 10, 12, 13, 13, 10, 10, 10 | none | P7: 3.24e-04 (2.1e-04) | 1.18e-03 (3.7e-04) | - | 0.22% | 0.55% | 0.11% | 0.02% | 0.20% | 431 |
| 32 | 10, 13, 10, 10, 10, 10, 13, 10, 10, 10 | none | P5: 2.21e-04 (2.1e-04) | 6.98e-04 (4.0e-04) | - | 0.64% | 1.59% | 0.11% | 0.01% | 0.14% | 405 |
| 33 | 10, 10, 10, 10, 10, 11, 13, 10, 10, 10 | none | P1: 1.56e-04 (3.0e-04) | -6.95e-04 (6.1e-04) | - | 0.38% | 0.95% | 0.15% | 0.01% | 0.34% | 421 |
| 34 | 10, 10, 10, 13, 10, 12, 10, 10, 10, 10 | none | P2: 1.91e-04 (1.5e-07) | -1.96e-04 (3.5e-04) | - | 0.21% | 0.52% | 0.14% | 0.01% | 0.16% | 424 |
| 35 | 15, 10, 11, 10, 11, 10, 14, 10, 10, 10 | none | P5: 1.70e-04 (1.3e-07) | -1.43e-04 (2.1e-04) | - | 0.10% | 0.26% | 0.14% | 0.01% | 0.17% | 444 |
| 36 | 15, 10, 10, 10, 10, 11, 10, 10, 10, 10 | none | P2: 2.39e-04 (1.2e-04) | 7.64e-05 (4.2e-04) | - | 0.44% | 1.08% | 0.11% | 0.00% | 0.21% | 452 |
| 37 | 10, 10, 10, 10, 13, 11, 10, 10, 10, 10 | none | P5: 1.73e-04 (9.2e-08) | -5.17e-05 (3.9e-04) | - | 0.59% | 1.49% | 0.11% | 0.00% | 0.17% | 500 |
| 38 | 10, 10, 10, 10, 10, 16, 10, 10, 10, 10 | none | P1: 3.82e-04 (2.7e-04) | 2.31e-04 (4.7e-04) | - | 0.37% | 0.92% | 0.10% | 0.00% | 0.14% | 460 |
| 39 | 15, 10, 10, 12, 10, 13, 10, 10, 10, 10 | none | P3: 1.66e-04 (2.4e-04) | 1.61e-04 (4.0e-04) | - | 0.29% | 0.73% | 0.14% | 0.00% | 0.22% | 467 |
| 40 | 10, 10, 10, 14, 13, 10, 15, 10, 10, 10 | none | P4: 7.80e-05 (1.2e-04) | -1.06e-04 (3.5e-04) | - | 0.21% | 0.54% | 0.10% | 0.00% | 0.16% | 454 |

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
| simultaneous_final | 0.10% | 100.0% |
| simultaneous_previous_round | 0.14% | 100.0% |
| simultaneous_last_best_responses | 0.16% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.13% | 0.0% | 0.14% | 0.0% | 0.11% | 0.0% |
| 2 | 0.8247 | 0.04% | 0.0% | 0.04% | 0.0% | 0.06% | 0.0% |
| 3 | 0.6747 | 0.03% | 0.0% | 0.21% | 0.0% | 0.24% | 0.0% |
| 4 | 0.5248 | 0.10% | 0.0% | 0.03% | 0.0% | 0.21% | 0.0% |
| 5 | 0.3748 | 0.04% | 0.0% | 0.14% | 0.0% | 0.31% | 0.0% |
| 6 | 0.2249 | 0.08% | 0.0% | 0.12% | 0.0% | 0.05% | 0.0% |
| 7 | 0.0750 | 0.88% | 0.0% | 1.08% | 0.0% | 0.61% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.10% | 100.0% |
| simultaneous_previous_round | 0.14% | 100.0% |
| simultaneous_last_best_responses | 0.16% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.13% | 0.0% | 0.14% | 0.0% | 0.11% | 0.0% |
| 2 | 0.8247 | 0.04% | 0.0% | 0.04% | 0.0% | 0.06% | 0.0% |
| 3 | 0.6747 | 0.03% | 0.0% | 0.21% | 0.0% | 0.24% | 0.0% |
| 4 | 0.5248 | 0.10% | 0.0% | 0.03% | 0.0% | 0.21% | 0.0% |
| 5 | 0.3748 | 0.04% | 0.0% | 0.14% | 0.0% | 0.30% | 0.0% |
| 6 | 0.2249 | 0.08% | 0.0% | 0.12% | 0.0% | 0.05% | 0.0% |
| 7 | 0.0750 | 0.88% | 0.0% | 1.07% | 0.0% | 0.61% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | -8.44e-05 [-2.8e-04, 1.1e-04] |
| 1 | 14 | 128 | -8.76e-05 [-2.8e-04, 1.1e-04] |
| 2 | 10 | 64 | -2.45e-05 [-1.1e-04, 5.7e-05] |
| 2 | 10 | 128 | -2.36e-05 [-1.1e-04, 5.8e-05] |
| 3 | 10 | 64 | 1.38e-04 [-1.9e-04, 4.7e-04] |
| 3 | 10 | 128 | 1.26e-04 [-2.0e-04, 4.6e-04] |
| 4 | 13 | 64 | 2.00e-05 [-2.1e-05, 6.1e-05] |
| 4 | 13 | 128 | 1.98e-05 [-2.1e-05, 6.1e-05] |
| 5 | 10 | 64 | 2.84e-05 [-2.0e-04, 2.6e-04] |
| 5 | 10 | 128 | 2.34e-05 [-2.0e-04, 2.5e-04] |
| 6 | 11 | 64 | 5.38e-05 [-3.7e-05, 1.5e-04] |
| 6 | 11 | 128 | 5.43e-05 [-3.7e-05, 1.5e-04] |
| 7 | 10 | 64 | -1.78e-05 [-1.8e-05, -1.8e-05] |
| 7 | 10 | 128 | -1.76e-05 [-1.8e-05, -1.8e-05] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


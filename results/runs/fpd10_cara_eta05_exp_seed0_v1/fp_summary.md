# Damped simultaneous fictitious play (cara, 10 players, eta = 0.5, exp actors)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: effort actor, Euler drift; exponential output q = exp(min(f, log 50)) > 0 (never exactly zero), labels log(clip(q*, 0.0001, 50)), inactive at effort <= 0.001, start at initial action 0.32 (as the latent actors). Benchmark: analytic constant Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use fresh value-only critics.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 21, 20, 21, 20, 20, 20, 23, 20, 20, 20 | P1, P2, P10 | P1: 1.75e-02 (2.9e-03) | 4.03e-02 (5.3e-03) | - | 99.94% | 639.80% | 46.78% | 46.75% | 23.16% | 274 |
| 2 | 12, 13, 10, 10, 11, 13, 14, 11, 10, 10 | P10 | P10: 6.95e-03 (1.0e-03) | 1.59e-02 (4.0e-03) | - | 99.90% | 417.53% | 30.38% | 30.27% | 15.23% | 101 |
| 3 | 18, 14, 12, 11, 15, 10, 10, 10, 10, 10 | P9 | P9: 2.37e-03 (7.9e-04) | 7.49e-03 (3.4e-03) | - | 99.81% | 208.77% | 19.77% | 19.59% | 10.83% | 140 |
| 4 | 11, 10, 12, 11, 11, 14, 22, 10, 10, 10 | P8 | P8: 1.89e-03 (5.9e-04) | 4.34e-03 (2.5e-03) | - | 66.78% | 211.91% | 13.15% | 12.95% | 6.86% | 198 |
| 5 | 13, 13, 12, 10, 17, 10, 10, 10, 10, 10 | none | P1: 1.43e-03 (1.2e-03) | 2.49e-03 (2.2e-03) | - | 54.72% | 112.23% | 8.70% | 8.50% | 4.85% | 184 |
| 6 | 10, 12, 10, 12, 12, 13, 10, 10, 10, 10 | none | P3: 8.26e-04 (6.0e-04) | 3.20e-03 (1.7e-03) | - | 51.17% | 102.35% | 5.70% | 5.67% | 2.94% | 168 |
| 7 | 10, 10, 10, 12, 10, 10, 10, 10, 10, 10 | none | P3: 8.02e-04 (5.9e-04) | 1.82e-03 (1.4e-03) | - | 25.59% | 51.17% | 3.90% | 3.82% | 2.31% | 185 |
| 8 | 13, 15, 10, 13, 13, 15, 10, 10, 10, 10 | none | P5: 3.66e-04 (2.7e-04) | 3.18e-04 (1.0e-03) | - | 12.79% | 25.59% | 2.81% | 2.64% | 1.78% | 239 |
| 9 | 11, 11, 11, 10, 14, 12, 10, 10, 10, 10 | none | P6: 3.56e-04 (3.3e-04) | 8.57e-05 (8.7e-04) | - | 6.40% | 12.79% | 2.01% | 1.85% | 1.28% | 239 |
| 10 | 10, 10, 10, 10, 11, 11, 10, 10, 10, 10 | none | P6: 4.86e-04 (3.3e-04) | 4.49e-04 (7.1e-04) | - | 4.94% | 10.39% | 1.49% | 1.30% | 1.01% | 257 |
| 11 | 10, 14, 10, 10, 14, 10, 10, 10, 10, 10 | none | P1: 4.24e-04 (3.9e-04) | 6.91e-05 (6.4e-04) | - | 2.50% | 5.12% | 1.05% | 0.93% | 0.76% | 280 |
| 12 | 11, 10, 10, 11, 10, 11, 10, 10, 10, 10 | none | P6: 2.31e-04 (2.8e-04) | 3.06e-04 (5.5e-04) | - | 3.75% | 7.78% | 0.79% | 0.66% | 0.62% | 264 |
| 13 | 16, 11, 10, 10, 15, 10, 10, 10, 10, 10 | none | P2: 1.91e-04 (2.6e-04) | -3.43e-04 (4.9e-04) | - | 0.87% | 1.75% | 0.61% | 0.47% | 0.56% | 349 |
| 14 | 10, 11, 10, 12, 12, 11, 10, 10, 10, 10 | none | P4: 3.05e-04 (8.9e-07) | 7.46e-04 (4.1e-04) | - | 2.12% | 4.30% | 0.42% | 0.34% | 0.32% | 337 |
| 15 | 14, 10, 10, 10, 11, 12, 10, 10, 10, 10 | none | P2: 1.19e-04 (1.6e-04) | 7.52e-05 (3.5e-04) | - | 1.65% | 3.34% | 0.34% | 0.24% | 0.37% | 331 |
| 16 | 14, 10, 12, 10, 10, 10, 10, 10, 10, 10 | none | P6: 8.76e-05 (1.4e-04) | 2.13e-04 (3.4e-04) | - | 0.36% | 0.72% | 0.29% | 0.17% | 0.35% | 349 |
| 17 | 14, 10, 11, 14, 10, 10, 10, 10, 10, 10 | none | P5: 4.12e-05 (5.6e-05) | -1.78e-04 (2.2e-04) | - | 0.30% | 0.59% | 0.25% | 0.12% | 0.24% | 365 |
| 18 | 11, 14, 13, 12, 10, 10, 10, 10, 10, 10 | none | P2: 5.08e-05 (1.1e-04) | -9.88e-05 (2.7e-04) | - | 1.09% | 2.19% | 0.20% | 0.09% | 0.23% | 339 |
| 19 | 14, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P4: 9.23e-05 (1.3e-04) | -7.96e-04 (4.5e-04) | - | 0.74% | 1.49% | 0.33% | 0.06% | 0.52% | 355 |
| 20 | 10, 10, 10, 13, 10, 15, 10, 10, 10, 10 | none | P4: 1.20e-04 (1.8e-04) | -3.83e-04 (3.5e-04) | - | 0.75% | 1.50% | 0.29% | 0.05% | 0.39% | 374 |
| 21 | 10, 11, 10, 11, 11, 10, 10, 10, 10, 10 | none | P5: 1.09e-04 (8.7e-05) | -2.43e-04 (3.0e-04) | - | 0.44% | 0.88% | 0.21% | 0.03% | 0.29% | 307 |
| 22 | 10, 10, 13, 12, 10, 13, 10, 10, 10, 10 | none | P1: 1.29e-04 (1.6e-04) | -2.70e-04 (2.7e-04) | - | 0.29% | 0.57% | 0.23% | 0.02% | 0.36% | 345 |
| 23 | 11, 16, 11, 13, 12, 10, 10, 10, 10, 10 | none | P2: 5.82e-05 (8.3e-07) | -1.27e-04 (2.2e-04) | - | 0.17% | 0.33% | 0.25% | 0.02% | 0.30% | 382 |
| 24 | 12, 10, 10, 11, 10, 10, 10, 10, 10, 10 | none | P3: 3.15e-04 (2.3e-04) | 5.40e-04 (3.7e-04) | - | 0.30% | 0.60% | 0.17% | 0.01% | 0.16% | 359 |
| 25 | 18, 12, 10, 10, 12, 11, 10, 10, 10, 10 | none | P2: 2.98e-05 (8.1e-05) | -9.43e-05 (3.3e-04) | - | 0.54% | 1.08% | 0.21% | 0.01% | 0.32% | 395 |
| 26 | 10, 12, 12, 10, 10, 10, 10, 10, 10, 10 | none | P1: 3.13e-04 (2.4e-04) | 5.61e-04 (3.2e-04) | - | 0.76% | 1.51% | 0.22% | 0.01% | 0.26% | 330 |
| 27 | 10, 12, 12, 10, 13, 10, 10, 10, 10, 10 | none | P3: 5.87e-05 (4.5e-07) | -1.47e-04 (1.5e-04) | - | 0.32% | 0.64% | 0.20% | 0.00% | 0.20% | 332 |
| 28 | 13, 11, 10, 13, 12, 10, 10, 10, 10, 10 | none | P1: 6.36e-05 (1.3e-04) | -1.92e-05 (2.5e-04) | - | 0.22% | 0.44% | 0.23% | 0.00% | 0.29% | 343 |
| 29 | 14, 15, 10, 10, 11, 10, 10, 10, 10, 10 | none | P3: 1.43e-04 (1.9e-04) | 3.46e-04 (3.5e-04) | - | 0.27% | 0.54% | 0.24% | 0.00% | 0.27% | 349 |
| 30 | 10, 13, 10, 10, 12, 10, 10, 10, 10, 10 | none | P6: 1.17e-04 (5.4e-05) | -3.50e-04 (3.6e-04) | - | 0.56% | 1.13% | 0.34% | 0.00% | 0.52% | 334 |
| 31 | 10, 10, 15, 10, 11, 14, 10, 10, 10, 10 | none | P1: 1.78e-04 (2.1e-04) | 1.26e-04 (3.2e-04) | - | 0.72% | 1.44% | 0.32% | 0.00% | 0.33% | 364 |
| 32 | 10, 10, 10, 11, 11, 10, 10, 10, 10, 10 | none | P1: 2.89e-04 (3.0e-04) | -1.24e-04 (3.9e-04) | - | 0.26% | 0.53% | 0.24% | 0.00% | 0.28% | 306 |
| 33 | 11, 15, 10, 10, 10, 10, 10, 10, 10, 10 | none | P2: 2.60e-04 (1.1e-04) | 2.58e-04 (2.7e-04) | - | 0.36% | 0.72% | 0.23% | 0.00% | 0.26% | 351 |
| 34 | 15, 10, 12, 10, 13, 10, 10, 10, 10, 10 | none | P5: 1.20e-04 (1.1e-04) | -5.95e-05 (2.3e-04) | - | 0.23% | 0.47% | 0.18% | 0.00% | 0.20% | 366 |
| 35 | 10, 12, 11, 10, 12, 10, 10, 10, 10, 10 | none | P1: 1.18e-04 (2.4e-04) | -7.81e-06 (3.3e-04) | - | 0.35% | 0.70% | 0.16% | 0.00% | 0.26% | 310 |
| 36 | 14, 14, 10, 13, 10, 10, 10, 10, 10, 10 | none | P1: 3.46e-04 (9.8e-05) | 2.35e-04 (2.5e-04) | - | 0.24% | 0.49% | 0.17% | 0.00% | 0.27% | 381 |
| 37 | 11, 10, 11, 13, 10, 14, 10, 10, 10, 10 | none | P6: 1.14e-04 (1.2e-04) | -3.75e-04 (2.8e-04) | - | 0.29% | 0.58% | 0.14% | 0.00% | 0.21% | 342 |
| 38 | 10, 10, 12, 10, 14, 12, 10, 10, 10, 10 | none | P1: 2.19e-04 (1.6e-04) | -5.96e-05 (2.7e-04) | - | 0.22% | 0.44% | 0.18% | 0.00% | 0.28% | 349 |
| 39 | 10, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P5: 1.26e-04 (1.6e-04) | -1.45e-04 (2.8e-04) | - | 0.33% | 0.66% | 0.19% | 0.00% | 0.26% | 317 |
| 40 | 13, 13, 10, 10, 10, 15, 10, 10, 10, 10 | none | P5: 1.49e-04 (4.8e-07) | 2.92e-04 (1.4e-04) | - | 0.21% | 0.41% | 0.17% | 0.00% | 0.16% | 389 |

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
| simultaneous_final | 0.17% | 100.0% |
| simultaneous_previous_round | 0.20% | 100.0% |
| simultaneous_last_best_responses | 0.16% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below 0.001 (exp actors are never exactly zero; active set judged at this level).

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.13% | 0.0% | 0.17% | 0.0% | 0.11% | 0.0% |
| 2 | 0.8118 | 0.11% | 0.0% | 0.10% | 0.0% | 0.12% | 0.0% |
| 3 | 0.6441 | 0.07% | 0.0% | 0.07% | 0.0% | 0.11% | 0.0% |
| 4 | 0.4724 | 0.32% | 0.0% | 0.30% | 0.0% | 0.34% | 0.0% |
| 5 | 0.2968 | 0.40% | 0.0% | 0.58% | 0.0% | 0.24% | 0.0% |
| 6 | 0.1171 | 0.49% | 0.0% | 0.59% | 0.0% | 0.48% | 0.0% |
| 7 | 0.0000 | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% |
| 8 | 0.0000 | abs 9.98e-05 | 100.0% | abs 1.00e-04 | 100.0% | abs 9.97e-05 | 100.0% |
| 9 | 0.0000 | abs 9.98e-05 | 100.0% | abs 1.00e-04 | 100.0% | abs 9.96e-05 | 100.0% |
| 10 | 0.0000 | abs 1.01e-04 | 100.0% | abs 1.02e-04 | 100.0% | abs 1.00e-04 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.17% | 100.0% |
| simultaneous_previous_round | 0.20% | 100.0% |
| simultaneous_last_best_responses | 0.16% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below 0.001 (exp actors are never exactly zero; active set judged at this level).

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.13% | 0.0% | 0.17% | 0.0% | 0.11% | 0.0% |
| 2 | 0.8118 | 0.11% | 0.0% | 0.10% | 0.0% | 0.12% | 0.0% |
| 3 | 0.6441 | 0.07% | 0.0% | 0.07% | 0.0% | 0.11% | 0.0% |
| 4 | 0.4724 | 0.32% | 0.0% | 0.30% | 0.0% | 0.34% | 0.0% |
| 5 | 0.2968 | 0.40% | 0.0% | 0.58% | 0.0% | 0.24% | 0.0% |
| 6 | 0.1171 | 0.49% | 0.0% | 0.58% | 0.0% | 0.48% | 0.0% |
| 7 | 0.0000 | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% | abs 1.00e-04 | 100.0% |
| 8 | 0.0000 | abs 9.98e-05 | 100.0% | abs 1.00e-04 | 100.0% | abs 9.97e-05 | 100.0% |
| 9 | 0.0000 | abs 9.98e-05 | 100.0% | abs 1.00e-04 | 100.0% | abs 9.96e-05 | 100.0% |
| 10 | 0.0000 | abs 1.01e-04 | 100.0% | abs 1.02e-04 | 100.0% | abs 1.00e-04 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | -5.85e-05 [-1.1e-04, -5.2e-06] |
| 1 | 14 | 128 | -5.86e-05 [-1.1e-04, -5.3e-06] |
| 2 | 10 | 64 | -2.22e-06 [-1.0e-04, 9.9e-05] |
| 2 | 10 | 128 | -4.48e-07 [-1.0e-04, 1.0e-04] |
| 3 | 10 | 64 | 1.06e-04 [-6.2e-05, 2.7e-04] |
| 3 | 10 | 128 | 1.01e-04 [-6.6e-05, 2.7e-04] |
| 4 | 11 | 64 | 1.71e-05 [-9.6e-05, 1.3e-04] |
| 4 | 11 | 128 | 1.56e-05 [-9.7e-05, 1.3e-04] |
| 5 | 10 | 64 | -1.28e-04 [-2.1e-04, -4.6e-05] |
| 5 | 10 | 128 | -1.25e-04 [-2.1e-04, -4.3e-05] |
| 6 | 11 | 64 | -5.72e-05 [-1.9e-04, 7.1e-05] |
| 6 | 11 | 128 | -5.88e-05 [-1.9e-04, 6.9e-05] |
| 7 | 10 | 64 | -2.33e-07 [-2.3e-07, -2.3e-07] |
| 7 | 10 | 128 | -2.33e-07 [-2.3e-07, -2.3e-07] |
| 8 | 10 | 64 | 1.34e-07 [1.3e-07, 1.3e-07] |
| 8 | 10 | 128 | 1.34e-07 [1.3e-07, 1.3e-07] |
| 9 | 10 | 64 | -2.49e-08 [-2.5e-08, -2.5e-08] |
| 9 | 10 | 128 | -2.49e-08 [-2.5e-08, -2.5e-08] |
| 10 | 10 | 64 | -7.77e-08 [-7.8e-08, -7.7e-08] |
| 10 | 10 | 128 | -7.77e-08 [-7.8e-08, -7.7e-08] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


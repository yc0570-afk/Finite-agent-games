# Damped simultaneous fictitious play (cara, 10 players, eta = 0.6)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.6: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic constant Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use fresh value-only critics.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.6 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.6) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 20, 21, 20, 20, 20, 22, 20, 20, 20 | P1, P2, P10 | P1: 1.70e-02 (2.9e-03) | 4.02e-02 (5.3e-03) | - | 150.00% | 640.00% | 41.50% | 41.67% | 22.86% | 269 |
| 2 | 13, 13, 11, 10, 12, 17, 17, 10, 10, 10 | P10 | P10: 5.79e-03 (8.8e-04) | 1.58e-02 (3.8e-03) | - | 150.00% | 373.31% | 24.43% | 24.39% | 13.99% | 110 |
| 3 | 14, 14, 15, 13, 14, 11, 12, 10, 10, 10 | none | P5: 1.55e-03 (7.1e-04) | 5.65e-03 (3.1e-03) | - | 89.60% | 149.33% | 14.41% | 14.36% | 10.05% | 126 |
| 4 | 12, 11, 12, 13, 11, 17, 10, 10, 10, 10 | P8 | P8: 1.52e-03 (4.4e-04) | 4.33e-03 (2.2e-03) | - | 131.14% | 218.56% | 8.93% | 8.90% | 6.75% | 166 |
| 5 | 15, 15, 15, 15, 15, 15, 13, 10, 10, 10 | none | P1: 1.65e-03 (1.1e-03) | 4.94e-03 (2.2e-03) | - | 14.34% | 23.89% | 5.74% | 5.65% | 5.92% | 190 |
| 6 | 11, 16, 12, 18, 16, 14, 10, 10, 10, 10 | none | P5: 5.39e-04 (7.5e-04) | -1.21e-03 (1.7e-03) | - | 45.99% | 76.65% | 3.82% | 3.84% | 4.48% | 214 |
| 7 | 12, 14, 13, 12, 17, 12, 14, 10, 10, 10 | none | P5: 7.34e-04 (6.2e-04) | 5.65e-04 (1.7e-03) | - | 11.02% | 18.37% | 2.53% | 2.60% | 3.65% | 225 |
| 8 | 13, 12, 13, 12, 14, 16, 10, 10, 10, 10 | none | P1: 3.77e-04 (2.9e-04) | 2.27e-04 (1.3e-03) | - | 19.27% | 36.79% | 1.75% | 1.84% | 2.72% | 241 |
| 9 | 12, 16, 11, 12, 18, 13, 10, 10, 10, 10 | none | P5: 1.02e-03 (5.5e-04) | 7.28e-04 (1.2e-03) | - | 6.77% | 10.82% | 1.30% | 1.33% | 2.09% | 281 |
| 10 | 11, 13, 11, 10, 13, 12, 10, 10, 10, 10 | none | P1: 2.04e-04 (2.0e-04) | -1.17e-03 (9.2e-04) | - | 9.91% | 17.63% | 0.78% | 0.91% | 1.26% | 250 |
| 11 | 10, 11, 11, 10, 12, 15, 10, 10, 10, 10 | none | P1: 3.25e-04 (3.2e-04) | 5.38e-04 (7.3e-04) | - | 3.04% | 5.01% | 0.57% | 0.72% | 0.89% | 302 |
| 12 | 18, 10, 10, 15, 13, 13, 10, 10, 10, 10 | none | P2: 4.95e-04 (1.1e-04) | -4.09e-04 (6.7e-04) | - | 4.38% | 7.48% | 0.51% | 0.49% | 0.82% | 317 |
| 13 | 13, 10, 12, 10, 11, 12, 10, 10, 10, 10 | none | P6: 2.57e-04 (2.3e-04) | -6.66e-04 (5.8e-04) | - | 2.19% | 3.61% | 0.41% | 0.40% | 0.66% | 241 |
| 14 | 13, 12, 10, 11, 18, 11, 10, 10, 10, 10 | none | P1: 1.49e-04 (1.5e-04) | -2.90e-04 (5.6e-04) | - | 2.77% | 4.70% | 0.39% | 0.28% | 0.61% | 315 |
| 15 | 10, 10, 13, 11, 12, 13, 10, 10, 10, 10 | none | P4: 2.29e-04 (2.4e-04) | 2.96e-05 (5.2e-04) | - | 1.78% | 2.93% | 0.32% | 0.23% | 0.47% | 253 |
| 16 | 14, 10, 14, 10, 14, 10, 10, 10, 10, 10 | none | P5: 1.45e-04 (1.2e-04) | -3.94e-04 (4.1e-04) | - | 1.87% | 3.15% | 0.20% | 0.17% | 0.26% | 269 |
| 17 | 14, 13, 13, 10, 10, 10, 10, 10, 10, 10 | none | P4: 2.43e-05 (8.5e-05) | -2.35e-04 (3.0e-04) | - | 1.00% | 1.67% | 0.16% | 0.13% | 0.21% | 267 |
| 18 | 10, 10, 10, 11, 11, 11, 10, 10, 10, 10 | none | P3: 1.22e-04 (7.7e-07) | -2.21e-04 (3.2e-04) | - | 0.82% | 1.37% | 0.18% | 0.10% | 0.27% | 224 |
| 19 | 10, 10, 10, 10, 12, 14, 10, 10, 10, 10 | none | P6: 1.19e-04 (1.4e-04) | 1.71e-06 (2.0e-04) | - | 0.53% | 0.89% | 0.20% | 0.08% | 0.25% | 262 |
| 20 | 13, 12, 10, 10, 10, 13, 10, 10, 10, 10 | none | P4: 1.51e-04 (2.0e-04) | 1.15e-04 (3.4e-04) | - | 0.53% | 0.89% | 0.21% | 0.06% | 0.32% | 278 |
| 21 | 10, 10, 14, 13, 10, 13, 10, 10, 10, 10 | none | P6: 1.34e-04 (1.3e-04) | 1.76e-04 (3.6e-04) | - | 1.05% | 1.75% | 0.17% | 0.05% | 0.29% | 283 |
| 22 | 13, 15, 11, 10, 12, 10, 10, 10, 10, 10 | none | P4: 6.64e-05 (1.1e-04) | -3.15e-04 (2.7e-04) | - | 0.46% | 0.77% | 0.12% | 0.04% | 0.16% | 248 |
| 23 | 12, 10, 10, 12, 10, 13, 10, 10, 10, 10 | none | P2: 9.24e-05 (1.1e-04) | 8.82e-05 (3.2e-04) | - | 0.24% | 0.41% | 0.19% | 0.03% | 0.26% | 256 |
| 24 | 10, 14, 13, 10, 10, 10, 10, 10, 10, 10 | none | P4: 9.74e-05 (1.6e-04) | 9.61e-06 (3.2e-04) | - | 0.82% | 1.36% | 0.14% | 0.02% | 0.20% | 271 |
| 25 | 10, 11, 12, 10, 10, 14, 10, 10, 10, 10 | none | P3: 4.39e-05 (1.3e-04) | -6.49e-05 (3.0e-04) | - | 0.50% | 0.84% | 0.20% | 0.02% | 0.27% | 265 |
| 26 | 11, 10, 15, 12, 13, 10, 10, 10, 10, 10 | none | P4: 2.10e-04 (2.1e-04) | 3.83e-04 (3.5e-04) | - | 0.47% | 0.78% | 0.17% | 0.01% | 0.24% | 276 |
| 27 | 10, 10, 10, 10, 10, 15, 10, 10, 10, 10 | none | P2: 3.55e-04 (1.4e-04) | 1.40e-04 (3.1e-04) | - | 0.66% | 1.10% | 0.19% | 0.01% | 0.30% | 277 |
| 28 | 12, 18, 16, 10, 10, 10, 10, 10, 10, 10 | none | P2: 4.23e-05 (1.7e-04) | -3.28e-04 (2.4e-04) | - | 0.74% | 1.23% | 0.16% | 0.01% | 0.20% | 312 |
| 29 | 15, 10, 11, 10, 10, 10, 10, 10, 10, 10 | none | P5: 8.63e-05 (1.2e-06) | -1.29e-04 (2.9e-04) | - | 0.26% | 0.43% | 0.22% | 0.01% | 0.29% | 241 |
| 30 | 10, 10, 10, 12, 10, 11, 10, 10, 10, 10 | none | P5: 4.03e-04 (2.3e-04) | 8.78e-05 (3.8e-04) | - | 0.72% | 1.20% | 0.36% | 0.00% | 0.47% | 244 |
| 31 | 12, 10, 10, 10, 11, 10, 10, 10, 10, 10 | none | P1: 2.05e-04 (2.3e-04) | 5.56e-04 (3.6e-04) | - | 0.28% | 0.47% | 0.29% | 0.00% | 0.29% | 249 |
| 32 | 14, 10, 10, 11, 15, 11, 10, 10, 10, 10 | none | P5: 1.37e-04 (6.1e-05) | 1.64e-04 (2.6e-04) | - | 0.60% | 1.00% | 0.24% | 0.00% | 0.25% | 290 |
| 33 | 10, 10, 10, 11, 10, 10, 10, 10, 10, 10 | none | P3: 1.68e-04 (5.3e-07) | -4.65e-05 (1.4e-04) | - | 0.18% | 0.30% | 0.20% | 0.00% | 0.20% | 241 |
| 34 | 10, 12, 15, 10, 10, 10, 10, 10, 10, 10 | none | P3: 2.01e-04 (7.0e-05) | 6.48e-06 (2.1e-04) | - | 0.28% | 0.47% | 0.19% | 0.00% | 0.24% | 288 |
| 35 | 14, 11, 10, 10, 14, 10, 10, 10, 10, 10 | none | P3: 2.00e-04 (1.7e-04) | 4.68e-04 (2.3e-04) | - | 0.25% | 0.42% | 0.19% | 0.00% | 0.21% | 274 |
| 36 | 10, 10, 10, 15, 13, 10, 10, 10, 10, 10 | none | P3: 5.82e-05 (8.9e-05) | -3.08e-04 (2.4e-04) | - | 0.26% | 0.44% | 0.20% | 0.00% | 0.21% | 287 |
| 37 | 10, 11, 10, 12, 10, 10, 10, 10, 10, 10 | none | P6: 9.60e-05 (9.6e-05) | 5.48e-05 (1.6e-04) | - | 0.14% | 0.23% | 0.19% | 0.00% | 0.20% | 243 |
| 38 | 10, 10, 11, 10, 10, 11, 10, 10, 10, 10 | none | P2: 1.93e-04 (9.7e-05) | -4.28e-04 (3.7e-04) | - | 0.40% | 0.67% | 0.29% | 0.00% | 0.38% | 236 |
| 39 | 10, 10, 10, 12, 12, 10, 10, 10, 10, 10 | none | P5: 1.43e-04 (1.4e-04) | -3.14e-04 (2.8e-04) | - | 0.81% | 1.34% | 0.26% | 0.00% | 0.30% | 251 |
| 40 | 14, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P5: 1.32e-04 (7.5e-05) | -1.94e-04 (3.6e-04) | - | 0.97% | 1.62% | 0.21% | 0.00% | 0.24% | 264 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 10, 10, 10, 10, 10, 10, 10, 10, 10, 10.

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
| simultaneous_final | 0.21% | 100.0% |
| simultaneous_previous_round | 0.26% | 100.0% |
| simultaneous_last_best_responses | 0.24% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.21% | 0.0% | 0.29% | 0.0% | 0.16% | 0.0% |
| 2 | 0.8118 | 0.08% | 0.0% | 0.04% | 0.0% | 0.12% | 0.0% |
| 3 | 0.6441 | 0.26% | 0.0% | 0.07% | 0.0% | 0.38% | 0.0% |
| 4 | 0.4724 | 0.20% | 0.0% | 0.08% | 0.0% | 0.37% | 0.0% |
| 5 | 0.2968 | 0.09% | 0.0% | 0.35% | 0.0% | 0.14% | 0.0% |
| 6 | 0.1171 | 1.19% | 0.0% | 2.13% | 0.0% | 0.61% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.21% | 100.0% |
| simultaneous_previous_round | 0.26% | 100.0% |
| simultaneous_last_best_responses | 0.24% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.21% | 0.0% | 0.29% | 0.0% | 0.16% | 0.0% |
| 2 | 0.8118 | 0.08% | 0.0% | 0.04% | 0.0% | 0.12% | 0.0% |
| 3 | 0.6441 | 0.25% | 0.0% | 0.07% | 0.0% | 0.38% | 0.0% |
| 4 | 0.4724 | 0.20% | 0.0% | 0.08% | 0.0% | 0.37% | 0.0% |
| 5 | 0.2968 | 0.09% | 0.0% | 0.35% | 0.0% | 0.14% | 0.0% |
| 6 | 0.1171 | 1.18% | 0.0% | 2.12% | 0.0% | 0.61% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | 3.41e-06 [-9.6e-05, 1.0e-04] |
| 1 | 14 | 128 | 2.53e-06 [-9.7e-05, 1.0e-04] |
| 2 | 10 | 64 | 7.83e-05 [-8.4e-06, 1.7e-04] |
| 2 | 10 | 128 | 7.95e-05 [-7.3e-06, 1.7e-04] |
| 3 | 10 | 64 | 9.24e-05 [-1.1e-04, 3.0e-04] |
| 3 | 10 | 128 | 8.58e-05 [-1.2e-04, 2.9e-04] |
| 4 | 11 | 64 | 1.26e-04 [2.6e-05, 2.3e-04] |
| 4 | 11 | 128 | 1.24e-04 [2.4e-05, 2.2e-04] |
| 5 | 10 | 64 | -2.07e-06 [-6.5e-05, 6.1e-05] |
| 5 | 10 | 128 | -1.53e-06 [-6.5e-05, 6.2e-05] |
| 6 | 10 | 64 | -2.91e-05 [-8.8e-05, 2.9e-05] |
| 6 | 10 | 128 | -2.82e-05 [-8.7e-05, 3.0e-05] |
| 7 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 7 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


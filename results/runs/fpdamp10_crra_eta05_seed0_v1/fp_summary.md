# Simultaneous fictitious play (crra, 10 players)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of at most 40.

Simultaneous fictitious play (Han, Hu and Long 2020) with outer damping eta = 0.5 (package 20261125a): in every round each player computes a converged best response against the profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every player's policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta; eta = 1 is the undamped scheme. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the other schemes. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: none: no finite-difference reference exists for ten players; exploitability estimates and final probes only.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 31, 30, 29, 23, 51, 34, 25, 20, 20, 25 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P10: 3.91e-01 (1.3e-02) | 1.29e+00 (2.1e-02) | - | 97.93% | 1070.49% | 422 |
| 2 | 23, 44, 33, 22, 23, 41, 45, 36, 43, 28 | P1, P2, P3, P5, P6, P7, P8, P9, P10 | P10: 1.47e-01 (8.3e-03) | 4.25e-01 (1.7e-02) | - | 54.66% | 180.72% | 319 |
| 3 | 17, 19, 36, 24, 43, 17, 21, 28, 10, 18 | P7, P8, P9, P10 | P10: 6.89e-02 (6.1e-03) | 2.13e-01 (1.2e-02) | - | 55.95% | 183.20% | 348 |
| 4 | 33, 11, 22, 16, 16, 20, 30, 28, 17, 10 | P5, P6, P8, P9, P10 | P10: 2.50e-02 (5.6e-03) | 9.18e-02 (9.5e-03) | - | 39.91% | 100.23% | 311 |
| 5 | 11, 10, 16, 13, 25, 31, 17, 11, 14, 12 | P9, P10 | P10: 1.84e-02 (2.5e-03) | 5.12e-02 (6.3e-03) | - | 38.47% | 105.73% | 334 |
| 6 | 11, 28, 19, 12, 17, 12, 20, 14, 10, 10 | P5, P8, P9, P10 | P10: 1.07e-02 (1.5e-03) | 3.11e-02 (4.1e-03) | - | 44.82% | 117.23% | 338 |
| 7 | 11, 26, 11, 17, 13, 16, 16, 24, 11, 22 | P8, P9, P10 | P10: 5.25e-03 (8.7e-04) | 1.35e-02 (3.3e-03) | - | 19.20% | 38.40% | 345 |
| 8 | 20, 14, 10, 10, 26, 10, 11, 14, 11, 10 | P6, P10 | P10: 3.02e-03 (4.6e-04) | 8.78e-03 (2.3e-03) | - | 61.92% | 123.85% | 383 |
| 9 | 26, 16, 13, 10, 14, 28, 10, 12, 13, 10 | none | P3: 1.40e-03 (9.6e-04) | 4.01e-03 (2.3e-03) | - | 24.11% | 45.16% | 452 |
| 10 | 13, 10, 23, 10, 10, 19, 10, 22, 13, 10 | none | P10: 8.95e-04 (6.4e-05) | 6.70e-05 (2.0e-03) | - | 11.22% | 22.44% | 408 |
| 11 | 16, 10, 13, 15, 33, 22, 13, 11, 13, 11 | none | P1: 8.82e-04 (8.2e-04) | 3.62e-03 (1.9e-03) | - | 19.10% | 36.85% | 604 |
| 12 | 17, 10, 10, 15, 10, 15, 13, 12, 14, 12 | none | P4: 8.96e-04 (7.2e-04) | 1.94e-03 (1.5e-03) | - | 18.15% | 32.28% | 392 |
| 13 | 12, 11, 10, 17, 10, 10, 12, 12, 12, 10 | none | P4: 1.15e-03 (7.5e-04) | 2.12e-03 (1.5e-03) | - | 8.97% | 17.94% | 430 |
| 14 | 21, 11, 10, 13, 14, 22, 30, 24, 10, 13 | none | P3: 5.86e-04 (9.3e-04) | 1.47e-03 (1.6e-03) | - | 10.36% | 19.10% | 689 |
| 15 | 11, 11, 14, 18, 15, 12, 10, 18, 11, 12 | none | P2: 7.69e-04 (4.1e-04) | 7.59e-04 (1.4e-03) | - | 11.89% | 22.36% | 428 |
| 16 | 15, 10, 23, 14, 18, 38, 15, 10, 18, 10 | none | P4: 1.18e-03 (7.5e-04) | -2.63e-04 (1.5e-03) | - | 11.81% | 23.60% | 779 |
| 17 | 12, 13, 14, 14, 14, 20, 13, 21, 11, 15 | none | P2: 7.90e-04 (6.7e-04) | -2.12e-03 (1.7e-03) | - | 15.72% | 36.37% | 477 |
| 18 | 38, 14, 10, 18, 11, 33, 14, 16, 14, 10 | none | P7: 1.36e-04 (3.2e-04) | -3.14e-03 (1.7e-03) | - | 16.09% | 32.18% | 787 |
| 19 | 10, 10, 15, 13, 26, 12, 15, 15, 12, 10 | none | P4: 5.28e-04 (7.2e-04) | -1.53e-03 (1.6e-03) | - | 15.33% | 30.67% | 570 |
| 20 | 13, 10, 10, 10, 30, 28, 10, 10, 15, 12 | none | P4: 7.39e-04 (7.4e-04) | 6.35e-04 (1.7e-03) | - | 14.74% | 29.48% | 685 |
| 21 | 10, 10, 29, 10, 16, 10, 21, 11, 12, 11 | none | P7: 3.68e-04 (4.0e-04) | -1.76e-03 (1.8e-03) | - | 13.16% | 26.03% | 658 |
| 22 | 10, 27, 12, 10, 13, 19, 32, 18, 11, 13 | none | P3: 6.56e-04 (5.7e-04) | 4.72e-04 (1.5e-03) | - | 9.82% | 19.65% | 685 |
| 23 | 11, 10, 11, 10, 21, 36, 13, 47, 16, 13 | none | P4: 7.99e-04 (5.6e-04) | 1.59e-03 (1.5e-03) | - | 8.09% | 16.17% | 943 |
| 24 | 10, 18, 12, 10, 11, 13, 20, 19, 10, 10 | none | P4: 7.76e-04 (8.4e-04) | -1.23e-03 (1.6e-03) | - | 8.76% | 17.35% | 487 |
| 25 | 12, 18, 22, 17, 19, 31, 11, 21, 16, 14 | none | P1: 6.72e-04 (8.9e-04) | 5.44e-04 (1.7e-03) | - | 11.11% | 22.22% | 679 |
| 26 | 12, 10, 10, 14, 12, 12, 12, 13, 12, 11 | none | P2: 1.05e-03 (4.4e-04) | 5.11e-04 (1.7e-03) | - | 12.45% | 24.91% | 384 |
| 27 | 10, 10, 10, 10, 11, 37, 38, 11, 10, 24 | none | P4: 6.87e-04 (6.9e-04) | -4.82e-04 (1.2e-03) | - | 12.22% | 24.45% | 888 |
| 28 | 18, 10, 23, 15, 10, 47, 10, 32, 13, 12 | none | P3: 9.26e-04 (6.2e-04) | 2.16e-04 (1.5e-03) | - | 8.54% | 17.07% | 1006 |
| 29 | 10, 10, 14, 10, 12, 10, 17, 10, 11, 11 | none | P7: 4.86e-04 (2.0e-04) | -4.47e-04 (1.3e-03) | P3 | 42.37% | 62.58% | 398 |
| 30 | 10, 13, 16, 13, 10, 27, 16, 20, 25, 19 | none | P3: 8.69e-04 (1.1e-03) | 2.34e-03 (1.8e-03) | - | 23.00% | 45.99% | 626 |
| 31 | 14, 11, 10, 15, 14, 27, 13, 18, 10, 19 | none | P5: 2.34e-04 (5.4e-04) | -3.08e-03 (1.8e-03) | - | 15.38% | 30.76% | 588 |
| 32 | 21, 10, 26, 16, 12, 10, 10, 10, 13, 10 | none | P6: 7.32e-04 (4.1e-04) | 5.00e-04 (1.7e-03) | - | 7.70% | 15.40% | 617 |
| 33 | 24, 10, 11, 14, 32, 16, 11, 11, 14, 13 | none | P3: 1.24e-03 (9.3e-04) | 2.49e-03 (1.8e-03) | - | 7.58% | 15.17% | 662 |
| 34 | 15, 12, 21, 18, 14, 14, 16, 13, 12, 13 | none | P1: 7.53e-04 (6.9e-04) | -2.24e-03 (1.8e-03) | - | 16.01% | 32.01% | 467 |
| 35 | 26, 16, 10, 29, 10, 21, 33, 18, 12, 10 | none | P3: 1.57e-03 (7.4e-04) | 2.31e-03 (1.3e-03) | - | 11.02% | 22.05% | 653 |
| 36 | 12, 24, 25, 10, 16, 15, 31, 10, 10, 12 | none | P3: 1.06e-03 (5.9e-04) | -7.54e-04 (1.4e-03) | - | 8.47% | 16.94% | 607 |
| 37 | 11, 10, 11, 10, 37, 18, 31, 31, 14, 10 | none | P1: 1.35e-03 (9.2e-04) | 2.98e-03 (1.6e-03) | - | 5.89% | 11.78% | 691 |
| 38 | 10, 10, 18, 10, 31, 32, 13, 15, 11, 11 | none | P4: 1.28e-03 (7.3e-04) | 5.94e-04 (1.4e-03) | - | 8.26% | 16.52% | 624 |
| 39 | 10, 11, 15, 14, 10, 10, 10, 27, 21, 13 | none | P5: 1.82e-04 (4.8e-04) | -1.29e-03 (1.3e-03) | - | 7.04% | 14.08% | 536 |
| 40 | 10, 10, 14, 14, 33, 25, 45, 10, 11, 11 | none | P4: 1.32e-03 (9.1e-04) | 1.12e-03 (1.8e-03) | - | 11.98% | 23.96% | 872 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.421, 0.413, 0.426, 0.461, 0.38, 0.426, 0.406, 0.435, 0.414, 0.405.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 1 | 0 | 1 | 0 |
| 4 | 40 | 0 | 0 | 0 | 0 |
| 5 | 40 | 0 | 0 | 0 | 0 |
| 6 | 40 | 0 | 0 | 0 | 0 |
| 7 | 40 | 0 | 0 | 0 | 0 |
| 8 | 40 | 0 | 0 | 0 | 0 |
| 9 | 40 | 0 | 0 | 0 | 0 |
| 10 | 40 | 0 | 0 | 0 | 0 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 29 | 3 | worse than the start | 1.739e-03 | 1.7e-03 | 0 | 8.50e-01 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 13 | 64 | 6.74e-04 [-7.7e-06, 1.4e-03] |
| 1 | 13 | 128 | 6.78e-04 [-4.1e-06, 1.4e-03] |
| 2 | 10 | 64 | 3.24e-05 [-5.1e-04, 5.7e-04] |
| 2 | 10 | 128 | -1.85e-05 [-5.6e-04, 5.2e-04] |
| 3 | 16 | 64 | 4.17e-05 [-6.6e-04, 7.5e-04] |
| 3 | 16 | 128 | 3.74e-05 [-6.7e-04, 7.4e-04] |
| 4 | 12 | 64 | -4.51e-04 [-1.0e-03, 1.2e-04] |
| 4 | 12 | 128 | -5.13e-04 [-1.1e-03, 5.9e-05] |
| 5 | 19 | 64 | 1.13e-04 [-1.9e-04, 4.2e-04] |
| 5 | 19 | 128 | 1.41e-04 [-1.6e-04, 4.4e-04] |
| 6 | 37 | 64 | -2.38e-05 [-3.0e-04, 2.5e-04] |
| 6 | 37 | 128 | -2.35e-05 [-3.0e-04, 2.5e-04] |
| 7 | 10 | 64 | 1.16e-04 [-1.2e-06, 2.3e-04] |
| 7 | 10 | 128 | 1.15e-04 [-2.1e-06, 2.3e-04] |
| 8 | 13 | 64 | 4.76e-05 [-6.8e-05, 1.6e-04] |
| 8 | 13 | 128 | 2.59e-05 [-8.2e-05, 1.3e-04] |
| 9 | 15 | 64 | -7.16e-05 [-1.8e-04, 4.0e-05] |
| 9 | 15 | 128 | -7.13e-05 [-1.8e-04, 4.0e-05] |
| 10 | 10 | 64 | 2.08e-05 [-3.9e-05, 8.1e-05] |
| 10 | 10 | 128 | 2.04e-05 [-4.0e-05, 8.1e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No reference exists for this model with ten players: gains, policy changes and probes only.


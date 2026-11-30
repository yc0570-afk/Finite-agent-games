# Simultaneous fictitious play (crra, 10 players)

Mode **formal**, seed 0, status **complete**, 50 completed rounds of at most 50.

Simultaneous fictitious play (Han, Hu and Long 2020) with outer damping eta = 0.3 (package 20261125a): in every round each player computes a converged best response against the profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every player's policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta; eta = 1 is the undamped scheme. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the other schemes. 50 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: none: no finite-difference reference exists for ten players; exploitability estimates and final probes only.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.3 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 31, 30, 29, 23, 51, 34, 25, 20, 20, 25 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | P10: 3.91e-01 (1.3e-02) | 1.29e+00 (2.1e-02) | - | 42.26% | 1070.49% | 426 |
| 2 | 23, 14, 43, 14, 26, 30, 28, 22, 18, 10 | P3, P4, P5, P6, P7, P8, P9, P10 | P10: 2.38e-01 (9.5e-03) | 6.79e-01 (1.8e-02) | - | 38.31% | 555.00% | 297 |
| 3 | 29, 28, 18, 17, 32, 27, 20, 46, 15, 11 | P5, P6, P7, P8, P9, P10 | P10: 1.39e-01 (8.7e-03) | 3.84e-01 (1.6e-02) | - | 31.65% | 269.04% | 366 |
| 4 | 19, 18, 20, 23, 10, 32, 18, 14, 38, 13 | P1, P6, P7, P8, P9, P10 | P10: 8.40e-02 (8.2e-03) | 2.40e-01 (1.4e-02) | - | 27.48% | 179.71% | 348 |
| 5 | 10, 12, 16, 21, 14, 19, 11, 10, 13, 14 | P7, P8, P9, P10 | P10: 5.58e-02 (6.8e-03) | 1.64e-01 (1.2e-02) | - | 24.82% | 143.49% | 231 |
| 6 | 12, 11, 12, 10, 18, 11, 35, 17, 10, 10 | P8, P9, P10 | P10: 5.28e-02 (4.6e-03) | 1.34e-01 (9.3e-03) | - | 24.94% | 148.02% | 406 |
| 7 | 11, 10, 11, 20, 12, 37, 11, 27, 10, 11 | P4, P7, P8, P9, P10 | P10: 2.98e-02 (3.4e-03) | 9.29e-02 (7.8e-03) | P5 | 24.34% | 144.36% | 455 |
| 8 | 10, 11, 12, 16, 10, 37, 10, 18, 10, 10 | P9, P10 | P10: 2.48e-02 (3.5e-03) | 5.84e-02 (7.1e-03) | - | 19.14% | 93.26% | 503 |
| 9 | 13, 11, 21, 11, 14, 14, 16, 24, 10, 13 | P8, P10 | P10: 1.23e-02 (3.2e-03) | 3.51e-02 (6.2e-03) | - | 17.64% | 80.06% | 387 |
| 10 | 10, 11, 13, 10, 18, 33, 17, 11, 10, 18 | P8, P9, P10 | P10: 1.23e-02 (1.7e-03) | 3.31e-02 (4.5e-03) | - | 14.27% | 61.69% | 527 |
| 11 | 15, 10, 14, 10, 17, 34, 13, 11, 12, 10 | P8, P10 | P10: 7.84e-03 (1.7e-03) | 1.92e-02 (4.3e-03) | - | 13.98% | 51.65% | 644 |
| 12 | 10, 12, 10, 10, 12, 12, 15, 28, 10, 11 | P9, P10 | P10: 5.60e-03 (1.1e-03) | 1.47e-02 (3.5e-03) | - | 13.38% | 60.64% | 606 |
| 13 | 19, 10, 12, 13, 27, 54, 10, 15, 12, 10 | P8, P10 | P10: 5.13e-03 (5.9e-04) | 7.48e-03 (2.9e-03) | P9 | 10.21% | 42.45% | 1220 |
| 14 | 18, 16, 14, 13, 21, 15, 30, 11, 11, 10 | P10 | P10: 3.24e-03 (6.2e-04) | 2.46e-03 (3.4e-03) | - | 7.38% | 26.12% | 716 |
| 15 | 11, 10, 17, 18, 15, 27, 11, 17, 12, 11 | P7 | P7: 1.97e-03 (2.4e-04) | 5.48e-03 (2.4e-03) | - | 9.15% | 30.50% | 779 |
| 16 | 11, 10, 13, 14, 10, 12, 19, 10, 10, 14 | P7 | P7: 1.33e-03 (2.8e-04) | 3.32e-03 (2.0e-03) | - | 5.70% | 20.92% | 748 |
| 17 | 14, 10, 14, 14, 24, 12, 10, 17, 30, 16 | none | P8: 9.65e-04 (2.7e-04) | 8.33e-04 (2.0e-03) | - | 8.10% | 27.00% | 1008 |
| 18 | 12, 11, 27, 11, 11, 21, 20, 13, 14, 10 | none | P2: 8.37e-04 (1.3e-03) | -1.43e-03 (2.2e-03) | - | 9.03% | 30.11% | 1049 |
| 19 | 10, 11, 10, 13, 11, 10, 20, 10, 12, 12 | none | P1: 1.00e-03 (5.8e-04) | 1.97e-03 (1.7e-03) | - | 24.35% | 81.16% | 594 |
| 20 | 10, 10, 10, 10, 19, 13, 10, 18, 14, 14 | none | P10: 9.89e-04 (1.8e-04) | 4.11e-03 (1.7e-03) | - | 8.24% | 27.45% | 665 |
| 21 | 19, 10, 10, 12, 11, 25, 17, 10, 12, 10 | none | P1: 7.20e-04 (6.9e-04) | 1.29e-03 (1.7e-03) | - | 4.97% | 16.89% | 880 |
| 22 | 12, 10, 14, 23, 12, 10, 13, 14, 14, 10 | none | P3: 1.20e-03 (4.8e-04) | 1.08e-03 (1.7e-03) | - | 7.65% | 23.50% | 866 |
| 23 | 12, 17, 14, 10, 19, 14, 22, 10, 12, 11 | P2 | P2: 1.40e-03 (3.4e-04) | 1.47e-03 (1.6e-03) | - | 5.41% | 18.02% | 985 |
| 24 | 10, 15, 10, 10, 34, 46, 27, 31, 15, 10 | none | P4: 1.66e-03 (6.4e-04) | 1.39e-03 (1.4e-03) | - | 9.80% | 31.71% | 2133 |
| 25 | 11, 14, 14, 10, 18, 18, 29, 10, 11, 22 | none | P3: 5.28e-04 (5.9e-04) | 2.04e-04 (1.4e-03) | - | 7.35% | 24.48% | 1186 |
| 26 | 13, 10, 19, 10, 15, 36, 22, 18, 10, 10 | none | P3: 5.87e-04 (5.9e-04) | -1.07e-04 (1.3e-03) | P10 | 5.65% | 18.12% | 1136 |
| 27 | 13, 10, 15, 11, 17, 45, 17, 11, 10, 18 | none | P2: 9.47e-04 (1.1e-03) | -7.83e-04 (1.6e-03) | - | 6.70% | 22.34% | 1384 |
| 28 | 13, 10, 11, 10, 15, 18, 27, 11, 16, 10 | none | P2: 1.06e-03 (4.9e-04) | 1.43e-03 (1.5e-03) | - | 5.57% | 18.56% | 830 |
| 29 | 12, 10, 11, 10, 10, 12, 11, 13, 12, 11 | none | P5: 7.59e-04 (1.0e-03) | 3.28e-04 (1.6e-03) | - | 6.90% | 21.47% | 497 |
| 30 | 10, 10, 18, 20, 15, 11, 10, 11, 15, 12 | none | P4: 1.43e-03 (6.0e-04) | 2.23e-03 (1.5e-03) | - | 5.26% | 17.52% | 737 |
| 31 | 11, 24, 12, 20, 11, 20, 11, 20, 11, 12 | none | P1: 6.48e-04 (5.4e-04) | -4.50e-04 (1.6e-03) | - | 22.08% | 57.84% | 840 |
| 32 | 10, 13, 10, 12, 19, 11, 23, 11, 10, 18 | none | P6: 9.55e-04 (5.4e-04) | 3.46e-04 (1.1e-03) | - | 7.57% | 25.23% | 777 |
| 33 | 14, 11, 10, 10, 16, 11, 12, 20, 18, 13 | none | P1: 5.36e-04 (5.8e-04) | 3.50e-04 (1.4e-03) | P10 | 6.61% | 20.02% | 697 |
| 34 | 13, 17, 10, 12, 13, 11, 16, 24, 10, 13 | none | P5: 9.34e-04 (6.3e-04) | 1.81e-03 (1.6e-03) | - | 5.90% | 19.67% | 859 |
| 35 | 10, 10, 13, 12, 15, 16, 15, 20, 11, 19 | none | P2: 6.45e-04 (9.4e-04) | 1.50e-03 (1.7e-03) | - | 5.04% | 16.79% | 747 |
| 36 | 11, 10, 10, 31, 10, 29, 10, 11, 11, 10 | none | P2: 8.31e-04 (9.5e-04) | -9.41e-04 (1.8e-03) | - | 5.19% | 17.29% | 1069 |
| 37 | 16, 14, 12, 12, 12, 11, 15, 16, 11, 11 | none | P2: 1.32e-03 (7.8e-04) | 2.01e-04 (1.3e-03) | - | 6.28% | 20.19% | 655 |
| 38 | 14, 10, 12, 16, 20, 11, 11, 25, 13, 11 | none | P6: 2.41e-04 (2.3e-04) | -2.27e-03 (1.4e-03) | - | 4.06% | 13.54% | 791 |
| 39 | 11, 12, 11, 21, 14, 17, 50, 10, 10, 11 | none | P1: 1.67e-03 (6.9e-04) | 2.79e-03 (1.5e-03) | - | 6.83% | 22.14% | 1482 |
| 40 | 10, 14, 10, 12, 15, 13, 18, 16, 22, 10 | none | P2: 5.55e-04 (2.1e-04) | 8.51e-04 (1.3e-03) | - | 9.71% | 29.47% | 813 |
| 41 | 11, 18, 22, 17, 39, 12, 22, 16, 10, 14 | none | P6: 5.44e-04 (2.4e-04) | -1.01e-03 (1.4e-03) | - | 6.70% | 22.35% | 1468 |
| 42 | 10, 11, 18, 18, 10, 14, 16, 26, 10, 13 | none | P1: 6.66e-04 (6.7e-04) | -3.20e-04 (1.2e-03) | - | 8.18% | 23.66% | 997 |
| 43 | 10, 11, 23, 16, 31, 10, 12, 10, 23, 15 | none | P4: 3.06e-04 (7.2e-04) | -1.37e-03 (1.4e-03) | - | 4.25% | 14.38% | 1195 |
| 44 | 13, 11, 23, 13, 37, 10, 17, 13, 10, 17 | P3 | P3: 1.25e-03 (3.8e-04) | 5.84e-04 (1.1e-03) | - | 4.11% | 13.80% | 1143 |
| 45 | 10, 10, 11, 17, 22, 27, 16, 10, 10, 15 | none | P3: 6.47e-04 (5.5e-04) | 3.97e-04 (1.2e-03) | - | 4.88% | 16.28% | 1194 |
| 46 | 12, 10, 33, 10, 16, 21, 18, 11, 10, 12 | none | P6: 4.57e-04 (2.5e-04) | 9.44e-04 (1.4e-03) | - | 6.44% | 21.48% | 1001 |
| 47 | 12, 10, 14, 10, 14, 21, 23, 27, 10, 13 | none | P1: 1.29e-03 (5.1e-04) | 9.01e-04 (1.3e-03) | - | 20.65% | 68.82% | 905 |
| 48 | 17, 10, 13, 10, 13, 19, 27, 13, 16, 10 | none | P3: 5.65e-04 (5.2e-04) | -3.41e-04 (1.3e-03) | - | 5.35% | 17.85% | 980 |
| 49 | 15, 10, 10, 10, 11, 24, 23, 11, 14, 13 | none | P1: 1.02e-03 (4.5e-04) | 9.18e-05 (1.1e-03) | - | 5.61% | 17.73% | 902 |
| 50 | 10, 10, 10, 15, 24, 10, 10, 25, 10, 15 | none | P3: 6.00e-04 (4.9e-04) | -1.37e-03 (1.4e-03) | - | 4.10% | 13.33% | 926 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 23, 23, 23, 23, 23, 23, 23, 23, 23, 23.

Initial mean efforts on the monitor states: 0.421, 0.413, 0.426, 0.461, 0.38, 0.426, 0.406, 0.435, 0.414, 0.405.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 50 | 0 | 0 | 0 | 0 |
| 2 | 50 | 0 | 0 | 0 | 0 |
| 3 | 50 | 0 | 0 | 0 | 0 |
| 4 | 50 | 0 | 0 | 0 | 0 |
| 5 | 50 | 1 | 0 | 1 | 0 |
| 6 | 50 | 0 | 0 | 0 | 0 |
| 7 | 50 | 0 | 0 | 0 | 0 |
| 8 | 50 | 0 | 0 | 0 | 0 |
| 9 | 50 | 1 | 0 | 1 | 0 |
| 10 | 50 | 2 | 0 | 2 | 0 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 7 | 5 | worse than the start | 1.092e-03 | 1.1e-03 | 0 | 3.64e-01 |
| 13 | 9 | worse than the start | 3.791e-03 | 1.4e-03 | 0 | 3.08e-01 |
| 26 | 10 | worse than the start | 3.818e-03 | 1.6e-03 | 0 | 7.25e-01 |
| 33 | 10 | worse than the start | 5.475e-03 | 2.3e-03 | 0 | 1.42e+00 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 10 | 64 | -4.73e-04 [-1.1e-03, 1.9e-04] |
| 1 | 10 | 128 | -4.40e-04 [-1.1e-03, 2.2e-04] |
| 2 | 12 | 64 | 3.46e-04 [-2.0e-04, 8.9e-04] |
| 2 | 12 | 128 | 3.32e-04 [-2.2e-04, 8.9e-04] |
| 3 | 11 | 64 | 1.17e-04 [-4.2e-04, 6.6e-04] |
| 3 | 11 | 128 | 9.91e-05 [-4.3e-04, 6.3e-04] |
| 4 | 14 | 64 | 3.88e-04 [-7.9e-05, 8.6e-04] |
| 4 | 14 | 128 | 3.63e-04 [-1.1e-04, 8.3e-04] |
| 5 | 10 | 64 | -1.12e-04 [-4.7e-04, 2.4e-04] |
| 5 | 10 | 128 | -1.36e-04 [-4.9e-04, 2.2e-04] |
| 6 | 11 | 64 | -1.62e-05 [-2.5e-04, 2.1e-04] |
| 6 | 11 | 128 | -5.74e-05 [-2.8e-04, 1.7e-04] |
| 7 | 10 | 64 | 1.56e-04 [-3.0e-06, 3.1e-04] |
| 7 | 10 | 128 | 1.55e-04 [-3.5e-06, 3.1e-04] |
| 8 | 21 | 64 | 5.78e-05 [-4.6e-05, 1.6e-04] |
| 8 | 21 | 128 | 5.80e-05 [-4.6e-05, 1.6e-04] |
| 9 | 13 | 64 | -3.83e-05 [-1.3e-04, 5.4e-05] |
| 9 | 13 | 128 | -3.82e-05 [-1.3e-04, 5.4e-05] |
| 10 | 10 | 64 | -1.80e-05 [-6.5e-05, 2.9e-05] |
| 10 | 10 | 128 | -1.76e-05 [-6.5e-05, 3.0e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No reference exists for this model with ten players: gains, policy changes and probes only.


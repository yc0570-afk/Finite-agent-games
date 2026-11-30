# Simultaneous fictitious play (crra, 4 players)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of at most 40.

Simultaneous fictitious play (Han, Hu and Long 2020) with outer damping eta = 0.5 (package 20261125a): in every round each player computes a converged best response against the profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every player's policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta; eta = 1 is the undamped scheme. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the other schemes. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 35, 36, 30, 43 | P1, P2, P3, P4 | P4: 3.89e+00 (7.3e-02) | 4.39e+00 (7.4e-02) | - | 82.91% | 524.03% | 217 |
| 2 | 20, 36, 37, 10 | P1, P2, P3, P4 | P4: 1.35e+00 (3.0e-02) | 1.49e+00 (3.2e-02) | - | 99.93% | 1201.76% | 154 |
| 3 | 13, 24, 18, 10 | P2, P4 | P4: 5.39e-01 (1.6e-02) | 5.65e-01 (1.8e-02) | - | 99.74% | 600.52% | 103 |
| 4 | 24, 17, 15, 10 | P1, P4 | P4: 2.46e-01 (9.9e-03) | 2.74e-01 (1.2e-02) | - | 100.00% | 301.03% | 105 |
| 5 | 10, 15, 11, 10 | P4 | P4: 1.19e-01 (5.9e-03) | 1.30e-01 (7.8e-03) | - | 75.25% | 150.50% | 61 |
| 6 | 10, 16, 10, 10 | P4 | P4: 6.06e-02 (3.7e-03) | 6.69e-02 (5.7e-03) | P1 | 37.63% | 75.27% | 62 |
| 7 | 12, 13, 11, 10 | P4 | P4: 2.79e-02 (2.7e-03) | 2.67e-02 (4.5e-03) | - | 18.64% | 37.28% | 76 |
| 8 | 23, 10, 12, 11 | P4 | P4: 1.92e-02 (9.5e-04) | 2.13e-02 (2.3e-03) | - | 9.23% | 18.46% | 94 |
| 9 | 10, 10, 13, 10 | P4 | P4: 6.56e-03 (1.2e-03) | 6.05e-03 (1.9e-03) | - | 4.71% | 9.42% | 77 |
| 10 | 11, 19, 14, 10 | P4 | P4: 4.22e-03 (1.2e-03) | 2.51e-03 (2.6e-03) | - | 2.58% | 5.16% | 108 |
| 11 | 12, 10, 13, 12 | none | P4: 1.12e-03 (8.8e-04) | 1.09e-03 (1.8e-03) | - | 1.35% | 2.69% | 84 |
| 12 | 19, 15, 12, 10 | none | P4: 1.07e-03 (1.7e-04) | -4.40e-04 (1.2e-03) | - | 1.84% | 3.68% | 115 |
| 13 | 11, 12, 10, 10 | none | P2: 6.42e-04 (9.4e-04) | -7.09e-04 (1.4e-03) | - | 0.80% | 1.60% | 84 |
| 14 | 18, 10, 14, 10 | none | P1: 7.71e-04 (5.3e-04) | 4.61e-04 (1.0e-03) | - | 1.32% | 2.54% | 104 |
| 15 | 13, 17, 13, 10 | none | P1: 2.86e-04 (4.1e-04) | 2.79e-04 (1.3e-03) | - | 1.08% | 2.14% | 114 |
| 16 | 10, 12, 13, 12 | none | P2: 7.46e-04 (9.8e-04) | 1.34e-03 (1.4e-03) | - | 1.46% | 2.95% | 93 |
| 17 | 10, 10, 10, 10 | none | P1: 1.93e-04 (5.4e-04) | -1.90e-03 (1.7e-03) | - | 1.66% | 3.32% | 77 |
| 18 | 15, 12, 13, 12 | none | P2: 1.34e-04 (6.2e-04) | -4.34e-03 (2.8e-03) | - | 4.33% | 8.69% | 105 |
| 19 | 10, 10, 15, 11 | none | P4: 7.39e-06 (1.3e-05) | -5.27e-03 (2.7e-03) | - | 2.15% | 4.28% | 104 |
| 20 | 23, 10, 12, 13 | none | P3: 1.33e-03 (1.3e-03) | -7.91e-04 (1.5e-03) | - | 1.34% | 2.69% | 115 |
| 21 | 10, 11, 11, 10 | none | P2: 2.12e-03 (9.6e-04) | 9.46e-04 (1.7e-03) | - | 3.33% | 6.89% | 79 |
| 22 | 10, 10, 15, 10 | none | P1: 8.45e-04 (5.0e-04) | 1.07e-03 (1.4e-03) | - | 1.31% | 2.63% | 100 |
| 23 | 15, 12, 17, 10 | none | P2: 2.79e-04 (9.9e-04) | -5.96e-04 (1.4e-03) | - | 1.11% | 2.22% | 122 |
| 24 | 10, 11, 10, 10 | none | P3: 5.99e-04 (8.8e-04) | 1.44e-04 (1.0e-03) | - | 1.44% | 2.89% | 82 |
| 25 | 20, 10, 13, 10 | none | P2: 1.25e-03 (8.4e-04) | 1.67e-03 (1.3e-03) | - | 3.53% | 7.06% | 106 |
| 26 | 14, 10, 11, 10 | none | P2: 9.35e-04 (1.1e-03) | 5.77e-04 (1.5e-03) | - | 1.70% | 3.41% | 101 |
| 27 | 10, 12, 10, 10 | none | P1: 2.15e-04 (2.9e-04) | -9.53e-04 (9.2e-04) | - | 2.00% | 4.00% | 85 |
| 28 | 13, 13, 15, 10 | none | P1: 3.12e-04 (3.5e-04) | -1.05e-04 (1.1e-03) | - | 1.86% | 3.66% | 110 |
| 29 | 14, 16, 13, 10 | none | P2: 4.59e-04 (5.0e-04) | 7.92e-04 (1.1e-03) | - | 1.54% | 3.09% | 104 |
| 30 | 12, 10, 15, 11 | none | P2: 7.41e-04 (6.5e-04) | 1.18e-03 (1.0e-03) | - | 0.65% | 1.29% | 114 |
| 31 | 12, 10, 16, 17 | none | P3: 1.05e-03 (1.0e-03) | 1.21e-03 (1.2e-03) | - | 1.96% | 3.91% | 110 |
| 32 | 12, 10, 11, 10 | none | P2: 5.38e-04 (5.8e-04) | 2.00e-04 (1.1e-03) | - | 0.80% | 1.59% | 103 |
| 33 | 13, 10, 10, 12 | none | P1: 8.75e-04 (4.9e-04) | -4.19e-05 (1.5e-03) | - | 2.73% | 5.47% | 91 |
| 34 | 10, 10, 10, 11 | none | P2: 5.14e-04 (4.4e-04) | -4.71e-04 (9.0e-04) | - | 2.07% | 4.15% | 78 |
| 35 | 12, 16, 11, 10 | none | P1: 4.50e-04 (5.7e-04) | -8.02e-05 (1.2e-03) | - | 1.21% | 2.41% | 124 |
| 36 | 11, 10, 10, 12 | none | P1: 4.38e-04 (5.2e-04) | -1.79e-03 (1.8e-03) | - | 2.78% | 5.71% | 87 |
| 37 | 11, 10, 14, 10 | none | P2: 1.97e-04 (1.1e-03) | -1.65e-03 (1.6e-03) | - | 2.00% | 4.08% | 97 |
| 38 | 11, 10, 14, 13 | none | P3: 1.19e-03 (1.3e-03) | -1.72e-03 (1.6e-03) | - | 1.68% | 3.30% | 113 |
| 39 | 12, 14, 10, 10 | none | P1: 8.10e-04 (6.3e-04) | -1.91e-03 (1.4e-03) | - | 2.09% | 4.10% | 94 |
| 40 | 12, 12, 10, 10 | none | P2: 2.01e-03 (9.0e-04) | 2.39e-03 (1.8e-03) | - | 1.51% | 3.02% | 88 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 1 | 0 | 1 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 0 | 0 | 0 | 0 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 6 | 1 | worse than the start | 1.740e-03 | 1.7e-03 | 0 | 4.74e-01 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 19 | 64 | 9.44e-05 [-6.7e-04, 8.6e-04] |
| 1 | 19 | 128 | 1.75e-04 [-6.0e-04, 9.5e-04] |
| 2 | 11 | 64 | -2.33e-04 [-7.6e-04, 3.0e-04] |
| 2 | 11 | 128 | -1.70e-04 [-6.5e-04, 3.1e-04] |
| 3 | 10 | 64 | -6.35e-04 [-1.3e-03, -1.7e-05] |
| 3 | 10 | 128 | -6.85e-04 [-1.3e-03, -7.7e-05] |
| 4 | 10 | 64 | -1.73e-05 [-5.0e-05, 1.6e-05] |
| 4 | 10 | 128 | -1.72e-05 [-5.0e-05, 1.6e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


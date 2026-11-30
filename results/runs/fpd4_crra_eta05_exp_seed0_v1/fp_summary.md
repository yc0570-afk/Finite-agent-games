# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, exp actors)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; exponential output q = exp(min(f, log 50)) > 0 (never exactly zero), labels log(clip(q*, 0.0001, 50)), inactive at effort <= 0.001, start at initial action 0.8 (as the latent actors). Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use fresh value-only critics.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 48, 41, 64, 33 | P1, P2, P3, P4 | P4: 3.89e+00 (7.2e-02) | 4.39e+00 (7.4e-02) | - | 99.97% | 2119.34% | 359 |
| 2 | 42, 55, 29, 43 | P1, P2, P3, P4 | P4: 1.33e+00 (3.0e-02) | 1.47e+00 (3.2e-02) | - | 96.92% | 1045.99% | 250 |
| 3 | 24, 28, 34, 12 | P4 | P4: 5.38e-01 (1.6e-02) | 5.69e-01 (1.8e-02) | - | 93.67% | 523.36% | 169 |
| 4 | 22, 49, 31, 10 | P4 | P4: 2.47e-01 (9.8e-03) | 2.64e-01 (1.2e-02) | - | 96.93% | 275.14% | 248 |
| 5 | 18, 13, 13, 11 | P4 | P4: 1.18e-01 (6.2e-03) | 1.24e-01 (7.9e-03) | - | 69.69% | 139.38% | 108 |
| 6 | 10, 23, 22, 13 | P4 | P4: 6.08e-02 (3.7e-03) | 6.52e-02 (6.0e-03) | - | 35.76% | 71.52% | 140 |
| 7 | 14, 11, 11, 14 | P4 | P4: 2.81e-02 (2.7e-03) | 2.89e-02 (4.1e-03) | - | 17.98% | 35.96% | 98 |
| 8 | 17, 10, 10, 10 | P4 | P4: 1.91e-02 (9.6e-04) | 2.26e-02 (3.3e-03) | - | 9.00% | 18.01% | 118 |
| 9 | 10, 13, 28, 10 | P4 | P4: 6.47e-03 (1.2e-03) | 7.01e-03 (3.1e-03) | - | 5.02% | 10.35% | 188 |
| 10 | 10, 10, 13, 10 | P4 | P4: 4.25e-03 (1.2e-03) | -2.79e-04 (2.9e-03) | - | 3.54% | 7.15% | 106 |
| 11 | 19, 12, 14, 10 | none | P4: 1.37e-03 (8.3e-04) | 4.09e-03 (3.0e-03) | - | 8.04% | 15.98% | 147 |
| 12 | 10, 18, 18, 13 | none | P3: 1.97e-03 (1.8e-03) | 2.17e-03 (2.5e-03) | - | 4.04% | 8.10% | 151 |
| 13 | 16, 34, 10, 11 | none | P4: 6.49e-04 (2.3e-05) | -1.94e-03 (2.3e-03) | - | 3.16% | 6.25% | 262 |
| 14 | 10, 14, 10, 10 | none | P4: 3.37e-04 (4.5e-06) | -1.51e-03 (2.0e-03) | - | 2.22% | 4.41% | 144 |
| 15 | 16, 10, 10, 10 | none | P2: 1.08e-03 (1.1e-03) | 7.31e-04 (2.3e-03) | - | 3.17% | 6.25% | 148 |
| 16 | 10, 17, 12, 15 | none | P2: 1.32e-03 (1.5e-03) | 2.17e-03 (2.3e-03) | - | 1.83% | 3.61% | 158 |
| 17 | 10, 10, 16, 10 | none | P1: 2.95e-04 (8.6e-04) | -1.80e-03 (1.9e-03) | - | 1.43% | 2.83% | 149 |
| 18 | 14, 10, 11, 10 | none | P1: 4.70e-04 (1.0e-03) | -1.17e-03 (2.2e-03) | - | 2.44% | 4.98% | 133 |
| 19 | 10, 17, 21, 12 | none | P3: 2.12e-04 (2.1e-03) | -1.55e-03 (2.4e-03) | - | 2.88% | 5.79% | 178 |
| 20 | 12, 13, 10, 13 | none | P3: 1.50e-03 (1.5e-03) | 1.17e-03 (2.2e-03) | - | 2.20% | 4.48% | 124 |
| 21 | 12, 10, 10, 18 | none | P3: 1.58e-03 (1.9e-03) | 1.65e-03 (2.3e-03) | - | 3.54% | 7.31% | 158 |
| 22 | 12, 10, 10, 10 | none | P3: 3.49e-03 (2.0e-03) | 3.00e-04 (2.5e-03) | - | 3.71% | 7.19% | 115 |
| 23 | 10, 16, 12, 10 | none | P1: 7.62e-04 (9.7e-04) | 2.25e-04 (1.8e-03) | - | 1.78% | 3.52% | 145 |
| 24 | 12, 18, 12, 10 | none | P3: 2.26e-03 (1.9e-03) | 2.15e-03 (2.3e-03) | - | 2.37% | 4.67% | 160 |
| 25 | 10, 10, 11, 10 | none | P1: 5.25e-04 (4.6e-04) | 2.27e-04 (2.3e-03) | - | 2.12% | 4.28% | 111 |
| 26 | 10, 11, 10, 10 | none | P3: 9.91e-04 (1.8e-03) | 2.87e-04 (2.3e-03) | - | 2.15% | 4.24% | 110 |
| 27 | 12, 11, 12, 10 | none | P3: 1.98e-03 (1.3e-03) | 5.14e-04 (1.9e-03) | - | 2.82% | 5.79% | 119 |
| 28 | 15, 13, 23, 13 | none | P1: 1.01e-03 (1.1e-03) | -2.58e-03 (2.6e-03) | - | 1.60% | 3.22% | 198 |
| 29 | 12, 13, 10, 10 | none | P4: 3.17e-06 (1.7e-06) | -1.79e-03 (2.3e-03) | - | 3.15% | 6.46% | 130 |
| 30 | 10, 10, 10, 10 | none | P2: 2.22e-04 (1.2e-03) | -2.94e-03 (1.9e-03) | - | 1.96% | 3.86% | 108 |
| 31 | 10, 12, 16, 12 | none | P4: -1.06e-05 (3.0e-06) | -3.34e-03 (2.5e-03) | - | 2.14% | 4.29% | 150 |
| 32 | 11, 15, 10, 10 | none | P3: 1.14e-03 (1.6e-03) | 1.02e-03 (2.0e-03) | - | 1.89% | 3.82% | 141 |
| 33 | 10, 11, 10, 10 | none | P2: 1.94e-03 (1.2e-03) | 1.17e-03 (2.1e-03) | - | 2.12% | 4.30% | 116 |
| 34 | 14, 10, 10, 14 | none | P4: 5.35e-06 (3.7e-07) | -1.75e-03 (1.9e-03) | - | 1.57% | 3.11% | 136 |
| 35 | 14, 12, 12, 10 | none | P3: 1.11e-04 (9.5e-04) | -9.99e-04 (1.6e-03) | - | 1.50% | 3.02% | 134 |
| 36 | 10, 13, 24, 11 | none | P1: 6.07e-04 (5.6e-04) | 9.58e-04 (1.7e-03) | - | 1.63% | 3.23% | 206 |
| 37 | 10, 10, 11, 10 | none | P3: 1.16e-03 (1.4e-03) | -3.24e-04 (1.8e-03) | - | 1.34% | 2.68% | 114 |
| 38 | 10, 15, 10, 10 | none | P3: 4.30e-04 (1.4e-03) | -8.83e-04 (2.1e-03) | - | 2.01% | 4.03% | 143 |
| 39 | 13, 10, 14, 13 | none | P2: 4.01e-04 (1.6e-03) | 6.80e-05 (2.3e-03) | - | 2.23% | 4.42% | 138 |
| 40 | 10, 13, 17, 10 | none | P1: 3.15e-04 (9.3e-04) | -1.57e-03 (2.8e-03) | - | 3.37% | 6.95% | 158 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 0 | 0 | 0 | 0 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 11 | 64 | 2.94e-04 [-6.7e-04, 1.3e-03] |
| 1 | 11 | 128 | 4.07e-04 [-5.4e-04, 1.4e-03] |
| 2 | 15 | 64 | -5.36e-04 [-1.9e-03, 7.9e-04] |
| 2 | 15 | 128 | -6.29e-04 [-2.0e-03, 7.0e-04] |
| 3 | 17 | 64 | -1.27e-04 [-1.4e-03, 1.1e-03] |
| 3 | 17 | 128 | -9.40e-05 [-1.4e-03, 1.2e-03] |
| 4 | 10 | 64 | -6.51e-06 [-3.7e-05, 2.4e-05] |
| 4 | 10 | 128 | -6.33e-06 [-3.7e-05, 2.4e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


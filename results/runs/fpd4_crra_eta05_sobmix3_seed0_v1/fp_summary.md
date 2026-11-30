# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, coordinates P1-P3 physical, P4 log, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in per-player coordinates (P1-P3 physical, P4 log: player i's critic in player i's coordinates; log = derivatives in z = log x with the log-coordinate score, physical = derivatives in x with the physical score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 30, 37, 48, 21 | P1, P2, P3, P4 | P4: 3.89e+00 (7.3e-02) | 4.39e+00 (7.4e-02) | - | 93.82% | 1652.34% | 926 |
| 2 | 23, 24, 25, 49 | P1, P2, P3, P4 | P4: 1.34e+00 (3.0e-02) | 1.48e+00 (3.2e-02) | - | 99.56% | 1092.54% | 383 |
| 3 | 23, 40, 12, 10 | P4 | P4: 5.40e-01 (1.6e-02) | 5.62e-01 (1.8e-02) | - | 96.15% | 538.16% | 324 |
| 4 | 20, 25, 14, 16 | P1, P4 | P4: 2.46e-01 (9.9e-03) | 2.68e-01 (1.2e-02) | - | 97.25% | 276.47% | 223 |
| 5 | 16, 13, 27, 10 | P4 | P4: 1.18e-01 (6.0e-03) | 1.28e-01 (7.7e-03) | - | 68.79% | 137.58% | 253 |
| 6 | 10, 11, 13, 10 | P4 | P4: 6.04e-02 (3.7e-03) | 6.70e-02 (6.0e-03) | - | 36.20% | 72.40% | 155 |
| 7 | 11, 10, 10, 12 | P4 | P4: 2.79e-02 (2.7e-03) | 2.76e-02 (3.9e-03) | - | 17.65% | 35.31% | 152 |
| 8 | 19, 15, 11, 13 | P4 | P4: 1.90e-02 (9.6e-04) | 1.97e-02 (2.6e-03) | - | 8.81% | 17.62% | 216 |
| 9 | 12, 12, 10, 10 | P4 | P4: 6.58e-03 (1.2e-03) | 6.72e-03 (2.3e-03) | - | 4.69% | 9.38% | 168 |
| 10 | 13, 13, 19, 10 | P4 | P4: 4.16e-03 (1.2e-03) | 3.71e-03 (2.4e-03) | - | 3.48% | 6.96% | 235 |
| 11 | 10, 15, 12, 13 | none | P2: 1.41e-03 (6.0e-04) | 2.15e-03 (1.8e-03) | - | 3.92% | 7.84% | 203 |
| 12 | 10, 18, 10, 13 | none | P4: 1.05e-03 (1.7e-04) | 8.18e-04 (1.7e-03) | - | 3.11% | 6.04% | 249 |
| 13 | 10, 11, 10, 12 | none | P1: 1.19e-03 (6.8e-04) | 9.39e-04 (1.3e-03) | - | 1.53% | 3.07% | 191 |
| 14 | 10, 19, 22, 10 | none | P4: 4.23e-04 (6.8e-05) | -9.97e-04 (2.0e-03) | - | 1.79% | 3.60% | 284 |
| 15 | 12, 10, 18, 12 | none | P1: 6.75e-04 (6.5e-04) | 6.27e-05 (1.5e-03) | - | 2.36% | 4.77% | 252 |
| 16 | 12, 17, 13, 10 | none | P1: 1.72e-03 (6.7e-04) | -6.45e-04 (1.8e-03) | - | 4.74% | 9.47% | 231 |
| 17 | 12, 14, 14, 12 | none | P4: 3.24e-05 (1.3e-05) | -3.94e-03 (1.9e-03) | - | 2.78% | 5.55% | 216 |
| 18 | 14, 15, 10, 10 | none | P3: 1.37e-03 (1.3e-03) | -1.73e-03 (1.8e-03) | - | 2.80% | 5.59% | 222 |
| 19 | 13, 10, 11, 10 | none | P1: 4.33e-04 (9.1e-04) | -2.50e-03 (1.8e-03) | - | 1.99% | 3.99% | 193 |
| 20 | 20, 12, 17, 10 | none | P2: 6.47e-04 (8.6e-04) | 4.43e-05 (1.4e-03) | - | 1.65% | 3.30% | 270 |
| 21 | 11, 14, 30, 10 | none | P3: 1.30e-03 (1.2e-03) | 2.80e-03 (1.7e-03) | - | 1.89% | 3.83% | 367 |
| 22 | 13, 10, 13, 10 | none | P1: 5.03e-04 (7.7e-04) | 1.01e-03 (1.5e-03) | - | 2.65% | 5.29% | 191 |
| 23 | 10, 10, 13, 13 | none | P2: 1.26e-03 (1.2e-03) | 2.80e-04 (1.7e-03) | - | 2.94% | 5.87% | 201 |
| 24 | 12, 12, 15, 12 | none | P3: 9.02e-04 (9.8e-04) | 1.13e-03 (1.5e-03) | - | 2.85% | 5.70% | 220 |
| 25 | 11, 22, 10, 10 | none | P1: 8.62e-04 (1.1e-03) | -5.40e-04 (1.9e-03) | - | 1.34% | 2.71% | 274 |
| 26 | 10, 13, 15, 10 | none | P1: 5.38e-04 (6.9e-04) | -2.42e-03 (1.7e-03) | - | 2.03% | 4.06% | 208 |
| 27 | 13, 10, 24, 13 | none | P1: 1.09e-03 (5.0e-04) | 1.29e-03 (1.3e-03) | - | 1.75% | 3.50% | 318 |
| 28 | 16, 11, 10, 10 | none | P4: -1.00e-05 (4.9e-06) | -2.60e-03 (1.3e-03) | - | 1.18% | 2.33% | 228 |
| 29 | 10, 10, 10, 11 | none | P2: 7.55e-04 (5.2e-04) | 1.52e-03 (1.1e-03) | - | 1.20% | 2.42% | 178 |
| 30 | 16, 11, 10, 13 | none | P3: 9.96e-04 (1.1e-03) | 1.35e-03 (1.4e-03) | - | 1.06% | 2.14% | 225 |
| 31 | 14, 10, 10, 11 | none | P1: 1.21e-03 (8.0e-04) | 9.55e-04 (1.3e-03) | - | 2.29% | 4.51% | 222 |
| 32 | 12, 12, 15, 10 | none | P2: 1.07e-03 (7.7e-04) | -1.41e-03 (1.7e-03) | - | 1.13% | 2.27% | 225 |
| 33 | 10, 10, 24, 10 | none | P3: 1.84e-03 (1.3e-03) | 2.61e-03 (1.6e-03) | - | 1.80% | 3.60% | 316 |
| 34 | 14, 11, 11, 10 | none | P2: 6.09e-04 (8.6e-04) | -7.52e-04 (1.4e-03) | - | 1.38% | 2.76% | 218 |
| 35 | 11, 15, 10, 10 | none | P3: 1.56e-03 (1.7e-03) | 1.17e-03 (2.0e-03) | - | 1.83% | 3.66% | 224 |
| 36 | 15, 13, 20, 12 | none | P3: 1.48e-03 (8.5e-04) | -2.87e-04 (1.3e-03) | - | 1.02% | 2.05% | 265 |
| 37 | 15, 10, 11, 12 | none | P3: 1.04e-03 (1.2e-03) | -4.05e-04 (1.6e-03) | - | 1.30% | 2.63% | 218 |
| 38 | 13, 11, 10, 10 | none | P2: 8.41e-04 (8.0e-04) | 2.06e-04 (1.4e-03) | - | 1.45% | 2.89% | 197 |
| 39 | 10, 12, 20, 14 | none | P1: 9.28e-04 (8.3e-04) | 9.98e-04 (1.8e-03) | - | 1.64% | 3.25% | 273 |
| 40 | 11, 10, 14, 10 | none | P3: 2.62e-04 (4.9e-04) | 6.50e-04 (7.9e-04) | - | 0.84% | 1.68% | 210 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1766 -> -3.592; validation 0.1754 -> best -3.107 (kept step 1450), 68 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.04817 | 0.109 |
| 2 | -2.763 -> -3.297 | -2.887 -> -3.217 | 200-400 | 9 | 0.05128 | 0.03045 |
| 3 | -3.113 -> -3.376 | -3.131 -> -3.222 | 150-450 | 10 | 0.07946 | -0.02568 |
| 4 | -3.196 -> -3.35 | -3.244 -> -3.316 | 300-500 | 12 | 0.09418 | -0.08088 |
| 5 | -3.282 -> -3.439 | -3.338 -> -3.41 | 450-500 | 12 | 0.08293 | -0.05814 |
| 6 | -3.549 -> -3.675 | -3.406 -> -3.474 | 250-500 | 14 | 0.09272 | -0.09219 |
| 7 | -3.45 -> -3.827 | -3.516 -> -3.571 | 50-500 | 14 | 0.08945 | 0.04867 |
| 8 | -3.41 -> -3.851 | -3.479 -> -3.526 | 0-400 | 16 | 0.1022 | -0.06858 |
| 9 | -3.575 -> -3.996 | -3.531 -> -3.585 | 0-350 | 17 | 0.08841 | -0.09842 |
| 10 | -3.62 -> -3.869 | -3.533 -> -3.6 | 50-400 | 17 | 0.08317 | -0.0513 |
| 11 | -3.502 -> -4.004 | -3.621 -> -3.696 | 0-350 | 17 | 0.1095 | -0.03022 |
| 12 | -3.587 -> -3.879 | -3.58 -> -3.616 | 0-400 | 18 | 0.1005 | -0.4013 |
| 13 | -3.636 -> -3.931 | -3.691 -> -3.739 | 0-450 | 18 | 0.09871 | -0.196 |
| 14 | -3.455 -> -4 | -3.76 -> -3.809 | 0-150 | 20 | 0.09388 | 0.05293 |
| 15 | -3.531 -> -4.03 | -3.67 -> -3.695 | 0-250 | 17 | 0.09141 | 0.02738 |
| 16 | -3.772 -> -4.074 | -3.728 -> -3.756 | 0-400 | 18 | 0.09716 | 0.03278 |
| 17 | -3.698 -> -4.114 | -3.819 -> -3.862 | 0-500 | 17 | 0.09961 | 0.2879 |
| 18 | -3.847 -> -4.046 | -3.751 -> -3.785 | 0-200 | 17 | 0.09621 | -0.312 |
| 19 | -3.728 -> -3.969 | -3.686 -> -3.747 | 0-200 | 17 | 0.09779 | -0.189 |
| 20 | -3.563 -> -4.254 | -3.597 -> -3.674 | 150-400 | 18 | 0.1007 | -0.0282 |
| 21 | -3.705 -> -4.126 | -3.737 -> -3.766 | 0-500 | 18 | 0.09955 | -0.4657 |
| 22 | -3.769 -> -4 | -3.774 -> -3.836 | 0-100 | 18 | 0.09771 | -0.03707 |
| 23 | -3.678 -> -4.112 | -3.637 -> -3.687 | 0-150 | 19 | 0.1001 | -0.02146 |
| 24 | -3.846 -> -4.107 | -3.626 -> -3.679 | 0-300 | 21 | 0.1065 | 0.05078 |
| 25 | -3.743 -> -4.321 | -3.669 -> -3.787 | 50-250 | 18 | 0.08664 | -0.1199 |
| 26 | -3.745 -> -4.093 | -3.644 -> -3.705 | 50-250 | 19 | 0.09763 | -0.04745 |
| 27 | -3.765 -> -4.141 | -3.703 -> -3.751 | 0-350 | 20 | 0.09613 | -0.1077 |
| 28 | -3.539 -> -4.31 | -3.645 -> -3.816 | 50-200 | 19 | 0.1004 | -0.09071 |
| 29 | -3.499 -> -4.093 | -3.618 -> -3.699 | 50-100 | 18 | 0.09858 | -0.1083 |
| 30 | -3.733 -> -4.235 | -3.745 -> -3.792 | 50-400 | 18 | 0.1042 | -0.1532 |
| 31 | -3.788 -> -4.249 | -3.515 -> -3.626 | 0-250 | 20 | 0.07904 | -0.07548 |
| 32 | -3.548 -> -4.123 | -3.593 -> -3.76 | 50-450 | 20 | 0.09259 | 0.1878 |
| 33 | -3.515 -> -4.23 | -3.717 -> -3.84 | 50-400 | 19 | 0.09453 | 0.04087 |
| 34 | -3.832 -> -4.436 | -3.632 -> -3.752 | 50-250 | 18 | 0.1025 | 0.03882 |
| 35 | -3.75 -> -4.073 | -3.804 -> -3.866 | 0-400 | 20 | 0.1089 | -0.1462 |
| 36 | -3.555 -> -4.348 | -3.595 -> -3.735 | 50-500 | 18 | 0.09365 | -0.02167 |
| 37 | -3.69 -> -3.951 | -3.864 -> -3.97 | 0-450 | 18 | 0.08797 | -0.1471 |
| 38 | -3.982 -> -4.5 | -3.789 -> -3.817 | 0-50 | 18 | 0.1089 | -0.06148 |
| 39 | -3.439 -> -4.077 | -3.544 -> -3.577 | 0-250 | 20 | 0.08715 | -0.02642 |
| 40 | -3.484 -> -4.209 | -3.672 -> -3.862 | 0-500 | 18 | 0.09502 | -0.1146 |

Score-matching loss: mean of |s|^2 / 2 + div s (lower is better; it has no fixed zero). S is the unweighted Sobolev term; the critic loss is MSE + beta S.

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
| 1 | 15 | 64 | 6.20e-04 [-6.7e-04, 1.9e-03] |
| 1 | 15 | 128 | 6.27e-04 [-6.6e-04, 1.9e-03] |
| 2 | 15 | 64 | 3.85e-04 [-3.8e-04, 1.1e-03] |
| 2 | 15 | 128 | 3.44e-04 [-4.4e-04, 1.1e-03] |
| 3 | 10 | 64 | 4.26e-04 [-5.3e-04, 1.4e-03] |
| 3 | 10 | 128 | 4.05e-04 [-5.6e-04, 1.4e-03] |
| 4 | 10 | 64 | 3.39e-07 [-2.2e-05, 2.2e-05] |
| 4 | 10 | 128 | 4.52e-07 [-2.1e-05, 2.2e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


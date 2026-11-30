# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, coordinates P1-P2 physical, P3-P4 log, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in per-player coordinates (P1-P2 physical, P3-P4 log: player i's critic in player i's coordinates; log = derivatives in z = log x with the log-coordinate score, physical = derivatives in x with the physical score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 30, 37, 28, 21 | P1, P2, P3, P4 | P4: 3.89e+00 (7.3e-02) | 4.39e+00 (7.4e-02) | - | 93.82% | 1652.34% | 843 |
| 2 | 24, 24, 23, 33 | P1, P2, P3 | P4: 1.34e+00 (3.0e-02) | 1.48e+00 (3.2e-02) | P4 | 87.66% | 826.17% | 270 |
| 3 | 20, 26, 22, 44 | P4 | P4: 5.41e-01 (1.6e-02) | 5.66e-01 (1.8e-02) | - | 97.91% | 580.18% | 362 |
| 4 | 14, 24, 21, 16 | P1, P4 | P4: 2.47e-01 (9.8e-03) | 2.70e-01 (1.2e-02) | - | 99.66% | 295.77% | 224 |
| 5 | 15, 12, 13, 10 | P4 | P4: 1.19e-01 (5.9e-03) | 1.29e-01 (7.7e-03) | - | 74.14% | 148.27% | 166 |
| 6 | 10, 16, 10, 14 | P4 | P4: 6.04e-02 (3.7e-03) | 7.02e-02 (5.9e-03) | - | 37.13% | 74.25% | 175 |
| 7 | 12, 14, 11, 10 | P4 | P4: 2.81e-02 (2.7e-03) | 2.51e-02 (4.3e-03) | - | 18.57% | 37.14% | 179 |
| 8 | 10, 13, 10, 10 | P4 | P4: 1.91e-02 (9.5e-04) | 2.31e-02 (2.4e-03) | - | 9.28% | 18.57% | 163 |
| 9 | 10, 15, 10, 10 | P4 | P4: 6.44e-03 (1.2e-03) | 6.59e-03 (2.1e-03) | - | 4.64% | 9.28% | 198 |
| 10 | 10, 14, 10, 10 | P4 | P4: 4.24e-03 (1.2e-03) | 5.18e-03 (2.5e-03) | - | 2.27% | 4.53% | 200 |
| 11 | 10, 10, 13, 11 | none | P4: 9.53e-04 (8.8e-04) | -5.63e-04 (3.1e-03) | - | 6.67% | 14.22% | 201 |
| 12 | 16, 10, 12, 11 | none | P3: 2.25e-03 (1.6e-03) | 3.40e-03 (2.2e-03) | - | 1.91% | 3.80% | 220 |
| 13 | 26, 14, 16, 10 | none | P4: 6.75e-04 (4.1e-05) | -1.51e-03 (1.5e-03) | - | 2.29% | 4.50% | 321 |
| 14 | 16, 17, 11, 10 | none | P4: 4.06e-04 (6.9e-05) | -1.12e-03 (1.2e-03) | - | 2.28% | 4.60% | 247 |
| 15 | 18, 14, 11, 10 | none | P2: 9.44e-04 (7.5e-04) | -3.59e-05 (1.5e-03) | - | 1.29% | 2.60% | 213 |
| 16 | 15, 20, 13, 10 | none | P2: 5.78e-04 (4.9e-04) | -3.78e-04 (1.2e-03) | - | 1.27% | 2.54% | 276 |
| 17 | 12, 14, 11, 10 | none | P1: 6.54e-04 (6.7e-04) | -9.53e-04 (1.5e-03) | - | 1.34% | 2.70% | 208 |
| 18 | 14, 10, 10, 13 | none | P2: 4.57e-04 (8.8e-04) | -3.07e-04 (1.4e-03) | - | 1.61% | 3.22% | 194 |
| 19 | 11, 11, 10, 10 | none | P3: 1.73e-03 (1.5e-03) | 1.81e-03 (2.0e-03) | - | 2.39% | 4.71% | 185 |
| 20 | 15, 10, 10, 10 | none | P1: 3.27e-04 (7.8e-04) | -3.27e-04 (1.4e-03) | - | 1.34% | 2.68% | 193 |
| 21 | 10, 13, 10, 12 | none | P2: 4.37e-04 (3.7e-04) | 8.38e-04 (1.2e-03) | - | 2.83% | 5.66% | 192 |
| 22 | 10, 15, 14, 10 | none | P1: 1.78e-03 (1.0e-03) | 2.36e-03 (1.9e-03) | - | 3.49% | 6.76% | 201 |
| 23 | 10, 12, 13, 13 | none | P3: 1.97e-03 (9.5e-04) | 2.48e-03 (1.4e-03) | - | 2.12% | 4.24% | 200 |
| 24 | 13, 13, 11, 10 | none | P2: 6.70e-04 (6.7e-04) | 1.30e-04 (1.5e-03) | - | 1.26% | 2.55% | 196 |
| 25 | 22, 14, 11, 10 | none | P2: 5.88e-04 (6.2e-04) | -6.46e-04 (1.3e-03) | - | 1.36% | 2.69% | 290 |
| 26 | 10, 27, 10, 15 | none | P3: 9.26e-04 (7.5e-04) | 2.01e-03 (1.3e-03) | - | 1.83% | 3.69% | 320 |
| 27 | 26, 11, 10, 14 | none | P2: 1.47e-03 (6.3e-04) | 1.54e-03 (1.3e-03) | - | 1.93% | 3.91% | 289 |
| 28 | 10, 12, 14, 10 | none | P2: 4.76e-04 (8.3e-04) | 1.12e-04 (1.2e-03) | - | 2.15% | 4.38% | 214 |
| 29 | 22, 10, 13, 10 | none | P2: 2.41e-04 (7.9e-04) | -5.85e-04 (1.2e-03) | - | 1.04% | 2.07% | 292 |
| 30 | 10, 12, 14, 10 | none | P1: 6.19e-04 (5.2e-04) | 1.15e-03 (9.4e-04) | - | 1.14% | 2.28% | 216 |
| 31 | 10, 11, 18, 10 | none | P3: 1.43e-04 (9.8e-04) | 1.67e-04 (1.2e-03) | - | 1.67% | 3.35% | 268 |
| 32 | 16, 12, 13, 10 | none | P1: 1.76e-04 (4.9e-04) | -1.19e-03 (1.6e-03) | - | 1.07% | 2.15% | 215 |
| 33 | 10, 14, 19, 12 | none | P4: -3.01e-05 (7.6e-06) | -2.28e-03 (1.5e-03) | - | 1.63% | 3.21% | 269 |
| 34 | 14, 15, 12, 10 | none | P1: 1.01e-03 (6.9e-04) | 1.51e-03 (9.6e-04) | - | 0.84% | 1.67% | 213 |
| 35 | 12, 10, 10, 10 | none | P3: 3.57e-04 (1.6e-03) | -7.51e-04 (2.0e-03) | - | 2.52% | 5.03% | 194 |
| 36 | 20, 11, 10, 10 | none | P3: 2.46e-03 (2.1e-03) | 3.83e-03 (2.4e-03) | - | 2.87% | 5.72% | 259 |
| 37 | 10, 12, 12, 12 | none | P1: 2.10e-04 (8.5e-04) | -2.99e-04 (1.6e-03) | - | 1.51% | 3.02% | 191 |
| 38 | 10, 10, 14, 12 | none | P1: 2.19e-04 (4.8e-04) | -1.86e-03 (1.4e-03) | - | 2.41% | 4.72% | 209 |
| 39 | 10, 10, 12, 10 | none | P1: 4.64e-04 (6.6e-04) | -4.48e-03 (2.2e-03) | - | 1.84% | 3.73% | 192 |
| 40 | 10, 10, 13, 11 | none | P1: 8.25e-04 (3.4e-04) | 1.18e-03 (1.2e-03) | - | 1.76% | 3.46% | 194 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1766 -> -3.592; validation 0.1754 -> best -3.107 (kept step 1450), 59 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.045 | 0.07925 |
| 2 | -2.764 -> -3.297 | -2.887 -> -3.218 | 200-400 | 11 | 0.05122 | -0.01118 |
| 3 | -3.114 -> -3.387 | -3.137 -> -3.228 | 150-450 | 11 | 0.06756 | 0.03673 |
| 4 | -3.195 -> -3.361 | -3.24 -> -3.319 | 300-500 | 11 | 0.07876 | -0.01567 |
| 5 | -3.282 -> -3.437 | -3.341 -> -3.413 | 350-500 | 12 | 0.09976 | -0.06491 |
| 6 | -3.543 -> -3.665 | -3.399 -> -3.465 | 250-500 | 13 | 0.09316 | -0.06776 |
| 7 | -3.461 -> -3.805 | -3.525 -> -3.574 | 0-500 | 18 | 0.09374 | -0.0216 |
| 8 | -3.391 -> -3.83 | -3.451 -> -3.501 | 0-400 | 14 | 0.09589 | -0.1368 |
| 9 | -3.531 -> -3.997 | -3.528 -> -3.58 | 0-300 | 16 | 0.08978 | -0.09346 |
| 10 | -3.632 -> -3.831 | -3.519 -> -3.585 | 50-500 | 16 | 0.08893 | -0.1193 |
| 11 | -3.52 -> -3.99 | -3.631 -> -3.696 | 0-350 | 17 | 0.09547 | 0.1283 |
| 12 | -3.545 -> -3.898 | -3.546 -> -3.587 | 0-400 | 17 | 0.07787 | 0.04917 |
| 13 | -3.672 -> -3.9 | -3.667 -> -3.712 | 0-450 | 18 | 0.09109 | -0.1045 |
| 14 | -3.497 -> -3.989 | -3.762 -> -3.811 | 0-150 | 16 | 0.09277 | -0.03852 |
| 15 | -3.525 -> -3.994 | -3.654 -> -3.689 | 0-250 | 19 | 0.09995 | -0.1241 |
| 16 | -3.736 -> -4.026 | -3.708 -> -3.748 | 0-400 | 18 | 0.1024 | -0.08534 |
| 17 | -3.656 -> -4.131 | -3.806 -> -3.841 | 0-500 | 18 | 0.08766 | 0.0088 |
| 18 | -3.778 -> -3.908 | -3.76 -> -3.778 | 0-500 | 17 | 0.08907 | -0.1478 |
| 19 | -3.722 -> -3.94 | -3.733 -> -3.75 | 0-200 | 20 | 0.09429 | -0.003414 |
| 20 | -3.614 -> -4.153 | -3.605 -> -3.699 | 50-450 | 19 | 0.08387 | -0.06682 |
| 21 | -3.667 -> -4.186 | -3.701 -> -3.757 | 0-500 | 19 | 0.09484 | -0.1561 |
| 22 | -3.638 -> -4.015 | -3.796 -> -3.852 | 0-250 | 16 | 0.09621 | -0.06634 |
| 23 | -3.731 -> -4.094 | -3.615 -> -3.69 | 50-200 | 17 | 0.09673 | -0.06353 |
| 24 | -3.842 -> -4.105 | -3.697 -> -3.729 | 0-500 | 17 | 0.0937 | 0.05554 |
| 25 | -3.732 -> -4.31 | -3.726 -> -3.848 | 50-200 | 16 | 0.09849 | -0.01602 |
| 26 | -3.793 -> -4.109 | -3.629 -> -3.693 | 0-250 | 17 | 0.09314 | -0.0646 |
| 27 | -3.828 -> -4.127 | -3.747 -> -3.78 | 0-100 | 20 | 0.09019 | -0.07105 |
| 28 | -3.597 -> -4.36 | -3.607 -> -3.791 | 50-300 | 17 | 0.09516 | 0.3286 |
| 29 | -3.568 -> -4.175 | -3.659 -> -3.721 | 50-200 | 16 | 0.09695 | -0.01817 |
| 30 | -3.666 -> -4.316 | -3.773 -> -3.807 | 0-400 | 19 | 0.09068 | -0.09674 |
| 31 | -3.825 -> -4.108 | -3.468 -> -3.586 | 0-400 | 20 | 0.08478 | -0.08628 |
| 32 | -3.455 -> -4.132 | -3.655 -> -3.735 | 50-450 | 23 | 0.09807 | -0.04529 |
| 33 | -3.581 -> -4.194 | -3.748 -> -3.795 | 0-350 | 19 | 0.09487 | -0.3019 |
| 34 | -3.89 -> -4.372 | -3.674 -> -3.75 | 0-250 | 18 | 0.09171 | -0.1095 |
| 35 | -3.748 -> -4.149 | -3.749 -> -3.81 | 0-350 | 21 | 0.08776 | -0.07629 |
| 36 | -3.415 -> -4.303 | -3.58 -> -3.69 | 0-500 | 19 | 0.09348 | 0.01278 |
| 37 | -3.703 -> -4.145 | -3.824 -> -3.979 | 0-500 | 19 | 0.09973 | -0.2087 |
| 38 | -3.886 -> -4.475 | -3.842 -> -3.842 | 0-0 | 15 | 0.09597 | -0.02224 |
| 39 | -3.592 -> -4.1 | -3.527 -> -3.617 | 0-500 | 20 | 0.1142 | -0.06944 |
| 40 | -3.562 -> -4.139 | -3.743 -> -3.822 | 0-200 | 17 | 0.09896 | 0.01292 |

Score-matching loss: mean of |s|^2 / 2 + div s (lower is better; it has no fixed zero). S is the unweighted Sobolev term; the critic loss is MSE + beta S.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 1 | 0 | 1 | 0 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 2 | 4 | worse than the start | 1.747e-03 | 1.6e-03 | 0 | 8.29e-01 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 16 | 64 | 3.18e-04 [-8.9e-04, 1.5e-03] |
| 1 | 16 | 128 | 4.10e-04 [-8.0e-04, 1.6e-03] |
| 2 | 10 | 64 | 3.25e-04 [-2.6e-04, 9.1e-04] |
| 2 | 10 | 128 | 2.51e-04 [-3.3e-04, 8.4e-04] |
| 3 | 10 | 64 | 6.25e-04 [-1.5e-04, 1.4e-03] |
| 3 | 10 | 128 | 6.67e-04 [-1.1e-04, 1.4e-03] |
| 4 | 10 | 64 | -1.76e-05 [-5.5e-05, 1.9e-05] |
| 4 | 10 | 128 | -1.75e-05 [-5.4e-05, 2.0e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


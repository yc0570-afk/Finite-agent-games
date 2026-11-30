# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in physical coordinates in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 30, 37, 48, 21 | P1, P2, P3, P4 | P4: 3.89e+00 (7.3e-02) | 4.39e+00 (7.4e-02) | - | 100.00% | 2119.61% | 949 |
| 2 | 23, 27, 31, 10 | P1, P2, P3, P4 | P4: 1.34e+00 (3.0e-02) | 1.48e+00 (3.2e-02) | - | 100.00% | 1059.80% | 258 |
| 3 | 23, 26, 26, 10 | P4 | P4: 5.39e-01 (1.6e-02) | 5.64e-01 (1.8e-02) | - | 100.00% | 529.90% | 234 |
| 4 | 20, 19, 19, 10 | P1, P4 | P4: 2.45e-01 (9.9e-03) | 2.66e-01 (1.2e-02) | - | 100.00% | 264.95% | 193 |
| 5 | 15, 17, 14, 10 | P4 | P4: 1.18e-01 (6.0e-03) | 1.20e-01 (7.9e-03) | - | 66.24% | 132.48% | 173 |
| 6 | 12, 12, 23, 10 | P4 | P4: 6.02e-02 (3.7e-03) | 7.07e-02 (5.5e-03) | - | 33.12% | 66.24% | 233 |
| 7 | 14, 17, 15, 10 | P4 | P4: 2.80e-02 (2.7e-03) | 2.81e-02 (3.9e-03) | - | 16.56% | 33.12% | 192 |
| 8 | 15, 13, 11, 10 | P4 | P4: 1.91e-02 (9.5e-04) | 2.10e-02 (2.6e-03) | - | 8.28% | 16.56% | 180 |
| 9 | 10, 15, 10, 10 | P4 | P4: 6.42e-03 (1.2e-03) | 1.32e-02 (2.0e-03) | - | 4.14% | 8.28% | 185 |
| 10 | 10, 10, 10, 10 | P4 | P4: 4.25e-03 (1.2e-03) | 1.59e-03 (2.0e-03) | - | 2.07% | 4.14% | 151 |
| 11 | 10, 14, 24, 10 | none | P4: 1.10e-03 (8.8e-04) | 1.98e-03 (2.5e-03) | - | 2.47% | 4.88% | 289 |
| 12 | 24, 10, 16, 10 | none | P4: 1.00e-03 (1.7e-04) | 1.30e-03 (1.4e-03) | - | 2.13% | 4.20% | 292 |
| 13 | 14, 12, 16, 10 | none | P2: 1.21e-03 (7.9e-04) | 1.49e-03 (1.6e-03) | - | 3.17% | 6.45% | 225 |
| 14 | 11, 14, 11, 14 | none | P3: 4.25e-04 (1.0e-03) | -2.72e-04 (1.3e-03) | - | 0.90% | 1.79% | 212 |
| 15 | 11, 10, 10, 14 | none | P4: 1.58e-05 (1.7e-06) | -3.23e-03 (1.7e-03) | - | 1.31% | 2.62% | 203 |
| 16 | 15, 26, 13, 10 | none | P2: 1.56e-03 (8.8e-04) | 1.56e-03 (1.6e-03) | - | 1.76% | 3.48% | 327 |
| 17 | 12, 11, 10, 13 | none | P1: 5.80e-04 (5.5e-04) | 1.93e-04 (1.7e-03) | - | 1.22% | 2.46% | 192 |
| 18 | 14, 10, 10, 14 | none | P1: 8.85e-04 (5.3e-04) | 3.25e-04 (2.4e-03) | - | 3.31% | 6.42% | 204 |
| 19 | 10, 16, 12, 11 | none | P2: 8.82e-04 (5.1e-04) | -5.01e-04 (1.5e-03) | - | 2.93% | 5.86% | 226 |
| 20 | 15, 10, 17, 12 | none | P3: 9.12e-04 (1.2e-03) | 1.45e-03 (1.7e-03) | - | 4.08% | 8.04% | 233 |
| 21 | 10, 12, 11, 13 | none | P1: 1.14e-03 (4.5e-04) | 3.22e-03 (1.2e-03) | - | 2.28% | 4.63% | 191 |
| 22 | 16, 19, 20, 14 | P2 | P2: 1.43e-03 (4.7e-04) | 7.12e-04 (1.1e-03) | - | 1.47% | 2.94% | 268 |
| 23 | 16, 13, 10, 10 | none | P1: 1.24e-03 (7.5e-04) | -5.89e-04 (1.5e-03) | - | 2.39% | 4.78% | 221 |
| 24 | 19, 14, 11, 10 | none | P1: 1.39e-03 (1.1e-03) | 7.21e-05 (1.6e-03) | - | 1.80% | 3.65% | 250 |
| 25 | 18, 10, 11, 10 | none | P2: 1.35e-03 (7.6e-04) | 7.57e-04 (1.3e-03) | - | 1.77% | 3.59% | 244 |
| 26 | 21, 10, 13, 12 | none | P2: 8.75e-04 (7.7e-04) | 8.20e-04 (1.2e-03) | - | 2.80% | 5.60% | 271 |
| 27 | 12, 13, 11, 10 | none | P1: 6.53e-04 (4.2e-04) | -2.28e-03 (1.2e-03) | - | 1.82% | 3.64% | 192 |
| 28 | 23, 13, 21, 13 | none | P4: 7.56e-06 (3.2e-06) | -1.91e-03 (1.4e-03) | - | 1.70% | 3.37% | 293 |
| 29 | 14, 11, 18, 16 | none | P3: 3.53e-04 (8.0e-04) | -6.04e-04 (9.9e-04) | - | 1.44% | 2.91% | 244 |
| 30 | 20, 10, 11, 10 | none | P3: 5.22e-04 (1.0e-03) | 3.55e-04 (1.2e-03) | - | 2.01% | 4.02% | 265 |
| 31 | 10, 10, 10, 12 | none | P3: 1.49e-03 (5.6e-04) | -7.50e-04 (1.6e-03) | - | 1.77% | 3.54% | 180 |
| 32 | 14, 15, 16, 10 | none | P3: 2.13e-03 (1.5e-03) | 1.36e-03 (1.9e-03) | - | 1.85% | 3.65% | 222 |
| 33 | 12, 11, 13, 13 | none | P1: 5.55e-04 (6.8e-04) | 4.04e-05 (1.6e-03) | - | 2.16% | 4.38% | 194 |
| 34 | 10, 10, 14, 11 | none | P2: 1.09e-03 (7.1e-04) | 1.63e-03 (1.2e-03) | - | 0.93% | 1.86% | 206 |
| 35 | 10, 24, 15, 10 | none | P1: 4.57e-04 (7.5e-04) | -5.47e-04 (1.7e-03) | - | 2.06% | 4.17% | 314 |
| 36 | 10, 13, 12, 11 | none | P3: 1.27e-03 (9.4e-04) | 1.82e-03 (1.2e-03) | - | 0.64% | 1.28% | 201 |
| 37 | 16, 10, 10, 15 | none | P1: 2.01e-03 (1.3e-03) | 2.22e-03 (1.7e-03) | - | 2.71% | 5.42% | 230 |
| 38 | 10, 10, 11, 12 | none | P1: 4.60e-04 (7.7e-04) | 3.90e-04 (1.6e-03) | - | 1.37% | 2.72% | 186 |
| 39 | 14, 13, 18, 10 | none | P3: 1.09e-03 (1.0e-03) | 9.11e-04 (1.3e-03) | - | 1.62% | 3.25% | 252 |
| 40 | 21, 12, 14, 10 | none | P1: 5.75e-04 (3.4e-04) | 2.67e-04 (1.2e-03) | - | 2.07% | 4.13% | 284 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1766 -> -3.592; validation 0.1754 -> best -3.107 (kept step 1450), 64 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.2222 | 9.926 |
| 2 | -2.754 -> -3.294 | -2.879 -> -3.215 | 200-400 | 9 | 0.1369 | 7.842 |
| 3 | -3.111 -> -3.377 | -3.127 -> -3.221 | 150-450 | 10 | 0.1712 | 8.286 |
| 4 | -3.202 -> -3.342 | -3.244 -> -3.325 | 300-500 | 10 | 0.1576 | 2.371 |
| 5 | -3.293 -> -3.447 | -3.344 -> -3.414 | 450-500 | 12 | 0.1328 | 1.119 |
| 6 | -3.534 -> -3.679 | -3.398 -> -3.461 | 250-500 | 12 | 0.09675 | 0.5123 |
| 7 | -3.478 -> -3.818 | -3.516 -> -3.573 | 50-500 | 13 | 0.1009 | 0.3105 |
| 8 | -3.398 -> -3.845 | -3.462 -> -3.524 | 50-400 | 14 | 0.09363 | 0.3588 |
| 9 | -3.577 -> -3.989 | -3.541 -> -3.564 | 0-300 | 14 | 0.09106 | 0.1322 |
| 10 | -3.634 -> -3.851 | -3.559 -> -3.618 | 200-400 | 15 | 0.09904 | -0.07501 |
| 11 | -3.47 -> -4.004 | -3.663 -> -3.714 | 0-350 | 15 | 0.1006 | -0.03703 |
| 12 | -3.548 -> -3.89 | -3.561 -> -3.61 | 0-400 | 16 | 0.09247 | -0.003002 |
| 13 | -3.656 -> -3.889 | -3.687 -> -3.751 | 50-450 | 17 | 0.08851 | -0.02116 |
| 14 | -3.503 -> -4.074 | -3.812 -> -3.818 | 0-300 | 18 | 0.09258 | -0.06483 |
| 15 | -3.551 -> -4.006 | -3.656 -> -3.699 | 0-100 | 16 | 0.09859 | -0.1323 |
| 16 | -3.748 -> -4.116 | -3.706 -> -3.76 | 0-400 | 16 | 0.09087 | 0.2154 |
| 17 | -3.714 -> -4.105 | -3.825 -> -3.875 | 0-500 | 17 | 0.1035 | 0.2684 |
| 18 | -3.86 -> -4.04 | -3.731 -> -3.759 | 0-350 | 17 | 0.09504 | -0.03579 |
| 19 | -3.736 -> -4.037 | -3.73 -> -3.76 | 0-400 | 17 | 0.1217 | -0.04612 |
| 20 | -3.59 -> -4.372 | -3.589 -> -3.665 | 150-450 | 17 | 0.1031 | -0.2 |
| 21 | -3.769 -> -4.186 | -3.705 -> -3.765 | 50-500 | 17 | 0.1104 | -0.224 |
| 22 | -3.775 -> -3.969 | -3.781 -> -3.835 | 0-250 | 17 | 0.09707 | 0.05847 |
| 23 | -3.752 -> -4.266 | -3.584 -> -3.653 | 0-300 | 17 | 0.09004 | 0.01668 |
| 24 | -3.749 -> -4.193 | -3.705 -> -3.753 | 0-500 | 17 | 0.09961 | -0.07512 |
| 25 | -3.824 -> -4.393 | -3.821 -> -3.905 | 0-500 | 17 | 0.09478 | -0.1547 |
| 26 | -3.806 -> -4.175 | -3.656 -> -3.725 | 50-350 | 16 | 0.08655 | -0.07954 |
| 27 | -3.753 -> -4.222 | -3.685 -> -3.733 | 0-100 | 17 | 0.08487 | -0.1058 |
| 28 | -3.528 -> -4.432 | -3.735 -> -3.903 | 50-300 | 16 | 0.09256 | -0.03901 |
| 29 | -3.707 -> -4.141 | -3.568 -> -3.717 | 50-400 | 17 | 0.09338 | 0.07253 |
| 30 | -3.806 -> -4.334 | -3.651 -> -3.779 | 0-500 | 16 | 0.08709 | -0.08559 |
| 31 | -3.762 -> -4.533 | -3.524 -> -3.625 | 0-200 | 16 | 0.09613 | -0.07057 |
| 32 | -3.516 -> -4.287 | -3.571 -> -3.679 | 200-450 | 16 | 0.09594 | -0.5674 |
| 33 | -3.512 -> -4.182 | -3.686 -> -3.804 | 0-500 | 17 | 0.09662 | 0.03135 |
| 34 | -3.868 -> -4.437 | -3.691 -> -3.744 | 50-250 | 17 | 0.1054 | 0.08809 |
| 35 | -3.563 -> -4.144 | -3.65 -> -3.802 | 0-350 | 18 | 0.08595 | -0.1732 |
| 36 | -3.43 -> -4.452 | -3.498 -> -3.649 | 0-500 | 17 | 0.09844 | -0.06145 |
| 37 | -3.649 -> -4.258 | -3.767 -> -3.946 | 100-450 | 18 | 0.0979 | -0.09951 |
| 38 | -3.961 -> -4.596 | -3.728 -> -3.812 | 0-150 | 17 | 0.08625 | 0.09966 |
| 39 | -3.348 -> -4.191 | -3.514 -> -3.553 | 0-50 | 17 | 0.08767 | 0.08229 |
| 40 | -3.528 -> -4.236 | -3.743 -> -3.815 | 0-350 | 17 | 0.1097 | -0.0212 |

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
| 1 | 16 | 64 | 1.07e-03 [-1.4e-04, 2.3e-03] |
| 1 | 16 | 128 | 1.20e-03 [-1.9e-05, 2.4e-03] |
| 2 | 11 | 64 | 2.61e-04 [-2.9e-04, 8.1e-04] |
| 2 | 11 | 128 | 3.07e-04 [-2.4e-04, 8.6e-04] |
| 3 | 10 | 64 | -4.11e-04 [-1.2e-03, 4.2e-04] |
| 3 | 10 | 128 | -4.17e-04 [-1.3e-03, 4.2e-04] |
| 4 | 12 | 64 | 1.64e-06 [-2.8e-05, 3.2e-05] |
| 4 | 12 | 128 | 2.24e-06 [-2.8e-05, 3.2e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


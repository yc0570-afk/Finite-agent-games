# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, Sobolev critic beta = 0.1, log coordinates, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.1: MSE + beta x the residual Sobolev term in log-wealth coordinates (derivatives in z = log x, the log-coordinate score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 23, 29, 30, 21 | P1, P2, P3, P4 | P4: 3.89e+00 (7.3e-02) | 4.39e+00 (7.4e-02) | - | 100.00% | 2119.61% | 554 |
| 2 | 30, 29, 23, 10 | P1, P2, P3, P4 | P4: 1.34e+00 (3.0e-02) | 1.49e+00 (3.2e-02) | - | 100.00% | 1059.80% | 171 |
| 3 | 16, 39, 19, 10 | P2, P4 | P4: 5.39e-01 (1.6e-02) | 5.62e-01 (1.8e-02) | - | 100.00% | 529.90% | 226 |
| 4 | 15, 17, 12, 10 | P4 | P4: 2.46e-01 (9.9e-03) | 2.69e-01 (1.2e-02) | - | 100.00% | 264.95% | 123 |
| 5 | 19, 17, 16, 10 | P4 | P4: 1.07e-01 (5.4e-03) | 1.16e-01 (7.4e-03) | - | 66.14% | 132.28% | 146 |
| 6 | 11, 13, 13, 10 | P4 | P4: 6.59e-02 (4.4e-03) | 7.45e-02 (6.0e-03) | - | 33.23% | 66.47% | 116 |
| 7 | 10, 10, 10, 10 | P4 | P4: 3.14e-02 (2.7e-03) | 3.22e-02 (4.1e-03) | - | 16.62% | 33.23% | 104 |
| 8 | 10, 10, 10, 10 | P4 | P4: 2.12e-02 (1.0e-03) | 2.63e-02 (2.5e-03) | - | 8.31% | 16.62% | 110 |
| 9 | 10, 10, 15, 10 | P4 | P4: 7.00e-03 (1.3e-03) | 6.91e-03 (2.0e-03) | - | 4.15% | 8.31% | 147 |
| 10 | 12, 10, 10, 12 | P4 | P4: 4.75e-03 (1.2e-03) | 5.02e-03 (2.2e-03) | - | 2.83% | 5.66% | 135 |
| 11 | 10, 12, 11, 10 | none | P2: 1.47e-03 (7.0e-04) | 1.76e-03 (1.3e-03) | - | 1.79% | 3.57% | 142 |
| 12 | 15, 10, 13, 13 | none | P3: 1.68e-03 (7.4e-04) | 4.79e-03 (1.1e-03) | - | 1.08% | 2.18% | 174 |
| 13 | 19, 21, 10, 10 | none | P4: 7.10e-04 (1.7e-05) | 1.13e-04 (1.3e-03) | - | 1.90% | 3.75% | 229 |
| 14 | 10, 19, 12, 10 | none | P3: 6.19e-04 (6.3e-04) | 1.69e-03 (1.2e-03) | - | 1.17% | 2.33% | 223 |
| 15 | 10, 10, 16, 10 | none | P1: 6.57e-04 (6.9e-04) | 5.38e-04 (1.4e-03) | - | 0.80% | 1.60% | 186 |
| 16 | 13, 14, 10, 14 | none | P3: 1.10e-03 (5.9e-04) | 1.44e-03 (1.3e-03) | - | 1.61% | 3.23% | 172 |
| 17 | 12, 12, 11, 10 | none | P3: 6.26e-04 (9.9e-04) | 8.01e-04 (1.2e-03) | - | 1.57% | 3.15% | 155 |
| 18 | 20, 11, 10, 10 | none | P2: 2.60e-04 (8.5e-04) | -1.33e-03 (1.0e-03) | - | 1.39% | 2.74% | 221 |
| 19 | 13, 10, 10, 11 | none | P3: 1.63e-03 (1.2e-03) | 1.29e-03 (1.8e-03) | - | 1.70% | 3.46% | 164 |
| 20 | 13, 10, 10, 10 | none | P3: 2.28e-03 (1.8e-03) | 3.12e-03 (2.1e-03) | - | 1.70% | 3.39% | 164 |
| 21 | 15, 17, 13, 10 | none | P3: 5.55e-04 (1.2e-03) | 2.40e-04 (1.6e-03) | - | 1.76% | 3.46% | 199 |
| 22 | 17, 11, 10, 12 | none | P2: 1.01e-04 (4.4e-04) | 1.24e-04 (1.8e-03) | - | 2.28% | 4.65% | 198 |
| 23 | 10, 11, 13, 10 | none | P1: 1.15e-03 (6.5e-04) | 1.26e-03 (1.0e-03) | - | 1.48% | 2.95% | 165 |
| 24 | 10, 11, 10, 10 | none | P2: 8.71e-04 (7.0e-04) | 2.40e-04 (1.5e-03) | - | 1.44% | 2.89% | 149 |
| 25 | 11, 12, 10, 11 | none | P1: 1.57e-04 (6.5e-04) | -4.49e-04 (1.1e-03) | - | 1.54% | 3.08% | 156 |
| 26 | 12, 10, 16, 11 | none | P1: 6.06e-04 (3.2e-04) | -4.92e-04 (1.2e-03) | P4 | 1.46% | 2.88% | 189 |
| 27 | 19, 10, 11, 12 | none | P3: 2.23e-04 (8.0e-04) | 6.59e-04 (1.0e-03) | - | 4.26% | 8.53% | 214 |
| 28 | 11, 10, 10, 10 | none | P2: 6.69e-04 (6.8e-04) | -4.21e-04 (9.6e-04) | - | 1.94% | 3.89% | 150 |
| 29 | 14, 10, 10, 10 | none | P1: 8.49e-04 (5.9e-04) | -1.11e-03 (1.0e-03) | - | 1.29% | 2.58% | 174 |
| 30 | 13, 10, 10, 10 | P1 | P1: 4.20e-04 (3.1e-05) | 5.53e-04 (7.4e-04) | - | 1.46% | 2.92% | 166 |
| 31 | 10, 10, 13, 11 | none | P4: 1.68e-05 (4.7e-06) | -4.14e-03 (1.6e-03) | - | 2.76% | 5.38% | 168 |
| 32 | 20, 14, 12, 11 | none | P2: 9.87e-05 (5.6e-04) | -1.12e-03 (1.5e-03) | - | 0.94% | 1.89% | 223 |
| 33 | 13, 15, 10, 13 | none | P3: 6.44e-04 (7.1e-04) | 3.66e-04 (1.0e-03) | - | 0.60% | 1.20% | 187 |
| 34 | 10, 11, 12, 10 | none | P2: 1.64e-03 (9.3e-04) | 1.16e-03 (1.3e-03) | - | 0.76% | 1.53% | 161 |
| 35 | 11, 10, 10, 10 | none | P4: 5.63e-06 (1.8e-05) | -1.75e-03 (1.2e-03) | - | 1.05% | 2.10% | 150 |
| 36 | 10, 16, 10, 14 | none | P3: 1.41e-03 (1.3e-03) | 2.28e-03 (1.7e-03) | - | 1.03% | 2.05% | 193 |
| 37 | 10, 13, 10, 10 | none | P1: 2.48e-04 (4.5e-04) | 2.71e-04 (1.5e-03) | - | 1.71% | 3.43% | 167 |
| 38 | 11, 15, 10, 12 | none | P3: 1.44e-05 (8.2e-04) | -1.30e-03 (1.1e-03) | - | 1.01% | 2.01% | 192 |
| 39 | 14, 10, 12, 10 | none | P2: 5.69e-04 (5.3e-04) | -8.01e-04 (9.6e-04) | - | 1.16% | 2.33% | 184 |
| 40 | 11, 14, 10, 10 | none | P2: 1.14e-03 (6.2e-04) | 2.96e-04 (1.1e-03) | - | 0.72% | 1.43% | 186 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1766 -> -3.592; validation 0.1754 -> best -3.107 (kept step 1450), 53 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.04777 | 0.06405 |
| 2 | -2.754 -> -3.294 | -2.879 -> -3.215 | 200-400 | 8 | 0.05895 | 0.01464 |
| 3 | -3.113 -> -3.381 | -3.13 -> -3.223 | 150-450 | 9 | 0.08176 | 0.003615 |
| 4 | -3.19 -> -3.344 | -3.239 -> -3.324 | 300-500 | 10 | 0.08465 | 0.001455 |
| 5 | -3.278 -> -3.439 | -3.335 -> -3.408 | 450-500 | 11 | 0.08712 | -0.0001632 |
| 6 | -3.532 -> -3.669 | -3.395 -> -3.465 | 250-500 | 11 | 0.09549 | 0.002139 |
| 7 | -3.467 -> -3.808 | -3.516 -> -3.574 | 50-500 | 12 | 0.09598 | 0.002115 |
| 8 | -3.404 -> -3.859 | -3.47 -> -3.532 | 100-500 | 13 | 0.09601 | -0.0002854 |
| 9 | -3.591 -> -4.059 | -3.586 -> -3.611 | 0-300 | 13 | 0.0936 | 0.001051 |
| 10 | -3.628 -> -3.909 | -3.528 -> -3.604 | 100-400 | 14 | 0.08661 | -0.004241 |
| 11 | -3.53 -> -3.988 | -3.644 -> -3.718 | 0-350 | 15 | 0.1036 | -0.002869 |
| 12 | -3.613 -> -3.901 | -3.592 -> -3.615 | 0-400 | 16 | 0.08809 | -0.0003643 |
| 13 | -3.621 -> -3.888 | -3.67 -> -3.746 | 0-250 | 17 | 0.101 | -0.002282 |
| 14 | -3.482 -> -4.063 | -3.776 -> -3.8 | 0-150 | 17 | 0.09957 | 0.0002479 |
| 15 | -3.556 -> -4.04 | -3.647 -> -3.677 | 0-250 | 16 | 0.1011 | -0.002778 |
| 16 | -3.712 -> -4.087 | -3.718 -> -3.776 | 0-400 | 16 | 0.08906 | -0.0006817 |
| 17 | -3.682 -> -4.146 | -3.831 -> -3.867 | 0-450 | 16 | 0.1103 | -0.004038 |
| 18 | -3.862 -> -4.048 | -3.731 -> -3.78 | 50-200 | 16 | 0.09558 | -0.0002802 |
| 19 | -3.786 -> -3.994 | -3.745 -> -3.745 | 0-0 | 16 | 0.09005 | -0.0001539 |
| 20 | -3.479 -> -4.238 | -3.64 -> -3.688 | 50-450 | 16 | 0.09358 | -0.0003186 |
| 21 | -3.699 -> -4.129 | -3.68 -> -3.743 | 50-500 | 16 | 0.08933 | -0.002665 |
| 22 | -3.762 -> -4.093 | -3.781 -> -3.844 | 0-250 | 16 | 0.09277 | -0.0009171 |
| 23 | -3.683 -> -4.086 | -3.594 -> -3.662 | 0-200 | 16 | 0.099 | -0.003132 |
| 24 | -3.891 -> -4.137 | -3.681 -> -3.703 | 0-400 | 16 | 0.0944 | -0.003284 |
| 25 | -3.788 -> -4.272 | -3.732 -> -3.837 | 0-400 | 16 | 0.1007 | -0.00256 |
| 26 | -3.771 -> -4.033 | -3.566 -> -3.665 | 50-450 | 16 | 0.1053 | -0.001224 |
| 27 | -3.731 -> -4.132 | -3.72 -> -3.744 | 0-350 | 16 | 0.09198 | -0.00181 |
| 28 | -3.396 -> -4.255 | -3.587 -> -3.782 | 50-350 | 17 | 0.08633 | -0.004719 |
| 29 | -3.501 -> -4.069 | -3.576 -> -3.729 | 100-350 | 16 | 0.09519 | -0.0004469 |
| 30 | -3.745 -> -4.219 | -3.631 -> -3.786 | 150-400 | 16 | 0.09025 | -0.006156 |
| 31 | -3.684 -> -4.278 | -3.424 -> -3.637 | 100-400 | 17 | 0.09015 | 0.002168 |
| 32 | -3.387 -> -4.248 | -3.594 -> -3.759 | 50-350 | 16 | 0.08795 | 3.811e-06 |
| 33 | -3.615 -> -4.215 | -3.704 -> -3.784 | 0-350 | 17 | 0.08675 | -0.003122 |
| 34 | -3.751 -> -4.374 | -3.665 -> -3.729 | 0-200 | 17 | 0.09075 | -0.001413 |
| 35 | -3.816 -> -4.304 | -3.736 -> -3.806 | 0-300 | 17 | 0.09593 | -0.0005866 |
| 36 | -3.446 -> -4.253 | -3.469 -> -3.597 | 50-300 | 16 | 0.1075 | -0.0002236 |
| 37 | -3.701 -> -4.14 | -3.819 -> -3.937 | 50-500 | 17 | 0.09724 | -0.002425 |
| 38 | -3.942 -> -4.308 | -3.73 -> -3.745 | 0-400 | 17 | 0.08668 | 0.002405 |
| 39 | -3.384 -> -4.334 | -3.556 -> -3.628 | 0-250 | 17 | 0.09314 | -0.002391 |
| 40 | -3.49 -> -4.026 | -3.721 -> -3.845 | 0-450 | 17 | 0.09171 | -0.003823 |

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
| 26 | 4 | worse than the start | 4.620e-02 | 3.2e-02 | 0 | 1.64e+01 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 13 | 64 | 7.19e-04 [-1.8e-04, 1.6e-03] |
| 1 | 13 | 128 | 7.55e-04 [-1.4e-04, 1.7e-03] |
| 2 | 11 | 64 | -9.44e-05 [-5.1e-04, 3.2e-04] |
| 2 | 11 | 128 | 7.38e-06 [-4.2e-04, 4.3e-04] |
| 3 | 11 | 64 | 4.13e-04 [-4.2e-04, 1.2e-03] |
| 3 | 11 | 128 | 4.19e-04 [-4.2e-04, 1.3e-03] |
| 4 | 10 | 64 | 8.82e-08 [-3.3e-05, 3.3e-05] |
| 4 | 10 | 128 | 2.72e-07 [-3.3e-05, 3.3e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


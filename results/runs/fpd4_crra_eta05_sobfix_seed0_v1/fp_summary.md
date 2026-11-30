# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, log coordinates, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in log-wealth coordinates (derivatives in z = log x, the log-coordinate score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 28, 37, 28, 21 | P1, P2, P3, P4 | P4: 3.89e+00 (7.3e-02) | 4.39e+00 (7.4e-02) | - | 93.82% | 1652.34% | 953 |
| 2 | 25, 32, 35, 33 | P1, P2, P3 | P4: 1.34e+00 (3.0e-02) | 1.48e+00 (3.2e-02) | P4 | 87.66% | 826.17% | 301 |
| 3 | 16, 39, 21, 39 | P4 | P4: 5.39e-01 (1.6e-02) | 5.66e-01 (1.8e-02) | - | 98.60% | 582.07% | 343 |
| 4 | 15, 18, 12, 14 | P4 | P4: 2.47e-01 (9.9e-03) | 2.70e-01 (1.2e-02) | - | 99.35% | 294.22% | 185 |
| 5 | 18, 14, 11, 10 | P4 | P4: 1.19e-01 (5.9e-03) | 1.26e-01 (7.8e-03) | - | 74.04% | 148.08% | 189 |
| 6 | 13, 14, 14, 10 | P4 | P4: 6.07e-02 (3.7e-03) | 6.97e-02 (5.7e-03) | - | 37.02% | 74.03% | 164 |
| 7 | 15, 10, 11, 10 | P4 | P4: 2.81e-02 (2.7e-03) | 2.47e-02 (4.0e-03) | - | 18.51% | 37.02% | 175 |
| 8 | 13, 10, 12, 10 | P4 | P4: 1.91e-02 (9.5e-04) | 2.26e-02 (2.5e-03) | - | 9.26% | 18.51% | 166 |
| 9 | 13, 13, 13, 10 | P4 | P4: 6.45e-03 (1.2e-03) | 8.17e-03 (1.8e-03) | - | 4.63% | 9.26% | 175 |
| 10 | 11, 11, 11, 10 | P4 | P4: 4.26e-03 (1.2e-03) | 3.48e-03 (2.0e-03) | - | 2.31% | 4.63% | 161 |
| 11 | 11, 10, 16, 10 | none | P4: 1.11e-03 (8.8e-04) | 3.46e-04 (1.7e-03) | - | 1.16% | 2.31% | 211 |
| 12 | 10, 14, 10, 10 | none | P4: 1.06e-03 (1.7e-04) | 8.10e-04 (1.4e-03) | - | 1.66% | 3.29% | 201 |
| 13 | 10, 15, 12, 10 | none | P2: 1.95e-03 (9.1e-04) | 1.84e-03 (1.2e-03) | - | 0.96% | 1.92% | 213 |
| 14 | 10, 11, 14, 10 | none | P4: 3.36e-04 (4.6e-06) | 1.91e-04 (1.1e-03) | - | 1.56% | 3.14% | 210 |
| 15 | 10, 11, 11, 10 | none | P3: 4.98e-04 (8.0e-04) | 1.39e-03 (1.2e-03) | - | 1.23% | 2.48% | 172 |
| 16 | 13, 12, 10, 10 | none | P4: 4.13e-08 (4.9e-09) | -1.64e-03 (1.6e-03) | - | 1.53% | 3.09% | 187 |
| 17 | 11, 10, 11, 10 | none | P1: -2.83e-05 (5.3e-04) | -8.25e-04 (1.6e-03) | - | 1.96% | 3.92% | 173 |
| 18 | 12, 12, 10, 10 | none | P2: 9.76e-04 (8.7e-04) | -2.72e-04 (1.4e-03) | - | 2.71% | 5.28% | 184 |
| 19 | 10, 10, 12, 10 | none | P3: 4.87e-04 (7.2e-04) | 1.08e-03 (1.3e-03) | - | 1.36% | 2.74% | 178 |
| 20 | 10, 11, 12, 10 | none | P1: 4.45e-04 (3.2e-04) | -3.61e-04 (1.1e-03) | - | 1.35% | 2.68% | 187 |
| 21 | 10, 20, 11, 11 | none | P1: 7.70e-04 (6.0e-04) | 1.13e-03 (1.6e-03) | - | 0.99% | 1.97% | 266 |
| 22 | 10, 14, 12, 11 | none | P2: 5.44e-05 (1.1e-03) | -4.45e-03 (1.8e-03) | - | 4.69% | 9.78% | 212 |
| 23 | 11, 15, 11, 10 | none | P4: 6.11e-04 (1.4e-04) | -2.19e-04 (1.6e-03) | - | 2.44% | 4.78% | 237 |
| 24 | 12, 12, 13, 10 | none | P3: 2.07e-03 (1.2e-03) | 1.20e-03 (1.4e-03) | - | 1.45% | 2.90% | 219 |
| 25 | 10, 11, 14, 10 | none | P3: 1.32e-03 (1.0e-03) | 1.92e-03 (1.3e-03) | - | 0.94% | 1.87% | 227 |
| 26 | 13, 13, 13, 19 | none | P4: 7.96e-05 (1.1e-05) | -1.04e-03 (1.5e-03) | - | 1.64% | 3.24% | 276 |
| 27 | 15, 15, 11, 10 | none | P3: 1.01e-03 (1.1e-03) | 3.86e-04 (1.5e-03) | - | 3.12% | 6.24% | 236 |
| 28 | 13, 13, 11, 13 | none | P2: 9.55e-04 (8.6e-04) | 7.45e-04 (1.2e-03) | - | 0.92% | 1.83% | 222 |
| 29 | 13, 11, 16, 14 | none | P3: 3.90e-04 (4.0e-04) | 5.01e-04 (8.5e-04) | - | 1.16% | 2.32% | 240 |
| 30 | 22, 10, 10, 13 | none | P2: 5.45e-04 (6.0e-04) | 9.01e-04 (1.2e-03) | - | 1.73% | 3.46% | 284 |
| 31 | 10, 21, 13, 10 | none | P1: 3.57e-04 (5.3e-04) | -3.06e-04 (1.1e-03) | - | 0.84% | 1.69% | 286 |
| 32 | 10, 16, 12, 10 | none | P1: 2.15e-04 (3.7e-04) | -3.72e-04 (9.1e-04) | - | 1.41% | 2.82% | 225 |
| 33 | 12, 10, 17, 10 | none | P1: 3.92e-04 (3.3e-04) | 3.19e-05 (1.3e-03) | - | 3.39% | 7.00% | 245 |
| 34 | 19, 11, 10, 10 | none | P2: 2.13e-04 (5.6e-04) | -3.55e-04 (1.6e-03) | - | 3.34% | 6.56% | 266 |
| 35 | 15, 14, 12, 11 | none | P2: 3.56e-04 (7.4e-04) | -1.26e-03 (1.6e-03) | - | 1.35% | 2.71% | 224 |
| 36 | 13, 16, 10, 10 | none | P2: 2.89e-04 (4.8e-04) | 1.48e-04 (9.0e-04) | - | 2.44% | 4.89% | 231 |
| 37 | 12, 11, 11, 10 | none | P2: 4.20e-04 (9.4e-04) | -4.28e-04 (1.7e-03) | - | 2.10% | 4.19% | 186 |
| 38 | 13, 11, 12, 11 | none | P3: 7.17e-04 (7.8e-04) | 4.49e-04 (1.1e-03) | - | 0.81% | 1.63% | 205 |
| 39 | 11, 10, 10, 10 | none | P2: 3.20e-04 (3.6e-04) | -1.87e-03 (1.3e-03) | - | 1.42% | 2.85% | 185 |
| 40 | 11, 11, 10, 13 | none | P3: 8.48e-04 (8.3e-04) | 1.03e-03 (1.1e-03) | - | 0.81% | 1.63% | 204 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1766 -> -3.592; validation 0.1754 -> best -3.107 (kept step 1450), 59 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.04459 | 0.08404 |
| 2 | -2.762 -> -3.297 | -2.887 -> -3.217 | 200-400 | 9 | 0.05244 | 0.002034 |
| 3 | -3.119 -> -3.39 | -3.134 -> -3.225 | 150-450 | 10 | 0.07873 | -0.001147 |
| 4 | -3.193 -> -3.352 | -3.239 -> -3.319 | 300-500 | 11 | 0.0824 | -0.001439 |
| 5 | -3.271 -> -3.428 | -3.331 -> -3.408 | 450-500 | 12 | 0.08721 | -0.001422 |
| 6 | -3.54 -> -3.675 | -3.399 -> -3.464 | 250-500 | 12 | 0.09612 | -0.002305 |
| 7 | -3.46 -> -3.83 | -3.517 -> -3.578 | 0-500 | 13 | 0.1152 | -0.003112 |
| 8 | -3.375 -> -3.805 | -3.457 -> -3.514 | 50-500 | 14 | 0.1024 | -0.001248 |
| 9 | -3.556 -> -4.064 | -3.552 -> -3.579 | 0-300 | 14 | 0.1032 | -0.002738 |
| 10 | -3.618 -> -3.886 | -3.527 -> -3.598 | 50-400 | 15 | 0.1046 | -0.002514 |
| 11 | -3.553 -> -3.99 | -3.631 -> -3.714 | 0-350 | 16 | 0.09665 | -0.001561 |
| 12 | -3.563 -> -3.884 | -3.558 -> -3.6 | 0-400 | 16 | 0.09235 | -0.002786 |
| 13 | -3.673 -> -3.892 | -3.696 -> -3.753 | 0-400 | 17 | 0.09769 | -0.00234 |
| 14 | -3.549 -> -4.068 | -3.755 -> -3.764 | 0-400 | 18 | 0.09122 | -0.004566 |
| 15 | -3.474 -> -4.03 | -3.674 -> -3.691 | 0-300 | 16 | 0.09158 | -0.004951 |
| 16 | -3.754 -> -4.093 | -3.694 -> -3.745 | 0-400 | 16 | 0.09336 | -0.00093 |
| 17 | -3.691 -> -4.114 | -3.821 -> -3.884 | 0-500 | 16 | 0.0916 | -0.003374 |
| 18 | -3.87 -> -4.056 | -3.751 -> -3.809 | 0-450 | 17 | 0.1076 | -0.0007451 |
| 19 | -3.735 -> -3.928 | -3.718 -> -3.75 | 0-450 | 16 | 0.08702 | -0.0006704 |
| 20 | -3.571 -> -4.289 | -3.62 -> -3.652 | 0-400 | 16 | 0.08535 | -0.002418 |
| 21 | -3.667 -> -4.104 | -3.712 -> -3.798 | 0-350 | 17 | 0.09793 | -0.003391 |
| 22 | -3.82 -> -4.09 | -3.752 -> -3.851 | 0-250 | 16 | 0.102 | -0.005191 |
| 23 | -3.693 -> -4.223 | -3.577 -> -3.638 | 50-450 | 17 | 0.1016 | -0.00646 |
| 24 | -3.875 -> -4.155 | -3.633 -> -3.694 | 50-500 | 18 | 0.09658 | -0.0045 |
| 25 | -3.717 -> -4.353 | -3.737 -> -3.839 | 0-150 | 18 | 0.1124 | -0.004225 |
| 26 | -3.679 -> -4.16 | -3.579 -> -3.683 | 50-450 | 17 | 0.1048 | -0.004895 |
| 27 | -3.713 -> -4.172 | -3.746 -> -3.789 | 0-500 | 18 | 0.09181 | -0.0003434 |
| 28 | -3.409 -> -4.429 | -3.586 -> -3.727 | 50-50 | 18 | 0.1126 | -0.0008514 |
| 29 | -3.505 -> -4.28 | -3.586 -> -3.695 | 50-200 | 18 | 0.09132 | 0.001044 |
| 30 | -3.715 -> -4.346 | -3.725 -> -3.752 | 0-400 | 17 | 0.09768 | -0.0005315 |
| 31 | -3.803 -> -4.25 | -3.552 -> -3.676 | 0-250 | 16 | 0.09228 | -0.003581 |
| 32 | -3.399 -> -4.19 | -3.649 -> -3.724 | 0-400 | 17 | 0.102 | -0.002772 |
| 33 | -3.488 -> -4.149 | -3.777 -> -3.846 | 0-400 | 16 | 0.09208 | -0.002317 |
| 34 | -3.857 -> -4.51 | -3.676 -> -3.783 | 0-100 | 18 | 0.09396 | -0.001107 |
| 35 | -3.709 -> -3.979 | -3.668 -> -3.752 | 0-300 | 17 | 0.1031 | -0.001484 |
| 36 | -3.512 -> -4.319 | -3.616 -> -3.673 | 0-500 | 17 | 0.09016 | -0.00267 |
| 37 | -3.739 -> -4.161 | -3.826 -> -3.873 | 0-450 | 17 | 0.1025 | -0.00426 |
| 38 | -4.066 -> -4.365 | -3.806 -> -3.824 | 0-200 | 18 | 0.09079 | -0.001259 |
| 39 | -3.496 -> -4.267 | -3.536 -> -3.586 | 0-450 | 19 | 0.1099 | -0.004242 |
| 40 | -3.813 -> -4.189 | -3.658 -> -3.792 | 0-450 | 19 | 0.1061 | -0.004986 |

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
| 2 | 4 | worse than the start | 2.291e-03 | 1.6e-03 | 0 | 9.66e-01 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | 3.76e-04 [-4.4e-04, 1.2e-03] |
| 1 | 14 | 128 | 2.94e-04 [-5.3e-04, 1.1e-03] |
| 2 | 11 | 64 | -2.34e-04 [-8.2e-04, 3.5e-04] |
| 2 | 11 | 128 | -3.97e-04 [-9.9e-04, 2.0e-04] |
| 3 | 10 | 64 | 4.81e-04 [-1.3e-04, 1.1e-03] |
| 3 | 10 | 128 | 4.05e-04 [-2.2e-04, 1.0e-03] |
| 4 | 10 | 64 | -6.97e-06 [-4.8e-05, 3.4e-05] |
| 4 | 10 | 128 | -6.61e-06 [-4.8e-05, 3.5e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


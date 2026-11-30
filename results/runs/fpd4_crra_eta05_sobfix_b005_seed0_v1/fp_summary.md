# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, Sobolev critic beta = 0.05, log coordinates, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.8. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.05: MSE + beta x the residual Sobolev term in log-wealth coordinates (derivatives in z = log x, the log-coordinate score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 29, 41, 33, 21 | P1, P2, P3, P4 | P4: 3.89e+00 (7.3e-02) | 4.39e+00 (7.4e-02) | - | 98.97% | 2108.77% | 982 |
| 2 | 20, 23, 16, 36 | P1, P2, P3, P4 | P4: 1.34e+00 (3.0e-02) | 1.48e+00 (3.2e-02) | - | 100.00% | 1065.30% | 326 |
| 3 | 20, 32, 28, 10 | P4 | P4: 5.42e-01 (1.6e-02) | 5.60e-01 (1.8e-02) | - | 98.93% | 529.84% | 318 |
| 4 | 23, 18, 17, 10 | P4 | P4: 2.46e-01 (9.9e-03) | 2.68e-01 (1.2e-02) | - | 99.99% | 267.78% | 245 |
| 5 | 14, 15, 12, 10 | P4 | P4: 1.19e-01 (5.9e-03) | 1.29e-01 (7.6e-03) | - | 66.95% | 133.90% | 192 |
| 6 | 15, 10, 12, 10 | P4 | P4: 6.04e-02 (3.7e-03) | 6.72e-02 (5.7e-03) | - | 33.48% | 66.95% | 191 |
| 7 | 10, 16, 12, 10 | P4 | P4: 2.78e-02 (2.7e-03) | 2.51e-02 (4.0e-03) | - | 16.74% | 33.48% | 217 |
| 8 | 10, 10, 13, 15 | P4 | P4: 1.91e-02 (9.5e-04) | 1.92e-02 (2.4e-03) | - | 8.24% | 16.48% | 157 |
| 9 | 10, 10, 10, 12 | P4 | P4: 6.45e-03 (1.2e-03) | 4.66e-03 (2.1e-03) | - | 4.45% | 8.90% | 184 |
| 10 | 10, 10, 10, 12 | P4 | P4: 4.23e-03 (1.2e-03) | 3.98e-03 (2.1e-03) | - | 2.12% | 4.24% | 170 |
| 11 | 19, 11, 13, 10 | none | P2: 2.45e-03 (8.3e-04) | 5.07e-03 (1.6e-03) | - | 1.76% | 3.52% | 286 |
| 12 | 22, 10, 14, 10 | none | P4: 1.05e-03 (1.7e-04) | 1.98e-04 (1.0e-03) | - | 1.15% | 2.31% | 248 |
| 13 | 11, 12, 10, 10 | none | P4: 6.85e-04 (1.0e-05) | 6.78e-04 (1.5e-03) | - | 2.15% | 4.23% | 229 |
| 14 | 10, 15, 10, 10 | none | P4: 3.22e-04 (5.8e-06) | -1.79e-03 (1.1e-03) | - | 1.28% | 2.55% | 214 |
| 15 | 13, 11, 10, 12 | P1 | P1: 1.13e-03 (3.5e-04) | 3.35e-04 (8.1e-04) | - | 0.93% | 1.86% | 210 |
| 16 | 11, 13, 13, 11 | P1 | P1: 1.24e-03 (3.9e-04) | 1.08e-03 (1.2e-03) | - | 2.28% | 4.56% | 239 |
| 17 | 12, 11, 13, 11 | none | P2: 1.09e-03 (5.6e-04) | 2.95e-03 (1.4e-03) | - | 2.05% | 4.10% | 212 |
| 18 | 10, 10, 11, 10 | none | P2: 1.03e-03 (7.8e-04) | -4.46e-04 (1.5e-03) | - | 1.58% | 3.19% | 201 |
| 19 | 13, 10, 12, 10 | none | P3: 4.47e-03 (3.4e-03) | 4.98e-03 (3.5e-03) | P1 | 6.95% | 13.03% | 225 |
| 20 | 12, 10, 27, 10 | none | P1: 5.72e-05 (7.1e-04) | -4.37e-03 (2.5e-03) | - | 2.34% | 4.78% | 418 |
| 21 | 10, 10, 13, 12 | none | P4: -2.26e-06 (2.5e-06) | -3.33e-03 (2.0e-03) | - | 2.21% | 4.52% | 238 |
| 22 | 10, 13, 11, 11 | none | P3: 7.04e-04 (1.2e-03) | 1.74e-03 (1.6e-03) | - | 2.24% | 4.48% | 214 |
| 23 | 10, 10, 10, 10 | none | P1: 4.59e-04 (3.8e-04) | 4.64e-04 (1.3e-03) | - | 0.90% | 1.81% | 202 |
| 24 | 10, 12, 11, 13 | none | P3: 8.51e-04 (8.9e-04) | 1.04e-03 (1.2e-03) | - | 1.12% | 2.23% | 244 |
| 25 | 10, 10, 10, 10 | none | P3: 1.35e-03 (1.2e-03) | 1.05e-03 (1.3e-03) | - | 0.77% | 1.54% | 203 |
| 26 | 10, 10, 10, 12 | none | P3: 2.32e-04 (9.6e-04) | -5.70e-04 (1.3e-03) | - | 2.38% | 4.85% | 203 |
| 27 | 10, 13, 10, 10 | none | P3: 1.36e-03 (6.7e-04) | 9.04e-04 (9.8e-04) | - | 1.18% | 2.37% | 201 |
| 28 | 10, 10, 12, 10 | none | P2: 7.18e-04 (6.7e-04) | 1.16e-03 (1.3e-03) | - | 1.42% | 2.85% | 200 |
| 29 | 11, 10, 14, 10 | none | P1: 5.83e-04 (4.8e-04) | -1.59e-04 (8.6e-04) | - | 3.61% | 7.23% | 202 |
| 30 | 16, 10, 11, 10 | none | P4: 1.23e-05 (5.9e-06) | -1.95e-03 (7.9e-04) | - | 0.81% | 1.63% | 190 |
| 31 | 10, 14, 14, 14 | none | P1: 1.85e-04 (2.4e-04) | -9.46e-04 (1.0e-03) | - | 2.05% | 4.09% | 224 |
| 32 | 10, 10, 13, 12 | none | P3: 3.73e-04 (9.6e-04) | -6.70e-04 (1.2e-03) | - | 1.67% | 3.33% | 215 |
| 33 | 14, 10, 15, 12 | none | P4: 4.52e-06 (1.9e-05) | -1.62e-03 (1.5e-03) | - | 0.90% | 1.82% | 236 |
| 34 | 14, 14, 10, 10 | none | P3: 1.52e-04 (1.2e-03) | 1.48e-04 (1.4e-03) | - | 2.86% | 5.73% | 204 |
| 35 | 10, 14, 11, 10 | none | P4: 5.94e-06 (2.1e-06) | -8.61e-04 (1.1e-03) | - | 1.49% | 2.98% | 217 |
| 36 | 13, 10, 11, 13 | none | P4: -2.28e-05 (1.4e-05) | -1.02e-03 (1.3e-03) | - | 1.42% | 2.82% | 206 |
| 37 | 10, 16, 10, 10 | none | P2: 4.63e-04 (8.5e-04) | -1.39e-04 (1.1e-03) | - | 0.80% | 1.59% | 238 |
| 38 | 10, 12, 12, 10 | none | P1: 2.56e-04 (5.2e-04) | -6.81e-04 (9.0e-04) | - | 2.60% | 5.19% | 192 |
| 39 | 15, 10, 10, 10 | none | P2: 1.35e-04 (7.3e-04) | -1.27e-03 (1.4e-03) | - | 1.95% | 3.90% | 172 |
| 40 | 13, 13, 10, 12 | none | P2: 5.26e-04 (5.9e-04) | 1.31e-03 (1.3e-03) | - | 1.12% | 2.26% | 198 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 1.08, 1.04, 1.08, 0.77.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1766 -> -3.592; validation 0.1754 -> best -3.107 (kept step 1450), 84 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.04414 | 0.07651 |
| 2 | -2.755 -> -3.299 | -2.881 -> -3.216 | 200-400 | 14 | 0.0605 | 0.001013 |
| 3 | -3.107 -> -3.38 | -3.126 -> -3.218 | 150-450 | 14 | 0.08572 | -0.002845 |
| 4 | -3.192 -> -3.341 | -3.241 -> -3.323 | 300-500 | 17 | 0.08528 | -0.001973 |
| 5 | -3.285 -> -3.432 | -3.339 -> -3.412 | 450-500 | 16 | 0.09216 | -0.0007396 |
| 6 | -3.538 -> -3.673 | -3.398 -> -3.471 | 250-500 | 17 | 0.09877 | -0.001172 |
| 7 | -3.478 -> -3.821 | -3.513 -> -3.576 | 50-500 | 19 | 0.08472 | -0.0003163 |
| 8 | -3.404 -> -3.829 | -3.473 -> -3.534 | 100-500 | 18 | 0.112 | -0.003554 |
| 9 | -3.579 -> -4.036 | -3.567 -> -3.596 | 0-300 | 18 | 0.1107 | -0.002807 |
| 10 | -3.602 -> -3.902 | -3.526 -> -3.609 | 100-400 | 19 | 0.1125 | -0.003831 |
| 11 | -3.539 -> -3.991 | -3.656 -> -3.721 | 0-350 | 20 | 0.1032 | -0.001005 |
| 12 | -3.605 -> -3.854 | -3.58 -> -3.612 | 0-400 | 21 | 0.09043 | -0.0009497 |
| 13 | -3.679 -> -3.897 | -3.693 -> -3.742 | 0-250 | 22 | 0.0954 | -0.0009158 |
| 14 | -3.517 -> -4.033 | -3.746 -> -3.803 | 50-200 | 24 | 0.09975 | -0.001627 |
| 15 | -3.528 -> -4.043 | -3.658 -> -3.699 | 0-150 | 21 | 0.1053 | -0.004803 |
| 16 | -3.692 -> -4.074 | -3.718 -> -3.755 | 0-400 | 20 | 0.09401 | -0.002222 |
| 17 | -3.678 -> -4.085 | -3.826 -> -3.864 | 0-500 | 22 | 0.1066 | -0.001781 |
| 18 | -3.791 -> -4.09 | -3.754 -> -3.774 | 0-100 | 22 | 0.09333 | -5.181e-05 |
| 19 | -3.783 -> -3.918 | -3.75 -> -3.75 | 0-0 | 22 | 0.1002 | 8.353e-05 |
| 20 | -3.502 -> -4.164 | -3.615 -> -3.662 | 0-150 | 21 | 0.09563 | -0.003527 |
| 21 | -3.649 -> -4.121 | -3.719 -> -3.765 | 0-500 | 21 | 0.09666 | -0.004536 |
| 22 | -3.748 -> -4.065 | -3.79 -> -3.818 | 0-450 | 21 | 0.09837 | -0.003025 |
| 23 | -3.706 -> -4.137 | -3.624 -> -3.692 | 0-500 | 22 | 0.09405 | 0.002146 |
| 24 | -3.771 -> -4.098 | -3.721 -> -3.743 | 0-100 | 22 | 0.1066 | -0.001925 |
| 25 | -3.754 -> -4.331 | -3.725 -> -3.78 | 0-200 | 21 | 0.09308 | 0.00241 |
| 26 | -3.737 -> -4.101 | -3.616 -> -3.699 | 0-400 | 22 | 0.08854 | -0.005728 |
| 27 | -3.772 -> -4.054 | -3.75 -> -3.752 | 0-50 | 22 | 0.09639 | -0.004089 |
| 28 | -3.584 -> -4.271 | -3.722 -> -3.77 | 0-50 | 22 | 0.09798 | 0.0006389 |
| 29 | -3.588 -> -4.05 | -3.635 -> -3.667 | 0-300 | 18 | 0.0859 | -0.0008268 |
| 30 | -3.689 -> -4.099 | -3.712 -> -3.76 | 0-500 | 20 | 0.09468 | -0.001382 |
| 31 | -3.719 -> -4.199 | -3.485 -> -3.586 | 0-500 | 20 | 0.0898 | -0.0001207 |
| 32 | -3.413 -> -4.144 | -3.655 -> -3.763 | 0-200 | 20 | 0.08997 | -0.001482 |
| 33 | -3.623 -> -4.132 | -3.74 -> -3.768 | 0-300 | 20 | 0.09039 | -0.002439 |
| 34 | -3.807 -> -4.372 | -3.663 -> -3.746 | 50-200 | 19 | 0.08309 | -7.043e-05 |
| 35 | -3.749 -> -4.158 | -3.733 -> -3.853 | 0-300 | 17 | 0.08784 | -0.002426 |
| 36 | -3.599 -> -4.342 | -3.63 -> -3.707 | 50-400 | 19 | 0.08881 | 0.0001476 |
| 37 | -3.722 -> -4.043 | -3.797 -> -3.883 | 50-450 | 19 | 0.09311 | -0.0001528 |
| 38 | -3.885 -> -4.355 | -3.826 -> -3.829 | 0-50 | 18 | 0.09545 | -0.003824 |
| 39 | -3.564 -> -4.062 | -3.637 -> -3.639 | 0-50 | 18 | 0.09312 | -0.002866 |
| 40 | -3.474 -> -3.983 | -3.693 -> -3.77 | 50-200 | 17 | 0.09923 | -0.004004 |

Score-matching loss: mean of |s|^2 / 2 + div s (lower is better; it has no fixed zero). S is the unweighted Sobolev term; the critic loss is MSE + beta S.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 1 | 0 | 1 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 0 | 0 | 0 | 0 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 19 | 1 | worse than the start | 1.180e-03 | 1.1e-03 | 0 | 1.02e-02 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 10 | 64 | 3.43e-04 [-5.8e-04, 1.3e-03] |
| 1 | 10 | 128 | 3.15e-04 [-6.0e-04, 1.2e-03] |
| 2 | 10 | 64 | 5.38e-04 [-2.4e-04, 1.3e-03] |
| 2 | 10 | 128 | 3.32e-04 [-4.4e-04, 1.1e-03] |
| 3 | 10 | 64 | 8.39e-04 [-1.2e-04, 1.8e-03] |
| 3 | 10 | 128 | 8.54e-04 [-1.0e-04, 1.8e-03] |
| 4 | 10 | 64 | 5.79e-06 [-2.8e-05, 4.0e-05] |
| 4 | 10 | 128 | 6.13e-06 [-2.8e-05, 4.0e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


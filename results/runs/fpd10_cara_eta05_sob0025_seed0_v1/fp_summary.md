# Damped simultaneous fictitious play (cara, 10 players, eta = 0.5, Sobolev critic beta = 0.025)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic constant Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (2048 fresh games, 500 steps) and frozen during the search. Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 20, 21, 20, 20, 20, 23, 20, 20, 20 | P1, P2, P10 | P1: 1.69e-02 (2.9e-03) | 4.00e-02 (5.3e-03) | - | 100.00% | 640.00% | 46.59% | 46.75% | 22.85% | 2033 |
| 2 | 13, 13, 10, 10, 11, 13, 14, 11, 10, 10 | P10 | P10: 7.03e-03 (1.0e-03) | 1.51e-02 (4.0e-03) | - | 100.00% | 417.61% | 30.31% | 30.27% | 15.29% | 236 |
| 3 | 13, 14, 12, 11, 15, 11, 11, 10, 10, 10 | P9 | P9: 2.37e-03 (7.9e-04) | 8.68e-03 (3.4e-03) | - | 100.00% | 208.80% | 19.76% | 19.59% | 10.96% | 224 |
| 4 | 10, 10, 10, 11, 11, 14, 21, 10, 10, 10 | P8 | P8: 1.90e-03 (5.9e-04) | 4.66e-03 (2.5e-03) | - | 67.16% | 211.93% | 13.11% | 12.95% | 6.80% | 308 |
| 5 | 10, 12, 12, 10, 18, 11, 10, 10, 10, 10 | none | P1: 1.00e-03 (1.1e-03) | 1.44e-03 (2.1e-03) | - | 55.79% | 113.01% | 8.73% | 8.50% | 4.90% | 308 |
| 6 | 12, 14, 12, 12, 13, 13, 10, 10, 10, 10 | none | P2: 9.45e-04 (7.3e-04) | 3.91e-03 (1.7e-03) | - | 50.64% | 101.29% | 5.82% | 5.67% | 3.14% | 284 |
| 7 | 10, 11, 10, 12, 10, 10, 10, 10, 10, 10 | none | P3: 1.29e-03 (6.2e-04) | 2.04e-03 (1.4e-03) | - | 25.32% | 50.64% | 3.89% | 3.82% | 2.31% | 280 |
| 8 | 10, 10, 10, 13, 11, 13, 10, 10, 10, 10 | none | P2: 3.93e-04 (4.5e-04) | 1.30e-03 (1.1e-03) | - | 12.66% | 25.32% | 2.76% | 2.64% | 1.70% | 311 |
| 9 | 10, 14, 12, 10, 10, 11, 10, 10, 10, 10 | none | P5: 2.86e-04 (1.5e-04) | -4.15e-04 (8.4e-04) | - | 6.33% | 12.66% | 1.96% | 1.85% | 1.29% | 339 |
| 10 | 10, 10, 10, 10, 10, 12, 10, 10, 10, 10 | none | P1: 5.90e-04 (4.0e-04) | 4.81e-04 (7.9e-04) | - | 5.31% | 11.21% | 1.41% | 1.30% | 0.91% | 341 |
| 11 | 10, 14, 13, 10, 13, 10, 10, 10, 10, 10 | none | P6: 2.70e-04 (2.3e-04) | 3.30e-04 (5.7e-04) | - | 2.72% | 5.58% | 1.02% | 0.93% | 0.77% | 401 |
| 12 | 10, 11, 10, 11, 13, 11, 10, 10, 10, 10 | none | P3: 9.81e-05 (1.7e-04) | -2.45e-04 (4.6e-04) | - | 3.15% | 6.49% | 0.76% | 0.66% | 0.55% | 417 |
| 13 | 10, 10, 11, 10, 11, 10, 10, 10, 10, 10 | none | P5: 1.28e-04 (1.1e-04) | 3.26e-05 (4.3e-04) | - | 1.04% | 2.10% | 0.59% | 0.47% | 0.47% | 412 |
| 14 | 14, 11, 11, 12, 14, 11, 10, 10, 10, 10 | none | P2: 1.83e-04 (2.2e-04) | 5.64e-04 (4.1e-04) | - | 1.50% | 3.00% | 0.43% | 0.34% | 0.30% | 503 |
| 15 | 12, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P6: 3.42e-05 (1.2e-04) | -3.83e-04 (3.3e-04) | - | 0.67% | 1.34% | 0.37% | 0.24% | 0.39% | 389 |
| 16 | 14, 10, 13, 10, 10, 13, 10, 10, 10, 10 | none | P3: 1.48e-04 (5.3e-07) | 3.25e-04 (3.3e-04) | - | 0.94% | 1.89% | 0.32% | 0.17% | 0.38% | 445 |
| 17 | 14, 10, 10, 14, 10, 13, 10, 10, 10, 10 | none | P3: 5.06e-05 (8.3e-07) | -2.25e-04 (2.0e-04) | - | 0.36% | 0.72% | 0.34% | 0.12% | 0.39% | 449 |
| 18 | 14, 14, 18, 12, 15, 10, 10, 10, 10, 10 | none | P3: 1.26e-04 (7.7e-05) | -4.34e-04 (2.1e-04) | - | 0.53% | 1.06% | 0.28% | 0.09% | 0.26% | 535 |
| 19 | 10, 10, 11, 10, 10, 11, 10, 10, 10, 10 | none | P1: 3.99e-04 (2.6e-04) | 4.72e-04 (4.3e-04) | - | 0.53% | 1.06% | 0.21% | 0.06% | 0.29% | 415 |
| 20 | 10, 10, 10, 13, 20, 10, 10, 10, 10, 10 | none | P1: 2.04e-04 (1.7e-04) | 1.73e-04 (2.6e-04) | - | 0.55% | 1.09% | 0.23% | 0.05% | 0.32% | 587 |
| 21 | 10, 11, 10, 10, 10, 14, 10, 10, 10, 10 | none | P3: 2.29e-04 (2.5e-04) | 2.44e-04 (4.3e-04) | - | 0.36% | 0.72% | 0.30% | 0.03% | 0.47% | 474 |
| 22 | 13, 10, 10, 10, 11, 10, 10, 10, 10, 10 | none | P2: 1.39e-04 (2.2e-04) | 4.39e-05 (3.5e-04) | - | 0.51% | 1.01% | 0.31% | 0.02% | 0.45% | 430 |
| 23 | 13, 16, 13, 10, 11, 10, 10, 10, 10, 10 | none | P2: 1.87e-04 (9.1e-05) | -6.10e-04 (4.8e-04) | - | 1.08% | 2.19% | 0.19% | 0.02% | 0.29% | 538 |
| 24 | 10, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P3: 1.87e-04 (1.7e-04) | 2.71e-04 (2.9e-04) | - | 0.58% | 1.15% | 0.20% | 0.01% | 0.28% | 403 |
| 25 | 11, 13, 15, 10, 10, 10, 10, 10, 10, 10 | none | P4: 8.22e-05 (1.2e-04) | 3.18e-05 (3.0e-04) | - | 0.49% | 0.99% | 0.17% | 0.01% | 0.20% | 496 |
| 26 | 10, 12, 11, 10, 10, 10, 10, 10, 10, 10 | none | P6: 2.57e-04 (1.6e-04) | 3.01e-04 (2.4e-04) | - | 0.37% | 0.73% | 0.23% | 0.01% | 0.30% | 429 |
| 27 | 10, 10, 16, 10, 10, 10, 10, 10, 10, 10 | none | P6: 8.01e-05 (8.4e-05) | -1.53e-04 (2.0e-04) | - | 0.13% | 0.26% | 0.25% | 0.00% | 0.28% | 502 |
| 28 | 10, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P4: 9.12e-05 (1.1e-04) | -5.33e-05 (1.9e-04) | - | 0.33% | 0.65% | 0.25% | 0.00% | 0.27% | 416 |
| 29 | 15, 10, 14, 10, 10, 10, 10, 10, 10, 10 | none | P3: 2.33e-04 (1.9e-04) | 4.47e-04 (3.2e-04) | - | 0.25% | 0.50% | 0.26% | 0.00% | 0.29% | 512 |
| 30 | 10, 10, 12, 10, 11, 10, 10, 10, 10, 10 | none | P4: 9.41e-05 (1.0e-04) | 3.37e-05 (3.0e-04) | - | 0.52% | 1.04% | 0.36% | 0.00% | 0.49% | 427 |
| 31 | 10, 18, 13, 10, 14, 12, 10, 10, 10, 10 | none | P1: 2.46e-04 (2.5e-04) | 2.26e-04 (3.5e-04) | - | 0.62% | 1.24% | 0.29% | 0.00% | 0.29% | 555 |
| 32 | 13, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P1: 2.21e-04 (9.9e-05) | 2.35e-04 (1.6e-04) | - | 0.28% | 0.57% | 0.34% | 0.00% | 0.41% | 416 |
| 33 | 14, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P6: 5.31e-05 (5.0e-07) | -1.39e-04 (1.7e-04) | - | 0.18% | 0.37% | 0.33% | 0.00% | 0.32% | 413 |
| 34 | 19, 10, 10, 14, 11, 11, 10, 10, 10, 10 | none | P3: 5.86e-05 (1.1e-04) | -2.89e-04 (2.1e-04) | - | 0.15% | 0.30% | 0.26% | 0.00% | 0.21% | 596 |
| 35 | 10, 10, 10, 11, 10, 11, 10, 10, 10, 10 | none | P2: 1.61e-04 (6.3e-07) | 1.44e-04 (1.4e-04) | - | 0.19% | 0.38% | 0.25% | 0.00% | 0.25% | 435 |
| 36 | 14, 12, 10, 14, 12, 12, 10, 10, 10, 10 | none | P3: 5.51e-05 (1.2e-04) | -3.08e-04 (2.3e-04) | - | 0.14% | 0.27% | 0.21% | 0.00% | 0.19% | 493 |
| 37 | 10, 13, 11, 10, 13, 11, 10, 10, 10, 10 | none | P5: 5.49e-05 (1.1e-04) | -2.23e-04 (2.2e-04) | - | 0.31% | 0.61% | 0.16% | 0.00% | 0.15% | 447 |
| 38 | 10, 10, 10, 13, 10, 10, 10, 10, 10, 10 | none | P2: 1.31e-04 (2.9e-07) | -1.11e-04 (2.4e-04) | - | 0.54% | 1.08% | 0.10% | 0.00% | 0.08% | 470 |
| 39 | 10, 10, 10, 11, 10, 10, 10, 10, 10, 10 | none | P2: 1.07e-04 (1.0e-04) | 1.97e-04 (1.9e-04) | - | 0.25% | 0.50% | 0.14% | 0.00% | 0.21% | 427 |
| 40 | 10, 10, 10, 11, 11, 11, 10, 10, 10, 10 | none | P4: 7.25e-05 (5.6e-07) | -1.12e-04 (2.4e-04) | - | 0.53% | 1.06% | 0.14% | 0.00% | 0.17% | 427 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.2714 -> -20.22, 151 s.

| Round | Score refit loss, first -> last (mean over players) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | 0.01166 | 5.825e-05 |
| 2 | -16.85 -> -22.64 | 19 | 0.00991 | 0.0001836 |
| 3 | -16.4 -> -22.85 | 19 | 0.01304 | 0.0003071 |
| 4 | -15.8 -> -23.1 | 20 | 0.01119 | 0.0001026 |
| 5 | -15.53 -> -23.28 | 21 | 0.01175 | 0.0001012 |
| 6 | -15.35 -> -23.91 | 21 | 0.01232 | -2.591e-05 |
| 7 | -14.86 -> -24.04 | 22 | 0.0123 | -6.364e-05 |
| 8 | -14.61 -> -24.27 | 24 | 0.01182 | 7.593e-05 |
| 9 | -14.53 -> -24.69 | 23 | 0.01162 | 0.0001026 |
| 10 | -14.68 -> -25.53 | 22 | 0.01166 | -0.0001065 |
| 11 | -14.47 -> -25.61 | 24 | 0.01246 | -7.935e-05 |
| 12 | -14.29 -> -27.73 | 25 | 0.01142 | -1.309e-06 |
| 13 | -13.67 -> -27.24 | 26 | 0.01109 | 2.266e-05 |
| 14 | -13.58 -> -27.81 | 26 | 0.01281 | -8.871e-06 |
| 15 | -14.13 -> -29.32 | 27 | 0.01176 | -0.0001352 |
| 16 | -13.14 -> -29.94 | 25 | 0.01071 | -1.304e-05 |
| 17 | -13.82 -> -30.33 | 24 | 0.01082 | -0.0002151 |
| 18 | -12.64 -> -30.82 | 25 | 0.01189 | 5.702e-05 |
| 19 | -12.3 -> -32.22 | 26 | 0.01142 | -2.899e-05 |
| 20 | -13.57 -> -32.53 | 26 | 0.01133 | -1.882e-05 |
| 21 | -12.22 -> -35.33 | 32 | 0.01136 | -8.328e-05 |
| 22 | -10.6 -> -34.03 | 26 | 0.01183 | 4.245e-05 |
| 23 | -11.7 -> -36.72 | 28 | 0.01206 | -0.0001023 |
| 24 | -10.87 -> -41.83 | 27 | 0.01222 | -3.163e-05 |
| 25 | -11.28 -> -38.96 | 25 | 0.01145 | -3.544e-05 |
| 26 | -10.34 -> -41.71 | 26 | 0.01181 | -1.893e-05 |
| 27 | -12.45 -> -41.02 | 26 | 0.0124 | 9.864e-06 |
| 28 | -8.425 -> -43.57 | 28 | 0.01233 | -7.224e-05 |
| 29 | -7.68 -> -43.29 | 27 | 0.01142 | -2.757e-05 |
| 30 | -8.469 -> -47.26 | 28 | 0.01087 | -1.226e-05 |
| 31 | -8.678 -> -48.64 | 27 | 0.01091 | 1.634e-05 |
| 32 | -6.672 -> -49.46 | 28 | 0.01212 | -5.915e-05 |
| 33 | -7.175 -> -49.68 | 28 | 0.01046 | -5.201e-05 |
| 34 | -6.92 -> -51.37 | 28 | 0.01201 | 4.949e-05 |
| 35 | -6.249 -> -53.85 | 28 | 0.01171 | 4.834e-06 |
| 36 | -5.702 -> -57.72 | 28 | 0.01203 | -1.961e-05 |
| 37 | -4.111 -> -54.26 | 26 | 0.01149 | -5.366e-05 |
| 38 | -5.377 -> -55.15 | 26 | 0.01194 | -0.0001007 |
| 39 | -5.282 -> -56.85 | 28 | 0.01131 | -3.083e-05 |
| 40 | -4.521 -> -60.85 | 27 | 0.01041 | -6.862e-05 |

Score-matching loss: mean of |s|^2 / 2 + div s (lower is better; it has no fixed zero). S is the unweighted Sobolev term; the critic loss is MSE + beta S.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 0 | 0 | 0 | 0 |
| 5 | 40 | 0 | 0 | 0 | 0 |
| 6 | 40 | 0 | 0 | 0 | 0 |
| 7 | 40 | 0 | 0 | 0 | 0 |
| 8 | 40 | 0 | 0 | 0 | 0 |
| 9 | 40 | 0 | 0 | 0 | 0 |
| 10 | 40 | 0 | 0 | 0 | 0 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final accuracy on held-out Nash-law states (24000 games, 64 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.14% | 100.0% |
| simultaneous_previous_round | 0.15% | 100.0% |
| simultaneous_last_best_responses | 0.17% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.19% | 0.0% | 0.19% | 0.0% | 0.18% | 0.0% |
| 2 | 0.8118 | 0.05% | 0.0% | 0.11% | 0.0% | 0.05% | 0.0% |
| 3 | 0.6441 | 0.05% | 0.0% | 0.04% | 0.0% | 0.13% | 0.0% |
| 4 | 0.4724 | 0.06% | 0.0% | 0.13% | 0.0% | 0.04% | 0.0% |
| 5 | 0.2968 | 0.04% | 0.0% | 0.14% | 0.0% | 0.11% | 0.0% |
| 6 | 0.1171 | 0.78% | 0.0% | 0.40% | 0.0% | 1.27% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.14% | 100.0% |
| simultaneous_previous_round | 0.14% | 100.0% |
| simultaneous_last_best_responses | 0.17% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.19% | 0.0% | 0.19% | 0.0% | 0.18% | 0.0% |
| 2 | 0.8118 | 0.05% | 0.0% | 0.11% | 0.0% | 0.05% | 0.0% |
| 3 | 0.6441 | 0.05% | 0.0% | 0.04% | 0.0% | 0.13% | 0.0% |
| 4 | 0.4724 | 0.06% | 0.0% | 0.13% | 0.0% | 0.04% | 0.0% |
| 5 | 0.2968 | 0.04% | 0.0% | 0.14% | 0.0% | 0.11% | 0.0% |
| 6 | 0.1171 | 0.78% | 0.0% | 0.40% | 0.0% | 1.27% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | 2.95e-06 [-5.0e-05, 5.5e-05] |
| 1 | 14 | 128 | 2.81e-06 [-5.0e-05, 5.5e-05] |
| 2 | 10 | 64 | -7.22e-05 [-1.5e-04, 4.0e-06] |
| 2 | 10 | 128 | -7.06e-05 [-1.5e-04, 5.6e-06] |
| 3 | 10 | 64 | 7.29e-05 [-9.8e-05, 2.4e-04] |
| 3 | 10 | 128 | 6.77e-05 [-1.0e-04, 2.4e-04] |
| 4 | 10 | 64 | -1.97e-06 [-3.7e-05, 3.3e-05] |
| 4 | 10 | 128 | -2.07e-06 [-3.7e-05, 3.3e-05] |
| 5 | 10 | 64 | -9.55e-05 [-1.5e-04, -3.7e-05] |
| 5 | 10 | 128 | -9.40e-05 [-1.5e-04, -3.6e-05] |
| 6 | 11 | 64 | -2.13e-05 [-1.4e-04, 9.8e-05] |
| 6 | 11 | 128 | -2.37e-05 [-1.4e-04, 9.6e-05] |
| 7 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 7 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


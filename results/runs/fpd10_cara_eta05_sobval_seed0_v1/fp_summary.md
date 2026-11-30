# Damped simultaneous fictitious play (cara, 10 players, eta = 0.5, Sobolev critic beta = 0.025, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic constant Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: Sobolev, beta = 0.025: MSE + beta x the residual Sobolev term in physical coordinates in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 20, 21, 20, 20, 20, 23, 20, 20, 20 | P1, P2, P10 | P1: 1.75e-02 (2.9e-03) | 4.06e-02 (5.3e-03) | - | 100.00% | 640.00% | 46.80% | 46.75% | 23.21% | 1605 |
| 2 | 13, 15, 10, 10, 11, 13, 14, 11, 10, 10 | P10 | P10: 6.93e-03 (1.0e-03) | 1.63e-02 (4.0e-03) | - | 100.00% | 417.72% | 30.41% | 30.27% | 15.29% | 177 |
| 3 | 13, 12, 13, 11, 13, 10, 10, 10, 10, 10 | P9 | P9: 2.41e-03 (7.8e-04) | 8.64e-03 (3.4e-03) | - | 100.00% | 208.86% | 19.85% | 19.59% | 10.94% | 187 |
| 4 | 10, 10, 18, 11, 11, 14, 22, 10, 10, 10 | P8 | P8: 1.90e-03 (5.9e-04) | 3.80e-03 (2.5e-03) | - | 66.16% | 211.27% | 13.20% | 12.95% | 6.87% | 288 |
| 5 | 10, 12, 15, 10, 12, 10, 10, 10, 10, 10 | none | P1: 1.16e-03 (1.1e-03) | 2.27e-03 (2.1e-03) | - | 55.90% | 114.51% | 8.80% | 8.50% | 4.90% | 253 |
| 6 | 11, 13, 10, 12, 12, 13, 10, 10, 10, 10 | none | P2: 8.65e-04 (7.4e-04) | 3.42e-03 (1.7e-03) | - | 51.21% | 102.43% | 5.80% | 5.67% | 3.05% | 257 |
| 7 | 10, 11, 10, 12, 15, 10, 10, 10, 10, 10 | none | P3: 1.58e-03 (5.9e-04) | 2.88e-03 (1.4e-03) | - | 25.61% | 51.21% | 4.00% | 3.82% | 2.39% | 297 |
| 8 | 10, 10, 11, 13, 15, 15, 10, 10, 10, 10 | none | P5: 4.11e-04 (2.7e-04) | 5.47e-04 (1.1e-03) | - | 12.80% | 25.61% | 2.84% | 2.64% | 1.74% | 323 |
| 9 | 10, 14, 11, 10, 13, 14, 10, 10, 10, 10 | none | P6: 3.09e-04 (3.7e-04) | -2.49e-04 (8.6e-04) | - | 6.40% | 12.80% | 1.99% | 1.85% | 1.18% | 336 |
| 10 | 10, 11, 10, 10, 12, 10, 10, 10, 10, 10 | none | P1: 8.50e-04 (4.6e-04) | 8.08e-04 (7.8e-04) | - | 4.52% | 9.46% | 1.44% | 1.30% | 0.93% | 322 |
| 11 | 10, 15, 12, 10, 10, 10, 10, 10, 10, 10 | none | P1: 2.96e-04 (2.9e-04) | 7.55e-05 (5.7e-04) | - | 2.66% | 5.45% | 1.07% | 0.93% | 0.73% | 394 |
| 12 | 10, 10, 14, 11, 11, 11, 10, 10, 10, 10 | none | P1: 1.89e-04 (2.5e-04) | 2.24e-06 (4.8e-04) | - | 2.99% | 6.16% | 0.82% | 0.66% | 0.61% | 385 |
| 13 | 10, 10, 12, 10, 11, 10, 10, 10, 10, 10 | none | P3: 2.26e-04 (2.3e-04) | -4.31e-04 (4.8e-04) | - | 1.22% | 2.46% | 0.60% | 0.47% | 0.43% | 392 |
| 14 | 10, 11, 11, 12, 14, 10, 10, 10, 10, 10 | none | P3: 2.66e-04 (1.2e-04) | 1.22e-04 (3.3e-04) | - | 1.68% | 3.39% | 0.47% | 0.34% | 0.39% | 462 |
| 15 | 10, 10, 12, 18, 10, 12, 10, 10, 10, 10 | none | P1: 1.16e-04 (9.4e-07) | -4.57e-05 (2.2e-04) | - | 1.27% | 2.56% | 0.42% | 0.24% | 0.42% | 506 |
| 16 | 10, 10, 10, 12, 10, 11, 10, 10, 10, 10 | none | P5: 1.36e-04 (1.3e-04) | -3.89e-05 (3.7e-04) | - | 0.36% | 0.71% | 0.35% | 0.17% | 0.38% | 377 |
| 17 | 10, 10, 17, 10, 10, 10, 10, 10, 10, 10 | none | P5: 1.92e-04 (6.0e-05) | 2.49e-04 (2.5e-04) | - | 0.72% | 1.45% | 0.30% | 0.12% | 0.30% | 497 |
| 18 | 12, 14, 10, 10, 10, 10, 10, 10, 10, 10 | none | P6: 9.94e-05 (4.5e-05) | 6.68e-05 (2.3e-04) | - | 0.30% | 0.60% | 0.31% | 0.09% | 0.34% | 414 |
| 19 | 10, 10, 10, 13, 10, 10, 10, 10, 10, 10 | none | P4: 1.63e-04 (6.8e-07) | -1.96e-04 (3.2e-04) | - | 0.43% | 0.86% | 0.35% | 0.06% | 0.44% | 396 |
| 20 | 10, 10, 10, 10, 11, 14, 10, 10, 10, 10 | none | P3: 9.91e-05 (1.7e-04) | -8.36e-05 (3.4e-04) | - | 0.32% | 0.64% | 0.26% | 0.05% | 0.31% | 421 |
| 21 | 13, 11, 14, 12, 11, 10, 10, 10, 10, 10 | none | P6: 4.31e-05 (1.0e-04) | -1.30e-04 (2.6e-04) | - | 0.52% | 1.05% | 0.27% | 0.03% | 0.32% | 434 |
| 22 | 10, 10, 11, 10, 10, 12, 10, 10, 10, 10 | none | P2: 1.40e-04 (2.3e-04) | 3.93e-04 (3.1e-04) | - | 0.32% | 0.65% | 0.27% | 0.02% | 0.36% | 400 |
| 23 | 10, 16, 10, 10, 10, 13, 10, 10, 10, 10 | none | P3: 1.66e-04 (6.4e-05) | 1.36e-05 (1.5e-04) | - | 0.17% | 0.34% | 0.23% | 0.02% | 0.22% | 476 |
| 24 | 11, 10, 13, 12, 12, 13, 10, 10, 10, 10 | none | P4: 1.44e-04 (4.9e-07) | 3.06e-04 (3.1e-04) | - | 0.69% | 1.37% | 0.20% | 0.01% | 0.27% | 400 |
| 25 | 11, 13, 12, 14, 10, 12, 10, 10, 10, 10 | none | P5: 1.03e-04 (6.6e-07) | -1.50e-04 (2.4e-04) | - | 0.37% | 0.75% | 0.21% | 0.01% | 0.26% | 438 |
| 26 | 12, 12, 15, 10, 10, 10, 10, 10, 10, 10 | none | P5: 1.09e-04 (3.7e-07) | -3.83e-04 (3.2e-04) | - | 0.31% | 0.62% | 0.21% | 0.01% | 0.24% | 441 |
| 27 | 10, 10, 11, 10, 10, 10, 10, 10, 10, 10 | none | P3: 4.98e-05 (1.0e-04) | -1.26e-04 (2.3e-04) | - | 0.27% | 0.54% | 0.20% | 0.00% | 0.23% | 379 |
| 28 | 11, 10, 15, 10, 10, 11, 10, 10, 10, 10 | none | P1: 2.00e-04 (6.4e-07) | -2.46e-05 (3.1e-04) | - | 0.49% | 0.98% | 0.17% | 0.00% | 0.21% | 433 |
| 29 | 10, 10, 10, 10, 10, 12, 10, 10, 10, 10 | none | P2: 8.46e-05 (9.0e-05) | -1.27e-04 (1.7e-04) | - | 0.49% | 0.99% | 0.14% | 0.00% | 0.18% | 384 |
| 30 | 10, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P5: 1.28e-04 (1.6e-04) | 3.77e-05 (2.9e-04) | - | 0.40% | 0.80% | 0.18% | 0.00% | 0.25% | 367 |
| 31 | 12, 18, 10, 10, 10, 10, 10, 10, 10, 10 | none | P2: 1.13e-04 (1.8e-04) | 1.59e-04 (3.0e-04) | - | 0.50% | 1.01% | 0.17% | 0.00% | 0.22% | 520 |
| 32 | 15, 10, 10, 13, 10, 10, 10, 10, 10, 10 | none | P3: 1.74e-04 (1.4e-04) | -1.02e-04 (3.7e-04) | - | 1.44% | 2.93% | 0.18% | 0.00% | 0.30% | 430 |
| 33 | 10, 10, 10, 12, 13, 12, 10, 10, 10, 10 | none | P1: 1.65e-04 (6.8e-07) | 1.85e-05 (1.6e-04) | - | 0.52% | 1.04% | 0.22% | 0.00% | 0.28% | 350 |
| 34 | 10, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P4: 7.35e-05 (5.7e-05) | 3.78e-05 (1.9e-04) | - | 0.49% | 0.98% | 0.22% | 0.00% | 0.24% | 325 |
| 35 | 10, 10, 10, 14, 10, 10, 10, 10, 10, 10 | none | P1: 1.56e-04 (2.7e-04) | -8.30e-06 (3.5e-04) | - | 0.65% | 1.31% | 0.09% | 0.00% | 0.16% | 381 |
| 36 | 15, 12, 12, 16, 10, 10, 10, 10, 10, 10 | none | P3: 2.11e-04 (4.7e-07) | 3.75e-04 (1.8e-04) | - | 0.25% | 0.51% | 0.08% | 0.00% | 0.12% | 427 |
| 37 | 10, 10, 10, 13, 15, 15, 10, 10, 10, 10 | none | P1: 2.76e-04 (1.5e-04) | 2.98e-04 (2.5e-04) | - | 0.19% | 0.39% | 0.16% | 0.00% | 0.27% | 442 |
| 38 | 14, 10, 11, 10, 10, 10, 10, 10, 10, 10 | none | P5: 1.38e-04 (2.0e-04) | -3.18e-04 (2.8e-04) | - | 0.60% | 1.19% | 0.17% | 0.00% | 0.25% | 419 |
| 39 | 10, 12, 10, 10, 10, 10, 10, 10, 10, 10 | none | P6: 1.59e-04 (1.1e-04) | 1.73e-05 (2.2e-04) | - | 0.52% | 1.04% | 0.13% | 0.00% | 0.15% | 362 |
| 40 | 10, 10, 10, 13, 10, 14, 10, 10, 10, 10 | none | P6: 2.44e-05 (1.2e-04) | -3.01e-04 (1.4e-04) | - | 0.56% | 1.12% | 0.11% | 0.00% | 0.13% | 397 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.2714 -> -20.22; validation 0.2728 -> best -18.02 (kept step 450), 120 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.01166 | 2.819e-05 |
| 2 | -18.02 -> -18.64 | -18 -> -18.1 | 150-450 | 20 | 0.01035 | 0.0001777 |
| 3 | -18.05 -> -18.47 | -17.88 -> -17.94 | 50-400 | 23 | 0.01298 | 0.000163 |
| 4 | -18.12 -> -18.38 | -18.22 -> -18.28 | 100-350 | 25 | 0.01135 | 1.623e-05 |
| 5 | -18.15 -> -18.62 | -18.24 -> -18.28 | 0-500 | 28 | 0.01152 | 4.288e-05 |
| 6 | -18.37 -> -18.76 | -18.25 -> -18.31 | 0-450 | 30 | 0.0127 | 0.000154 |
| 7 | -18.29 -> -18.76 | -18.19 -> -18.23 | 50-400 | 33 | 0.01276 | -5.953e-05 |
| 8 | -18.36 -> -18.67 | -18.26 -> -18.3 | 0-350 | 35 | 0.01033 | 0.0001921 |
| 9 | -18.25 -> -18.73 | -18.27 -> -18.31 | 0-350 | 37 | 0.01307 | 0.0002244 |
| 10 | -18.32 -> -18.61 | -18.29 -> -18.32 | 0-250 | 40 | 0.01164 | -7.658e-06 |
| 11 | -18.32 -> -18.88 | -18.25 -> -18.28 | 0-250 | 42 | 0.01266 | -3.572e-05 |
| 12 | -18.5 -> -18.73 | -18.37 -> -18.39 | 0-200 | 45 | 0.01141 | -6.465e-05 |
| 13 | -18.31 -> -18.76 | -18.39 -> -18.42 | 0-150 | 49 | 0.01189 | -8.302e-05 |
| 14 | -18.2 -> -18.72 | -18.38 -> -18.42 | 0-250 | 52 | 0.01272 | -1.562e-05 |
| 15 | -18.45 -> -18.72 | -18.28 -> -18.31 | 0-300 | 49 | 0.01292 | -0.0001059 |
| 16 | -18.39 -> -18.64 | -18.39 -> -18.42 | 0-200 | 48 | 0.01104 | 0.0001262 |
| 17 | -18.53 -> -18.75 | -18.4 -> -18.43 | 0-400 | 50 | 0.01168 | -8.315e-05 |
| 18 | -18.19 -> -18.81 | -18.44 -> -18.47 | 0-200 | 49 | 0.01285 | -3.49e-05 |
| 19 | -18.51 -> -18.75 | -18.4 -> -18.43 | 0-200 | 50 | 0.01145 | -0.0001124 |
| 20 | -18.36 -> -18.68 | -18.4 -> -18.43 | 0-150 | 49 | 0.01254 | -5.547e-05 |
| 21 | -18.3 -> -18.84 | -18.43 -> -18.45 | 0-250 | 53 | 0.01225 | -0.00011 |
| 22 | -18.18 -> -18.79 | -18.37 -> -18.4 | 0-150 | 50 | 0.01275 | -2.341e-05 |
| 23 | -18.31 -> -18.62 | -18.37 -> -18.39 | 0-200 | 48 | 0.01151 | -0.0001549 |
| 24 | -18.26 -> -18.76 | -18.33 -> -18.35 | 0-350 | 48 | 0.01016 | 4.288e-05 |
| 25 | -18.34 -> -18.86 | -18.41 -> -18.46 | 0-400 | 49 | 0.01115 | 8.436e-05 |
| 26 | -18.53 -> -18.94 | -18.44 -> -18.45 | 0-200 | 52 | 0.01161 | -6.157e-05 |
| 27 | -18.37 -> -18.77 | -18.39 -> -18.42 | 0-300 | 49 | 0.01254 | 4.986e-05 |
| 28 | -18.36 -> -18.77 | -18.3 -> -18.32 | 0-300 | 48 | 0.01248 | -6.151e-05 |
| 29 | -18.38 -> -18.66 | -18.38 -> -18.4 | 0-200 | 50 | 0.01154 | 4.193e-05 |
| 30 | -18.4 -> -18.77 | -18.45 -> -18.47 | 0-200 | 50 | 0.0118 | -2.932e-05 |
| 31 | -18.44 -> -18.82 | -18.39 -> -18.4 | 0-150 | 47 | 0.01194 | -1.046e-05 |
| 32 | -18.5 -> -18.8 | -18.51 -> -18.52 | 0-200 | 49 | 0.01296 | -9.685e-06 |
| 33 | -18.49 -> -18.62 | -18.42 -> -18.43 | 0-300 | 47 | 0.0109 | -4.2e-05 |
| 34 | -18.33 -> -18.7 | -18.37 -> -18.39 | 0-200 | 44 | 0.01269 | -7.871e-05 |
| 35 | -18.32 -> -18.86 | -18.28 -> -18.3 | 0-250 | 43 | 0.0111 | -6.607e-05 |
| 36 | -18.46 -> -18.78 | -18.47 -> -18.49 | 0-450 | 45 | 0.01094 | 5.772e-05 |
| 37 | -18.39 -> -18.74 | -18.31 -> -18.35 | 0-400 | 49 | 0.01218 | 0.0001152 |
| 38 | -18.33 -> -18.64 | -18.45 -> -18.47 | 0-250 | 47 | 0.01152 | -2.845e-05 |
| 39 | -18.38 -> -18.85 | -18.37 -> -18.39 | 0-150 | 48 | 0.0118 | -3.712e-05 |
| 40 | -18.45 -> -18.85 | -18.29 -> -18.32 | 0-250 | 49 | 0.01126 | -4.013e-05 |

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
| simultaneous_final | 0.11% | 100.0% |
| simultaneous_previous_round | 0.14% | 100.0% |
| simultaneous_last_best_responses | 0.13% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.09% | 0.0% | 0.15% | 0.0% | 0.05% | 0.0% |
| 2 | 0.8118 | 0.07% | 0.0% | 0.10% | 0.0% | 0.05% | 0.0% |
| 3 | 0.6441 | 0.04% | 0.0% | 0.08% | 0.0% | 0.03% | 0.0% |
| 4 | 0.4724 | 0.12% | 0.0% | 0.16% | 0.0% | 0.08% | 0.0% |
| 5 | 0.2968 | 0.20% | 0.0% | 0.19% | 0.0% | 0.22% | 0.0% |
| 6 | 0.1171 | 0.91% | 0.0% | 0.48% | 0.0% | 1.44% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.11% | 100.0% |
| simultaneous_previous_round | 0.14% | 100.0% |
| simultaneous_last_best_responses | 0.13% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.09% | 0.0% | 0.15% | 0.0% | 0.05% | 0.0% |
| 2 | 0.8118 | 0.07% | 0.0% | 0.10% | 0.0% | 0.05% | 0.0% |
| 3 | 0.6441 | 0.04% | 0.0% | 0.08% | 0.0% | 0.03% | 0.0% |
| 4 | 0.4724 | 0.12% | 0.0% | 0.16% | 0.0% | 0.08% | 0.0% |
| 5 | 0.2968 | 0.20% | 0.0% | 0.19% | 0.0% | 0.22% | 0.0% |
| 6 | 0.1171 | 0.91% | 0.0% | 0.48% | 0.0% | 1.43% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | 4.00e-05 [-4.6e-05, 1.3e-04] |
| 1 | 14 | 128 | 4.08e-05 [-4.5e-05, 1.3e-04] |
| 2 | 10 | 64 | -4.31e-05 [-1.3e-04, 4.9e-05] |
| 2 | 10 | 128 | -4.14e-05 [-1.3e-04, 5.0e-05] |
| 3 | 10 | 64 | 6.79e-05 [-9.7e-05, 2.3e-04] |
| 3 | 10 | 128 | 6.31e-05 [-1.0e-04, 2.3e-04] |
| 4 | 10 | 64 | 1.63e-05 [-2.4e-05, 5.7e-05] |
| 4 | 10 | 128 | 1.63e-05 [-2.4e-05, 5.7e-05] |
| 5 | 10 | 64 | -1.28e-04 [-2.1e-04, -4.9e-05] |
| 5 | 10 | 128 | -1.26e-04 [-2.0e-04, -4.7e-05] |
| 6 | 11 | 64 | -5.78e-06 [-1.1e-04, 9.6e-05] |
| 6 | 11 | 128 | -7.54e-06 [-1.1e-04, 9.4e-05] |
| 7 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 7 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


# Damped simultaneous fictitious play (cara, 10 players, eta = 0.5, Sobolev critic beta = 0.1, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic constant Nash (evaluation only); ideal damped scheme (exact best responses from the initial mean efforts) for comparison.

Critic: Sobolev, beta = 0.1: MSE + beta x the residual Sobolev term in physical coordinates in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-10) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Profile vs Nash | Ideal damped (eta 0.5) | Last best responses vs Nash | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 20, 20, 22, 20, 20, 20, 23, 22, 20, 20 | P1, P2, P10 | P1: 1.70e-02 (2.9e-03) | 3.98e-02 (5.3e-03) | - | 100.00% | 640.00% | 46.70% | 46.75% | 23.04% | 1532 |
| 2 | 12, 13, 10, 10, 11, 13, 14, 11, 10, 10 | P10 | P10: 7.03e-03 (1.0e-03) | 1.55e-02 (4.0e-03) | - | 100.00% | 419.67% | 30.32% | 30.27% | 15.20% | 168 |
| 3 | 12, 14, 14, 11, 15, 10, 10, 10, 10, 10 | P9 | P9: 2.37e-03 (7.9e-04) | 8.28e-03 (3.4e-03) | - | 100.00% | 209.84% | 19.73% | 19.59% | 10.85% | 191 |
| 4 | 10, 10, 14, 11, 11, 14, 22, 10, 10, 10 | P8 | P8: 1.93e-03 (5.9e-04) | 3.49e-03 (2.5e-03) | - | 67.51% | 213.35% | 13.19% | 12.95% | 7.00% | 270 |
| 5 | 11, 12, 16, 10, 19, 10, 10, 10, 10, 10 | none | P1: 1.46e-03 (1.2e-03) | 2.55e-03 (2.2e-03) | - | 52.54% | 108.86% | 8.69% | 8.50% | 4.83% | 273 |
| 6 | 10, 14, 10, 12, 12, 13, 10, 10, 10, 10 | none | P1: 7.44e-04 (8.6e-04) | 3.78e-03 (1.7e-03) | - | 51.80% | 103.61% | 5.82% | 5.67% | 3.20% | 242 |
| 7 | 12, 11, 10, 12, 10, 10, 10, 10, 10, 10 | none | P3: 1.04e-03 (5.9e-04) | 2.34e-03 (1.4e-03) | - | 25.90% | 51.80% | 4.00% | 3.82% | 2.47% | 237 |
| 8 | 10, 10, 12, 13, 11, 15, 10, 10, 10, 10 | none | P9: 2.93e-04 (6.9e-05) | 7.14e-04 (1.1e-03) | - | 12.95% | 25.90% | 2.89% | 2.64% | 1.82% | 291 |
| 9 | 10, 14, 11, 10, 10, 14, 10, 10, 10, 10 | none | P6: 3.24e-04 (3.5e-04) | -1.63e-04 (9.0e-04) | - | 6.48% | 12.95% | 2.02% | 1.85% | 1.24% | 305 |
| 10 | 10, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P1: 6.90e-04 (4.2e-04) | 4.75e-04 (7.8e-04) | - | 4.92% | 10.35% | 1.45% | 1.30% | 0.92% | 273 |
| 11 | 10, 15, 12, 10, 13, 10, 10, 10, 10, 10 | none | P1: 4.79e-04 (3.1e-04) | 5.29e-04 (5.7e-04) | - | 2.61% | 5.36% | 1.07% | 0.93% | 0.72% | 354 |
| 12 | 10, 10, 14, 12, 13, 11, 10, 10, 10, 10 | none | P1: 3.47e-04 (2.7e-04) | 3.10e-04 (5.2e-04) | - | 2.87% | 5.91% | 0.81% | 0.66% | 0.57% | 374 |
| 13 | 10, 10, 11, 10, 10, 11, 10, 10, 10, 10 | none | P5: 2.32e-04 (9.9e-07) | -1.66e-04 (4.5e-04) | - | 1.88% | 3.84% | 0.60% | 0.47% | 0.39% | 434 |
| 14 | 10, 11, 12, 10, 10, 10, 10, 10, 10, 10 | none | P1: 4.51e-05 (1.1e-04) | -6.15e-05 (2.9e-04) | - | 1.26% | 2.52% | 0.48% | 0.34% | 0.39% | 503 |
| 15 | 17, 11, 12, 10, 10, 11, 10, 10, 10, 10 | none | P6: 1.42e-05 (1.8e-04) | -2.11e-04 (3.4e-04) | - | 1.43% | 2.89% | 0.38% | 0.24% | 0.36% | 595 |
| 16 | 15, 10, 10, 10, 15, 11, 10, 10, 10, 10 | none | P2: 4.94e-04 (3.0e-04) | 5.42e-04 (4.1e-04) | - | 0.42% | 0.85% | 0.32% | 0.17% | 0.34% | 556 |
| 17 | 13, 10, 17, 15, 10, 12, 10, 10, 10, 10 | none | P5: 7.18e-05 (6.0e-05) | -2.50e-04 (2.7e-04) | - | 0.70% | 1.40% | 0.28% | 0.12% | 0.27% | 590 |
| 18 | 14, 13, 10, 12, 10, 12, 10, 10, 10, 10 | none | P3: 7.15e-05 (7.7e-05) | -2.61e-04 (2.2e-04) | - | 0.35% | 0.70% | 0.23% | 0.09% | 0.22% | 520 |
| 19 | 10, 10, 10, 10, 10, 11, 10, 10, 10, 10 | none | P2: 3.20e-04 (7.6e-05) | 6.18e-04 (2.7e-04) | - | 0.42% | 0.83% | 0.21% | 0.06% | 0.27% | 475 |
| 20 | 15, 10, 10, 13, 11, 10, 10, 10, 10, 10 | none | P2: 1.32e-04 (1.3e-04) | 4.99e-05 (1.8e-04) | - | 0.26% | 0.52% | 0.23% | 0.05% | 0.26% | 539 |
| 21 | 10, 11, 14, 10, 11, 10, 10, 10, 10, 10 | none | P2: 6.43e-05 (1.8e-04) | -1.51e-04 (3.2e-04) | - | 0.25% | 0.50% | 0.19% | 0.03% | 0.28% | 518 |
| 22 | 10, 10, 11, 10, 10, 11, 10, 10, 10, 10 | none | P6: 2.11e-04 (7.1e-05) | 6.41e-04 (2.7e-04) | - | 0.85% | 1.72% | 0.11% | 0.02% | 0.20% | 460 |
| 23 | 11, 15, 10, 12, 10, 13, 10, 10, 10, 10 | none | P2: 1.17e-04 (7.8e-05) | -5.98e-04 (3.3e-04) | - | 0.19% | 0.39% | 0.14% | 0.02% | 0.23% | 546 |
| 24 | 10, 10, 13, 13, 10, 10, 10, 10, 10, 10 | none | P1: 1.81e-04 (1.2e-04) | 1.65e-04 (2.0e-04) | - | 0.47% | 0.93% | 0.14% | 0.01% | 0.21% | 510 |
| 25 | 12, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P5: 9.25e-05 (1.7e-04) | 5.50e-05 (2.9e-04) | - | 0.29% | 0.58% | 0.13% | 0.01% | 0.15% | 426 |
| 26 | 14, 10, 11, 10, 12, 10, 10, 10, 10, 10 | none | P5: 2.43e-05 (8.5e-05) | -3.60e-04 (2.7e-04) | - | 0.26% | 0.51% | 0.17% | 0.01% | 0.25% | 404 |
| 27 | 10, 10, 10, 11, 10, 10, 10, 10, 10, 10 | none | P6: 1.15e-04 (1.3e-04) | -9.02e-05 (2.8e-04) | - | 0.47% | 0.93% | 0.23% | 0.00% | 0.31% | 357 |
| 28 | 10, 14, 10, 13, 14, 15, 10, 10, 10, 10 | none | P3: 2.79e-05 (1.6e-07) | -3.92e-04 (1.9e-04) | - | 0.31% | 0.61% | 0.24% | 0.00% | 0.28% | 434 |
| 29 | 10, 10, 10, 10, 12, 10, 10, 10, 10, 10 | none | P5: 7.13e-05 (1.3e-04) | -3.37e-04 (2.8e-04) | - | 0.39% | 0.77% | 0.26% | 0.00% | 0.30% | 366 |
| 30 | 14, 10, 11, 10, 10, 10, 10, 10, 10, 10 | none | P1: 4.51e-05 (1.4e-04) | -1.97e-04 (1.6e-04) | - | 0.27% | 0.54% | 0.22% | 0.00% | 0.18% | 374 |
| 31 | 10, 10, 13, 10, 13, 10, 10, 10, 10, 10 | none | P3: 1.65e-04 (4.0e-07) | 2.70e-04 (2.2e-04) | - | 0.84% | 1.69% | 0.17% | 0.00% | 0.19% | 387 |
| 32 | 10, 15, 11, 12, 12, 13, 10, 10, 10, 10 | none | P5: 9.87e-05 (1.0e-04) | 3.26e-05 (1.6e-04) | - | 0.44% | 0.88% | 0.16% | 0.00% | 0.16% | 390 |
| 33 | 14, 14, 10, 10, 10, 12, 10, 10, 10, 10 | none | P5: 7.67e-05 (1.1e-04) | -1.99e-05 (2.2e-04) | - | 0.28% | 0.56% | 0.12% | 0.00% | 0.15% | 398 |
| 34 | 18, 10, 11, 10, 14, 10, 10, 10, 10, 10 | none | P3: 5.53e-05 (1.3e-04) | 1.94e-04 (2.6e-04) | - | 0.21% | 0.41% | 0.17% | 0.00% | 0.27% | 457 |
| 35 | 10, 10, 10, 10, 10, 11, 10, 10, 10, 10 | none | P3: 9.22e-05 (1.1e-04) | -4.21e-05 (3.2e-04) | - | 0.29% | 0.58% | 0.19% | 0.00% | 0.25% | 432 |
| 36 | 14, 12, 10, 10, 10, 11, 10, 10, 10, 10 | none | P3: 2.66e-05 (1.1e-04) | -3.53e-04 (2.4e-04) | - | 0.31% | 0.63% | 0.14% | 0.00% | 0.14% | 444 |
| 37 | 10, 13, 11, 14, 13, 10, 10, 10, 10, 10 | none | P3: 1.43e-04 (1.3e-04) | 3.40e-04 (2.7e-04) | - | 0.10% | 0.21% | 0.12% | 0.00% | 0.12% | 463 |
| 38 | 10, 10, 10, 11, 14, 13, 10, 10, 10, 10 | none | P7: -0.00e+00 (0.0e+00) | -4.42e-04 (2.2e-04) | - | 0.16% | 0.31% | 0.11% | 0.00% | 0.11% | 474 |
| 39 | 10, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P6: 1.40e-04 (8.0e-05) | 2.75e-04 (2.4e-04) | - | 0.23% | 0.45% | 0.18% | 0.00% | 0.26% | 417 |
| 40 | 10, 10, 10, 10, 10, 14, 10, 10, 10, 10 | none | P3: 2.12e-04 (1.4e-04) | 3.51e-04 (2.6e-04) | - | 0.56% | 1.12% | 0.18% | 0.00% | 0.19% | 516 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.2714 -> -20.22; validation 0.2728 -> best -18.02 (kept step 450), 122 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.01138 | -3.587e-06 |
| 2 | -18.02 -> -18.64 | -18 -> -18.1 | 150-450 | 22 | 0.00994 | 2.317e-05 |
| 3 | -18.05 -> -18.47 | -17.88 -> -17.94 | 50-400 | 27 | 0.01193 | 0.0001405 |
| 4 | -18.11 -> -18.38 | -18.22 -> -18.27 | 100-350 | 24 | 0.01116 | -7.356e-05 |
| 5 | -18.15 -> -18.62 | -18.25 -> -18.28 | 0-500 | 26 | 0.01153 | 0.0001879 |
| 6 | -18.36 -> -18.76 | -18.25 -> -18.31 | 0-450 | 30 | 0.01156 | -0.0001398 |
| 7 | -18.28 -> -18.76 | -18.19 -> -18.23 | 0-400 | 32 | 0.01141 | -4.373e-06 |
| 8 | -18.37 -> -18.67 | -18.26 -> -18.3 | 0-350 | 34 | 0.0109 | 9.265e-05 |
| 9 | -18.25 -> -18.73 | -18.27 -> -18.31 | 0-350 | 36 | 0.01277 | 0.0002327 |
| 10 | -18.32 -> -18.61 | -18.29 -> -18.32 | 0-200 | 39 | 0.01138 | -4.845e-06 |
| 11 | -18.31 -> -18.88 | -18.25 -> -18.28 | 0-250 | 40 | 0.0125 | -3.818e-05 |
| 12 | -18.5 -> -18.73 | -18.37 -> -18.39 | 0-200 | 46 | 0.01199 | -8.269e-05 |
| 13 | -18.3 -> -18.77 | -18.39 -> -18.42 | 0-300 | 58 | 0.01111 | -8.825e-05 |
| 14 | -18.19 -> -18.72 | -18.38 -> -18.41 | 0-250 | 69 | 0.01252 | -2.652e-05 |
| 15 | -18.45 -> -18.73 | -18.28 -> -18.31 | 0-300 | 66 | 0.01252 | -6.506e-05 |
| 16 | -18.39 -> -18.65 | -18.39 -> -18.42 | 0-200 | 66 | 0.01191 | 5.427e-05 |
| 17 | -18.53 -> -18.75 | -18.4 -> -18.43 | 0-400 | 65 | 0.01199 | -6.374e-05 |
| 18 | -18.19 -> -18.81 | -18.44 -> -18.47 | 0-200 | 63 | 0.01188 | 2.973e-05 |
| 19 | -18.51 -> -18.76 | -18.4 -> -18.43 | 100-200 | 70 | 0.01104 | -5.935e-05 |
| 20 | -18.35 -> -18.69 | -18.41 -> -18.43 | 0-150 | 67 | 0.01277 | -5.721e-05 |
| 21 | -18.3 -> -18.84 | -18.42 -> -18.45 | 0-250 | 62 | 0.01325 | -0.0001441 |
| 22 | -18.17 -> -18.79 | -18.36 -> -18.39 | 0-250 | 65 | 0.01205 | 4.957e-05 |
| 23 | -18.31 -> -18.61 | -18.36 -> -18.38 | 0-300 | 64 | 0.01102 | 4.217e-05 |
| 24 | -18.27 -> -18.77 | -18.32 -> -18.34 | 0-350 | 67 | 0.0115 | -7.048e-05 |
| 25 | -18.35 -> -18.86 | -18.41 -> -18.45 | 50-200 | 68 | 0.01159 | 6.536e-05 |
| 26 | -18.53 -> -18.94 | -18.43 -> -18.45 | 0-200 | 50 | 0.01137 | 1.311e-05 |
| 27 | -18.36 -> -18.77 | -18.39 -> -18.42 | 0-300 | 51 | 0.0115 | -9.194e-05 |
| 28 | -18.36 -> -18.77 | -18.29 -> -18.31 | 0-300 | 52 | 0.01106 | 4.288e-06 |
| 29 | -18.37 -> -18.67 | -18.38 -> -18.4 | 0-200 | 47 | 0.01143 | -4.745e-05 |
| 30 | -18.39 -> -18.77 | -18.45 -> -18.48 | 0-150 | 47 | 0.01111 | 3.498e-05 |
| 31 | -18.43 -> -18.82 | -18.4 -> -18.41 | 0-150 | 51 | 0.01169 | 6.761e-05 |
| 32 | -18.5 -> -18.81 | -18.51 -> -18.52 | 0-200 | 46 | 0.01146 | -2.335e-05 |
| 33 | -18.5 -> -18.62 | -18.42 -> -18.43 | 0-300 | 47 | 0.01145 | -8.193e-05 |
| 34 | -18.33 -> -18.7 | -18.38 -> -18.4 | 0-200 | 47 | 0.01232 | 9.074e-05 |
| 35 | -18.32 -> -18.86 | -18.28 -> -18.3 | 0-50 | 64 | 0.01181 | -2.302e-06 |
| 36 | -18.46 -> -18.78 | -18.48 -> -18.49 | 0-450 | 65 | 0.01051 | -8.234e-06 |
| 37 | -18.4 -> -18.74 | -18.33 -> -18.36 | 0-200 | 56 | 0.01187 | 5.966e-06 |
| 38 | -18.34 -> -18.64 | -18.45 -> -18.47 | 0-250 | 62 | 0.01145 | -6.042e-05 |
| 39 | -18.38 -> -18.85 | -18.38 -> -18.39 | 0-200 | 59 | 0.01204 | 3.367e-06 |
| 40 | -18.46 -> -18.85 | -18.29 -> -18.32 | 0-250 | 63 | 0.01131 | -8.064e-05 |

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
| simultaneous_final | 0.18% | 100.0% |
| simultaneous_previous_round | 0.18% | 100.0% |
| simultaneous_last_best_responses | 0.20% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.21% | 0.0% | 0.23% | 0.0% | 0.20% | 0.0% |
| 2 | 0.8118 | 0.09% | 0.0% | 0.13% | 0.0% | 0.06% | 0.0% |
| 3 | 0.6441 | 0.08% | 0.0% | 0.09% | 0.0% | 0.07% | 0.0% |
| 4 | 0.4724 | 0.04% | 0.0% | 0.09% | 0.0% | 0.09% | 0.0% |
| 5 | 0.2968 | 0.36% | 0.0% | 0.26% | 0.0% | 0.46% | 0.0% |
| 6 | 0.1171 | 0.90% | 0.0% | 0.46% | 0.0% | 1.42% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| simultaneous_final | 0.18% | 100.0% |
| simultaneous_previous_round | 0.18% | 100.0% |
| simultaneous_last_best_responses | 0.19% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort exactly zero.

| Player | Nash effort | simultaneous_final | zero | simultaneous_previous_round | zero | simultaneous_last_best_responses | zero |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.21% | 0.0% | 0.23% | 0.0% | 0.20% | 0.0% |
| 2 | 0.8118 | 0.09% | 0.0% | 0.13% | 0.0% | 0.06% | 0.0% |
| 3 | 0.6441 | 0.08% | 0.0% | 0.09% | 0.0% | 0.07% | 0.0% |
| 4 | 0.4724 | 0.04% | 0.0% | 0.08% | 0.0% | 0.09% | 0.0% |
| 5 | 0.2968 | 0.36% | 0.0% | 0.26% | 0.0% | 0.46% | 0.0% |
| 6 | 0.1171 | 0.89% | 0.0% | 0.46% | 0.0% | 1.41% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | -7.33e-06 [-8.2e-05, 6.7e-05] |
| 1 | 14 | 128 | -7.50e-06 [-8.2e-05, 6.7e-05] |
| 2 | 10 | 64 | -8.05e-06 [-9.8e-05, 8.2e-05] |
| 2 | 10 | 128 | -6.90e-06 [-9.7e-05, 8.3e-05] |
| 3 | 10 | 64 | 1.99e-05 [-1.6e-04, 2.0e-04] |
| 3 | 10 | 128 | 1.44e-05 [-1.7e-04, 2.0e-04] |
| 4 | 10 | 64 | 4.14e-06 [3.9e-06, 4.4e-06] |
| 4 | 10 | 128 | 4.22e-06 [4.0e-06, 4.4e-06] |
| 5 | 10 | 64 | -4.12e-05 [-1.4e-04, 5.6e-05] |
| 5 | 10 | 128 | -3.91e-05 [-1.4e-04, 5.8e-05] |
| 6 | 11 | 64 | -3.59e-05 [-1.6e-04, 8.3e-05] |
| 6 | 11 | 128 | -3.81e-05 [-1.6e-04, 8.1e-05] |
| 7 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 7 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


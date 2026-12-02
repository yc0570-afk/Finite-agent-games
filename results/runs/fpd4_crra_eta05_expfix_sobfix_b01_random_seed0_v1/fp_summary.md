# Damped simultaneous fictitious play (crra, 4 players, eta = 0.5, exp actors, label weight 0.03, one-sided near-zero, random start, Sobolev critic beta = 0.1, log coordinates, validated score)

Mode **formal**, seed 0, status **complete**, 40 completed rounds of 40.

Damped simultaneous fictitious play, eta = 0.5: in every round each player computes a converged best response against the damped mixture profile of the previous round, frozen (round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted ensemble of the initial actor and the best responses; members below weight 0.0001 dropped, the rest renormalized). The search starts from the player's previous best response; the gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test. 40 rounds.

Actor: spending-rate actor, exponential drift; exponential output q = exp(min(f, log 50)) > 0 (never exactly zero), labels log(clip(q*, 0.0001, 50)), inactive at effort <= 0.001, start at initial action 0.8 (as the latent actors); one-sided near-zero label term: rows with effort target <= 0.001 only penalise f above log(native quantity at effort 0.001); label-term weight 0.03; random start: the last layer at PyTorch's default random initialization and no constant (q = exp(N) near 1; drawn from the seed), instead of the constant start above. Benchmark: finite-difference Nash, compared afterwards with scripts.fp_fd_compare.

Critic: Sobolev, beta = 0.1: MSE + beta x the residual Sobolev term in log-wealth coordinates (derivatives in z = log x, the log-coordinate score) in every critic fit of the training, with a frozen score per player (implicit score matching, width 64): pretrained on the initial profile (8192 games, 5000 Adam steps of 1024 time-state pairs), refitted at the start of every later search to the profile (search start, frozen rivals) (8192 fresh games, 500 steps) and frozen during the search; every score fit keeps the network with the lowest score-matching loss on 2048 independent games (16384 time-state pairs, checked every 50 steps and before the first). Gains, acceptance tests and evaluations use no critic; final probes use fresh value-only critics (the same yardstick for every beta).

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its mixture and C its new best response: the undamped best-response residual in cost, i.e. its exploitability of the previous profile (gap games). Sum of gains = the sum over players: an estimate of the exploitability of the previous profile, a lower one because a search is not an exact best response; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J|). Policy change = RMS change of the player's damped mixture in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor states, relative: the step an undamped scheme would take; the mixture moves by 0.5 of it.

## Rounds

| Round | Search rounds (players 1-4) | Significant gains | Largest gain (SE) | Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual | Seconds |
|---:|---|---|---|---:|---|---:|---:|---:|
| 1 | 52, 44, 24, 20 | P1, P2, P3, P4 | P3: 1.92e+00 (3.7e-02) | 3.73e+00 (4.3e-02) | - | 99.46% | 3610.53% | 1563 |
| 2 | 26, 52, 25, 15 | P1, P2, P3, P4 | P3: 5.59e-01 (1.8e-02) | 1.38e+00 (2.3e-02) | - | 97.43% | 768.31% | 640 |
| 3 | 44, 35, 57, 27 | P1, P2, P3 | P4: 2.29e-01 (7.1e-03) | 5.09e-01 (1.5e-02) | P4 | 94.43% | 370.93% | 736 |
| 4 | 18, 19, 11, 11 | P1, P2, P3 | P4: 9.62e-02 (5.7e-03) | 2.22e-01 (1.1e-02) | P4 (fresh critic) | 87.63% | 185.46% | 606 |
| 5 | 14, 18, 12, 11 | P1, P3, P4 | P4: 4.74e-02 (2.7e-03) | 9.60e-02 (7.7e-03) | - | 51.41% | 102.82% | 235 |
| 6 | 14, 31, 25, 10 | P1, P4 | P4: 2.02e-02 (2.7e-03) | 4.63e-02 (8.0e-03) | - | 30.13% | 73.37% | 471 |
| 7 | 25, 16, 28, 17 | P4 | P4: 9.86e-03 (1.9e-03) | 2.54e-02 (6.0e-03) | - | 18.58% | 38.50% | 405 |
| 8 | 13, 16, 10, 15 | P4 | P4: 8.16e-03 (3.8e-04) | 1.49e-02 (4.3e-03) | - | 11.61% | 24.03% | 298 |
| 9 | 13, 17, 33, 13 | P4 | P3: 4.21e-03 (2.2e-03) | 8.83e-03 (3.2e-03) | - | 7.13% | 14.59% | 555 |
| 10 | 16, 22, 11, 10 | none | P4: 9.10e-04 (1.2e-03) | -1.42e-03 (3.0e-03) | - | 3.32% | 6.61% | 412 |
| 11 | 10, 12, 20, 10 | none | P1: 1.38e-03 (7.3e-04) | 2.43e-03 (2.1e-03) | - | 3.00% | 6.09% | 398 |
| 12 | 13, 19, 12, 10 | none | P2: 8.02e-04 (1.5e-03) | -4.44e-04 (2.2e-03) | - | 4.49% | 8.98% | 393 |
| 13 | 15, 10, 26, 11 | none | P3: 1.07e-03 (1.3e-03) | 2.91e-03 (1.9e-03) | - | 4.11% | 8.15% | 527 |
| 14 | 10, 13, 11, 15 | none | P4: 1.44e-04 (4.2e-06) | -1.14e-03 (1.8e-03) | - | 2.74% | 5.50% | 355 |
| 15 | 13, 13, 10, 10 | none | P3: 2.72e-03 (1.6e-03) | 4.36e-03 (2.0e-03) | - | 2.10% | 4.20% | 308 |
| 16 | 10, 11, 14, 18 | none | P1: 4.85e-04 (5.4e-04) | -5.63e-04 (1.6e-03) | - | 2.71% | 5.37% | 390 |
| 17 | 10, 13, 10, 13 | none | P3: 7.28e-04 (9.7e-04) | 4.13e-04 (1.7e-03) | - | 1.77% | 3.54% | 313 |
| 18 | 12, 12, 24, 10 | none | P4: 6.94e-05 (6.8e-05) | -2.65e-04 (1.7e-03) | - | 2.00% | 3.99% | 487 |
| 19 | 14, 10, 17, 10 | none | P1: 5.34e-04 (6.4e-04) | -1.18e-03 (1.6e-03) | - | 2.64% | 5.36% | 370 |
| 20 | 11, 10, 11, 12 | none | P2: 9.35e-04 (8.3e-04) | 1.57e-03 (1.5e-03) | - | 1.79% | 3.55% | 279 |
| 21 | 12, 10, 13, 10 | none | P3: 1.44e-03 (1.7e-03) | 1.01e-03 (1.9e-03) | - | 2.07% | 4.15% | 303 |
| 22 | 10, 10, 15, 11 | none | P2: 9.63e-04 (6.3e-04) | 5.48e-04 (1.3e-03) | - | 2.25% | 4.51% | 347 |
| 23 | 10, 11, 20, 11 | none | P2: 9.62e-04 (7.1e-04) | 1.56e-03 (1.4e-03) | - | 1.86% | 3.76% | 421 |
| 24 | 10, 10, 13, 15 | none | P3: 9.45e-04 (9.9e-04) | 8.15e-04 (1.5e-03) | - | 1.11% | 2.20% | 335 |
| 25 | 10, 11, 10, 10 | none | P3: 1.12e-03 (9.1e-04) | 1.71e-03 (1.3e-03) | - | 1.26% | 2.50% | 269 |
| 26 | 10, 10, 10, 13 | none | P1: 3.43e-04 (6.6e-04) | -1.14e-04 (1.4e-03) | - | 1.26% | 2.52% | 301 |
| 27 | 10, 13, 10, 12 | none | P1: 1.49e-04 (4.5e-04) | -1.44e-03 (1.0e-03) | - | 1.88% | 3.80% | 307 |
| 28 | 11, 14, 13, 11 | none | P1: 4.65e-04 (7.5e-04) | -5.55e-04 (1.6e-03) | - | 1.20% | 2.40% | 336 |
| 29 | 12, 17, 14, 12 | none | P4: 1.71e-05 (1.7e-05) | -1.88e-03 (1.6e-03) | - | 1.13% | 2.28% | 377 |
| 30 | 12, 10, 13, 10 | none | P3: 1.03e-03 (9.6e-04) | 7.02e-04 (1.3e-03) | - | 1.86% | 3.72% | 304 |
| 31 | 12, 10, 12, 26 | none | P2: 3.54e-04 (8.6e-04) | -5.73e-05 (1.4e-03) | - | 1.34% | 2.68% | 510 |
| 32 | 10, 10, 10, 11 | none | P3: 1.81e-03 (1.6e-03) | 3.94e-03 (1.8e-03) | - | 1.33% | 2.63% | 270 |
| 33 | 10, 13, 10, 10 | none | P1: 8.81e-04 (8.4e-04) | 5.82e-05 (1.5e-03) | - | 1.55% | 3.06% | 299 |
| 34 | 10, 10, 10, 10 | none | P2: 6.37e-04 (9.0e-04) | 4.16e-05 (1.4e-03) | - | 1.21% | 2.41% | 267 |
| 35 | 14, 15, 10, 10 | none | P3: 1.24e-03 (1.1e-03) | -2.97e-04 (1.6e-03) | - | 1.33% | 2.62% | 330 |
| 36 | 10, 10, 10, 10 | none | P1: 3.76e-04 (6.5e-04) | -1.46e-03 (1.4e-03) | - | 1.78% | 3.56% | 265 |
| 37 | 11, 10, 10, 10 | none | P2: 9.73e-04 (4.7e-04) | 1.01e-03 (1.1e-03) | - | 0.87% | 1.76% | 264 |
| 38 | 10, 21, 14, 11 | none | P1: 1.53e-04 (3.9e-04) | -9.78e-04 (1.2e-03) | - | 1.27% | 2.52% | 426 |
| 39 | 11, 11, 19, 15 | none | P3: 4.85e-04 (5.9e-04) | 1.72e-04 (1.2e-03) | - | 1.09% | 2.17% | 400 |
| 40 | 14, 10, 16, 10 | none | P3: 7.87e-04 (1.1e-03) | 5.97e-04 (1.3e-03) | - | 2.28% | 4.55% | 344 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Mixture members per player after the last round: 13, 13, 13, 13.

Initial mean efforts on the monitor states: 3.05, 1.85, 3.74, 0.371.

## Sobolev critic: scores and critic losses

Score pretraining on the initial profile: 8192 games (262144 time-state pairs), 5000 steps, loss 0.1848 -> -4.074; validation 0.184 -> best -3.45 (kept step 2650), 105 s.

| Round | Score refit loss, first -> last (mean over players) | Validation loss, start -> kept (mean) | Kept step (min-max) | Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |
|---:|---|---|---|---:|---:|---:|
| 1 | - (the pretrained score) | - | - | - | 0.4603 | 0.7455 |
| 2 | -2.041 -> -3.61 | -2.322 -> -3.536 | 300-500 | 14 | 0.2297 | 0.4766 |
| 3 | -3.021 -> -3.671 | -3.157 -> -3.438 | 100-500 | 15 | 0.1171 | 0.1953 |
| 4 | -3.244 -> -3.545 | -3.314 -> -3.462 | 250-500 | 18 | 0.1451 | 0.1952 |
| 5 | -3.305 -> -3.482 | -3.312 -> -3.42 | 250-500 | 17 | 0.116 | 0.103 |
| 6 | -3.449 -> -3.622 | -3.314 -> -3.4 | 350-500 | 19 | 0.1053 | 0.06433 |
| 7 | -3.401 -> -3.773 | -3.419 -> -3.517 | 150-500 | 20 | 0.1179 | 0.08831 |
| 8 | -3.392 -> -3.787 | -3.478 -> -3.511 | 150-500 | 21 | 0.09897 | 0.02002 |
| 9 | -3.578 -> -4 | -3.568 -> -3.588 | 0-150 | 22 | 0.09382 | 0.01657 |
| 10 | -3.551 -> -3.859 | -3.484 -> -3.54 | 0-400 | 23 | 0.08652 | 0.02151 |
| 11 | -3.518 -> -3.976 | -3.631 -> -3.693 | 200-400 | 24 | 0.1019 | 0.03497 |
| 12 | -3.595 -> -3.86 | -3.541 -> -3.628 | 0-400 | 26 | 0.1061 | 0.006923 |
| 13 | -3.726 -> -3.869 | -3.695 -> -3.778 | 0-500 | 27 | 0.07835 | 0.004329 |
| 14 | -3.511 -> -4.126 | -3.754 -> -3.768 | 0-400 | 27 | 0.09706 | 0.003516 |
| 15 | -3.476 -> -4.037 | -3.673 -> -3.682 | 0-400 | 26 | 0.0906 | 0.003088 |
| 16 | -3.765 -> -4.163 | -3.69 -> -3.74 | 0-450 | 26 | 0.09898 | 0.001824 |
| 17 | -3.746 -> -4.143 | -3.762 -> -3.861 | 0-500 | 27 | 0.08735 | 0.00438 |
| 18 | -3.857 -> -4.021 | -3.79 -> -3.81 | 0-50 | 27 | 0.1047 | 0.003547 |
| 19 | -3.746 -> -4.051 | -3.686 -> -3.716 | 0-400 | 26 | 0.1024 | 0.004269 |
| 20 | -3.639 -> -4.27 | -3.576 -> -3.643 | 50-250 | 25 | 0.09783 | 0.002531 |
| 21 | -3.588 -> -4.073 | -3.743 -> -3.811 | 0-150 | 25 | 0.0947 | 0.006944 |
| 22 | -3.698 -> -4.047 | -3.783 -> -3.845 | 0-250 | 25 | 0.09236 | 0.001741 |
| 23 | -3.731 -> -4.133 | -3.623 -> -3.691 | 100-400 | 25 | 0.1068 | 0.004041 |
| 24 | -3.757 -> -4.208 | -3.635 -> -3.682 | 0-400 | 26 | 0.1025 | 0.002329 |
| 25 | -3.803 -> -4.277 | -3.676 -> -3.831 | 50-250 | 26 | 0.1133 | 0.0002232 |
| 26 | -3.786 -> -4.097 | -3.656 -> -3.698 | 50-450 | 25 | 0.09092 | 0.006082 |
| 27 | -3.725 -> -4.242 | -3.778 -> -3.867 | 100-450 | 25 | 0.1031 | 0.004004 |
| 28 | -3.581 -> -4.379 | -3.689 -> -3.787 | 0-100 | 24 | 0.09628 | -0.004823 |
| 29 | -3.595 -> -4.128 | -3.699 -> -3.758 | 50-500 | 24 | 0.08815 | -0.004748 |
| 30 | -3.624 -> -4.158 | -3.758 -> -3.875 | 50-300 | 25 | 0.09824 | 0.004482 |
| 31 | -3.717 -> -4.198 | -3.546 -> -3.684 | 100-500 | 25 | 0.09666 | 0.00155 |
| 32 | -3.586 -> -4.179 | -3.687 -> -3.821 | 50-200 | 25 | 0.1022 | 0.008918 |
| 33 | -3.591 -> -4.248 | -3.653 -> -3.783 | 0-450 | 26 | 0.1094 | -0.002038 |
| 34 | -3.665 -> -4.44 | -3.66 -> -3.734 | 50-100 | 26 | 0.09566 | 5.467e-06 |
| 35 | -3.87 -> -4.106 | -3.733 -> -3.747 | 0-50 | 30 | 0.09318 | -0.003199 |
| 36 | -3.606 -> -4.432 | -3.773 -> -3.815 | 0-100 | 26 | 0.09274 | -0.002411 |
| 37 | -3.567 -> -3.978 | -3.761 -> -3.941 | 50-500 | 26 | 0.08523 | -0.001919 |
| 38 | -3.879 -> -4.197 | -3.822 -> -3.825 | 0-100 | 26 | 0.09854 | -0.0004193 |
| 39 | -3.579 -> -4.287 | -3.508 -> -3.563 | 0-350 | 26 | 0.08483 | 0.002206 |
| 40 | -3.692 -> -4.16 | -3.806 -> -3.875 | 0-350 | 25 | 0.0996 | 0.0006251 |

Score-matching loss: mean of |s|^2 / 2 + div s (lower is better; it has no fixed zero). S is the unweighted Sobolev term; the critic loss is MSE + beta S.

## Exp actors, one-sided near-zero rule: actor fit in the last inner round of each search

Per player (P1, P2, ...): effort-fit RMSE on rows with effort target > tolerance (positive) and on near-zero rows; share of near-zero rows; share of all rows whose positive target was labelled at the label floor; share of all rows that are near-zero but fitted above the one-sided threshold.

| Round | Positive-row RMSE | Near-zero-row RMSE | Near-zero share | Positive rows at label floor | Near-zero rows above threshold |
|---:|---|---|---|---|---|
| 1 | 0.0545 / 0.0331 / 1.5604 / 5.9727 | 0.0086 / 0.0061 / 0.0387 / 0.0142 | 0.459 / 0.884 / 0.669 / 0.971 | 6.1e-05 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.108 / 0.116 / 0.247 / 0.181 |
| 2 | 0.0455 / 0.0262 / 3.2256 / 6.3251 | 0.0111 / 0.0049 / 0.0774 / 0.0010 | 0.245 / 0.754 / 0.441 / 0.955 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.068 / 0.125 / 0.215 / 0.055 |
| 3 | 0.0323 / 0.0269 / 0.2383 / 3.0289 | 0.0082 / 0.0060 / 0.0920 / 0.0075 | 0.089 / 0.499 / 0.335 / 0.967 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.039 / 0.152 / 0.151 / 0.128 |
| 4 | 0.0294 / 0.0256 / 0.2911 / 0.8141 | 0.0370 / 0.0128 / 0.0348 / 0.0221 | 0.025 / 0.252 / 0.258 / 0.917 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.019 / 0.118 / 0.145 / 0.259 |
| 5 | 0.0339 / 0.0233 / 0.2033 / 0.0361 | 0.1133 / 0.0222 / 0.0462 / 0.0012 | 0.011 / 0.089 / 0.146 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.011 / 0.062 / 0.117 / 0.036 |
| 6 | 0.0255 / 0.0217 / 0.2053 / 0.0283 | 0.0842 / 0.0279 / 0.0320 / 0.0008 | 0.003 / 0.072 / 0.125 / 0.989 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.003 / 0.042 / 0.078 / 0.042 |
| 7 | 0.0174 / 0.0183 / 0.0374 / 0.0269 | 0.0767 / 0.0205 / 0.0053 / 0.0005 | 0.000 / 0.058 / 0.087 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.043 / 0.048 / 0.023 |
| 8 | 0.0157 / 0.0159 / 0.0253 / 0.0117 | - / 0.0123 / 0.0352 / 0.0005 | 0.000 / 0.058 / 0.104 / 0.989 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.043 / 0.055 / 0.037 |
| 9 | 0.0126 / 0.0129 / 0.0258 / 0.0077 | 0.1869 / 0.0033 / 0.0225 / 0.0004 | 0.000 / 0.071 / 0.101 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.040 / 0.048 / 0.018 |
| 10 | 0.0115 / 0.0132 / 0.0206 / 0.0025 | 0.0791 / 0.0033 / 0.0343 / 0.0001 | 0.000 / 0.066 / 0.103 / 0.999 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.039 / 0.040 / 0.003 |
| 11 | 0.0131 / 0.0148 / 0.0178 / 0.0079 | 0.0509 / 0.0033 / 0.0099 / 0.0003 | 0.002 / 0.080 / 0.104 / 0.989 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.002 / 0.045 / 0.041 / 0.011 |
| 12 | 0.0131 / 0.0102 / 0.0207 / 0.0088 | - / 0.0030 / 0.0031 / 0.0002 | 0.000 / 0.081 / 0.128 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.031 / 0.038 / 0.009 |
| 13 | 0.0117 / 0.0100 / 0.0447 / 0.0231 | 0.0766 / 0.0030 / 0.0035 / 0.0004 | 0.001 / 0.071 / 0.119 / 0.985 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.001 / 0.031 / 0.041 / 0.013 |
| 14 | 0.0107 / 0.0110 / 0.0152 / 0.0227 | - / 0.0028 / 0.0032 / 0.0004 | 0.000 / 0.067 / 0.143 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.037 / 0.044 / 0.009 |
| 15 | 0.0100 / 0.0093 / 0.0127 / 0.0161 | - / 0.0024 / 0.0032 / 0.0002 | 0.000 / 0.061 / 0.128 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.023 / 0.042 / 0.009 |
| 16 | 0.0100 / 0.0098 / 0.0185 / 0.0245 | 0.0864 / 0.0021 / 0.0274 / 0.0001 | 0.000 / 0.075 / 0.114 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.026 / 0.034 / 0.001 |
| 17 | 0.0154 / 0.0104 / 0.0152 / 0.0106 | - / 0.0029 / 0.0036 / 0.0001 | 0.000 / 0.085 / 0.120 / 1.000 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.031 / 0.045 / 0.003 |
| 18 | 0.0166 / 0.0099 / 0.0308 / 0.0237 | - / 0.0019 / 0.0046 / 0.0008 | 0.000 / 0.098 / 0.119 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.031 / 0.038 / 0.006 |
| 19 | 0.0119 / 0.0090 / 0.0117 / 0.0094 | - / 0.0022 / 0.0019 / 0.0003 | 0.000 / 0.081 / 0.122 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.037 / 0.036 / 0.009 |
| 20 | 0.0104 / 0.0085 / 0.0121 / 0.0146 | - / 0.0022 / 0.0039 / 0.0003 | 0.000 / 0.081 / 0.129 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.028 / 0.042 / 0.005 |
| 21 | 0.0075 / 0.0082 / 0.0166 / 0.0068 | - / 0.0024 / 0.0028 / 0.0002 | 0.000 / 0.073 / 0.115 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.025 / 0.032 / 0.006 |
| 22 | 0.0089 / 0.0129 / 0.0162 / 0.7121 | - / 0.0031 / 0.0259 / 0.0010 | 0.000 / 0.089 / 0.119 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.028 / 0.037 / 0.002 |
| 23 | 0.0104 / 0.0080 / 0.0106 / 0.0122 | - / 0.0020 / 0.0023 / 0.0003 | 0.000 / 0.084 / 0.100 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.026 / 0.037 / 0.008 |
| 24 | 0.0113 / 0.0120 / 0.0115 / 0.0115 | - / 0.0057 / 0.0026 / 0.0004 | 0.000 / 0.094 / 0.142 / 0.992 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.033 / 0.045 / 0.010 |
| 25 | 0.0078 / 0.0081 / 0.0133 / 0.0063 | 0.0700 / 0.0016 / 0.0020 / 0.0002 | 0.000 / 0.104 / 0.116 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.035 / 0.032 / 0.005 |
| 26 | 0.0140 / 0.0101 / 0.0194 / 0.0117 | 0.0533 / 0.0019 / 0.0026 / 0.0001 | 0.002 / 0.099 / 0.113 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.002 / 0.033 / 0.031 / 0.006 |
| 27 | 0.0113 / 0.0084 / 0.0102 / 0.0210 | - / 0.0017 / 0.0018 / 0.0004 | 0.000 / 0.094 / 0.109 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.019 / 0.025 / 0.008 |
| 28 | 0.0092 / 0.0100 / 0.0098 / 0.0047 | - / 0.0024 / 0.0054 / 0.0004 | 0.000 / 0.076 / 0.107 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.027 / 0.036 / 0.006 |
| 29 | 0.0116 / 0.0083 / 0.0099 / 0.0183 | - / 0.0019 / 0.0023 / 0.0002 | 0.000 / 0.072 / 0.113 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.023 / 0.031 / 0.004 |
| 30 | 0.0184 / 0.0076 / 0.0105 / 0.0084 | - / 0.0015 / 0.0017 / 0.0003 | 0.000 / 0.115 / 0.113 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.034 / 0.022 / 0.011 |
| 31 | 0.0146 / 0.0084 / 0.0125 / 0.0127 | - / 0.0017 / 0.0032 / 0.0003 | 0.000 / 0.094 / 0.139 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.023 / 0.040 / 0.006 |
| 32 | 0.0088 / 0.0089 / 0.0097 / 0.0092 | - / 0.0019 / 0.0017 / 0.0003 | 0.000 / 0.090 / 0.129 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.027 / 0.030 / 0.013 |
| 33 | 0.0210 / 0.0091 / 0.0091 / 0.0128 | - / 0.0073 / 0.0024 / 0.0004 | 0.000 / 0.098 / 0.100 / 0.993 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.032 / 0.028 / 0.017 |
| 34 | 0.0104 / 0.0127 / 0.0094 / 0.0093 | - / 0.0058 / 0.0040 / 0.0003 | 0.000 / 0.087 / 0.132 / 0.994 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.024 / 0.033 / 0.007 |
| 35 | 0.0081 / 0.0085 / 0.0101 / 0.0118 | - / 0.0023 / 0.0017 / 0.0004 | 0.000 / 0.076 / 0.107 / 0.991 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.024 / 0.029 / 0.009 |
| 36 | 0.0083 / 0.0074 / 0.0084 / 0.0068 | - / 0.0017 / 0.0022 / 0.0002 | 0.000 / 0.112 / 0.109 / 0.998 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.031 / 0.029 / 0.005 |
| 37 | 0.0093 / 0.0078 / 0.0088 / 0.0136 | - / 0.0030 / 0.0018 / 0.0003 | 0.000 / 0.087 / 0.103 / 0.997 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.023 / 0.018 / 0.007 |
| 38 | 0.0099 / 0.0091 / 0.0094 / 0.0140 | - / 0.0013 / 0.0018 / 0.0003 | 0.000 / 0.081 / 0.126 / 0.996 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.019 / 0.042 / 0.013 |
| 39 | 0.0064 / 0.0063 / 0.0099 / 0.0078 | - / 0.0018 / 0.0015 / 0.0004 | 0.000 / 0.078 / 0.118 / 0.993 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.027 / 0.032 / 0.010 |
| 40 | 0.0076 / 0.0077 / 0.0093 / 0.0085 | - / 0.0036 / 0.0016 / 0.0001 | 0.000 / 0.097 / 0.113 / 0.999 | 0.0e+00 / 0.0e+00 / 0.0e+00 / 0.0e+00 | 0.000 / 0.028 / 0.026 / 0.002 |

(4 players per cell, in player order.)

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 0 |
| 2 | 40 | 0 | 0 | 0 | 0 |
| 3 | 40 | 0 | 0 | 0 | 0 |
| 4 | 40 | 2 | 0 | 2 | 1 |

| Round | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | Largest game increase |
|---:|---:|---|---:|---:|---:|---:|
| 3 | 4 | worse than the start | 2.478e-03 | 1.7e-03 | 0 | 2.86e-01 |
| 4 | 4 | worse than the start | 6.681e-03 | 1.9e-03 | 0 | 6.42e-01 |

A rejected search is undone; the player's previous best response is mixed in again (the acceptance test compares each search with its own start).

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 13 | 64 | 4.39e-04 [-4.8e-04, 1.4e-03] |
| 1 | 13 | 128 | 2.10e-04 [-7.2e-04, 1.1e-03] |
| 2 | 10 | 64 | -5.15e-04 [-1.5e-03, 4.6e-04] |
| 2 | 10 | 128 | -5.17e-04 [-1.5e-03, 4.4e-04] |
| 3 | 10 | 64 | 1.47e-03 [2.7e-04, 2.7e-03] |
| 3 | 10 | 128 | 1.37e-03 [1.6e-04, 2.6e-03] |
| 4 | 10 | 64 | 2.07e-05 [-3.2e-05, 7.3e-05] |
| 4 | 10 | 128 | 2.59e-05 [-2.8e-05, 8.0e-05] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.

No analytic Nash exists for this model: compare the saved run with the FD reference using `python -m scripts.fp_fd_compare` (final profile, previous round and every round).


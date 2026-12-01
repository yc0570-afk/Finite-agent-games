# Alternating fictitious play (linear, 10 players)

Mode **formal**, seed 0, status **complete**, 20 completed rounds of at most 20.

Alternating deep fictitious play (as in the DFP notebook): in every round the players take turns; each computes a converged best response against the latest policies of the others (frozen during its turn, players updated earlier in the round included) and its policy is replaced at once. Nothing is averaged: the output is the latest profile. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the average scheme. At most 20 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic Tullock Nash (evaluation only); ideal alternating scheme (exact best responses from the initial mean efforts) for comparison.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain = J(S) - J(C) for the player whose turn it is, S its policy before the turn and C the search result, against the same rivals; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of that player's policy during its turn on the monitor states, relative.

## Rounds

| Round | Search rounds (players in turn) | Significant gains | Largest gain (SE) | Rejected (start kept) | Largest policy change | Profile vs Nash | Ideal alternating | Seconds |
|---:|---|---|---|---|---:|---:|---:|---:|
| 1 | 20, 20, 20, 20, 20, 24, 20, 20, 20, 20 | P1 | P1: 2.83e-02 (4.3e-03) | - | 97.77% | 38.32% | 38.22% | 1605 |
| 2 | 14, 14, 15, 16, 11, 20, 14, 15, 19, 15 | none | P2: 6.31e-03 (2.8e-03) | - | 283.10% | 22.36% | 22.33% | 1088 |
| 3 | 10, 14, 14, 15, 16, 15, 10, 10, 10, 10 | none | P3: 2.46e-03 (2.2e-03) | - | 86.19% | 17.35% | 17.65% | 884 |
| 4 | 13, 12, 14, 15, 14, 15, 10, 10, 10, 10 | none | P5: 2.30e-03 (1.7e-03) | - | 35.16% | 10.69% | 10.69% | 887 |
| 5 | 12, 14, 14, 13, 12, 14, 17, 10, 10, 10 | none | P6: 1.84e-03 (1.3e-03) | - | 50.62% | 5.58% | 5.72% | 910 |
| 6 | 10, 12, 11, 13, 10, 16, 11, 10, 10, 10 | none | P7: 1.86e-03 (1.0e-03) | - | 51.06% | 3.21% | 3.18% | 840 |
| 7 | 10, 13, 14, 17, 16, 10, 14, 10, 10, 10 | none | P2: 4.22e-04 (3.9e-04) | - | 26.56% | 1.79% | 1.89% | 907 |
| 8 | 10, 10, 10, 12, 10, 11, 12, 10, 10, 10 | none | P2: 8.93e-04 (5.3e-04) | - | 9.79% | 1.04% | 1.13% | 781 |
| 9 | 10, 10, 10, 13, 10, 11, 10, 10, 10, 10 | none | P4: 6.90e-04 (3.2e-04) | - | 2.19% | 0.72% | 0.64% | 783 |
| 10 | 11, 13, 13, 10, 10, 12, 10, 10, 10, 10 | none | P7: 4.13e-04 (1.2e-04) | - | 2.63% | 0.52% | 0.35% | 820 |
| 11 | 18, 13, 10, 10, 10, 11, 14, 10, 10, 10 | none | P5: 1.33e-04 (2.1e-04) | - | 2.27% | 0.31% | 0.20% | 858 |
| 12 | 12, 10, 14, 12, 13, 14, 10, 10, 10, 10 | none | P3: 4.87e-04 (3.7e-04) | - | 2.20% | 0.31% | 0.12% | 808 |
| 13 | 16, 14, 10, 17, 10, 10, 10, 10, 10, 10 | none | P1: 3.32e-04 (2.4e-04) | - | 0.81% | 0.18% | 0.07% | 790 |
| 14 | 10, 10, 10, 10, 10, 10, 10, 10, 10, 10 | none | P4: 1.24e-04 (1.2e-04) | - | 1.60% | 0.20% | 0.04% | 734 |
| 15 | 10, 17, 14, 18, 10, 10, 13, 10, 10, 10 | none | P3: 1.04e-04 (8.7e-07) | - | 2.06% | 0.28% | 0.02% | 826 |
| 16 | 10, 12, 11, 10, 15, 10, 10, 10, 10, 10 | none | P1: 2.60e-04 (2.1e-04) | - | 2.26% | 0.26% | 0.01% | 740 |
| 17 | 18, 21, 12, 10, 11, 13, 10, 10, 10, 10 | none | P3: 7.22e-04 (1.2e-04) | - | 1.88% | 0.32% | 0.01% | 854 |
| 18 | 10, 10, 10, 11, 10, 15, 14, 10, 10, 10 | none | P1: 1.38e-04 (3.2e-04) | - | 0.43% | 0.23% | 0.00% | 769 |
| 19 | 12, 13, 11, 10, 11, 10, 11, 10, 10, 10 | none | P4: 1.58e-04 (2.1e-04) | - | 0.51% | 0.25% | 0.00% | 755 |
| 20 | 10, 10, 13, 10, 16, 15, 10, 10, 10, 10 | none | P6: 5.51e-04 (3.6e-07) | - | 1.10% | 0.38% | 0.00% | 799 |

`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.

Initial mean efforts on the monitor states: 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32, 0.32.

## Best-response acceptance test

| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |
|---:|---:|---:|---:|---:|---:|
| 1 | 20 | 0 | 0 | 0 | 0 |
| 2 | 20 | 0 | 0 | 0 | 0 |
| 3 | 20 | 0 | 0 | 0 | 0 |
| 4 | 20 | 0 | 0 | 0 | 0 |
| 5 | 20 | 0 | 0 | 0 | 0 |
| 6 | 20 | 0 | 0 | 0 | 0 |
| 7 | 20 | 0 | 0 | 0 | 0 |
| 8 | 20 | 0 | 0 | 0 | 0 |
| 9 | 20 | 0 | 0 | 0 | 0 |
| 10 | 20 | 0 | 0 | 0 | 0 |

A rejected search is undone; the player keeps its policy from before the turn.

## Final accuracy on held-out Nash-law states (24000 games, 64 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| alternating_final | 0.38% | 100.0% |
| alternating_previous_round | 0.24% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | alternating_final | zero | alternating_previous_round | zero |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.20% | 0.0% | 0.12% | 0.0% |
| 2 | 0.8247 | 0.55% | 0.0% | 0.37% | 0.0% |
| 3 | 0.6747 | 0.09% | 0.0% | 0.20% | 0.0% |
| 4 | 0.5248 | 0.17% | 0.0% | 0.12% | 0.0% |
| 5 | 0.3748 | 0.68% | 0.0% | 0.20% | 0.0% |
| 6 | 0.2249 | 0.85% | 0.0% | 0.32% | 0.0% |
| 7 | 0.0750 | 1.08% | 0.0% | 1.54% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| alternating_final | 0.38% | 100.0% |
| alternating_previous_round | 0.24% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | alternating_final | zero | alternating_previous_round | zero |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.9746 | 0.20% | 0.0% | 0.12% | 0.0% |
| 2 | 0.8247 | 0.55% | 0.0% | 0.37% | 0.0% |
| 3 | 0.6747 | 0.09% | 0.0% | 0.20% | 0.0% |
| 4 | 0.5248 | 0.17% | 0.0% | 0.12% | 0.0% |
| 5 | 0.3748 | 0.67% | 0.0% | 0.20% | 0.0% |
| 6 | 0.2249 | 0.84% | 0.0% | 0.32% | 0.0% |
| 7 | 0.0750 | 1.08% | 0.0% | 1.54% | 0.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | 6.80e-05 [-3.2e-05, 1.7e-04] |
| 1 | 14 | 128 | 6.77e-05 [-3.2e-05, 1.7e-04] |
| 2 | 10 | 64 | 5.90e-05 [-1.9e-04, 3.1e-04] |
| 2 | 10 | 128 | 6.45e-05 [-1.8e-04, 3.1e-04] |
| 3 | 10 | 64 | -5.62e-05 [-4.2e-04, 3.1e-04] |
| 3 | 10 | 128 | -6.80e-05 [-4.3e-04, 2.9e-04] |
| 4 | 13 | 64 | 3.61e-05 [3.6e-05, 3.6e-05] |
| 4 | 13 | 128 | 3.60e-05 [3.6e-05, 3.6e-05] |
| 5 | 10 | 64 | -3.84e-05 [-3.2e-04, 2.4e-04] |
| 5 | 10 | 128 | -4.51e-05 [-3.2e-04, 2.3e-04] |
| 6 | 11 | 64 | 1.80e-05 [-7.3e-05, 1.1e-04] |
| 6 | 11 | 128 | 1.72e-05 [-7.4e-05, 1.1e-04] |
| 7 | 10 | 64 | 4.24e-05 [-1.5e-05, 1.0e-04] |
| 7 | 10 | 128 | 4.26e-05 [-1.5e-05, 1.0e-04] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


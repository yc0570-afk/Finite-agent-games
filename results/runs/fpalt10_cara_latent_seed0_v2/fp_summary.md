# Alternating fictitious play (cara, 10 players)

Mode **formal**, seed 0, status **complete**, 20 completed rounds of at most 20.

Alternating deep fictitious play (as in the DFP notebook): in every round the players take turns; each computes a converged best response against the latest policies of the others (frozen during its turn, players updated earlier in the round included) and its policy is replaced at once. Nothing is averaged: the output is the latest profile. Best responses: converged rounds of the projected policy-gradient update with a curvature-scaled step, with the acceptance test, as in the average scheme. At most 20 rounds.

Actor: effort actor, Euler drift; latent structure q = max(f, 0)^3 (exact zeros), start at initial action 0.32. Benchmark: analytic constant Nash (evaluation only); ideal alternating scheme (exact best responses from the initial mean efforts) for comparison.

Best-response acceptance test: each search result C is compared with its start S (the previous best response) against the same rivals on 4096 paired games; rejected if a game cost rises by more than 10 x the range of S's costs, or if mean J(C) - J(S) > max(3 SE, 0.001 |J(S)|); a rejected search is undone (actor, critic, Adam states) and S is the best response; a fresh critic after 2 consecutive rejections.

Gain = J(S) - J(C) for the player whose turn it is, S its policy before the turn and C the search result, against the same rivals; significant if C is accepted and the gain exceeds max(3 SE, 0.001 |J(S)|). Policy change = RMS change of that player's policy during its turn on the monitor states, relative.

## Rounds

| Round | Search rounds (players in turn) | Significant gains | Largest gain (SE) | Rejected (start kept) | Largest policy change | Profile vs Nash | Ideal alternating | Seconds |
|---:|---|---|---|---|---:|---:|---:|---:|
| 1 | 20, 23, 24, 20, 20, 20, 20, 20, 21, 20 | P1 | P1: 1.52e-02 (2.9e-03) | - | 146.19% | 44.31% | 44.21% | 1756 |
| 2 | 14, 15, 13, 13, 13, 15, 10, 10, 10, 10 | P1, P2 | P2: 7.88e-03 (2.3e-03) | - | 324.99% | 22.90% | 23.11% | 940 |
| 3 | 12, 14, 13, 16, 12, 11, 10, 10, 10, 10 | none | P4: 3.97e-03 (1.5e-03) | - | 47.51% | 17.32% | 17.82% | 909 |
| 4 | 13, 15, 12, 11, 15, 15, 10, 10, 10, 10 | none | P1: 7.32e-04 (1.3e-03) | - | 87.58% | 7.82% | 7.98% | 934 |
| 5 | 11, 11, 17, 10, 12, 14, 10, 10, 10, 10 | none | P6: 3.29e-04 (6.9e-04) | - | 46.51% | 3.62% | 3.74% | 896 |
| 6 | 10, 11, 10, 16, 10, 10, 10, 10, 10, 10 | none | P6: 3.91e-04 (4.9e-04) | - | 18.49% | 1.79% | 1.91% | 844 |
| 7 | 10, 10, 10, 10, 10, 13, 10, 10, 10, 10 | none | P3: 3.38e-04 (2.0e-04) | - | 4.61% | 1.06% | 0.98% | 821 |
| 8 | 10, 11, 11, 10, 15, 10, 10, 10, 10, 10 | none | P5: 1.72e-04 (2.1e-04) | - | 3.47% | 0.67% | 0.48% | 839 |
| 9 | 10, 11, 10, 10, 12, 10, 10, 10, 10, 10 | none | P5: 6.23e-05 (1.9e-04) | - | 1.03% | 0.46% | 0.22% | 809 |
| 10 | 11, 11, 10, 10, 11, 11, 10, 10, 10, 10 | none | P2: 1.64e-04 (6.0e-05) | - | 0.98% | 0.46% | 0.11% | 815 |
| 11 | 12, 12, 10, 14, 10, 13, 10, 10, 10, 10 | none | P5: 4.32e-05 (1.2e-04) | - | 0.64% | 0.35% | 0.06% | 858 |
| 12 | 10, 10, 13, 10, 12, 10, 10, 10, 10, 10 | none | P3: 3.10e-04 (2.1e-04) | - | 0.75% | 0.39% | 0.03% | 820 |
| 13 | 14, 10, 11, 12, 11, 10, 10, 10, 10, 10 | none | P4: 1.84e-04 (8.1e-05) | - | 1.03% | 0.35% | 0.01% | 837 |
| 14 | 10, 10, 11, 18, 14, 10, 10, 10, 10, 10 | none | P1: 1.61e-04 (1.2e-04) | - | 1.99% | 0.26% | 0.01% | 870 |
| 15 | 11, 10, 12, 12, 11, 10, 10, 10, 10, 10 | none | P6: 4.94e-05 (1.4e-04) | - | 1.85% | 0.41% | 0.00% | 826 |
| 16 | 10, 10, 10, 14, 10, 10, 10, 10, 10, 10 | none | P3: 1.49e-04 (7.0e-05) | - | 0.60% | 0.53% | 0.00% | 811 |
| 17 | 14, 12, 10, 12, 10, 11, 10, 10, 10, 10 | none | P2: 2.17e-04 (1.9e-04) | - | 0.81% | 0.30% | 0.00% | 844 |
| 18 | 14, 10, 10, 11, 12, 10, 10, 10, 10, 10 | none | P6: 2.26e-04 (9.1e-05) | - | 2.28% | 0.33% | 0.00% | 819 |
| 19 | 11, 14, 10, 12, 10, 12, 10, 10, 10, 10 | none | P1: 1.67e-04 (1.6e-04) | - | 0.87% | 0.43% | 0.00% | 813 |
| 20 | 14, 11, 12, 15, 10, 11, 10, 10, 10, 10 | none | P5: 1.23e-04 (2.2e-04) | - | 0.66% | 0.32% | 0.00% | 838 |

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
| alternating_final | 0.32% | 100.0% |
| alternating_previous_round | 0.43% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | alternating_final | zero | alternating_previous_round | zero |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.10% | 0.0% | 0.23% | 0.0% |
| 2 | 0.8118 | 0.13% | 0.0% | 0.09% | 0.0% |
| 3 | 0.6441 | 0.65% | 0.0% | 0.77% | 0.0% |
| 4 | 0.4724 | 0.27% | 0.0% | 0.71% | 0.0% |
| 5 | 0.2968 | 0.51% | 0.0% | 0.20% | 0.0% |
| 6 | 0.1171 | 0.50% | 0.0% | 0.79% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final accuracy on held-out Nash-law states (24000 games, 128 intervals)

| Policy | Aggregate rel. RMSE | Active set exact |
|---|---:|---:|
| alternating_final | 0.32% | 100.0% |
| alternating_previous_round | 0.42% | 100.0% |

Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it is zero; zero fraction = share of states with effort at or below the threshold.

| Player | Nash effort | alternating_final | zero | alternating_previous_round | zero |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.9757 | 0.10% | 0.0% | 0.23% | 0.0% |
| 2 | 0.8118 | 0.13% | 0.0% | 0.09% | 0.0% |
| 3 | 0.6441 | 0.64% | 0.0% | 0.77% | 0.0% |
| 4 | 0.4724 | 0.27% | 0.0% | 0.71% | 0.0% |
| 5 | 0.2968 | 0.51% | 0.0% | 0.20% | 0.0% |
| 6 | 0.1171 | 0.50% | 0.0% | 0.79% | 0.0% |
| 7 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 8 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 9 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |
| 10 | 0.0000 | abs 0.00e+00 | 100.0% | abs 0.00e+00 | 100.0% |

## Final probes (fresh converged best-response search against the final profile)

| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |
|---:|---:|---:|---|
| 1 | 14 | 64 | -5.35e-05 [-1.3e-04, 2.5e-05] |
| 1 | 14 | 128 | -5.21e-05 [-1.3e-04, 2.6e-05] |
| 2 | 10 | 64 | -4.34e-05 [-1.0e-04, 1.7e-05] |
| 2 | 10 | 128 | -4.26e-05 [-1.0e-04, 1.7e-05] |
| 3 | 10 | 64 | 1.11e-04 [-1.1e-04, 3.3e-04] |
| 3 | 10 | 128 | 1.02e-04 [-1.1e-04, 3.2e-04] |
| 4 | 10 | 64 | -1.96e-05 [-6.8e-05, 2.8e-05] |
| 4 | 10 | 128 | -1.88e-05 [-6.7e-05, 2.9e-05] |
| 5 | 10 | 64 | -1.03e-04 [-1.9e-04, -1.9e-05] |
| 5 | 10 | 128 | -1.01e-04 [-1.9e-04, -1.7e-05] |
| 6 | 11 | 64 | 2.80e-05 [-9.1e-05, 1.5e-04] |
| 6 | 11 | 128 | 2.50e-05 [-9.4e-05, 1.4e-04] |
| 7 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 7 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 8 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 9 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 64 | 0.00e+00 [0.0e+00, 0.0e+00] |
| 10 | 10 | 128 | 0.00e+00 [0.0e+00, 0.0e+00] |

Negative values favor the deviation. A finite search that finds no improvement is evidence, not a Nash certificate.


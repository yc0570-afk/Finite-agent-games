# Results index

The runs in the top-level README (Princeton Della, one worker process per player). Each folder in `runs/` holds that
run's `fp_summary.md`: settings, one row per round, acceptance tests, final accuracy and probes. Each folder in
`fd_compare/` holds the `report.md` of a comparison with an FD equilibrium: the FD's self-convergence, the final,
previous-round and last-best-response errors, the error after every round and a breakdown by player and wealth. The
full `report.json` and `checkpoint.pt` files stay on Della (`/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/<run>`).

Exp actor from a random start with the loss of README §1.3, Sobolev critic ($`\beta=0.1,`$ validated score fits) unless
marked, monitor states from a constant profile, damped fictitious play with $`\eta=0.5,`$ 60 rounds, seed 0 unless marked.

## CARA and linear, ten players

| Run | Model | Held-out error vs Nash | Training |
|---|---|---:|---:|
| [`fpp10_cara_eta05_mixed_seed0_v1`](runs/fpp10_cara_eta05_mixed_seed0_v1/fp_summary.md) | CARA, 10 players | 0.341% | 8.7 h |
| [`fpp10_linear_eta05_mixed_seed0_v1`](runs/fpp10_linear_eta05_mixed_seed0_v1/fp_summary.md) | linear, 10 players | 0.423% | 11.3 h |

## CRRA, four players

Games A–F of README §2.3; penalty $`M=10,`$ $`L=0.2`$ unless marked.

| Run | Game | Critic | Error vs FD | FD comparison | Training |
|---|---|---|---:|---|---:|
| [`fpg4_crra_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | C | Sobolev | 2.39% | [C](fd_compare/fp_fd_compare_crra_g0208_m1s05_pen10_v1/report.md) | 3.6 h |
| [`fpg4_crra_pen10_eta05_mixed_vo_seed0_v1`](runs/fpg4_crra_pen10_eta05_mixed_vo_seed0_v1/fp_summary.md) | C | value only | 4.70% | [C](fd_compare/fp_fd_compare_crra_g0208_m1s05_pen10_v1/report.md) | 2.2 h |
| [`fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | A | Sobolev | 1.97% | [A](fd_compare/fp_fd_compare_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_m1s05_pen10_v1/report.md) | 3.9 h |
| [`fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | B | Sobolev | 3.04% | [B](fd_compare/fp_fd_compare_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_m1s05_pen10_v1/report.md) | 4.1 h |
| [`fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | D | Sobolev | 3.52% | [D](fd_compare/fp_fd_compare_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_m1s05_pen10_v1/report.md) | 3.7 h |
| [`fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | E | Sobolev | 2.60% | [E](fd_compare/fp_fd_compare_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_m1s05_pen10_v1/report.md) | 3.7 h |
| [`fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | F | Sobolev | 2.38% | [F](fd_compare/fp_fd_compare_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_m1s05_pen10_v1/report.md) | 4.3 h |
| [`fpg4_crra_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_eta05_mixed_phys_seed0_v1/fp_summary.md) | C, no penalty | Sobolev | 6.22% | [C, no penalty](fd_compare/fp_fd_compare_crra_g0208_m1s05_v1/report.md) | 3.4 h |
| [`fpg4_crra_eta05_mixed_phys_seed1_v1`](runs/fpg4_crra_eta05_mixed_phys_seed1_v1/fp_summary.md) | C, no penalty | Sobolev, seed 1 | 5.84% | [C, no penalty, seed 1](fd_compare/fp_fd_compare_crra_g0208_m1s05_seed1_v1/report.md) | 3.5 h |
| [`fpg4_crra_eta05_mixed_log_seed0_v1`](runs/fpg4_crra_eta05_mixed_log_seed0_v1/fp_summary.md) | C, no penalty | Sobolev, log-wealth coordinates | 1.70% | [C, no penalty](fd_compare/fp_fd_compare_crra_g0208_m1s05_v1/report.md) | 3.4 h |
| [`fpg4_crra_eta05_mixed_vo_seed0_v1`](runs/fpg4_crra_eta05_mixed_vo_seed0_v1/fp_summary.md) | C, no penalty | value only | 1.75% | [C, no penalty](fd_compare/fp_fd_compare_crra_g0208_m1s05_v1/report.md) | 2.3 h |

## CRRA, ten players

No FD reference; README §2.4.

| Run | Penalty | Significant final probes | Training |
|---|---|---|---:|
| [`fpg10_crra_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg10_crra_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | $`M=10,`$ $`L=0.2`$ | P2, P6 | 14.3 h |
| [`fpg10_crra_eta05_mixed_phys_seed0_v1`](runs/fpg10_crra_eta05_mixed_phys_seed0_v1/fp_summary.md) | none | P5, P8 | 14.0 h |

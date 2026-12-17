# Results index

The runs in the top-level README (Princeton Della, one worker process per player). Each folder in `fd_compare/` holds
the `report.md` of a comparison with an FD equilibrium: the FD's self-convergence, the final, previous-round and
last-best-response errors, the error after every round and a breakdown by player and wealth. Each folder in `runs/`
holds a run's `fp_summary.md`: settings, one row per round, acceptance tests, final accuracy and probes. The full
`report.json` and `checkpoint.pt` files stay on Della.

Exp actor from a random start (README §1.3), scaled Sobolev critic ($`\beta=0.1,`$ validated score fits; README §1.4),
no penalty, monitor states from a constant profile, damped fictitious play with $`\eta=0.5`$ ($`\eta=0.3`$ in the run
named `eta03`), 60 rounds, seed 0.

## The paper's setting, four players (README §2.1–2.2)

Wealth input scale (README §1.5): 5 in the runs without a suffix; `_cws40`, `_cws25`: 40 or 25 for the critics only;
`_nws40`, `_nws25`: 40 or 25 for every network; `_b0`: without the Sobolev term ($`\beta=0`$).

### CARA

Error of the final profile against the analytic Nash on 24,000 games under the Nash profile, with 64 and 128 time steps.

| Run | Game | Input scale | Error vs Nash (64 / 128 steps) | Training |
|---|---|---|---:|---:|
| `fpp4_cara_paperA_galign_scaled_eta05_mixed_seed0_v1` | A | 5 | 1.13% / 1.13% | 7.7 h |
| `fpp4_cara_paperA_galign_scaled_cws40_eta05_mixed_seed0_v1` | A | 40, critics only | 0.33% / 0.33% | 7.7 h |
| `fpp4_cara_paperA_galign_scaled_cws25_eta05_mixed_seed0_v1` | A | 25, critics only | 0.79% / 0.78% | 8.4 h |
| `fpp4_cara_paperA_galign_scaled_nws40_eta05_mixed_seed0_v1` | A | 40, every network | **0.26% / 0.26%** | 7.3 h |
| `fpp4_cara_paperA_galign_scaled_nws25_eta05_mixed_seed0_v1` | A | 25, every network | 0.30% / 0.30% | 8.5 h |
| `fpp4_cara_paperB_galign_scaled_eta05_mixed_seed0_v1` | B | 5 | 2.39% / 2.36% | 11.5 h |
| `fpp4_cara_paperB_galign_scaled_cws40_eta05_mixed_seed0_v1` | B | 40, critics only | 0.66% / 0.67% | 7.4 h |
| `fpp4_cara_paperB_galign_scaled_cws25_eta05_mixed_seed0_v1` | B | 25, critics only | 0.42% / 0.42% | 8.6 h |
| `fpp4_cara_paperB_galign_scaled_nws40_eta05_mixed_seed0_v1` | B | 40, every network | **0.35% / 0.35%** | 7.5 h |
| `fpp4_cara_paperB_galign_scaled_nws25_eta05_mixed_seed0_v1` | B | 25, every network | 0.51% / 0.51% | 7.8 h |

### CRRA

Error of the final profile against the 61-point FD equilibrium on 64,000 query states, pooled over the FD-active miners.

| Run | Game | Input scale | Error vs FD | FD comparison |
|---|---|---|---:|---|
| `fpg4_crra_paperA_pen0_scaled_eta05_mixed_phys_seed0_v1` | A | 5 | 0.56% | [A](fd_compare/fp_fd_compare_crra_paperA_pen0_scaled_v1/report.md) |
| `fpg4_crra_paperA_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | A | 40, critics only | 0.39% | [A, scale 40](fd_compare/fp_fd_compare_crra_paperA_pen0_scaled_spread40_v1/report.md) |
| `fpg4_crra_paperA_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | A | 25, critics only | 0.60% | [A, scale 25](fd_compare/fp_fd_compare_crra_paperA_pen0_scaled_spread25_v1/report.md) |
| `fpg4_crra_paperA_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | A | 40, every network | **0.37%** | [A, scale 40](fd_compare/fp_fd_compare_crra_paperA_pen0_scaled_spread40_v1/report.md) |
| `fpg4_crra_paperA_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | A | 25, every network | 0.41% | [A, scale 25](fd_compare/fp_fd_compare_crra_paperA_pen0_scaled_spread25_v1/report.md) |
| `fpg4_crra_paperB_pen0_scaled_eta05_mixed_phys_seed0_v1` | B | 5 | 0.64% | [B](fd_compare/fp_fd_compare_crra_paperB_pen0_scaled_v1/report.md) |
| `fpg4_crra_paperB_pen0_scaled_cws40_eta05_mixed_phys_seed0_v1` | B | 40, critics only | 0.62% | [B, scale 40](fd_compare/fp_fd_compare_crra_paperB_pen0_scaled_spread40_v1/report.md) |
| `fpg4_crra_paperB_pen0_scaled_cws25_eta05_mixed_phys_seed0_v1` | B | 25, critics only | 0.57% | [B, scale 25](fd_compare/fp_fd_compare_crra_paperB_pen0_scaled_spread25_v1/report.md) |
| `fpg4_crra_paperB_pen0_scaled_nws40_eta05_mixed_phys_seed0_v1` | B | 40, every network | **0.32%** | [B, scale 40](fd_compare/fp_fd_compare_crra_paperB_pen0_scaled_spread40_v1/report.md) |
| `fpg4_crra_paperB_pen0_scaled_nws25_eta05_mixed_phys_seed0_v1` | B | 25, every network | 0.40% | [B, scale 25](fd_compare/fp_fd_compare_crra_paperB_pen0_scaled_spread25_v1/report.md) |
| `fpg4_crra_paperB_pen0_scaled_cws40_b0_eta05_mixed_phys_seed0_v1` | B | 40, critics only, $`\beta=0`$ | 0.68% | [B, scale 40](fd_compare/fp_fd_compare_crra_paperB_pen0_scaled_spread40_v1/report.md) |
| `fpg4_crra_paperB_pen0_scaled_cws25_b0_eta05_mixed_phys_seed0_v1` | B | 25, critics only, $`\beta=0`$ | 0.50% | [B, scale 25](fd_compare/fp_fd_compare_crra_paperB_pen0_scaled_spread25_v1/report.md) |

## The paper's setting, ten players (README §2.3)

CARA, costs 18 to 27 and risk aversions $`\gamma_i/90`$ with $`\gamma_i`$ from 0.2 to 0.8. Error of the final profile
against the analytic Nash on 24,000 games under the Nash profile with 64 time steps (with 128 steps: 0.39% for the
`eta03` run).

| Run | Input scale | $`\eta`$ | Error vs Nash | Training |
|---|---|---:|---:|---:|
| `fpp10_cara_paperB_galign_scaled_eta05_mixed_seed0_v1` | 5 | 0.5 | 1.66% | 52 h |
| `fpp10_cara_paperB_galign_scaled_cws40_eta05_mixed_seed0_v1` | 40, critics only | 0.5 | 18.02% | 98.3 h |
| `fpp10_cara_paperB_galign_scaled_nws40_eta05_mixed_seed0_v1` | 40, every network | 0.5 | 2.40% | 100.3 h |
| `fpp10_cara_paperB_galign_scaled_nws40_eta03_mixed_seed0_v1` | 40, every network | 0.3 | **0.40%** | 81.8 h |

## Other games with initial wealth $`N(90,5^2)`$ (README §2.4)

Block rate 2, reward 0.5, input scale 5.

| Run | Game | Critic | Error | Training |
|---|---|---|---|---:|
| `fpp10_cara_w90s5_scaled_eta05_mixed_seed0_v1` | CARA, 10 players | scaled | 0.30% vs Nash | 10.3 h |
| [`fpp10_cara_w90s5_eta05_mixed_seed0_v1`](runs/fpp10_cara_w90s5_eta05_mixed_seed0_v1/fp_summary.md) | CARA, 10 players | unscaled | 22.15% vs Nash | 19.5 h |
| [`fpp10_linear_w90s5_eta05_mixed_seed0_v1`](runs/fpp10_linear_w90s5_eta05_mixed_seed0_v1/fp_summary.md) | linear, 10 players | $`w_i=1`$ | 0.33% vs Nash | 13.6 h |
| [`fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1/fp_summary.md) | CRRA, game C | scaled | 0.40% vs [FD](fd_compare/fp_fd_compare_crra_g0208_w90s5_pen0_scaled_v1/report.md) | 3.4 h |
| [`fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1/fp_summary.md) | CRRA, game C | unscaled | 0.38% vs [FD](fd_compare/fp_fd_compare_crra_g0208_w90s5_pen0_scaled_v1/report.md) | 3.4 h |

## Previous version: initial wealth $`N(1,0.5^2)`$ (README §2.5)

Unscaled critic unless marked; the CRRA runs marked "penalty" use $`M=10,`$ $`L=0.2\text{.}`$ Games A–F are those of the
previous README (in the git history); their risk aversions (`g…`) and costs (`c…`) are in the run names.

### CARA and linear, ten players

| Run | Model | Held-out error vs Nash | Training |
|---|---|---:|---:|
| [`fpp10_cara_eta05_mixed_seed0_v1`](runs/fpp10_cara_eta05_mixed_seed0_v1/fp_summary.md) | CARA, 10 players | 0.341% | 8.7 h |
| `fpp10_cara_scaled_eta05_mixed_seed0_v1` | CARA, 10 players, scaled critic | 0.30% | 7.7 h |
| [`fpp10_linear_eta05_mixed_seed0_v1`](runs/fpp10_linear_eta05_mixed_seed0_v1/fp_summary.md) | linear, 10 players | 0.423% | 11.3 h |

### CRRA, four players

| Run | Game | Critic | Error vs FD | FD comparison | Training |
|---|---|---|---:|---|---:|
| [`fpg4_crra_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | C, penalty | Sobolev | 2.39% | [C](fd_compare/fp_fd_compare_crra_g0208_m1s05_pen10_v1/report.md) | 3.6 h |
| [`fpg4_crra_pen10_eta05_mixed_vo_seed0_v1`](runs/fpg4_crra_pen10_eta05_mixed_vo_seed0_v1/fp_summary.md) | C, penalty | value only | 4.70% | [C](fd_compare/fp_fd_compare_crra_g0208_m1s05_pen10_v1/report.md) | 2.2 h |
| [`fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | A, penalty | Sobolev | 1.97% | [A](fd_compare/fp_fd_compare_crra_g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25_m1s05_pen10_v1/report.md) | 3.9 h |
| [`fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | B, penalty | Sobolev | 3.04% | [B](fd_compare/fp_fd_compare_crra_g0p2-0p4-0p6-0p8_c0p2-0p2-0p2-0p2_m1s05_pen10_v1/report.md) | 4.1 h |
| [`fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | D, penalty | Sobolev | 3.52% | [D](fd_compare/fp_fd_compare_crra_g0p2-0p4-0p6-0p8_c0p2-0p25-1p2-1p2_m1s05_pen10_v1/report.md) | 3.7 h |
| [`fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | E, penalty | Sobolev | 2.60% | [E](fd_compare/fp_fd_compare_crra_g0p2-0p4-0p6-0p8_c0p2-0p3-0p25-0p35_m1s05_pen10_v1/report.md) | 3.7 h |
| [`fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | F, penalty | Sobolev | 2.38% | [F](fd_compare/fp_fd_compare_crra_g0p5-0p5-0p5-0p5_c0p2-0p24-0p28-0p32_m1s05_pen10_v1/report.md) | 4.3 h |
| [`fpg4_crra_eta05_mixed_phys_seed0_v1`](runs/fpg4_crra_eta05_mixed_phys_seed0_v1/fp_summary.md) | C | Sobolev | 6.22% | [C](fd_compare/fp_fd_compare_crra_g0208_m1s05_v1/report.md) | 3.4 h |
| [`fpg4_crra_eta05_mixed_phys_seed1_v1`](runs/fpg4_crra_eta05_mixed_phys_seed1_v1/fp_summary.md) | C | Sobolev, seed 1 | 5.84% | [C, seed 1](fd_compare/fp_fd_compare_crra_g0208_m1s05_seed1_v1/report.md) | 3.5 h |
| [`fpg4_crra_eta05_mixed_vo_seed0_v1`](runs/fpg4_crra_eta05_mixed_vo_seed0_v1/fp_summary.md) | C | value only | 1.75% | [C](fd_compare/fp_fd_compare_crra_g0208_m1s05_v1/report.md) | 2.3 h |
| `fpg4_crra_g0208_pen0_scaled_eta05_mixed_phys_seed0_v1` | C | scaled Sobolev | 1.61% | – | 2.5 h |

### CRRA, ten players

No FD reference.

| Run | Penalty | Significant final probes | Training |
|---|---|---|---:|
| [`fpg10_crra_pen10_eta05_mixed_phys_seed0_v1`](runs/fpg10_crra_pen10_eta05_mixed_phys_seed0_v1/fp_summary.md) | $`M=10,`$ $`L=0.2`$ | P2, P6 | 14.3 h |
| [`fpg10_crra_eta05_mixed_phys_seed0_v1`](runs/fpg10_crra_eta05_mixed_phys_seed0_v1/fp_summary.md) | none | P5, P8 | 14.0 h |

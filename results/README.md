# Results index

Every run discussed in the top-level README (seed 0, Princeton Della, one worker process per player).
Each folder holds that run's `fp_summary.md`: settings, one row per round, acceptance tests, final accuracy
and probes. The full `report.json` and `checkpoint.pt` files stay on Della
(`/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/<run>`).

## The method (README §2) and its constant-start counterparts (README §3)

Exp actor with the method's loss, Sobolev critic with validated score fits (CARA, linear: physical coordinates, β = 0.025;
CRRA: log coordinates, β = 0.1), η = 0.5, 40 rounds, seed 0; package 30a.

| Run | Start | Key number | Training |
|---|---|---|---:|
| [`fpd10_cara_eta05_expfix_sobval_random_seed0_v1`](runs/fpd10_cara_eta05_expfix_sobval_random_seed0_v1/fp_summary.md) | random (the method) | held-out vs Nash 0.266% | 6.0 h |
| [`fpd10_linear_eta05_expfix_sobval_random_seed0_v1`](runs/fpd10_linear_eta05_expfix_sobval_random_seed0_v1/fp_summary.md) | random (the method) | held-out vs Nash 0.429% | 8.6 h |
| [`fpd4_crra_eta05_expfix_sobfix_b01_random_seed0_v1`](runs/fpd4_crra_eta05_expfix_sobfix_b01_random_seed0_v1/fp_summary.md) | random (the method) | FD, players 1–3: 3.68% | 4.6 h |
| [`fpd10_cara_eta05_expfix_sobval_seed0_v1`](runs/fpd10_cara_eta05_expfix_sobval_seed0_v1/fp_summary.md) | constant | held-out vs Nash 0.219% | 5.9 h |
| [`fpd10_linear_eta05_expfix_sobval_seed0_v1`](runs/fpd10_linear_eta05_expfix_sobval_seed0_v1/fp_summary.md) | constant | held-out vs Nash 0.090% | 6.7 h |
| [`fpd4_crra_eta05_expfix_sobfix_b01_seed0_v1`](runs/fpd4_crra_eta05_expfix_sobfix_b01_seed0_v1/fp_summary.md) | constant | FD, players 1–3: 2.88% | 4.2 h |

## Other runs (README §3)

| Run | Settings (from the summary title) | Rounds | Key number | Training |
|---|---|---:|---|---:|
| [`fpd10_cara_eta05_exp_seed0_v1`](runs/fpd10_cara_eta05_exp_seed0_v1/fp_summary.md) | cara, 10 players, eta = 0.5, exp actors | 40 | held-out vs Nash 0.169% | 3.4 h |
| [`fpd10_cara_eta05_sob0025_seed0_v1`](runs/fpd10_cara_eta05_sob0025_seed0_v1/fp_summary.md) | cara, 10 players, eta = 0.5, Sobolev critic beta = 0.025 | 40 | held-out vs Nash 0.139% | 5.1 h |
| [`fpd10_cara_eta05_sobval_seed0_v1`](runs/fpd10_cara_eta05_sobval_seed0_v1/fp_summary.md) | cara, 10 players, eta = 0.5, Sobolev critic beta = 0.025, validated score | 40 | held-out vs Nash 0.112% | 4.6 h |
| [`fpd10_cara_eta06_seed0_v1`](runs/fpd10_cara_eta06_seed0_v1/fp_summary.md) | cara, 10 players, eta = 0.6 | 40 | held-out vs Nash 0.210% | 2.8 h |
| [`fpd10_cara_eta07_seed0_v1`](runs/fpd10_cara_eta07_seed0_v1/fp_summary.md) | cara, 10 players, eta = 0.7 | 20 | held-out vs Nash 70.287% | 1.9 h |
| [`fpd10_crra_eta05_exp_seed0_v1`](runs/fpd10_crra_eta05_exp_seed0_v1/fp_summary.md) | crra, 10 players, eta = 0.5, exp actors | 40 | largest probe gain 3.3e-04 (not significant) | 8.4 h |
| [`fpd10_crra_eta05_sob0025_seed0_v1`](runs/fpd10_crra_eta05_sob0025_seed0_v1/fp_summary.md) | crra, 10 players, eta = 0.5, Sobolev critic beta = 0.025 | 40 | largest probe gain 3.3e-04 (not significant) | 8.5 h |
| [`fpd10_crra_eta05_sobfix_seed0_v1`](runs/fpd10_crra_eta05_sobfix_seed0_v1/fp_summary.md) | crra, 10 players, eta = 0.5, Sobolev critic beta = 0.025, log coordinates, validated score | 40 | largest probe gain 5.8e-04 (not significant) | 12.2 h |
| [`fpd10_crra_eta05_sobfix_b01_seed0_v1`](runs/fpd10_crra_eta05_sobfix_b01_seed0_v1/fp_summary.md) | crra, 10 players, eta = 0.5, Sobolev critic beta = 0.1, log coordinates, validated score | 40 | largest probe gain 9.0e-04 (P2, significant) | 10.6 h |
| [`fpd10_linear_eta055_seed0_v1`](runs/fpd10_linear_eta055_seed0_v1/fp_summary.md) | linear, 10 players, eta = 0.55 | 20 | held-out vs Nash 48.710% | 3.5 h |
| [`fpd10_linear_eta05_exp_seed0_v1`](runs/fpd10_linear_eta05_exp_seed0_v1/fp_summary.md) | linear, 10 players, eta = 0.5, exp actors | 40 | held-out vs Nash 0.225% | 7.4 h |
| [`fpd10_linear_eta05_sob0025_seed0_v1`](runs/fpd10_linear_eta05_sob0025_seed0_v1/fp_summary.md) | linear, 10 players, eta = 0.5, Sobolev critic beta = 0.025 | 40 | held-out vs Nash 0.139% | 10.4 h |
| [`fpd10_linear_eta05_sobval_seed0_v1`](runs/fpd10_linear_eta05_sobval_seed0_v1/fp_summary.md) | linear, 10 players, eta = 0.5, Sobolev critic beta = 0.025, validated score | 40 | held-out vs Nash 0.072% | 7.6 h |
| [`fpd10_cara_eta05_expfix_seed0_v1`](runs/fpd10_cara_eta05_expfix_seed0_v1/fp_summary.md) | cara, 10 players, eta = 0.5, exp actors, label weight 0.03, one-sided near-zero | 40 | held-out vs Nash 0.152% | 3.4 h |
| [`fpd10_linear_eta05_expfix_seed0_v1`](runs/fpd10_linear_eta05_expfix_seed0_v1/fp_summary.md) | linear, 10 players, eta = 0.5, exp actors, label weight 0.03, one-sided near-zero | 40 | held-out vs Nash 0.132% | 5.1 h |
| [`fpd10_crra_eta05_expfix_seed0_v1`](runs/fpd10_crra_eta05_expfix_seed0_v1/fp_summary.md) | crra, 10 players, eta = 0.5, exp actors, label weight 0.03, one-sided near-zero | 40 | largest probe gain 4.7e-04 (not significant) | 8.7 h |
| [`fpd10_cara_eta05_sobval_b01_seed0_v1`](runs/fpd10_cara_eta05_sobval_b01_seed0_v1/fp_summary.md) | cara, 10 players, eta = 0.5, Sobolev critic beta = 0.1, validated score | 40 | held-out vs Nash 0.177% | 4.9 h |
| [`fpd10_linear_eta05_sobval_b01_seed0_v1`](runs/fpd10_linear_eta05_sobval_b01_seed0_v1/fp_summary.md) | linear, 10 players, eta = 0.5, Sobolev critic beta = 0.1, validated score | 40 | held-out vs Nash 0.141% | 6.5 h |
| [`fpdamp10_cara_eta04_seed0_v1`](runs/fpdamp10_cara_eta04_seed0_v1/fp_summary.md) | cara, 10 players, eta = 0.4 | 40 | held-out vs Nash 0.172% | 4.5 h |
| [`fpdamp10_cara_eta05_seed0_v1`](runs/fpdamp10_cara_eta05_seed0_v1/fp_summary.md) | cara, 10 players, eta = 0.5 | 40 | held-out vs Nash 0.123% | 3.6 h |
| [`fpdamp10_crra_eta03_seed0_v1`](runs/fpdamp10_crra_eta03_seed0_v1/fp_summary.md) | crra, 10 players, eta = 0.3 | 50 | largest probe gain 4.7e-04 (not significant) | 11.7 h |
| [`fpdamp10_crra_eta05_seed0_v1`](runs/fpdamp10_crra_eta05_seed0_v1/fp_summary.md) | crra, 10 players, eta = 0.5 | 40 | largest probe gain 4.5e-04 (not significant) | 6.3 h |
| [`fpdamp10_linear_eta04_seed0_v1`](runs/fpdamp10_linear_eta04_seed0_v1/fp_summary.md) | linear, 10 players, eta = 0.4 | 40 | held-out vs Nash 0.098% | 4.1 h |
| [`fpdamp10_linear_eta05_seed0_v1`](runs/fpdamp10_linear_eta05_seed0_v1/fp_summary.md) | linear, 10 players, eta = 0.5 | 40 | held-out vs Nash 0.101% | 7.3 h |
| [`fpd4_crra_eta05_exp_seed0_v1`](runs/fpd4_crra_eta05_exp_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, exp actors | 40 | FD, players 1–3: 4.41% | 1.7 h |
| [`fpd4_crra_eta05_expfix_seed0_v1`](runs/fpd4_crra_eta05_expfix_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, exp actors, label weight 0.03, one-sided near-zero | 40 | FD, players 1–3: 3.39% | 1.7 h |
| [`fpd4_crra_eta05_sobfix_b02_seed0_v1`](runs/fpd4_crra_eta05_sobfix_b02_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, Sobolev critic beta = 0.2, log coordinates, validated score | 40 | FD, players 1–3: 3.17% | 2.1 h |
| [`fpd4_crra_eta05_sobmix3_seed0_v1`](runs/fpd4_crra_eta05_sobmix3_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, coordinates P1-P3 physical, P4 log, validated score | 40 | FD, players 1–3: 3.09% | 2.8 h |
| [`fpd4_crra_eta05_sobmix2_seed0_v1`](runs/fpd4_crra_eta05_sobmix2_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, coordinates P1-P2 physical, P3-P4 log, validated score | 40 | FD, players 1–3: 2.92% | 2.7 h |
| [`fpd4_crra_eta05_sob0025_seed0_v1`](runs/fpd4_crra_eta05_sob0025_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025 | 40 | FD, players 1–3: 5.72% | 1.9 h |
| [`fpd4_crra_eta05_sobfix_b005_seed0_v1`](runs/fpd4_crra_eta05_sobfix_b005_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, Sobolev critic beta = 0.05, log coordinates, validated score | 40 | FD, players 1–3: 3.13% | 2.7 h |
| [`fpd4_crra_eta05_sobfix_b01_seed0_v1`](runs/fpd4_crra_eta05_sobfix_b01_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, Sobolev critic beta = 0.1, log coordinates, validated score | 40 | FD, players 1–3: 2.94% | 2.0 h |
| [`fpd4_crra_eta05_sobfix_seed0_v1`](runs/fpd4_crra_eta05_sobfix_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, log coordinates, validated score | 40 | FD, players 1–3: 3.42% | 2.6 h |
| [`fpd4_crra_eta05_soblog_seed0_v1`](runs/fpd4_crra_eta05_soblog_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, log coordinates | 40 | FD, players 1–3: 3.43% | 1.8 h |
| [`fpd4_crra_eta05_sobval_seed0_v1`](runs/fpd4_crra_eta05_sobval_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5, Sobolev critic beta = 0.025, validated score | 40 | FD, players 1–3: 2.87% | 2.7 h |
| [`fpdamp4_crra_eta05_seed0_v1`](runs/fpdamp4_crra_eta05_seed0_v1/fp_summary.md) | crra, 4 players, eta = 0.5 | 40 | FD, players 1–3: 3.61% | 1.1 h |


## Earlier outer schemes (README §3.2)

Ten players, latent actor, value-only critic, seed 0; made with earlier packages (23b averaged, 24b undamped
simultaneous, 24a alternating). Key numbers are held-out errors vs the analytic Nash (64 steps).

| Run | Outer scheme | Rounds | Key number | Training |
|---|---|---:|---|---:|
| [`fp10_cara_latent_seed0_v1`](runs/fp10_cara_latent_seed0_v1/fp_summary.md) | averaged, η_k = 1/k (exact average 20 rounds, then distilled) | 100 | exact average 1.45%, last best responses 0.69% | 6.3 h |
| [`fp10_linear_latent_seed0_v1`](runs/fp10_linear_latent_seed0_v1/fp_summary.md) | averaged, η_k = 1/k (exact average 20 rounds, then distilled) | 100 | exact average 3.59%, last best responses 1.48% | 6.8 h |
| [`fpsim10_cara_latent_seed0_v1`](runs/fpsim10_cara_latent_seed0_v1/fp_summary.md) | undamped simultaneous (η = 1) | 20 | 88.4% (cycles) | 0.8 h |
| [`fpsim10_linear_latent_seed0_v1`](runs/fpsim10_linear_latent_seed0_v1/fp_summary.md) | undamped simultaneous (η = 1) | 20 | 71.7% (cycles) | 0.9 h |
| [`fpalt10_cara_latent_seed0_v2`](runs/fpalt10_cara_latent_seed0_v2/fp_summary.md) | alternating (one player at a time, 1 process) | 20 | 0.32% | 5.0 h |
| [`fpalt10_linear_latent_seed0_v2`](runs/fpalt10_linear_latent_seed0_v2/fp_summary.md) | alternating (one player at a time, 1 process) | 20 | 0.38% | 4.8 h |

The archived summaries call the analytic benchmark "evaluation only": it is never a training target, but its state
law gives the monitor states.

## Random and perturbed starts (README §3.5)

Exp actor with the method's loss, value-only critic, η = 0.5, 40 rounds, seed 0; package 30a (`--actor-init`).

| Run | Start | Key number | Training |
|---|---|---|---:|
| [`fpd10_cara_eta05_expfix_random_seed0_v1`](runs/fpd10_cara_eta05_expfix_random_seed0_v1/fp_summary.md) | random | held-out 0.283% (constant start 0.152%) | 4.6 h |
| [`fpd10_linear_eta05_expfix_random_seed0_v1`](runs/fpd10_linear_eta05_expfix_random_seed0_v1/fp_summary.md) | random | held-out 0.483% (constant start 0.132%) | 6.9 h |
| [`fpd4_crra_eta05_expfix_perturbed_seed0_v1`](runs/fpd4_crra_eta05_expfix_perturbed_seed0_v1/fp_summary.md) | perturbed | FD, players 1–3: 3.49% | 2.5 h |
| [`fpd4_crra_eta05_expfix_random_seed0_v1`](runs/fpd4_crra_eta05_expfix_random_seed0_v1/fp_summary.md) | random | FD, players 1–3: 4.21% | 2.5 h |

## FD comparisons (four-player CRRA)

- [`fp_fd_compare_crra_expsob_v1`](fd_compare/fp_fd_compare_crra_expsob_v1/report.md): the method (exp actor, random start, Sobolev log β = 0.1) and runs that change one or two components: latent value-only, exp value-only (constant and random start), latent with Sobolev, exp with Sobolev from the constant start.
- [`fp_fd_compare_crra_exp_v1`](fd_compare/fp_fd_compare_crra_exp_v1/report.md): latent value-only, original Sobolev, exp.
- [`fp_fd_compare_crra_expfix_v1`](fd_compare/fp_fd_compare_crra_expfix_v1/report.md): latent value-only, exp with the original loss, exp with the method's loss; adds a table by player, own wealth and FD participation.
- [`fp_fd_compare_crra_sobmix_v1`](fd_compare/fp_fd_compare_crra_sobmix_v1/report.md): value-only and the Sobolev variants: physical coordinates, log coordinates at β = 0.025, 0.1, 0.2, and the two per-player choices.
- [`fp_fd_compare_crra_sobbeta_v1`](fd_compare/fp_fd_compare_crra_sobbeta_v1/report.md): value-only and the fixed Sobolev critic at β = 0.025, 0.05, 0.1.
- [`fp_fd_compare_crra_sobfix_v1`](fd_compare/fp_fd_compare_crra_sobfix_v1/report.md): value-only, original Sobolev, and the three fixed variants (log + validated score, log only, validated score only).
- [`fp_fd_compare_crra_damped_v1`](fd_compare/fp_fd_compare_crra_damped_v1/report.md): outer schemes: damped (η = 0.5), undamped simultaneous, averaged.
- [`fp_fd_compare_crra_actorinit_v1`](fd_compare/fp_fd_compare_crra_actorinit_v1/report.md): latent, and exp with the method's loss from the constant, perturbed and random starts (value-only critic).
- [`fp_fd_compare_crra_sim_alt_v1`](fd_compare/fp_fd_compare_crra_sim_alt_v1/report.md): outer schemes: undamped simultaneous and alternating (default and other network bodies), averaged.

Relative error = RMS(a − a_FD) / RMS(a_FD) per player on 64,000 query states from the FD equilibrium path; "players 1–3" pools players 1–3. Player 4 barely mines in the FD Nash (effort RMS 0.0021), so its absolute RMS is reported instead.

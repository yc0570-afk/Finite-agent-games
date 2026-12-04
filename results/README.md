# Results index

The runs in the top-level README (seed 0, Princeton Della, one worker process per player). Each folder holds that
run's `fp_summary.md`: settings, one row per round, acceptance tests, final accuracy and probes. The full
`report.json` and `checkpoint.pt` files stay on Della (`/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/<run>`).

Exp actor from a random start with the loss of README §1.3, Sobolev critic (β = 0.1, validated score fits), monitor
states from a constant profile, damped fictitious play η = 0.5, 60 rounds.

| Run | Model | Held-out error vs Nash | Training |
|---|---|---:|---:|
| [`fpp10_cara_eta05_mixed_seed0_v1`](runs/fpp10_cara_eta05_mixed_seed0_v1/fp_summary.md) | CARA, 10 players | 0.341% | 8.7 h |
| [`fpp10_linear_eta05_mixed_seed0_v1`](runs/fpp10_linear_eta05_mixed_seed0_v1/fp_summary.md) | linear, 10 players | 0.423% | 11.3 h |

"""Generate the query states of the four-player general-CRRA FD comparisons from the finest FD run.

The FD equilibrium policy of the finest run is simulated from the initial law (its stored layers held over
each stored interval, spending rate held below x_min, exponential drift, Poisson blocks), and the states are
recorded at t = k/16, k = 0..15. This is the procedure (and the defaults: 4000 paths, 16 substeps per stored
interval, seed 2026) of scripts/fd_general_compare.py of package 20261125a, which wrote fd_query_states_p61.pt
for the old game (risk aversions 0.5, 1, 1.5, 2). The file also records the game and the initial law, so
scripts.fp_fd_compare refuses query states of another game or initial law (package 20261203b: lognormal with
mean 1 and sd 0.5) and, from package 20261204a, the low-wealth penalty (M = 10 below L = 0.2). Package 20261204b:
--ruin-penalty M --ruin-threshold L name the penalty of the FD run expected (default the preset); an FD run of
another penalty is refused.

Usage (from the CRRA directory; run where the FD run is, e.g. through della/submit_query_states.sh):
  python -m scripts.make_query_states --fd /path/fd_general_4p_g0208_pen10_p61_m128_v1 \
      --output /path/fd_query_states_g0208_m1s05_pen10_p61.pt
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import time

import torch

from scripts.fd_reference import (DT, QUERY, add_game_arguments, describe, fd_actions, forget, general_game,
                                  load_fd, same_game)

GAME_FIELDS = ('costs', 'risk_aversions', 'block_rate', 'reward', 'horizon', 'ruin_penalty', 'ruin_threshold')


def game_record(fd_game):
    """The game parameters stored with the query states (compared by scripts.fp_fd_compare)."""
    return {f: list(getattr(fd_game, f)) if isinstance(getattr(fd_game, f), tuple) else getattr(fd_game, f)
            for f in GAME_FIELDS}


@torch.no_grad()
def visited_states(sol, paths, substeps, seed, median, log_std):
    """States at t = k / QUERY under the FD equilibrium policy, from the initial law (package 20261125a)."""
    game = sol.game
    g = torch.Generator().manual_seed(seed)
    x = torch.exp(math.log(median) + log_std * torch.randn(paths, game.n, generator=g, dtype=DT))
    costs = torch.tensor(game.costs, dtype=DT)
    dt = game.horizon / QUERY / substeps
    states, below = {}, 0
    for k in range(QUERY):
        states[k] = x.clone()
        for _ in range(substeps):
            a = fd_actions(sol, k, x)
            x = x * torch.exp(-costs * a / x.clamp_min(1e-300) * dt)
            A = a.sum(1)
            arrive = (torch.rand(paths, generator=g, dtype=DT) < -math.expm1(-game.block_rate * dt)) & (A > 0)
            if arrive.any():
                rows = arrive.nonzero().squeeze(1)
                winner = torch.multinomial(a[rows] / A[rows, None], 1, generator=g).squeeze(1)
                x[rows, winner] += game.reward
            below += int((x < math.exp(sol.grid.z_min)).any(1).sum())
        forget(sol)
    return states, below


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--fd', required=True, type=Path, help='the finest FD run (complete)')
    parser.add_argument('--output', required=True, type=Path, help='new .pt file (never overwritten)')
    parser.add_argument('--paths', type=int, default=4000)
    parser.add_argument('--substeps', type=int, default=16, help='MC steps per 1/16 of the horizon')
    parser.add_argument('--seed', type=int, default=2026)
    parser.add_argument('--threads', type=int, default=4)
    add_game_arguments(parser)
    args = parser.parse_args(argv)
    torch.set_num_threads(args.threads)
    if args.output.exists():
        raise FileExistsError(f'{args.output} exists; query states are never overwritten')
    if args.paths <= 0 or args.substeps <= 0:
        raise ValueError('paths and substeps must be positive')
    started = time.time()
    sol = load_fd(args.fd)
    config = general_game(args)
    if not same_game(sol.game, config):
        raise ValueError(f'{args.fd}: not the four-player general CRRA game expected ({describe(config)}); the FD '
                         f'run has {describe(sol.game)}')
    median, log_std = math.exp(config.initial_mean), config.initial_std
    print(f'Visited states: {args.paths} FD-equilibrium paths from the initial law (median {median:g}, '
          f'log-sd {log_std:g}); risk aversions {list(sol.game.risk_aversions)}', flush=True)
    states, below = visited_states(sol, args.paths, args.substeps, args.seed, median, log_std)
    x_all = torch.cat([states[k] for k in range(QUERY)])
    low = int((x_all < .05).any(1).sum())
    saved = dict(states=[states[k] for k in range(QUERY)], source=str(args.fd), substeps=args.substeps,
                 seed=args.seed, steps_below_x_min=below, game=game_record(sol.game),
                 initial=dict(median=median, log_std=log_std), paths=args.paths,
                 fd_grid=dict(points=sol.grid.points, time_steps=sol.grid.time_steps, z_min=sol.grid.z_min,
                              z_max=sol.grid.z_max))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_name(args.output.name + '.tmp')
    torch.save(saved, tmp)
    tmp.replace(args.output)
    summary = dict(output=str(args.output), states=int(x_all.shape[0]), low_states=low, steps_below_x_min=below,
                   seconds=time.time() - started, **{k: saved[k] for k in ('source', 'seed', 'substeps', 'game')})
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()

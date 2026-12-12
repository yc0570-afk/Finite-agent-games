"""Solve the general CRRA game by the log-wealth FD reference (default: all four players).

The game parameters come from GameConfig.four_player_crra_general (the same model as
`run_crra --model general`; from package 20261203a risk aversions 0.2, 0.4, 0.6, 0.8; from 20261204a the
low-wealth penalty M = 10 below L = 0.2 in the terminal utility; from 20261204b --ruin-penalty M and
--ruin-threshold L set another penalty, recorded in identity.json, so that a resume with other values is refused);
--players selects a subset (e.g. 0 3 for the two-player validation game). The output directory receives identity.json, layer_XXXXX.pt (float32
actions and values at t = k T / store_steps), state.pt (float64 checkpoint) and
summary.json. A run paused by --max-seconds continues with --resume and the same flags.

Example (from the CRRA directory):
  python -m scripts.run_fd_general --output /scratch/.../fd_general_p41_m128 --points 41 --time-steps 128
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import platform
import sys
import time

import torch

from finite_player_mining.fd_general import SCHEMES, FDGame, FDGrid, SolveOptions, solve
from finite_player_mining.model import CRRA_INITIAL_LOG_STD, CRRA_INITIAL_MEDIAN
from scripts.fd_reference import add_game_arguments, general_game


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--points', type=int, required=True, help='Grid nodes per player axis')
    parser.add_argument('--time-steps', type=int, required=True)
    parser.add_argument('--store-steps', type=int, default=16, help='Store layers at t = k T / store_steps')
    parser.add_argument('--x-min', type=float, default=1e-4)
    parser.add_argument('--x-max', type=float, default=10.)
    parser.add_argument('--scheme', choices=SCHEMES, default='upwind2')
    parser.add_argument('--players', type=int, nargs='+', default=None)
    parser.add_argument('--initial-median', type=float, default=CRRA_INITIAL_MEDIAN,
                        help='not used by the FD solve itself (the HJB system does not depend on the initial law)')
    parser.add_argument('--initial-log-std', type=float, default=CRRA_INITIAL_LOG_STD)
    parser.add_argument('--chunk', type=int, default=1 << 15)
    parser.add_argument('--threads', type=int, default=2)
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--max-seconds', type=float)
    parser.add_argument('--checkpoint-every', type=int, default=8)
    add_game_arguments(parser)
    args = parser.parse_args()
    torch.set_num_threads(args.threads)
    config = general_game(args, args.initial_median, args.initial_log_std)
    game = FDGame.from_game_config(config, args.players)
    grid = FDGrid(math.log(args.x_min), math.log(args.x_max), args.points, args.time_steps)
    options = SolveOptions(scheme=args.scheme, store_steps=args.store_steps, chunk=args.chunk)
    nodes = args.points ** game.n
    print(f'FD general CRRA: players {args.players or list(range(game.n))}, risk aversions '
          f'{list(game.risk_aversions)}, costs {list(game.costs)}, reward {game.reward:g}, '
          f'block rate {game.block_rate:g}, '
          f'low-wealth penalty M={game.ruin_penalty:g} below L={game.ruin_threshold:g}, '
          f'{nodes:,} nodes, h={grid.h:.4f}, '
          f'dt={game.horizon / args.time_steps:.5f}, scheme {args.scheme}, threads {args.threads}', flush=True)
    started = time.time()
    out = solve(game, grid, options, output=args.output, resume=args.resume, max_seconds=args.max_seconds,
                checkpoint_every=args.checkpoint_every, log=lambda *a: print(*a, flush=True))
    elapsed = time.time() - started
    run_log = args.output / 'runs.jsonl'
    with run_log.open('a') as f:
        f.write(json.dumps(dict(status=out['status'], seconds=elapsed, resume=args.resume, argv=sys.argv[1:],
                                python=platform.python_version(), torch=torch.__version__)) + '\n')
    if out['status'] == 'complete':
        print(f'FD study complete: {args.output}', flush=True)
        print(json.dumps(out['summary'], indent=2), flush=True)
    else:
        print(f'FD study paused: {args.output} (resume with --resume and the same flags)', flush=True)


if __name__ == '__main__':
    main()

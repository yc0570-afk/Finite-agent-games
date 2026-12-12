#!/usr/bin/env python3
"""Names, game flags and FD grids of the four-player CRRA games in the setting of Li, Reppen and Sircar (2024,
Management Science 70(4), doi:10.1287/mnsc.2023.4798), package 20261210a: no low-wealth penalty, scaled critics,
initial wealth N(90, 5^2) for every miner. Standard library only.

Units: the horizon T = 90 days is the unit of time and 1e4 of the paper's hash units the unit of effort, so that
  block rate  K' = 4 x 90 / (1001 x 0.007) = 51.377 blocks per unit time: the paper's rate per miner,
              1 / ((M + 1) K^-1) = 0.1427 blocks per day (M = 1000 other miners, K^-1 = 0.007 days), times 4 miners;
  reward      r = 3 (the paper's);
  cost        c' = 2e-5 x 90 x 1e4 = 18 per unit effort and unit time (the paper's c = 2e-5 per day).
The game is the same in these units as in the paper's: only effort and time are measured in other units.
  A  the paper's miners: costs 18, 18, 18, 18 and risk aversions 0.8, 0.8, 0.8, 0.8;
  B  costs 18 x (1, 1.5, 1.25, 3.25) = 18, 27, 22.5, 58.5 (the paper's c times the ratios of the preset costs
     0.2, 0.3, 0.25, 0.65) and risk aversions 0.2, 0.4, 0.6, 0.8.
The FD grid is log-spaced from X_MIN = 50 to X_MAX = 230: blocks raise wealth by 3 at a rate of up to about 24 per
unit time, so wealth moves much further from 90 than in the wealth-90 games of package 20261208a. On FD-equilibrium
paths of game B (a p21 FD on 40-260, 4000 paths, Poisson blocks) wealth stayed between 63.5 and 188.0.

  python3 della/paper_setting_names.py FD_ROOT GAME names
      one line: TAG X_MIN X_MAX FD_P31 FD_P41 FD_P61 QUERY_STATES COMPARE RUN PLOTS
  python3 della/paper_setting_names.py FD_ROOT GAME flags
      one line: the game flags of scripts.run_fd_general, scripts.make_query_states, scripts.fp_fd_compare and
      della/submit_damped.sh (always --ruin-penalty 0 --ruin-threshold 0)
  python3 della/paper_setting_names.py FD_ROOT GAME fd
      one line per FD grid: OUTPUT MEM_GB CPUS POINTS TIME_STEPS JOB_NAME
  python3 della/paper_setting_names.py FD_ROOT cara PLAYERS GAME run|flags
      package 20261210b, the CARA versions (PLAYERS 4 or 10; GAME A-align, A-preset, B-align or B-preset): the run
      folder, or the game flags of della/submit_damped.sh (no penalty flags: the CARA game has no penalty)
  python3 della/paper_setting_names.py job PREFIX PATH
      the job name PREFIX-<first 10 hex digits of the SHA-256 of the resolved PATH>

GAME is A or B. Files under FD_ROOT, with TAG paperA or paperB: fd_general_4p_{tag}_pen0_{grid}_v1 (grid p31_m64,
p41_m64, p61_m128), fd_query_states_{tag}_pen0_p61.pt, fp_fd_compare_crra_{tag}_pen0_scaled_v1,
fpg4_crra_{tag}_pen0_scaled_eta05_mixed_phys_seed0_v1 and the figures folder actor_trajectories_paper_setting_v1 (both
games). Every path is printed resolved (as submit_damped.sh resolves its output).

CARA versions (package 20261210b, della/submit_paper_setting_cara.sh): the same reward, initial wealth and costs per miner
and the same block rate per miner, K' = PLAYERS x 90 / (1001 x 0.007) (128.443 for ten players), with exponential
utility; GAME picks the costs and the absolute risk aversions:
  A  costs 18 for every miner;            B  costs 18, 27, 22.5, 58.5 (four) or 18, 19, ..., 27 (ten: 18 times the
                                             ratios of the ten-player preset costs 0.2, ..., 0.3);
  -align   the CRRA risk aversions over the initial wealth 90 (the paper's 0.8 / 90 for A; for B the CRRA presets
           0.2, 0.4, 0.6, 0.8 or 0.2, ..., 0.8 (ten), over 90): absolute risk aversion of the CRRA miner at 90, so
           the analytic Nash is the local-CARA reference of the CRRA runs;
  -preset  the CARA presets' own risk aversions (0.25, 0.5, 0.375, 0.75; ten: 0.25, ..., 0.75), not passed: a stress
           test, the CARA value varies by e^20 to e^30 over the wealth the game reaches.
Runs fpp{PLAYERS}_cara_paper{A|B}_g{align|preset}_scaled_eta05_mixed_seed0_v1; figures actor_trajectories_paper_setting_cara_v1.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import sys

DAYS, OTHER_MINERS, BLOCK_TIME_DAYS, PLAYERS = 90, 1000, 0.007, 4
BLOCK_RATE = PLAYERS * DAYS / ((OTHER_MINERS + 1) * BLOCK_TIME_DAYS)      # 51.37719423433709
REWARD = 3.
COST_PER_DAY, EFFORT_UNIT = 2e-5, 1e4                                     # c' = 2e-5 x 90 x 1e4 = 18
WEALTH_MEAN, WEALTH_STD = 90., 5.
GAMES = {'A': (('18', '18', '18', '18'), ('0.8', '0.8', '0.8', '0.8')),
         'B': (('18', '27', '22.5', '58.5'), ('0.2', '0.4', '0.6', '0.8'))}
X_MIN, X_MAX = 50., 230.
GRIDS = (('p31_m64', 31, 64, 16, 8), ('p41_m64', 41, 64, 16, 8), ('p61_m128', 61, 128, 32, 16))
FIGURES = 'actor_trajectories_paper_setting_v1'
CARA_FIGURES = 'actor_trajectories_paper_setting_cara_v1'
CARA_GAMES = ('A-align', 'A-preset', 'B-align', 'B-preset')
CARA_PLAYERS = (4, 10)


def job_name(prefix, output):
    return f'{prefix}-' + hashlib.sha256(str(Path(output).expanduser().resolve()).encode()).hexdigest()[:10]


def flags(game):
    """The game flags (no penalty, ever)."""
    costs, gammas = GAMES[game]
    return ['--costs', ','.join(costs), '--risk-aversions', ','.join(gammas), '--reward', format(REWARD, 'g'),
            '--block-rate', repr(BLOCK_RATE), '--initial-wealth-mean', format(WEALTH_MEAN, 'g'),
            '--initial-wealth-std', format(WEALTH_STD, 'g'), '--ruin-penalty', '0', '--ruin-threshold', '0']


def block_rate(players):
    """K' for PLAYERS miners: the paper's block rate per miner, 90 / (1001 x 0.007) per 90 days, times PLAYERS."""
    return players * DAYS / ((OTHER_MINERS + 1) * BLOCK_TIME_DAYS)


def _evenly(low, high, count):
    """As finite_player_mining.model.evenly_spaced (the same floats)."""
    return [low + (high - low) * i / (count - 1) for i in range(count)]


def cara_game(players, game):
    """(costs, absolute risk aversions or None for the CARA preset's, block rate) of a CARA version."""
    if players not in CARA_PLAYERS or game not in CARA_GAMES:
        raise ValueError(f'players must be one of {CARA_PLAYERS} and the game one of {CARA_GAMES}')
    costs_set, gammas_set = game.split('-')
    if costs_set == 'A':
        costs = ['18'] * players
        crra = [0.8] * players
    else:
        costs = ['18', '27', '22.5', '58.5'] if players == 4 else [str(18 + i) for i in range(10)]
        crra = [.2, .4, .6, .8] if players == 4 else _evenly(.2, .8, 10)
    gammas = [repr(g / WEALTH_MEAN) for g in crra] if gammas_set == 'align' else None
    return costs, gammas, block_rate(players)


def cara_flags(players, game):
    """The game flags of a CARA version for della/submit_damped.sh (no penalty flags: CARA has no penalty)."""
    costs, gammas, rate = cara_game(players, game)
    flags = ['--costs', ','.join(costs)]
    if gammas is not None:
        flags += ['--risk-aversions', ','.join(gammas)]
    return flags + ['--reward', format(REWARD, 'g'), '--block-rate', repr(rate), '--initial-wealth-mean',
                    format(WEALTH_MEAN, 'g'), '--initial-wealth-std', format(WEALTH_STD, 'g')]


def cara_run(root, players, game):
    costs_set, gammas_set = game.split('-')
    return str(Path(f'{root}/fpp{players}_cara_paper{costs_set}_g{gammas_set}_scaled_eta05_mixed_seed0_v1').resolve())


def names(root, game):
    tag = f'paper{game}'
    path = lambda name: str(Path(f'{root}/{name}').resolve())
    return dict(tag=tag, fd=[path(f'fd_general_4p_{tag}_pen0_{grid}_v1') for grid, *_ in GRIDS],
                query=path(f'fd_query_states_{tag}_pen0_p61.pt'),
                compare=path(f'fp_fd_compare_crra_{tag}_pen0_scaled_v1'),
                run=path(f'fpg4_crra_{tag}_pen0_scaled_eta05_mixed_phys_seed0_v1'), plots=path(FIGURES))


def main(argv):
    if len(argv) == 3 and argv[0] == 'job':
        print(job_name(argv[1], argv[2]))
        return
    if len(argv) == 5 and argv[1] == 'cara':
        root, players, game, mode = argv[0].rstrip('/'), argv[2], argv[3], argv[4]
        if not root.startswith('/'):
            raise SystemExit('FD_ROOT must be an absolute path')
        if players not in ('4', '10') or game not in CARA_GAMES or mode not in ('run', 'flags'):
            raise SystemExit(__doc__.split('\n\n')[2])
        print(cara_run(root, int(players), game) if mode == 'run' else ' '.join(cara_flags(int(players), game)))
        return
    if len(argv) != 3 or argv[2] not in ('names', 'flags', 'fd'):
        raise SystemExit(__doc__.split('\n\n')[2])
    root, game, mode = argv[0].rstrip('/'), argv[1], argv[2]
    if not root.startswith('/'):
        raise SystemExit('FD_ROOT must be an absolute path')
    if game not in GAMES:
        raise SystemExit(f'GAME must be one of {", ".join(GAMES)}, got {game!r}')
    n = names(root, game)
    if mode == 'names':
        print(n['tag'], repr(X_MIN), repr(X_MAX), *n['fd'], n['query'], n['compare'], n['run'], n['plots'])
    elif mode == 'flags':
        print(*flags(game))
    else:
        for (grid, points, steps, memory, cpus), output in zip(GRIDS, n['fd']):
            print(output, memory, cpus, points, steps, job_name('fd', output))


if __name__ == '__main__':
    main(sys.argv[1:])

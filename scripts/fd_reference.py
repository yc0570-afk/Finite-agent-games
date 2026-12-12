"""Read the four-player general-CRRA finite-difference (FD) reference (runs of scripts.run_fd_general) and
measure errors against it. The functions are those of scripts/fd_general_compare.py of package 20261125a,
unchanged; that script also wrote the query states (fd_query_states_p61.pt) used by every comparison.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import torch

from finite_player_mining.fd_general import FDGame, FDSolution, _plain_interpolate
from finite_player_mining.model import (CRRA_RUIN_PENALTY, CRRA_RUIN_THRESHOLD, GameConfig, with_crra_parameters,
                                        with_initial_wealth, with_ruin_penalty)

DT = torch.float64
QUERY = 16                                   # query times t = k / 16, k = 0 .. 15


def load_fd(path):
    sol = FDSolution(path)
    ident = json.loads((Path(path) / 'identity.json').read_text())
    if not (Path(path) / 'summary.json').is_file():
        raise ValueError(f'{path}: FD run is not complete (summary.json missing)')
    M, store = sol.grid.time_steps, ident['options']['store_steps']
    if store % QUERY:
        raise ValueError(f'{path}: store_steps must be a multiple of {QUERY}')
    return sol


def fd_layer(sol, k):
    """Stored layer at t = k / QUERY (loaded on demand; drop it with forget())."""
    return sol.layer(k * sol.grid.time_steps // QUERY)


def forget(sol):
    sol._layers.clear()


def fd_actions(sol, k, x):
    layer = fd_layer(sol, k)
    A = layer['actions'].to(DT).T.reshape((sol.game.n,) + sol.ops.shape)
    zc = x.log().clamp(sol.grid.z_min, sol.grid.z_max)
    a = _plain_interpolate(sol.ops, A, zc).T.clamp_min(0)
    # Below x_min a player's spending rate (not effort) is held, as in the FD closure.
    return a * (x / math.exp(sol.grid.z_min)).clamp_max(1.)


def add_ruin_arguments(parser):
    """--ruin-penalty M and --ruin-threshold L (package 20261204b): the low-wealth penalty M ((L - x)_+ / L)^4 of
    the game expected (or solved); both or neither, default the preset (M = 10, L = 0.2)."""
    parser.add_argument('--ruin-penalty', type=float, default=None,
                        help=f'M of the low-wealth penalty (default: the preset, {CRRA_RUIN_PENALTY:g}); give together '
                             'with --ruin-threshold')
    parser.add_argument('--ruin-threshold', type=float, default=None,
                        help=f'L of the low-wealth penalty (default: the preset, {CRRA_RUIN_THRESHOLD:g}); give '
                             'together with --ruin-penalty')


def _float_list(text):
    try:
        return tuple(float(v) for v in text.split(','))
    except ValueError:
        raise argparse.ArgumentTypeError(f'expected comma-separated numbers, got {text!r}')


def add_game_arguments(parser):
    """The penalty options (add_ruin_arguments) and, package 20261204c, --costs and --risk-aversions (four values,
    comma-separated; default the preset: costs 0.2, 0.3, 0.25, 0.65, risk aversions 0.2, 0.4, 0.6, 0.8); package
    20261208a: --initial-wealth-mean and --initial-wealth-std (initial wealth N(mean, sd^2); default the preset
    lognormal law). The FD solve itself does not depend on the initial law; the query states do."""
    add_ruin_arguments(parser)
    parser.add_argument('--costs', type=_float_list, default=None,
                        help='the four costs, comma-separated (default: the preset)')
    parser.add_argument('--risk-aversions', type=_float_list, default=None,
                        help='the four relative risk aversions in (0, 1), comma-separated (default: the preset)')
    parser.add_argument('--reward', type=float, default=None,
                        help='the reward r of a block (default: the preset, 0.5; package 20261210a)')
    parser.add_argument('--block-rate', type=float, default=None,
                        help='the block rate K, blocks per unit time (default: the preset, 2; package 20261210a)')
    parser.add_argument('--initial-wealth-mean', type=float, default=None,
                        help='initial wealth N(mean, sd^2) for every miner (default: the preset lognormal law); give '
                             'together with --initial-wealth-std')
    parser.add_argument('--initial-wealth-std', type=float, default=None,
                        help='its standard deviation; give together with --initial-wealth-mean')


def general_game(args, initial_median=None, initial_log_std=None):
    """GameConfig.four_player_crra_general (initial law: the preset unless given) with the penalty of
    --ruin-penalty and --ruin-threshold and the --costs and --risk-aversions, if given."""
    law = {} if initial_median is None else dict(initial_median=initial_median, initial_log_std=initial_log_std)
    config = with_ruin_penalty(GameConfig.four_player_crra_general(**law), args.ruin_penalty, args.ruin_threshold)
    config = with_crra_parameters(config, getattr(args, 'costs', None), getattr(args, 'risk_aversions', None),
                                  getattr(args, 'reward', None), getattr(args, 'block_rate', None))
    return with_initial_wealth(config, getattr(args, 'initial_wealth_mean', None),
                               getattr(args, 'initial_wealth_std', None))


def initial_law_record(config):
    """The initial law recorded with query states: {median, log_std} for the lognormal law (as every earlier
    package), {law: 'gaussian', mean, std} for the Gaussian law of package 20261208a."""
    if config.initial_law == 'lognormal':
        return dict(median=math.exp(config.initial_mean), log_std=config.initial_std)
    if config.initial_law == 'gaussian':
        return dict(law='gaussian', mean=float(config.initial_mean), std=float(config.initial_std))
    raise ValueError(f'no query states for the {config.initial_law} initial law')


def same_initial_law(record, config):
    """True if a query-state file's initial law (initial_law_record) is the law of config."""
    expected = initial_law_record(config)
    if set(record) != set(expected):
        return False
    return all(record[k] == v if isinstance(v, str) else math.isclose(record[k], v, rel_tol=1e-12)
               for k, v in expected.items())


def sample_initial_law(record, paths, n, generator):
    """paths x n initial states from a recorded initial law (one standard normal draw per state, as before)."""
    normal = torch.randn(paths, n, generator=generator, dtype=DT)
    if record.get('law') == 'gaussian':
        x = record['mean'] + record['std'] * normal
        if (x <= 0).any():
            raise FloatingPointError('nonpositive Gaussian initial wealth')
        return x
    return torch.exp(math.log(record['median']) + record['log_std'] * normal)


def describe(game):
    """One line naming a game's costs, risk aversions and penalty (FDGame or GameConfig), and its reward and block
    rate when they are not the preset's 0.5 and 2 (package 20261210a)."""
    text = (f"costs {'/'.join(format(v, 'g') for v in game.costs)}, risk aversions "
            f"{'/'.join(format(v, 'g') for v in game.risk_aversions)}, low-wealth penalty M = {game.ruin_penalty:g} "
            f"below L = {game.ruin_threshold:g}")
    if (float(game.reward), float(game.block_rate)) != (0.5, 2.):
        text += f", reward {float(game.reward):g}, block rate {float(game.block_rate):g}"
    return text


def same_game(fd_game: FDGame, config: GameConfig):
    ref = FDGame.from_game_config(config)
    return all(getattr(ref, f) == getattr(fd_game, f) for f in
               ('costs', 'risk_aversions', 'block_rate', 'reward', 'horizon', 'ruin_penalty', 'ruin_threshold'))


def errors(pred, ref):
    """Per-player RMS error, relative error and pooled relative error."""
    d = pred - ref
    rms = d.square().mean(0).sqrt()
    scale = ref.square().mean(0).sqrt()
    # A player whose reference effort is essentially zero (player 4 here) has no
    # meaningful relative error: report None and read its absolute RMS instead.
    relative = [float(r / s) if float(s) > 1e-6 else None for r, s in zip(rms, scale)]
    return dict(rms=rms.tolist(), ref_rms=scale.tolist(), relative=relative,
                pooled_relative=float(d.square().mean().sqrt() / ref.square().mean().sqrt()))

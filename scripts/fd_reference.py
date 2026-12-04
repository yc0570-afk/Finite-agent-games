"""Read the four-player general-CRRA finite-difference (FD) reference (runs of scripts.run_fd_general) and
measure errors against it. The functions are those of scripts/fd_general_compare.py of package 20261125a,
unchanged; that script also wrote the query states (fd_query_states_p61.pt) used by every comparison.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import torch

from finite_player_mining.fd_general import FDGame, FDSolution, _plain_interpolate
from finite_player_mining.model import GameConfig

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

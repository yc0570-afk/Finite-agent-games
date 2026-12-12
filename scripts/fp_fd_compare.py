"""Compare damped fictitious-play runs of the four-player general CRRA game with the FD reference.

Run where the data are (Della scratch); nothing is trained or changed. The query states must already exist
(made once per FD reference by scripts.make_query_states: 64000 states at t = k/16), so every comparison
uses exactly the same states. Package 20261203a: the general CRRA game has risk aversions 0.2, 0.4, 0.6, 0.8;
the FD runs and the query states must be of that game (the query-state file records its game, and files
without that record, such as fd_query_states_p61.pt of the old game, are refused). Package 20261203b: the
initial law is lognormal with mean 1 and sd 0.5; the FD runs do not depend on it (FD runs of 20261203a are
used as they are), the query states do, and query states of another initial law are refused. Package
20261204a: the terminal utility has the low-wealth penalty M ((L - x)_+ / L)^4 (M = 10, L = 0.2); FD runs, query
states and fictitious-play runs without it (or with another M, L) are refused, as another game. Package
20261204b: --ruin-penalty M --ruin-threshold L name the penalty of the game compared (default the preset, M = 10,
L = 0.2); the FD runs, the query states and every run must have it. Package 20261209b: query states of packages
20261203b-20261204a, whose game record predates the penalty fields, are read as states of the game without the
penalty (their games had none), so the wealth-one game without the penalty (--ruin-penalty 0 --ruin-threshold 0)
is compared on exactly the states of package 20261203b (fd_query_states_g0208_m1s05_p61.pt).

For each run (this package, or a damped run of package 20261125a) these policies are evaluated:
  simultaneous_final               the damped mixture profile after the last round (the output)
  simultaneous_previous_round      the mixture profile after the round before
  simultaneous_last_best_responses the last best response of every player
and, in a separate table, the mixture profile after every completed round. A last table (package 20261129a)
splits the error of the final mixture by player, by the player's own wealth and by whether the FD effort of that
player is above 1e-3 (FD participation) at the state.
Errors per player: RMS(a - a_FD) and RMS(a - a_FD) / RMS(a_FD); "all" pools the four players, "1-3" pools
players 1-3 (in the old game player 4 barely mined in the FD equilibrium; check the FD action RMS line of
the report before reading a player's relative error, and read the absolute RMS of a player that barely mines).

Usage (from the CRRA directory):
  python -m scripts.fp_fd_compare --output OUT --fd FD_COARSE FD_MID FD_FINEST \
      --runs RUN [RUN ...] --query-states /path/fd_query_states_g0208_m1s05_pen10_p61.pt
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import time

import torch

from finite_player_mining.fictitious_play import coordinates_label, load_run_profiles
from scripts.fd_reference import (DT, QUERY, add_game_arguments, describe, errors, fd_actions, forget, general_game,
                                  initial_law_record, load_fd, same_game, same_initial_law)
from scripts.make_query_states import game_record

EVERY_ROUND = re.compile(r'simultaneous_round_\d+')


@torch.no_grad()
def evaluate(profile, t, x, chunk=8192):
    return torch.cat([profile(t[s:s + chunk], x[s:s + chunk]).double() for s in range(0, len(x), chunk)])


WEALTH_BINS = ((0., .05), (.05, .2), (.2, .5), (.5, float('inf')))
FD_ACTIVE = 1e-3


def wealth_bins(config):
    """Own-wealth bins of the breakdown: WEALTH_BINS (lognormal law), or below mean - sd, mean - sd to mean, mean to
    mean + sd and above (Gaussian law, package 20261208a)."""
    if config.initial_law != 'gaussian':
        return WEALTH_BINS
    m, s = float(config.initial_mean), float(config.initial_std)
    return ((0., m - s), (m - s, m), (m, m + s), (m + s, float('inf')))


def breakdown(a, a_ref, x, bins=WEALTH_BINS):
    """Errors of every player by own-wealth bin and FD participation (a_FD > FD_ACTIVE)."""
    rows = []
    for i in range(a.shape[1]):
        for lo, hi in bins:
            in_bin = (x[:, i] >= lo) & (x[:, i] < hi)
            for label, mask in (('FD active', in_bin & (a_ref[:, i] > FD_ACTIVE)),
                                ('FD inactive', in_bin & (a_ref[:, i] <= FD_ACTIVE))):
                count = int(mask.sum())
                if count == 0:
                    continue
                d, r = a[mask, i] - a_ref[mask, i], a_ref[mask, i]
                ref = float(r.square().mean().sqrt())
                rows.append(dict(player=i + 1, wealth=[lo, hi], fd=label, states=count,
                                 abs_rms=float(d.square().mean().sqrt()),
                                 relative=float(d.square().mean().sqrt()) / ref if ref > 0 else None,
                                 mean=float(a[mask, i].mean()), fd_mean=float(r.mean())))
    return rows


ACTIVE_RMS = .01                 # FD-active players: FD action RMS on the query states above this (package 20261204c)
ACTIVE = []                      # set in main from the finest FD run


def _with_pooled(row):
    """Add the error pooled over players 1-3 (player 4 barely mines in the FD equilibrium of the preset game) and,
    package 20261204c, over the FD-active players (FD action RMS on all query states above ACTIVE_RMS)."""
    if ACTIVE:
        rms_a, ref_a = [row['rms'][i] for i in ACTIVE], [row['ref_rms'][i] for i in ACTIVE]
        row['pooled_relative_active'] = (sum(v * v for v in rms_a) / max(sum(v * v for v in ref_a), 1e-300)) ** .5
    rms, ref = row['rms'][:3], row['ref_rms'][:3]
    row['pooled_relative_players_1_3'] = (sum(v * v for v in rms) / sum(v * v for v in ref)) ** .5
    return row


PENALTY_FIELDS = ('ruin_penalty', 'ruin_threshold')


def recorded_game(saved):
    """The game record of a query-state file, with the penalty fields of package 20261204b added as 0 when the
    record has none of them (query states of packages 20261203b-20261204a, made before the penalty existed)."""
    record = saved.get('game')
    if isinstance(record, dict) and not any(f in record for f in PENALTY_FIELDS):
        return dict(record, **{f: 0. for f in PENALTY_FIELDS})
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--fd', nargs='+', required=True, type=Path, help='FD runs, finest LAST')
    parser.add_argument('--runs', nargs='+', required=True, type=Path, help='fictitious-play output folders')
    parser.add_argument('--query-states', required=True, type=Path)
    parser.add_argument('--threads', type=int, default=4)
    parser.add_argument('--allow-incomplete', action='store_true',
                        help='also compare runs that are not complete (package 20261204c refuses them by default)')
    add_game_arguments(parser)
    args = parser.parse_args(argv)
    torch.set_num_threads(args.threads)
    if not args.query_states.is_file():
        raise FileNotFoundError('The saved query states are required, so that every comparison uses identical states')
    args.output.mkdir(parents=True, exist_ok=True)
    started = time.time()
    finest = load_fd(args.fd[-1])
    general = general_game(args)
    if not same_game(finest.game, general):
        raise ValueError(f'The finest FD run is not the four-player general CRRA game expected ({describe(general)}); '
                         f'the FD run has {describe(finest.game)}')
    saved = torch.load(args.query_states, weights_only=True)
    if recorded_game(saved) != game_record(finest.game):
        raise ValueError(f'{args.query_states}: query states of another game (or made before package 20261203a, '
                         'which recorded no game); make them from this FD reference with scripts.make_query_states')
    law = saved.get('initial') or {}
    if not same_initial_law(law, general):
        raise ValueError(f'{args.query_states}: query states of another initial law ({law}); this comparison expects '
                         f'{initial_law_record(general)} (package 20261203b: lognormal with mean 1, sd 0.5; package '
                         '20261208a: --initial-wealth-mean, --initial-wealth-std); make them with '
                         'scripts.make_query_states of this package')
    states = {k: saved['states'][k] for k in range(QUERY)}
    paths = int(states[0].shape[0])
    x_all = torch.cat([states[k] for k in range(QUERY)])
    t_all = torch.cat([torch.full((paths, 1), k / QUERY, dtype=DT) for k in range(QUERY)])
    low = (x_all < .05).any(1)
    print(f'{x_all.shape[0]} query states from {args.query_states}; {int(low.sum())} with some wealth below 0.05',
          flush=True)

    def fd_eval(sol):
        out = []
        for k in range(QUERY):
            out.append(fd_actions(sol, k, states[k]))
            forget(sol)
        return torch.cat(out)

    a_ref = fd_eval(finest)
    ACTIVE[:] = [i for i, v in enumerate(a_ref.square().mean(0).sqrt().tolist()) if v > ACTIVE_RMS]
    report = dict(fd_runs=[str(p) for p in args.fd], finest=str(args.fd[-1]),
                  query_states=str(args.query_states), states=int(x_all.shape[0]), low_states=int(low.sum()),
                  query_blocks=saved.get('blocks', 'bernoulli'),
                  game=dict(ruin_penalty=finest.game.ruin_penalty, ruin_threshold=finest.game.ruin_threshold,
                            costs=list(finest.game.costs), risk_aversions=list(finest.game.risk_aversions),
                            reward=float(finest.game.reward), block_rate=float(finest.game.block_rate)),
                  active_players=[i + 1 for i in ACTIVE], active_rms_threshold=ACTIVE_RMS,
                  fd_convergence={}, runs={})
    for path in args.fd[:-1]:
        sol = load_fd(path)
        if not same_game(sol.game, general):
            raise ValueError(f'{path}: different game')
        report['fd_convergence'][str(path)] = dict(points=sol.grid.points, time_steps=sol.grid.time_steps,
                                                   actions=errors(fd_eval(sol), a_ref))
        del sol
    for run in args.runs:
        config, game, profiles, completed = load_run_profiles(run, every_round=True)
        if config.players != 4:
            raise ValueError(f'{run}: FD references exist only for the four-player game')
        if config.model != 'crra':
            raise ValueError(f'{run}: not a general-CRRA fictitious-play run')
        if not same_game(finest.game, game.config):
            raise ValueError(f'{run}: a run of another game ({describe(game.config)}); the FD reference has '
                             f'{describe(finest.game)}')
        if not same_initial_law(law, game.config):
            raise ValueError(f'{run}: a run of another initial law ({initial_law_record(game.config)}); the query '
                             f'states have {law}')
        status = json.loads((Path(run) / 'report.json').read_text()).get('status')
        if status != 'complete' and not args.allow_incomplete:
            raise ValueError(f'{run}: not complete (status {status!r}); compare it once it is complete, or pass '
                             '--allow-incomplete')
        rows = dict(completed_rounds=completed, status=status, outer_damping=config.outer_damping,
                    pg_step=config.pg_step, sobolev_beta=config.sobolev_beta, actor_form=config.actor_form,
                    sobolev_coordinates=config.sobolev_coordinates,
                    score_validation_games=config.score_validation_games,
                    actor_latent_weight=config.actor_latent_weight, exp_near_zero=config.exp_near_zero,
                    exp_near_zero_effort=config.exp_near_zero_effort,
                    actor_init=getattr(config, 'actor_init', 'constant'),
                    exp_loss=getattr(config, 'exp_loss', 'mixed'),
                    sobolev_weighting=getattr(config, 'sobolev_weighting', 'none'),
                    sobolev_cutoff=getattr(config, 'sobolev_cutoff', .5),
                    sobolev_cutoff_power=getattr(config, 'sobolev_cutoff_power', 4.),
                    sobolev_control_variate=getattr(config, 'sobolev_control_variate', False), policies=[])
        for name, profile in profiles.items():
            a = evaluate(profile, t_all, x_all)
            if EVERY_ROUND.fullmatch(name):
                rows.setdefault('every_round', {})[name] = dict(actions=_with_pooled(errors(a, a_ref)))
                continue
            rows[name] = dict(actions=_with_pooled(errors(a, a_ref)),
                              actions_low=_with_pooled(errors(a[low], a_ref[low])) if low.any() else None,
                              actions_t0=_with_pooled(errors(a[:paths], a_ref[:paths])))
            if name == 'simultaneous_final':
                rows['breakdown_final'] = breakdown(a, a_ref, x_all, wealth_bins(general))
            rows['policies'].append(name)
            print(f'  {Path(run).name} {name}: relative RMS {rows[name]["actions"]["relative"]}, '
                  f'pooled {rows[name]["actions"]["pooled_relative"]:.4f}, players 1-3 '
                  f'{rows[name]["actions"]["pooled_relative_players_1_3"]:.4f}', flush=True)
        report['runs'][str(run)] = rows
    report['seconds'] = time.time() - started
    (args.output / 'report.json').write_text(json.dumps(report, indent=2))
    write_report(report, args.output)
    print(f'Report: {args.output / "report.md"}', flush=True)


def _pct(value):
    return 'n/a' if value is None else f'{100 * value:.2f}%'


def write_report(report, output):
    lines = ['# Damped fictitious play (general CRRA) against the four-player FD reference', '',
             (f"Game: low-wealth penalty M = {report['game']['ruin_penalty']:g} below "
              f"L = {report['game']['ruin_threshold']:g}." if (report.get('game') or {}).get('ruin_penalty')
              else 'Game: no low-wealth penalty.')
             + (f" Costs {'/'.join(format(v, 'g') for v in report['game']['costs'])}, risk aversions "
                f"{'/'.join(format(v, 'g') for v in report['game']['risk_aversions'])}."
                if (report.get('game') or {}).get('costs') else '')
             + (f" Reward {report['game']['reward']:g}, block rate {report['game']['block_rate']:g}."
                if (report.get('game') or {}).get('reward') not in (None, .5)
                or (report.get('game') or {}).get('block_rate') not in (None, 2.) else '')
             + (f" FD-active players (FD action RMS above {report['active_rms_threshold']:g}): "
                f"{', '.join(f'P{i}' for i in report['active_players'])}; \"active\" pools them."
                if report.get('active_players') is not None else ''), '',
             f"Finest FD run: `{report['finest']}`. Query states: `{report['query_states']}` "
             f"({report['states']} states, {report['low_states']} with some wealth below 0.05"
             + (f"; blocks sampled {report['query_blocks']}" if report.get('query_blocks', 'bernoulli') != 'bernoulli'
                else '')
             + '), the same states for every comparison with this FD reference.', '',
             'Relative error = RMS(a - a_FD) / RMS(a_FD) per player; "all" pools the four players, "1-3" players '
             '1-3. For a player that barely mines in the FD equilibrium (see the FD action RMS line below), read '
             'its absolute RMS.', '',
             '## FD self-convergence (difference to the finest run)', '',
             '| FD run | points | steps | action rel. error (players 1-4) | all |', '|---|---:|---:|---|---:|']
    for path, row in report['fd_convergence'].items():
        rel = ', '.join(_pct(v) for v in row['actions']['relative'])
        lines.append(f"| `{Path(path).name}` | {row['points']} | {row['time_steps']} | {rel} | "
                     f"{_pct(row['actions']['pooled_relative'])} |")
    lines += ['', '## Damped fictitious play against the finest FD run', '',
              '| Run | Policy | action rel. error (players 1-4) | all | 1-3 | active | abs. RMS (players 1-4) | '
              'low wealth: 1-3 | t = 0: 1-3 |', '|---|---|---|---:|---:|---:|---|---:|---:|']
    reference = None
    for run, rows in report['runs'].items():
        for name in rows['policies']:
            row = rows[name]
            reference = row['actions']['ref_rms']
            rel = ', '.join(_pct(v) for v in row['actions']['relative'])
            absolute = ', '.join(f'{v:.4f}' for v in row['actions']['rms'])
            low = row['actions_low'].get('pooled_relative_players_1_3') if row['actions_low'] else None
            critic = (', exp actors' if rows.get('actor_form') == 'exp' else '') + (
                f", Sobolev beta {rows['sobolev_beta']:g}" if rows.get('sobolev_beta') else '') + (
                ', log coordinates' if rows.get('sobolev_beta') and rows.get('sobolev_coordinates') == 'log' else '') + (
                f", coordinates {coordinates_label(rows.get('sobolev_coordinates'))}"
                if rows.get('sobolev_beta') and coordinates_label(rows.get('sobolev_coordinates', 'physical')) else '') + (
                ', validated score' if rows.get('sobolev_beta') and rows.get('score_validation_games') else '') + (
                f", label weight {rows['actor_latent_weight']:g}" if rows.get('actor_latent_weight', .3) != .3 else '') + (
                ', one-sided near-zero' if rows.get('exp_near_zero', 'floor') == 'one_sided' else '') + (
                f", {rows['actor_init']} start" if rows.get('actor_init', 'constant') != 'constant' else '') + (
                ', Poisson actor loss' if rows.get('exp_loss', 'mixed') == 'poisson' else '') + (
                f", cutoff weight c {rows.get('sobolev_cutoff', .5):g} k {rows.get('sobolev_cutoff_power', 4.):g}"
                if rows.get('sobolev_beta') and rows.get('sobolev_weighting', 'none') == 'cutoff' else '') + (
                ', utility weight' if rows.get('sobolev_beta') and rows.get('sobolev_weighting', 'none') == 'utility'
                else '') + (
                ', control variate' if rows.get('sobolev_beta') and rows.get('sobolev_control_variate') else '')
            lines.append(f"| `{Path(run).name}` (eta {rows['outer_damping']:g}{critic}, {rows['completed_rounds']} rounds, "
                         f"{rows['status']}) | {name} | {rel} | {_pct(row['actions']['pooled_relative'])} | "
                         f"{_pct(row['actions'].get('pooled_relative_players_1_3'))} | "
                         f"{_pct(row['actions'].get('pooled_relative_active'))} | {absolute} | "
                         f"{_pct(low)} | {_pct(row['actions_t0'].get('pooled_relative_players_1_3'))} |")
    lines += ['', f"FD action RMS on these states (players 1-4): {', '.join(f'{v:.4f}' for v in reference)}."
              if reference else '', '']
    rounds = {run: rows['every_round'] for run, rows in report['runs'].items() if rows.get('every_round')}
    if rounds:
        lines += ['## The mixture profile after every round', '',
                  '| Run | Round | players 1-3 rel. error | active | all | P4 abs. RMS |', '|---|---:|---:|---:|---:|---:|']
        for run, table in rounds.items():
            for name, row in sorted(table.items(), key=lambda item: int(item[0].rsplit('_', 1)[1])):
                lines.append(f"| `{Path(run).name}` | {name.rsplit('_', 1)[1]} | "
                             f"{_pct(row['actions']['pooled_relative_players_1_3'])} | "
                             f"{_pct(row['actions'].get('pooled_relative_active'))} | "
                             f"{_pct(row['actions']['pooled_relative'])} | {row['actions']['rms'][3]:.4f} |")
        lines.append('')
    splits = {run: rows['breakdown_final'] for run, rows in report['runs'].items() if rows.get('breakdown_final')}
    if splits:
        lines += ['## Final mixture by player, own wealth and FD participation', '',
                  f'FD active: FD effort of that player above {FD_ACTIVE:g} at the state. Relative error = RMS(a - a_FD) '
                  '/ RMS(a_FD) within the cell (not shown where the FD effort is about zero; read the absolute RMS).',
                  '', '| Run | Player | Own wealth | FD | States | Abs. RMS | Rel. error | Mean effort / FD mean |',
                  '|---|---:|---|---|---:|---:|---:|---|']
        for run, table in splits.items():
            for row in table:
                lo, hi = row['wealth']
                rel = _pct(row['relative']) if row['fd'] == 'FD active' and row['relative'] is not None else '-'
                lines.append(f"| `{Path(run).name}` | P{row['player']} | [{lo:g}, {hi:g}) | {row['fd']} | "
                             f"{row['states']} | {row['abs_rms']:.4f} | {rel} | {row['mean']:.4f} / {row['fd_mean']:.4f} |")
        lines.append('')
    (output / 'report.md').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()

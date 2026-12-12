"""Plot the learned effort of every player against time: along simulated games of the final profile and at the
common state where every miner holds the reference wealth, with the reference (package 20261208a).

Reference: the analytic Nash effort (constant in time and wealth) for CARA and linear runs; for a four-player general
CRRA run, the FD equilibrium (--fd, the finest FD run of the same game), evaluated at the same states at its stored
times t = k / 16. A CRRA run without an FD reference (ten players) has none; with --tullock (package 20261209a) its
panels show the risk-neutral Tullock efforts of the same costs instead, an approximation only (good where the
absolute risk aversion gamma / x is small, e.g. at wealth 90), and its numbers are distances to it, not errors.
The learned policy is the damped mixture after the last round (the output of the run).

For each run: RUN_NAME_trajectories.png (one panel per player: the median and the 5-95% band of a_i(t, X_t) over
--paths games of the learned profile, a few single games, the effort at the common state and the reference),
RUN_NAME_common_state.png (every player at the common state x_j = xbar) and RUN_NAME_trajectories.json (the
numbers in the figures and the errors against the reference).

Usage (from the CRRA directory; where the runs are, e.g. through della/submit_wealth_pipeline.sh):
  python -m scripts.plot_actor_trajectories --output OUT --runs RUN [RUN ...] [--fd FD_P61] [--tullock]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import time

import torch

from finite_player_mining.fictitious_play import analytic_nash, load_run_profiles, rng, tullock_actions
from finite_player_mining.model import initial_median
from finite_player_mining.simulator import simulate

DT = torch.float64
QUANTILES = (.05, .5, .95)
INACTIVE = 1e-6                    # a reference effort at or below this: the player does not mine


@torch.no_grad()
def efforts_along(profile, times, states, chunk=16384):
    """a(t_k, X_k) for every time index k and game: (steps + 1, games, n)."""
    out = torch.empty_like(states)
    for k, t in enumerate(times.tolist()):
        x = states[k]
        for s in range(0, len(x), chunk):
            out[k, s:s + chunk] = profile(torch.full((len(x[s:s + chunk]), 1), t, dtype=DT), x[s:s + chunk]).double()
    return out


def quantiles(values):
    """values (times, games) -> dict of q05, q50, q95 lists over games."""
    q = torch.quantile(values, torch.tensor(QUANTILES, dtype=DT), dim=1)
    return {f'q{int(round(100 * p)):02d}': q[j].tolist() for j, p in enumerate(QUANTILES)}


def fd_reference(fd_path, game):
    """The finest FD run of the same game (scripts.fd_reference); None if not given."""
    if fd_path is None:
        return None
    from scripts.fd_reference import QUERY, load_fd, same_game
    sol = load_fd(fd_path)
    if not same_game(sol.game, game.config):
        raise ValueError(f'{fd_path}: an FD run of another game')
    return sol, QUERY


def fd_along(sol, query, times, states):
    """FD effort at the stored times t = k / query that lie on the simulation grid: (indices, efforts)."""
    from scripts.fd_reference import fd_actions, forget
    steps = len(times) - 1
    if steps % query:
        raise ValueError(f'--steps must be a multiple of {query} to evaluate the FD reference')
    index = [k * steps // query for k in range(query)]
    out = []
    for k, j in enumerate(index):
        out.append(fd_actions(sol, k, states[j]))
        forget(sol)
    return index, torch.stack(out)


def plot_run(name, info, output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    n, t = info['players'], info['times']
    cols = 5 if n > 5 else (2 if n == 4 else n)
    rows = math.ceil(n / cols)
    height = 2.9 * rows + 1.3                        # panels, plus room for the title (0.5 in) and the legend (0.8 in)
    fig, axes = plt.subplots(rows, cols, figsize=(max(3.1 * cols, 7.5), height), sharex=True, squeeze=False)
    learned_color, reference_color = '#2a6fb0', '#111111'
    for i in range(n):
        ax = axes[i // cols][i % cols]
        p = info['per_player'][i]
        ax.fill_between(t, p['learned']['q05'], p['learned']['q95'], color=learned_color, alpha=.22, lw=0,
                        label='learned, 5-95% of games')
        for path in p['sample_paths']:
            ax.plot(t, path, color=learned_color, lw=.6, alpha=.45)
        ax.plot(t, p['learned']['q50'], color=learned_color, lw=1.8, label='learned, median of games')
        ax.plot(info['common_times'], p['common_state'], color='#d07a1e', lw=1.4, ls=':',
                label=f"learned at x = {info['reference_wealth']:g} (all miners)")
        if 'reference_value' in p:                      # analytic Nash, or the Tullock approximation (--tullock)
            approximate = info.get('reference_kind') == 'approximation'
            ax.axhline(p['reference_value'], color='#7a7a7a' if approximate else reference_color, lw=1.3,
                       ls=(0, (1.5, 1.5)) if approximate else '--', label=info['reference_label'])
        elif 'reference_times' in p:
            ft = p['reference_times']
            ax.plot(ft, p['reference']['q50'], color=reference_color, lw=1.3, ls='--', label='FD, median of games')
            ax.plot(ft, p['reference']['q05'], color=reference_color, lw=.8, ls=':', label='FD, 5% and 95%')
            ax.plot(ft, p['reference']['q95'], color=reference_color, lw=.8, ls=':')
            if 'fd_common_state' in p:
                ax.plot(ft, p['fd_common_state'], color='#d07a1e', marker='o', ms=2.5, lw=0,
                        label=f"FD at x = {info['reference_wealth']:g}")
        err = p['error']
        approximate = info.get('reference_kind') == 'approximation'
        if err.get('relative_rms') is not None:
            error = (f"relative RMS distance to Tullock {100 * err['relative_rms']:.2f}%" if approximate
                     else f"relative RMS error {100 * err['relative_rms']:.2f}%")
        elif err.get('abs_rms') is not None:
            error = (f"RMS distance {err['abs_rms']:.1e} (Tullock 0)" if approximate
                     else f"RMS error {err['abs_rms']:.1e} (reference 0)")
        else:
            error = ''
        title = f"player {i + 1}: c = {p['cost']:.3g}, $\\gamma$ = {p['risk_aversion']:.3g}"
        ax.set_title(title + (f'\n{error}' if error else ''), fontsize=9)
        ax.margins(y=.08)
        ax.spines[['top', 'right']].set_visible(False)
        ax.tick_params(labelsize=8.5)
        if i % cols == 0:
            ax.set_ylabel('effort $a_i(t, X_t)$', fontsize=9.5)
        if i // cols == rows - 1:
            ax.set_xlabel('time t', fontsize=9.5)
    for j in range(n, rows * cols):
        axes[j // cols][j % cols].set_visible(False)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=min(len(labels), 3 if cols < 5 else 5), frameon=False,
               fontsize=8.5, bbox_to_anchor=(.5, 0.))
    fig.suptitle(info['title'], fontsize=10.5 if cols < 5 else 11, wrap=True)
    fig.tight_layout(rect=(0, .8 / height, 1, 1 - .5 / height))
    path = output / f'{name}_trajectories.png'
    fig.savefig(path, dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    cmap = plt.get_cmap('tab10')
    for i in range(n):
        p = info['per_player'][i]
        color = cmap(i % 10)
        ax.plot(info['common_times'], p['common_state'], color=color, lw=1.6, label=f'player {i + 1}')
        if 'reference_value' in p:
            ax.axhline(p['reference_value'], color=color, lw=1., ls='--')
        elif 'fd_common_state' in p:
            ax.plot(p['reference_times'], p['fd_common_state'], color=color, lw=0, marker='o', ms=3)
    ax.set_xlabel('time t')
    ax.set_ylabel(f"effort $a_i(t, x)$ at x = {info['reference_wealth']:g} for all miners")
    ax.spines[['top', 'right']].set_visible(False)
    ref = {'analytic Nash': '; dashed: analytic Nash', 'none': ''}.get(
        info['reference'], '; dashed: risk-neutral Tullock, an approximation'
        if info.get('reference_kind') == 'approximation' else '; dots: FD')
    ax.set_title(f"{info['short_title']}: learned effort at the common state (solid{ref})", fontsize=10)
    ax.margins(y=.06)
    ax.legend(fontsize=8.5, frameon=False, loc='center left', bbox_to_anchor=(1.01, .5))
    fig.tight_layout()
    common = output / f'{name}_common_state.png'
    fig.savefig(common, dpi=200)
    plt.close(fig)
    return [path, common]


def analyse(run, fd_path, paths, steps, seed, sample_paths, common_points, tullock=False):
    config, game, profiles, completed = load_run_profiles(run, every_round=False)
    profile = profiles['simultaneous_final']
    n = game.n
    paths_out = simulate(game, profile, paths, steps, rng(seed))
    times, states = paths_out.times, paths_out.states
    learned = efforts_along(profile, times, states)                        # (steps + 1, games, n)
    if game.config.initial_law == 'gaussian':
        xbar = float(game.config.initial_mean)
        law = f"N({game.config.initial_mean:g}, {game.config.initial_std:g}$^2$)"
    else:
        xbar = initial_median(game.config)
        law = f"lognormal, median {xbar:.3g}"
    common_t = torch.linspace(0., float(game.config.horizon), common_points, dtype=DT)
    common_x = torch.full((common_points, n), xbar, dtype=DT)
    with torch.no_grad():
        common = profile(common_t[:, None], common_x).double()                 # (points, n)
    nash = analytic_nash(game)
    approx = None
    if nash is None and fd_path is None and tullock:
        approx = tullock_actions(game.config)        # risk-neutral efforts of the same costs and prize
    model = config.model
    info = dict(run=str(run), model=model, players=n, completed_rounds=completed, paths=paths, steps=steps, seed=seed,
                initial_law=law, reference_wealth=xbar, times=times.tolist(), common_times=common_t.tolist(),
                policy='damped mixture after the last round (simultaneous_final)', per_player=[])
    names = {'cara': 'CARA', 'linear': 'linear', 'crra': 'CRRA'}
    info['short_title'] = f"{n}-player {names[model]}"
    fd = None
    if nash is not None:
        info['reference'] = info['reference_label'] = 'analytic Nash'
    elif fd_path is not None:
        sol, query = fd_reference(fd_path, game)
        index, fd_values = fd_along(sol, query, times, states)              # (query, games, n)
        with torch.no_grad():
            fd_common = []
            from scripts.fd_reference import fd_actions, forget
            for k in range(query):
                fd_common.append(fd_actions(sol, k, torch.full((1, n), xbar, dtype=DT))[0])
                forget(sol)
            fd_common = torch.stack(fd_common)                                 # (query, n)
        fd = (index, fd_values, fd_common)
        info['reference'] = f'FD ({fd_path})'
    elif approx is not None:
        info['reference'] = 'risk-neutral Tullock (approximation)'
        info['reference_label'] = 'risk-neutral Tullock (approx.)'
        info['reference_kind'] = 'approximation'
    else:
        info['reference'] = 'none'
    g = torch.Generator().manual_seed(seed + 1)
    shown = torch.randperm(paths, generator=g)[:sample_paths]
    for i in range(n):
        a = learned[:, :, i]
        row = dict(player=i + 1, cost=float(game.config.costs[i]), risk_aversion=float(game.config.risk_aversions[i]),
                   learned=quantiles(a), sample_paths=a[:, shown].T.tolist(), common_state=common[:, i].tolist(),
                   mean_effort=float(a.mean()))
        if nash is not None or approx is not None:
            theta = float((nash if nash is not None else approx)[i])
            d = a - theta
            row.update(reference_value=theta,
                       error=dict(abs_rms=float(d.square().mean().sqrt()),
                                  relative_rms=(float(d.square().mean().sqrt()) / theta if theta > INACTIVE else None),
                                  common_state_max_abs=float((common[:, i] - theta).abs().max())))
        elif fd is not None:
            index, fd_values, fd_common = fd
            ref = fd_values[:, :, i]
            mine = a[index]
            d = mine - ref
            scale = float(ref.square().mean().sqrt())
            row.update(reference_times=[float(times[j]) for j in index], reference=quantiles(ref),
                       fd_common_state=fd_common[:, i].tolist(),
                       error=dict(abs_rms=float(d.square().mean().sqrt()),
                                  relative_rms=(float(d.square().mean().sqrt()) / scale if scale > INACTIVE else None)))
        else:
            row['error'] = {}
        info['per_player'].append(row)
    errors = [r['error'] for r in info['per_player']]
    active = [e['relative_rms'] for e in errors if e.get('relative_rms') is not None]
    info['pooled_note'] = ('relative RMS over games and times of (learned - reference) / RMS(reference), for the '
                           'players whose reference effort exceeds 1e-6')
    versus = '' if info['reference'] == 'none' else ' vs ' + info['reference'].split(' (')[0] + (
        ' (an approximation)' if approx is not None else '')
    info['title'] = (f"{info['short_title']}, initial wealth {law}: learned effort on {paths} simulated games "
                     f"({completed} rounds){versus}")
    return info, active


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--runs', nargs='+', required=True, type=Path, help='fictitious-play output folders')
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--fd', type=Path, default=None,
                        help='finest FD run of the four-player general CRRA game (reference of CRRA runs)')
    parser.add_argument('--tullock', action='store_true',
                        help='runs without an analytic or FD reference (ten-player CRRA): draw the risk-neutral Tullock '
                             'efforts of the same costs, an approximation (package 20261209a)')
    parser.add_argument('--paths', type=int, default=2000)
    parser.add_argument('--steps', type=int, default=64, help='time steps of the simulated games (multiple of 16)')
    parser.add_argument('--seed', type=int, default=2027)
    parser.add_argument('--sample-paths', type=int, default=5, help='single games drawn in every panel')
    parser.add_argument('--common-points', type=int, default=101)
    parser.add_argument('--threads', type=int, default=4)
    args = parser.parse_args(argv)
    torch.set_num_threads(args.threads)
    if args.paths < 10 or args.steps < 1 or args.sample_paths < 0 or args.sample_paths > args.paths:
        raise ValueError('need at least 10 paths, positive steps and at most --paths sample paths')
    args.output.mkdir(parents=True, exist_ok=True)
    for run in args.runs:
        started = time.time()
        name = Path(run).resolve().name
        status = json.loads((Path(run) / 'report.json').read_text()).get('status')
        info, active = analyse(run, args.fd, args.paths, args.steps, args.seed, args.sample_paths, args.common_points,
                               tullock=args.tullock)
        info['run_status'] = status
        if status != 'complete':
            info['title'] += f' [run status: {status}]'
        files = plot_run(name, info, args.output)
        (args.output / f'{name}_trajectories.json').write_text(json.dumps(info, indent=1))
        print(f'{name} ({status}): ' + ', '.join(str(f) for f in files)
              + (('; relative RMS ' + ('distance to Tullock ' if info.get('reference_kind') == 'approximation' else '')
                  + 'by mining player: ' + ', '.join(f'{100 * v:.2f}%' for v in active)) if active else '')
              + f' ({time.time() - started:.0f} s)', flush=True)


if __name__ == '__main__':
    main()

"""One table over finished (or paused) damped runs, read from their report.json files only.

Usage (from the CRRA directory):
  python -m scripts.summarize_runs RUN_FOLDER [RUN_FOLDER ...] [--markdown OUT.md]

Columns: model, players, eta, actor (latent or exp), Sobolev beta (0 = value-only critics; 'log': log-wealth coordinates, 'coordinates a/b/...': one per player, 'validated': validated score fits; 'cutoff c k', 'utility weight': weighted Sobolev term, 'control variate': control-variate Sobolev term), completed rounds, status, training / final-evaluation hours; CARA and linear: the
held-out error of the final mixture, of the mixture after the previous round and of the last best responses
against the analytic Nash point (longest evaluation horizon), and the share of states with exactly the right set
of active players; every model: acceptance-test rejections and fresh critics, the mean of the last five sums
of gains (the exploitability estimate of the previous profile), and the final probes (players whose 95% interval
lies below zero, i.e. a significant profitable deviation, and the largest improvement found).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def _pct(value):
    return 'n/a' if value is None else f'{100 * value:.3f}%'


def summarize(folder):
    report = json.loads((Path(folder) / 'report.json').read_text())
    config, history = report['config'], report.get('history', [])
    turns = [t for row in history for t in row['turns']]
    checks = [t['acceptance_test'] for t in turns if t.get('acceptance_test')]
    game = report.get('model_config') or {}
    model = report['model'] + (f" (penalty M {game['ruin_penalty']:g} L {game.get('ruin_threshold', 0.):g})"
                               if game.get('ruin_penalty') else '') + (
        f" (costs {'/'.join(format(v, 'g') for v in game['costs'])}, risk aversions "
        f"{'/'.join(format(v, 'g') for v in game['risk_aversions'])})"
        if report['model'] in ('crra', 'cara') and game.get('costs') and game.get('risk_aversions')
        and (config.get('crra_costs') or config.get('crra_risk_aversions')) else '') + (   # only a run that sets them
        f" (initial wealth N({config['initial_wealth_mean']:g}, {config['initial_wealth_std']:g}^2))"
        if config.get('initial_wealth_mean') is not None else '')                         # package 20261208a
    row = dict(run=Path(folder).name, model=model, players=report['players'],
               eta=config['outer_damping'],
               actor=config.get('actor_form', 'latent') + ''.join(v for v in (
                   f" (label weight {config['actor_latent_weight']:g})" if config.get('actor_latent_weight', .3) != .3 else '',
                   ' (one-sided near-zero)' if config.get('exp_near_zero', 'floor') == 'one_sided' else '',
                   f" ({config['actor_init']} start)" if config.get('actor_init', 'constant') != 'constant' else '',
                   ' (Poisson loss)' if config.get('exp_loss', 'mixed') == 'poisson' else '',
                   ' (initial-law monitor)' if config.get('monitor_law', 'nash') == 'initial' else '')),
               beta=config.get('sobolev_beta', 0.),
               sobolev_variant=', '.join(v for v in (
                   'log' if config.get('sobolev_coordinates') == 'log' else '',
                   'coordinates ' + config['sobolev_coordinates'].replace(',', '/')
                   if ',' in config.get('sobolev_coordinates', 'physical') else '',
                   'validated' if config.get('score_validation_games') else '',
                   f"cutoff c {config.get('sobolev_cutoff', .5):g} k {config.get('sobolev_cutoff_power', 4.):g}"
                   if config.get('sobolev_weighting', 'none') == 'cutoff' else '',
                   'utility weight' if config.get('sobolev_weighting', 'none') == 'utility' else '',
                   'control variate' if config.get('sobolev_control_variate', False) else '') if v),
               rounds=len(history), of=config['outer_iterations'],
               status=report['status'], train_h=report.get('training_seconds', 0.) / 3600,
               final_h=(report.get('final_seconds') or 0.) / 3600,
               rejections=sum(not c['accepted'] for c in checks),
               fresh_critics=sum(bool(c.get('critic_reset')) for c in checks))
    sums = [r['exploitability_estimate']['gain_sum'] for r in history[-5:]]
    row['gain_sum_last5'] = sum(sums) / len(sums) if sums else None
    evaluations = report.get('final_common_state_evaluations') or []
    if evaluations:
        policies = max(evaluations, key=lambda e: e['steps'])['policies']
        get = lambda name, key: policies[name][key] if name in policies else None
        row.update(final=get('simultaneous_final', 'aggregate_action_relative_rmse'),
                   previous=get('simultaneous_previous_round', 'aggregate_action_relative_rmse'),
                   last_br=get('simultaneous_last_best_responses', 'aggregate_action_relative_rmse'),
                   active_set=get('simultaneous_final', 'active_set_exact_recovery'))
    probes = report.get('final_probes') or []
    if probes:
        last = [p['evaluations'][-1] for p in probes]
        row['probe_significant'] = [p['player'] for p, e in zip(probes, last) if e['ci95'][1] < 0]
        row['probe_best'] = min(e['mean'] for e in last)
    return row


def table(rows):
    lines = ['| Run | Model | N | eta | Actor | Sobolev beta | Rounds | Status | Train h | Eval h | Final | Previous | Last BR | Active set | '
             'Rejections (fresh critics) | Mean sum of gains, last 5 | Significant probes | Largest probe gain |',
             '|---|---|---:|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---:|---|---:|']
    for r in rows:
        sobolev_suffix = (f" ({r['sobolev_variant']})"
                          if r['beta'] and r.get('sobolev_variant') else '')
        lines.append(
            f"| {r['run']} | {r['model']} | {r['players']} | {r['eta']:g} | {r['actor']} | {r['beta']:g}{sobolev_suffix} | {r['rounds']}/{r['of']} | {r['status']} | "
            f"{r['train_h']:.2f} | {r['final_h']:.2f} | {_pct(r.get('final'))} | {_pct(r.get('previous'))} | "
            f"{_pct(r.get('last_br'))} | {_pct(r.get('active_set')) if 'active_set' in r else 'n/a'} | "
            f"{r['rejections']} ({r['fresh_critics']}) | "
            f"{'n/a' if r['gain_sum_last5'] is None else format(r['gain_sum_last5'], '.1e')} | "
            f"{', '.join(f'P{p}' for p in r.get('probe_significant', [])) or 'none'} | "
            f"{'n/a' if 'probe_best' not in r else format(-r['probe_best'], '.1e')} |")
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('runs', nargs='+', type=Path)
    parser.add_argument('--markdown', type=Path)
    args = parser.parse_args(argv)
    text = table([summarize(run) for run in args.runs])
    print(text)
    if args.markdown:
        args.markdown.write_text(text)


if __name__ == '__main__':
    main()

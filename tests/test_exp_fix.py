"""Package FiniteAgentGames-Clean-DampedFP-ExpFix-20261129a: the label-term weight of the actor loss, the
one-sided near-zero label term of exp actors, and the FD-comparison breakdown table."""

from dataclasses import replace
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import MiningGame
from finite_player_mining.networks import ExpEffortActor, ExpRateActor
from finite_player_mining.training import fit_actor
from tests.test_sobolev_fp import STATE_KEYS, _equal, _load, _run, _strip


def _real_table(model='crra', player=1, games=24, seed=3):
    """A target table of the training code (training.actor_targets) for an exp actor of a smoke run's start."""
    from finite_player_mining.simulator import simulate
    from finite_player_mining.training import actor_targets
    game = MiningGame(fp.game_config(model, 4))
    config = fp.FPConfig.smoke(model, 4, actor_form='exp')
    rc = fp.round_config(config)
    state = fp._State(game, config)
    profile = fp._profile(fp._frozen(state.working))
    with torch.no_grad():
        paths = simulate(game, profile, games, config.steps, fp.rng(seed))
    data = actor_targets(game, profile, state.critics[player], paths, rc.eta, actor_kind='projected_latent',
                         actor_target_max_step=rc.actor_target_max_step, entry_action=rc.entry_action,
                         target_rule=rc.actor_target_rule, br_damping=rc.br_damping,
                         br_exit_latent_margin=rc.br_exit_latent_margin, entry_epsilon=rc.entry_epsilon,
                         max_spending_rate=rc.max_spending_rate, pg_step=rc.pg_step, pg_trust=rc.pg_trust,
                         pg_scale=rc.pg_scale, pg_trust_mode=rc.pg_trust_mode)
    actor = fp._frozen([state.working[player]])[0]
    # Make a share of the rows near-zero (exits and small positive targets) so both branches are exercised.
    generator = torch.Generator().manual_seed(seed + 1)
    near = torch.rand(data['targets'].shape, generator=generator, dtype=torch.float64) < .4
    small = torch.rand(data['targets'].shape, generator=generator, dtype=torch.float64) * 1e-3
    signed = torch.where(near, small - 5e-4, data['signed_action_targets'])
    data['signed_action_targets'] = signed
    data['targets'] = signed.clamp_min(0.)
    data['latent_targets'] = actor.action_to_latent(signed, data['states'])
    return game, config, data


def _fresh(game, config, player):
    return fp.training_actors(game, config, fp.round_config(config), fp._init_seed(9, 1))[player]


def _manual_fit(actor, data, steps, batch, seed, weight, effort, lr=1e-3, scale_floor=.05):
    """The one-sided mixed loss written out directly."""
    optimizer = torch.optim.Adam(actor.parameters(), lr=lr)
    generator = torch.Generator().manual_seed(seed)
    y, x = data['targets'], data['states']
    scale = max(float(y.square().mean().sqrt()), scale_floor)
    own = x[:, actor.player:actor.player + 1]
    native = (actor.cost * effort / own) if isinstance(actor, ExpRateActor) else torch.full_like(own, effort)
    threshold = native.log()
    near = y <= effort
    actor.train().requires_grad_(True)
    for _ in range(steps):
        index = torch.randint(len(x), (min(batch, len(x)),), generator=generator)
        f = actor.latent(data['times'][index], x[index])
        a = actor.latent_to_action(f, x[index])
        term = torch.where(near[index], (f - threshold[index]).clamp_min(0.).square(),
                           (f - data['latent_targets'][index]).square())
        loss = (a - y[index]).square().mean() / scale ** 2 + weight * term.mean()
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
    actor.eval().requires_grad_(False)


class SettingsTests(unittest.TestCase):
    def test_configuration(self):
        default = fp.FPConfig()
        self.assertEqual((default.actor_latent_weight, default.exp_near_zero, default.exp_near_zero_effort),
                         (.3, 'floor', 1e-3))
        config = fp.FPConfig(model='crra', actor_form='exp', exp_near_zero='one_sided', actor_latent_weight=.03)
        self.assertEqual((config.exp_near_zero, config.actor_latent_weight), ('one_sided', .03))
        for bad in (dict(exp_near_zero='one_sided'), dict(actor_form='exp', exp_near_zero='hinge'),
                    dict(actor_form='exp', exp_near_zero_effort=0.), dict(actor_form='exp', exp_near_zero_effort=True),
                    dict(actor_latent_weight=0.)):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(**bad)

    def test_command_line(self):
        argv = ['--model', 'crra', '--output', '/tmp/x', '--actor', 'exp', '--actor-latent-weight', '0.03',
                '--exp-near-zero', 'one_sided', '--exp-near-zero-effort', '0.002']
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv)
        config = run.call_args.args[0]
        self.assertEqual((config.actor_latent_weight, config.exp_near_zero, config.exp_near_zero_effort),
                         (.03, 'one_sided', .002))
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv[:6])
        config = run.call_args.args[0]
        self.assertEqual((config.actor_latent_weight, config.exp_near_zero), (.3, 'floor'))
        rc = fp.round_config(fp.FPConfig(model='crra', actor_form='exp', exp_near_zero='one_sided'))
        self.assertEqual((rc.actor_near_zero, rc.actor_near_zero_effort), ('one_sided', 1e-3))
        self.assertIsNone(fp.round_config(fp.FPConfig(actor_form='exp')).actor_near_zero)

    def test_older_checkpoint_configs_take_the_old_behaviour(self):
        fields = fp._plain(fp.asdict(fp.FPConfig(model='crra', actor_form='exp')))
        for name in ('exp_near_zero', 'exp_near_zero_effort'):
            del fields[name]
        config = fp.config_from_checkpoint(fields)
        self.assertEqual((config.exp_near_zero, config.actor_latent_weight), ('floor', .3))


class LossTests(unittest.TestCase):
    def test_thresholds_are_in_the_actor_units_without_the_floor(self):
        rate = ExpRateActor(4, 2, .3, 8).double()
        effort = ExpEffortActor(4, 1, 8).double()
        x = torch.tensor([[.5, .2, 4., .1], [.5, .2, .01, .1]], dtype=torch.float64)
        expected = torch.log(.3 * 1e-3 / x[:, 2:3])
        self.assertTrue(torch.allclose(rate.log_effort_threshold(1e-3, x), expected, rtol=0, atol=1e-15))
        self.assertLess(float(rate.log_effort_threshold(1e-3, x)[0]), math.log(1e-4))   # below the label floor
        self.assertTrue(torch.allclose(effort.log_effort_threshold(1e-3, x),
                                       torch.full((2, 1), math.log(1e-3), dtype=torch.float64)))

    def test_one_sided_fit_matches_the_written_out_loss(self):
        for model in ('crra', 'cara'):
            game, config, data = _real_table(model)
            actor, other = _fresh(game, config, 1), _fresh(game, config, 1)
            result = fit_actor(actor, torch.optim.Adam(actor.parameters(), lr=1e-3), data, 15, 16,
                               torch.Generator().manual_seed(5), loss_kind='mixed', latent_weight=.03,
                               near_zero='one_sided', near_zero_effort=1e-3)
            _manual_fit(other, data, 15, 16, 5, .03, 1e-3)
            self.assertTrue(_equal(actor.state_dict(), other.state_dict()), model)
            near = data['targets'] <= 1e-3
            self.assertAlmostEqual(result['near_zero_fraction'], float(near.double().mean()))
            self.assertEqual(result['near_zero_rule'], 'one_sided')

    def test_near_zero_rows_below_the_threshold_carry_no_label_gradient(self):
        game, config, data = _real_table('cara')
        actor, free = _fresh(game, config, 1), _fresh(game, config, 1)
        with torch.no_grad():
            for module in (actor, free):
                module.initial_latent.fill_(math.log(1e-5))   # every output far below the 1e-3 threshold
        data['targets'] = torch.zeros_like(data['targets'])
        data['signed_action_targets'] = torch.zeros_like(data['targets'])
        data['latent_targets'] = torch.full_like(data['targets'], math.log(1e-4))
        fit_actor(actor, torch.optim.Adam(actor.parameters(), lr=1e-3), data, 5, 16, torch.Generator().manual_seed(1),
                  loss_kind='mixed', latent_weight=10., near_zero='one_sided', near_zero_effort=1e-3)
        # Same steps with only the effort term (label weight 0 is not allowed, so use the written-out loss).
        _manual_fit(free, data, 5, 16, 1, 0., 1e-3)
        self.assertTrue(_equal(actor.state_dict(), free.state_dict()))

    def test_refusals_and_default(self):
        game, config, data = _real_table('crra')
        latent = fp.initial_actors(game, fp.round_config(fp.FPConfig(model='crra')), 1)[1]
        with self.assertRaises(TypeError):
            fit_actor(latent, torch.optim.Adam(latent.parameters()), data, 1, 8, torch.Generator(),
                      loss_kind='mixed', latent_weight=.3, near_zero='one_sided')
        actor = _fresh(game, config, 1)
        with self.assertRaises(TypeError):
            fit_actor(actor, torch.optim.Adam(actor.parameters()), data, 1, 8, torch.Generator(),
                      near_zero='one_sided')
        with self.assertRaises(ValueError):
            fit_actor(actor, torch.optim.Adam(actor.parameters()), data, 1, 8, torch.Generator(),
                      loss_kind='mixed', near_zero='hinge')
        a, b = _fresh(game, config, 1), _fresh(game, config, 1)
        first = fit_actor(a, torch.optim.Adam(a.parameters(), lr=1e-3), data, 4, 8, torch.Generator().manual_seed(2),
                          loss_kind='mixed', latent_weight=.3)
        second = fit_actor(b, torch.optim.Adam(b.parameters(), lr=1e-3), data, 4, 8,
                           torch.Generator().manual_seed(2), loss_kind='mixed', latent_weight=.3, near_zero=None)
        self.assertTrue(_equal(a.state_dict(), b.state_dict()))
        self.assertEqual(_strip(first), _strip(second))
        self.assertNotIn('near_zero_fraction', first)


class RunTests(unittest.TestCase):
    def test_exp_fix_runs_with_workers_and_resume(self):
        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', exp_near_zero='one_sided',
                                           actor_latent_weight=.03), outer_iterations=3)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            whole = _run(config, a)
            _run(config, b, workers=2, stop_after=1)
            resumed = _run(config, b, resume=True, workers=3)
            for key in STATE_KEYS:
                self.assertTrue(_equal(_load(a)[key], _load(b)[key]), key)
            self.assertEqual(_strip(whole['history']), _strip(resumed['history']))
            self.assertEqual(_strip(whole['final_probes']), _strip(resumed['final_probes']))
            self.assertTrue(all('positive_label_floor_fraction' in t['search']['last_round']
                                for row in whole['history'] for t in row['turns']))
            summary = (Path(a) / 'fp_summary.md').read_text()
            self.assertIn('exp actors, label weight 0.03, one-sided near-zero', summary.splitlines()[0])
            self.assertIn('one-sided near-zero rule: actor fit', summary)
            with self.assertRaises(ValueError):
                _run(replace(config, actor_latent_weight=.3), b, resume=True)

    def test_the_settings_reach_the_actor_fits(self):
        calls = []
        original = fp.fit_actor if hasattr(fp, 'fit_actor') else None
        from finite_player_mining import crra_experiment
        real = crra_experiment.fit_actor

        def spy(*args, **kwargs):
            calls.append((kwargs.get('latent_weight'), kwargs.get('near_zero'), kwargs.get('near_zero_effort')))
            return real(*args, **kwargs)

        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', exp_near_zero='one_sided',
                                           actor_latent_weight=.03, exp_near_zero_effort=2e-3), outer_iterations=1)
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(crra_experiment, 'fit_actor',
                                                                        side_effect=spy):
            _run(config, folder)
        self.assertTrue(calls and all(c == (.03, 'one_sided', 2e-3) for c in calls))
        del original


class BreakdownTests(unittest.TestCase):
    def test_breakdown_cells_and_report(self):
        from scripts import fp_fd_compare
        x = torch.tensor([[.01, .3, 1.], [.1, .3, 1.], [.6, .1, 1.], [.6, .1, 1.]], dtype=torch.float64)
        ref = torch.tensor([[0., .2, .5], [.4, .2, .5], [.5, 0., .5], [.7, 0., .5]], dtype=torch.float64)
        a = ref + torch.tensor([[.001, .02, 0.], [.04, -.02, 0.], [.0, .003, 0.], [.03, .0, 0.]], dtype=torch.float64)
        rows = fp_fd_compare.breakdown(a, ref, x)
        cell = [r for r in rows if r['player'] == 1 and r['wealth'] == [.5, float('inf')] and r['fd'] == 'FD active'][0]
        self.assertEqual(cell['states'], 2)
        self.assertAlmostEqual(cell['abs_rms'], math.sqrt((0. + .03 ** 2) / 2))
        self.assertAlmostEqual(cell['relative'], cell['abs_rms'] / math.sqrt((.25 + .49) / 2))
        inactive = [r for r in rows if r['player'] == 1 and r['fd'] == 'FD inactive'][0]
        self.assertEqual((inactive['states'], inactive['wealth']), (1, [0., .05]))
        self.assertEqual(sum(r['states'] for r in rows if r['player'] == 2), 4)
        row = dict(rms=[.03, .02, .03, .0015], ref_rms=[1., .44, .49, .0021], relative=[.03, .045, .06, None],
                   pooled_relative=.036, pooled_relative_players_1_3=.03)
        report = dict(finest='/fd/p61', query_states='/q.pt', states=4, low_states=1, fd_convergence={},
                      runs={'/runs/b': dict(completed_rounds=40, status='complete', outer_damping=.5, actor_form='exp',
                                            actor_latent_weight=.03, exp_near_zero='one_sided',
                                            policies=['simultaneous_final'], breakdown_final=rows,
                                            simultaneous_final=dict(actions=row, actions_low=row, actions_t0=row))})
        with tempfile.TemporaryDirectory() as tmp:
            fp_fd_compare.write_report(report, Path(tmp))
            text = (Path(tmp) / 'report.md').read_text()
        self.assertIn('exp actors, label weight 0.03, one-sided near-zero', text)
        self.assertIn('## Final mixture by player, own wealth and FD participation', text)
        self.assertIn('| `b` | P1 | [0.5, inf) | FD active | 2 |', text)


if __name__ == '__main__':
    unittest.main()

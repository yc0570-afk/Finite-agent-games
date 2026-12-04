"""Package FiniteAgentGames-Clean-DampedFP-RandomInit-20261130a: the start of the exp actors (--actor-init constant,
perturbed or random)."""

from dataclasses import replace
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import MiningGame
from tests.test_sobolev_fp import STATE_KEYS, _equal, _load, _run, _strip

FIX = dict(actor_latent_weight=.03, exp_near_zero='one_sided')


def _actors(model, players, init, seed=0):
    config = fp.FPConfig(model=model, players=players, actor_form='exp', actor_init=init)
    game = MiningGame(fp.game_config(model, players))
    actors = fp.training_actors(game, config, fp.round_config(config), fp._init_seed(seed, 1))
    return game, config, actors


def _starts(game, config):
    if config.model == 'crra':
        median = math.exp(game.config.initial_mean)
        return [cost * config.initial_action / median for cost in game.config.costs]
    return [config.initial_action] * game.n


class SettingsTests(unittest.TestCase):
    def test_configuration(self):
        self.assertEqual(fp.FPConfig().actor_init, 'constant')
        for init in fp.ACTOR_INITS:
            self.assertEqual(fp.FPConfig(model='crra', actor_form='exp', actor_init=init).actor_init, init)
        for bad in (dict(actor_init='perturbed'), dict(actor_init='random'),
                    dict(actor_form='exp', actor_init='zero'), dict(actor_form='exp', actor_init='default'),
                    dict(actor_form='exp', actor_init='')):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(model='crra', **bad)

    def test_command_line(self):
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(['--model', 'crra', '--output', '/tmp/x', '--actor', 'exp', '--actor-init', 'random',
                     '--actor-latent-weight', '0.03', '--exp-near-zero', 'one_sided'])
        config = run.call_args.args[0]
        self.assertEqual((config.actor_form, config.actor_init, config.exp_near_zero), ('exp', 'random', 'one_sided'))
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(['--model', 'cara', '--output', '/tmp/x', '--actor', 'exp'])
        self.assertEqual(run.call_args.args[0].actor_init, 'constant')
        with self.assertRaises(SystemExit), mock.patch('sys.stderr'):
            fp.parse_args(['--model', 'crra', '--output', '/tmp/x', '--actor-init', 'gaussian'])
        with self.assertRaises(ValueError), mock.patch.object(fp, 'run_fictitious_play'):
            fp.main(['--model', 'crra', '--output', '/tmp/x', '--actor-init', 'random'])

    def test_descriptions(self):
        constant = fp.FPConfig(model='crra', actor_form='exp')
        self.assertNotIn('perturbed', fp.actor_description(constant))
        self.assertNotIn('random start', fp.actor_description(constant))
        self.assertIn('perturbed start', fp.actor_description(replace(constant, actor_init='perturbed')))
        self.assertIn('random start', fp.actor_description(replace(constant, actor_init='random')))


class StartTests(unittest.TestCase):
    def test_constant_start_is_exactly_the_constant(self):
        for model, players in (('crra', 4), ('cara', 10), ('linear', 10)):
            game, config, actors = _actors(model, players, 'constant')
            t, x = fp.monitor_states(game, config, fp.round_config(config))
            for actor, start in zip(actors, _starts(game, config)):
                self.assertEqual(float(actor.initial_latent), math.log(start))
                self.assertEqual(float(actor.residual.linear2.weight.detach().abs().max()), 0.)
                with torch.no_grad():
                    f = actor.latent(t, x)
                self.assertTrue(torch.equal(f, torch.full_like(f, math.log(start))), (model, players))

    def test_perturbed_and_random_share_one_network(self):
        for model, players in (('crra', 4), ('crra', 10), ('cara', 4), ('linear', 10)):
            game, config, constant = _actors(model, players, 'constant')
            _, _, perturbed = _actors(model, players, 'perturbed')
            _, _, random = _actors(model, players, 'random')
            t, x = fp.monitor_states(game, config, fp.round_config(config))
            for c, p, r, start in zip(constant, perturbed, random, _starts(game, config)):
                # The hidden layer is the same draw for all three starts; only the last layer and f0 differ.
                for name in ('weight', 'bias'):
                    self.assertTrue(torch.equal(getattr(c.residual.linear1, name), getattr(p.residual.linear1, name)))
                self.assertTrue(_equal(p.residual.state_dict(), r.residual.state_dict()))
                self.assertGreater(float(p.residual.linear2.weight.detach().abs().max()), 0.)
                self.assertEqual(float(p.initial_latent), math.log(start))
                self.assertEqual(float(r.initial_latent), 0.)
                with torch.no_grad():
                    fp_, fr = p.latent(t, x), r.latent(t, x)
                    noise = fr
                self.assertTrue(torch.allclose(fp_ - fr, torch.full_like(fr, math.log(start)), atol=1e-12))
                # A random policy, not a constant one, of moderate spread (log scale).
                self.assertGreater(float(noise.std()), .1)
                self.assertLess(float((noise - noise.mean()).abs().max()), 6.)
                self.assertTrue(bool((p(t, x) > 0).all()) and bool((r(t, x) > 0).all()))

    def test_the_seed_draws_the_start(self):
        _, _, a = _actors('crra', 4, 'random', seed=0)
        _, _, b = _actors('crra', 4, 'random', seed=0)
        _, _, c = _actors('crra', 4, 'random', seed=1)
        self.assertTrue(all(_equal(x.state_dict(), y.state_dict()) for x, y in zip(a, b)))
        self.assertFalse(_equal(a[0].residual.linear2.weight, c[0].residual.linear2.weight))

    def test_monitor_states_do_not_depend_on_the_start(self):
        game = MiningGame(fp.game_config('crra', 4))
        states = [fp.monitor_states(game, fp.FPConfig(model='crra', actor_form='exp', actor_init=init),
                                    fp.round_config(fp.FPConfig(model='crra')))
                  for init in fp.ACTOR_INITS]
        for t, x in states[1:]:
            self.assertTrue(torch.equal(t, states[0][0]) and torch.equal(x, states[0][1]))


class RunTests(unittest.TestCase):
    def test_random_start_run_with_workers_and_resume(self):
        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', actor_init='random', **FIX),
                         outer_iterations=3)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            whole = _run(config, a)
            _run(config, b, workers=2, stop_after=1)
            resumed = _run(config, b, resume=True, workers=3)
            for key in STATE_KEYS:
                self.assertTrue(_equal(_load(a)[key], _load(b)[key]), key)
            self.assertEqual(_strip(whole['history']), _strip(resumed['history']))
            self.assertEqual(_strip(whole['final_probes']), _strip(resumed['final_probes']))
            self.assertEqual(_load(a)['version'], fp.CHECKPOINT_VERSION)
            self.assertEqual(_load(a)['config']['actor_init'], 'random')
            self.assertIn('random start', whole['actor_form'])
            title = (Path(a) / 'fp_summary.md').read_text().splitlines()[0]
            self.assertIn('exp actors, label weight 0.03, one-sided near-zero, random start', title)
            from scripts.summarize_runs import summarize
            self.assertIn('(random start)', summarize(a)['actor'])
            for other in ('constant', 'perturbed'):
                with self.assertRaises(ValueError, msg=other):
                    _run(replace(config, actor_init=other), b, resume=True)

    def test_saved_runs_rebuild_the_random_initial_member(self):
        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', actor_init='perturbed', **FIX),
                         outer_iterations=1)
        with tempfile.TemporaryDirectory() as folder:
            _run(config, folder)
            saved_config, game, profiles, completed = fp.load_run_profiles(folder, every_round=True)
            self.assertEqual((saved_config.actor_init, completed), ('perturbed', 1))
            # After one round each mixture is 0.5 x the (random) initial actor + 0.5 x the round-1 best response.
            state = fp._State(game, config)
            t, x = fp.monitor_states(game, config, state.rounds)
            saved = _load(folder)
            expected = []
            for i, initial in enumerate(state.initial):
                best = fp.training_actors(game, config, state.rounds, fp._init_seed(config.seed, 1))[i]
                best.load_state_dict(saved['best_responses'][i][0])
                with torch.no_grad():
                    expected.append(.5 * initial(t, x) + .5 * best(t, x))
            with torch.no_grad():
                mixed = profiles['simultaneous_final'](t, x)
            self.assertTrue(torch.allclose(mixed, torch.cat(expected, dim=-1), rtol=1e-12, atol=1e-14))
            self.assertFalse(torch.equal(state.initial[0](t, x), fp._State(game, replace(
                config, actor_init='constant')).initial[0](t, x)))

    def test_cara_and_linear_random_starts_run(self):
        for model in ('cara', 'linear'):
            config = replace(fp.FPConfig.smoke(model, 4, actor_form='exp', actor_init='random', **FIX),
                             outer_iterations=2)
            with tempfile.TemporaryDirectory() as folder:
                report = _run(config, folder)
                self.assertEqual(report['status'], 'complete', model)
                self.assertEqual(len(report['history']), 2)


class ReportTests(unittest.TestCase):
    def test_fd_report_label(self):
        from scripts import fp_fd_compare
        row = dict(rms=[.03, .02, .03, .0015], ref_rms=[1., .44, .49, .0021], relative=[.03, .045, .06, None],
                   pooled_relative=.036, pooled_relative_players_1_3=.03)
        report = dict(finest='/fd/p61', query_states='/q.pt', states=4, low_states=1, fd_convergence={},
                      runs={'/runs/r': dict(completed_rounds=40, status='complete', outer_damping=.5,
                                            actor_form='exp', sobolev_beta=0., actor_latent_weight=.03,
                                            exp_near_zero='one_sided', actor_init='random',
                                            policies=['simultaneous_final'],
                                            simultaneous_final=dict(actions=row, actions_low=row, actions_t0=row))})
        with tempfile.TemporaryDirectory() as tmp:
            fp_fd_compare.write_report(report, Path(tmp))
            text = (Path(tmp) / 'report.md').read_text()
        self.assertIn('exp actors, label weight 0.03, one-sided near-zero, random start', text)


if __name__ == '__main__':
    unittest.main()

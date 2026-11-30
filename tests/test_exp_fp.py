"""Exponential actors in damped fictitious play (package FiniteAgentGames-Clean-DampedFP-Exp-20261126d): settings,
the common start with the latent actors, exact mixtures of exp members, reports at the inactive threshold, runs,
workers, resume, reading saved runs, and the checkpoint configs of earlier packages."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import MiningGame
from finite_player_mining.networks import EffortActor, ExpEffortActor, ExpRateActor, SpendingRateActor


def _equal(left, right):
    if isinstance(left, torch.Tensor):
        return isinstance(right, torch.Tensor) and torch.equal(left, right)
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_equal(left[k], right[k]) for k in left)
    if isinstance(left, (list, tuple)):
        return len(left) == len(right) and all(_equal(a, b) for a, b in zip(left, right))
    return left == right


TIMING = ('seconds', 'gap_seconds', 'players_wall', 'workers')


def _strip(value):
    if isinstance(value, dict):
        return {k: _strip(v) for k, v in value.items() if k not in TIMING}
    if isinstance(value, list):
        return [_strip(v) for v in value]
    return value


STATE_KEYS = ('best_responses', 'working', 'critics', 'actor_optimizers', 'critic_optimizers', 'streams',
              'consecutive_rejections', 'completed_iterations', 'scores')


def _smoke(model='cara', players=4, **extra):
    return fp.FPConfig.smoke(model, players, actor_form='exp', **extra)


def _run(config, folder, **kwargs):
    kwargs.setdefault('threads', 1)
    return fp.run_fictitious_play(config, folder, 'smoke', **kwargs)


def _load(folder):
    return torch.load(Path(folder) / 'checkpoint.pt', weights_only=True)


def _states(game, count=64, seed=3):
    generator = torch.Generator().manual_seed(seed)
    t = torch.rand(count, 1, generator=generator, dtype=torch.float64)
    x = game.sample_initial(count, generator)
    return t, x


def _perturbed(actor, seed, scale=.3):
    copy = deepcopy(actor)
    generator = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        for parameter in copy.parameters():
            parameter.add_(scale * torch.randn(parameter.shape, generator=generator, dtype=parameter.dtype))
    return copy.eval().requires_grad_(False)


class SettingsTests(unittest.TestCase):
    def test_configuration(self):
        config = fp.FPConfig()
        self.assertEqual((config.actor_form, config.exp_floor, config.exp_cap, config.inactive_threshold),
                         ('latent', 1e-4, 50., 1e-3))
        for bad in (dict(actor_form='tanh'), dict(exp_floor=0.), dict(exp_cap=float('inf')),
                    dict(inactive_threshold=1e-5), dict(inactive_threshold=60.)):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(**bad)

    def test_command_line(self):
        argv = ['--model', 'crra', '--output', '/tmp/x', '--players', '10', '--actor', 'exp']
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv)
        self.assertEqual(run.call_args.args[0].actor_form, 'exp')
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv[:-2])
        self.assertEqual(run.call_args.args[0].actor_form, 'latent')

    def test_checkpoint_configs_of_earlier_packages(self):
        exp = fp._plain(fp.asdict(fp.FPConfig(model='cara', players=10, actor_form='exp')))
        self.assertEqual(fp.config_from_checkpoint(exp).actor_form, 'exp')
        earlier = {k: v for k, v in exp.items()
                   if k not in ('actor_form', 'exp_floor', 'exp_cap', 'inactive_threshold')}   # 20261126b
        self.assertEqual(fp.config_from_checkpoint(earlier).actor_form, 'latent')
        legacy = dict(earlier, scheme='simultaneous', actor_form='latent', actor_body='default', actor_init='zero',
                      exp_initial_action=None, exp_floor=1e-4, exp_cap=50., inactive_threshold=1e-3)  # 20261125a
        self.assertEqual(fp.config_from_checkpoint(legacy).actor_form, 'latent')
        with self.assertRaises(ValueError):
            fp.config_from_checkpoint(dict(legacy, actor_form='exp'))


class ActorTests(unittest.TestCase):
    def test_exp_actors_start_from_the_latent_start(self):
        for model, players, kind in (('cara', 4, ExpEffortActor), ('linear', 10, ExpEffortActor),
                                     ('crra', 4, ExpRateActor), ('crra', 10, ExpRateActor)):
            game = MiningGame(fp.game_config(model, players))
            exp_config = fp.FPConfig(model=model, players=players, actor_form='exp')
            latent_config = fp.FPConfig(model=model, players=players)
            rounds = fp.round_config(exp_config)
            exp = fp.training_actors(game, exp_config, rounds, 123)
            latent = fp.training_actors(game, latent_config, rounds, 123)
            self.assertTrue(all(type(a) is kind for a in exp))
            self.assertTrue(all(type(a) in (EffortActor, SpendingRateActor) for a in latent))
            t, x = _states(game)
            with torch.no_grad():
                for a, b in zip(exp, latent):
                    torch.testing.assert_close(a(t, x), b(t, x), rtol=1e-12, atol=0)
                    # Same seed, same body: identical first layers.
                    self.assertTrue(torch.equal(a.residual.linear1.weight, b.residual.linear1.weight))
            if model != 'crra':
                with torch.no_grad():
                    self.assertTrue(torch.allclose(exp[0](t, x), torch.full_like(t, exp_config.initial_action),
                                                   rtol=1e-12, atol=0))

    def test_exact_mixture_of_exp_members(self):
        for model in ('cara', 'crra'):
            game = MiningGame(fp.game_config(model, 4))
            config = fp.FPConfig(model=model, players=4, actor_form='exp')
            actors = fp.training_actors(game, config, fp.round_config(config), 7)
            player = 2
            members = [actors[player].eval()] + [_perturbed(actors[player], s) for s in (1, 2, 3)]
            mixture = fp.EnsembleMixture(members[0])
            mixture.append(members[0], 1.)
            for member in members[1:]:
                mixture.mix_in(member, .4, 0.)
            weights = mixture.weights.tolist()
            self.assertAlmostEqual(sum(weights), 1., places=14)
            t, x = _states(game, 257)
            with torch.no_grad():
                direct = sum(w * m(t, x) for w, m in zip(weights, members))
                torch.testing.assert_close(mixture(t, x), direct, rtol=1e-12, atol=1e-15)
                self.assertTrue((mixture(t, x) > 0).all())
            # The cap applies member by member, as in the actors.
            capped = _perturbed(actors[player], 9, scale=30.)
            single = fp.EnsembleMixture(capped)
            single.append(capped, 1.)
            with torch.no_grad():
                torch.testing.assert_close(single(t, x), capped(t, x), rtol=1e-12, atol=0)

    def test_mixture_refuses_mixed_kinds(self):
        game = MiningGame(fp.game_config('cara', 4))
        exp = fp.training_actors(game, fp.FPConfig(model='cara', actor_form='exp'), fp.round_config(fp.FPConfig()), 1)
        latent = fp.training_actors(game, fp.FPConfig(model='cara'), fp.round_config(fp.FPConfig()), 1)
        mixture = fp.EnsembleMixture(exp[0])
        mixture.append(exp[0], 1.)
        with self.assertRaises(TypeError):
            mixture.mix_in(latent[0], .5)


class RunTests(unittest.TestCase):
    def test_runs_report_the_inactive_threshold_and_saved_runs_reload(self):
        with tempfile.TemporaryDirectory() as folder:
            report = _run(_smoke('cara'), folder)
            self.assertEqual(report['status'], 'complete')
            self.assertEqual(report['config']['actor_form'], 'exp')
            self.assertIn('exponential output', report['actor_form'])
            self.assertTrue(all(e['inactive_at_or_below'] == 1e-3 for e in report['final_common_state_evaluations']))
            self.assertAlmostEqual(report['initial_mean_efforts'][0], .8, places=12)
            # The saved run rebuilds the same final mixture: same held-out accuracy, exactly.
            config, game, profiles, rounds = fp.load_run_profiles(folder)
            self.assertEqual((config.actor_form, rounds), ('exp', 3))
            evaluation = report['final_common_state_evaluations'][0]
            again = fp.common_state_evaluation(game, {'simultaneous_final': profiles['simultaneous_final']},
                                               fp.analytic_nash(game), config, evaluation['steps'])
            self.assertEqual(again['policies']['simultaneous_final'],
                             evaluation['policies']['simultaneous_final'])
            self.assertIn('exp actors', (Path(folder) / 'fp_summary.md').read_text().splitlines()[0])

    def test_crra_with_the_sobolev_critic(self):
        with tempfile.TemporaryDirectory() as folder:
            report = _run(_smoke('crra', sobolev_beta=.025), folder)
            self.assertEqual(report['status'], 'complete')
            self.assertEqual(len(_load(folder)['scores']), 4)

    def test_workers_and_resume_give_identical_results(self):
        config = replace(_smoke('linear', outer_damping=.4), outer_iterations=3)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            whole = _run(config, a)
            _run(config, b, workers=2, stop_after=1)
            resumed = _run(config, b, resume=True, workers=3)
            left, right = _load(a), _load(b)
            for key in STATE_KEYS:
                self.assertTrue(_equal(left[key], right[key]), key)
            self.assertEqual(_strip(whole['history']), _strip(resumed['history']))
            self.assertEqual(_strip(whole['final_probes']), _strip(resumed['final_probes']))

    def test_resume_refuses_the_other_actor_form(self):
        with tempfile.TemporaryDirectory() as folder:
            _run(_smoke('cara'), folder, stop_after=1)
            with self.assertRaisesRegex(ValueError, 'differs'):
                _run(fp.FPConfig.smoke('cara', 4), folder, resume=True)


if __name__ == '__main__':
    unittest.main()

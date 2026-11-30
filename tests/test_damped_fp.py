"""Damped simultaneous fictitious play (package FiniteAgentGames-Clean-DampedFP-20261126a): settings, the exact
mixture, the ideal reference, the stopping rule, the acceptance test, rounds, workers, resume and outputs.
Ported from the tests of package 20261125a (test_damped, test_acceptance, test_fictitious_play). Package 20261126d:
the mixture test also accepts exp actors."""

from copy import deepcopy
from dataclasses import asdict, replace
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import MiningGame
from finite_player_mining.networks import EffortActor, ExpEffortActor, SpendingRateActor


def _equal(left, right):
    if isinstance(left, torch.Tensor):
        return isinstance(right, torch.Tensor) and torch.equal(left, right)
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_equal(left[k], right[k]) for k in left)
    if isinstance(left, (list, tuple)):
        return len(left) == len(right) and all(_equal(a, b) for a, b in zip(left, right))
    return left == right


def _strip(value):
    """Drop wall-clock timings, which differ between runs."""
    if isinstance(value, dict):
        return {k: _strip(v) for k, v in value.items() if k not in ('seconds', 'gap_seconds')}
    if isinstance(value, list):
        return [_strip(v) for v in value]
    return value


STATE_KEYS = ('best_responses', 'working', 'critics', 'actor_optimizers', 'critic_optimizers', 'streams',
              'consecutive_rejections', 'completed_iterations')


def _smoke(model='cara', players=4, eta=.5, **extra):
    return fp.FPConfig.smoke(model, players, outer_damping=eta, **extra)


def _run(config, folder, **kwargs):
    kwargs.setdefault('threads', 1)
    return fp.run_fictitious_play(config, folder, 'smoke', **kwargs)


def _load(folder):
    return torch.load(Path(folder) / 'checkpoint.pt', weights_only=True)


def _perturbed(actor, seed, scale=.3):
    copy = deepcopy(actor)
    generator = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        for parameter in copy.parameters():
            parameter.add_(scale * torch.randn(parameter.shape, generator=generator, dtype=parameter.dtype))
    return copy.eval().requires_grad_(False)


class ConfigTests(unittest.TestCase):
    def test_configuration(self):
        config = fp.FPConfig()
        self.assertEqual((config.outer_damping, config.mixture_prune, config.outer_iterations), (.5, 1e-4, 40))
        self.assertEqual((fp.FPConfig(players=4).initial_action, fp.FPConfig(players=10).initial_action), (.8, .32))
        for bad in (dict(outer_damping=0.), dict(outer_damping=1.), dict(outer_damping=1.2),
                    dict(outer_damping=.5, mixture_prune=.3), dict(mixture_prune=-1e-3), dict(players=5),
                    dict(model='exp'), dict(seed=-1), dict(outer_iterations=1000)):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(**bad)

    def test_command_line(self):
        argv = ['--model', 'linear', '--output', '/tmp/x', '--players', '10', '--outer-damping', '0.4',
                '--mixture-prune', '1e-5', '--outer-iterations', '30', '--seed', '3']
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv)
        config = run.call_args[0][0]
        self.assertEqual((config.model, config.players, config.outer_damping, config.mixture_prune,
                          config.outer_iterations, config.seed, config.acceptance_test),
                         ('linear', 10, .4, 1e-5, 30, 3, True))
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(['--model', 'cara', '--output', '/tmp/x', '--mode', 'smoke', '--no-acceptance-test'])
        config = run.call_args[0][0]
        self.assertEqual((config.outer_damping, config.outer_iterations, config.width, config.acceptance_test),
                         (.5, 3, 8, False))

    def test_checkpoints_of_package_20261125a(self):
        """A damped run of package 20261125a is read; its other schemes and options are refused."""
        fields = _plain_old(fp.FPConfig(model='crra', players=10, outer_damping=.4))
        self.assertEqual(fp.config_from_checkpoint(fields), fp.FPConfig(model='crra', players=10, outer_damping=.4))
        for change, message in ((dict(scheme='average'), 'scheme'), (dict(scheme='alternating'), 'scheme'),
                                (dict(outer_damping=1.), 'undamped'), (dict(actor_form='exp'), 'actor_form'),
                                (dict(actor_body='notebook'), 'actor_body'), (dict(exp_initial_action=.8), 'exp')):
            with self.assertRaisesRegex(ValueError, message):
                fp.config_from_checkpoint({**fields, **change})


def _plain_old(config):
    """The config dict a damped run of package 20261125a saved (its extra fields included)."""
    fields = fp._plain(asdict(config))
    fields.update(actor_form='latent', exp_floor=1e-4, exp_cap=50., inactive_threshold=1e-3, exp_initial_action=None,
                  scheme='simultaneous', actor_body='default', actor_init='zero', early_stop=False,
                  early_stop_min_rounds=5, exact_rival_iterations=20, distill_paths=1024, distill_updates=1000,
                  distill_batch=2048, distill_lr=.001)
    return fields


class MixtureTests(unittest.TestCase):
    def test_weights_and_efforts(self):
        for model, kind in (('cara', EffortActor), ('crra', SpendingRateActor)):
            config = fp.FPConfig.smoke(model, outer_damping=.5, mixture_prune=0.)
            game = MiningGame(fp.game_config(model))
            initial = fp._State(game, config).working[1]
            self.assertIsInstance(initial, kind)
            members = [deepcopy(initial).eval()] + [_perturbed(initial, s) for s in (1, 2, 3)]
            mixture = fp.EnsembleMixture(initial)
            mixture.append(members[0], 1.)
            for member in members[1:]:
                self.assertEqual(mixture.mix_in(member, .5), 0)
            self.assertTrue(torch.allclose(mixture.weights, torch.tensor([.125, .125, .25, .5], dtype=torch.float64),
                                           rtol=0, atol=1e-15))
            t, x = fp.monitor_states(game, config, fp.round_config(config))
            with torch.no_grad():
                expected = sum(w * m(t, x) for w, m in zip(mixture.weights.tolist(), members))
                self.assertTrue(torch.allclose(mixture(t, x), expected, rtol=1e-12, atol=1e-14), model)

    def test_pruning_renormalizes(self):
        config = fp.FPConfig.smoke('linear', outer_damping=.5)
        game = MiningGame(fp.game_config('linear'))
        initial = fp._State(game, config).working[0]
        members = [deepcopy(initial).eval()] + [_perturbed(initial, s) for s in (4, 5, 6)]
        mixture = fp.EnsembleMixture(initial)
        mixture.append(members[0], 1.)
        dropped = [mixture.mix_in(member, .5, prune=.2) for member in members[1:]]
        # weights before pruning: [.5 .5], [.25 .25 .5], [.125 .125 .25 .5] -> the two oldest drop
        self.assertEqual(dropped, [0, 0, 2])
        self.assertEqual(mixture.members, 2)
        self.assertTrue(torch.allclose(mixture.weights, torch.tensor([1 / 3, 2 / 3], dtype=torch.float64)))
        t, x = fp.monitor_states(game, config, fp.round_config(config))
        with torch.no_grad():
            expected = members[2](t, x) / 3 + 2 * members[3](t, x) / 3
            self.assertTrue(torch.allclose(mixture(t, x), expected, rtol=1e-12, atol=1e-14))

    def test_only_default_body_actors(self):
        # Package 20261126d: exp actors are mixed too (tests/test_exp_fp.py); other bodies and modules are not.
        self.assertEqual(fp.EnsembleMixture(ExpEffortActor(4, 0, 8, 1e-4, 50.).double()).output, 'exp')
        self.assertEqual(fp.EnsembleMixture(EffortActor(4, 0, 8, .8).double()).output, 'cube')
        with self.assertRaises(TypeError):
            fp.EnsembleMixture(ExpEffortActor(4, 0, 8, 1e-4, 50., body='notebook').double())
        with self.assertRaises(TypeError):
            fp.EnsembleMixture(torch.nn.Linear(2, 1))


class IdealTests(unittest.TestCase):
    def test_damped_converges_undamped_cycles(self):
        for model in ('cara', 'linear'):
            game = MiningGame(fp.game_config(model, 10))
            start = [fp.INITIAL_ACTIONS[10]] * 10
            for eta in (.4, .5):
                rows = fp.ideal_simultaneous_reference(game, start, 60, 1e-4, eta)
                self.assertLess(rows[-1]['relative_rmse'], 1e-3, f'{model} {eta}')
            undamped = fp.ideal_simultaneous_reference(game, start, 60, 1e-4, 1.)
            self.assertGreater(undamped[-1]['relative_rmse'], .5, model)
            # one damped round by hand
            kappa = fp.effective_costs(game)
            row = fp.ideal_simultaneous_reference(game, start, 1, 1e-4, .5)[0]
            total = sum(start)
            by_hand = [.5 * a + .5 * max(math.sqrt(game.config.block_rate * (total - a) / kappa[i]) - (total - a), 0.)
                       for i, a in enumerate(start)]
            self.assertEqual(row['efforts'], by_hand)
        self.assertEqual(fp.ideal_simultaneous_reference(MiningGame(fp.game_config('crra')), [.8] * 4, 3, 1e-4, .5), [])

    def test_tullock_nash(self):
        game = MiningGame(fp.game_config('linear', 10))
        nash = fp.analytic_nash(game)
        self.assertEqual(int((nash > 0).sum()), 7)
        self.assertAlmostEqual(float(nash[6]), .075, places=3)


class StoppingRuleTests(unittest.TestCase):
    def test_stopping_rule(self):
        def first_stop(snapshots, window=5, low=10):
            for r in range(1, len(snapshots)):
                kept = snapshots[max(0, r + 1 - 2 * window):r + 1]
                drift, spread = (fp.window_drift(kept, window, .05) if len(kept) == 2 * window else (None, None))
                reason = fp.should_stop(r, drift, spread, low, 1., .001)
                if reason:
                    return r, reason
            return None, None
        generator = torch.Generator().manual_seed(3)
        base = 1 + torch.rand(400, dtype=torch.float64, generator=generator)
        noise = lambda: .01 * torch.randn(400, dtype=torch.float64, generator=generator)
        # Pure noise around a fixed policy: stationary soon after the minimum.
        stop, reason = first_stop([base + noise() for _ in range(60)])
        self.assertEqual(reason, 'stationary')
        self.assertLessEqual(stop, 30)
        # A steady drift of 0.4% per round under 1% noise never counts as stationary.
        self.assertEqual(first_stop([base * (1 + .004 * r) + noise() for r in range(60)]), (None, None))
        # Geometric convergence stops only once the remaining distance is below the noise.
        stop, _ = first_stop([base * (1 + .5 * .7 ** r) + noise() for r in range(60)])
        self.assertGreater(stop, 12)
        # A policy that no longer changes at all.
        self.assertEqual(first_stop([base.clone() for _ in range(12)]), (10, 'negligible'))
        # Nothing before min_rounds or before two full windows.
        self.assertIsNone(fp.should_stop(9, 0., 0., 10, 1., .001))
        self.assertIsNone(fp.should_stop(12, None, None, 10, 1., .001))


class _NaNActor(torch.nn.Module):
    def forward(self, t, x):
        return torch.full((len(x), 1), float('nan'), dtype=x.dtype)


def _acceptance_setup(model, paths=256):
    config = replace(fp.FPConfig.smoke(model), acceptance_paths=paths, gap_steps=8, gap_chunk=128)
    game = MiningGame(fp.game_config(model))
    actors = fp.initial_actors(game, fp.round_config(config), seed=3)
    for actor in actors:
        actor.eval().requires_grad_(False)
    return config, game, actors


def _ruinous(actor):
    """The same latent actor with effort (CARA, linear) or spending rate (CRRA) 4^3 = 64 everywhere."""
    ruinous = deepcopy(actor)
    with torch.no_grad():
        ruinous.initial_latent.fill_(4.)
    return ruinous


class AcceptanceRuleTests(unittest.TestCase):
    def test_identical_candidate_is_accepted_with_zero_difference(self):
        for model in fp.MODELS:
            with self.subTest(model=model):
                config, game, actors = _acceptance_setup(model)
                check = fp.acceptance_test(game, actors, 3, actors[3], deepcopy(actors[3]), config, 5)
                self.assertTrue(check['accepted'])
                self.assertEqual(check['candidate_minus_start'], 0.)
                self.assertEqual(check['catastrophic_games'], 0)
                self.assertGreater(check['tolerance'], 0.)

    def test_ruinous_candidate_is_rejected_and_leaving_it_is_accepted(self):
        for model in fp.MODELS:
            with self.subTest(model=model):
                config, game, actors = _acceptance_setup(model)
                ruinous = _ruinous(actors[3])
                check = fp.acceptance_test(game, actors, 3, actors[3], ruinous, config, 5)
                self.assertFalse(check['accepted'])
                self.assertIn(check['reason'], ('catastrophic games', 'worse than the start'))
                back = fp.acceptance_test(game, actors, 3, ruinous, actors[3], config, 5)
                self.assertTrue(back['accepted'])
                self.assertLess(back['candidate_minus_start'], 0.)

    def test_candidate_that_cannot_be_simulated_is_rejected(self):
        config, game, actors = _acceptance_setup('cara')
        check = fp.acceptance_test(game, actors, 1, actors[1], _NaNActor(), config, 5)
        self.assertFalse(check['accepted'])
        self.assertEqual(check['reason'], 'candidate could not be simulated')

    def test_pairing_uses_common_random_inputs(self):
        config, game, actors = _acceptance_setup('linear')
        profile = fp._profile(actors)
        base, other, error = fp.paired_player_costs(game, profile, profile, 2, 64, 8, 16, 9)
        self.assertIsNone(error)
        self.assertTrue(torch.equal(base, other))
        again, _, _ = fp.paired_player_costs(game, profile, profile, 2, 64, 8, 16, 9)
        self.assertTrue(torch.equal(base, again))


class RoundTests(unittest.TestCase):
    def test_rivals_are_the_mixtures_of_the_previous_round(self):
        config = _smoke('cara')
        game = MiningGame(fp.game_config('cara'))
        t, x = fp.monitor_states(game, config, fp.round_config(config))
        calls, original = [], fp._player_turn

        def spy(game_, config_, rounds, rivals, player, iteration, *args, **kwargs):
            with torch.no_grad():
                calls.append((iteration, player, [r(t, x) for r in rivals]))
            return original(game_, config_, rounds, rivals, player, iteration, *args, **kwargs)

        with mock.patch.object(fp, '_player_turn', spy), tempfile.TemporaryDirectory() as tmp:
            _run(config, Path(tmp) / 'run')
            saved = _load(Path(tmp) / 'run')
        state = fp._State(game, config)
        state.best_responses = saved['best_responses']
        self.assertEqual([(k, i) for k, i, _ in calls], [(k, i) for k in range(3) for i in range(4)])
        for k, i, actions in calls:
            expected = (state.working if k == 0 else state.mixtures_after(k))
            with torch.no_grad():
                for j in range(4):
                    self.assertTrue(torch.equal(actions[j], expected[j](t, x)), f'round {k}, player {i}, rival {j}')

    def test_mixture_after_two_rounds_by_hand(self):
        config = _smoke('linear', eta=.4)
        game = MiningGame(fp.game_config('linear'))
        t, x = fp.monitor_states(game, config, fp.round_config(config))
        with tempfile.TemporaryDirectory() as tmp:
            _run(config, Path(tmp) / 'run', stop_after=2)
            saved = _load(Path(tmp) / 'run')
        state = fp._State(game, config)
        initial = [deepcopy(a).eval() for a in state.working]
        state.load(saved)
        responses = []
        for r in range(2):
            row = []
            for i in range(4):
                actor = deepcopy(initial[i])
                actor.load_state_dict(saved['best_responses'][i][r])
                row.append(actor.eval())
            responses.append(row)
        with torch.no_grad():
            for i in range(4):
                expected = (.36 * initial[i](t, x) + .24 * responses[0][i](t, x) + .4 * responses[1][i](t, x))
                self.assertTrue(torch.allclose(state.mixtures[i](t, x), expected, rtol=1e-12, atol=1e-14), i)

    def test_workers_do_not_change_results(self):
        config = _smoke('linear', players=10)
        with tempfile.TemporaryDirectory() as tmp:
            one = _run(config, Path(tmp) / 'one', workers=1)
            many = _run(config, Path(tmp) / 'many', workers=3)
            a, b = _load(Path(tmp) / 'one'), _load(Path(tmp) / 'many')
        for key in STATE_KEYS:
            self.assertTrue(_equal(a[key], b[key]), key)
        self.assertEqual(_strip(one['history']), _strip(many['history']))
        self.assertEqual(_strip(one['final_probes']), _strip(many['final_probes']))

    def test_rejections_and_fresh_critics_with_workers_and_resume(self):
        # Tiny tolerances reject most searches, so undoing searches and refitting critics are exercised.
        config = replace(_smoke('cara', eta=.4, acceptance_z=1e-9, acceptance_relative=1e-9), outer_iterations=5)
        with tempfile.TemporaryDirectory() as tmp:
            straight = _run(config, Path(tmp) / 'straight')
            paused = _run(config, Path(tmp) / 'split', stop_after=2, workers=2)
            self.assertEqual((paused['status'], paused['completed_rounds']), ('paused', 2))
            split = _run(config, Path(tmp) / 'split', resume=True, workers=3)
            a, b = _load(Path(tmp) / 'straight'), _load(Path(tmp) / 'split')
        checks = [t['acceptance_test'] for row in straight['history'] for t in row['turns']]
        self.assertTrue(any(not c['accepted'] for c in checks))
        self.assertTrue(any(c.get('critic_reset') for c in checks))
        for key in STATE_KEYS:
            self.assertTrue(_equal(a[key], b[key]), key)
        self.assertEqual(_strip(straight['history']), _strip(split['history']))
        self.assertEqual(_strip(straight['final_probes']), _strip(split['final_probes']))
        self.assertEqual(_strip(straight['final_common_state_evaluations']),
                         _strip(split['final_common_state_evaluations']))

    def test_resume_refuses_other_settings(self):
        config = _smoke('cara')
        with tempfile.TemporaryDirectory() as tmp:
            _run(config, Path(tmp) / 'run', stop_after=1)
            with self.assertRaisesRegex(ValueError, 'differs'):
                _run(replace(config, outer_damping=.4), Path(tmp) / 'run', resume=True)
            with self.assertRaises(FileExistsError):
                _run(config, Path(tmp) / 'run')


class OutputTests(unittest.TestCase):
    def test_report_summary_gains_and_saved_profiles(self):
        config = _smoke('cara', eta=.5)
        game = MiningGame(fp.game_config('cara'))
        with tempfile.TemporaryDirectory() as tmp:
            report = _run(config, Path(tmp) / 'run')
            summary = (Path(tmp) / 'run' / 'fp_summary.md').read_text()
            figure = (Path(tmp) / 'run' / 'fp_progress.png').is_file()
            loaded, _, profiles, completed = fp.load_run_profiles(Path(tmp) / 'run', every_round=True)
            saved = _load(Path(tmp) / 'run')
        self.assertTrue(figure)
        self.assertEqual((loaded, completed, report['status']), (config, 3, 'complete'))
        self.assertEqual(sorted(profiles), ['simultaneous_final', 'simultaneous_last_best_responses',
                                            'simultaneous_previous_round', 'simultaneous_round_1',
                                            'simultaneous_round_2', 'simultaneous_round_3'])
        t, x = fp.monitor_states(game, config, fp.round_config(config))
        with torch.no_grad():
            self.assertTrue(torch.equal(profiles['simultaneous_final'](t, x), profiles['simultaneous_round_3'](t, x)))
            self.assertTrue(torch.equal(profiles['simultaneous_previous_round'](t, x),
                                        profiles['simultaneous_round_2'](t, x)))
        expected = fp.ideal_simultaneous_reference(game, report['initial_mean_efforts'], 3, config.entry_epsilon, .5)
        self.assertEqual(report['ideal_simultaneous'], expected)
        evaluated = report['final_common_state_evaluations'][0]['policies']
        self.assertEqual(sorted(evaluated), ['simultaneous_final', 'simultaneous_last_best_responses',
                                             'simultaneous_previous_round'])
        for row in report['history']:
            self.assertEqual(row['outer_damping'], .5)
            gains = [t['improvement']['gain'] for t in row['turns']]
            self.assertTrue(all(t['improvement']['source'].startswith('gap games') for t in row['turns']))
            self.assertAlmostEqual(row['exploitability_estimate']['gain_sum'], sum(gains), places=14)
            self.assertEqual(row['largest_best_response_residual'],
                             max(t['best_response_residual'] for t in row['turns']))
            self.assertIn('last_best_responses', row['monitor'])
        self.assertEqual(report['history'][0]['turns'][0]['rivals'], 'the profile of the previous round (frozen)')
        self.assertEqual(report['history'][1]['turns'][0]['rivals'],
                         'the damped mixture profile of the previous round (frozen)')
        self.assertEqual([t['mixture_members'] for t in report['history'][-1]['turns']], [4] * 4)
        self.assertEqual(len(report['final_probes']), 4)
        for text in ('Largest best-response residual', 'Ideal damped (eta 0.5)', 'Last best responses vs Nash',
                     'Mixture members per player after the last round: 4, 4, 4, 4.', 'eta = 0.5',
                     'Final probes'):
            self.assertIn(text, summary)
        self.assertEqual(len(saved['best_responses'][0]), 3)
        self.assertEqual(saved['version'], fp.CHECKPOINT_VERSION)

    def test_fd_comparison_report(self):
        from scripts import fp_fd_compare
        row = dict(rms=[.03, .02, .03, .0015], ref_rms=[1., .44, .49, .0021], relative=[.03, .045, .06, None],
                   pooled_relative=.036)
        row = fp_fd_compare._with_pooled(dict(row))
        self.assertAlmostEqual(row['pooled_relative_players_1_3'],
                               math.sqrt((.03 ** 2 + .02 ** 2 + .03 ** 2) / (1 + .44 ** 2 + .49 ** 2)))
        report = dict(finest='/fd/p61', query_states='/q.pt', states=64000, low_states=801,
                      fd_convergence={'/fd/p41': dict(points=41, time_steps=64, actions=row)},
                      runs={'/runs/a': dict(completed_rounds=40, status='complete', outer_damping=.5,
                                            policies=['simultaneous_final'],
                                            simultaneous_final=dict(actions=row, actions_low=row, actions_t0=row),
                                            every_round={'simultaneous_round_1': dict(actions=row)})})
        with tempfile.TemporaryDirectory() as tmp:
            fp_fd_compare.write_report(report, Path(tmp))
            text = (Path(tmp) / 'report.md').read_text()
        self.assertIn('| `a` (eta 0.5, 40 rounds, complete) | simultaneous_final |', text)
        self.assertIn('The mixture profile after every round', text)


if __name__ == '__main__':
    unittest.main()

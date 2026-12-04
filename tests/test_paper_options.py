"""Package FiniteAgentGames-Clean-DampedFP-Paper-20261202a: the Poisson actor loss of exp actors (--exp-loss poisson)
and reference-free monitor states (--monitor-law initial)."""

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
from tests.test_exp_fix import _fresh, _real_table
from tests.test_sobolev_fp import STATE_KEYS, _equal, _load, _run, _strip


def _manual_poisson_fit(actor, data, steps, batch, seed, lr=1e-3, scale_floor=.05):
    """The Poisson deviance written out directly: (a - y - y log(a / y)) / s, a / s at y = 0."""
    optimizer = torch.optim.Adam(actor.parameters(), lr=lr)
    generator = torch.Generator().manual_seed(seed)
    y, x = data['targets'], data['states']
    scale = max(float(y.square().mean().sqrt()), scale_floor)
    actor.train().requires_grad_(True)
    for _ in range(steps):
        index = torch.randint(len(x), (min(batch, len(x)),), generator=generator)
        a = actor.latent_to_action(actor.latent(data['times'][index], x[index]), x[index])
        yi = y[index]
        positive = yi > 0
        deviance = torch.where(positive, a - yi - yi * torch.log(a / torch.where(positive, yi, torch.ones_like(yi))),
                               a)
        loss = deviance.mean() / scale
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
    actor.eval().requires_grad_(False)


class SettingsTests(unittest.TestCase):
    def test_defaults_and_validation(self):
        default = fp.FPConfig()
        self.assertEqual((default.exp_loss, default.monitor_law), ('mixed', 'nash'))
        config = fp.FPConfig(model='cara', actor_form='exp', exp_loss='poisson', monitor_law='initial')
        self.assertEqual(fp.round_config(config).actor_loss, 'poisson')
        self.assertEqual(fp.round_config(fp.FPConfig(actor_form='exp')).actor_loss, 'mixed')
        for bad in (dict(exp_loss='poisson'), dict(actor_form='exp', exp_loss='huber'),
                    dict(actor_form='exp', exp_loss='poisson', exp_near_zero='one_sided'),
                    dict(monitor_law='nash_or_initial')):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(**bad)

    def test_command_line(self):
        argv = ['--model', 'cara', '--players', '10', '--output', '/tmp/x', '--actor', 'exp', '--exp-loss', 'poisson',
                '--monitor-law', 'initial', '--actor-init', 'random']
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv)
        config = run.call_args.args[0]
        self.assertEqual((config.exp_loss, config.monitor_law, config.actor_init), ('poisson', 'initial', 'random'))
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv[:10])
        config = run.call_args.args[0]
        self.assertEqual((config.exp_loss, config.monitor_law), ('poisson', 'nash'))

    def test_older_checkpoint_configs_take_the_old_behaviour(self):
        fields = fp._plain(fp.asdict(fp.FPConfig(model='crra', actor_form='exp')))
        for name in ('exp_loss', 'monitor_law'):
            del fields[name]
        config = fp.config_from_checkpoint(fields)
        self.assertEqual((config.exp_loss, config.monitor_law), ('mixed', 'nash'))
        self.assertIn(10, fp.READABLE_CHECKPOINTS)
        self.assertIn(11, fp.READABLE_CHECKPOINTS)


class LossTests(unittest.TestCase):
    def test_log_action_is_the_log_of_the_action(self):
        rate = ExpRateActor(4, 2, .3, 8).double()
        effort = ExpEffortActor(4, 1, 8).double()
        x = torch.tensor([[.5, .2, 4., .1], [.5, .2, .01, .1], [.5, .2, .3, .1]], dtype=torch.float64)
        f = torch.tensor([[-30.], [.4], [10.]], dtype=torch.float64)    # 10 > log 50: the cap is active
        for actor in (rate, effort):
            expected = actor.latent_to_action(f, x).log()
            self.assertTrue(torch.allclose(actor.log_action(f, x), expected, rtol=0, atol=1e-12), type(actor))

    def test_gradient_in_the_log_output_is_the_residual(self):
        """d/df of (a - y - y log(a / y)) / s is (a - y) / s on every row, y = 0 included."""
        actor = ExpRateActor(4, 1, .3, 8).double()
        x = torch.tensor([[.5, .2, .4, .1], [.5, 1.5, .4, .1], [.5, .05, .4, .1], [.5, .7, .4, .1]],
                         dtype=torch.float64)
        y = torch.tensor([[.3], [0.], [2e-4], [1.2]], dtype=torch.float64)
        f = torch.tensor([[-1.], [.3], [-6.], [1.5]], dtype=torch.float64, requires_grad=True)
        s = .7
        a = actor.latent_to_action(f, x)
        loss = (a - y + torch.special.xlogy(y, y) - y * actor.log_action(f, x)).sum() / s
        loss.backward()
        self.assertTrue(torch.allclose(f.grad, (a.detach() - y) / s, rtol=1e-12, atol=1e-15))
        with torch.no_grad():         # zero at a = y, positive elsewhere (Bregman divergence)
            at = actor.native_to_latent(.3 * y.clamp_min(1e-12) / x[:, 1:2])
            a0 = actor.latent_to_action(at, x)
            d0 = a0 - y + torch.special.xlogy(y, y) - y * actor.log_action(at, x)
            self.assertLess(float(d0[[0, 2, 3]].abs().max()), 1e-12)
            self.assertTrue(bool((loss.detach() > 0)))

    def test_fit_matches_the_written_out_loss(self):
        for model in ('crra', 'cara'):
            game, config, data = _real_table(model)
            actor, other = _fresh(game, config, 1), _fresh(game, config, 1)
            result = fit_actor(actor, torch.optim.Adam(actor.parameters(), lr=1e-3), data, 15, 16,
                               torch.Generator().manual_seed(5), loss_kind='poisson')
            _manual_poisson_fit(other, data, 15, 16, 5)
            for (name, left), right in zip(actor.state_dict().items(), other.state_dict().values()):
                self.assertTrue(torch.allclose(left, right, rtol=1e-10, atol=1e-12), f'{model} {name}')
            self.assertEqual(result['actor_loss'], 'poisson')
            self.assertNotIn('actor_latent_weight', result)

    def test_refusals(self):
        game, config, data = _real_table('crra')
        latent = fp.initial_actors(game, fp.round_config(fp.FPConfig(model='crra')), 1)[1]
        with self.assertRaises(TypeError):
            fit_actor(latent, torch.optim.Adam(latent.parameters()), data, 1, 8, torch.Generator(),
                      loss_kind='poisson')
        actor = _fresh(game, config, 1)
        with self.assertRaises(ValueError):
            fit_actor(actor, torch.optim.Adam(actor.parameters()), data, 1, 8, torch.Generator(),
                      loss_kind='poisson', near_zero='one_sided')

    def test_exits_are_pushed_down_and_entries_up(self):
        """From effort about 1e-6, a positive target pulls the effort up (the gradient in f is (a - y) / s, which does
        not vanish as a -> 0), and from effort 1 a zero target pushes it down."""
        game, config, data = _real_table('cara')
        data = dict(data)
        y = torch.full_like(data['targets'], .5)
        data['targets'], data['signed_action_targets'] = y, y
        data['latent_targets'] = torch.full_like(y, math.log(.5))
        up = _fresh(game, config, 1)
        with torch.no_grad():
            up.initial_latent.fill_(math.log(1e-6))
        with torch.no_grad():
            before = float(up(data['times'], data['states']).mean())
        fit_actor(up, torch.optim.Adam(up.parameters(), lr=1e-2), data, 50, 64, torch.Generator().manual_seed(3),
                  loss_kind='poisson')
        with torch.no_grad():
            after = float(up(data['times'], data['states']).mean())
        self.assertGreater(after, 100 * before)
        zero = torch.zeros_like(y)
        data['targets'], data['signed_action_targets'] = zero, zero
        data['latent_targets'] = torch.full_like(y, math.log(1e-4))
        down = _fresh(game, config, 1)
        with torch.no_grad():
            start = float(down(data['times'], data['states']).mean())
        fit_actor(down, torch.optim.Adam(down.parameters(), lr=1e-2), data, 50, 64, torch.Generator().manual_seed(3),
                  loss_kind='poisson')
        with torch.no_grad():
            self.assertLess(float(down(data['times'], data['states']).mean()), .5 * start)


class MonitorTests(unittest.TestCase):
    def test_initial_law_needs_no_reference(self):
        for model in ('cara', 'linear', 'crra'):
            game = MiningGame(fp.game_config(model, 4))
            nash_cfg = fp.FPConfig.smoke(model, 4)
            initial_cfg = fp.FPConfig.smoke(model, 4, monitor_law='initial')
            t1, x1 = fp.monitor_states(game, nash_cfg, fp.round_config(nash_cfg))
            t2, x2 = fp.monitor_states(game, initial_cfg, fp.round_config(initial_cfg))
            if model == 'crra':      # no analytic point: both laws are the constant initial profile
                self.assertTrue(torch.equal(x1, x2) and torch.equal(t1, t2))
            else:
                self.assertFalse(torch.equal(x1, x2), model)
                with mock.patch.object(fp, 'analytic_nash', side_effect=AssertionError('reference used')):
                    t3, x3 = fp.monitor_states(game, initial_cfg, fp.round_config(initial_cfg))
                self.assertTrue(torch.equal(x2, x3) and torch.equal(t2, t3))


class RunTests(unittest.TestCase):
    def test_paper_configuration_runs_with_workers_and_resume(self):
        config = replace(fp.FPConfig.smoke('cara', 4, actor_form='exp', exp_loss='poisson', monitor_law='initial',
                                           actor_init='random', sobolev_beta=.1, score_validation_games=16),
                         outer_iterations=3)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            whole = _run(config, a)
            _run(config, b, workers=2, stop_after=1)
            resumed = _run(config, b, resume=True, workers=3)
            for key in STATE_KEYS:
                self.assertTrue(_equal(_load(a)[key], _load(b)[key]), key)
            self.assertEqual(_strip(whole['history']), _strip(resumed['history']))
            self.assertEqual(_strip(whole['final_probes']), _strip(resumed['final_probes']))
            self.assertEqual((whole['config']['exp_loss'], whole['config']['monitor_law']), ('poisson', 'initial'))
            title = (Path(a) / 'fp_summary.md').read_text().splitlines()[0]
            self.assertIn('Poisson actor loss', title)
            self.assertIn('initial-law monitor states', title)
            with self.assertRaises(ValueError):
                _run(replace(config, exp_loss='mixed'), b, resume=True)

    def test_the_loss_reaches_every_actor_fit(self):
        calls = []
        from finite_player_mining import crra_experiment
        real = crra_experiment.fit_actor

        def spy(*args, **kwargs):
            calls.append((kwargs.get('loss_kind'), kwargs.get('near_zero')))
            return real(*args, **kwargs)

        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', exp_loss='poisson', actor_init='random'),
                         outer_iterations=1)
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(crra_experiment, 'fit_actor',
                                                                        side_effect=spy):
            _run(config, folder)
        self.assertTrue(calls and all(c == ('poisson', None) for c in calls))


if __name__ == '__main__':
    unittest.main()

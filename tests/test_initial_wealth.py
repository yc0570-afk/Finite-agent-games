"""Package 20261208a: initial wealth N(mean, sd^2) for every miner (--initial-wealth-mean, --initial-wealth-std) in
CARA, the general linear game and the general CRRA game: the game (Gaussian law, CARA cost referenced to the mean),
the standardized network inputs, the scaled spending-rate actors, the scores, the run records, the FD scripts and the
names of della/wealth_names.py. The defaults are unchanged (bitwise checks of whole runs are in the package notes).

Run from the CRRA directory:  python -m unittest tests.test_initial_wealth -v
"""
from argparse import Namespace
from dataclasses import asdict, replace
import importlib.util
import io
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.crra_experiment import make_profile
from finite_player_mining.model import (GameConfig, MiningGame, initial_median, network_wealth, rate_scale,
                                        with_initial_wealth, with_ruin_penalty)
from finite_player_mining.networks import (ExpEffortActor, ExpRateActor, RelativeValueCritic, ValueCritic,
                                           wealth_features)
from finite_player_mining.sobolev import (LogScoreNetwork, ScoreNetwork, _with_sobolev, critic_objective,
                                          score_matching_loss, spatial_derivatives)
from finite_player_mining.training import fit_critic_batch
from scripts.fd_reference import general_game, initial_law_record, sample_initial_law, same_initial_law
from tests.test_sobolev_fp import _run

HERE = Path(__file__).resolve().parents[1]
DT = torch.float64


def _same(a, b):
    """Bitwise equality of nested tensors, dicts and lists."""
    if isinstance(a, torch.Tensor):
        return isinstance(b, torch.Tensor) and a.dtype == b.dtype and torch.equal(a, b)
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_same(p, q) for p, q in zip(a, b))
    return a == b


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / 'della' / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class GameTests(unittest.TestCase):
    def test_with_initial_wealth(self):
        for preset in (GameConfig.ten_player_participation(), GameConfig.ten_player_linear_general(),
                       GameConfig.four_player_crra_general()):
            self.assertIs(with_initial_wealth(preset), preset)
            game = with_initial_wealth(preset, 90, 5)
            self.assertEqual((game.initial_law, game.initial_mean, game.initial_std), ('gaussian', 90., 5.))
            self.assertEqual((game.reference_wealth, game.wealth_spread), (90., 5.))
            self.assertEqual((initial_median(game), network_wealth(game), rate_scale(game)), (90., (90., 5.), 90.))
            MiningGame(game)
            self.assertEqual(replace(game, initial_law=preset.initial_law, initial_mean=preset.initial_mean,
                                     initial_std=preset.initial_std, reference_wealth=0., wealth_spread=1.), preset)
        crra = GameConfig.four_player_crra_general()
        self.assertEqual(initial_median(crra), math.exp(crra.initial_mean))
        self.assertEqual((network_wealth(crra), rate_scale(crra)), (None, 1.))
        for bad in ((90, None), (None, 5), (0, 5), (90, 0), (-1, 5), (float('nan'), 5), (True, 5)):
            with self.assertRaises(ValueError):
                with_initial_wealth(crra, *bad)
        with self.assertRaises(ValueError):                 # CRRA wealth must stay positive
            MiningGame(with_initial_wealth(crra, 30, 5))
        for other in (GameConfig.four_player_crra(), GameConfig.double_exponential()):
            with self.assertRaises(ValueError):
                with_initial_wealth(other, 90, 5)
        with self.assertRaises(ValueError):
            MiningGame(replace(crra, wealth_spread=5.))      # a spread needs a reference wealth

    def test_penalty_on_the_gaussian_crra_game(self):
        game = with_ruin_penalty(with_initial_wealth(GameConfig.four_player_crra_general(), 90, 5), 0, 0)
        self.assertEqual((game.ruin_penalty, game.ruin_threshold, game.initial_law), (0., 0., 'gaussian'))
        x = MiningGame(game).sample_initial(4096, torch.Generator().manual_seed(0))
        self.assertTrue((x > 0).all())
        self.assertAlmostEqual(float(x.mean()), 90., delta=.2)
        self.assertAlmostEqual(float(x.std()), 5., delta=.1)

    def test_cara_cost_reference_is_a_positive_multiple(self):
        plain = GameConfig.ten_player_participation()
        shifted = replace(plain, reference_wealth=3., wealth_spread=.5)
        a, b = MiningGame(plain), MiningGame(shifted)
        gammas = torch.tensor(plain.risk_aversions, dtype=DT)
        factor = torch.exp(3. * gammas)
        x = 3. + .5 * torch.randn(64, 10, generator=torch.Generator().manual_seed(1), dtype=DT)
        torch.testing.assert_close(b.terminal_cost(x), a.terminal_cost(x) * factor, rtol=1e-13, atol=0)
        torch.testing.assert_close(b.terminal_gradient(x), a.terminal_gradient(x) * factor, rtol=1e-13, atol=0)
        actions = a.constant_equilibrium()['actions']
        torch.testing.assert_close(b.constant_values(.3, x, actions), a.constant_values(.3, x, actions) * factor,
                                   rtol=1e-12, atol=0)
        torch.testing.assert_close(b.constant_value_gradients(.3, x, actions),
                                   a.constant_value_gradients(.3, x, actions) * factor, rtol=1e-12, atol=0)
        torch.testing.assert_close(b.constant_equilibrium()['actions'], actions, rtol=0, atol=0)
        torch.testing.assert_close(b.terminal_effective_rewards(x), a.terminal_effective_rewards(x), rtol=0, atol=0)
        # The linear and CRRA costs do not depend on the reference wealth.
        for preset in (GameConfig.ten_player_linear_general(), GameConfig.four_player_crra_general()):
            y = 90. + 5. * torch.randn(8, len(preset.costs), generator=torch.Generator().manual_seed(2), dtype=DT)
            torch.testing.assert_close(MiningGame(with_initial_wealth(preset, 90, 5)).terminal_cost(y),
                                       MiningGame(replace(preset, initial_law='gaussian', initial_mean=90.,
                                                          initial_std=5.)).terminal_cost(y), rtol=0, atol=0)

    def test_cara_cost_is_of_order_one_at_the_mean(self):
        game = MiningGame(with_initial_wealth(GameConfig.ten_player_participation(), 90, 5))
        g = game.terminal_cost(torch.full((1, 10), 90., dtype=DT))[0]
        torch.testing.assert_close(g, 1. / torch.tensor(game.config.risk_aversions, dtype=DT), rtol=1e-15, atol=0)


class NetworkTests(unittest.TestCase):
    def test_wealth_features(self):
        x = 90. + 5. * torch.randn(16, 4, generator=torch.Generator().manual_seed(3), dtype=DT)
        self.assertTrue(torch.equal(wealth_features(x, False), x))
        self.assertTrue(torch.equal(wealth_features(x, True), torch.cat((x, x.log()), -1)))
        f = wealth_features(x, True, (90., 5.))
        torch.testing.assert_close(f[:, :4], (x - 90.) / 5., rtol=0, atol=0)
        torch.testing.assert_close(f[:, 4:], (x.log() - math.log(90.)) * 18., rtol=1e-15, atol=1e-15)
        self.assertLess(float((f[:, 4:] - f[:, :4]).abs().max()), .2)          # both about N(0, 1)

    def test_critic_inputs_and_physical_gradient(self):
        for preset in (GameConfig.ten_player_participation(), GameConfig.four_player_crra_general()):
            game = MiningGame(with_initial_wealth(preset, 90, 5))
            critic = fp.make_critic(game, 0, 16).double()
            torch.nn.init.normal_(critic.correction.linear2.weight, std=.1)
            self.assertEqual(critic.wealth, (90., 5.))
            x = 90. + 5. * torch.randn(8, game.n, generator=torch.Generator().manual_seed(4), dtype=DT)
            t = torch.full((8, 1), .25, dtype=DT)
            gradient = critic.gradient(t, x)
            h = 1e-5
            for j in range(game.n):
                e = torch.zeros_like(x)
                e[:, j] = h
                fd = (critic(t, x + e) - critic(t, x - e)) / (2 * h)
                torch.testing.assert_close(gradient[:, j:j + 1], fd, rtol=1e-6, atol=1e-9)
            plain = ValueCritic(MiningGame(preset), 0, 16)
            self.assertIsNone(plain.wealth)

    def test_rate_actor_scale(self):
        base = ExpRateActor(4, 1, .3, 16, init='default')
        torch.manual_seed(5)
        scaled_default = ExpRateActor(4, 1, .3, 16, init='default', rate_scale=1.)
        torch.manual_seed(5)
        again = ExpRateActor(4, 1, .3, 16, init='default')
        x = 1. + .5 * torch.rand(32, 4, generator=torch.Generator().manual_seed(6), dtype=DT)
        t = torch.rand(32, 1, generator=torch.Generator().manual_seed(7), dtype=DT)
        self.assertTrue(torch.equal(scaled_default(t, x), again(t, x)))
        self.assertEqual(base.rate_denominator, .3)
        actor = ExpRateActor(4, 1, .3, 16, init='default', wealth=(90., 5.), rate_scale=90.)
        y = 90. + 5. * torch.randn(32, 4, generator=torch.Generator().manual_seed(8), dtype=DT)
        f = actor.latent(t, y)
        effort = actor(t, y)
        torch.testing.assert_close(effort, f.exp() * y[:, 1:2] / (.3 * 90.), rtol=1e-15, atol=0)
        torch.testing.assert_close(actor.spending_rate(t, y), .3 * effort / y[:, 1:2], rtol=1e-14, atol=0)
        torch.testing.assert_close(actor.log_action(f, y), effort.log(), rtol=1e-13, atol=1e-13)
        torch.testing.assert_close(actor.action_to_latent(effort, y), f, rtol=1e-12, atol=1e-12)
        self.assertAlmostEqual(float(actor.log_effort_threshold(1e-3, y)[0]),
                               math.log(.3 * 90. * 1e-3 / float(y[0, 1])), places=12)

    def test_training_and_monitor_actors_start_at_the_initial_effort(self):
        config = fp.FPConfig(model='crra', actor_form='exp', initial_wealth_mean=90., initial_wealth_std=5.,
                             ruin_penalty=0., ruin_threshold=0.)
        game = MiningGame(fp.fp_game_config(config))
        x = torch.full((3, 4), 90., dtype=DT)
        t = torch.tensor([[0.], [.5], [1.]], dtype=DT)
        for actor in fp.training_actors(game, config, fp.round_config(config), 0):
            self.assertEqual((actor.wealth, actor.rate_scale), ((90., 5.), 90.))
            torch.testing.assert_close(actor(t, x), torch.full((3, 1), config.initial_action, dtype=DT),
                                       rtol=1e-14, atol=0)
        random = fp.training_actors(game, replace(config, actor_init='random'), fp.round_config(config), 0)
        efforts = torch.cat([actor(t, x) for actor in random], 1)
        self.assertTrue(((efforts > .5) & (efforts < 10.)).all())   # about 1 / c at x = 90, not 90 / c
        for actor in make_profile(game, fp.round_config(config)).actors:
            torch.testing.assert_close(actor(t, x), torch.full((3, 1), config.initial_action, dtype=DT),
                                       rtol=1e-12, atol=0)
        cara = fp.FPConfig(model='cara', players=10, actor_form='exp', initial_wealth_mean=90., initial_wealth_std=5.)
        cgame = MiningGame(fp.fp_game_config(cara))
        for actor in fp.training_actors(cgame, cara, fp.round_config(cara), 0):
            self.assertIsInstance(actor, ExpEffortActor)
            self.assertEqual(actor.wealth, (90., 5.))

    def test_mixture(self):
        config = fp.FPConfig(model='crra', actor_form='exp', actor_init='random', initial_wealth_mean=90.,
                             initial_wealth_std=5., ruin_penalty=0., ruin_threshold=0.)
        game = MiningGame(fp.fp_game_config(config))
        a, b = fp.training_actors(game, config, fp.round_config(config), 0)[:2]
        mixture = fp.EnsembleMixture(a)
        mixture.append(a, 1.)
        y = 90. + 5. * torch.randn(16, 4, generator=torch.Generator().manual_seed(9), dtype=DT)
        t = torch.rand(16, 1, generator=torch.Generator().manual_seed(10), dtype=DT)
        torch.testing.assert_close(mixture(t, y), a(t, y), rtol=1e-13, atol=0)
        c = fp.training_actors(game, config, fp.round_config(config), 1)[0]
        mixture.mix_in(c, .5)
        torch.testing.assert_close(mixture(t, y), .5 * a(t, y) + .5 * c(t, y), rtol=1e-13, atol=0)
        other = ExpRateActor(4, 0, a.cost, 64, init='default', wealth=(90., 5.), rate_scale=1.)
        with self.assertRaises(ValueError):
            mixture.append(other, .1)


class ScoreTests(unittest.TestCase):
    def test_physical_score_network(self):
        torch.manual_seed(11)
        net = ScoreNetwork(3, 8, wealth=(90., 5.))
        x = 90. + 5. * torch.randn(32, 3, generator=torch.Generator().manual_seed(12), dtype=DT)
        t = torch.rand(32, 1, generator=torch.Generator().manual_seed(13), dtype=DT)
        y = (x - 90.) / 5.
        torch.testing.assert_close(net(t, x), net.network(torch.cat((t, y), 1)) / 5., rtol=1e-15, atol=0)
        inner = lambda tt, yy: net.network(torch.cat((tt, yy), 1))
        torch.testing.assert_close(score_matching_loss(net, t, x), score_matching_loss(inner, t, y) / 25.,
                                   rtol=1e-12, atol=1e-14)
        torch.manual_seed(11)
        raw = ScoreNetwork(3, 8)
        self.assertTrue(torch.equal(raw(t, x), raw.network(torch.cat((t, x), 1))))

    def test_log_score_network(self):
        torch.manual_seed(14)
        net = LogScoreNetwork(4, 8, wealth=(90., 5.))
        x = 90. + 5. * torch.randn(32, 4, generator=torch.Generator().manual_seed(15), dtype=DT)
        t = torch.rand(32, 1, generator=torch.Generator().manual_seed(16), dtype=DT)
        z = x.log()
        y = (z - math.log(90.)) * 18.
        torch.testing.assert_close(net.log_score(t, z), net.network(torch.cat((t, y), 1)) * 18., rtol=1e-15, atol=0)
        torch.testing.assert_close(net(t, x), (net.log_score(t, z) - 1.) / x, rtol=1e-15, atol=0)

    def test_score_of_a_gaussian_is_learnable_in_standardized_coordinates(self):
        torch.manual_seed(17)
        net = ScoreNetwork(2, 16, wealth=(90., 5.))
        g = torch.Generator().manual_seed(18)
        optimizer = torch.optim.Adam(net.parameters(), lr=.01)
        for _ in range(400):
            x = 90. + 5. * torch.randn(256, 2, generator=g, dtype=DT)
            t = torch.rand(256, 1, generator=g, dtype=DT)
            optimizer.zero_grad()
            score_matching_loss(net, t, x).backward()
            optimizer.step()
        x = 90. + 5. * torch.randn(512, 2, generator=g, dtype=DT)
        exact = -(x - 90.) / 25.
        with torch.no_grad():
            error = (net(torch.full((512, 1), .5, dtype=DT), x) - exact).square().mean().sqrt() / exact.square().mean().sqrt()
        self.assertLess(float(error), .1)


class RelativeCriticTests(unittest.TestCase):
    def setUp(self):
        self.game = MiningGame(with_initial_wealth(GameConfig.ten_player_participation(), 90, 5))
        torch.manual_seed(22)
        self.critic = fp.make_critic(self.game, 2, 16, 'relative').double()
        g = torch.Generator().manual_seed(23)
        self.x = 90. + 5. * torch.randn(24, 10, generator=g, dtype=DT)
        self.t = torch.rand(24, 1, generator=g, dtype=DT)
        self.y = self.game.terminal_cost(self.x)[:, 2:3] * (1. + .1 * torch.randn(24, 1, generator=g, dtype=DT))

    def test_form(self):
        critic, x, t = self.critic, self.x, self.t
        self.assertIsInstance(critic, RelativeValueCritic)
        g = self.game.terminal_cost(x)[:, 2:3]
        torch.testing.assert_close(critic(t, x), g, rtol=0, atol=0)          # starts at the terminal cost
        torch.nn.init.normal_(critic.correction.linear2.weight, std=.1)
        n = critic.correction(t, critic.features(x))
        torch.testing.assert_close(critic(t, x), g * (1. + (1. - t) * n), rtol=1e-14, atol=0)
        torch.testing.assert_close(critic.regression_scale(x), g, rtol=0, atol=0)
        gradient = critic.gradient(t, x)
        h = 1e-5
        for j in (0, 2, 9):
            e = torch.zeros_like(x)
            e[:, j] = h
            torch.testing.assert_close(gradient[:, j:j + 1], (critic(t, x + e) - critic(t, x - e)) / (2 * h),
                                       rtol=1e-6, atol=1e-10)
        with self.assertRaises(ValueError):
            fp.make_critic(MiningGame(GameConfig.ten_player_linear_general()), 0, 16, 'relative')
        with self.assertRaises(ValueError):
            fp.make_critic(self.game, 0, 16, 'other')
        self.assertIs(type(fp.make_critic(self.game, 0, 16)), ValueCritic)

    def test_relative_regressions(self):
        critic, x, t, y = self.critic, self.x, self.t, self.y
        torch.nn.init.normal_(critic.correction.linear2.weight, std=.1)
        g = self.game.terminal_cost(x)[:, 2:3]
        with torch.no_grad():
            expected = float(((critic(t, x) - y) / g).square().mean())
        optimizer = torch.optim.Adam(critic.parameters(), lr=0.)
        self.assertAlmostEqual(fit_critic_batch(critic, optimizer, t, x, y), expected, places=12)
        out = critic_objective(critic, t, x, y)
        self.assertAlmostEqual(float(out['mc'].detach()), expected, places=12)
        torch.manual_seed(24)
        score = ScoreNetwork(10, 8, wealth=(90., 5.))
        out = critic_objective(critic, t, x, y, sobolev_weight=.1, score=score, sobolev_form='residual')
        residual = lambda tt, state: (critic.horizon - tt) * critic.correction(tt, critic.features(state))
        _, gradient, laplacian = spatial_derivatives(residual, t, x)
        with torch.no_grad():
            coefficient = score(t, x)
        manual = _with_sobolev(((critic(t, x) - y) / g).square().mean(), .1, gradient, laplacian, coefficient,
                               (y - g) / g)
        for key in ('loss', 'mc', 'sobolev'):
            self.assertAlmostEqual(float(out[key].detach()), float(manual[key].detach()), places=10)
        for form in ('raw', 'residual+cv'):
            with self.assertRaises(ValueError):
                critic_objective(critic, t, x, y, sobolev_weight=.1, score=score, sobolev_form=form)

    def test_config(self):
        self.assertEqual(fp.FPConfig().critic_form, 'additive')
        fp.FPConfig(model='cara', critic_form='relative', sobolev_beta=.1)
        for bad in (dict(model='linear', critic_form='relative'), dict(model='crra', critic_form='relative'),
                    dict(model='cara', critic_form='other'),
                    dict(model='cara', critic_form='relative', sobolev_beta=.1, sobolev_control_variate=True)):
            with self.assertRaises(ValueError):
                fp.FPConfig(**bad)
        seen = []
        with mock.patch.object(fp, 'run_fictitious_play', lambda config, *a, **k: seen.append(config)):
            fp.main(['--model', 'cara', '--output', '/tmp/unused', '--mode', 'smoke', '--critic-form', 'relative'])
        self.assertEqual(seen[0].critic_form, 'relative')

    def test_smoke_run(self):
        config = replace(fp.FPConfig.smoke('cara', 4, actor_form='exp', actor_init='random', monitor_law='initial',
                                           sobolev_beta=.1, initial_wealth_mean=90., initial_wealth_std=5.,
                                           critic_form='relative'), outer_iterations=2)
        with tempfile.TemporaryDirectory() as folder:
            done = _run(config, folder)
            self.assertEqual(done['status'], 'complete')
            report = json.loads((Path(folder) / 'report.json').read_text())
            self.assertIn('Relative critics', report['critic_loss'])
            self.assertIn('relative critics', (Path(folder) / 'fp_summary.md').read_text().splitlines()[0])
            loaded, game, profiles, completed = fp.load_run_profiles(folder)
            self.assertEqual((loaded.critic_form, completed), ('relative', 2))


class ConfigTests(unittest.TestCase):
    def test_fields_and_records(self):
        config = fp.FPConfig(model='cara', players=10, initial_wealth_mean=90, initial_wealth_std=5)
        self.assertEqual((config.initial_wealth_mean, config.initial_wealth_std), (90., 5.))
        self.assertEqual(fp.config_from_checkpoint(fp._plain(asdict(config))), config)
        old = {k: v for k, v in fp._plain(asdict(fp.FPConfig(model='cara'))).items()
               if k not in ('initial_wealth_mean', 'initial_wealth_std')}          # a config of package 20261204c
        self.assertIsNone(fp.config_from_checkpoint(old).initial_wealth_mean)
        for bad in (dict(initial_wealth_mean=90.), dict(initial_wealth_std=5.), dict(initial_wealth_mean=0.,
                    initial_wealth_std=5.), dict(initial_wealth_mean=90., initial_wealth_std=-1.)):
            with self.assertRaises(ValueError):
                fp.FPConfig(model='cara', **bad)
        game = fp.fp_game_config(config)
        self.assertEqual((game.initial_law, game.reference_wealth), ('gaussian', 90.))
        record = fp.model_record(game)
        self.assertEqual((record['reference_wealth'], record['wealth_spread']), (90., 5.))
        preset = fp.model_record(fp.fp_game_config(fp.FPConfig(model='cara')))
        self.assertNotIn('reference_wealth', preset)
        self.assertEqual(set(preset) | {'reference_wealth', 'wealth_spread'}, set(record))
        self.assertEqual(fp.CHECKPOINT_VERSION, 17)                 # 15 here; 16 from 20261210a, 17 from 20261211a
        self.assertIn(15, fp.READABLE_CHECKPOINTS)

    def test_command_line(self):
        seen = []
        argv = ['--model', 'crra', '--output', '/tmp/unused', '--mode', 'smoke']
        with mock.patch.object(fp, 'run_fictitious_play', lambda config, *a, **k: seen.append(config)):
            fp.main(argv + ['--initial-wealth-mean', '90', '--initial-wealth-std', '5', '--ruin-penalty', '0',
                            '--ruin-threshold', '0'])
            with self.assertRaises(ValueError):
                fp.main(argv + ['--initial-wealth-mean', '90'])
        self.assertEqual((seen[0].initial_wealth_mean, seen[0].initial_wealth_std, seen[0].ruin_penalty),
                         (90., 5., 0.))

    def test_smoke_run_resume_and_records(self):
        for model, players, extra in (('crra', 4, dict(ruin_penalty=0., ruin_threshold=0.)), ('cara', 4, {})):
            config = replace(fp.FPConfig.smoke(model, players, actor_form='exp', actor_init='random',
                                               monitor_law='initial', sobolev_beta=.1, initial_wealth_mean=90.,
                                               initial_wealth_std=5., **extra), outer_iterations=2)
            with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as straight:
                _run(config, folder, stop_after=1)
                with self.assertRaises(ValueError):           # another initial law is another run
                    _run(replace(config, initial_wealth_std=4.), folder, resume=True)
                done = _run(config, folder, resume=True)
                self.assertEqual(done['status'], 'complete')
                _run(config, straight)
                a = torch.load(Path(folder) / 'checkpoint.pt', weights_only=True)
                b = torch.load(Path(straight) / 'checkpoint.pt', weights_only=True)
                for key in ('best_responses', 'working', 'critics', 'scores'):
                    self.assertTrue(_same(a[key], b[key]), key)
                report = json.loads((Path(folder) / 'report.json').read_text())
                self.assertEqual(report['model_config']['reference_wealth'], 90.)
                title = (Path(folder) / 'fp_summary.md').read_text().splitlines()[0]
                self.assertIn('initial wealth N(90, 5^2)', title)
                loaded, game, profiles, completed = fp.load_run_profiles(folder)
                self.assertEqual((loaded, completed), (config, 2))
                x = 90. + 5. * torch.randn(64, players, generator=torch.Generator().manual_seed(19), dtype=DT)
                effort = profiles['simultaneous_final'](torch.full((64, 1), .5, dtype=DT), x)
                self.assertTrue(torch.isfinite(effort).all() and (effort >= 0).all())


class ScriptTests(unittest.TestCase):
    def test_law_records(self):
        args = Namespace(ruin_penalty=0., ruin_threshold=0., costs=None, risk_aversions=None,
                         initial_wealth_mean=90., initial_wealth_std=5.)
        game = general_game(args)
        record = initial_law_record(game)
        self.assertEqual(record, dict(law='gaussian', mean=90., std=5.))
        self.assertTrue(same_initial_law(record, game))
        preset = general_game(Namespace(ruin_penalty=None, ruin_threshold=None))
        old = initial_law_record(preset)
        self.assertEqual(set(old), {'median', 'log_std'})                 # as every earlier query-state file
        self.assertFalse(same_initial_law(old, game))
        self.assertFalse(same_initial_law(record, preset))
        g = torch.Generator().manual_seed(20)
        x = sample_initial_law(record, 5000, 4, g)
        self.assertAlmostEqual(float(x.mean()), 90., delta=.2)
        g1, g2 = torch.Generator().manual_seed(21), torch.Generator().manual_seed(21)
        torch.testing.assert_close(sample_initial_law(old, 7, 4, g1),
                                   torch.exp(math.log(old['median']) + old['log_std']
                                             * torch.randn(7, 4, generator=g2, dtype=DT)), rtol=0, atol=0)

    def test_names(self):
        names = _load('wealth_names')
        n = names.names('/scratch/x', 90., 5.)
        self.assertEqual(n['tag'], 'w90s5')
        self.assertTrue(n['fd'][2].endswith('/fd_general_4p_g0208_pen0_w90s5_p61_m128_v1'))
        self.assertTrue(n['crra'].endswith('/fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1'))
        out = io.StringIO()
        with mock.patch('sys.stdout', out):
            names.main(['/scratch/x', '90', '5', 'names'])
        fields = out.getvalue().split()
        self.assertEqual(fields[:5], ['90.0', '5.0', '60.0', '125.0', 'w90s5'])
        self.assertTrue(fields[11].endswith('/fpp10_cara_w90s5_relcritic_eta05_mixed_seed0_v1'))
        self.assertEqual(len(fields), 15)
        with self.assertRaises(SystemExit):
            names.main(['/scratch/x', '30', '5', 'names'])


if __name__ == '__main__':
    unittest.main()

"""Package 20261209a: the scaled critic V = g + s (T - t) N with s = g'(x) / g'(xbar) (--critic-form scaled), one critic
for every model. Linear: the additive critic bit for bit (forward, regressions, whole runs); CARA: the relative critic
with N scaled by 1 / gamma; CRRA: s = (x / xbar)^(-gamma) plus the slope of the low-wealth penalty.

Run from the CRRA directory:  python -m unittest tests.test_scaled_critic -v
"""
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import (GameConfig, MiningGame, initial_median, with_initial_wealth,
                                        with_ruin_penalty)
from finite_player_mining.networks import RelativeValueCritic, ScaledValueCritic, ValueCritic
from finite_player_mining.sobolev import ScoreNetwork, _with_sobolev, critic_objective, spatial_derivatives
from finite_player_mining.training import fit_critic_batch
from tests.test_initial_wealth import _same
from tests.test_sobolev_fp import _run

DT = torch.float64


def _states(n, mean, sd, seed, size=24):
    g = torch.Generator().manual_seed(seed)
    x = (mean + sd * torch.randn(size, n, generator=g, dtype=DT)).clamp_min(mean / 50)
    return torch.rand(size, 1, generator=g, dtype=DT), x


def _perturb(critic, seed):
    torch.manual_seed(seed)
    torch.nn.init.normal_(critic.correction.linear2.weight, std=.1)
    torch.nn.init.normal_(critic.correction.linear2.bias, std=.1)


class ScaleTests(unittest.TestCase):
    def test_cara_is_the_relative_critic(self):
        game = MiningGame(with_initial_wealth(GameConfig.ten_player_participation(), 90, 5))
        torch.manual_seed(31)
        scaled = fp.make_critic(game, 2, 16, 'scaled').double()
        self.assertIsInstance(scaled, ScaledValueCritic)
        relative = RelativeValueCritic(game, 2, 16).double()
        t, x = _states(10, 90., 5., 32)
        gamma = game.config.risk_aversions[2]
        g = game.terminal_cost(x)[:, 2:3]
        torch.testing.assert_close(scaled.regression_scale(x), gamma * g, rtol=1e-13, atol=0)
        torch.testing.assert_close(scaled.regression_scale(torch.full((1, 10), 90., dtype=DT)),
                                   torch.ones(1, 1, dtype=DT), rtol=0, atol=0)
        torch.testing.assert_close(scaled(t, x), g, rtol=0, atol=0)              # starts at the terminal cost
        _perturb(relative, 33)
        scaled.load_state_dict(relative.state_dict())
        with torch.no_grad():                                                     # N_scaled = N_relative / gamma
            scaled.correction.linear2.weight /= gamma
            scaled.correction.linear2.bias /= gamma
        torch.testing.assert_close(scaled(t, x), relative(t, x), rtol=1e-13, atol=0)
        torch.testing.assert_close(scaled.gradient(t, x), relative.gradient(t, x), rtol=1e-10, atol=1e-14)
        torch.testing.assert_close(scaled.jumps(t, x), relative.jumps(t, x), rtol=1e-9, atol=1e-14)
        y = g * (1. + .1 * torch.randn(24, 1, generator=torch.Generator().manual_seed(34), dtype=DT))
        a = critic_objective(scaled, t, x, y)['mc']
        b = critic_objective(relative, t, x, y)['mc']
        torch.testing.assert_close(a * gamma ** 2, b, rtol=1e-12, atol=0)        # the same loss up to 1 / gamma^2

    def test_linear_is_the_additive_critic_bit_for_bit(self):
        game = MiningGame(with_initial_wealth(GameConfig.ten_player_linear_general(), 90, 5))
        torch.manual_seed(41)
        scaled = fp.make_critic(game, 3, 16, 'scaled').double()
        additive = fp.make_critic(game, 3, 16, 'additive').double()
        self.assertIs(type(additive), ValueCritic)
        _perturb(additive, 42)
        scaled.load_state_dict(additive.state_dict())
        t, x = _states(10, 90., 5., 43)
        self.assertTrue(torch.equal(scaled.regression_scale(x), torch.ones(24, 1, dtype=DT)))
        for method in ('__call__', 'gradient', 'jumps'):
            self.assertTrue(torch.equal(getattr(scaled, method)(t, x), getattr(additive, method)(t, x)), method)
        y = -x[:, 3:4] + torch.randn(24, 1, generator=torch.Generator().manual_seed(44), dtype=DT)
        torch.manual_seed(45)
        score = ScoreNetwork(10, 8, wealth=(90., 5.)).double()
        for weight in (0., .1):
            opt_s = torch.optim.Adam(scaled.parameters(), lr=1e-3)
            opt_a = torch.optim.Adam(additive.parameters(), lr=1e-3)
            for _ in range(3):
                kwargs = dict(sobolev_weight=weight, score=score, sobolev_form='residual') if weight else {}
                ls = fit_critic_batch(scaled, opt_s, t, x, y, **kwargs)
                la = fit_critic_batch(additive, opt_a, t, x, y, **kwargs)
                self.assertEqual(ls, la)
            self.assertTrue(_same(scaled.state_dict(), additive.state_dict()), weight)

    def test_crra_scale(self):
        for config, mean, sd in ((with_initial_wealth(with_ruin_penalty(GameConfig.four_player_crra_general(), 0., 0.),
                                                      90, 5), 90., 5.),
                                 (GameConfig.four_player_crra_general(), 1., .5)):        # preset: M 10, L 0.2
            game = MiningGame(config)
            gammas = torch.tensor(config.risk_aversions, dtype=DT)
            t, x = _states(4, mean, sd, 51)
            if mean == 1.:
                x[:6] = torch.tensor([.05, .1, .15, .19, .21, .3], dtype=DT)[:, None].expand(6, 4)   # around L
            for player in range(4):
                critic = fp.make_critic(game, player, 16, 'scaled').double()
                xbar = critic.scale_wealth
                self.assertEqual(xbar, initial_median(config))
                state = x.clone().requires_grad_(True)
                slope, = torch.autograd.grad(game.terminal_cost(state)[:, player].sum(), state)
                at = torch.full((1, 4), xbar, dtype=DT, requires_grad=True)
                ref, = torch.autograd.grad(game.terminal_cost(at)[:, player].sum(), at)
                expected = slope[:, player:player + 1] / ref[0, player]
                torch.testing.assert_close(critic.regression_scale(x), expected, rtol=1e-12, atol=0)
                if config.ruin_penalty == 0:
                    torch.testing.assert_close(critic.regression_scale(x),
                                               (x[:, player:player + 1] / xbar) ** -gammas[player],
                                               rtol=1e-12, atol=0)
                self.assertTrue((critic.regression_scale(x) > 0).all())

    def test_crra_regressions(self):
        config = with_initial_wealth(with_ruin_penalty(GameConfig.four_player_crra_general(), 0., 0.), 90, 5)
        game = MiningGame(config)
        torch.manual_seed(61)
        critic = fp.make_critic(game, 1, 16, 'scaled').double()
        _perturb(critic, 62)
        t, x = _states(4, 90., 5., 63)
        g = game.terminal_cost(x)[:, 1:2]
        s = critic.regression_scale(x)
        n = critic.correction(t, critic.features(x))
        torch.testing.assert_close(critic(t, x), g + s * (1. - t) * n, rtol=1e-14, atol=0)
        gradient = critic.gradient(t, x)
        h = 1e-5
        for j in range(4):
            e = torch.zeros_like(x)
            e[:, j] = h
            torch.testing.assert_close(gradient[:, j:j + 1], (critic(t, x + e) - critic(t, x - e)) / (2 * h),
                                       rtol=1e-6, atol=1e-9)
        y = g + .5 * torch.randn(24, 1, generator=torch.Generator().manual_seed(64), dtype=DT)
        with torch.no_grad():
            expected = float(((critic(t, x) - y) / s).square().mean())
        self.assertAlmostEqual(fit_critic_batch(critic, torch.optim.Adam(critic.parameters(), lr=0.), t, x, y),
                               expected, places=12)
        torch.manual_seed(65)
        score = ScoreNetwork(4, 8, wealth=(90., 5.)).double()
        out = critic_objective(critic, t, x, y, sobolev_weight=.1, score=score, sobolev_form='residual')
        residual = lambda tt, state: (critic.horizon - tt) * critic.correction(tt, critic.features(state))
        _, grad_r, laplacian = spatial_derivatives(residual, t, x)
        with torch.no_grad():
            coefficient = score(t, x)
        manual = _with_sobolev(((critic(t, x) - y) / s).square().mean(), .1, grad_r, laplacian, coefficient,
                               (y - g) / s)
        for key in ('loss', 'mc', 'sobolev'):
            self.assertAlmostEqual(float(out[key].detach()), float(manual[key].detach()), places=10)
        for form in ('raw', 'residual_log', 'residual+cv'):
            with self.assertRaises((ValueError, TypeError)):
                critic_objective(critic, t, x, y, sobolev_weight=.1, score=score, sobolev_form=form)


class ConfigTests(unittest.TestCase):
    def test_config_and_command_line(self):
        for model in ('cara', 'linear', 'crra'):
            config = fp.FPConfig(model=model, critic_form='scaled', sobolev_beta=.1)
            self.assertEqual(config.critic_form, 'scaled')
            self.assertEqual(fp.config_from_checkpoint(fp._plain(fp.asdict(config))), config)
            self.assertIn('Scaled critics', fp.critic_loss_description(config))
        for bad in (dict(model='crra', critic_form='scaled', sobolev_beta=.1, sobolev_control_variate=True),
                    dict(model='crra', critic_form='scaled', sobolev_beta=.1, sobolev_coordinates='log'),
                    dict(model='linear', critic_form='relative')):
            with self.assertRaises(ValueError):
                fp.FPConfig(**bad)
        fp.FPConfig(model='crra', critic_form='scaled', sobolev_coordinates='log')    # value-only: any coordinates
        seen = []
        with mock.patch.object(fp, 'run_fictitious_play', lambda config, *a, **k: seen.append(config)):
            for model in ('cara', 'linear', 'crra'):
                fp.main(['--model', model, '--output', '/tmp/unused', '--mode', 'smoke', '--critic-form', 'scaled'])
        self.assertEqual([c.critic_form for c in seen], ['scaled'] * 3)


class RunTests(unittest.TestCase):
    def test_linear_run_bit_for_bit(self):
        base = replace(fp.FPConfig.smoke('linear', 4, actor_form='exp', actor_init='random', monitor_law='initial',
                                         sobolev_beta=.1, initial_wealth_mean=90., initial_wealth_std=5.),
                       outer_iterations=2)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            _run(base, a)
            _run(replace(base, critic_form='scaled'), b)
            ca = torch.load(Path(a) / 'checkpoint.pt', weights_only=True)
            cb = torch.load(Path(b) / 'checkpoint.pt', weights_only=True)
            for key in ('best_responses', 'working', 'critics', 'scores'):
                self.assertTrue(_same(ca[key], cb[key]), key)

    def test_crra_run(self):
        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', actor_init='random', monitor_law='initial',
                                           sobolev_beta=.1, initial_wealth_mean=90., initial_wealth_std=5.,
                                           ruin_penalty=0., ruin_threshold=0., critic_form='scaled'),
                         outer_iterations=2)
        with tempfile.TemporaryDirectory() as folder:
            _run(config, folder, stop_after=1)
            with self.assertRaises(ValueError):                  # another critic form is another run
                _run(replace(config, critic_form='additive'), folder, resume=True)
            done = _run(config, folder, resume=True)
            self.assertEqual(done['status'], 'complete')
            report = json.loads((Path(folder) / 'report.json').read_text())
            self.assertIn('Scaled critics', report['critic_loss'])
            self.assertIn('scaled critics', (Path(folder) / 'fp_summary.md').read_text().splitlines()[0])
            loaded, game, profiles, completed = fp.load_run_profiles(folder)
            self.assertEqual((loaded.critic_form, completed), ('scaled', 2))
            # the trajectory figure of a CRRA run without an FD reference (ten players in practice): none, or the
            # risk-neutral Tullock efforts of the same costs as an approximation (--tullock)
            from scripts import plot_actor_trajectories as plot
            for flag, reference in (([], 'none'), (['--tullock'], 'risk-neutral Tullock (approximation)')):
                out = Path(folder) / ('figures' + ''.join(flag))
                plot.main(['--output', str(out), '--runs', folder, '--paths', '20', '--steps', '16'] + flag)
                name = Path(folder).resolve().name
                for suffix in ('_trajectories.png', '_common_state.png', '_trajectories.json'):
                    self.assertTrue((out / (name + suffix)).is_file(), suffix)
                info = json.loads((out / f'{name}_trajectories.json').read_text())
                self.assertEqual(info['reference'], reference)
                if flag:
                    tullock = fp.tullock_actions(game.config).tolist()
                    self.assertEqual([p['reference_value'] for p in info['per_player']], tullock)
                    self.assertIn('an approximation', info['title'])
                else:
                    self.assertTrue(all(p['error'] == {} for p in info['per_player']))
                    self.assertNotIn(' vs ', info['title'])


if __name__ == '__main__':
    unittest.main()

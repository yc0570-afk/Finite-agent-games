"""Package FiniteAgentGames-Clean-DampedFP-Paper-20261202b: weighted residual Sobolev terms in physical coordinates
(CRRA: the smooth cutoff weight 1 / (1 + (C / x)^K) and the utility weight x^(2 gamma)) and the control variate
(the critic's own residual, detached), with the forms of package 20261202a as the defaults."""

from dataclasses import replace
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining import sobolev
from finite_player_mining.model import MiningGame
from finite_player_mining.networks import wealth_features
from finite_player_mining.sobolev import (critic_objective, is_sobolev_form, parse_sobolev_form, sobolev_weights,
                                          spatial_derivatives, weighted_sobolev_integrand)
from tests.test_sobolev_fix import _LognormalScore, _critic_with_correction
from tests.test_sobolev_fp import STATE_KEYS, _equal, _load, _run, _strip


def _f(value):
    return float(value.detach()) if isinstance(value, torch.Tensor) else float(value)


def _residual(critic):
    return lambda tt, s: (critic.horizon - tt) * critic.correction(tt, wealth_features(s, critic.log_features))


def _manual_integrand(critic, score, t, x, y, weight=None, weight_derivative=None, control_variate=False):
    """The weighted Sobolev integrand written out one coordinate at a time, from the residual R = (T - t) N."""
    state = x.detach().clone().requires_grad_(True)
    r = _residual(critic)(t, state)
    gradient, = torch.autograd.grad(r.sum(), state, create_graph=True)
    second = torch.stack([torch.autograd.grad(gradient[:, j].sum(), state, retain_graph=True)[0][:, j]
                          for j in range(x.shape[1])], dim=1)
    gradient = gradient.detach()
    if weight is None:
        weight, weight_derivative = torch.ones_like(x), torch.zeros_like(x)
    target = y - critic.game.terminal_cost(x)[:, critic.player:critic.player + 1]
    s = score(t, x)
    quadratic = sum(weight[:, j] * gradient[:, j] ** 2 for j in range(x.shape[1]))
    linear = sum(weight[:, j] * second[:, j] + weight_derivative[:, j] * gradient[:, j]
                 + weight[:, j] * gradient[:, j] * s[:, j] for j in range(x.shape[1]))
    if not control_variate:
        return quadratic + 2 * target[:, 0] * linear
    residual = r.detach()[:, 0]
    return quadratic + 2 * (target[:, 0] - residual) * linear - 2 * quadratic


class FormTests(unittest.TestCase):
    def test_parsing(self):
        self.assertEqual(parse_sobolev_form('residual'),
                         dict(base='residual', weight=None, cutoff=None, power=None, cv=False))
        self.assertEqual(parse_sobolev_form('residual+cut:0.5:4.0+cv'),
                         dict(base='residual', weight='cutoff', cutoff=.5, power=4., cv=True))
        self.assertEqual(parse_sobolev_form('residual+utility')['weight'], 'utility')
        self.assertTrue(parse_sobolev_form('residual_log+cv')['cv'])
        for form in ('raw', 'residual', 'residual_log', 'residual+cv', 'residual+utility+cv', 'residual+cut:1:2'):
            self.assertTrue(is_sobolev_form(form), form)
        for form in ('log', 'residual+', 'residual+cv+cv', 'residual+cut:0.5', 'residual+cut:0:4', 'residual+cut:a:4',
                     'residual+cut:0.5:-1', 'residual+utility+cut:0.5:4', 'residual_log+utility',
                     'residual_log+cut:0.5:4', 'raw+cv', 'raw+utility', 7):
            self.assertFalse(is_sobolev_form(form), form)

    def test_forms_of_the_configuration(self):
        base = dict(model='crra', players=4, sobolev_beta=.1)
        self.assertEqual(fp._sobolev_form(fp.FPConfig(**base), 0), 'residual')
        self.assertEqual(fp._sobolev_form(fp.FPConfig(**base, sobolev_coordinates='log'), 3), 'residual_log')
        cut = fp.FPConfig(**base, sobolev_weighting='cutoff', sobolev_cutoff=.2, sobolev_control_variate=True)
        self.assertEqual({fp._sobolev_form(cut, i) for i in range(4)}, {'residual+cut:0.2:4.0+cv'})
        self.assertEqual(parse_sobolev_form(fp._sobolev_form(cut, 0))['cutoff'], .2)
        self.assertEqual(fp._sobolev_form(fp.FPConfig(**base, sobolev_weighting='utility'), 1), 'residual+utility')
        self.assertEqual(fp._sobolev_form(fp.FPConfig(**base, sobolev_coordinates='log',
                                                      sobolev_control_variate=True), 2), 'residual_log+cv')


class WeightTests(unittest.TestCase):
    def test_weights_and_derivatives(self):
        game = MiningGame(fp.game_config('crra', 4))
        x = torch.tensor([[1e-12, .05, .5, 3.], [.2, 1., 1e-3, 40.], [1e6, .3, .7, .01]], dtype=torch.float64)
        for form, formula in (('residual+cut:0.5:4', lambda v: 1 / (1 + (.5 / v) ** 4)),
                              ('residual+cut:0.2:2', lambda v: 1 / (1 + (.2 / v) ** 2)),
                              ('residual+utility', lambda v: v ** (2 * torch.tensor(game.config.risk_aversions,
                                                                                   dtype=torch.float64)))):
            spec = parse_sobolev_form(form)
            weight, derivative = sobolev_weights(spec, game, x)
            self.assertTrue(torch.allclose(weight, formula(x), rtol=1e-12, atol=0), form)
            state = x.clone().requires_grad_(True)
            expected, = torch.autograd.grad(formula(state).sum(), state)
            self.assertTrue(torch.allclose(derivative, expected, rtol=1e-10, atol=1e-300), form)
            self.assertTrue(bool(torch.isfinite(weight).all() and torch.isfinite(derivative).all()), form)
        with self.assertRaises(ValueError):
            sobolev_weights(parse_sobolev_form('residual+cut:0.5:4'), game, -x)

    def test_unweighted_integrand_is_the_old_one(self):
        generator = torch.Generator().manual_seed(2)
        gradient, diagonal, score = (torch.randn(7, 4, generator=generator, dtype=torch.float64) for _ in range(3))
        target = torch.randn(7, 1, generator=generator, dtype=torch.float64)
        old = gradient.square().sum(1, keepdim=True) + 2 * target * (
            diagonal.sum(1, keepdim=True) + (gradient * score).sum(1, keepdim=True))
        self.assertTrue(torch.allclose(weighted_sobolev_integrand(gradient, diagonal, score, target), old,
                                       rtol=1e-13, atol=1e-13))


class ObjectiveTests(unittest.TestCase):
    def setUp(self):
        self.game = MiningGame(fp.game_config('crra', 4))
        generator = torch.Generator().manual_seed(4)
        self.x = torch.exp(math.log(.5) + .6 * torch.randn(9, 4, generator=generator, dtype=torch.float64))
        self.t = torch.rand(9, 1, generator=generator, dtype=torch.float64)
        self.y = torch.randn(9, 1, generator=generator, dtype=torch.float64)
        self.score = _LognormalScore(math.log(.5), .6)

    def test_matches_the_written_out_integrand(self):
        critic = _critic_with_correction(self.game, 2, 3)
        for form in ('residual+cut:0.5:4', 'residual+cut:0.2:2+cv', 'residual+utility', 'residual+cv',
                     'residual+utility+cv'):
            spec = parse_sobolev_form(form)
            weights = sobolev_weights(spec, self.game, self.x) if spec['weight'] else (None, None)
            expected = _manual_integrand(critic, self.score, self.t, self.x, self.y, *weights,
                                         control_variate=spec['cv']).mean()
            result = critic_objective(critic, self.t, self.x, self.y, sobolev_weight=.1, score=self.score,
                                      sobolev_form=form)
            self.assertAlmostEqual(_f(result['sobolev']), _f(expected), delta=1e-10 * (1 + abs(_f(expected))),
                                   msg=form)
            mc = (critic(self.t, self.x) - self.y).square().mean()
            self.assertAlmostEqual(_f(result['mc']), _f(mc), delta=1e-12)
            self.assertAlmostEqual(_f(result['loss']), _f(mc + .1 * result['sobolev']), delta=1e-12)

    def test_the_new_code_reproduces_the_old_forms(self):
        """Without modifiers critic_objective keeps the code of package 20261202a; the new code with W = I and no
        control variate gives the same values and parameter gradients."""
        critic = _critic_with_correction(self.game, 1, 6)
        for form in ('residual', 'residual_log'):
            old = critic_objective(critic, self.t, self.x, self.y, sobolev_weight=.1, score=self.score,
                                   sobolev_form=form)
            new = sobolev._modified_objective(critic, self.t, self.x, self.y, .1, self.score,
                                              parse_sobolev_form(form))
            for key in ('loss', 'mc', 'sobolev'):
                self.assertAlmostEqual(_f(old[key]), _f(new[key]), delta=1e-12 * (1 + abs(_f(old[key]))),
                                       msg=f'{form} {key}')
            parameters = [p for p in critic.parameters() if p.requires_grad]
            for a, b in zip(torch.autograd.grad(old['loss'], parameters, allow_unused=True),
                            torch.autograd.grad(new['loss'], parameters, allow_unused=True)):
                if a is not None or b is not None:
                    self.assertTrue(torch.allclose(a, b, rtol=1e-10, atol=1e-12), form)

    def test_control_variate_is_the_plain_term_with_shifted_labels(self):
        """On a batch, the control-variate term is the plain term with labels Y - R_bar (R_bar the critic's residual,
        detached) plus -2 mean(grad R_bar^T W grad R): values and parameter gradients. Its expectation equals that of
        the plain term (IdentityTests)."""
        critic = _critic_with_correction(self.game, 0, 8)
        parameters = [p for p in critic.parameters() if p.requires_grad]
        plain = critic_objective(critic, self.t, self.x, self.y, sobolev_weight=1., score=self.score,
                                 sobolev_form='residual+cut:0.5:4')['sobolev']
        cv = critic_objective(critic, self.t, self.x, self.y, sobolev_weight=1., score=self.score,
                              sobolev_form='residual+cut:0.5:4+cv')['sobolev']
        residual = _residual(critic)(self.t, self.x).detach()
        shifted = critic_objective(critic, self.t, self.x, self.y - residual, sobolev_weight=1., score=self.score,
                                   sobolev_form='residual+cut:0.5:4')['sobolev']
        spec = parse_sobolev_form('residual+cut:0.5:4')
        w, _ = sobolev_weights(spec, self.game, self.x)
        _, grad, _ = spatial_derivatives(_residual(critic), self.t, self.x, create_graph=True)
        correction = -2 * (w * grad.detach() * grad).sum(1).mean()
        self.assertAlmostEqual(_f(cv), _f(shifted + correction),
                               delta=1e-10 * (1 + abs(_f(cv))))
        self.assertNotAlmostEqual(_f(cv), _f(plain), delta=1e-6)
        for a, b in zip(torch.autograd.grad(cv, parameters, retain_graph=True, allow_unused=True),
                        torch.autograd.grad(shifted + correction, parameters, allow_unused=True)):
            if a is not None or b is not None:
                self.assertTrue(torch.allclose(a, b, rtol=1e-9, atol=1e-12))

    def test_refusals(self):
        critic = _critic_with_correction(self.game, 0, 1)
        with self.assertRaises(ValueError):
            critic_objective(critic, self.t, -self.x, self.y, sobolev_weight=1., score=self.score,
                             sobolev_form='residual+cut:0.5:4')
        with self.assertRaises(ValueError):
            critic_objective(critic, self.t, self.x, self.y, sobolev_weight=1., score=self.score,
                             sobolev_form='residual_log+utility')
        with self.assertRaises(TypeError):
            critic_objective(critic, self.t, self.x, self.y, sobolev_weight=1., score=lambda tt, xx: xx,
                             sobolev_form='residual_log+cv')


class IdentityTests(unittest.TestCase):
    def test_every_new_form_estimates_its_weighted_gradient_distance(self):
        """With the exact score and labels Y - g = h(x) (no noise), S_W + E|grad h|_W^2 = E|grad R - grad h|_W^2 for
        the cutoff and utility weights, and the control variate leaves this expectation unchanged (also in log
        coordinates, where W = diag(x^2) in physical terms)."""
        game = MiningGame(fp.game_config('crra', 4))
        mu, sigma = math.log(.5), .3
        generator = torch.Generator().manual_seed(5)
        x = torch.exp(mu + sigma * torch.randn(200_000, 4, generator=generator, dtype=torch.float64))
        t = torch.full((len(x), 1), .4, dtype=torch.float64)
        critic, truth = _critic_with_correction(game, 3, 11), _critic_with_correction(game, 3, 12)
        with torch.no_grad():
            y = _residual(truth)(t, x) + game.terminal_cost(x)[:, 3:4]
        _, grad_r, _ = spatial_derivatives(_residual(critic), t, x, create_graph=False)
        _, grad_h, _ = spatial_derivatives(_residual(truth), t, x, create_graph=False)
        score = _LognormalScore(mu, sigma)
        for form in ('residual+cut:0.5:4', 'residual+cut:0.2:2', 'residual+utility', 'residual+cut:0.5:4+cv',
                     'residual+cv', 'residual_log+cv'):
            spec = parse_sobolev_form(form)
            if spec['base'] == 'residual_log':
                weight = x.square()
            elif spec['weight'] is not None:
                weight = sobolev_weights(spec, game, x)[0]
            else:
                weight = torch.ones_like(x)
            with torch.no_grad():
                distance = (weight * (grad_r - grad_h).square()).sum(1).mean()
                norm = (weight * grad_h.square()).sum(1).mean()
            s = sum(float(critic_objective(critic, t[a:a + 50_000], x[a:a + 50_000], y[a:a + 50_000],
                                           sobolev_weight=1., score=score, sobolev_form=form)['sobolev'].detach())
                    for a in range(0, len(x), 50_000)) / 4
            self.assertAlmostEqual((s + float(norm)) / float(distance), 1., delta=.05, msg=form)


class SettingsTests(unittest.TestCase):
    def test_defaults_and_validation(self):
        default = fp.FPConfig()
        self.assertEqual((default.sobolev_weighting, default.sobolev_cutoff, default.sobolev_cutoff_power,
                          default.sobolev_control_variate), ('none', .5, 4., False))
        crra = dict(model='crra', sobolev_beta=.1)
        config = fp.FPConfig(**crra, sobolev_weighting='cutoff', sobolev_cutoff=.2, sobolev_cutoff_power=2)
        self.assertEqual((config.sobolev_cutoff, config.sobolev_cutoff_power), (.2, 2.))
        self.assertIsInstance(config.sobolev_cutoff_power, float)
        self.assertIn('1 / (1 + (0.2 / x_j)^2)', fp.critic_loss_description(config))
        self.assertIn('control variate', fp.critic_loss_description(
            fp.FPConfig(**crra, sobolev_coordinates='log', sobolev_control_variate=True)))
        for bad in (dict(sobolev_weighting='cutoff'), dict(model='cara', sobolev_beta=.1, sobolev_weighting='cutoff'),
                    dict(**crra, sobolev_weighting='cutoff', sobolev_coordinates='log'),
                    dict(**crra, sobolev_weighting='utility', sobolev_coordinates='physical,physical,physical,log'),
                    dict(**crra, sobolev_weighting='square'), dict(**crra, sobolev_cutoff=.2),
                    dict(**crra, sobolev_weighting='utility', sobolev_cutoff_power=2.),
                    dict(**crra, sobolev_weighting='cutoff', sobolev_cutoff=0.),
                    dict(**crra, sobolev_weighting='cutoff', sobolev_cutoff=float('inf')),
                    dict(**crra, sobolev_weighting='cutoff', sobolev_cutoff_power=True),
                    dict(sobolev_control_variate=True), dict(**crra, sobolev_control_variate=1)):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(**bad)
        self.assertTrue(fp.FPConfig(model='cara', sobolev_beta=.1, sobolev_control_variate=True)
                        .sobolev_control_variate)

    def test_command_line(self):
        argv = ['--model', 'crra', '--players', '4', '--output', '/tmp/x', '--sobolev-beta', '0.1',
                '--sobolev-weighting', 'cutoff', '--sobolev-cutoff', '0.2', '--sobolev-cutoff-power', '2',
                '--sobolev-control-variate']
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv)
        config = run.call_args.args[0]
        self.assertEqual((config.sobolev_weighting, config.sobolev_cutoff, config.sobolev_cutoff_power,
                          config.sobolev_control_variate), ('cutoff', .2, 2., True))
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv[:8] + ['--sobolev-weighting', 'utility'])
        config = run.call_args.args[0]
        self.assertEqual((config.sobolev_weighting, config.sobolev_cutoff, config.sobolev_control_variate),
                         ('utility', .5, False))
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv[:8])
        config = run.call_args.args[0]
        self.assertEqual((config.sobolev_weighting, config.sobolev_control_variate), ('none', False))

    def test_older_checkpoint_configs_take_the_old_forms(self):
        fields = fp._plain(fp.asdict(fp.FPConfig(model='crra', sobolev_beta=.1, sobolev_coordinates='log')))
        for name in ('sobolev_weighting', 'sobolev_cutoff', 'sobolev_cutoff_power', 'sobolev_control_variate'):
            del fields[name]
        config = fp.config_from_checkpoint(fields)
        self.assertEqual((config.sobolev_weighting, config.sobolev_control_variate), ('none', False))
        self.assertEqual(fp._sobolev_form(config, 0), 'residual_log')
        # Package 20261204b moved the version to 13 (ruin_penalty, ruin_threshold), 20261204c to 14 (crra_costs,
        # crra_risk_aversions); 13, 12 and 11 stay readable.
        self.assertEqual(fp.CHECKPOINT_VERSION, 17)                 # package 20261211a
        self.assertIn(15, fp.READABLE_CHECKPOINTS)
        self.assertIn(14, fp.READABLE_CHECKPOINTS)
        self.assertIn(13, fp.READABLE_CHECKPOINTS)
        self.assertIn(12, fp.READABLE_CHECKPOINTS)
        self.assertIn(11, fp.READABLE_CHECKPOINTS)


class RunTests(unittest.TestCase):
    def test_weighted_control_variate_run_with_workers_and_resume(self):
        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', exp_loss='poisson', monitor_law='initial',
                                           actor_init='random', sobolev_beta=.1, score_validation_games=16,
                                           sobolev_weighting='cutoff', sobolev_control_variate=True),
                         outer_iterations=3)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            whole = _run(config, a)
            _run(config, b, workers=2, stop_after=1)
            resumed = _run(config, b, resume=True, workers=3)
            for key in STATE_KEYS:
                self.assertTrue(_equal(_load(a)[key], _load(b)[key]), key)
            self.assertEqual(_strip(whole['history']), _strip(resumed['history']))
            self.assertEqual(_strip(whole['final_probes']), _strip(resumed['final_probes']))
            self.assertEqual((whole['config']['sobolev_weighting'], whole['config']['sobolev_control_variate']),
                             ('cutoff', True))
            self.assertEqual(_load(a)['version'], fp.CHECKPOINT_VERSION)
            title = (Path(a) / 'fp_summary.md').read_text().splitlines()[0]
            self.assertIn('cutoff weight c = 0.5, k = 4', title)
            self.assertIn('control variate', title)
            with self.assertRaises(ValueError):
                _run(replace(config, sobolev_weighting='utility', sobolev_cutoff=.5), b, resume=True)

    def test_the_form_reaches_every_critic_fit(self):
        calls = []
        real = fp.fit_critics

        def spy(*args, **kwargs):
            calls.append(kwargs.get('sobolev_form'))
            return real(*args, **kwargs)

        for weighting, expected in (('utility', 'residual+utility+cv'), ('cutoff', 'residual+cut:0.5:4.0+cv')):
            calls.clear()
            config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', exp_loss='poisson', actor_init='random',
                                               sobolev_beta=.1, sobolev_weighting=weighting,
                                               sobolev_control_variate=True), outer_iterations=1)
            with tempfile.TemporaryDirectory() as folder, mock.patch.object(fp, 'fit_critics', side_effect=spy):
                _run(config, folder)
            sobolev_calls = [c for c in calls if c is not None]
            self.assertTrue(sobolev_calls and all(c == expected for c in sobolev_calls), (weighting, set(calls)))


if __name__ == '__main__':
    unittest.main()

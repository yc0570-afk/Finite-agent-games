"""Package FiniteAgentGames-Clean-DampedFP-SobolevFix-20261128a: the residual Sobolev term in log-wealth
coordinates (CRRA) and score fits validated on independent games (keep the best network)."""

from dataclasses import replace
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import MiningGame
from finite_player_mining.networks import wealth_features
from finite_player_mining.sobolev import critic_objective, spatial_derivatives
from finite_player_mining.crra_experiment import make_critic
from tests.test_sobolev_fp import STATE_KEYS, _equal, _load, _run, _strip


class _LognormalScore:
    """Exact score of independent lognormal wealth, log x_j ~ N(mu, sigma^2): s_z = -(z - mu) / sigma^2 in log
    coordinates, (s_z - 1) / x in physical coordinates."""

    def __init__(self, mu, sigma):
        self.mu, self.sigma = mu, sigma

    def log_score(self, t, z):
        return -(z - self.mu) / self.sigma ** 2

    def __call__(self, t, x):
        return (self.log_score(t, x.log()) - 1.) / x


def _critic_with_correction(game, player, seed):
    critic = make_critic(game, player, 16).double()
    with torch.no_grad():
        generator = torch.Generator().manual_seed(seed)
        for parameter in critic.correction.parameters():
            parameter.copy_(.3 * torch.randn(parameter.shape, generator=generator, dtype=parameter.dtype))
    return critic.eval()


class IdentityTests(unittest.TestCase):
    def test_both_forms_estimate_the_weighted_gradient_distance(self):
        """With the exact score and labels Y - g = h(x) (no noise), S + E|grad h|^2 = E|grad R - grad h|^2: in
        physical coordinates for 'residual', in log coordinates (gradients times x) for 'residual_log'."""
        game = MiningGame(fp.game_config('crra', 4))
        mu, sigma = math.log(.5), .3
        generator = torch.Generator().manual_seed(5)
        x = torch.exp(mu + sigma * torch.randn(400_000, 4, generator=generator, dtype=torch.float64))
        t = torch.full((len(x), 1), .4, dtype=torch.float64)
        critic, truth = _critic_with_correction(game, 3, 11), _critic_with_correction(game, 3, 12)

        def residual(c):
            return lambda tt, s: (c.horizon - tt) * c.correction(tt, wealth_features(s, c.log_features))

        with torch.no_grad():
            h = residual(truth)(t, x)
            y = h + game.terminal_cost(x)[:, 3:4]
        _, grad_r, _ = spatial_derivatives(residual(critic), t, x, create_graph=False)
        _, grad_h, _ = spatial_derivatives(residual(truth), t, x, create_graph=False)
        score = _LognormalScore(mu, sigma)
        for form, weight in (('residual', torch.ones_like(x)), ('residual_log', x)):
            with torch.no_grad():
                distance = ((grad_r - grad_h) * weight).square().sum(1).mean()
                norm = (grad_h * weight).square().sum(1).mean()
            s = sum(float(critic_objective(critic, t[a:a + 50_000], x[a:a + 50_000], y[a:a + 50_000],
                                           sobolev_weight=1., score=score, sobolev_form=form)['sobolev'].detach())
                    for a in range(0, len(x), 50_000)) / 8
            self.assertAlmostEqual((s + float(norm)) / float(distance), 1., delta=.05, msg=form)

    def test_log_form_needs_a_log_score_and_positive_wealth(self):
        game = MiningGame(fp.game_config('crra', 4))
        critic = _critic_with_correction(game, 0, 1)
        t, x, y = torch.zeros(3, 1, dtype=torch.float64), torch.full((3, 4), .5, dtype=torch.float64), \
            torch.zeros(3, 1, dtype=torch.float64)
        with self.assertRaises(TypeError):
            critic_objective(critic, t, x, y, sobolev_weight=1., score=lambda tt, xx: xx, sobolev_form='residual_log')
        score = _LognormalScore(0., 1.)
        bad = x.clone()
        bad[0, 0] = -.1
        with self.assertRaises(ValueError):
            critic_objective(critic, t, bad, y, sobolev_weight=1., score=score, sobolev_form='residual_log')
        with self.assertRaises(ValueError):
            critic_objective(critic, t, x, y, sobolev_weight=1., score=score, sobolev_form='log')
        result = critic_objective(critic, t, x, y, sobolev_weight=1., score=score, sobolev_form='residual_log')
        self.assertTrue(torch.isfinite(result['loss']))


class SettingsTests(unittest.TestCase):
    def test_configuration(self):
        default = fp.FPConfig()
        self.assertEqual((default.sobolev_coordinates, default.score_validation_games), ('physical', 0))
        self.assertEqual(fp.FPConfig(model='crra', sobolev_coordinates='log').sobolev_coordinates, 'log')
        for bad in (dict(model='cara', sobolev_coordinates='log'), dict(model='linear', sobolev_coordinates='log'),
                    dict(sobolev_coordinates='z'), dict(score_validation_games=-1),
                    dict(score_validation_games=True), dict(score_validation_every=0),
                    dict(score_validation_pairs=0)):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(**bad)

    def test_command_line(self):
        argv = ['--model', 'crra', '--output', '/tmp/x', '--sobolev-beta', '0.025', '--sobolev-coordinates', 'log',
                '--score-validation-games', '2048', '--score-refresh-games', '8192']
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv)
        config = run.call_args.args[0]
        self.assertEqual((config.sobolev_coordinates, config.score_validation_games, config.score_refresh_games),
                         ('log', 2048, 8192))
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv[:6])
        config = run.call_args.args[0]
        self.assertEqual((config.sobolev_coordinates, config.score_validation_games, config.score_refresh_games),
                         ('physical', 0, 2048))

    def test_older_checkpoint_configs_take_the_old_behaviour(self):
        fields = fp._plain(fp.asdict(fp.FPConfig(model='crra', sobolev_beta=.025)))
        for name in ('sobolev_coordinates', 'score_validation_games', 'score_validation_every',
                     'score_validation_pairs'):
            del fields[name]
        config = fp.config_from_checkpoint(fields)
        self.assertEqual((config.sobolev_coordinates, config.score_validation_games), ('physical', 0))


class ValidationTests(unittest.TestCase):
    def _setup(self, **extra):
        game = MiningGame(fp.game_config('crra', 4))
        config = fp.FPConfig.smoke('crra', 4, sobolev_beta=.025, **extra)
        state = fp._State(game, config)
        return game, config, fp._profile(fp._frozen(state.working))

    def test_without_validation_the_fit_is_unchanged(self):
        game, config, profile = self._setup()
        plain, explicit = fp.PlayerScore(game, config), fp.PlayerScore(game, config)
        first = plain.fit(game, profile, 16, 5, 32, config.steps, 77)
        second = explicit.fit(game, profile, 16, 5, 32, config.steps, 77, validation_games=0)
        self.assertTrue(_equal(plain.state_dict(), explicit.state_dict()))
        self.assertEqual(_strip(first), _strip(second))
        self.assertNotIn('validation_best', first)

    def test_the_kept_network_is_the_best_checked_one(self):
        game, config, profile = self._setup()
        score = fp.PlayerScore(game, config)
        record = score.fit(game, profile, 16, 40, 32, config.steps, 77, validation_games=8, validation_every=5,
                           validation_pairs=24)
        self.assertEqual((record['validation_games'], record['validation_pairs']), (8, 24))
        self.assertLessEqual(record['validation_best'], record['validation_first'])
        self.assertLessEqual(record['validation_best'], record['validation_last'])
        self.assertIn(record['kept_update'], range(0, 41, 5))
        # The kept network's validation loss is the recorded best (recomputed on the same pairs).
        with torch.no_grad():
            held = fp.simulate(game, profile, 8, config.steps, fp.rng(77 + 2))
        vt, vx, _ = fp.regression_data(held)
        keep = torch.randperm(len(vx), generator=fp.rng(77 + 3))[:24]
        network = score.network.train().requires_grad_(True)
        again = fp._score_validation_loss(network.matching_loss, vt[keep], vx[keep])
        score.network.eval().requires_grad_(False)
        self.assertAlmostEqual(again, record['validation_best'], places=12)
        # The same training steps as without validation up to the kept step.
        plain = fp.PlayerScore(game, config)
        plain.fit(game, profile, 16, record['kept_update'], 32, config.steps, 77)
        if record['kept_update']:
            self.assertTrue(_equal(plain.state_dict()['network'], score.state_dict()['network']))

    def test_a_worse_fit_is_undone(self):
        game, config, profile = self._setup()
        score = fp.PlayerScore(game, config)
        before = score.state_dict()
        # A huge learning rate makes every step worse on the held-out games: the start is kept.
        score.optimizer = torch.optim.Adam(score.network.parameters(), lr=50.)
        record = score.fit(game, profile, 16, 6, 32, config.steps, 77, validation_games=8, validation_every=1)
        if record['kept_update'] == 0:
            self.assertTrue(_equal(before['network'], score.state_dict()['network']))
        self.assertLessEqual(record['validation_best'], record['validation_first'])


class RunTests(unittest.TestCase):
    def test_log_validated_runs_with_workers_and_resume(self):
        config = replace(fp.FPConfig.smoke('crra', 4, sobolev_beta=.025, sobolev_coordinates='log',
                                           score_validation_games=8, score_validation_every=1),
                         outer_iterations=3)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            whole = _run(config, a)
            _run(config, b, workers=2, stop_after=1)
            resumed = _run(config, b, resume=True, workers=3)
            for key in STATE_KEYS:
                self.assertTrue(_equal(_load(a)[key], _load(b)[key]), key)
            self.assertEqual(_strip(whole['history']), _strip(resumed['history']))
            self.assertEqual(_strip(whole['final_probes']), _strip(resumed['final_probes']))
            self.assertIn('validation_best', whole['history'][0]['shared_critic_pretrain']['score_pretrain'])
            self.assertTrue(all('validation_best' in t['score_refresh']
                                for row in whole['history'][1:] for t in row['turns']))
            self.assertIn('log-wealth coordinates', whole['critic_loss'])
            summary = (Path(a) / 'fp_summary.md').read_text()
            self.assertIn('log coordinates, validated score', summary.splitlines()[0])
            self.assertIn('Validation loss, start -> kept', summary)
            # Training critic fits use the log form; a resumed run with other settings is refused.
            with self.assertRaises(ValueError):
                _run(replace(config, sobolev_coordinates='physical'), b, resume=True)

    def test_the_log_form_reaches_the_critic_fits(self):
        forms = []
        original = fp.fit_critics

        def spy(*args, **kwargs):
            forms.append(kwargs.get('sobolev_form'))
            return original(*args, **kwargs)

        config = replace(fp.FPConfig.smoke('crra', 4, sobolev_beta=.025, sobolev_coordinates='log'),
                         outer_iterations=1)
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(fp, 'fit_critics', side_effect=spy):
            _run(config, folder)
        training = [f for f in forms if f is not None]
        self.assertTrue(training and all(f == 'residual_log' for f in training))


if __name__ == '__main__':
    unittest.main()

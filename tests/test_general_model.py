"""Tests for the general CRRA model: no cap, unshifted wealth, spending-rate actors,
exponential drift, epsilon-entry rule and the log-coordinate score.

Run from the CRRA directory:  python -m unittest discover -s tests -v
"""
from dataclasses import replace
import json
import math
from pathlib import Path
import tempfile
import unittest

import torch

from finite_player_mining.crra_experiment import mode_configs, run_comparison
from finite_player_mining.model import GameConfig, MiningGame
from finite_player_mining.networks import SpendingRateActor
from finite_player_mining.simulator import simulate
from finite_player_mining.sobolev import LogScoreNetwork
from finite_player_mining.sobolev_nash import _same_game_config
from finite_player_mining.training import _unilateral_hamiltonian, damped_best_response_targets

K = 2.


def col(values):
    return torch.as_tensor(values, dtype=torch.float64).reshape(-1, 1)


def eps_rows(p, d, E, B, old, old_latent, *, epsilon=1e-4, damping=1., upper=None):
    p, d, E, B, old, latent = map(col, (p, d, E, B, old, old_latent))
    positive = (old + B) > 0
    to_latent = lambda q: q.sign() * q.abs().pow(1. / 3.)
    out = damped_best_response_targets(
        old, latent, -p, d, B, E, positive, p * .01 + K * d, cost=1., block_rate=K, cap=None,
        damping=damping, exit_latent_margin=.125, entry_action=.01, to_latent=to_latent,
        upper=upper, entry_epsilon=epsilon, upper_key='br_rate_bound_region_mask')
    return (p, d, E, B, old, latent), out


class GeneralModelTest(unittest.TestCase):
    def test_config_and_unshifted_lognormal_initial_wealth(self):
        config = GameConfig.four_player_crra_general(.5, .75)
        game = MiningGame(config)
        self.assertIsNone(config.action_caps)
        x = game.sample_initial(200000, torch.Generator().manual_seed(0))
        self.assertTrue(bool((x > 0).all()))
        self.assertAlmostEqual(float(x.median()), .5, delta=.01)
        self.assertAlmostEqual(float(x.log().std()), .75, delta=.01)
        self.assertLess(float(x.min()), .05)        # low wealth is actually visited
        with self.assertRaises(ValueError):     # caps and lognormal cannot be mixed
            MiningGame(replace(config, action_caps=(2.,) * 4))
        self.assertEqual(GameConfig.four_player_crra().drift_scheme, 'euler')

    def test_exponential_drift_never_crosses_zero(self):
        game = MiningGame(GameConfig.four_player_crra_general())
        initial = torch.full((64, 4), .05, dtype=torch.float64)
        costs = torch.tensor(game.config.costs, dtype=torch.float64)
        # Spending rate u = 50 (effort a = 50 x / c, far above any equilibrium level):
        # under Euler drift this would bankrupt the miner within one interval.
        rollout = simulate(game, lambda t, x: 50. * x / costs, 64, 32,
                           torch.Generator().manual_seed(1), initial=initial)
        self.assertTrue(bool((rollout.states > 0).all()))
        # A constant effort that does not shrink with wealth is not a spending-rate
        # policy (u = c a / x explodes); the simulator stops instead of going negative.
        with self.assertRaises(FloatingPointError):
            simulate(game, lambda t, x: torch.full_like(x, 1000.), 64, 32,
                     torch.Generator().manual_seed(1), initial=initial)
        # One segment with frozen u = c a / x is exactly x exp(-u dt) (no events: K is large
        # but use a single path and compare between events through the recorded first step).
        no_jump = MiningGame(replace(GameConfig.four_player_crra_general(), block_rate=1e-12))
        x0 = torch.tensor([[.3, .4, .5, .6]], dtype=torch.float64)
        u = torch.tensor([.7, .1, 2., 0.], dtype=torch.float64)
        costs = torch.tensor(no_jump.config.costs, dtype=torch.float64)
        policy = lambda t, x: u * x / costs
        rollout = simulate(no_jump, policy, 1, 4, torch.Generator().manual_seed(2), initial=x0)
        expected = x0 * torch.exp(-u * 1.)
        self.assertTrue(torch.allclose(rollout.states[-1], expected, rtol=1e-12, atol=0))

    def test_spending_rate_actor(self):
        actor = SpendingRateActor(4, 1, .3, 8, initial_rate=.3 * .8 / .5)
        x = torch.tensor([[1., .5, 2., 3.], [1., 1., 2., 3.]], dtype=torch.float64)
        a = actor(torch.zeros(2, 1, dtype=torch.float64), x)
        self.assertAlmostEqual(float(a[0]), .8, places=12)       # 0.8 at the median wealth
        self.assertAlmostEqual(float(a[1]), 1.6, places=12)      # proportional to own wealth
        target = col([.4, 0., -.2])
        xx = torch.tensor([[1., .5, 1., 1.]] * 3, dtype=torch.float64)
        latent = actor.action_to_latent(target, xx, exit_margin=.125)
        self.assertAlmostEqual(float(latent[0].clamp_min(0) ** 3 * .5 / .3), .4, places=12)
        self.assertEqual(float(latent[1]), 0.)
        self.assertEqual(float(latent[2]), -.125)                 # exit label bounded below
        with torch.no_grad():
            actor.initial_latent.fill_(-.1)
        self.assertTrue(bool((actor(torch.zeros(2, 1, dtype=torch.float64), x) == 0).all()))

    def test_epsilon_entry_is_epsilon_optimal(self):
        eps = 1e-4
        # Rows: all-zero worth entering; all-zero not worth; sole active worth; sole active not worth;
        # all-zero with p <= 0 (protected).
        (p, d, E, B, old, latent), (_, target, lat, masks) = eps_rows(
            p=[.3, .3, .5, .5, -.1], d=[-.4, -1e-6, -.4, -1e-6, -.4], E=[0.] * 5, B=[0.] * 5,
            old=[0., 0., .7, .7, 0.], old_latent=[-.05, -.06, .9, .9, -.07], epsilon=eps)
        self.assertAlmostEqual(float(target[0]), eps / .3, places=15)
        self.assertEqual(float(target[1]), 0.)
        self.assertEqual(float(lat[1]), -.06)                      # declined entry keeps its latent
        self.assertAlmostEqual(float(target[2]), eps / .5, places=15)  # alpha = 1
        self.assertEqual(float(target[3]), 0.)
        self.assertEqual(float(lat[3]), -.125)
        self.assertEqual(float(target[4]), 0.)
        self.assertEqual(float(lat[4]), -.07)
        self.assertTrue(bool(masks['br_nonpositive_gradient_mask'][4]))
        # Epsilon-optimality against the unattained infimum min(0, K d) for every unprotected row.
        alone_cost = torch.where(target > 0, p * target + K * d, torch.zeros_like(target))
        infimum = torch.minimum(torch.zeros_like(d), K * d)
        self.assertTrue(bool((alone_cost[:4] - infimum[:4] <= eps * (1 + 1e-12)).all()))

    def test_epsilon_rule_damps_a_lone_miner_and_rivals_unaffected(self):
        (_, _, _, _, _, _), (_, target, _, masks) = eps_rows(
            p=[.5, .5], d=[-.4, -.4], E=[0., -.1], B=[0., 1.], old=[.7, .5],
            old_latent=[.9, .8], damping=.5)
        self.assertAlmostEqual(float(target[0]), .5 * .7 + .5 * 2e-4, places=15)
        self.assertTrue(bool(masks['br_lone_moving_to_epsilon_mask'][0]))
        self.assertTrue(bool(masks['br_normal_mask'][1]))          # rows with rivals use the usual rule

    def test_rate_bound_is_logged_not_imposed_on_the_game(self):
        upper = col([.9])
        (_, _, _, _, old, _), (_, target, _, masks) = eps_rows(
            p=[1e-9], d=[-1.], E=[0.], B=[1.], old=[.5], old_latent=[.7], damping=.5, upper=upper)
        self.assertAlmostEqual(float(target), .5 * .5 + .5 * .9, places=12)
        self.assertTrue(bool(masks['br_rate_bound_region_mask'].all()))

    def test_bound_applied_before_latent_label(self):
        # Reviewer's example: bound U = 50, current action 100, BR in the bound region,
        # alpha = 0.5 gives q = 75; the physical target AND the latent label must be 50.
        cube = lambda q: q.sign() * q.abs().pow(1. / 3.)
        (_, _, _, _, old, _), (_, target, latent, masks) = eps_rows(
            p=[1e-9], d=[-1.], E=[0.], B=[1.], old=[100.], old_latent=[float(cube(torch.tensor(100.)))],
            damping=.5, upper=col([50.]))
        self.assertEqual(float(target), 50.)
        self.assertEqual(float(latent), float(cube(torch.tensor(50., dtype=torch.float64))))
        self.assertTrue(bool(masks['br_current_rate_above_bound_mask'].all()))

    def test_targets_and_latent_labels_always_agree(self):
        g = torch.Generator().manual_seed(7)
        n = 5000
        u = lambda lo, hi: (lo + (hi - lo) * torch.rand(n, generator=g, dtype=torch.float64)).tolist()
        cube = lambda q: q.sign() * q.abs().pow(1. / 3.)
        B = torch.tensor(u(0., 3.), dtype=torch.float64)
        B[::7] = 0.                                       # some rows with every rival inactive
        old = torch.tensor(u(0., 80.), dtype=torch.float64)
        old[::11] = 0.
        old[1::13] = 1e-5                                 # lone miners below delta
        p = torch.tensor(u(-.2, 2.), dtype=torch.float64)
        p[::17] = 1e-12                                   # bound-region rows
        E = torch.tensor(u(-1., .5), dtype=torch.float64)
        E[B == 0] = 0.                                    # E = sum of rival a_j d_j: zero if rivals are out
        eps = 1e-4
        (P, d, E, Bc, oldc, latent0), (_, target, latent, masks) = eps_rows(
            p=p.tolist(), d=u(-1., .1), E=E.tolist(), B=B.tolist(), old=old.tolist(),
            old_latent=cube(old).tolist(), damping=.5, upper=col([50.] * n), epsilon=eps)
        pos = target > 0
        # Vectorized pow can differ from itself by one ulp depending on tensor length,
        # so compare to a few ulps; a label formed from an unbounded q would be off by >10%.
        self.assertTrue(torch.allclose(latent[pos], cube(target[pos]), rtol=1e-14, atol=0.))
        self.assertTrue(bool((latent[~pos] <= 0).all()))
        self.assertTrue(bool((target <= 50.).all()))
        H = lambda a: _unilateral_hamiltonian(a, own_gradient=-P, own_jumps=d, rival_total_actions=Bc,
                                              rival_weighted_jumps=E, cost=torch.tensor(1., dtype=torch.float64),
                                              block_rate=torch.tensor(K, dtype=torch.float64))
        change = (H(target) - H(oldc))[:, 0]
        tol = 1e-12 * (1 + H(oldc)[:, 0].abs())
        m = {k: v[:, 0] for k, v in masks.items()}
        above = m['br_current_rate_above_bound_mask']
        forced = above & m['br_rate_bound_region_mask']   # s > U and a > U: the constraint may cost
        lone_exit = m['br_lone_exit_mask']                 # eps-best response: may cost up to eps
        free = ~m['br_nonpositive_gradient_mask'] & ~forced & ~lone_exit
        for name, rows in (('forced', forced), ('lone_exit', lone_exit), ('above', above),
                           ('within', m['br_lone_within_epsilon_mask'])):
            self.assertTrue(bool(rows.any()), name)       # every case is exercised
        self.assertTrue(bool((change[free] <= tol[free]).all()), float(change[free].max()))
        self.assertTrue(bool((change[lone_exit] <= eps + tol[lone_exit]).all()))
        self.assertTrue(bool((target[forced] == 50.).all()))
        self.assertTrue(bool((target[above] <= 50.).all()))

    def test_lone_miner_within_delta_is_kept(self):
        (_, _, _, _, old, _), (_, target, latent, masks) = eps_rows(
            p=[.3], d=[-.4], E=[0.], B=[0.], old=[1e-4], old_latent=[.0464], damping=.5)
        self.assertEqual(float(target), 1e-4)          # delta = 3.3e-4 > 1e-4: already eps-optimal
        self.assertEqual(float(latent), .0464)
        self.assertTrue(bool(masks['br_lone_within_epsilon_mask'].all()))

    def test_log_score_transform_matches_lognormal_score(self):
        mu, sigma = math.log(.5), .75
        score = LogScoreNetwork(4, 8)
        score.log_score = lambda t, z: -(z - mu) / sigma ** 2
        x = torch.exp(mu + sigma * torch.randn(1000, 4, generator=torch.Generator().manual_seed(3),
                                                 dtype=torch.float64))
        t = torch.zeros(1000, 1, dtype=torch.float64)
        exact = -(1. + (x.log() - mu) / sigma ** 2) / x
        self.assertTrue(torch.allclose(score(t, x), exact, rtol=1e-12, atol=1e-12))
        # Implicit score matching in z prefers the exact log score to a shifted one.
        exact_loss = float(score.matching_loss(t, x).detach())
        score.log_score = lambda t, z: -(z - mu) / sigma ** 2 + .3
        self.assertLess(exact_loss, float(score.matching_loss(t, x).detach()))

    def test_old_checkpoint_game_config_still_matches(self):
        config = GameConfig.four_player_crra()
        from dataclasses import asdict
        saved = asdict(config)
        saved.pop('drift_scheme')
        self.assertTrue(_same_game_config(saved, config))
        self.assertFalse(_same_game_config(saved, GameConfig.four_player_crra_general()))

    def test_general_smoke_study(self):
        config, score = mode_configs('smoke', .025)
        config = replace(config, actor_target_rule='damped_br', probe_actor_target_rule='damped_br',
                         entry_epsilon=1e-4, max_spending_rate=50.)
        with tempfile.TemporaryDirectory() as folder:
            report = run_comparison(Path(folder) / 'study', mode='smoke', seeds=(0,), beta=.025,
                                    config=config, game_config=GameConfig.four_player_crra_general())
            self.assertEqual(report['status'], 'complete')
            summary = (Path(folder) / 'study' / 'summary.md').read_text()
            self.assertIn('General CRRA model', summary)
            self.assertIn('Epsilon-entry rule', summary)
            identity = json.loads((Path(folder) / 'study' / 'study.json').read_text())['identity']
            self.assertEqual(identity['game']['drift_scheme'], 'exponential')
            self.assertIsNone(identity['game']['action_caps'])
        with self.assertRaises(ValueError):    # the general model refuses the clipped rule
            run_comparison(Path(tempfile.mkdtemp()) / 's', mode='smoke', seeds=(0,), beta=.025,
                           config=replace(config, actor_target_rule='gradient_clip'),
                           game_config=GameConfig.four_player_crra_general())


if __name__ == '__main__':
    unittest.main()

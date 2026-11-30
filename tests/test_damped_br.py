"""Unit tests for the damped best-response actor rule and the new diagnostics.

Run from the CRRA directory:  python -m unittest discover -s tests -v
All tests are CPU-only and finish in well under a minute; none writes outside
a temporary directory.
"""
from dataclasses import replace
import math
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import torch

from finite_player_mining import crra_experiment
from finite_player_mining.crra_actor import BoundedActor
from finite_player_mining.crra_experiment import Arm, ExperimentConfig, mode_configs, run_probe
from finite_player_mining.model import GameConfig, MiningGame
from finite_player_mining.training import (_unilateral_hamiltonian, critic_gradient_components,
                                           damped_best_response_targets)

CAP, K = 2., 2.
INVERSE = BoundedActor(4, 8, .8, CAP).inverse_target


def rows(p, d, E, B, old, old_latent=None, entry=None):
    """Build [M,1] inputs; p = -c G with c = 1 so G = -p."""
    as_col = lambda v: torch.as_tensor(v, dtype=torch.float64).reshape(-1, 1)
    p, d, E, B, old = map(as_col, (p, d, E, B, old))
    latent = INVERSE(old) if old_latent is None else as_col(old_latent)
    positive = (old + B) > 0
    entry = torch.zeros_like(old) if entry is None else as_col(entry)
    return dict(old=old, old_latent=latent, own_gradient=-p, own_jump=d, rival_total=B,
                rival_jumps=E, positive=positive, entry_change=entry)


def run(inputs, damping=1., margin=.125):
    return damped_best_response_targets(
        **inputs, cost=1., block_rate=K, cap=CAP, damping=damping,
        exit_latent_margin=margin, entry_action=.01, inverse=INVERSE)


def local_cost(a, inputs):
    return _unilateral_hamiltonian(
        a, own_gradient=inputs['own_gradient'], own_jumps=inputs['own_jump'],
        rival_total_actions=inputs['rival_total'], rival_weighted_jumps=inputs['rival_jumps'],
        cost=torch.tensor(1., dtype=torch.float64), block_rate=torch.tensor(K, dtype=torch.float64))


def random_rows(n=4000, seed=0):
    g = torch.Generator().manual_seed(seed)
    u = lambda lo, hi: lo + (hi - lo) * torch.rand(n, generator=g, dtype=torch.float64)
    return rows(p=u(1e-3, 2.), d=u(-1., .2), E=u(-2., .5), B=u(.05, 4.), old=u(0., CAP))


class DampedBestResponseTest(unittest.TestCase):
    def test_full_step_equals_dense_grid_minimiser(self):
        inputs = random_rows()
        _, target, _, masks = run(inputs, damping=1.)
        self.assertTrue(bool(masks['br_normal_mask'].all()))
        grid = torch.linspace(0., CAP, 20001, dtype=torch.float64)
        costs = torch.stack([local_cost(torch.full_like(inputs['old'], float(a)), inputs)[:, 0]
                             for a in grid], dim=1)
        dense_min = costs.min(dim=1).values
        achieved = local_cost(target, inputs)[:, 0]
        # The closed form must be at least as good as a 1e-4-spaced grid search.
        self.assertTrue(bool((achieved <= dense_min + 1e-9).all()), float((achieved - dense_min).max()))

    def test_damped_target_never_increases_local_cost(self):
        inputs = random_rows(seed=1)
        before = local_cost(inputs['old'], inputs)
        for damping in (.1, .5, 1.):
            _, target, _, _ = run(inputs, damping=damping)
            change = local_cost(target, inputs) - before
            self.assertTrue(bool((change <= 1e-12 * (1 + before.abs())).all()), damping)
            self.assertTrue(bool(((target >= 0) & (target <= CAP)).all()))

    def test_exit_gives_exact_zero_and_bounded_negative_latent(self):
        # Q <= 0 here, so s = -B: a full step exits from any current action.
        inputs = rows(p=[1., 1., 1.], d=[0., 0., 0.], E=[0., 0., 0.], B=[1., 1., 1.],
                      old=[.3, .05, 0.])
        signed, target, latent, masks = run(inputs, damping=1.)
        self.assertTrue(bool((target == 0).all()))
        self.assertTrue(bool((latent < 0).all() & (latent >= -.125).all()))
        self.assertTrue(bool(masks['br_exit_region_mask'].all()))
        # Damped (alpha = 0.5, s = -B = -0.5): first step 0.8 -> 0.15, a partial
        # move rather than a jump to zero; the next step from 0.15 reaches exactly 0.
        inputs = rows(p=[1.], d=[0.], E=[0.], B=[.5], old=[.8])
        _, target, latent, _ = run(inputs, damping=.5)
        self.assertAlmostEqual(float(target), .15, places=12)
        self.assertGreater(float(latent), 0.)
        inputs = rows(p=[1.], d=[0.], E=[0.], B=[.5], old=[.15])
        _, target, latent, _ = run(inputs, damping=.5)
        self.assertEqual(float(target), 0.)
        self.assertAlmostEqual(float(latent), (.075 - .25) / CAP, places=12)

    def test_cap_region_moves_toward_cap_without_overflow(self):
        inputs = rows(p=[1e-300], d=[-1.], E=[0.], B=[1.], old=[1.])
        _, target, _, masks = run(inputs, damping=.5)
        self.assertTrue(bool(masks['br_cap_region_mask'].all()))
        self.assertAlmostEqual(float(target), 1.5, places=12)

    def test_protected_rows_keep_action_and_current_latent(self):
        # p <= 0 with rivals; sole active player (B = 0, a > 0).
        inputs = rows(p=[0., -1., 1.], d=[-1., -1., -1.], E=[-1., -1., 0.], B=[1., 1., 0.],
                      old=[.4, 0., .7], old_latent=[.3, -.09, .41])
        signed, target, latent, masks = run(inputs)
        self.assertTrue(torch.equal(target, inputs['old']))
        self.assertTrue(torch.equal(latent, inputs['old_latent']))
        self.assertEqual(int(masks['br_nonpositive_gradient_mask'].sum()), 2)
        self.assertEqual(int(masks['br_sole_active_mask'].sum()), 1)

    def test_all_zero_rows_use_entry_test(self):
        inputs = rows(p=[1., 1.], d=[-1., -1.], E=[0., 0.], B=[0., 0.], old=[0., 0.],
                      old_latent=[-.05, -.07], entry=[-.1, .2])
        _, target, latent, masks = run(inputs)
        self.assertEqual(target[:, 0].tolist(), [.01, 0.])
        self.assertAlmostEqual(float(latent[0]), float(INVERSE(torch.tensor(.01, dtype=torch.float64))), places=12)
        self.assertEqual(float(latent[1]), -.07)   # failed entry keeps the current latent
        self.assertEqual(int(masks['br_entry_mask'].sum()), 1)

    def test_linear_exact_critic_recovers_analytic_nash(self):
        # Risk-neutral game: G_ii = -1, Z_ij = -r 1{i=j}. Then p = c_i, d = -r,
        # E = 0, and the best response is sqrt(K r B / c_i) - B.
        costs, r = (.2, .3, .25, .65), .5
        nash = torch.tensor([1.24444444444444, .533333333333333, .888888888888889, 0.],
                            dtype=torch.float64)
        for i, c in enumerate(costs):
            B = float(nash.sum() - nash[i])
            inputs = rows(p=[c], d=[-r], E=[0.], B=[B], old=[float(nash[i])])
            for damping in (.5, 1.):
                _, target, _, _ = damped_best_response_targets(
                    **inputs, cost=1., block_rate=K, cap=CAP, damping=damping,
                    exit_latent_margin=.125, entry_action=.01, inverse=INVERSE)
                self.assertAlmostEqual(float(target), float(nash[i]), places=10)


class IntegrationTest(unittest.TestCase):
    def test_config_validation(self):
        for change in (dict(actor_target_rule='other'), dict(br_damping=0.), dict(br_damping=1.5),
                       dict(probe_actor_target_rule='x'), dict(gradient_diagnostic_games=-1),
                       dict(br_exit_latent_margin=0.)):
            with self.assertRaises(ValueError):
                replace(ExperimentConfig.smoke(), **change)

    def test_probe_uses_its_own_rule(self):
        game = MiningGame(GameConfig.four_player_crra())
        config, score = mode_configs('smoke', .025)
        config = replace(config, actor_target_rule='damped_br')
        arm = Arm(game, config, replace(score, weight=0.), 0)
        seen = []
        original = crra_experiment.actor_targets

        def spy(*args, **kwargs):
            seen.append(kwargs['target_rule'])
            return original(*args, **kwargs)

        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(crra_experiment, 'actor_targets', spy):
            result = run_probe(arm, 0, Path(folder) / 'probe.pt', math.inf)
        self.assertEqual(set(seen), {'gradient_clip'})
        self.assertEqual(result['actor_target_rule'], 'gradient_clip')

    def test_gradient_diagnostic_leaves_critic_untouched(self):
        game = MiningGame(GameConfig.four_player_crra())
        config, score = mode_configs('smoke', .025)
        arm = Arm(game, config, score, 0)
        before = [p.detach().clone() for c in arm.critics for p in c.parameters()]
        grads = [p.grad for c in arm.critics for p in c.parameters()]
        record = crra_experiment.sobolev_gradient_diagnostic(arm, 1)
        after = [p.detach() for c in arm.critics for p in c.parameters()]
        self.assertTrue(all(torch.equal(a, b) for a, b in zip(before, after)))
        self.assertEqual(grads, [p.grad for c in arm.critics for p in c.parameters()])
        self.assertEqual(len(record['players']), 4)


if __name__ == '__main__':
    unittest.main()

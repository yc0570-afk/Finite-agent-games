"""General CRRA target safeguards, using the real spending-rate inverse.

These tests construct frozen tables directly: no simulation or optimizer steps.
"""
import unittest

import torch

from finite_player_mining.model import GameConfig, MiningGame
from finite_player_mining.networks import PolicyProfile, SpendingRateActor
from finite_player_mining.simulator import Rollout
from finite_player_mining.training import (
    actor_targets, damped_best_response_targets, fit_actor,
)


def col(values):
    return torch.tensor(values, dtype=torch.float64).reshape(-1, 1)


class GeneralTargetTest(unittest.TestCase):
    def make_targets(self, p, d, E, B, old, *, own_wealth=None, strict=False,
                     epsilon=1e-4):
        p, d, E, B, old = map(col, (p, d, E, B, old))
        x = torch.ones(len(old), 4, dtype=torch.float64)
        x[:, 1:2] = .3 if own_wealth is None else col(own_wealth)
        actor = SpendingRateActor(4, 1, .3, width=8)
        upper = 50. * x[:, 1:2] / actor.cost
        inverse = lambda q: actor.action_to_latent(q, x, exit_margin=.125)
        old_latent = inverse(old)
        old_latent[old == 0] = -.07
        calls = []

        def checked_inverse(q):
            if strict:
                self.assertTrue(bool((q <= upper).all()),
                                'The inverse must never receive an above-bound candidate')
            calls.append(q.clone())
            return inverse(q)

        result = damped_best_response_targets(
            old, old_latent, -p / actor.cost, d, B, E, (old + B) > 0,
            p * .01 + 2. * d, cost=actor.cost, block_rate=2., cap=None,
            damping=.5, exit_latent_margin=.125, entry_action=.01,
            to_latent=checked_inverse, upper=upper, entry_epsilon=epsilon,
            upper_key='br_rate_bound_region_mask')
        signed, target, latent, masks = result
        decoded = latent.clamp_min(0.).pow(3) * x[:, 1:2] / actor.cost
        torch.testing.assert_close(decoded, target, rtol=1e-13, atol=1e-14)
        self.assertTrue(bool((target <= upper).all()))
        return result, old_latent, calls

    def test_bound_precedes_every_inverse_conversion(self):
        # BR, lone-miner damping and protected rows can each propose above U.
        (signed, target, latent, masks), _, calls = self.make_targets(
            p=[1e-9, 1., -1.], d=[-1., -1., 0.], E=[0.] * 3,
            B=[1., 0., 1.], old=[100.] * 3, strict=True)
        torch.testing.assert_close(target, col([50.] * 3), rtol=0, atol=0)
        self.assertTrue(calls)

    def test_above_bound_can_move_below_bound_or_exit(self):
        # s=0 gives q=40<U; s=-100 gives q=-10 and an exact physical exit.
        (signed, target, latent, masks), _, _ = self.make_targets(
            p=[1., 1., 1e-9], d=[0., 0., -1.], E=[.5, 0., 0.],
            B=[1., 100., 1.], old=[80., 80., 100.])
        torch.testing.assert_close(signed, col([40., -10., 50.]), rtol=0, atol=0)
        torch.testing.assert_close(target, col([40., 0., 50.]), rtol=0, atol=0)
        self.assertLess(float(latent[1]), 0.)
        self.assertTrue(bool(masks['br_current_rate_above_bound_mask'].all()))
        self.assertEqual(masks['br_rate_bound_region_mask'][:, 0].tolist(), [False, False, True])

    def test_protected_rows_are_unchanged_unless_forced_by_bound(self):
        (_, target, latent, masks), old_latent, _ = self.make_targets(
            p=[0., -1., 0., -1.], d=[0.] * 4, E=[0.] * 4,
            B=[1.] * 4, old=[40., 0., 80., 80.])
        torch.testing.assert_close(target, col([40., 0., 50., 50.]), rtol=0, atol=0)
        self.assertTrue(torch.equal(latent[:2], old_latent[:2]))
        self.assertTrue(bool(masks['br_nonpositive_gradient_mask'].all()))
        # p=-1, d=E=0: bounding a protected action increases H by 30.
        self.assertEqual(float(-target[3] - (-80.)), 30.)
        self.assertFalse(bool(masks['br_rate_bound_region_mask'].any()))

    def test_lone_epsilon_optimal_actions_keep_their_original_labels(self):
        (_, target, latent, masks), old_latent, _ = self.make_targets(
            p=[1., 1., 1.], d=[-1., -1., -1e-6], E=[0.] * 3,
            B=[0.] * 3, old=[1e-4, 1e-5, 0.])
        torch.testing.assert_close(target, col([1e-4, 1e-5, 0.]), rtol=0, atol=0)
        self.assertTrue(torch.equal(latent, old_latent))
        self.assertEqual(masks['br_lone_within_epsilon_mask'][:, 0].tolist(), [True, True, False])

    def test_legacy_entry_is_bounded_before_inverse(self):
        # The fixed entry_action can exceed a very small per-state upper bound.
        (_, target, _, masks), _, _ = self.make_targets(
            p=[1.], d=[-1.], E=[0.], B=[0.], old=[0.],
            own_wealth=[1e-6], strict=True, epsilon=None)
        self.assertAlmostEqual(float(target), 50. * 1e-6 / .3)
        self.assertTrue(bool(masks['br_entry_mask'].all()))

    def test_real_actor_target_table_and_zero_update_diagnostics(self):
        game = MiningGame(GameConfig.four_player_crra_general())
        actors = [SpendingRateActor(4, i, c, width=8, initial_rate=u)
                  for i, (c, u) in enumerate(zip(game.config.costs, (.2, 80., 0., 0.)))]
        profile = PolicyProfile(actors)
        x = torch.tensor([[1., .15, 1., 1.], [1., .3, 1., 1.],
                          [200., .6, 1., 1.], [1., 1.2, 1., 1.]], dtype=torch.float64)
        paths = Rollout(torch.tensor([0., 1.], dtype=torch.float64),
                        torch.stack([x, x]), torch.zeros_like(x),
                        torch.zeros_like(x), torch.zeros(len(x), dtype=torch.int64))
        p, d = col([1., 1., 1., -1.]), col([-1e6, -.5, 0., 0.])

        class FrozenTerms:
            player = 1

            def gradient(self, t, states):
                g = torch.zeros_like(states)
                g[:, 1:2] = -p / game.config.costs[1]
                return g

            def jumps(self, t, states):
                z = torch.zeros_like(states)
                z[:, 1:2] = d
                return z

        before = {k: v.clone() for k, v in profile.state_dict().items()}
        data = actor_targets(game, profile, FrozenTerms(), paths, eta=1.,
                             actor_kind='projected_latent', target_rule='damped_br',
                             br_damping=.5, entry_epsilon=1e-4, max_spending_rate=50.)
        expected = col([25., 40., 0., 200.])
        torch.testing.assert_close(data['targets'], expected, rtol=1e-13, atol=1e-13)
        decoded = data['latent_targets'].clamp_min(0.).pow(3) * x[:, 1:2] / .3
        torch.testing.assert_close(decoded, expected, rtol=1e-13, atol=1e-13)
        self.assertLess(float(data['latent_targets'][2]), 0.)
        B = x[:, 0:1]  # only player 0 is a rival: a_0 = .2*x_0/.2.
        H = lambda a: p * a + 2. * a * d / (a + B)
        change = H(expected) - H(data['old_actions'])
        torch.testing.assert_close(data['target_hamiltonian_changes'], change, rtol=1e-12, atol=1e-12)
        self.assertGreater(float(change[-1]), 0.)  # protected row forced to bound
        diagnostics = fit_actor(actors[1], None, data, updates=0, batch=4, generator=None)
        tolerance = 1e-12 * (1. + H(data['old_actions']).abs())
        self.assertAlmostEqual(diagnostics['target_hamiltonian_increase_fraction'],
                               float((change > tolerance).double().mean()))
        self.assertAlmostEqual(diagnostics['target_rmse'],
                               float((data['old_actions'] - expected).square().mean().sqrt()))
        self.assertEqual(diagnostics['fitted_hamiltonian_increase_fraction'], 0.)
        self.assertEqual(diagnostics['fitted_hamiltonian_max_increase'], 0.)
        self.assertIsNone(diagnostics['last_batch_loss'])
        self.assertEqual(diagnostics['br_current_rate_above_bound_fraction'], 1.)
        for k, v in profile.state_dict().items():
            self.assertTrue(torch.equal(v, before[k]), k)


if __name__ == '__main__':
    unittest.main()

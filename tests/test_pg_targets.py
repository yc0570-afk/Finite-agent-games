"""Projected policy-gradient target rules (pg_fixed, pg_newton) for the general model.

Frozen synthetic tables: no simulation or optimizer steps, except the last test,
which builds one real target table on a short simulation.
"""
import importlib.util
import math
import sys
import unittest
from pathlib import Path

import torch

from finite_player_mining.model import GameConfig, MiningGame
from finite_player_mining.networks import SpendingRateActor
from finite_player_mining.training import PG_RULES, damped_best_response_targets

K, COST, MARGIN = 2., .3, .125


def table(seed=0, n=4000):
    g = torch.Generator().manual_seed(seed)
    u = lambda lo, hi: lo + (hi - lo) * torch.rand(n, 1, generator=g, dtype=torch.float64)
    x = torch.ones(n, 4, dtype=torch.float64)
    x[:, 1:2] = u(.05, 4.)
    old = u(0., 2.)
    old[:200] = 0.                                   # some inactive rows
    B = u(0., 3.)
    B[200:400] = 0.                                  # some rows where every rival is inactive
    p = u(-.2, 3.)                                   # includes protected p <= 0 rows
    d = -u(0., 1.5)
    E = d * B * u(.2, 1.8)                           # Q = K(E - B d) of both signs
    positive = ((old + B) > 0)
    actor = SpendingRateActor(4, 1, COST, width=8)
    to_latent = lambda q: actor.action_to_latent(q, x, exit_margin=MARGIN)
    old_latent = to_latent(old)
    upper = 50. * x[:, 1:2] / COST
    return dict(old=old, old_latent=old_latent, own_gradient=-p / COST, own_jump=d, rival_total=B,
                rival_jumps=E, positive=positive, entry_change=torch.zeros_like(old)), \
        dict(cost=COST, block_rate=K, cap=None, damping=.5, exit_latent_margin=MARGIN, entry_action=.01,
             to_latent=to_latent, upper=upper, upper_key='br_rate_bound_region_mask', entry_epsilon=1e-4), \
        (p, d, E, B, old, upper)


def call(rule, step=None, trust=.5, scale=.1, seed=0):
    args, kw, raw = table(seed)
    if rule != 'damped_br':
        kw.update(step_rule=rule, pg_step=step, pg_trust=trust, pg_scale=scale)
    out = damped_best_response_targets(*args.values(), **kw)
    return out, raw


class PolicyGradientTargetTest(unittest.TestCase):
    def normal_rows(self, raw):
        p, d, E, B, old, upper = raw
        return (B > 0) & (p > 0)

    def test_fixed_step_is_projected_gradient_step(self):
        (signed, target, latent, masks), raw = call('pg_fixed', step=.7, trust=1e9)
        p, d, E, B, old, upper = raw
        Q = K * (E - B * d)
        D = p - Q / (old + B).square()
        normal = self.normal_rows(raw)
        expected = torch.minimum(old - .7 * D, upper)
        self.assertTrue(torch.allclose(signed[normal], expected[normal], rtol=0, atol=1e-12))
        self.assertTrue(torch.equal(target[normal], signed[normal].clamp_min(0.)))

    def test_newton_step_divides_by_local_curvature(self):
        (signed, target, latent, masks), raw = call('pg_newton', step=.5, trust=1e9)
        p, d, E, B, old, upper = raw
        Q = K * (E - B * d)
        D = p - Q / (old + B).square()
        curvature = 2 * Q / (old + B).pow(3)
        rows = self.normal_rows(raw) & (curvature > 0)
        expected = torch.minimum(old - .5 * D / curvature, upper)
        self.assertTrue(torch.allclose(signed[rows], expected[rows], rtol=1e-12, atol=1e-12))

    def test_trust_radius_and_masks(self):
        for rule, step in (('pg_fixed', 1.), ('pg_newton', .5)):
            (signed, target, latent, masks), raw = call(rule, step=step, trust=.5, scale=.1)
            p, d, E, B, old, upper = raw
            normal = self.normal_rows(raw)
            change = (torch.minimum(signed, upper) - old).abs()
            radius = .5 * old.clamp_min(.1)
            unbounded = normal & (signed <= upper)
            self.assertTrue(bool((change[unbounded] <= radius[unbounded] + 1e-12).all()), rule)
            self.assertIn('br_pg_trust_clipped_mask', masks)
            self.assertTrue(bool(masks['br_pg_trust_clipped_mask'][normal].any()), rule)

    def test_targets_are_descent_directions(self):
        """h * D <= 0 on every normal row whose target is not cut by the spending-rate bound."""
        for rule, step in (('pg_fixed', 1.), ('pg_newton', .5)):
            for seed in range(3):
                (signed, target, latent, masks), raw = call(rule, step=step, seed=seed)
                p, d, E, B, old, upper = raw
                Q = K * (E - B * d)
                D = p - Q / (old + B).square()
                rows = self.normal_rows(raw) & (old <= upper)
                product = (target - old) * D
                self.assertTrue(bool((product[rows] <= 1e-12).all()), (rule, seed))

    def test_nonconvex_rows_move_down_by_the_full_radius(self):
        (signed, target, latent, masks), raw = call('pg_newton', step=.5, trust=.5, scale=.1)
        p, d, E, B, old, upper = raw
        Q = K * (E - B * d)
        rows = self.normal_rows(raw) & (Q <= 0)
        self.assertTrue(bool(rows.any()))
        self.assertTrue(torch.allclose(signed[rows], (old - .5 * old.clamp_min(.1))[rows], atol=1e-12))
        self.assertTrue(torch.equal(masks['br_pg_nonconvex_mask'][rows], torch.ones_like(old, dtype=torch.bool)[rows]))

    def test_other_rows_match_damped_br(self):
        """Protected, epsilon-entry and lone-miner rows are shared with damped_br."""
        (signed0, target0, latent0, masks0), raw = call('damped_br')
        normal = self.normal_rows(raw)
        for rule, step in (('pg_fixed', 1.), ('pg_newton', .5)):
            (signed, target, latent, masks), _ = call(rule, step=step)
            self.assertTrue(torch.equal(signed[~normal], signed0[~normal]), rule)
            self.assertTrue(torch.equal(latent[~normal], latent0[~normal]), rule)
            for key in ('br_lone_exit_mask', 'br_entry_mask', 'br_nonpositive_gradient_mask'):
                self.assertTrue(torch.equal(masks[key], masks0[key]), (rule, key))

    def test_damped_br_unchanged_against_the_v4_package(self):
        """The default rule is the code of FiniteAgentGames-Clean-CRRA-General-20261119a, bit for bit."""
        old_file = (Path(__file__).resolve().parents[2].parent / 'FiniteAgentGames-Clean-CRRA-General-20261119a'
                    / 'CRRA' / 'finite_player_mining' / 'training.py')
        if not old_file.is_file():
            self.skipTest('v4 package not next to this one')
        root = str(old_file.parents[1])
        saved = {k: v for k, v in sys.modules.items() if k == 'finite_player_mining' or k.startswith('finite_player_mining.')}
        try:
            for k in saved:
                del sys.modules[k]
            sys.path.insert(0, root)
            spec = importlib.util.spec_from_file_location('finite_player_mining.training', old_file,
                                                          submodule_search_locations=None)
            import finite_player_mining.training as old_training      # noqa: F401  (resolved from root)
            old_function = old_training.damped_best_response_targets
        finally:
            sys.path.remove(root)
            for k in [k for k in sys.modules if k == 'finite_player_mining' or k.startswith('finite_player_mining.')]:
                del sys.modules[k]
            sys.modules.update(saved)
        for seed in range(3):
            args, kw, _ = table(seed)
            new = damped_best_response_targets(*args.values(), **kw)
            args, kw, _ = table(seed)
            old = old_function(*args.values(), **kw)
            for a, b in zip(new[:3], old[:3]):
                self.assertTrue(torch.equal(a, b))
            self.assertEqual(sorted(new[3]), sorted(old[3]))
            for key in old[3]:
                self.assertTrue(torch.equal(new[3][key], old[3][key]), key)

    def test_real_table_direction_is_the_theorem_direction(self):
        """On a simulated table, the logged direction equals D = p - Q/(a+B)^2 used by the rule."""
        from finite_player_mining.crra_experiment import make_critic, make_profile, mode_configs
        from finite_player_mining.simulator import simulate
        from finite_player_mining.training import actor_targets
        from dataclasses import replace
        game = MiningGame(GameConfig.four_player_crra_general(.5, .75))
        config = replace(mode_configs('smoke', .025)[0], actor_target_rule='pg_newton',
                         probe_actor_target_rule='damped_br', entry_epsilon=1e-4, max_spending_rate=50.)
        torch.manual_seed(3)
        profile = make_profile(game, config)
        critic = make_critic(game, 1, 8)
        paths = simulate(game, profile, 64, 8, torch.Generator().manual_seed(4))
        for rule in PG_RULES:
            data = actor_targets(game, profile, critic, paths, 1., actor_kind='projected_latent',
                                 target_rule=rule, br_damping=.5, br_exit_latent_margin=.125,
                                 entry_epsilon=1e-4, max_spending_rate=50., pg_step=.5, pg_trust=.5, pg_scale=.1)
            p = -COST * data['own_gradient']
            B = data['rival_total_actions']
            d = data['own_jumps']
            Q = K * (data['rival_weighted_jumps'] - B * d)
            rows = data['positive_total_mask'] & (B > 0)
            D = p - Q / (data['old_actions'] + B).square()
            self.assertTrue(torch.allclose(data['directions'][rows], D[rows], rtol=1e-10, atol=1e-12), rule)



def call_mode(rule, mode, step, trust=.5, scale=.1, seed=0):
    args, kw, raw = table(seed)
    kw.update(step_rule=rule, pg_step=step, pg_trust=trust, pg_scale=scale, pg_trust_mode=mode)
    return damped_best_response_targets(*args.values(), **kw), raw


def load_function_from(package):
    """damped_best_response_targets of a sibling package, imported in isolation."""
    old_file = (Path(__file__).resolve().parents[2].parent / package / 'CRRA' / 'finite_player_mining' / 'training.py')
    if not old_file.is_file():
        return None
    root = str(old_file.parents[1])
    saved = {k: v for k, v in sys.modules.items() if k == 'finite_player_mining' or k.startswith('finite_player_mining.')}
    try:
        for k in saved:
            del sys.modules[k]
        sys.path.insert(0, root)
        import finite_player_mining.training as other
        return other.damped_best_response_targets
    finally:
        sys.path.remove(root)
        for k in [k for k in sys.modules if k == 'finite_player_mining' or k.startswith('finite_player_mining.')]:
            del sys.modules[k]
        sys.modules.update(saved)


class UpwardTrustRegionTest(unittest.TestCase):
    def test_downward_steps_are_not_capped(self):
        for rule, step in (('pg_fixed', 1.), ('pg_newton', .5)):
            (signed_up, target, latent, masks), raw = call_mode(rule, 'up', step)
            (signed_both, *_), _ = call_mode(rule, 'both', step)
            p, d, E, B, old, upper = raw
            normal = (B > 0) & (p > 0)
            radius = .5 * old.clamp_min(.1)
            down = normal & (signed_up < old - radius - 1e-12)
            self.assertTrue(bool(down.any()), rule)                     # some steps go further down than the radius
            self.assertTrue(bool((signed_both[down] >= old[down] - radius[down] - 1e-12).all()), rule)
            self.assertTrue(bool(((target[down] == 0) | (target[down] < old[down])).all()), rule)

    def test_upward_steps_are_capped(self):
        for rule, step in (('pg_fixed', 1.), ('pg_newton', .5)):
            (signed, target, latent, masks), raw = call_mode(rule, 'up', step)
            p, d, E, B, old, upper = raw
            normal = (B > 0) & (p > 0)
            radius = .5 * old.clamp_min(.1)
            self.assertTrue(bool((signed[normal] - old[normal] <= radius[normal] + 1e-12).all()), rule)
            self.assertTrue(bool(masks['br_pg_trust_clipped_mask'][normal].any()), rule)

    def test_nonconvex_rows_exit_in_up_mode(self):
        (signed, target, latent, masks), raw = call_mode('pg_newton', 'up', .5)
        p, d, E, B, old, upper = raw
        Q = K * (E - B * d)
        rows = (B > 0) & (p > 0) & (Q <= 0)
        self.assertTrue(bool(rows.any()))
        self.assertTrue(bool(torch.isfinite(signed[rows]).all()))
        self.assertTrue(torch.allclose(signed[rows], torch.full_like(signed[rows], -.1)))
        self.assertTrue(bool((target[rows] == 0).all()))
        self.assertTrue(bool((latent[rows] < 0).all()))

    def test_up_mode_targets_are_descent_directions(self):
        for rule, step in (('pg_fixed', 1.), ('pg_newton', .5)):
            for seed in range(3):
                (signed, target, latent, masks), raw = call_mode(rule, 'up', step, seed=seed)
                p, d, E, B, old, upper = raw
                Q = K * (E - B * d)
                D = p - Q / (old + B).square()
                rows = (B > 0) & (p > 0) & (old <= upper)
                self.assertTrue(bool((((target - old) * D)[rows] <= 1e-12).all()), (rule, seed))

    def test_both_mode_unchanged_against_20261119b(self):
        old_function = load_function_from('FiniteAgentGames-Clean-CRRA-General-20261119b')
        if old_function is None:
            self.skipTest('20261119b package not next to this one')
        for rule, step in (('pg_fixed', 1.), ('pg_newton', .5)):
            for seed in range(2):
                args, kw, _ = table(seed)
                kw.update(step_rule=rule, pg_step=step, pg_trust=.5, pg_scale=.1)
                new = damped_best_response_targets(*args.values(), **kw)
                args, kw, _ = table(seed)
                kw.update(step_rule=rule, pg_step=step, pg_trust=.5, pg_scale=.1)
                old = old_function(*args.values(), **kw)
                for a, b in zip(new[:3], old[:3]):
                    self.assertTrue(torch.equal(a, b), rule)
                for key in old[3]:
                    self.assertTrue(torch.equal(new[3][key], old[3][key]), (rule, key))


if __name__ == '__main__':
    unittest.main()

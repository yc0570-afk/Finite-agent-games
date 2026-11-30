"""Tests for the log-wealth FD reference solver (finite_player_mining/fd_general.py).

Run from the CRRA directory:  python -m unittest tests.test_fd_general -v
"""
import math
import tempfile
import unittest

import torch

from finite_player_mining.fd_general import (FDGame, FDGrid, FDSolution, Operators, SolveOptions, local_cost,
                                             solve, stage_nash)
from finite_player_mining.model import GameConfig, MiningGame

K = 2.
quiet = lambda *args: None
F64 = torch.float64


def random_stage(N, P, seed):
    g = torch.Generator().manual_seed(seed)
    p = torch.rand(P, N, generator=g, dtype=F64) * 2 + .05
    D = torch.rand(P, N, N, generator=g, dtype=F64) * .5              # a rival's block raises my cost
    D[:, range(N), range(N)] = -(torch.rand(P, N, generator=g, dtype=F64) * 2 + .1)
    return p, D


def max_deviation_gain(a, p, D, lone):
    base = local_cost(a, p, D, K)
    gain = torch.zeros(a.shape[0], dtype=F64)
    A = float(a.sum(1).max())
    for i in range(a.shape[1]):
        for v in torch.linspace(0, 1, 120, dtype=F64) ** 3 * (10 * A + 5):
            b = a.clone()
            b[:, i] = v
            g = base[:, i] - local_cost(b, p, D, K)[:, i]
            gain = torch.maximum(gain, torch.where(lone >= 0, torch.zeros_like(g), g))
    return gain / (base.abs().amax(1) + 1)


class StageNashTest(unittest.TestCase):
    def test_random_instances_have_no_profitable_deviation(self):
        for N in (2, 3, 4):
            p, D = random_stage(N, 400, N)
            a, lone, flags = stage_nash(p, D, K)
            self.assertFalse(bool(flags['no_equilibrium'].any()))
            self.assertLess(float(max_deviation_gain(a, p, D, lone).max()), 1e-10)

    def test_tullock_closed_form(self):
        g = torch.Generator().manual_seed(1)
        p = torch.rand(500, 2, generator=g, dtype=F64) + .1
        v = torch.rand(500, 2, generator=g, dtype=F64) + .1
        D = torch.zeros(500, 2, 2, dtype=F64)
        D[:, 0, 0], D[:, 1, 1] = -v[:, 0] / K, -v[:, 1] / K
        a, _, _ = stage_nash(p, D, K)
        A = 1 / (p / v).sum(1, keepdim=True)
        self.assertLess(float((a - (A - p * A ** 2 / v)).abs().max()), 1e-12)

    def test_best_response_to_fixed_rival(self):
        p, D = random_stage(2, 300, 5)
        fixed = torch.zeros(300, 2, dtype=F64)
        fixed[:, 1] = torch.linspace(.01, 3, 300, dtype=F64)
        a, lone, flags = stage_nash(p, D, K, free=(True, False), fixed=fixed)
        Q = K * fixed[:, 1] * (D[:, 0, 1] - D[:, 0, 0])
        br = ((Q.clamp_min(0) / p[:, 0]).sqrt() - fixed[:, 1]).clamp_min(0)
        self.assertLess(float((a[:, 0] - br).abs().max()), 1e-12)
        self.assertTrue(torch.equal(a[:, 1], fixed[:, 1]))

    def test_lone_limit_and_nonpositive_gradient_are_flagged(self):
        # Player 1 gains from its own block; player 2 prefers player 1's block to its own,
        # so nobody enters against an infinitesimal lone miner: the best effort is not attained.
        p = torch.tensor([[.5, .5]], dtype=F64)
        D = torch.tensor([[[-1., .2], [-1., -.1]]], dtype=F64)
        a, lone, flags = stage_nash(p, D, K)
        self.assertEqual(int(lone), 0)
        self.assertTrue(torch.equal(a, torch.zeros_like(a)))
        a, lone, flags = stage_nash(torch.tensor([[-.1, .5]], dtype=F64), D, K)
        self.assertTrue(bool(flags['nonpositive_p']) and bool(flags['no_equilibrium']))


class SolverTest(unittest.TestCase):
    def test_terminal_cost_matches_training_model(self):
        config = GameConfig.four_player_crra_general()
        game = FDGame.from_game_config(config)
        x = torch.tensor([[.01, .3, 1., 7.]], dtype=F64)
        ref = MiningGame(config).terminal_cost(x)[0]
        mine = torch.stack([game.terminal_cost(i, x[0, i:i + 1])[0] for i in range(4)])
        self.assertLess(float((ref - mine).abs().max()), 1e-12)

    def test_eno2_derivative_is_second_order(self):
        game = FDGame(costs=(.5,), risk_aversions=(1.,), terminal='linear')     # W = -x: exact closures
        errors = []
        for points in (41, 81, 161):
            ops = Operators(game, FDGrid(math.log(1e-2), math.log(10.), points, 1))
            W = (-ops.x).reshape(1, -1)
            d1 = ops.eno2_derivative(W[0], 0, 0)
            d0 = ops.backward_difference(W[0], 0, 0)
            errors.append((float((d1 + ops.x).abs().max()), float((d0 + ops.x).abs().max())))
        self.assertGreater(errors[1][0] / errors[2][0], 3.5)     # ENO2: about 4 per halving
        self.assertLess(errors[1][1] / errors[2][1], 2.5)        # backward difference: about 2

    def test_absorbing_lower_closure_for_gamma_below_one(self):
        game = FDGame(costs=(.2, .65), risk_aversions=(.5, 2.))
        ops = Operators(game, FDGrid(math.log(1e-4), math.log(10.), 21, 1))
        self.assertEqual(ops.absorbing, [True, False])
        at = torch.tensor([1.3], dtype=F64)
        self.assertAlmostEqual(float(ops.below(0, at, -60.)), 2., places=9)     # g(0) = 1/(1-gamma)
        self.assertAlmostEqual(float(ops.below(0, at, math.log(1e-4))), 1.3, places=12)
        offset = Operators(game, FDGrid(math.log(1e-4), math.log(10.), 21, 1), 'offset')
        self.assertEqual(offset.absorbing, [False, False])

    def test_single_miner_matches_poisson_mixture(self):
        game = FDGame(costs=(.65,), risk_aversions=(2.,))
        x = torch.tensor([[.1], [.5], [2.]], dtype=F64)
        lam = game.block_rate * game.horizon
        exact = sum(math.exp(-lam) * lam ** k / math.factorial(k) * game.terminal_cost(0, x[:, 0] + k * game.reward)
                    for k in range(60))
        errors = []
        for points, steps in ((101, 64), (201, 128)):
            res = solve(game, FDGrid(math.log(1e-3), math.log(50.), points, steps), SolveOptions(store_steps=1), log=quiet)
            self.assertEqual(res['summary']['lone_limit_fraction'], 1.)
            errors.append(float(((FDSolution(res).values(0., x)[:, 0] - exact) / exact.abs()).abs().max()))
        self.assertLess(errors[1], .03)
        self.assertLess(errors[1], .7 * errors[0])

    def test_risk_neutral_two_players_exact_solution(self):
        game = FDGame(costs=(.2, .65), risk_aversions=(1., 1.), terminal='linear')
        c = torch.tensor(game.costs, dtype=F64)
        Kr = game.block_rate * game.reward
        A = Kr / c.sum()
        a = (1 - c * A / Kr) * A
        pi = game.block_rate * (1 - c * A / Kr) * game.reward - c * a
        xs = torch.tensor([[.5, .5], [2., .2], [5., 5.]], dtype=F64)
        errors, action_errors = [], []
        for points, steps in ((61, 32), (121, 64)):
            res = solve(game, FDGrid(math.log(1e-3), math.log(50.), points, steps), SolveOptions(store_steps=1), log=quiet)
            self.assertEqual(res['summary']['no_equilibrium_fraction'], 0.)
            sol = FDSolution(res)
            errors.append(float((sol.values(0., xs) + xs + game.horizon * pi).abs().max()))
            action_errors.append(float((sol.actions(0., xs) - a).abs().max()))
        self.assertLess(errors[1], .6 * errors[0])            # first order in (h, dt)
        self.assertLess(action_errors[1], .6 * action_errors[0])
        self.assertLess(errors[1], .02)

    def test_crra_two_players_is_flag_free_and_monotone(self):
        game = FDGame(costs=(.2, .65), risk_aversions=(.5, 2.))
        res = solve(game, FDGrid(math.log(1e-3), math.log(50.), 61, 32), SolveOptions(store_steps=4), log=quiet)
        s = res['summary']
        for key in ('no_equilibrium_fraction', 'nonpositive_p_fraction', 'multiple_fraction'):
            self.assertEqual(s[key], 0., key)
        W = res['layers'][0]['values']
        self.assertTrue(bool((W[0].diff(dim=0) < 0).all()))   # own wealth lowers own cost
        self.assertTrue(bool((W[1].diff(dim=1) < 0).all()))

    def test_pause_and_resume_identical(self):
        game = FDGame(costs=(.2, .65), risk_aversions=(.5, 2.))
        grid = FDGrid(math.log(1e-3), math.log(50.), 31, 16)
        opts = SolveOptions(store_steps=4)
        with tempfile.TemporaryDirectory() as tmp:
            full, part = f'{tmp}/full', f'{tmp}/part'
            solve(game, grid, opts, output=full, log=quiet)
            out = solve(game, grid, opts, output=part, max_seconds=0., checkpoint_every=1, log=quiet)
            self.assertEqual(out['status'], 'paused')
            while out['status'] == 'paused':
                out = solve(game, grid, opts, output=part, resume=True, max_seconds=0., checkpoint_every=1, log=quiet)
            for n in (0, 4, 8, 12, 16):
                a = torch.load(f'{full}/layer_{n:05d}.pt', weights_only=True)
                b = torch.load(f'{part}/layer_{n:05d}.pt', weights_only=True)
                self.assertEqual(a.keys(), b.keys())
                for key in a:
                    same = torch.equal(a[key], b[key]) if torch.is_tensor(a[key]) else a[key] == b[key]
                    self.assertTrue(same, (n, key))
            self.assertEqual(FDSolution(full).values(0., torch.tensor([[.5, .5]], dtype=F64)).tolist(),
                             FDSolution(part).values(0., torch.tensor([[.5, .5]], dtype=F64)).tolist())


if __name__ == '__main__':
    unittest.main()

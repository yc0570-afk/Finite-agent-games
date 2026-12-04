"""Package 20261204a: the general CRRA terminal utility with the low-wealth penalty
    U~(x) = (x^(1-gamma) - 1)/(1 - gamma) - M ((L - x)_+ / L)^4,  M = 10, L = 0.2,
i.e. the cost g(x) = -U~(x). Checked: presets, the formula and its derivatives, smoothness at L, monotone and
concave utility, the FD reference (same terminal cost, closure at zero wealth) and the game checks that keep
runs, FD references and query states of the game without the penalty apart.

Run from the CRRA directory:  python -m unittest tests.test_crra_ruin_penalty -v
"""
from dataclasses import asdict, replace
import math
import unittest

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.fd_general import FDGame, FDGrid, Operators
from finite_player_mining.model import CRRA_RUIN_PENALTY, CRRA_RUIN_THRESHOLD, GameConfig, MiningGame
from scripts.fd_reference import same_game
from scripts.make_query_states import game_record

F64 = torch.float64
M, L = 10., .2


def plain_cost(x, gammas):
    return -torch.expm1((1 - gammas) * x.log()) / (1 - gammas)


class PresetTest(unittest.TestCase):
    def test_presets_carry_the_penalty(self):
        self.assertEqual((CRRA_RUIN_PENALTY, CRRA_RUIN_THRESHOLD), (M, L))
        for config in (GameConfig.four_player_crra_general(), GameConfig.ten_player_crra_general()):
            self.assertEqual((config.ruin_penalty, config.ruin_threshold), (M, L))
        self.assertEqual(fp.game_config('crra', 4).ruin_penalty, M)
        self.assertEqual(fp.game_config('crra', 10).ruin_threshold, L)

    def test_other_models_have_no_penalty(self):
        for config in (GameConfig.four_player_participation(), GameConfig.four_player_linear_general(),
                       GameConfig.ten_player_participation(), GameConfig.ten_player_linear_general(),
                       GameConfig.four_player_crra()):
            self.assertEqual((config.ruin_penalty, config.ruin_threshold), (0., 0.))

    def test_checks(self):
        general = GameConfig.four_player_crra_general()
        for bad in (dict(ruin_penalty=-1.), dict(ruin_penalty=math.inf), dict(ruin_threshold=0.),
                    dict(ruin_threshold=-.1), dict(ruin_penalty=0.)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                MiningGame(replace(general, **bad))
        with self.assertRaises(ValueError):
            MiningGame(replace(GameConfig.four_player_participation(), ruin_penalty=M, ruin_threshold=L))
        with self.assertRaises(ValueError):
            MiningGame(replace(GameConfig.four_player_crra(), ruin_penalty=M, ruin_threshold=L))
        MiningGame(replace(general, ruin_penalty=0., ruin_threshold=0.))


class FormulaTest(unittest.TestCase):
    def setUp(self):
        self.config = GameConfig.four_player_crra_general()
        self.game = MiningGame(self.config)
        self.gammas = torch.tensor(self.config.risk_aversions, dtype=F64)

    def test_cost_is_utility_minus_penalty(self):
        x = torch.tensor([[1e-12, .05, .19, .2], [.1, 1e-4, .5, 3.], [.2 - 1e-9, .21, 1e-3, .15]], dtype=F64)
        penalty = M * ((L - x).clamp_min(0) / L).pow(4)
        self.assertLess(float((self.game.terminal_cost(x) - plain_cost(x, self.gammas) - penalty).abs().max()), 1e-12)
        above = torch.tensor([[.2, .3, 1., 7.]], dtype=F64)
        self.assertLess(float((self.game.terminal_cost(above) - plain_cost(above, self.gammas)).abs().max()), 1e-15)
        zero_limit = self.game.terminal_cost(torch.full((1, 4), 1e-300, dtype=F64))
        self.assertLess(float((zero_limit - (1 / (1 - self.gammas) + M)).abs().max()), 1e-12)

    def test_gradient_matches_autograd(self):
        x = torch.cat([torch.logspace(-8, math.log10(5.), 400, dtype=F64)[:, None].expand(-1, 4),
                       torch.full((1, 4), L, dtype=F64)])
        state = x.clone().requires_grad_(True)
        auto, = torch.autograd.grad(self.game.terminal_cost(state).sum(), state)
        self.assertLess(float(((self.game.terminal_gradient(x) - auto) / auto.abs().clamp_min(1.)).abs().max()), 1e-10)

    def test_smooth_at_threshold(self):
        # the penalty (L - x)^4 has value and first three derivatives 0 at x = L: g is C^3 there
        x = torch.tensor([L], dtype=F64, requires_grad=True)
        penalty = M * ((L - x).clamp_min(0) / L).pow(4)
        d = penalty
        for order in range(1, 4):
            d, = torch.autograd.grad(d.sum(), x, create_graph=True)
            self.assertEqual(float(d.detach()), 0., msg=f'derivative {order}')

    def test_utility_increasing_and_concave(self):
        x = torch.logspace(-8, math.log10(5.), 4000, dtype=F64)[:, None].expand(-1, 4).clone().requires_grad_(True)
        cost = self.game.terminal_cost(x)
        first, = torch.autograd.grad(cost.sum(), x, create_graph=True)
        second, = torch.autograd.grad(first.sum(), x)
        self.assertTrue(bool((first < 0).all()))       # U~' = -g' > 0
        self.assertTrue(bool((second > 0).all()))      # U~'' = -g'' < 0
        # the penalty adds 4M/L (1 - x/L)^3 to the marginal utility (200 at zero wealth), nothing from L on
        at = torch.tensor([[1e-6, .05, .19, .3]], dtype=F64)
        extra = -self.game.terminal_gradient(at) - at.pow(-self.gammas)
        expected = 4 * M / L * (1 - at / L).clamp_min(0).pow(3)
        self.assertLess(float((extra - expected).abs().max()), 1e-9)

    def test_effective_rewards_finite(self):
        x = torch.logspace(-10, 1, 200, dtype=F64)[:, None].expand(-1, 4)
        prize = self.game.terminal_effective_rewards(x)
        self.assertTrue(bool(torch.isfinite(prize).all()) and bool((prize > 0).all()))


class FDTest(unittest.TestCase):
    def setUp(self):
        self.config = GameConfig.four_player_crra_general()
        self.fd = FDGame.from_game_config(self.config)

    def test_fd_game_and_terminal_cost(self):
        self.assertEqual((self.fd.ruin_penalty, self.fd.ruin_threshold), (M, L))
        game = MiningGame(self.config)
        x = torch.logspace(-9, 1, 300, dtype=F64)
        model = game.terminal_cost(x[:, None].expand(-1, 4).contiguous())
        for i in range(4):
            self.assertLess(float((self.fd.terminal_cost(i, x) - model[:, i]).abs().max()), 1e-13)
            self.assertAlmostEqual(self.fd.terminal_cost_at_zero(i), 1 / (1 - self.config.risk_aversions[i]) + M,
                                   places=13)

    def test_fd_checks(self):
        with self.assertRaises(ValueError):
            replace(self.fd, ruin_penalty=-1.)
        with self.assertRaises(ValueError):
            replace(self.fd, ruin_threshold=0.)
        with self.assertRaises(ValueError):
            replace(self.fd, ruin_penalty=0.)
        with self.assertRaises(ValueError):
            replace(self.fd, terminal='linear')
        # FD identities written before 20261204a have no penalty fields: they load as the game without it
        old = {k: v for k, v in asdict(self.fd).items() if k not in ('ruin_penalty', 'ruin_threshold')}
        self.assertEqual(FDGame(**old).ruin_penalty, 0.)

    def test_closure_below_grid(self):
        grid = FDGrid(math.log(1e-4), math.log(10.), 7, 1)
        ops = Operators(self.fd, grid)
        self.assertEqual(ops.absorbing, [True] * 4)
        plain = replace(self.fd, ruin_penalty=0., ruin_threshold=0.)
        ops0 = Operators(plain, grid)
        at = torch.tensor([.3, 1.7, 4.2], dtype=F64)
        z = torch.tensor([grid.z_min - .5, grid.z_min - 3., grid.z_min - 60.], dtype=F64)
        for i in range(4):
            # continuous at z_min, tends to g(0), and W - g decays like x^(1 - gamma)
            self.assertLess(float((ops.below(i, at, grid.z_min) - at).abs().max()), 1e-13)
            far = ops.below(i, at, grid.z_min - 700.)
            self.assertLess(float((far - self.fd.terminal_cost_at_zero(i)).abs().max()), 1e-12)
            g = self.fd.terminal_cost(i, z.exp())
            ratio = torch.exp((1 - self.config.risk_aversions[i]) * (z - grid.z_min))
            self.assertLess(float((ops.below(i, at, z) - g - (at - ops.g_zmin[i]) * ratio).abs().max()), 1e-13)
            # without the penalty: the closure of 20261203a, g(0) + (W(x_min) - g(0)) (x / x_min)^(1 - gamma)
            g0 = 1 / (1 - self.config.risk_aversions[i])
            self.assertLess(float((ops0.below(i, at, z) - (g0 + (at - g0) * ratio)).abs().max()), 1e-13)

    def test_games_with_and_without_penalty_differ(self):
        plain = replace(self.fd, ruin_penalty=0., ruin_threshold=0.)
        self.assertTrue(same_game(self.fd, self.config))
        self.assertFalse(same_game(plain, self.config))
        self.assertFalse(same_game(replace(self.fd, ruin_penalty=5.), self.config))
        self.assertFalse(same_game(replace(self.fd, ruin_threshold=.1), self.config))
        self.assertNotEqual(game_record(plain), game_record(self.fd))
        self.assertEqual(game_record(self.fd)['ruin_penalty'], M)

    def test_runs_of_the_game_without_penalty_are_another_game(self):
        # load_run_profiles compares asdict(game.config) with the model a run saved
        plain = replace(self.config, ruin_penalty=0., ruin_threshold=0.)
        self.assertNotEqual(asdict(plain), asdict(self.config))


if __name__ == '__main__':
    unittest.main()

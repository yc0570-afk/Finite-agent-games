"""Packages 20261203a/b: the general CRRA game uses the power utility of Li, Reppen and Sircar with gamma in (0, 1);
from 20261203b its initial law is lognormal with mean 1 and sd 0.5. From 20261204a the presets add a low-wealth
penalty (tests/test_crra_ruin_penalty.py); the utility tests here use the presets without it.

Run from the CRRA directory:  python -m unittest tests.test_crra_paper_gamma -v
"""
from dataclasses import replace
import math
from pathlib import Path
import tempfile
import unittest

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.fd_general import FDGame, FDGrid, Operators, SolveOptions, solve
from finite_player_mining.model import GameConfig, MiningGame
from scripts import fp_fd_compare, make_query_states
from scripts.fd_reference import QUERY

F64 = torch.float64
quiet = lambda *args: None


class PresetTest(unittest.TestCase):
    def test_four_player_risk_aversions(self):
        config = GameConfig.four_player_crra_general()
        self.assertEqual(config.risk_aversions, (0.2, 0.4, 0.6, 0.8))
        self.assertEqual(config.costs, (0.2, 0.3, 0.25, 0.65))
        self.assertEqual(fp.game_config('crra', 4), config)

    def test_ten_player_risk_aversions(self):
        config = GameConfig.ten_player_crra_general()
        self.assertEqual(len(config.risk_aversions), 10)
        self.assertAlmostEqual(config.risk_aversions[0], .2, places=15)
        self.assertAlmostEqual(config.risk_aversions[-1], .8, places=15)
        steps = [b - a for a, b in zip(config.risk_aversions, config.risk_aversions[1:])]
        self.assertLess(max(abs(s - .6 / 9) for s in steps), 1e-15)
        self.assertEqual(fp.game_config('crra', 10), config)

    def test_initial_law_mean_one_sd_half(self):
        for config in (GameConfig.four_player_crra_general(), GameConfig.ten_player_crra_general()):
            m, s = config.initial_mean, config.initial_std
            self.assertEqual(config.initial_law, 'lognormal')
            self.assertAlmostEqual(math.exp(m + s * s / 2), 1., places=14)
            self.assertAlmostEqual(math.sqrt((math.exp(s * s) - 1) * math.exp(2 * m + s * s)), .5, places=14)
        x = MiningGame(GameConfig.four_player_crra_general()).sample_initial(200000, torch.Generator().manual_seed(0))
        self.assertTrue(bool((x > 0).all()))
        self.assertLess(abs(float(x.mean()) - 1.), .01)
        self.assertLess(abs(float(x.std()) - .5), .01)

    def test_other_models_unchanged(self):
        self.assertEqual(GameConfig.four_player_participation().risk_aversions, (0.25, 0.5, 0.375, 0.75))
        self.assertEqual(GameConfig.four_player_linear_general().terminal_cost_kind, 'linear')
        self.assertAlmostEqual(GameConfig.ten_player_participation().risk_aversions[-1], .75, places=15)

    def test_general_crra_refuses_gamma_at_or_above_one(self):
        config = GameConfig.four_player_crra_general()
        for gammas in ((0.2, 0.4, 0.6, 1.0), (0.5, 1.0, 1.5, 2.0), (0.2, 0.4, 0.6, 1.2)):
            with self.subTest(gammas=gammas), self.assertRaisesRegex(ValueError, 'below 1'):
                MiningGame(replace(config, risk_aversions=gammas))
        MiningGame(replace(config, risk_aversions=(0.05, 0.4, 0.6, 0.99)))

    def test_capped_benchmark_still_builds(self):
        MiningGame(GameConfig.four_player_crra())        # old capped model, not used by the FP pipeline


def without_penalty(config):
    return replace(config, ruin_penalty=0., ruin_threshold=0.)


class UtilityTest(unittest.TestCase):
    def test_terminal_cost_is_paper_utility_up_to_a_constant(self):
        config = without_penalty(GameConfig.four_player_crra_general())
        game = MiningGame(config)
        x = torch.tensor([[1e-6, .05, .5, 3.], [.2, 1., 1e-3, 40.]], dtype=F64)
        gamma = torch.tensor(config.risk_aversions, dtype=F64)
        paper = x.pow(1 - gamma) / (1 - gamma)                     # U of (3.5), U(0) = 0
        cost = game.terminal_cost(x)
        self.assertLess(float((cost + paper - 1 / (1 - gamma)).abs().max()), 1e-12)
        # derivatives and the prize are the same for both normalizations
        self.assertLess(float((game.terminal_gradient(x) + x.pow(-gamma)).abs().max()), 1e-9)
        r = config.reward
        prize = ((x + r).pow(1 - gamma) - x.pow(1 - gamma)) / (1 - gamma) / x.pow(-gamma)
        self.assertLess(float((game.terminal_effective_rewards(x) - prize).abs().max()), 1e-12)

    def test_finite_utility_at_zero_and_fd_absorbing_closure(self):
        config = without_penalty(GameConfig.four_player_crra_general())
        fd_game = FDGame.from_game_config(config)
        tiny = torch.tensor([1e-300], dtype=F64)
        for i, gamma in enumerate(config.risk_aversions):
            self.assertAlmostEqual(float(fd_game.terminal_cost(i, tiny)[0]), 1 / (1 - gamma), places=12)
        ops = Operators(fd_game, FDGrid(math.log(1e-4), math.log(10.), 7, 1))
        self.assertEqual(ops.absorbing, [True] * 4)


class QueryStatesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.fd = root / 'fd_small'
        game = FDGame.from_game_config(GameConfig.four_player_crra_general())
        solve(game, FDGrid(math.log(1e-4), math.log(10.), 6, 16), SolveOptions(store_steps=16), output=cls.fd,
              log=quiet)
        cls.query = root / 'query.pt'
        make_query_states.main(['--fd', str(cls.fd), '--output', str(cls.query), '--paths', '40',
                                '--substeps', '2', '--threads', '1'])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_file_records_states_and_game(self):
        saved = torch.load(self.query, weights_only=True)
        self.assertEqual(len(saved['states']), QUERY)
        for x in saved['states']:
            self.assertEqual(tuple(x.shape), (40, 4))
            self.assertTrue(bool((x > 0).all()) and bool(torch.isfinite(x).all()))
        self.assertEqual(saved['game']['risk_aversions'], [0.2, 0.4, 0.6, 0.8])
        self.assertEqual(saved['seed'], 2026)
        self.assertEqual(saved['source'], str(self.fd))

    def test_never_overwrites(self):
        with self.assertRaises(FileExistsError):
            make_query_states.main(['--fd', str(self.fd), '--output', str(self.query), '--paths', '4',
                                    '--substeps', '1', '--threads', '1'])

    def test_same_seed_same_states(self):
        other = Path(self.tmp.name) / 'query_again.pt'
        make_query_states.main(['--fd', str(self.fd), '--output', str(other), '--paths', '40', '--substeps', '2',
                                '--threads', '1'])
        a, b = (torch.load(p, weights_only=True)['states'] for p in (self.query, other))
        self.assertTrue(all(torch.equal(x, y) for x, y in zip(a, b)))

    def test_file_records_initial_law(self):
        saved = torch.load(self.query, weights_only=True)
        config = GameConfig.four_player_crra_general()
        self.assertAlmostEqual(saved['initial']['median'], math.exp(config.initial_mean), places=14)
        self.assertAlmostEqual(saved['initial']['log_std'], config.initial_std, places=14)

    def test_compare_refuses_query_states_of_another_initial_law(self):
        saved = torch.load(self.query, weights_only=True)
        for name, law in (('old_law', dict(median=.5, log_std=.75)), ('no_law', None)):
            path = Path(self.tmp.name) / f'{name}.pt'
            torch.save({**{k: v for k, v in saved.items() if k != 'initial'}, **({'initial': law} if law else {})}, path)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'another initial law'):
                fp_fd_compare.main(['--output', str(Path(self.tmp.name) / f'cmp_{name}'), '--fd', str(self.fd),
                                    '--runs', str(self.fd), '--query-states', str(path), '--threads', '1'])

    def test_compare_refuses_query_states_without_this_game(self):
        old = Path(self.tmp.name) / 'old_format.pt'
        saved = torch.load(self.query, weights_only=True)
        torch.save({k: v for k, v in saved.items() if k != 'game'}, old)        # as fd_query_states_p61.pt
        other_game = Path(self.tmp.name) / 'other_game.pt'
        torch.save(dict(saved, game=dict(saved['game'], risk_aversions=[.5, 1., 1.5, 2.])), other_game)
        for path in (old, other_game):
            with self.subTest(path=path.name), self.assertRaisesRegex(ValueError, 'another game'):
                fp_fd_compare.main(['--output', str(Path(self.tmp.name) / f'cmp_{path.stem}'), '--fd', str(self.fd),
                                    '--runs', str(self.fd), '--query-states', str(path), '--threads', '1'])


if __name__ == '__main__':
    unittest.main()

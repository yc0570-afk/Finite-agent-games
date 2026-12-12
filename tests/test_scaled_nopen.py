"""Package 20261209b: the scaled critic on the wealth-one games without the low-wealth penalty.

- The scale s = g'(x) / g'(xbar) of the wealth-one presets: CRRA (lognormal law, median 0.894, M = 0) and CARA
  (Gaussian law N(1, 0.5^2)).
- scripts.fp_fd_compare reads query states of packages 20261203b-20261204a, whose game record has no penalty fields,
  as states of the game without the penalty; it still refuses them for a game with the penalty.
- End to end on a small FD: a scaled run of the four-player game without the penalty, its comparison with the FD
  reference on new-style and old-style query states, and its trajectory figure against that FD.

Run from the CRRA directory:  python -m unittest tests.test_scaled_nopen -v
"""
from dataclasses import replace
import json
import math
from pathlib import Path
import tempfile
import unittest

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.fd_general import FDGame, FDGrid, SolveOptions, solve
from finite_player_mining.model import GameConfig, MiningGame, initial_median, with_ruin_penalty
from scripts import fp_fd_compare, make_query_states
from tests.test_sobolev_fp import _run

DT = torch.float64
PENALTY_FIELDS = ('ruin_penalty', 'ruin_threshold')


def quiet(*args, **kwargs):
    pass


class ScaleTests(unittest.TestCase):
    def test_crra_wealth_one_without_penalty(self):
        config = with_ruin_penalty(GameConfig.four_player_crra_general(), 0., 0.)
        game = MiningGame(config)
        xbar = initial_median(config)
        self.assertAlmostEqual(xbar, 1 / math.sqrt(1.25), places=14)      # lognormal, mean 1, sd 0.5
        x = torch.tensor([[.05, .3, .894427191, 2.], [1., .1, 4., .02]], dtype=DT)
        for i, gamma in enumerate(config.risk_aversions):
            critic = fp.make_critic(game, i, 8, 'scaled').double()
            expected = (x[:, i:i + 1] / xbar) ** (-gamma)
            torch.testing.assert_close(critic.regression_scale(x), expected, rtol=1e-12, atol=0)

    def test_cara_wealth_one(self):
        config = GameConfig.ten_player_participation()
        self.assertEqual((config.initial_law, initial_median(config), config.reference_wealth), ('gaussian', 1., 0.))
        game = MiningGame(config)
        g = torch.Generator().manual_seed(5)
        x = 1 + .5 * torch.randn(16, 10, generator=g, dtype=DT)
        for i in (0, 4, 9):
            critic = fp.make_critic(game, i, 8, 'scaled').double()
            gamma = config.risk_aversions[i]
            torch.testing.assert_close(critic.regression_scale(x), torch.exp(-gamma * (x[:, i:i + 1] - 1)),
                                       rtol=1e-12, atol=0)


class RecordTests(unittest.TestCase):
    def test_recorded_game(self):
        old = dict(costs=[.2, .3, .25, .65], risk_aversions=[.2, .4, .6, .8], block_rate=2., reward=.5, horizon=1.)
        filled = fp_fd_compare.recorded_game(dict(game=old))
        self.assertEqual(filled, dict(old, ruin_penalty=0., ruin_threshold=0.))
        new = dict(old, ruin_penalty=10., ruin_threshold=.2)
        self.assertEqual(fp_fd_compare.recorded_game(dict(game=new)), new)      # a record with the fields: as it is
        self.assertIsNone(fp_fd_compare.recorded_game({}))                       # no record: refused later


class EndToEndTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        base = GameConfig.four_player_crra_general()
        cls.fd = root / 'fd_nopen'
        cls.fd_pen = root / 'fd_pen10'
        grid, opts = FDGrid(math.log(1e-4), math.log(10.), 6, 16), SolveOptions(store_steps=16)
        solve(FDGame.from_game_config(with_ruin_penalty(base, 0., 0.)), grid, opts, output=cls.fd, log=quiet)
        solve(FDGame.from_game_config(base), grid, opts, output=cls.fd_pen, log=quiet)
        cls.query = root / 'query_new.pt'
        make_query_states.main(['--fd', str(cls.fd), '--output', str(cls.query), '--paths', '40', '--substeps', '2',
                                '--threads', '1', '--ruin-penalty', '0', '--ruin-threshold', '0'])
        saved = torch.load(cls.query, weights_only=True)
        assert all(saved['game'][f] == 0. for f in PENALTY_FIELDS)
        cls.query_old = root / 'query_old.pt'                 # as fd_query_states_g0208_m1s05_p61.pt (20261203b)
        torch.save(dict(saved, game={k: v for k, v in saved['game'].items() if k not in PENALTY_FIELDS}),
                   cls.query_old)
        cls.run_dir = root / 'fpg4_crra_g0208_pen0_scaled_smoke'
        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', actor_init='random', monitor_law='initial',
                                           sobolev_beta=.1, ruin_penalty=0., ruin_threshold=0.,
                                           critic_form='scaled'),
                         outer_iterations=2)
        cls.done = _run(config, cls.run_dir)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def compare(self, name, query, fd=None, penalty=('0', '0')):
        out = Path(self.tmp.name) / name
        fp_fd_compare.main(['--output', str(out), '--fd', str(fd or self.fd), '--runs', str(self.run_dir),
                            '--query-states', str(query), '--threads', '1',
                            '--ruin-penalty', penalty[0], '--ruin-threshold', penalty[1]])
        return json.loads((out / 'report.json').read_text())

    def test_run_is_complete_wealth_one_and_scaled(self):
        self.assertEqual(self.done['status'], 'complete')
        loaded, game, profiles, completed = fp.load_run_profiles(self.run_dir)
        self.assertEqual((loaded.critic_form, completed), ('scaled', 2))
        self.assertEqual((game.config.initial_law, game.config.ruin_penalty, game.config.ruin_threshold),
                         ('lognormal', 0., 0.))

    def test_old_query_states_give_the_same_comparison(self):
        new, old = self.compare('cmp_new', self.query), self.compare('cmp_old', self.query_old)
        self.assertEqual(new['game']['ruin_penalty'], 0.)
        run = str(self.run_dir)
        for policy in ('simultaneous_final', 'simultaneous_previous_round', 'simultaneous_last_best_responses'):
            self.assertEqual(new['runs'][run][policy]['actions'], old['runs'][run][policy]['actions'], policy)
        self.assertEqual(new['runs'][run]['every_round'], old['runs'][run]['every_round'])

    def test_old_query_states_are_refused_for_the_penalty_game(self):
        # the FD of the penalty game, its penalty named: the old record (no penalty) is another game
        with self.assertRaisesRegex(ValueError, 'another game'):
            self.compare('cmp_pen', self.query_old, fd=self.fd_pen, penalty=('10', '0.2'))

    def test_a_record_of_another_penalty_is_still_refused(self):
        saved = torch.load(self.query, weights_only=True)
        other = Path(self.tmp.name) / 'query_other_penalty.pt'
        torch.save(dict(saved, game=dict(saved['game'], ruin_penalty=10., ruin_threshold=.2)), other)
        with self.assertRaisesRegex(ValueError, 'another game'):
            self.compare('cmp_other', other)

    def test_trajectory_figure_against_the_fd(self):
        from scripts import plot_actor_trajectories as plot
        out = Path(self.tmp.name) / 'figures'
        plot.main(['--output', str(out), '--runs', str(self.run_dir), '--fd', str(self.fd), '--paths', '20',
                   '--steps', '16'])
        info = json.loads((out / f'{self.run_dir.name}_trajectories.json').read_text())
        self.assertTrue(info['reference'].startswith('FD ('))
        self.assertAlmostEqual(info['reference_wealth'], 1 / math.sqrt(1.25), places=12)
        with self.assertRaisesRegex(ValueError, 'another game'):          # the penalty FD is another game
            plot.main(['--output', str(out), '--runs', str(self.run_dir), '--fd', str(self.fd_pen), '--paths', '20',
                       '--steps', '16'])


if __name__ == '__main__':
    unittest.main()

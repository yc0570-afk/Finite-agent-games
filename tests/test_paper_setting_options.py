"""Package 20261210a: the reward r and the block rate K of the general CRRA game (--reward, --block-rate) and the cap
of the exp actors (--exp-cap), for the four-player games in the setting of Li, Reppen and Sircar (2024) of
della/paper_setting_names.py: K' = 4 x 90 / (1001 x 0.007) blocks per 90 days, r = 3, c' = 18 (the paper's 2e-5 per day in
units of 90 days and 1e4 hashes), initial wealth N(90, 5^2), no low-wealth penalty. Game A: costs 18 x 4, risk
aversions 0.8 x 4; game B: costs 18, 27, 22.5, 58.5, risk aversions 0.2, 0.4, 0.6, 0.8.

- The game: with_crra_parameters, MiningGame, the risk-neutral Tullock efforts.
- The run config: FPConfig fields, checkpoints of earlier packages, the command line, the checkpoint version.
- A smoke run of game B: stopped after one round and resumed, bit for bit the run straight through; another reward
  is another run; its records and profiles.
- The scripts: the FD game of the flags, query states and the FD comparison of the run on a small FD of game B,
  refusals for the game of another reward or block rate, the trajectory figure against that FD.
- The names and flags of della/paper_setting_names.py: never a penalty.

Run from the CRRA directory:  python -m unittest tests.test_paper_setting_options -v
"""
from argparse import Namespace
from dataclasses import asdict, replace
import importlib.util
import io
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.fd_general import FDGame, FDGrid, SolveOptions, solve
from finite_player_mining.model import GameConfig, MiningGame, with_crra_parameters, with_ruin_penalty
from scripts import fp_fd_compare, make_query_states
from scripts.fd_reference import describe, general_game, same_game
from tests.test_initial_wealth import _same
from tests.test_sobolev_fp import _run

HERE = Path(__file__).resolve().parents[1]
DT = torch.float64
K = 4 * 90 / (1001 * .007)


def _names():
    spec = importlib.util.spec_from_file_location('paper_setting_names', HERE / 'della' / 'paper_setting_names.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def quiet(*args, **kwargs):
    pass


def paper_setting_config(game='B', **extra):
    """The smoke config of a paper-setting game (2 rounds), as della/submit_paper_setting.sh passes it."""
    costs, gammas = dict(A=((18.,) * 4, (.8,) * 4), B=((18., 27., 22.5, 58.5), (.2, .4, .6, .8)))[game]
    fields = dict(actor_form='exp', actor_init='random', monitor_law='initial', sobolev_beta=.1, ruin_penalty=0.,
                  ruin_threshold=0., critic_form='scaled', crra_costs=costs, crra_risk_aversions=gammas,
                  crra_reward=3., crra_block_rate=K, exp_cap=500., initial_wealth_mean=90., initial_wealth_std=5.)
    fields.update(extra)
    return replace(fp.FPConfig.smoke('crra', 4, **fields), outer_iterations=2)


class UnitTests(unittest.TestCase):
    def test_units(self):
        names = _names()
        self.assertEqual(names.BLOCK_RATE, K)
        self.assertEqual(repr(K), '51.37719423433709')
        self.assertAlmostEqual(K / 4 / 90, 1 / (1001 * .007), places=15)        # the paper's blocks per miner and day
        self.assertAlmostEqual(names.COST_PER_DAY * names.DAYS * names.EFFORT_UNIT, 18., places=10)
        costs = [float(c) for c in names.GAMES['B'][0]]
        self.assertEqual(costs, [18. * m for m in (1., 1.5, 1.25, 3.25)])
        for c, p in zip(costs, (.2, .3, .25, .65)):                         # the ratios of the preset costs
            self.assertAlmostEqual(c / costs[0], p / .2, places=14)


class GameTests(unittest.TestCase):
    def test_with_crra_parameters(self):
        base = with_ruin_penalty(GameConfig.four_player_crra_general(), 0., 0.)
        self.assertIs(with_crra_parameters(base), base)
        game = with_crra_parameters(base, reward=3, block_rate=K)
        self.assertEqual((game.reward, game.block_rate), (3., K))
        self.assertIsInstance(game.reward, float)
        self.assertEqual(replace(game, reward=base.reward, block_rate=base.block_rate), base)
        self.assertEqual(with_crra_parameters(base, reward=3).block_rate, base.block_rate)      # each alone
        self.assertEqual(with_crra_parameters(base, block_rate=K).reward, base.reward)
        MiningGame(game)
        for bad in (0, -1., float('nan'), float('inf'), True, '3'):
            for name in ('reward', 'block_rate'):
                with self.assertRaises(ValueError, msg=f'{name}={bad!r}'):
                    with_crra_parameters(base, **{name: bad})
        for other in (GameConfig.four_player_crra(), GameConfig.ten_player_participation(),
                      GameConfig.ten_player_linear_general()):
            with self.assertRaises(ValueError):
                with_crra_parameters(other, reward=3.)

    def test_tullock_efforts(self):
        a = fp.tullock_actions(fp.fp_game_config(paper_setting_config('A')))
        torch.testing.assert_close(a, torch.full((4,), K * 3 * 3 / (16 * 18), dtype=DT), rtol=1e-14, atol=0)
        self.assertAlmostEqual(float(a[0]), 1.6055, places=4)
        b = fp.tullock_actions(fp.fp_game_config(paper_setting_config('B')))
        torch.testing.assert_close(b, torch.tensor([2.1312, .9134, 1.5223, 0.], dtype=DT), rtol=0, atol=1e-4)
        self.assertEqual(float(b[3]), 0.)                                  # the expensive miner stays out


class ConfigTests(unittest.TestCase):
    def test_fields_and_records(self):
        config = fp.FPConfig(model='crra', crra_reward=3, crra_block_rate=K, exp_cap=500)
        self.assertEqual((config.crra_reward, config.crra_block_rate, config.exp_cap), (3., K, 500.))
        self.assertIsInstance(config.crra_reward, float)
        self.assertEqual(fp.config_from_checkpoint(fp._plain(asdict(config))), config)
        old = {k: v for k, v in fp._plain(asdict(fp.FPConfig(model='crra'))).items()
               if k not in ('crra_reward', 'crra_block_rate')}            # a config of package 20261209b
        loaded = fp.config_from_checkpoint(old)
        self.assertEqual((loaded.crra_reward, loaded.crra_block_rate), (None, None))
        for bad in (dict(model='linear', crra_reward=3.), dict(model='linear', crra_block_rate=K),
                    dict(crra_reward=0.), dict(crra_reward=-3.), dict(crra_block_rate=float('nan')),
                    dict(crra_block_rate=float('inf')), dict(crra_reward=True)):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(**bad)
        game = fp.fp_game_config(paper_setting_config('B'))
        self.assertEqual((game.reward, game.block_rate, game.costs, game.risk_aversions),
                         (3., K, (18., 27., 22.5, 58.5), (.2, .4, .6, .8)))
        self.assertEqual((game.ruin_penalty, game.ruin_threshold, game.initial_law, game.initial_mean,
                          game.initial_std), (0., 0., 'gaussian', 90., 5.))
        record = fp.model_record(game)
        self.assertEqual((record['reward'], record['block_rate']), (3., K))
        preset = fp.fp_game_config(fp.FPConfig(model='crra'))
        self.assertEqual((preset.reward, preset.block_rate), (.5, 2.))     # unchanged without the options

    def test_command_line(self):
        seen = []
        argv = ['--model', 'crra', '--output', '/tmp/unused', '--mode', 'smoke', '--actor', 'exp']
        with mock.patch.object(fp, 'run_fictitious_play', lambda config, *a, **k: seen.append(config)):
            fp.main(argv + ['--reward', '3', '--block-rate', repr(K), '--exp-cap', '500', '--ruin-penalty', '0',
                            '--ruin-threshold', '0'])
            fp.main(argv)
            with self.assertRaises(ValueError):
                fp.main(['--model', 'linear', '--output', '/tmp/unused', '--mode', 'smoke', '--reward', '3'])
            with self.assertRaises(ValueError):
                fp.main(argv + ['--block-rate', '0'])
        self.assertEqual((seen[0].crra_reward, seen[0].crra_block_rate, seen[0].exp_cap), (3., K, 500.))
        self.assertEqual((seen[1].crra_reward, seen[1].crra_block_rate, seen[1].exp_cap), (None, None, 50.))

    def test_checkpoint_version(self):
        self.assertEqual(fp.CHECKPOINT_VERSION, 17)                 # package 20261211a (16 in 20261210a, 15 in 20261208a)
        self.assertIn(15, fp.READABLE_CHECKPOINTS)
        self.assertIn(12, fp.READABLE_CHECKPOINTS)


class RunAndScriptTests(unittest.TestCase):
    """One smoke run of game B (2 rounds) and a small FD of game B, shared by the tests."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.args = Namespace(costs=(18., 27., 22.5, 58.5), risk_aversions=(.2, .4, .6, .8), reward=3., block_rate=K,
                             ruin_penalty=0., ruin_threshold=0., initial_wealth_mean=90., initial_wealth_std=5.)
        cls.game = general_game(cls.args)
        cls.fd = root / 'fd_paperB_p6'
        solve(FDGame.from_game_config(cls.game), FDGrid(math.log(50.), math.log(230.), 6, 16),
              SolveOptions(store_steps=16), output=cls.fd, log=quiet)
        cls.flags = _names().flags('B')
        cls.query = root / 'query.pt'
        make_query_states.main(['--fd', str(cls.fd), '--output', str(cls.query), '--paths', '40', '--substeps', '2',
                                '--threads', '1', '--blocks', 'poisson'] + cls.flags)
        cls.config = paper_setting_config('B')
        cls.run_dir = root / 'fpg4_crra_paperB_pen0_scaled_smoke'
        _run(cls.config, cls.run_dir, stop_after=1)
        cls.done = _run(cls.config, cls.run_dir, resume=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_resumed_run_is_the_straight_run(self):
        self.assertEqual(self.done['status'], 'complete')
        with tempfile.TemporaryDirectory() as straight:
            _run(self.config, straight)
            a = torch.load(self.run_dir / 'checkpoint.pt', weights_only=True)
            b = torch.load(Path(straight) / 'checkpoint.pt', weights_only=True)
            for key in ('best_responses', 'working', 'critics', 'scores'):
                self.assertTrue(_same(a[key], b[key]), key)
            self.assertEqual(a['version'], 17)                       # package 20261211a (16 in 20261210a)

    def test_another_reward_or_rate_is_another_run(self):
        for other in (replace(self.config, crra_reward=2.), replace(self.config, crra_block_rate=50.),
                      replace(self.config, exp_cap=50.)):
            with self.assertRaises(ValueError):
                _run(other, self.run_dir, resume=True)

    def test_records_and_profiles(self):
        report = json.loads((self.run_dir / 'report.json').read_text())
        game = report['model_config']
        self.assertEqual((game['reward'], game['block_rate'], game['ruin_penalty'], game['ruin_threshold']),
                         (3., K, 0., 0.))
        title = (self.run_dir / 'fp_summary.md').read_text().splitlines()[0]
        self.assertIn('reward 3, block rate 51.3772', title)
        self.assertIn('costs 18/27/22.5/58.5', title)
        self.assertNotIn('low-wealth penalty', title)
        loaded, game, profiles, completed = fp.load_run_profiles(self.run_dir)
        self.assertEqual((loaded, completed), (self.config, 2))
        self.assertEqual((game.config.reward, game.config.block_rate), (3., K))
        x = 90. + 5. * torch.randn(64, 4, generator=torch.Generator().manual_seed(23), dtype=DT)
        effort = profiles['simultaneous_final'](torch.full((64, 1), .5, dtype=DT), x)
        self.assertTrue(torch.isfinite(effort).all() and (effort >= 0).all())

    def test_fd_game_of_the_flags(self):
        fd_game = FDGame.from_game_config(self.game)
        self.assertEqual((fd_game.reward, fd_game.block_rate, fd_game.ruin_penalty), (3., K, 0.))
        self.assertTrue(same_game(fd_game, self.game))
        self.assertTrue(same_game(fd_game, fp.fp_game_config(self.config)))
        for other in (dict(reward=2.), dict(block_rate=2.)):
            self.assertFalse(same_game(fd_game, general_game(Namespace(**{**vars(self.args), **other}))))
        self.assertIn('reward 3, block rate 51.3772', describe(self.game))
        preset = general_game(Namespace(ruin_penalty=0., ruin_threshold=0.))
        self.assertNotIn('reward', describe(preset))                 # the preset's line is unchanged
        saved = torch.load(self.query, weights_only=True)
        self.assertEqual((saved['game']['reward'], saved['game']['block_rate'], saved['game']['ruin_penalty']),
                         (3., K, 0.))
        self.assertEqual(saved['blocks'], 'poisson')

    def compare(self, name, extra=None):
        out = Path(self.tmp.name) / name
        fp_fd_compare.main(['--output', str(out), '--fd', str(self.fd), '--runs', str(self.run_dir), '--query-states',
                            str(self.query), '--threads', '1'] + (extra or self.flags))
        return json.loads((out / 'report.json').read_text())

    def test_fd_comparison(self):
        report = self.compare('cmp')
        self.assertEqual((report['game']['reward'], report['game']['block_rate'], report['game']['ruin_penalty']),
                         (3., K, 0.))
        result = report['runs'][str(self.run_dir)]['simultaneous_final']
        self.assertTrue(math.isfinite(result['actions']['pooled_relative']))
        self.assertEqual(report['query_blocks'], 'poisson')
        text = (Path(self.tmp.name) / 'cmp' / 'report.md').read_text()
        self.assertIn('no low-wealth penalty', text)
        self.assertIn('Reward 3, block rate 51.3772.', text)
        self.assertIn('blocks sampled poisson', text)

    def test_comparison_of_another_game_is_refused(self):
        for i, other in enumerate((['--reward', '2'], ['--block-rate', '2'])):
            flags = list(self.flags)
            k = flags.index(other[0])
            flags[k + 1] = other[1]
            with self.assertRaises(ValueError):
                self.compare(f'cmp_other_{i}', flags)

    def test_trajectory_figure_against_the_fd(self):
        from scripts import plot_actor_trajectories as plot
        out = Path(self.tmp.name) / 'figures'
        plot.main(['--output', str(out), '--runs', str(self.run_dir), '--fd', str(self.fd), '--paths', '20',
                   '--steps', '16'])
        info = json.loads((out / f'{self.run_dir.name}_trajectories.json').read_text())
        self.assertTrue(info['reference'].startswith('FD ('))
        self.assertEqual(info['reference_wealth'], 90.)


class QueryStateTests(unittest.TestCase):
    """The block sampler of scripts.make_query_states on a stand-in FD solution: constant efforts 1 and no costs, so
    that wealth grows by r = 3 a block and the blocks of a path up to t = 15/16 are (sum of wealth gains) / 3."""

    def blocks(self, sampler, substeps):
        from types import SimpleNamespace
        sol = SimpleNamespace(game=SimpleNamespace(n=4, costs=(0.,) * 4, block_rate=K, reward=3., horizon=1.),
                              grid=SimpleNamespace(z_min=math.log(1e-4)))
        with mock.patch.object(make_query_states, 'fd_actions', lambda sol, k, x: torch.ones_like(x)), \
                mock.patch.object(make_query_states, 'forget', lambda sol: None):
            states, below = make_query_states.visited_states(sol, 4000, substeps, 7, dict(law='gaussian', mean=90.,
                                                                                       std=5.), sampler)
        self.assertEqual(below, 0)
        return float((states[15] - states[0]).sum(1).mean() / 3.)

    def test_poisson_blocks_are_unbiased(self):
        expected = K * 15 / 16                                    # 48.2 blocks a path, sd 6.9 / sqrt(4000) = 0.11
        for substeps in (2, 16):
            self.assertAlmostEqual(self.blocks('poisson', substeps), expected, delta=.5)
        # the sampler of earlier packages: at most one block a substep, 1 - exp(-K dt) / (K dt) of the blocks
        for substeps in (2, 16):
            dt = 1 / 16 / substeps
            self.assertAlmostEqual(self.blocks('bernoulli', substeps), expected * -math.expm1(-K * dt) / (K * dt),
                                   delta=.5)
        with self.assertRaises(ValueError):
            self.blocks('other', 2)


class NameTests(unittest.TestCase):
    def test_names_and_flags(self):
        names = _names()
        for game, costs, gammas in (('A', '18,18,18,18', '0.8,0.8,0.8,0.8'),
                                    ('B', '18,27,22.5,58.5', '0.2,0.4,0.6,0.8')):
            flags = names.flags(game)
            self.assertEqual(flags, ['--costs', costs, '--risk-aversions', gammas, '--reward', '3', '--block-rate',
                                     '51.37719423433709', '--initial-wealth-mean', '90', '--initial-wealth-std', '5',
                                     '--ruin-penalty', '0', '--ruin-threshold', '0'])
            parsed = fp.parse_args(['--model', 'crra', '--output', '/tmp/unused'] + flags)
            self.assertEqual((parsed.reward, parsed.block_rate, parsed.ruin_penalty, parsed.ruin_threshold),
                             (3., K, 0., 0.))
            n = names.names('/scratch/x', game)
            self.assertTrue(n['run'].endswith(f'/fpg4_crra_paper{game}_pen0_scaled_eta05_mixed_phys_seed0_v1'))
            self.assertTrue(n['fd'][2].endswith(f'/fd_general_4p_paper{game}_pen0_p61_m128_v1'))
            self.assertTrue(all('pen0' in v for v in [*n['fd'], n['query'], n['compare'], n['run']]))
        out = io.StringIO()
        with mock.patch('sys.stdout', out):
            names.main(['/scratch/x', 'B', 'names'])
            names.main(['/scratch/x', 'B', 'fd'])
        lines = out.getvalue().splitlines()
        fields = lines[0].split()
        self.assertEqual(fields[:3], ['paperB', '50.0', '230.0'])
        self.assertEqual(len(fields), 10)
        self.assertEqual([line.split()[1:5] for line in lines[1:]],
                         [['16', '8', '31', '64'], ['16', '8', '41', '64'], ['32', '16', '61', '128']])
        self.assertTrue(lines[3].split()[5].startswith('fd-'))
        for bad in (['/scratch/x', 'C', 'names'], ['scratch', 'A', 'names'], ['/scratch/x', 'A', 'other']):
            with self.assertRaises(SystemExit):
                names.main(bad)


if __name__ == '__main__':
    unittest.main()

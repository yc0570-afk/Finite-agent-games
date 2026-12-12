"""Package 20261210b: the CARA versions of the paper-setting games (della/paper_setting_names.py, della/submit_paper_setting_cara.sh):
--costs, --risk-aversions (absolute), --reward and --block-rate for the CARA game; four and ten players; games A and B
with the risk aversions of the CRRA miners at wealth 90 (-align) or the CARA presets' (-preset).

- The game: model.with_game_parameters (CARA and general CRRA; with_crra_parameters stays CRRA only), the analytic
  Nash of the eight games.
- The run config: FPConfig, the command line of every game's flags (no penalty flag; the run refuses one).
- A smoke run of four-player B-preset (the stress game): stopped after one round and resumed, bit for bit the run
  straight through; its records; its trajectory figure against the analytic Nash.

Run from the CRRA directory:  python -m unittest tests.test_paper_setting_cara -v
"""
from dataclasses import asdict, replace
import io
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import (GameConfig, MiningGame, is_cara_euler, with_crra_parameters,
                                        with_game_parameters)
from tests.test_initial_wealth import _same
from tests.test_paper_setting_options import _names
from tests.test_sobolev_fp import _run

DT = torch.float64
K4, K10 = 4 * 90 / (1001 * .007), 10 * 90 / (1001 * .007)
GAMES = ('A-align', 'A-preset', 'B-align', 'B-preset')
MAIN = ['--outer-damping', '0.5', '--outer-iterations', '60', '--seed', '0',             # as della/run_damped.sh
        '--actor', 'exp', '--actor-latent-weight', '0.03', '--exp-near-zero', 'one_sided', '--actor-init', 'random',
        '--sobolev-beta', '0.1', '--sobolev-coordinates', 'physical', '--monitor-law', 'initial', '--critic-form',
        'scaled']


def parsed(players, game, mode='smoke'):
    """The FPConfig that fictitious_play.main makes from the flags della/submit_paper_setting_cara.sh passes."""
    seen = []
    with mock.patch.object(fp, 'run_fictitious_play', lambda config, *a, **k: seen.append(config)):
        fp.main(['--model', 'cara', '--players', str(players), '--output', '/tmp/unused', '--mode', mode] + MAIN
                + _names().cara_flags(players, game))
    return seen[0]


class GameTests(unittest.TestCase):
    def test_with_game_parameters(self):
        for base in (GameConfig.four_player_participation(), GameConfig.ten_player_participation()):
            n = len(base.costs)
            self.assertTrue(is_cara_euler(base))
            self.assertIs(with_game_parameters(base), base)
            game = with_game_parameters(base, costs=(18,) * n, risk_aversions=(3.,) * n, reward=3, block_rate=K4)
            self.assertEqual((game.costs, game.risk_aversions, game.reward, game.block_rate),
                             ((18.,) * n, (3.,) * n, 3., K4))                  # CARA: any positive risk aversion
            MiningGame(game)
            for bad in (dict(risk_aversions=(0.,) * n), dict(risk_aversions=(-1.,) * n), dict(costs=(18,) * (n - 1)),
                        dict(reward=0.), dict(block_rate=float('nan')), dict(risk_aversions=(True,) * n)):
                with self.assertRaises(ValueError, msg=str(bad)):
                    with_game_parameters(base, **bad)
            with self.assertRaises(ValueError):                  # the FD scripts' function: general CRRA only
                with_crra_parameters(base, reward=3.)
        crra = GameConfig.four_player_crra_general()
        self.assertEqual(with_game_parameters(crra, reward=3.), with_crra_parameters(crra, reward=3.))
        with self.assertRaises(ValueError):                      # CRRA risk aversions stay in (0, 1)
            with_game_parameters(crra, risk_aversions=(.5, .5, .5, 1.5))
        for other in (GameConfig.ten_player_linear_general(), GameConfig.four_player_crra(),
                      GameConfig.double_exponential()):
            self.assertFalse(is_cara_euler(other))
            with self.assertRaises(ValueError):
                with_game_parameters(other, reward=3.)

    def test_analytic_nash(self):
        expected = {(4, 'A-align'): [1.5843] * 4, (4, 'A-preset'): [1.4794, .7865, 1.1470, 0.],
                    (4, 'B-align'): [2.1252, .9079, 1.5025, 0.], (4, 'B-preset'): [1.4873, .2540, .9347, 0.],
                    (10, 'A-align'): [1.9012] * 10,
                    (10, 'A-preset'): [3.1822, 2.6373, 2.0705, 1.4825, .8741, .2461, 0., 0., 0., 0.],
                    (10, 'B-align'): [4.1846, 3.5359, 2.8858, 2.2343, 1.5813, .9269, .2711, 0., 0., 0.],
                    (10, 'B-preset'): [3.5512, 2.7762, 1.9342, 1.0229, .0403, 0., 0., 0., 0., 0.]}
        for (players, game), nash in expected.items():
            config = fp.fp_game_config(parsed(players, game))
            got = fp.analytic_nash(MiningGame(config))
            torch.testing.assert_close(got, torch.tensor(nash, dtype=DT), rtol=0, atol=1e-4,
                                       msg=f'{players} {game}')
        # A-align: the Tullock effort times the certainty-equivalent prize factor (1 - e^{-gamma r}) / (gamma r)
        config = fp.fp_game_config(parsed(4, 'A-align'))
        gr = .8 / 90 * 3
        torch.testing.assert_close(fp.analytic_nash(MiningGame(config)),
                                   fp.tullock_actions(config) * -math.expm1(-gr) / gr, rtol=1e-12, atol=0)


class ConfigTests(unittest.TestCase):
    def test_fields(self):
        config = fp.FPConfig(model='cara', players=4, crra_costs=(18,) * 4, crra_risk_aversions=(2.,) * 4,
                             crra_reward=3, crra_block_rate=K4)
        self.assertEqual((config.crra_costs, config.crra_risk_aversions, config.crra_reward, config.crra_block_rate),
                         ((18.,) * 4, (2.,) * 4, 3., K4))
        self.assertEqual(fp.config_from_checkpoint(fp._plain(asdict(config))), config)
        with self.assertRaises(ValueError):                      # relative risk aversions of CRRA: below 1
            fp.FPConfig(model='crra', players=4, crra_risk_aversions=(2.,) * 4)
        for bad in (dict(model='linear', crra_costs=(18.,) * 4), dict(model='cara', crra_risk_aversions=(0.,) * 4),
                    dict(model='cara', ruin_penalty=0., ruin_threshold=0.)):   # CARA has no penalty, not even 0
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(players=4, **bad)

    def test_flags_of_every_game(self):
        names = _names()
        presets = {4: GameConfig.four_player_participation().risk_aversions,
                   10: GameConfig.ten_player_participation().risk_aversions}
        for players, rate in ((4, K4), (10, K10)):
            self.assertEqual(names.block_rate(players), rate)
            for game in GAMES:
                flags = names.cara_flags(players, game)
                self.assertFalse(any(f.startswith('--ruin') for f in flags))
                config = parsed(players, game, 'formal')
                g = fp.fp_game_config(config)
                costs = (18.,) * players if game.startswith('A') else (
                    (18., 27., 22.5, 58.5) if players == 4 else tuple(float(18 + i) for i in range(10)))
                if game.endswith('align'):
                    crra = (.8,) * players if game.startswith('A') else (           # B: the CRRA presets
                        GameConfig.four_player_crra_general() if players == 4
                        else GameConfig.ten_player_crra_general()).risk_aversions
                    gammas = tuple(v / 90 for v in crra)
                else:
                    gammas = presets[players]
                self.assertEqual((g.costs, g.risk_aversions, g.reward, g.block_rate), (costs, gammas, 3., rate))
                self.assertEqual((g.terminal_cost_kind, g.initial_law, g.initial_mean, g.initial_std,
                                  g.reference_wealth, g.ruin_penalty), ('cara', 'gaussian', 90., 5., 90., 0.))
                self.assertEqual((config.critic_form, config.outer_iterations, config.players), ('scaled', 60, players))
                self.assertTrue(names.cara_run('/scratch/x', players, game).endswith(
                    f"/fpp{players}_cara_paper{game[0]}_g{game.split('-')[1]}_scaled_eta05_mixed_seed0_v1"))
        out = io.StringIO()
        with mock.patch('sys.stdout', out):
            names.main(['/scratch/x', 'cara', '10', 'B-preset', 'run'])
            names.main(['/scratch/x', 'cara', '4', 'A-align', 'flags'])
        lines = out.getvalue().splitlines()
        self.assertTrue(lines[0].endswith('/fpp10_cara_paperB_gpreset_scaled_eta05_mixed_seed0_v1'))
        self.assertEqual(lines[1].split(), names.cara_flags(4, 'A-align'))
        for bad in (['/scratch/x', 'cara', '5', 'A-align', 'run'], ['/scratch/x', 'cara', '4', 'C-align', 'run'],
                    ['/scratch/x', 'cara', '4', 'A-align', 'names'], ['scratch', 'cara', '4', 'A-align', 'run']):
            with self.assertRaises(SystemExit):
                names.main(bad)


class RunTests(unittest.TestCase):
    """A smoke run of four-player B-preset (2 rounds), stopped after one round and resumed."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.config = replace(parsed(4, 'B-preset'), outer_iterations=2)
        cls.run_dir = Path(cls.tmp.name) / 'fpp4_cara_paperB_gpreset_scaled_smoke'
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
        with self.assertRaises(ValueError):                        # another block rate is another run
            _run(replace(self.config, crra_block_rate=2.), self.run_dir, resume=True)

    def test_records(self):
        report = json.loads((self.run_dir / 'report.json').read_text())
        game = report['model_config']
        self.assertEqual((game['costs'], game['risk_aversions'], game['reward'], game['block_rate']),
                         ([18., 27., 22.5, 58.5], [.25, .5, .375, .75], 3., K4))
        torch.testing.assert_close(torch.tensor(report['analytic_nash'], dtype=DT),
                                   torch.tensor([1.4873, .2540, .9347, 0.], dtype=DT), rtol=0, atol=1e-4)
        title = (self.run_dir / 'fp_summary.md').read_text().splitlines()[0]
        for text in ('(cara, 4 players', 'initial wealth N(90, 5^2)', 'scaled critics', 'costs 18/27/22.5/58.5',
                     'risk aversions 0.25/0.5/0.375/0.75', 'reward 3, block rate 51.3772'):
            self.assertIn(text, title)
        loaded, g, profiles, completed = fp.load_run_profiles(self.run_dir)
        self.assertEqual((loaded, completed, g.config.block_rate), (self.config, 2, K4))

    def test_trajectory_figure_against_the_analytic_nash(self):
        from scripts import plot_actor_trajectories as plot
        out = Path(self.tmp.name) / 'figures'
        plot.main(['--output', str(out), '--runs', str(self.run_dir), '--paths', '20', '--steps', '16'])
        info = json.loads((out / f'{self.run_dir.name}_trajectories.json').read_text())
        self.assertEqual(info['reference'], 'analytic Nash')
        self.assertEqual(info['reference_wealth'], 90.)


if __name__ == '__main__':
    unittest.main()

"""Package 20261204b: the low-wealth penalty M ((L - x)_+ / L)^4 of the general CRRA game as options
(--ruin-penalty M --ruin-threshold L) of the fictitious-play runs, the FD solver, the query states and the FD
comparison, and the names of the FD runs and query states of each (M, L) (della/penalty_names.py).

Run from the CRRA directory:  python -m unittest tests.test_ruin_options -v
"""
from argparse import Namespace
from dataclasses import asdict, replace
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stdout

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.fd_general import FDGame
from finite_player_mining.model import GameConfig, MiningGame, with_ruin_penalty
from scripts import summarize_runs
from scripts.fd_reference import general_game, same_game
from tests.test_sobolev_fp import _run

F64 = torch.float64
HERE = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('penalty_names', HERE / 'della' / 'penalty_names.py')
names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(names)


class ConfigTests(unittest.TestCase):
    def test_default_is_the_preset(self):
        for players in (4, 10):
            config = fp.FPConfig(model='crra', players=players)
            self.assertEqual((config.ruin_penalty, config.ruin_threshold), (None, None))
            self.assertEqual(fp.fp_game_config(config), fp.game_config('crra', players))
            self.assertEqual((fp.fp_game_config(config).ruin_penalty, fp.fp_game_config(config).ruin_threshold),
                             (10., .2))
        for model in ('cara', 'linear'):
            self.assertEqual(fp.fp_game_config(fp.FPConfig(model=model, players=10)), fp.game_config(model, 10))

    def test_options_set_the_game(self):
        for players in (4, 10):
            config = fp.FPConfig(model='crra', players=players, ruin_penalty=10, ruin_threshold=.3)
            self.assertEqual((config.ruin_penalty, config.ruin_threshold), (10., .3))
            self.assertIsInstance(config.ruin_penalty, float)
            game = fp.fp_game_config(config)
            self.assertEqual(game, replace(fp.game_config('crra', players), ruin_penalty=10., ruin_threshold=.3))
            MiningGame(game)
        none = fp.fp_game_config(fp.FPConfig(model='crra', ruin_penalty=0, ruin_threshold=0))
        self.assertEqual((none.ruin_penalty, none.ruin_threshold), (0., 0.))
        MiningGame(none)

    def test_bad_values_are_refused(self):
        for bad in (dict(ruin_penalty=10.), dict(ruin_threshold=.3), dict(ruin_penalty=10., ruin_threshold=0.),
                    dict(ruin_penalty=0., ruin_threshold=.3), dict(ruin_penalty=-1., ruin_threshold=.3),
                    dict(ruin_penalty=float('nan'), ruin_threshold=.3), dict(ruin_penalty=10., ruin_threshold=float('inf')),
                    dict(ruin_penalty=True, ruin_threshold=.3), dict(ruin_penalty='10', ruin_threshold=.3)):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(model='crra', **bad)
        for model in ('cara', 'linear'):
            with self.assertRaises(ValueError):
                fp.FPConfig(model=model, players=10, ruin_penalty=10., ruin_threshold=.3)

    def test_with_ruin_penalty(self):
        config = GameConfig.four_player_crra_general()
        self.assertIs(with_ruin_penalty(config), config)
        self.assertEqual(with_ruin_penalty(config, 20, .25).ruin_threshold, .25)
        for bad in ((10., None), (None, .3), (10., 0.), (-1., .3)):
            with self.assertRaises(ValueError, msg=str(bad)):
                with_ruin_penalty(config, *bad)
        with self.assertRaises(ValueError):
            with_ruin_penalty(GameConfig.four_player_linear_general(), 10., .3)

    def test_terminal_cost_follows_the_threshold(self):
        gammas = torch.tensor([.2, .4, .6, .8], dtype=F64)
        x = torch.tensor([[.05, .15, .25, .29], [.3, .5, 1., 2.]], dtype=F64)
        plain = -torch.expm1((1 - gammas) * x.log()) / (1 - gammas)
        game = MiningGame(fp.fp_game_config(fp.FPConfig(model='crra', ruin_penalty=7., ruin_threshold=.3)))
        expected = plain + 7. * ((.3 - x).clamp_min(0.) / .3).pow(4)
        self.assertTrue(torch.allclose(game.terminal_cost(x), expected, rtol=1e-12, atol=1e-12))
        self.assertTrue(torch.equal(game.terminal_cost(x)[1], plain[1]))           # x >= L: the power utility
        fd = FDGame.from_game_config(game.config)
        for i in range(4):
            self.assertTrue(torch.allclose(fd.terminal_cost(i, x[:, i]), expected[:, i], rtol=1e-12, atol=1e-12))

    def test_checkpoints(self):
        config = fp.FPConfig(model='crra', ruin_penalty=10., ruin_threshold=.3)
        self.assertEqual(fp.config_from_checkpoint(fp._plain(asdict(config))), config)
        old = {k: v for k, v in fp._plain(asdict(fp.FPConfig(model='crra'))).items()
               if k not in ('ruin_penalty', 'ruin_threshold')}         # a config of packages 20261202b-20261204a
        self.assertEqual(fp.config_from_checkpoint(old).ruin_penalty, None)
        self.assertEqual(fp.CHECKPOINT_VERSION, 17)     # package 20261211a (13 in 20261204b, 14 in 04c, 15 in 08a, 16 in 10a)
        self.assertIn(15, fp.READABLE_CHECKPOINTS)
        self.assertIn(13, fp.READABLE_CHECKPOINTS)
        self.assertIn(12, fp.READABLE_CHECKPOINTS)

    def test_command_line(self):
        seen = []
        argv = ['--model', 'crra', '--output', '/tmp/unused', '--mode', 'smoke']
        with mock.patch.object(fp, 'run_fictitious_play', lambda config, *a, **k: seen.append(config)):
            fp.main(argv)
            fp.main(argv + ['--ruin-penalty', '10', '--ruin-threshold', '0.3'])
            for one in (['--ruin-penalty', '10'], ['--ruin-threshold', '0.3']):
                with self.assertRaises(ValueError):
                    fp.main(argv + one)
        self.assertEqual((seen[0].ruin_penalty, seen[0].ruin_threshold), (None, None))
        self.assertEqual((seen[1].ruin_penalty, seen[1].ruin_threshold), (10., .3))


class ScriptGameTests(unittest.TestCase):
    def test_general_game_of_the_fd_scripts(self):
        preset = general_game(Namespace(ruin_penalty=None, ruin_threshold=None))
        self.assertEqual(preset, GameConfig.four_player_crra_general())
        other = general_game(Namespace(ruin_penalty=10., ruin_threshold=.3))
        self.assertEqual((other.ruin_penalty, other.ruin_threshold), (10., .3))
        self.assertTrue(same_game(FDGame.from_game_config(other), other))
        self.assertFalse(same_game(FDGame.from_game_config(other), preset))
        self.assertFalse(same_game(FDGame.from_game_config(preset), other))
        with self.assertRaises(ValueError):
            general_game(Namespace(ruin_penalty=10., ruin_threshold=None))


class NamesTests(unittest.TestCase):
    ROOT = '/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame'

    def test_preset_keeps_the_names_of_package_20261204a(self):
        tag, fd, query = names.names(self.ROOT, 10., .2)
        self.assertEqual(tag, 'pen10')
        self.assertEqual(fd, [f'{self.ROOT}/fd_general_4p_g0208_pen10_{g}_v1' for g in ('p31_m64', 'p41_m64', 'p61_m128')])
        self.assertEqual(query, f'{self.ROOT}/fd_query_states_g0208_m1s05_pen10_p61.pt')

    def test_other_pairs(self):
        self.assertEqual(names.tag(10., .3), 'pen10_L0p3')
        self.assertEqual(names.tag(20., .25), 'pen20_L0p25')
        self.assertEqual(names.tag(2.5, .2), 'pen2p5_L0p2')
        tag, fd, query = names.names(self.ROOT, float('10'), float('0.30'))
        self.assertEqual(fd[2], f'{self.ROOT}/fd_general_4p_g0208_pen10_L0p3_p61_m128_v1')
        self.assertEqual(query, f'{self.ROOT}/fd_query_states_g0208_m1s05_pen10_L0p3_p61.pt')

    def test_command_line(self):
        out = io.StringIO()
        with redirect_stdout(out):
            names.main([self.ROOT, '10', '0.30', 'names'])
        M, L, tag, *rest = out.getvalue().split()
        self.assertEqual((float(M), float(L), tag, len(rest)), (10., .3, 'pen10_L0p3', 4))
        for bad in (['10', '0'], ['0', '0.3'], ['x', '0.3'], ['10', 'nan'], ['10', 'inf'], ['-1', '0.3']):
            with self.assertRaises(SystemExit, msg=str(bad)):
                names.main([self.ROOT, *bad, 'names'])
        with self.assertRaises(SystemExit):
            names.main(['relative/root', '10', '0.3', 'names'])

    def test_fd_rows_and_job_names(self):
        with tempfile.TemporaryDirectory() as root:
            out = io.StringIO()
            with redirect_stdout(out):
                names.main([root, '10', '0.3', 'fd'])
            rows = [line.split() for line in out.getvalue().splitlines()]
            self.assertEqual([r[1:5] for r in rows], [['16', '8', '31', '64'], ['16', '8', '41', '64'],
                                                     ['32', '16', '61', '128']])
            for output, *_, job in rows:
                resolved = str(Path(output).resolve())
                self.assertEqual(job, 'fd-' + hashlib.sha256(resolved.encode()).hexdigest()[:10])
            Path(rows[1][0]).mkdir()
            with redirect_stdout(io.StringIO()):
                names.main([root, '10', '0.3', 'fd'])                   # an empty folder is fine
            (Path(rows[1][0]) / 'identity.json').write_text('{}')
            with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()):
                names.main([root, '10', '0.3', 'fd'])


class RunTests(unittest.TestCase):
    def test_run_records_reads_and_refuses_another_penalty(self):
        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', actor_init='random', monitor_law='initial',
                                           ruin_penalty=10., ruin_threshold=.3), outer_iterations=2)
        with tempfile.TemporaryDirectory() as folder:
            _run(config, folder, stop_after=1)
            report = json.loads((Path(folder) / 'report.json').read_text())
            self.assertEqual((report['model_config']['ruin_penalty'], report['model_config']['ruin_threshold']),
                             (10., .3))
            self.assertEqual((report['config']['ruin_penalty'], report['config']['ruin_threshold']), (10., .3))
            loaded, game, profiles, completed = fp.load_run_profiles(folder)
            self.assertEqual((loaded, game.config.ruin_threshold, completed), (config, .3, 1))
            for other in (replace(config, ruin_penalty=None, ruin_threshold=None),
                          replace(config, ruin_threshold=.25)):
                with self.assertRaises(ValueError):
                    _run(other, folder, resume=True)
            done = _run(config, folder, resume=True)
            self.assertEqual(done['status'], 'complete')
            title = (Path(folder) / 'fp_summary.md').read_text().splitlines()[0]
            self.assertIn('low-wealth penalty M = 10 below L = 0.3', title)
            self.assertEqual(summarize_runs.summarize(folder)['model'], 'crra (penalty M 10 L 0.3)')


if __name__ == '__main__':
    unittest.main()

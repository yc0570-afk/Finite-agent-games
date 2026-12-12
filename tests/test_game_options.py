"""Package 20261204c: the costs and risk aversions of the general CRRA game as options (--costs, --risk-aversions)
of the fictitious-play runs, the FD solver, the query states and the FD comparison; the names of each configuration
(della/game_names.py); the comparison's FD-active pooling and its refusal of incomplete runs.

Run from the CRRA directory:  python -m unittest tests.test_game_options -v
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
from finite_player_mining.model import GameConfig, MiningGame, with_crra_parameters
from scripts import fp_fd_compare, summarize_runs
from scripts.fd_reference import describe, general_game, same_game
from tests.test_sobolev_fp import _run

HERE = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / 'della' / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


names = _load('game_names')
penalty_names = _load('penalty_names')
A_COSTS, A_GAMMAS = (.25, .25, .25, .25), (.5, .5, .5, .5)


class ConfigTests(unittest.TestCase):
    def test_default_is_the_preset(self):
        config = fp.FPConfig(model='crra', players=4)
        self.assertEqual((config.crra_costs, config.crra_risk_aversions), (None, None))
        self.assertEqual(fp.fp_game_config(config), fp.game_config('crra', 4))

    def test_options_set_the_game(self):
        config = fp.FPConfig(model='crra', players=4, crra_costs=[.25] * 4, crra_risk_aversions=[.5] * 4,
                             ruin_penalty=10., ruin_threshold=.2)
        self.assertEqual((config.crra_costs, config.crra_risk_aversions), (A_COSTS, A_GAMMAS))
        game = fp.fp_game_config(config)
        self.assertEqual((game.costs, game.risk_aversions, game.ruin_threshold), (A_COSTS, A_GAMMAS, .2))
        MiningGame(game)
        only_costs = fp.fp_game_config(fp.FPConfig(model='crra', players=4, crra_costs=(.2, .24, .28, .32)))
        self.assertEqual((only_costs.costs, only_costs.risk_aversions), ((.2, .24, .28, .32), (.2, .4, .6, .8)))
        ten = fp.fp_game_config(fp.FPConfig(model='crra', players=10, crra_risk_aversions=[.5] * 10))
        self.assertEqual(ten.risk_aversions, (.5,) * 10)

    def test_bad_values_are_refused(self):
        for bad in (dict(crra_costs=(.2, .3, .25)), dict(crra_costs=(.2, .3, .25, 0.)),
                    dict(crra_costs=(.2, .3, .25, float('nan'))), dict(crra_risk_aversions=(.2, .4, .6, 1.)),
                    dict(crra_risk_aversions=(0., .4, .6, .8)), dict(crra_costs='0.2,0.3,0.25,0.65'),
                    dict(crra_risk_aversions=(.2, .4, .6, True))):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(model='crra', players=4, **bad)
        with self.assertRaises(ValueError):
            fp.FPConfig(model='linear', players=10, crra_costs=[.25] * 10)
        # package 20261210b: the CARA game takes them too (tests/test_paper_setting_options.py)
        self.assertEqual(fp.FPConfig(model='cara', players=10, crra_costs=[.25] * 10).crra_costs, (.25,) * 10)

    def test_with_crra_parameters(self):
        config = GameConfig.four_player_crra_general()
        self.assertIs(with_crra_parameters(config), config)
        self.assertEqual(with_crra_parameters(config, risk_aversions=A_GAMMAS).risk_aversions, A_GAMMAS)
        for bad in (dict(costs=(.2, .3)), dict(risk_aversions=(.5, .5, .5, 1.5)), dict(costs=(-1., .3, .25, .65))):
            with self.assertRaises(ValueError, msg=str(bad)):
                with_crra_parameters(config, **bad)
        with self.assertRaises(ValueError):
            with_crra_parameters(GameConfig.four_player_linear_general(), costs=A_COSTS)

    def test_checkpoints_and_command_line(self):
        config = fp.FPConfig(model='crra', players=4, crra_costs=A_COSTS, crra_risk_aversions=A_GAMMAS)
        self.assertEqual(fp.config_from_checkpoint(fp._plain(asdict(config))), config)
        old = {k: v for k, v in fp._plain(asdict(fp.FPConfig(model='crra'))).items()
               if k not in ('crra_costs', 'crra_risk_aversions')}        # a config of package 20261204b
        self.assertEqual(fp.config_from_checkpoint(old).crra_costs, None)
        self.assertEqual(fp.CHECKPOINT_VERSION, 17)                 # package 20261211a
        self.assertIn(15, fp.READABLE_CHECKPOINTS)
        self.assertIn(14, fp.READABLE_CHECKPOINTS)
        self.assertIn(13, fp.READABLE_CHECKPOINTS)
        seen = []
        argv = ['--model', 'crra', '--output', '/tmp/unused', '--mode', 'smoke']
        with mock.patch.object(fp, 'run_fictitious_play', lambda config, *a, **k: seen.append(config)):
            fp.main(argv + ['--costs', '0.25,0.25,0.25,0.25', '--risk-aversions', '0.5,0.5,0.5,0.5'])
            with self.assertRaises(SystemExit):
                with mock.patch('sys.stderr', io.StringIO()):
                    fp.main(argv + ['--costs', '0.25,x,0.25,0.25'])
            with self.assertRaises(ValueError):
                fp.main(argv + ['--risk-aversions', '0.5,0.5,0.5'])
        self.assertEqual((seen[0].crra_costs, seen[0].crra_risk_aversions), (A_COSTS, A_GAMMAS))


class ScriptTests(unittest.TestCase):
    def test_general_game_and_describe(self):
        args = Namespace(ruin_penalty=None, ruin_threshold=None, costs=A_COSTS, risk_aversions=A_GAMMAS)
        game = general_game(args)
        self.assertEqual((game.costs, game.risk_aversions), (A_COSTS, A_GAMMAS))
        self.assertTrue(same_game(FDGame.from_game_config(game), game))
        self.assertFalse(same_game(FDGame.from_game_config(game), GameConfig.four_player_crra_general()))
        self.assertEqual(describe(game), 'costs 0.25/0.25/0.25/0.25, risk aversions 0.5/0.5/0.5/0.5, low-wealth '
                                         'penalty M = 10 below L = 0.2')
        preset = general_game(Namespace(ruin_penalty=None, ruin_threshold=None))     # 20261204b argument sets
        self.assertEqual(preset, GameConfig.four_player_crra_general())

    def test_active_pooling(self):
        row = dict(rms=[.03, .02, .03, .0015], ref_rms=[1., .44, .49, .0021], relative=[.03, .045, .06, None],
                   pooled_relative=.036)
        with mock.patch.object(fp_fd_compare, 'ACTIVE', [0, 1, 2]):
            out = fp_fd_compare._with_pooled(dict(row))
        self.assertAlmostEqual(out['pooled_relative_active'], out['pooled_relative_players_1_3'])
        with mock.patch.object(fp_fd_compare, 'ACTIVE', [0, 3]):
            out = fp_fd_compare._with_pooled(dict(row))
        self.assertAlmostEqual(out['pooled_relative_active'], ((.03 ** 2 + .0015 ** 2) / (1 + .0021 ** 2)) ** .5)
        with mock.patch.object(fp_fd_compare, 'ACTIVE', []):
            self.assertNotIn('pooled_relative_active', fp_fd_compare._with_pooled(dict(row)))


class NamesTests(unittest.TestCase):
    ROOT = '/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame'

    def _names(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            names.main([self.ROOT, *args])
        return out.getvalue().split()

    def test_preset_matches_package_20261204b(self):
        fields = self._names('10', '0.2', 'preset', 'preset', 'names')
        t, fd, query = penalty_names.names(self.ROOT, 10., .2)
        self.assertEqual(fields[4], 'g0208_pen10')
        self.assertEqual(fields[5:9], fd + [query])
        self.assertEqual(fields[9], f'{self.ROOT}/fp_fd_compare_crra_g0208_m1s05_pen10_v1')
        same = self._names('10', '0.2', '0.2,0.3,0.25,0.65', '0.2,0.4,0.6,0.8', 'names')
        self.assertEqual(fields, same)

    def test_configuration_names(self):
        fields = self._names('10', '0.2', '0.25,0.25,0.25,0.25', '0.5,0.5,0.5,0.5', 'names')
        game = 'g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25'
        self.assertEqual(fields[2:5], ['0.25,0.25,0.25,0.25', '0.5,0.5,0.5,0.5', f'{game}_pen10'])
        self.assertEqual(fields[7], f'{self.ROOT}/fd_general_4p_{game}_pen10_p61_m128_v1')
        self.assertEqual(fields[8], f'{self.ROOT}/fd_query_states_{game}_m1s05_pen10_p61.pt')
        self.assertEqual(fields[10], f'{self.ROOT}/fpg4_crra_{game}_pen10_eta05_mixed_phys_seed0_v1')
        for bad in (['10', '0.2', '0.25,0.25,0.25', 'preset'], ['10', '0.2', 'preset', '0.5,0.5,0.5,1'],
                    ['10', '0.2', '0.25,0,0.25,0.25', 'preset'], ['10', '0.2', 'preset', 'a,b,c,d']):
            with self.assertRaises(SystemExit, msg=str(bad)), redirect_stdout(io.StringIO()):
                names.main([self.ROOT, *bad, 'names'])

    def test_job_names_and_fd_rows(self):
        out = io.StringIO()
        with redirect_stdout(out):
            names.main(['job', 'fdq', '/tmp/some/q.pt'])
        self.assertEqual(out.getvalue().strip(),
                         'fdq-' + hashlib.sha256(str(Path('/tmp/some/q.pt').resolve()).encode()).hexdigest()[:10])
        with tempfile.TemporaryDirectory() as root:
            out = io.StringIO()
            with redirect_stdout(out):
                names.main([root, '10', '0.2', '0.25,0.25,0.25,0.25', '0.5,0.5,0.5,0.5', 'fd'])
            rows = [line.split() for line in out.getvalue().splitlines()]
            self.assertEqual([r[1:5] for r in rows], [['16', '8', '31', '64'], ['16', '8', '41', '64'],
                                                     ['32', '16', '61', '128']])
            Path(rows[0][0]).mkdir()
            (Path(rows[0][0]) / 'state.pt').write_text('x')
            with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()):
                names.main([root, '10', '0.2', '0.25,0.25,0.25,0.25', '0.5,0.5,0.5,0.5', 'fd'])


class RunTests(unittest.TestCase):
    def test_run_records_and_refuses_other_parameters(self):
        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', actor_init='random', monitor_law='initial',
                                           crra_costs=A_COSTS, crra_risk_aversions=A_GAMMAS), outer_iterations=2)
        with tempfile.TemporaryDirectory() as folder:
            _run(config, folder, stop_after=1)
            report = json.loads((Path(folder) / 'report.json').read_text())
            self.assertEqual((report['model_config']['costs'], report['model_config']['risk_aversions']),
                             (list(A_COSTS), list(A_GAMMAS)))
            loaded, game, profiles, completed = fp.load_run_profiles(folder)
            self.assertEqual((loaded, game.config.costs, completed), (config, A_COSTS, 1))
            for other in (replace(config, crra_costs=None), replace(config, crra_risk_aversions=(.5, .5, .5, .6))):
                with self.assertRaises(ValueError):
                    _run(other, folder, resume=True)
            done = _run(config, folder, resume=True)
            self.assertEqual(done['status'], 'complete')
            title = (Path(folder) / 'fp_summary.md').read_text().splitlines()[0]
            self.assertIn('costs 0.25/0.25/0.25/0.25, risk aversions 0.5/0.5/0.5/0.5', title)
            self.assertIn('costs 0.25/0.25/0.25/0.25', summarize_runs.summarize(folder)['model'])

    def test_preset_run_labels_are_unchanged(self):
        config = replace(fp.FPConfig.smoke('crra', 4, actor_form='exp', actor_init='random', monitor_law='initial'),
                         outer_iterations=1)
        with tempfile.TemporaryDirectory() as folder:
            _run(config, folder)
            self.assertEqual(summarize_runs.summarize(folder)['model'], 'crra (penalty M 10 L 0.2)')   # as in 20261204b
            self.assertNotIn('risk aversions', (Path(folder) / 'fp_summary.md').read_text().splitlines()[0])


if __name__ == '__main__':
    unittest.main()

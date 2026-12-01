"""Package FiniteAgentGames-Clean-DampedFP-PlayerCoords-20261129b: the Sobolev term of player i's critic in player
i's coordinates (--sobolev-coordinates physical,physical,physical,log)."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import MiningGame
from finite_player_mining.training import fit_critics
from tests.test_sobolev_fp import STATE_KEYS, _equal, _load, _run, _strip

MIXED = 'physical,physical,physical,log'


class SettingsTests(unittest.TestCase):
    def test_configuration(self):
        self.assertEqual(fp.FPConfig(model='crra', sobolev_coordinates=MIXED).sobolev_coordinates, MIXED)
        spaced = fp.FPConfig(model='crra', sobolev_coordinates=' physical, physical ,physical,log')
        self.assertEqual(spaced.sobolev_coordinates, MIXED)
        # Equal entries are stored as one entry: the configuration (and checkpoint) of package 20261129a.
        self.assertEqual(fp.FPConfig(model='crra', sobolev_coordinates='log,log,log,log').sobolev_coordinates, 'log')
        self.assertEqual(fp.FPConfig(sobolev_coordinates='physical,physical,physical,physical').sobolev_coordinates,
                         'physical')
        ten = ','.join(['physical'] * 5 + ['log'] * 5)
        self.assertEqual(fp.FPConfig(model='crra', players=10, sobolev_coordinates=ten).sobolev_coordinates, ten)
        self.assertEqual(replace(fp.FPConfig(model='crra', sobolev_coordinates=MIXED), seed=3).sobolev_coordinates,
                         MIXED)
        for bad in (dict(model='crra', sobolev_coordinates='physical,log'),
                    dict(model='crra', players=10, sobolev_coordinates=MIXED),
                    dict(model='crra', sobolev_coordinates='physical,physical,physical,z'),
                    dict(model='cara', sobolev_coordinates=MIXED), dict(model='linear', sobolev_coordinates=MIXED),
                    dict(model='crra', sobolev_coordinates=''), dict(model='crra', sobolev_coordinates=None)):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(**bad)

    def test_forms_and_labels(self):
        config = fp.FPConfig(model='crra', sobolev_beta=.025, sobolev_coordinates=MIXED)
        self.assertEqual([fp._sobolev_form(config, i) for i in range(4)], ['residual'] * 3 + ['residual_log'])
        uniform = fp.FPConfig(model='crra', sobolev_beta=.025, sobolev_coordinates='log')
        self.assertEqual([fp._sobolev_form(uniform, i) for i in range(4)], ['residual_log'] * 4)
        self.assertEqual(fp._sobolev_form(fp.FPConfig(sobolev_beta=.025), 2), 'residual')
        self.assertEqual(fp.coordinates_label(MIXED), 'P1-P3 physical, P4 log')
        self.assertEqual(fp.coordinates_label('log,physical,physical,log'), 'P1 log, P2-P3 physical, P4 log')
        self.assertIsNone(fp.coordinates_label('log'))
        self.assertIsNone(fp.coordinates_label('physical'))
        self.assertIn('in per-player coordinates (P1-P3 physical, P4 log', fp.critic_loss_description(config))
        self.assertIn('in log-wealth coordinates', fp.critic_loss_description(uniform))

    def test_command_line(self):
        argv = ['--model', 'crra', '--output', '/tmp/x', '--sobolev-beta', '0.025', '--sobolev-coordinates', MIXED,
                '--score-validation-games', '2048', '--score-refresh-games', '8192']
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv)
        config = run.call_args.args[0]
        self.assertEqual((config.sobolev_coordinates, config.score_validation_games), (MIXED, 2048))
        with self.assertRaises(SystemExit), mock.patch('sys.stderr'):
            fp.parse_args(['--model', 'crra', '--output', '/tmp/x', '--sobolev-coordinates', 'physical,polar'])
        with self.assertRaises(ValueError), mock.patch.object(fp, 'run_fictitious_play'):
            fp.main(['--model', 'crra', '--output', '/tmp/x', '--sobolev-coordinates', 'physical,log'])


class FitTests(unittest.TestCase):
    def setUp(self):
        self.game = MiningGame(fp.game_config('crra', 4))
        self.config = fp.FPConfig.smoke('crra', 4, sobolev_beta=.025)
        state = fp._State(self.game, self.config)
        self.profile = fp._profile(fp._frozen(state.working))
        self.critics = state.critics
        self.network = state.scores[0].network

    def _fit(self, critics, form, seed=5):
        critics = deepcopy(critics)
        optimizers = [torch.optim.Adam(c.parameters(), lr=self.config.critic_lr) for c in critics]
        fit_critics(self.game, self.profile, critics, optimizers, 3, 32, self.config.steps,
                    torch.Generator().manual_seed(seed), sobolev_weight=.025, score=self.network,
                    microbatch_size=16, sobolev_form=form)
        return critics

    def test_one_form_per_critic_equals_separate_fits_on_the_same_games(self):
        forms = ('residual', 'residual', 'residual', 'residual_log')
        joint = self._fit(self.critics, forms)
        for i, form in enumerate(forms):
            alone = self._fit([self.critics[i]], form)[0]
            self.assertTrue(_equal(alone.state_dict(), joint[i].state_dict()), i)
        # The two forms really differ, and a list of equal forms is the single form, bitwise.
        self.assertFalse(_equal(self._fit([self.critics[3]], 'residual')[0].state_dict(), joint[3].state_dict()))
        same = self._fit(self.critics, ('residual_log',) * 4)
        single = self._fit(self.critics, 'residual_log')
        self.assertTrue(all(_equal(a.state_dict(), b.state_dict()) for a, b in zip(same, single)))
        for bad in (('residual',) * 3, ('residual', 'residual', 'residual', 'polar')):
            with self.assertRaises(ValueError):
                self._fit(self.critics, bad)

    def test_critic_fit_passes_one_form_per_player(self):
        config = replace(self.config, sobolev_coordinates=MIXED)
        self.assertEqual(fp._critic_sobolev_forms(config, self.critics), ('residual',) * 3 + ('residual_log',))
        self.assertEqual(fp._critic_sobolev_forms(config, [self.critics[3]]), 'residual_log')
        self.assertEqual(fp._critic_sobolev_forms(config, self.critics[:3]), 'residual')
        self.assertEqual(fp._critic_sobolev_forms(replace(self.config, sobolev_coordinates='log'), self.critics),
                         'residual_log')


class RunTests(unittest.TestCase):
    def test_mixed_coordinates_run_with_workers_and_resume(self):
        config = replace(fp.FPConfig.smoke('crra', 4, sobolev_beta=.025, sobolev_coordinates=MIXED,
                                           score_validation_games=8, score_validation_every=1),
                         outer_iterations=3)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            whole = _run(config, a)
            _run(config, b, workers=2, stop_after=1)
            resumed = _run(config, b, resume=True, workers=3)
            for key in STATE_KEYS:
                self.assertTrue(_equal(_load(a)[key], _load(b)[key]), key)
            self.assertEqual(_strip(whole['history']), _strip(resumed['history']))
            self.assertEqual(_strip(whole['final_probes']), _strip(resumed['final_probes']))
            self.assertEqual(_load(a)['version'], fp.CHECKPOINT_VERSION)
            self.assertIn('per-player coordinates (P1-P3 physical, P4 log', whole['critic_loss'])
            title = (Path(a) / 'fp_summary.md').read_text().splitlines()[0]
            self.assertIn('Sobolev critic beta = 0.025, coordinates P1-P3 physical, P4 log, validated score', title)
            from scripts.summarize_runs import summarize
            self.assertIn('coordinates physical/physical/physical/log', summarize(a)['sobolev_variant'])
            for other in ('log', 'physical', 'log,physical,physical,physical'):
                with self.assertRaises(ValueError, msg=other):
                    _run(replace(config, sobolev_coordinates=other), b, resume=True)

    def test_each_player_gets_its_own_form(self):
        calls = []
        original = fp.fit_critics

        def spy(*args, **kwargs):
            calls.append(([c.player for c in args[2]], kwargs.get('sobolev_form')))
            return original(*args, **kwargs)

        config = replace(fp.FPConfig.smoke('crra', 4, sobolev_beta=.025, sobolev_coordinates=MIXED),
                         outer_iterations=2)
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(fp, 'fit_critics', side_effect=spy):
            _run(config, folder)
        training = [(players, form) for players, form in calls if form is not None]
        self.assertIn(([0, 1, 2, 3], ('residual', 'residual', 'residual', 'residual_log')), training)
        singles = [(players[0], form) for players, form in training if len(players) == 1]
        self.assertEqual({p for p, _ in singles}, {0, 1, 2, 3})
        self.assertEqual({form for p, form in singles if p < 3}, {'residual'})
        self.assertEqual({form for p, form in singles if p == 3}, {'residual_log'})


class ReportTests(unittest.TestCase):
    def test_fd_report_label(self):
        from scripts import fp_fd_compare
        row = dict(rms=[.03, .02, .03, .0015], ref_rms=[1., .44, .49, .0021], relative=[.03, .045, .06, None],
                   pooled_relative=.036, pooled_relative_players_1_3=.03)
        report = dict(finest='/fd/p61', query_states='/q.pt', states=4, low_states=1, fd_convergence={},
                      runs={'/runs/m': dict(completed_rounds=40, status='complete', outer_damping=.5,
                                            actor_form='latent', sobolev_beta=.025, sobolev_coordinates=MIXED,
                                            score_validation_games=2048, policies=['simultaneous_final'],
                                            simultaneous_final=dict(actions=row, actions_low=row, actions_t0=row))})
        with tempfile.TemporaryDirectory() as tmp:
            fp_fd_compare.write_report(report, Path(tmp))
            text = (Path(tmp) / 'report.md').read_text()
        self.assertIn('Sobolev beta 0.025, coordinates P1-P3 physical, P4 log, validated score', text)


if __name__ == '__main__':
    unittest.main()

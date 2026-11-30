"""Sobolev critic in damped fictitious play (package FiniteAgentGames-Clean-DampedFP-Sobolev-20261126b):
settings, the per-player score (pretrained once, refitted at the start of every later search, frozen during
it), workers, resume, value-only probes, and beta = 0 without any score."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import MiningGame
from finite_player_mining.sobolev import LogScoreNetwork, ScoreNetwork
from finite_player_mining.sobolev_nash import profile_fingerprint


def _equal(left, right):
    if isinstance(left, torch.Tensor):
        return isinstance(right, torch.Tensor) and torch.equal(left, right)
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_equal(left[k], right[k]) for k in left)
    if isinstance(left, (list, tuple)):
        return len(left) == len(right) and all(_equal(a, b) for a, b in zip(left, right))
    return left == right


TIMING = ('seconds', 'gap_seconds', 'players_wall', 'workers')


def _strip(value):
    if isinstance(value, dict):
        return {k: _strip(v) for k, v in value.items() if k not in TIMING}
    if isinstance(value, list):
        return [_strip(v) for v in value]
    return value


STATE_KEYS = ('best_responses', 'working', 'critics', 'actor_optimizers', 'critic_optimizers', 'streams',
              'consecutive_rejections', 'completed_iterations', 'scores')


def _smoke(model='cara', players=4, beta=.025, **extra):
    return fp.FPConfig.smoke(model, players, sobolev_beta=beta, **extra)


def _run(config, folder, **kwargs):
    kwargs.setdefault('threads', 1)
    return fp.run_fictitious_play(config, folder, 'smoke', **kwargs)


def _load(folder):
    return torch.load(Path(folder) / 'checkpoint.pt', weights_only=True)


class SettingsTests(unittest.TestCase):
    def test_configuration(self):
        self.assertEqual(fp.FPConfig().sobolev_beta, 0.)
        self.assertEqual(fp.FPConfig(sobolev_beta=.025).sobolev_beta, .025)
        for bad in (dict(sobolev_beta=-.1), dict(sobolev_beta=float('nan')), dict(sobolev_beta=True),
                    dict(score_refresh_updates=0), dict(score_batch=0), dict(score_lr=0.)):
            with self.assertRaises(ValueError, msg=str(bad)):
                fp.FPConfig(**bad)

    def test_command_line(self):
        argv = ['--model', 'cara', '--output', '/tmp/x', '--players', '10', '--sobolev-beta', '0.025']
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv)
        self.assertEqual(run.call_args.args[0].sobolev_beta, .025)
        with mock.patch.object(fp, 'run_fictitious_play') as run:
            fp.main(argv[:-2])
        self.assertEqual(run.call_args.args[0].sobolev_beta, 0.)

    def test_checkpoint_config_without_sobolev_fields_is_value_only(self):
        fields = fp._plain(fp.asdict(fp.FPConfig(model='cara', players=10)))
        for name in list(fields):
            if name.startswith(('sobolev', 'score')):
                del fields[name]
        self.assertEqual(fp.config_from_checkpoint(fields).sobolev_beta, 0.)


class ScoreTests(unittest.TestCase):
    def test_network_kind_and_seeded_start(self):
        for model, kind in (('cara', ScoreNetwork), ('linear', ScoreNetwork), ('crra', LogScoreNetwork)):
            game = MiningGame(fp.game_config(model, 4))
            config = _smoke(model)
            first, second = fp.PlayerScore(game, config), fp.PlayerScore(game, config)
            self.assertIsInstance(first.network, kind)
            self.assertTrue(_equal(first.network.state_dict(), second.network.state_dict()))
            self.assertFalse(any(p.requires_grad for p in first.network.parameters()))

    def test_fit_is_reproducible_and_leaves_the_network_frozen(self):
        game = MiningGame(fp.game_config('crra', 4))
        config = _smoke('crra')
        state = fp._State(game, config)
        profile = fp._profile(fp._frozen(state.working))
        scores = [fp.PlayerScore(game, config) for _ in range(2)]
        records = [s.fit(game, profile, 16, 3, 32, config.steps, 1234) for s in scores]
        self.assertTrue(_equal(scores[0].state_dict(), scores[1].state_dict()))
        self.assertEqual(_strip(records[0]), _strip(records[1]))
        self.assertEqual((records[0]['games'], records[0]['pairs'], records[0]['updates']), (16, 16 * config.steps, 3))
        self.assertFalse(any(p.requires_grad for p in scores[0].network.parameters()))
        moved = fp.PlayerScore(game, config)
        self.assertFalse(_equal(moved.state_dict()['network'], scores[0].state_dict()['network']))
        # A state dict round trip (checkpoint, worker) continues exactly.
        copy = fp.PlayerScore(game, config)
        copy.load_state_dict(scores[0].state_dict())
        scores[0].fit(game, profile, 16, 2, 32, config.steps, 99)
        copy.fit(game, profile, 16, 2, 32, config.steps, 99)
        self.assertTrue(_equal(scores[0].state_dict(), copy.state_dict()))

    def test_search_keeps_the_score_frozen_and_fits_with_the_sobolev_term(self):
        game = MiningGame(fp.game_config('cara', 4))
        config = _smoke('cara')
        state = fp._State(game, config)
        rivals = fp._frozen(state.working)
        score = state.scores[0]
        score.fit(game, fp._profile(rivals), 16, 3, 32, config.steps, 7)
        before = profile_fingerprint(score.network)
        actor, critic = state.working[0], state.critics[0]
        calls = []
        original = fp.fit_critics

        def spy(*args, **kwargs):
            calls.append(kwargs.get('sobolev_weight', 0.))
            return original(*args, **kwargs)

        with mock.patch.object(fp, 'fit_critics', side_effect=spy):
            search = fp.best_response(game, rivals, 0, actor.train().requires_grad_(True), critic,
                                      state.critic_optimizers[0], state.actor_optimizers[0], state.rounds,
                                      state.streams[0], warmup=2, min_rounds=1, max_rounds=3, config=config,
                                      monitor_t=torch.zeros(4, 1, dtype=torch.float64),
                                      monitor_x=torch.ones(4, 4, dtype=torch.float64), score=score)
        self.assertEqual(profile_fingerprint(score.network), before)
        self.assertEqual(len(calls), 1 + search['rounds'])          # the warm-up and every inner round
        self.assertTrue(all(weight == config.sobolev_beta for weight in calls))
        self.assertTrue(all(r['critic_last_sobolev'] is not None and r['critic_last_sobolev'] != 0.
                            for r in search['trace']))
        with self.assertRaises(ValueError):
            fp.SobolevCritics(score, config).fit(game, fp._profile(rivals), [critic], [state.critic_optimizers[0]],
                                                 1, 4, config.steps, torch.Generator(), score_updates=5)


class RunTests(unittest.TestCase):
    def test_round_one_pretrains_one_score_and_later_rounds_refit(self):
        with tempfile.TemporaryDirectory() as folder:
            report = _run(_smoke('crra'), folder)
            self.assertEqual(report['status'], 'complete')
            first = report['history'][0]
            pretrain = first['shared_critic_pretrain']['score_pretrain']
            self.assertEqual((pretrain['games'], pretrain['updates']), (16, 3))
            self.assertTrue(all(t['score_refresh'] is None for t in first['turns']))
            for row in report['history'][1:]:
                for turn in row['turns']:
                    refresh = turn['score_refresh']
                    self.assertEqual((refresh['games'], refresh['updates']), (16, 2))
                    self.assertEqual(refresh['seed'], fp._score_refresh_seed(0, row['round'], turn['player'] - 1))
                    self.assertIn('score_refresh', turn['seconds'])
            saved = _load(folder)
            self.assertEqual(len(saved['scores']), 4)
            # Every player's score continued from the same pretrained score, then from its own refits.
            self.assertFalse(_equal(saved['scores'][0]['network'], saved['scores'][1]['network']))
            summary = (Path(folder) / 'fp_summary.md').read_text()
            self.assertIn('Sobolev critic beta = 0.025', summary)
            self.assertIn('## Sobolev critic: scores and critic losses', summary)
            self.assertTrue(report['critic_loss'].startswith('Sobolev, beta = 0.025'))

    def test_beta_zero_has_no_score(self):
        with tempfile.TemporaryDirectory() as folder:
            report = _run(fp.FPConfig.smoke('cara', 4), folder)
            self.assertEqual(_load(folder)['scores'], [])
            self.assertNotIn('score_pretrain', report['history'][0]['shared_critic_pretrain'])
            self.assertTrue(all('score_refresh' not in t for row in report['history'] for t in row['turns']))
            self.assertTrue(report['critic_loss'].startswith('value-only'))
            self.assertNotIn('Sobolev critic', (Path(folder) / 'fp_summary.md').read_text())

    def test_workers_and_resume_give_identical_results(self):
        config = replace(_smoke('linear', outer_damping=.4), outer_iterations=3)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b, \
                tempfile.TemporaryDirectory() as c:
            whole = _run(config, a)
            parallel = _run(config, b, workers=2)
            _run(config, c, workers=2, stop_after=1)
            resumed = _run(config, c, resume=True)
            left = _load(a)
            for other, report in ((b, parallel), (c, resumed)):
                right = _load(other)
                for key in STATE_KEYS:
                    self.assertTrue(_equal(left[key], right[key]), key)
                self.assertEqual(_strip(whole['history']), _strip(report['history']))
                self.assertEqual(_strip(whole['final_probes']), _strip(report['final_probes']))
                self.assertEqual(_strip(whole['final_common_state_evaluations']),
                                 _strip(report['final_common_state_evaluations']))

    def test_probes_use_value_only_critics(self):
        calls = []
        original = fp.critic_fit

        def spy(*args, **kwargs):
            calls.append(len(args) > 9 and args[9] is not None or kwargs.get('score') is not None)
            return original(*args, **kwargs)

        with tempfile.TemporaryDirectory() as folder:
            config = replace(_smoke('cara'), outer_iterations=1)
            original_probe = fp._probe

            def probe(*args, **kwargs):
                calls.append('probe')
                return original_probe(*args, **kwargs)

            with mock.patch.object(fp, 'critic_fit', side_effect=spy), mock.patch.object(fp, '_probe', side_effect=probe):
                _run(config, folder)
        first_probe = calls.index('probe')
        self.assertTrue(all(calls[:first_probe]))                     # training: always with the score
        self.assertFalse(any(c for c in calls[first_probe:] if c != 'probe'))   # probes: never

    def test_rejections_and_fresh_critics_with_workers_and_resume(self):
        # Tiny tolerances reject most searches, so undoing searches and refitting critics are exercised
        # (with the score fitted to the search start).
        calls = []
        original = fp.critic_fit

        def spy(*args, **kwargs):
            calls.append((args[4], kwargs.get('score', args[9] if len(args) > 9 else None)))
            return original(*args, **kwargs)

        config = replace(_smoke('cara', outer_damping=.4, acceptance_z=1e-9, acceptance_relative=1e-9),
                         outer_iterations=5)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            with mock.patch.object(fp, 'critic_fit', side_effect=spy):
                straight = _run(config, a)
            paused = _run(config, b, stop_after=2, workers=2)
            self.assertEqual((paused['status'], paused['completed_rounds']), ('paused', 2))
            split = _run(config, b, resume=True, workers=3)
            checks = [t['acceptance_test'] for row in straight['history'] for t in row['turns']]
            self.assertTrue(any(not c['accepted'] for c in checks))
            resets = sum(bool(c.get('critic_reset')) for c in checks)
            self.assertGreater(resets, 0)
            fresh = [score for updates, score in calls if updates == config.critic_pretrain and score is not None]
            self.assertEqual(len(fresh), 1 + resets)      # the shared pretraining and every fresh critic
            for key in STATE_KEYS:
                self.assertTrue(_equal(_load(a)[key], _load(b)[key]), key)
            self.assertEqual(_strip(straight['history']), _strip(split['history']))
            self.assertEqual(_strip(straight['final_probes']), _strip(split['final_probes']))


if __name__ == '__main__':
    unittest.main()

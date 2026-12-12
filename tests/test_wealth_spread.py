"""Package 20261211a: --critic-wealth-spread and --network-wealth-spread, the spread s of the standardized wealth
inputs (x - xbar) / s of the critics only or of every network (actors, critics, scores), and the value auto,
sqrt(s0^2 + r^2 K T / n). Without them every run is as before (s = the initial sd)."""
from dataclasses import replace
import math
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import torch

from finite_player_mining import fictitious_play as fp
from finite_player_mining.model import MiningGame
from tests.test_damped_fp import STATE_KEYS, _equal, _strip
from tests.test_paper_setting_cara import MAIN, K4
from tests.test_paper_setting_options import _names
from tests.test_sobolev_fp import _run

AUTO_PAPER_SETTING = math.sqrt(5 ** 2 + 3 ** 2 * K4 / 4)               # 11.857...: the same for 4 and 10 players


def parsed(players, game, *extra, mode='smoke'):
    """The FPConfig that fictitious_play.main makes from the CARA paper-setting flags and `extra`."""
    seen = []
    with mock.patch.object(fp, 'run_fictitious_play', lambda config, *a, **k: seen.append(config)):
        fp.main(['--model', 'cara', '--players', str(players), '--output', '/tmp/unused', '--mode', mode] + MAIN
                + _names().cara_flags(players, game) + list(extra))
    return seen[0]


def spreads(config):
    """(actors, critics, score) spreads of the networks of a run's first state."""
    game = MiningGame(fp.fp_game_config(config))
    state = fp._State(game, config)
    actors = {a.wealth for a in state.working}
    critics = {c.wealth for c in state.critics}
    score = fp.PlayerScore(game, config).network.wealth
    assert len(actors) == 1 and len(critics) == 1
    return actors.pop(), critics.pop(), score


class SpreadTests(unittest.TestCase):
    def test_auto_and_numbers(self):
        self.assertIsNone(parsed(4, 'B-align').critic_wealth_spread)
        self.assertIsNone(parsed(4, 'B-align').network_wealth_spread)
        for players in (4, 10):
            config = parsed(players, 'B-align', '--critic-wealth-spread', 'auto')
            self.assertAlmostEqual(config.critic_wealth_spread, AUTO_PAPER_SETTING, places=12)
            self.assertAlmostEqual(AUTO_PAPER_SETTING, 11.8574, places=4)
            self.assertIsNone(config.network_wealth_spread)
        config = parsed(4, 'A-align', '--network-wealth-spread', '12.5', '--critic-wealth-spread', '20')
        self.assertEqual((config.network_wealth_spread, config.critic_wealth_spread), (12.5, 20.))
        # The wealth-90 ten-player CARA game (reward 0.5, block rate 2): auto is the initial sd up to 5e-3.
        seen = []
        with mock.patch.object(fp, 'run_fictitious_play', lambda config, *a, **k: seen.append(config)):
            fp.main(['--model', 'cara', '--players', '10', '--output', '/tmp/unused', '--mode', 'smoke',
                     '--initial-wealth-mean', '90', '--initial-wealth-std', '5', '--critic-wealth-spread', 'auto'])
        self.assertAlmostEqual(seen[0].critic_wealth_spread, math.sqrt(25 + .25 * 2 / 10), places=12)

    def test_refused_values(self):
        for bad in ('0', '-1', 'nan', 'inf', 'x', ''):
            with self.assertRaises(SystemExit, msg=bad), mock.patch('sys.stderr'):
                parsed(4, 'B-align', '--critic-wealth-spread', bad)
        with self.assertRaisesRegex(ValueError, 'initial_wealth_mean'):
            fp.FPConfig(model='cara', critic_wealth_spread=12.)              # raw inputs: nothing to scale
        with self.assertRaisesRegex(ValueError, 'initial_wealth_mean'):
            fp.FPConfig(model='cara', network_wealth_spread=12.)
        base = parsed(4, 'B-align')
        for name in ('critic_wealth_spread', 'network_wealth_spread'):
            for bad in (0., -1., float('nan'), True):
                with self.assertRaises(ValueError, msg=f'{name} {bad}'):
                    replace(base, **{name: bad})

    def test_which_networks_change(self):
        self.assertEqual(spreads(parsed(4, 'B-align')), ((90., 5.),) * 3)
        self.assertEqual(spreads(parsed(4, 'B-align', '--critic-wealth-spread', '12')),
                         ((90., 5.), (90., 12.), (90., 5.)))
        self.assertEqual(spreads(parsed(4, 'B-align', '--network-wealth-spread', '12')), ((90., 12.),) * 3)
        self.assertEqual(spreads(parsed(4, 'B-align', '--network-wealth-spread', '12', '--critic-wealth-spread', '20')),
                         ((90., 12.), (90., 20.), (90., 12.)))
        # Only the networks' inputs change: the game itself (and its CARA Nash) is the same.
        plain = fp.fp_game_config(parsed(4, 'B-align'))
        wide = fp.fp_game_config(parsed(4, 'B-align', '--network-wealth-spread', '12'))
        self.assertEqual(replace(wide, wealth_spread=plain.wealth_spread), plain)
        self.assertTrue(torch.equal(fp.analytic_nash(MiningGame(plain)), fp.analytic_nash(MiningGame(wide))))

    def test_run_resume_and_records(self):
        for flag in ('--critic-wealth-spread', '--network-wealth-spread'):
            config = replace(parsed(4, 'B-align', flag, 'auto'), outer_iterations=2)
            with tempfile.TemporaryDirectory() as tmp:
                straight = _run(config, Path(tmp) / 'straight')
                paused = _run(config, Path(tmp) / 'split', stop_after=1)
                self.assertEqual((paused['status'], paused['completed_rounds']), ('paused', 1))
                split = _run(config, Path(tmp) / 'split', resume=True)
                a = torch.load(Path(tmp) / 'straight' / 'checkpoint.pt', weights_only=True)
                b = torch.load(Path(tmp) / 'split' / 'checkpoint.pt', weights_only=True)
                for key in STATE_KEYS:
                    self.assertTrue(_equal(a[key], b[key]), f'{flag} {key}')
                self.assertEqual(_strip(straight['history']), _strip(split['history']))
                name = flag[2:].replace('-', '_')
                self.assertEqual(a['version'], 17)
                self.assertAlmostEqual(a['config'][name], AUTO_PAPER_SETTING, places=12)
                summary = (Path(tmp) / 'straight' / 'fp_summary.md').read_text()
                self.assertIn(('critic' if name.startswith('critic') else 'network') + ' wealth inputs', summary)
                # The checkpoint is read back with the same spreads (critic_diagnostic, tail averages, probes).
                loaded = fp._State(MiningGame(fp.fp_game_config(fp.config_from_checkpoint(a['config']))),
                                   fp.config_from_checkpoint(a['config']))
                loaded.load(a)
                self.assertTrue(all(c.wealth[0] == 90. and abs(c.wealth[1] - AUTO_PAPER_SETTING) < 1e-12
                                    for c in loaded.critics))
                # Another spread is another run: resuming with it is refused.
                with self.assertRaisesRegex(ValueError, 'differs'):
                    _run(replace(config, **{name: 12.}), Path(tmp) / 'split', resume=True)

    def test_earlier_checkpoints_are_read(self):
        config = replace(parsed(4, 'B-align'), outer_iterations=1)
        with tempfile.TemporaryDirectory() as tmp:
            _run(config, Path(tmp) / 'run')
            saved = torch.load(Path(tmp) / 'run' / 'checkpoint.pt', weights_only=True)
        old = dict(saved, version=16, config={k: v for k, v in saved['config'].items()
                                               if k not in ('critic_wealth_spread', 'network_wealth_spread')})
        restored = fp.config_from_checkpoint(old['config'])
        self.assertIsNone(restored.critic_wealth_spread)
        self.assertEqual(restored, config)
        state = fp._State(MiningGame(fp.fp_game_config(restored)), restored)
        state.load(old)
        self.assertEqual({c.wealth for c in state.critics}, {(90., 5.)})


if __name__ == '__main__':
    unittest.main()

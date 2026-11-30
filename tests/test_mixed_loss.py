"""Mixed (effort + latent) actor loss, final critic settings and the polish phase."""
import math
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import torch

from finite_player_mining import crra_experiment
from finite_player_mining.crra_experiment import ExperimentConfig
from finite_player_mining.networks import SpendingRateActor
from finite_player_mining.training import fit_actor

F64 = torch.float64


def table(actor, n=256, seed=0, target_rate=.4):
    g = torch.Generator().manual_seed(seed)
    x = torch.exp(torch.randn(n, 4, generator=g, dtype=F64) * .75 - math.log(2))
    t = torch.rand(n, 1, generator=g, dtype=F64)
    i, c = actor.player, actor.cost
    a = target_rate * x[:, i:i + 1] / c
    z = actor.action_to_latent(a, x, exit_margin=.125)
    return dict(times=t, states=x, targets=a, latent_targets=z, signed_action_targets=a)


def run_fit(actor, data, **kw):
    opt = torch.optim.Adam(actor.parameters(), lr=1e-2)
    g = torch.Generator().manual_seed(3)
    try:
        fit_actor(actor, opt, data, 40, 64, g, **kw)
    except KeyError as error:                  # post-fit diagnostics need a full BR table; the fit is done
        if error.args != ('positive_total_mask',):
            raise
    return actor


class MixedLossTest(unittest.TestCase):
    def test_latent_to_action_matches_forward(self):
        actor = SpendingRateActor(4, 1, .3, width=8)
        x = torch.exp(torch.randn(10, 4, dtype=F64))
        t = torch.rand(10, 1, dtype=F64)
        self.assertTrue(torch.equal(actor.latent_to_action(actor.latent(t, x), x), actor(t, x)))

    def test_default_loss_is_the_original_latent_fit(self):
        a, b = SpendingRateActor(4, 0, .2, width=8), SpendingRateActor(4, 0, .2, width=8)
        b.load_state_dict(a.state_dict())
        data = table(a)
        run_fit(a, data)
        run_fit(b, data, loss_kind='latent')
        for p, q in zip(a.parameters(), b.parameters()):
            self.assertTrue(torch.equal(p, q))

    def test_mixed_fits_effort_and_reenters_from_zero(self):
        actor = SpendingRateActor(4, 2, .25, width=8, initial_rate=0.)
        with torch.no_grad():
            actor.initial_latent.fill_(-.5)                 # inactive everywhere: effort slope is zero
        data = table(actor, target_rate=.3)
        t, x = data['times'], data['states']
        self.assertEqual(float(actor(t, x).abs().max()), 0.)
        run_fit(actor, data, loss_kind='mixed', latent_weight=.1)
        self.assertGreater(float(actor(t, x).min()), 0.)    # the latent term brought it back

    def test_mixed_rejects_bad_settings(self):
        actor = SpendingRateActor(4, 0, .2, width=8)
        data = table(actor)
        for kw in (dict(loss_kind='other'), dict(loss_kind='mixed', latent_weight=0.),
                   dict(loss_kind='mixed', scale_floor=-1.)):
            with self.assertRaises(ValueError):
                fit_actor(actor, torch.optim.Adam(actor.parameters()), data, 1, 8, torch.Generator(), **kw)

    def test_config_validation(self):
        base = ExperimentConfig()
        self.assertEqual((base.actor_loss, base.polish_rounds, base.final_critic_batch), ('latent', 0, None))
        for kw in (dict(actor_loss='x'), dict(polish_rounds=-1), dict(final_critic_lr=1),
                   dict(final_critic_batch=0), dict(actor_latent_weight=0.)):
            with self.assertRaises(ValueError):
                replace(base, **kw)
        replace(base, actor_loss='mixed', polish_rounds=0, polish_critic_updates=0, final_critic_lr=1e-4)

    def test_probes_keep_the_latent_loss(self):
        seen = []
        real = crra_experiment.fit_actor

        def spy(*args, **kw):
            seen.append(kw.get('loss_kind', 'latent'))
            return real(*args, **kw)
        from finite_player_mining.crra_experiment import run_comparison, mode_configs
        from finite_player_mining.model import GameConfig
        config, _ = mode_configs('smoke', .025)
        config = replace(config, actor_target_rule='damped_br', probe_actor_target_rule='damped_br',
                         entry_epsilon=1e-4, max_spending_rate=50., actor_loss='mixed',
                         polish_rounds=1, polish_critic_updates=1, final_critic_lr=1e-4)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(crra_experiment, 'fit_actor', spy):
            run_comparison(Path(tmp) / 's', mode='smoke', seeds=[0], beta=.025, resume=False,
                           max_seconds=None, config=config, arms=('value_only',),
                           game_config=GameConfig.four_player_crra_general())
            state = torch.load(Path(tmp) / 's' / 'seed0' / 'value_only' / 'checkpoint.pt', weights_only=True)
        n = 4
        train_and_polish = config.rounds * n + config.polish_rounds * n
        self.assertEqual(seen[:train_and_polish], ['mixed'] * train_and_polish)
        self.assertTrue(seen[train_and_polish:])
        self.assertEqual(set(seen[train_and_polish:]), {'latent'})          # probes
        self.assertTrue(state['final_fitted'] and state['final_critic_done'])
        self.assertEqual(state['polish_turn'], n)
        self.assertEqual([r['phase'] for r in state['phase_records']], ['pretrain', 'final', 'final_after_polish'])


if __name__ == '__main__':
    unittest.main()

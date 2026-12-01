"""Linear terminal cost: the constant-policy reference value and its wealth gradient (MiningGame.constant_values,
MiningGame.constant_value_gradients). These helpers are not used by training."""

from dataclasses import replace
import unittest

import torch

from finite_player_mining.model import GameConfig, MiningGame


class LinearConstantReferenceTests(unittest.TestCase):
    def setUp(self):
        self.game = MiningGame(GameConfig.four_player_linear_general())
        self.actions = torch.tensor([1., 2., 0., 1.], dtype=torch.float64)
        self.states = torch.tensor([[1., -.5, 2., 3.], [-2., 1.2, .3, .8]],
                                   dtype=torch.float64)

    def test_expected_wealth_gives_the_linear_reference(self):
        # Total action 4 and block rate 2 give intensities (.5, 1, 0, .5).
        # Running expenditure minus expected reward is (-.05, .1, 0, .4).
        times = torch.tensor([[.1], [.6]], dtype=torch.float64)
        cost_rates = torch.tensor([-.05, .1, 0., .4], dtype=torch.float64)
        expected = -self.states + (1. - times) * cost_rates
        actual = self.game.constant_values(times, self.states, self.actions)
        torch.testing.assert_close(actual, expected, rtol=1e-13, atol=1e-13)

    def test_terminal_condition_and_no_effort(self):
        terminal = self.game.constant_values(1., self.states, self.actions)
        inactive = self.game.constant_values(0., self.states,
                                            torch.zeros(4, dtype=torch.float64))
        torch.testing.assert_close(terminal, -self.states, rtol=0., atol=0.)
        torch.testing.assert_close(inactive, -self.states, rtol=0., atol=0.)

    def test_gradient_matches_autodiff_and_has_no_cross_wealth_terms(self):
        state = self.states[0].clone().requires_grad_(True)
        jacobian = torch.autograd.functional.jacobian(
            lambda x: self.game.constant_values(.25, x, self.actions), state)
        torch.testing.assert_close(jacobian, -torch.eye(4, dtype=torch.float64),
                                   rtol=0., atol=0.)
        gradient = self.game.constant_value_gradients(.25, state, self.actions)
        torch.testing.assert_close(gradient, jacobian.diagonal(), rtol=0., atol=0.)

    def test_reference_and_gradient_share_broadcast_shape(self):
        times = torch.tensor([.1, .5, .9], dtype=torch.float64).reshape(3, 1, 1)
        values = self.game.constant_values(times, self.states, self.actions)
        gradients = self.game.constant_value_gradients(times, self.states, self.actions)
        self.assertEqual(values.shape, (3, 2, 4))
        self.assertEqual(gradients.shape, values.shape)
        torch.testing.assert_close(gradients, -torch.ones_like(values), rtol=0., atol=0.)

    def test_linear_reference_ignores_shared_schema_risk_aversions(self):
        alternative = MiningGame(replace(self.game.config,
                                        risk_aversions=(.2, .3, .4, .5)))
        for method in ('constant_values', 'constant_value_gradients'):
            expected = getattr(self.game, method)(.4, self.states, self.actions)
            actual = getattr(alternative, method)(.4, self.states, self.actions)
            torch.testing.assert_close(actual, expected, rtol=0., atol=0.)


if __name__ == '__main__':
    unittest.main()

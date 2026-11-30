"""C2 bounded actors with exact exit and latent-space reentry.

The cap is a declared control constraint, not numerical clipping of simulated
wealth. Fitting the latent target permits movement away from either plateau.
"""

import math

import torch
from torch import nn

from network import l2tanh_t
from .networks import network_config, time_column


class BoundedActor(nn.Module):
    regression_space = 'signed inverse smoothstep latent; action=cap*smoothstep(latent)'

    def __init__(self, n, width=64, initial_action=.8, cap=2.):
        super().__init__()
        if not math.isfinite(cap) or cap <= 0:
            raise ValueError('cap must be finite and positive')
        if not math.isfinite(initial_action) or not 0 <= initial_action <= cap:
            raise ValueError('initial_action must be finite and in [0, cap]')
        self.n = n
        self.register_buffer('cap', torch.tensor(cap, dtype=torch.float64))
        initial_latent = self.inverse_target(torch.tensor(initial_action, dtype=torch.float64))
        self.register_buffer('initial_latent', initial_latent)
        self.residual = l2tanh_t(network_config(n, width), 'u', 'cpu').double()
        nn.init.zeros_(self.residual.linear2.weight)
        nn.init.zeros_(self.residual.linear2.bias)

    @staticmethod
    def smoothstep(z):
        """Quintic smoothstep with stable evaluation near its upper plateau."""
        bounded = z.clamp(0., 1.)
        upper_distance = 1. - bounded
        h_lower = bounded.pow(3) * (10. + bounded * (-15. + 6. * bounded))
        h_upper = upper_distance.pow(3) * (10. + upper_distance * (-15. + 6. * upper_distance))
        return torch.where(bounded <= .5, h_lower, 1. - h_upper)

    @torch.no_grad()
    def inverse_target(self, action):
        """Invert interior actions; linearly extend signed targets beyond caps."""
        if not torch.is_tensor(action):
            action = torch.as_tensor(action, dtype=self.cap.dtype, device=self.cap.device)
        if not torch.isfinite(action).all():
            raise ValueError('inverse targets must be finite')
        q = action / self.cap
        lo, hi = torch.zeros_like(q), torch.ones_like(q)
        interior = q.clamp(0., 1.)
        # Bisection is deterministic, has no trainable graph, and uses only
        # elementary operations on the same device as the target table.
        for _ in range(60):
            mid = (lo + hi) * .5
            below = self.smoothstep(mid) < interior
            lo = torch.where(below, mid, lo)
            hi = torch.where(below, hi, mid)
        inverse = (lo + hi) * .5
        return torch.where(q <= 0., q, torch.where(q >= 1., q, inverse))

    def latent(self, t, x):
        if x.shape[-1] != self.n:
            raise ValueError('Actor expects the complete joint state')
        t = time_column(t, x)
        output = self.residual(t.reshape(-1, 1), x.reshape(-1, self.n))
        latent = (self.initial_latent + output).reshape(t.shape)
        if not torch.isfinite(latent).all():
            raise FloatingPointError('Bounded actor produced nonfinite latent values')
        return latent

    def forward(self, t, x):
        return self.cap * self.smoothstep(self.latent(t, x))

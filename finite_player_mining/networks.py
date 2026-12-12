"""Full joint-state actors and single-value critics; time parameters are shared.

Reuse the project's tanh(z)+z and ReLU(z)+z network families. Each player has
its own parameters. No analytic best-response/value information is used here.
"""

import math

import torch
from torch import nn

from network import l2reluw_t, l2tanh_t

from .model import initial_median, network_wealth


def time_column(t, x):
    """Broadcast time to x's leading dimensions, never flatten player coordinates."""
    t = torch.as_tensor(t, dtype=x.dtype, device=x.device)
    if t.shape == x.shape[:-1]:
        t = t.unsqueeze(-1)
    return torch.broadcast_to(t, x.shape[:-1] + (1,))


def wealth_features(x, log_features, wealth=None):
    """Physical wealth, optionally followed by log wealth (requires x > 0). wealth = (xbar, s) (package 20261208a,
    model.network_wealth): standardized inputs (x - xbar) / s and (log x - log xbar) xbar / s instead; None: raw."""
    if wealth is None:
        if not log_features:
            return x
        if (x <= 0).any():
            raise ValueError('log wealth features require strictly positive wealth')
        return torch.cat((x, x.log()), dim=-1)
    center, spread = wealth
    physical = (x - center) / spread
    if not log_features:
        return physical
    if (x <= 0).any():
        raise ValueError('log wealth features require strictly positive wealth')
    return torch.cat((physical, (x.log() - math.log(center)) * (center / spread)), dim=-1)


def _wealth(wealth):
    """None, or (xbar, s) as two floats with xbar, s > 0."""
    if wealth is None:
        return None
    center, spread = (float(v) for v in wealth)
    if not (math.isfinite(center) and math.isfinite(spread) and center > 0 and spread > 0):
        raise ValueError('wealth standardization needs a finite positive reference wealth and spread')
    return center, spread


def network_config(n, width):
    if n < 2 or width < 1:
        raise ValueError('At least two players and positive width are required')
    return {'eqn_config': {'dim': n, 'd_c': 1},
            'net_config': {'num_hiddens': [width, width]}}


ACTOR_BODIES = ('default', 'notebook')
ACTOR_INITS = ('zero', 'default')


class NotebookBody(nn.Module):
    """The policy network of the deep fictitious play notebook (DFP_DP_Games.ipynb), package 20261124a:
    (t, features) -> Linear(width) -> sigmoid -> Linear(width) -> sigmoid -> Linear(1).

    Same call as l2tanh_t: forward(t, x) with t of shape (N, 1) and x of shape (N, inputs). The first
    and last layers are named linear1 and linear2 as in l2tanh_t. Bounded hidden units keep the output
    bounded far from the training states (l2tanh_t's tanh(z) + z grows linearly there)."""

    def __init__(self, inputs, width):
        super().__init__()
        if inputs < 1 or width < 1:
            raise ValueError('Positive inputs and width are required')
        self.linear1 = nn.Linear(inputs + 1, width)
        self.hidden = nn.Linear(width, width)
        self.linear2 = nn.Linear(width, 1)
        self.activate = nn.Sigmoid()

    def forward(self, t, x):
        t_vec = t * x.new_ones((x.shape[0], 1))
        z = self.activate(self.linear1(torch.cat((t_vec, x), dim=-1)))
        return self.linear2(self.activate(self.hidden(z)))


def actor_body(inputs, width, body='default'):
    """The network inside an actor: 'default' = l2tanh_t (one hidden layer, tanh(z) + z), as in
    every package up to 20261123b; 'notebook' = NotebookBody. Both in float64."""
    if body == 'default':
        return l2tanh_t(network_config(inputs, width), 'u', 'cpu').double()
    if body == 'notebook':
        return NotebookBody(inputs, width).double()
    raise ValueError(f'actor body must be one of {ACTOR_BODIES}')


def _start(residual, init, initial):
    """'zero': the last layer starts at zero, so the actor starts exactly at its initial value (every
    package up to 20261123b); 'default': PyTorch's default initialization of every layer and no
    initial value (initial must be 0), as in the notebook."""
    if init == 'zero':
        nn.init.zeros_(residual.linear2.weight)
        nn.init.zeros_(residual.linear2.bias)
    elif init == 'default':
        if initial != 0:
            raise ValueError("actor init 'default' has no initial value; pass 0")
    else:
        raise ValueError(f'actor init must be one of {ACTOR_INITS}')


class ValueCritic(nn.Module):
    """V_i(t,x)=g_i(x_i)+(T-t)N_i(t,x_1,...,x_n)."""

    def __init__(self, game, player, width=64, log_features=False):
        super().__init__()
        if not 0 <= player < game.n:
            raise ValueError('Invalid player index')
        self.player = player
        self.n = game.n
        self.game = game
        self.horizon = game.config.horizon
        self.gamma = game.config.risk_aversions[player]
        self.reward = game.config.reward
        # With log_features the correction network sees (t, x, log x); spatial
        # derivatives are still taken with respect to physical wealth x.
        self.log_features = bool(log_features)
        # Standardized inputs for a game with a reference wealth (package 20261208a); None: raw inputs.
        self.wealth = network_wealth(game.config)
        inputs = 2 * game.n if self.log_features else game.n
        self.correction = l2tanh_t(network_config(inputs, width), 'V0', 'cpu').double()
        # Start at the known terminal function, not at an analytic value function.
        nn.init.zeros_(self.correction.linear2.weight)
        nn.init.zeros_(self.correction.linear2.bias)

    def forward(self, t, x):
        if x.shape[-1] != self.n:
            raise ValueError('Critic expects the complete joint state')
        t = time_column(t, x)
        correction = self.correction(t.reshape(-1, 1), self.features(x.reshape(-1, self.n)))
        g = self.game.terminal_cost(x.reshape(-1, self.n))[:, self.player:self.player + 1]
        g = g.reshape(x.shape[:-1] + (1,))
        return g + (self.horizon - t) * correction.reshape_as(g)

    def features(self, x):
        """The correction network's wealth inputs (x of shape (batch, n))."""
        return wealth_features(x, self.log_features, self.wealth)

    def gradient(self, t, x, create_graph=False):
        with torch.enable_grad():
            state = x.detach().clone().requires_grad_(True)
            gradient, = torch.autograd.grad(self(t, state).sum(), state,
                                            create_graph=create_graph)
        return gradient if create_graph else gradient.detach()

    def jumps(self, t, x):
        base = self(t, x)
        values = []
        for j in range(self.n):
            shifted = x.clone()
            shifted[..., j] += self.reward
            values.append(self(t, shifted) - base)
        return torch.cat(values, dim=-1)


class RelativeValueCritic(ValueCritic):
    """V_i(t,x) = g_i(x_i) (1 + (T - t) N_i(t,x)) for a positive terminal cost g_i (CARA; package 20261208a).

    The network and inputs of ValueCritic; it represents the relative correction (V - g) / g instead of V - g, and
    its regression is relative: (V - Y) / g_i(x_i), i.e. R = (T - t) N against (Y - g) / g (training.fit_critic_batch,
    sobolev.critic_objective). Where the value varies by orders of magnitude across the visited states (CARA with a
    wide initial law, g_i ~ exp(-gamma_i x_i)), the absolute regression of ValueCritic is dominated by the low-wealth
    states and its gradient and jumps are poor elsewhere; relative to g they are the same quantities as before."""
    relative = True

    def __init__(self, game, player, width=64, log_features=False):
        if game.config.terminal_cost_kind != 'cara':
            raise ValueError('the relative critic needs a positive terminal cost (CARA)')
        super().__init__(game, player, width, log_features)

    def forward(self, t, x):
        if x.shape[-1] != self.n:
            raise ValueError('Critic expects the complete joint state')
        t = time_column(t, x)
        correction = self.correction(t.reshape(-1, 1), self.features(x.reshape(-1, self.n)))
        g = self.game.terminal_cost(x.reshape(-1, self.n))[:, self.player:self.player + 1]
        g = g.reshape(x.shape[:-1] + (1,))
        return g * (1. + (self.horizon - t) * correction.reshape_as(g))

    def regression_scale(self, x):
        """g_i(x_i), the scale of the relative regression (no gradient)."""
        with torch.no_grad():
            return self.game.terminal_cost(x.reshape(-1, self.n))[:, self.player:self.player + 1].reshape(
                x.shape[:-1] + (1,))


class ScaledValueCritic(ValueCritic):
    """V_i(t,x) = g_i(x_i) + s_i(x_i) (T - t) N_i(t,x), s_i(x) = g_i'(x) / g_i'(xbar) (package 20261209a, every model).

    The correction is measured in units of terminal wealth: s_i is the marginal terminal cost, normalized to 1 at the
    median initial wealth xbar, and every regression is on (V - Y) / s_i(x_i), i.e. R = (T - t) N against
    (Y - g) / s (training.fit_critic_batch, sobolev.critic_objective). A positive weight that depends on the state
    only leaves the minimizer of the regression, E[Y | t, x], unchanged; it sets which states the network fits
    first, so that the errors of the critic are comparable across wealth levels. The same rule for every utility:
    linear s = 1 (exactly ValueCritic, bit for bit); CARA s = exp(-gamma (x - xbar)) = gamma g (RelativeValueCritic
    with N scaled by 1 / gamma); CRRA s = (x / xbar)^(-gamma), plus the slope of the low-wealth penalty if any."""
    relative = True

    def __init__(self, game, player, width=64, log_features=False):
        super().__init__(game, player, width, log_features)
        self.scale_wealth = initial_median(game.config)
        reference = torch.full((1, game.n), self.scale_wealth, dtype=torch.float64)
        slope = float(game.terminal_gradient(reference)[0, player])
        if not (math.isfinite(slope) and slope < 0):
            raise ValueError('the scaled critic needs a decreasing terminal cost (g\' < 0 at the median wealth)')
        self.scale_slope = slope

    def scale(self, x):
        """s_i(x_i) = g_i'(x_i) / g_i'(xbar) > 0, shape x.shape[:-1] + (1,) (differentiable in x)."""
        slope = self.game.terminal_gradient(x.reshape(-1, self.n))[:, self.player:self.player + 1]
        return (slope / self.scale_slope).reshape(x.shape[:-1] + (1,))

    def forward(self, t, x):
        if x.shape[-1] != self.n:
            raise ValueError('Critic expects the complete joint state')
        t = time_column(t, x)
        correction = self.correction(t.reshape(-1, 1), self.features(x.reshape(-1, self.n)))
        g = self.game.terminal_cost(x.reshape(-1, self.n))[:, self.player:self.player + 1]
        g = g.reshape(x.shape[:-1] + (1,))
        return g + self.scale(x) * ((self.horizon - t) * correction.reshape_as(g))

    def regression_scale(self, x):
        """s_i(x_i), the scale of the regression (no gradient)."""
        with torch.no_grad():
            return self.scale(x)


class ExponentialActor(nn.Module):
    """Positive, uncapped effort; exact zero is not representable at finite logits."""

    def __init__(self, n, width=64, initial_action=.8):
        super().__init__()
        if not math.isfinite(initial_action) or initial_action <= 0:
            raise ValueError('Initial action must be finite and positive')
        self.n = n
        self.log_initial_action = math.log(initial_action)
        self.residual = l2reluw_t(network_config(n, width), 'u', 'cpu').double()
        nn.init.zeros_(self.residual.linear2.weight)
        nn.init.zeros_(self.residual.linear2.bias)

    def forward(self, t, x):
        t = time_column(t, x)
        output = self.residual(t.reshape(-1, 1), x.reshape(-1, self.n))
        action = torch.exp(self.log_initial_action + output).reshape(t.shape)
        if not torch.isfinite(action).all() or (action <= 0).any():
            raise FloatingPointError('Exponential actor overflow/underflow; no clipping applied')
        return action


class ProjectedLatentActor(nn.Module):
    """Uncapped, nonnegative effort with exact-zero regions and a C2 output.

    A smooth latent network is fitted directly to signed cube-root targets.
    Cubing its positive part permits exit and reentry without differentiating
    through the flat zero-action region. The action map is C2, but is not a
    nonexpansive map from latent regression error to action error.
    """

    def __init__(self, n, width=64, initial_action=.8):
        super().__init__()
        if not math.isfinite(initial_action) or initial_action < 0:
            raise ValueError('Initial action must be finite and nonnegative')
        self.n = n
        self.register_buffer('initial_latent', torch.tensor(
            initial_action ** (1. / 3.), dtype=torch.float64))
        self.residual = l2tanh_t(network_config(n, width), 'u', 'cpu').double()
        nn.init.zeros_(self.residual.linear2.weight)
        nn.init.zeros_(self.residual.linear2.bias)

    def latent(self, t, x):
        if x.shape[-1] != self.n:
            raise ValueError('Actor expects the complete joint state')
        t = time_column(t, x)
        output = self.residual(t.reshape(-1, 1), x.reshape(-1, self.n))
        latent = (self.initial_latent + output).reshape(t.shape)
        if not torch.isfinite(latent).all():
            raise FloatingPointError('Projected-latent actor produced nonfinite latent values')
        return latent

    def forward(self, t, x):
        action = self.latent(t, x).clamp_min(0.).pow(3)
        if not torch.isfinite(action).all():
            raise FloatingPointError('Projected-latent actor produced nonfinite actions')
        return action


def make_actor(n, width=64, initial_action=.8, kind='exponential'):
    """Construct the declared actor without changing default initialization."""
    if kind == 'exponential':
        return ExponentialActor(n, width, initial_action)
    if kind == 'projected_latent':
        return ProjectedLatentActor(n, width, initial_action)
    raise ValueError('Actor kind must be exponential or projected_latent')


class SpendingRateActor(nn.Module):
    """Uncapped effort through a nonnegative spending rate (general CRRA model).

    The network outputs a latent z; the spending rate is u = max(z, 0)^3 >= 0
    (exact zero for z <= 0) and the effort of this miner is a = u x_i / c_i,
    so the wealth drift is -c_i a = -u x_i. Every finite u keeps wealth
    positive under exponential drift; no action cap is imposed.
    Inputs are (t, x, log x).
    """
    regression_space = 'signed cube-root latent of the spending rate u = c a / x; u = max(z,0)^3'

    def __init__(self, n, player, cost, width=64, initial_rate=.32, *, body='default', init='zero', wealth=None):
        super().__init__()
        if not 0 <= player < n:
            raise ValueError('Invalid player index')
        if not (math.isfinite(cost) and cost > 0):
            raise ValueError('cost must be positive and finite')
        if not (math.isfinite(initial_rate) and initial_rate >= 0):
            raise ValueError('initial_rate must be finite and nonnegative')
        self.n, self.player, self.cost = n, player, float(cost)
        self.wealth = _wealth(wealth)
        self.cap = None
        self.register_buffer('initial_latent', torch.tensor(initial_rate ** (1. / 3.), dtype=torch.float64))
        self.residual = actor_body(2 * n, width, body)
        _start(self.residual, init, initial_rate)

    def latent(self, t, x):
        if x.shape[-1] != self.n:
            raise ValueError('Actor expects the complete joint state')
        t = time_column(t, x)
        output = self.residual(t.reshape(-1, 1), wealth_features(x.reshape(-1, self.n), True, self.wealth))
        latent = (self.initial_latent + output).reshape(t.shape)
        if not torch.isfinite(latent).all():
            raise FloatingPointError('Spending-rate actor produced nonfinite latent values')
        return latent

    def spending_rate(self, t, x):
        return self.latent(t, x).clamp_min(0.).pow(3)

    def forward(self, t, x):
        own = x[..., self.player:self.player + 1]
        return self.spending_rate(t, x) * own / self.cost

    def latent_to_action(self, latent, x):
        """Effort for given latent values (same operations as forward)."""
        return latent.clamp_min(0.).pow(3) * x[..., self.player:self.player + 1] / self.cost

    def action_to_latent(self, action, x, *, exit_margin):
        """Latent label for a signed physical effort target (exit labels >= -exit_margin)."""
        rate = self.cost * action / x[..., self.player:self.player + 1]
        latent = rate.sign() * rate.abs().pow(1. / 3.)
        return latent.clamp_min(-exit_margin)


class EffortActor(nn.Module):
    """Uncapped effort a = max(z, 0)^3 for models with unrestricted wealth (general linear).

    Unlike SpendingRateActor, the effort does not scale with wealth (wealth may be
    negative), and the inputs are (t, x) without log features. Exact zero for
    z <= 0; no action cap.
    """
    regression_space = 'signed cube-root latent of the effort a; a = max(z,0)^3'

    def __init__(self, n, player, width=64, initial_action=.8, *, body='default', init='zero', wealth=None):
        super().__init__()
        if not 0 <= player < n:
            raise ValueError('Invalid player index')
        if not (math.isfinite(initial_action) and initial_action >= 0):
            raise ValueError('initial_action must be finite and nonnegative')
        self.n, self.player = n, player
        self.wealth = _wealth(wealth)
        self.cap = None
        self.register_buffer('initial_latent', torch.tensor(initial_action ** (1. / 3.), dtype=torch.float64))
        self.residual = actor_body(n, width, body)
        _start(self.residual, init, initial_action)

    def latent(self, t, x):
        if x.shape[-1] != self.n:
            raise ValueError('Actor expects the complete joint state')
        t = time_column(t, x)
        output = self.residual(t.reshape(-1, 1), wealth_features(x.reshape(-1, self.n), False, self.wealth))
        latent = (self.initial_latent + output).reshape(t.shape)
        if not torch.isfinite(latent).all():
            raise FloatingPointError('Effort actor produced nonfinite latent values')
        return latent

    def forward(self, t, x):
        return self.latent(t, x).clamp_min(0.).pow(3)

    def latent_to_action(self, latent, x):
        """Effort for given latent values (same operations as forward)."""
        return latent.clamp_min(0.).pow(3)

    def action_to_latent(self, action, x, *, exit_margin):
        """Latent label for a signed physical effort target (exit labels >= -exit_margin)."""
        latent = action.sign() * action.abs().pow(1. / 3.)
        return latent.clamp_min(-exit_margin)


class _PositiveExpActor(nn.Module):
    """Positive actor without latent structure (fictitious-play package 20261121c).

    A plain feed-forward network f = W2 (tanh(z) + z) + b2, z = W1 [t, features] + b1,
    gives the log of the actor's native quantity q (effort, or the CRRA spending
    rate): q = exp(min(f, log cap)) > 0. There is no exact zero and no initial-action
    parameter: the last layer starts at zero, so the starting policy is q = 1.
    Training labels are log(clip(q*, floor, cap)): a zero or negative target is
    labelled at the floor, so exits stay finite. ``cap`` is a numerical safeguard,
    not a model constraint. ``latent`` returns f (the log-space regression variable).
    """
    log_space_labels = True
    features_log = False
    regression_space = 'log of the native quantity; q = exp(min(f, log cap))'

    def _setup(self, n, player, width, floor, cap, body='default', init='zero', wealth=None):
        if not 0 <= player < n:
            raise ValueError('Invalid player index')
        if not (math.isfinite(floor) and math.isfinite(cap) and 0 < floor < cap):
            raise ValueError('floor and cap must be finite with 0 < floor < cap')
        self.n, self.player = n, player
        self.wealth = _wealth(wealth)
        self.cap = None                      # no model action cap (interface of the uncapped actors)
        self.floor, self.native_cap = float(floor), float(cap)
        self.log_floor, self.log_cap = math.log(floor), math.log(cap)
        # Kept at zero (exp(0) = 1); present so ensembles stack every member alike.
        self.register_buffer('initial_latent', torch.zeros((), dtype=torch.float64))
        inputs = 2 * n if self.features_log else n
        self.residual = actor_body(inputs, width, body)
        # 'zero': start at q = exp(0) = 1 (or exp(initial_latent)); 'default': random start near 1.
        _start(self.residual, init, 0)

    def latent(self, t, x):
        if x.shape[-1] != self.n:
            raise ValueError('Actor expects the complete joint state')
        t = time_column(t, x)
        output = self.residual(t.reshape(-1, 1),
                               wealth_features(x.reshape(-1, self.n), self.features_log, self.wealth))
        latent = (self.initial_latent + output).reshape(t.shape)
        if not torch.isfinite(latent).all():
            raise FloatingPointError('Exponential actor produced nonfinite log outputs')
        return latent

    def native(self, latent):
        return latent.clamp_max(self.log_cap).exp()

    def native_to_latent(self, quantity):
        return quantity.clamp(self.floor, self.native_cap).log()

    def log_effort_threshold(self, effort, x):
        """log of the native quantity at physical effort `effort` (> 0), WITHOUT the label floor and cap: the
        one-sided near-zero threshold of package 20261129a (effort for ExpEffortActor, c effort / x_i for
        ExpRateActor)."""
        return self._native_of_effort(torch.full_like(x[..., :1], float(effort)), x).log()


class ExpEffortActor(_PositiveExpActor):
    """Effort a = exp(min(f, log cap)) for models with unrestricted wealth (CARA, linear); inputs (t, x)."""
    regression_space = 'log effort; a = exp(min(f, log cap))'

    def __init__(self, n, player, width=64, floor=1e-4, cap=50., *, body='default', init='zero', wealth=None):
        super().__init__()
        self._setup(n, player, width, floor, cap, body, init, wealth)

    def forward(self, t, x):
        return self.native(self.latent(t, x))

    def latent_to_action(self, latent, x):
        return self.native(latent)

    def log_action(self, latent, x):
        """log of latent_to_action, computed without exp (the Poisson actor loss)."""
        return latent.clamp_max(self.log_cap)

    def _native_of_effort(self, effort, x):
        return effort

    def action_to_latent(self, action, x, *, exit_margin=None):
        """Log label of a signed effort target; targets <= floor get log(floor)."""
        return self.native_to_latent(action)


class ExpRateActor(_PositiveExpActor):
    """CRRA: spending rate u = exp(min(f, log cap)), effort a = u x_i / c_i; inputs (t, x, log x).

    rate_scale xbar (package 20261208a; default 1): the native quantity is u xbar = c a xbar / x, so effort is
    a = q x_i / (c_i xbar); with wealth near xbar, q is the spending per unit time c a, as u is for wealth near 1."""
    features_log = True
    regression_space = 'log spending rate u = c a / x; u = exp(min(f, log cap))'

    def __init__(self, n, player, cost, width=64, floor=1e-4, cap=50., *, body='default', init='zero', wealth=None,
                 rate_scale=1.):
        super().__init__()
        if not (math.isfinite(cost) and cost > 0):
            raise ValueError('cost must be positive and finite')
        if not (math.isfinite(rate_scale) and rate_scale > 0):
            raise ValueError('rate_scale must be positive and finite')
        self.cost = float(cost)
        self.rate_scale = float(rate_scale)
        # c xbar (= c when xbar = 1): native quantity = c xbar a / x.
        self.rate_denominator = self.cost * self.rate_scale
        self._setup(n, player, width, floor, cap, body, init, wealth)

    def spending_rate(self, t, x):
        """The spending rate u = c a / x (the native quantity divided by rate_scale)."""
        return self.native(self.latent(t, x)) / self.rate_scale

    def forward(self, t, x):
        return self.native(self.latent(t, x)) * x[..., self.player:self.player + 1] / self.rate_denominator

    def latent_to_action(self, latent, x):
        return self.native(latent) * x[..., self.player:self.player + 1] / self.rate_denominator

    def log_action(self, latent, x):
        """log of latent_to_action, computed without exp (the Poisson actor loss)."""
        return (latent.clamp_max(self.log_cap) + x[..., self.player:self.player + 1].log()
                - math.log(self.rate_denominator))

    def _native_of_effort(self, effort, x):
        return self.rate_denominator * effort / x[..., self.player:self.player + 1]

    def action_to_latent(self, action, x, *, exit_margin=None):
        """Log label of the native quantity of a signed effort target (values <= floor get log(floor))."""
        return self.native_to_latent(self.rate_denominator * action / x[..., self.player:self.player + 1])


class PolicyProfile(nn.Module):
    def __init__(self, actors):
        super().__init__()
        self.actors = nn.ModuleList(actors)

    def forward(self, t, x):
        return torch.cat([actor(t, x) for actor in self.actors], dim=-1)


def action_direction(game, player, actions, own_gradient, jumps):
    """Unilateral partial-action Hamiltonian derivative, including EVERY jump.

    Opponents' policy functions are held fixed. Their future feedback response
    is encoded in V_i; no derivative through simulated paths is taken here.
    """
    total = actions.sum(dim=-1, keepdim=True)
    if (total <= 0).any():
        raise ValueError('The action derivative requires positive total effort')
    own_action = actions[..., player:player + 1]
    own_jump = jumps[..., player:player + 1]
    other_weighted_jumps = (actions * jumps).sum(dim=-1, keepdim=True) - own_action * own_jump
    return (-game.config.costs[player] * own_gradient
            + game.config.block_rate / total.square()
            * ((total - own_action) * own_jump - other_weighted_jumps))

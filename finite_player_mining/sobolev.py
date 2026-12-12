"""Physical-coordinate Sobolev critic losses and constant-policy references.

Analytic values are evaluation references only. Critic labels remain realized
terminal returns, and fitted scores are fixed coefficients in the critic loss.
Derivative helpers assume each network output depends only on its own row;
batch normalization or other operations coupling samples are not supported.
"""

import math

import torch
from torch import nn

from .model import MiningGame
from .networks import ValueCritic, action_direction, wealth_features

SOBOLEV_FORMS = ('raw', 'residual', 'residual_log')
SOBOLEV_WEIGHTS = ('cutoff', 'utility')


def parse_sobolev_form(form):
    """A Sobolev form: one of SOBOLEV_FORMS, optionally followed by modifiers (package 20261202b), joined by '+':

    'cut:C:K'  (residual only) weight w(x_j) = 1 / (1 + (C / x_j)^K) on coordinate j of the gradient error;
    'utility'  (residual only) weight w(x_j) = x_j^(2 gamma_j), gamma_j the risk aversion of player j;
    'cv'       (residual or residual_log) control variate: the critic's own residual, detached, as a baseline.

    e.g. 'residual+cut:0.5:4+cv'. Returns dict(base, weight, cutoff, power, cv)."""
    if not isinstance(form, str):
        raise ValueError('sobolev_form must be a string')
    parts = form.split('+')
    base = parts[0]
    if base not in SOBOLEV_FORMS:
        raise ValueError(f'sobolev_form must start with one of {SOBOLEV_FORMS}')
    weight = cutoff = power = None
    cv = False
    for modifier in parts[1:]:
        if modifier == 'cv' and not cv:
            cv = True
        elif modifier == 'utility' and weight is None:
            weight = 'utility'
        elif modifier.startswith('cut:') and weight is None:
            fields = modifier.split(':')
            if len(fields) != 3:
                raise ValueError("a cutoff modifier is 'cut:C:K'")
            try:
                cutoff, power = float(fields[1]), float(fields[2])
            except ValueError:
                raise ValueError("a cutoff modifier is 'cut:C:K' with numbers C, K") from None
            if not (math.isfinite(cutoff) and cutoff > 0 and math.isfinite(power) and power > 0):
                raise ValueError('cutoff C and power K must be finite and positive')
            weight = 'cutoff'
        else:
            raise ValueError(f'unknown or repeated Sobolev form modifier {modifier!r}')
    if weight is not None and base != 'residual':
        raise ValueError('Sobolev weights apply to the physical residual form only')
    if cv and base == 'raw':
        raise ValueError('the control variate needs a residual form')
    return dict(base=base, weight=weight, cutoff=cutoff, power=power, cv=cv)


def is_sobolev_form(form):
    try:
        parse_sobolev_form(form)
    except ValueError:
        return False
    return True


def sobolev_weights(spec, game, x):
    """Diagonal weights w_j(x_j) [Q,n] and their derivatives w_j'(x_j) for a parsed form with a weight."""
    if (x <= 0).any():
        raise ValueError('Sobolev weights need strictly positive wealth (general CRRA model)')
    if spec['weight'] == 'cutoff':
        # w = 1 / (1 + (C / x)^K) = sigmoid(u), u = K (log x - log C), and w' = K w (1 - w) / x with
        # 1 - w = sigmoid(-u): accurate and finite for any x > 0.
        u = spec['power'] * (x.log() - math.log(spec['cutoff']))
        weight = torch.sigmoid(u)
        return weight, spec['power'] * weight * torch.sigmoid(-u) / x
    if spec['weight'] == 'utility':
        gammas = torch.as_tensor(tuple(game.config.risk_aversions), dtype=x.dtype, device=x.device)
        if gammas.shape != (x.shape[1],):
            raise ValueError('utility weights need one risk aversion per player')
        return x ** (2 * gammas), 2 * gammas * x ** (2 * gammas - 1)
    raise ValueError(f"unknown Sobolev weight {spec['weight']!r}")


def weighted_sobolev_integrand(gradient, diagonal, score, target, weight=None, weight_derivative=None,
                               baseline=None):
    """Per-sample residual Sobolev term with a diagonal weight W = diag(w_j(x_j)) and an optional control variate.

    gradient, diagonal: dR/dx_j and d^2R/dx_j^2 [Q,n]; score [Q,n]; target = Y - g [Q,1]; weight, weight_derivative
    [Q,n] (None: W = I). Without baseline the integrand is
        grad R^T W grad R + 2 (Y - g) (div(W grad R) + (W grad R) . s),  div(W grad R) = sum_j (w_j R_jj + w_j' R_j),
    whose mean is E|grad R - grad h|_W^2 - E|grad h|_W^2 (h = E[Y - g | t, x]) with the exact score. baseline =
    (R_bar [Q,1], grad R_bar [Q,n]), detached values of the critic's residual: (Y - g) becomes (Y - g - R_bar) and
    -2 grad R_bar^T W grad R is added, which leaves the mean unchanged, because E[R_bar (div(W grad R) + (W grad R) . s)]
    = -E[grad R_bar^T W grad R] by integration by parts."""
    if weight is None:
        weight, weight_derivative = torch.ones_like(gradient), torch.zeros_like(gradient)
    quadratic = (weight * gradient.square()).sum(dim=1, keepdim=True)
    linear = (weight * diagonal + weight_derivative * gradient + weight * gradient * score).sum(dim=1, keepdim=True)
    if baseline is None:
        return quadratic + 2 * target * linear
    value, gradient_bar = baseline
    return (quadratic + 2 * (target - value) * linear
            - 2 * (weight * gradient_bar * gradient).sum(dim=1, keepdim=True))


def _critic_features(critic, state):
    """The wealth inputs of the critic's correction network (its own standardization, if any)."""
    if callable(getattr(critic, 'features', None)):
        return critic.features(state)
    return wealth_features(state, getattr(critic, 'log_features', False))


def _inputs(t, x, n=None):
    if not isinstance(x, torch.Tensor) or x.ndim != 2 or min(x.shape) < 1:
        raise ValueError('states must be a nonempty tensor with shape [Q,n]')
    if not torch.is_floating_point(x) or not torch.isfinite(x).all():
        raise ValueError('states must be finite floating-point values')
    if n is not None and x.shape[1] != n:
        raise ValueError(f'states must have shape [Q,{n}]')
    t = torch.as_tensor(t, dtype=x.dtype, device=x.device)
    if t.ndim == 0:
        t = t.expand(x.shape[0], 1)
    elif t.shape == (x.shape[0],):
        t = t[:, None]
    elif t.shape != (x.shape[0], 1):
        raise ValueError('times must be scalar, [Q], or [Q,1]')
    if not torch.isfinite(t).all():
        raise ValueError('times must be finite')
    return t, x


def _output(value, x, columns, name):
    if not isinstance(value, torch.Tensor) or value.shape != (x.shape[0], columns):
        raise ValueError(f'{name} must have shape [Q,{columns}]')
    if not torch.isfinite(value).all():
        raise FloatingPointError(f'{name} contains nonfinite values')
    return value


def _gradient(value, state, *, create_graph):
    """Return structural zeros without masking unrelated autograd errors."""
    if not value.requires_grad:
        return torch.zeros_like(state)
    gradient, = torch.autograd.grad(
        value.sum(), state, create_graph=create_graph, retain_graph=True,
        allow_unused=True,
    )
    return torch.zeros_like(state) if gradient is None else gradient


def spatial_derivatives(critic, t, x, create_graph=True):
    """Return full value [Q,1], spatial gradient [Q,n], and trace [Q,1].

    The physical state becomes a fresh AD leaf, isolating simulated paths.
    Set ``create_graph=False`` for detached evaluation outputs. With True,
    both input derivatives retain their dependence on critic parameters.
    """
    t, x = _inputs(t, x)
    with torch.enable_grad():
        state = x.detach().clone().requires_grad_(True)
        value = _output(critic(t.detach(), state), state, 1, 'critic value')
        gradient = _gradient(value, state, create_graph=True)
        diagonal = [
            _gradient(gradient[:, k], state, create_graph=create_graph)[:, k:k + 1]
            for k in range(state.shape[1])
        ]
        laplacian = torch.stack(diagonal, dim=0).sum(dim=0)
    result = value, gradient, laplacian
    return result if create_graph else tuple(item.detach() for item in result)


def spatial_derivatives_diagonal(function, t, x):
    """Value [Q,1], spatial gradient [Q,n] and the diagonal second derivatives [Q,n] (graph kept for parameters)."""
    t, x = _inputs(t, x)
    with torch.enable_grad():
        state = x.detach().clone().requires_grad_(True)
        value = _output(function(t.detach(), state), state, 1, 'critic value')
        gradient = _gradient(value, state, create_graph=True)
        diagonal = torch.cat([
            _gradient(gradient[:, k], state, create_graph=True)[:, k:k + 1]
            for k in range(state.shape[1])
        ], dim=1)
    return value, gradient, diagonal


def critic_objective(critic, t, x, y, *, sobolev_weight=0., score=None,
                     sobolev_form='raw'):
    """Terminal-return MSE plus the signed, unsquared Sobolev identity term.

    A zero weight takes the original MSE branch without evaluating a score or
    any input derivatives. Times, states, labels, and score outputs are fixed
    data; only critic parameters receive gradients from this objective.

    ``raw`` uses the full value and terminal return. ``residual`` requires a
    ValueCritic and applies the identity to its correction R=(T-t)N and Y-g.
    Its MC term is unchanged. With the exact density score the two forms have
    the same population parameter gradient, but finite-batch gradients and
    biases from an approximate score need not agree.

    ``residual_log`` (strictly positive wealth, a LogScoreNetwork score) is the
    residual form in log-wealth coordinates z = log x: derivatives of R with
    respect to z and the log-coordinate score s_z = grad_z log rho_z, so that
    S = E[|grad_z R|^2 + 2 (Y - g)(Delta_z R + grad_z R . s_z)]. With the exact
    score, S + E|grad_z h|^2 = E|grad_z R - grad_z h|^2 (h = E[Y - g | t, x]),
    a gradient norm weighted by x_j^2 in physical terms: the same minimizer
    R = h as the other forms, without the 1/x factors that the physical score
    (s_z - 1)/x and physical derivatives carry at low wealth.
    """
    if not math.isfinite(sobolev_weight) or sobolev_weight < 0:
        raise ValueError('sobolev_weight must be finite and nonnegative')
    spec = parse_sobolev_form(sobolev_form)
    t, x = _inputs(t, x)
    t, x = t.detach(), x.detach()
    y = torch.as_tensor(y, dtype=x.dtype, device=x.device).detach()
    if y.shape == (x.shape[0],):
        y = y[:, None]
    _output(y, x, 1, 'terminal-return targets')
    relative = getattr(critic, 'relative', False)
    if sobolev_weight == 0:
        value = _output(critic(t, x), x, 1, 'critic value')
        if relative:
            mc = ((value - y) / critic.regression_scale(x)).square().mean()
        else:
            mc = (value - y).square().mean()
        return {'loss': mc, 'mc': mc, 'sobolev': mc.new_zeros(())}
    if score is None or not callable(score):
        raise ValueError('a callable score is required for positive sobolev_weight')
    if relative and sobolev_form != 'residual':
        raise ValueError('the relative and scaled critics (packages 20261208a, 20261209a) take the residual Sobolev '
                         'form in physical coordinates only')
    if spec['weight'] is not None or spec['cv']:
        return _modified_objective(critic, t, x, y, sobolev_weight, score, spec)
    if sobolev_form == 'raw':
        value, gradient, laplacian = spatial_derivatives(critic, t, x)
        sobolev_target = y
    elif sobolev_form == 'residual_log':
        if not isinstance(critic, ValueCritic):
            raise TypeError('residual_log Sobolev form requires a ValueCritic')
        if not callable(getattr(score, 'log_score', None)):
            raise TypeError('residual_log Sobolev form requires a log-coordinate score (LogScoreNetwork)')
        if (x <= 0).any():
            raise ValueError('residual_log Sobolev form requires strictly positive wealth')
        value = _output(critic(t, x), x, 1, 'critic value')
        z = x.log()

        def residual_of_z(tt, state):
            return (critic.horizon - tt) * critic.correction(tt, _critic_features(critic, state.exp()))

        _, gradient, laplacian = spatial_derivatives(residual_of_z, t, z)
        with torch.no_grad():
            terminal = critic.game.terminal_cost(x)[:, critic.player:critic.player + 1]
            coefficient = _output(score.log_score(t, z), x, x.shape[1], 'log-coordinate score').detach()
        sobolev_target = y - terminal
        mc = (value - y).square().mean()
        return _with_sobolev(mc, sobolev_weight, gradient, laplacian, coefficient, sobolev_target)
    else:
        if not isinstance(critic, ValueCritic):
            raise TypeError('residual Sobolev form requires a ValueCritic')
        value = _output(critic(t, x), x, 1, 'critic value')

        def residual(tt, state):
            # Evaluate R directly: subtracting g from the full value can lose
            # a small correction and its derivatives in the exponential tails.
            return (critic.horizon - tt) * critic.correction(tt, _critic_features(critic, state))

        _, gradient, laplacian = spatial_derivatives(residual, t, x)
        with torch.no_grad():
            terminal = critic.game.terminal_cost(x)[:, critic.player:critic.player + 1]
        sobolev_target = y - terminal
    with torch.no_grad():
        coefficient = _output(score(t, x), x, x.shape[1], 'score').detach()
    if relative:
        # V = g (1 + R) (RelativeValueCritic, scale g) or V = g + s R (ScaledValueCritic, scale s = g' / g'(xbar)):
        # R is regressed on (Y - g) / scale, so the identity takes that target (h = E[(Y - g) / scale | t, x]).
        scale = critic.regression_scale(x)
        mc = ((value - y) / scale).square().mean()
        return _with_sobolev(mc, sobolev_weight, gradient, laplacian, coefficient, sobolev_target / scale)
    mc = (value - y).square().mean()
    return _with_sobolev(mc, sobolev_weight, gradient, laplacian, coefficient, sobolev_target)


def _modified_objective(critic, t, x, y, sobolev_weight, score, spec):
    """Package 20261202b: the residual forms with a diagonal weight (physical coordinates) and/or the control
    variate (physical or log coordinates); see weighted_sobolev_integrand."""
    if not isinstance(critic, ValueCritic):
        raise TypeError('the weighted and control-variate Sobolev forms require a ValueCritic')
    value = _output(critic(t, x), x, 1, 'critic value')
    if spec['base'] == 'residual_log':
        if not callable(getattr(score, 'log_score', None)):
            raise TypeError('residual_log Sobolev forms require a log-coordinate score (LogScoreNetwork)')
        if (x <= 0).any():
            raise ValueError('residual_log Sobolev forms require strictly positive wealth')
        z = x.log()

        def residual_of_z(tt, state):
            return (critic.horizon - tt) * critic.correction(tt, _critic_features(critic, state.exp()))

        residual, gradient, diagonal = spatial_derivatives_diagonal(residual_of_z, t, z)
        with torch.no_grad():
            coefficient = _output(score.log_score(t, z), x, x.shape[1], 'log-coordinate score').detach()
        weight = weight_derivative = None
    else:
        def residual_of_x(tt, state):
            return (critic.horizon - tt) * critic.correction(tt, _critic_features(critic, state))

        residual, gradient, diagonal = spatial_derivatives_diagonal(residual_of_x, t, x)
        with torch.no_grad():
            coefficient = _output(score(t, x), x, x.shape[1], 'score').detach()
        weight, weight_derivative = (sobolev_weights(spec, critic.game, x) if spec['weight'] is not None
                                     else (None, None))
    with torch.no_grad():
        terminal = critic.game.terminal_cost(x)[:, critic.player:critic.player + 1]
    baseline = (residual.detach(), gradient.detach()) if spec['cv'] else None
    integrand = weighted_sobolev_integrand(gradient, diagonal, coefficient, y - terminal, weight, weight_derivative,
                                           baseline)
    sobolev = integrand.mean()
    mc = (value - y).square().mean()
    return {'loss': mc + sobolev_weight * sobolev, 'mc': mc, 'sobolev': sobolev}


def _with_sobolev(mc, sobolev_weight, gradient, laplacian, coefficient, sobolev_target):
    correction = laplacian + (gradient * coefficient).sum(dim=1, keepdim=True)
    sobolev = (gradient.square().sum(dim=1, keepdim=True)
               + 2 * sobolev_target * correction).mean()
    return {'loss': mc + sobolev_weight * sobolev, 'mc': mc, 'sobolev': sobolev}


def _constant_actions(game, actions):
    if not isinstance(game, MiningGame) or game.config.terminal_cost_kind != 'cara':
        raise ValueError('constant Sobolev references require a CARA MiningGame')
    if game.config.initial_std <= 0:
        raise ValueError('constant Sobolev references require positive initial_std')
    if callable(actions):
        raise ValueError('actions must be a fixed vector, not a feedback policy')
    actions = torch.as_tensor(actions, dtype=torch.float64).detach().clone()
    if actions.shape != (game.n,):
        raise ValueError(f'constant actions must have shape [{game.n}]')
    if not torch.isfinite(actions).all() or (actions < 0).any() or actions.sum() <= 0:
        raise ValueError('constant actions must be finite, nonnegative, with positive total')
    return actions


def _reference_inputs(game, t, x):
    t, x = _inputs(t, x, game.n)
    if (t < 0).any() or (t > game.config.horizon).any():
        raise ValueError('reference times must lie in [0,horizon]')
    return t, x


class ReferenceScore:
    """Gaussian--Poisson joint score for one constant CARA action profile.

    Each independent marginal sums counts k=0,...,truncation in log space.
    This factorization does not apply to general feedback policies. A small
    omitted Poisson mass is not a uniform score-error guarantee in far tails.
    """

    def __init__(self, game, actions, truncation=20):
        self.game = game
        self.actions = _constant_actions(game, actions)
        if isinstance(truncation, bool) or not isinstance(truncation, int) or truncation < 0:
            raise ValueError('truncation must be a nonnegative integer')
        self.truncation = truncation

    def _mixture(self, t, x):
        t, x = _reference_inputs(self.game, t, x)
        config = self.game.config
        actions = self.actions.to(dtype=x.dtype, device=x.device)
        rates = self.game.intensities(actions)
        costs = x.new_tensor(config.costs)
        counts = torch.arange(self.truncation + 1, dtype=x.dtype, device=x.device)
        means = (config.initial_mean - t * costs * actions).unsqueeze(-1) + config.reward * counts
        residuals = x.unsqueeze(-1) - means
        poisson_mean = (t * rates).unsqueeze(-1)
        log_weights = (counts * poisson_mean.clamp_min(torch.finfo(x.dtype).tiny).log()
                       - poisson_mean - torch.lgamma(counts + 1))
        zero_weights = torch.where(counts == 0, torch.zeros_like(counts),
                                   torch.full_like(counts, -torch.inf))
        log_weights = torch.where(poisson_mean == 0, zero_weights, log_weights)
        log_gaussian = (-.5 * (residuals / config.initial_std).square()
                        - math.log(config.initial_std * math.sqrt(2 * math.pi)))
        return residuals, log_weights + log_gaussian

    def __call__(self, t, x):
        residuals, components = self._mixture(t, x)
        posterior = torch.softmax(components, dim=-1)
        return -(posterior * residuals).sum(dim=-1) / self.game.config.initial_std ** 2

    def log_density(self, t, x):
        """Joint log-density [Q,1] for the same truncated marginal mixtures."""
        _, components = self._mixture(t, x)
        return torch.logsumexp(components, dim=-1).sum(dim=-1, keepdim=True)


def _score_wealth(wealth):
    if wealth is None:
        return None
    center, spread = (float(v) for v in wealth)
    if not (math.isfinite(center) and math.isfinite(spread) and center > 0 and spread > 0):
        raise ValueError('wealth standardization needs a finite positive reference wealth and spread')
    return center, spread


class ScoreNetwork(nn.Module):
    """A shared time-conditioned, signed score in physical coordinates.

    wealth = (xbar, s) (package 20261208a): the network learns the score of the standardized wealth
    y = (x - xbar) / s, and forward returns the physical score grad_y log rho_y / s; None: raw wealth."""

    def __init__(self, n, width=64, *, wealth=None):
        super().__init__()
        if (isinstance(n, bool) or not isinstance(n, int) or n < 1
                or isinstance(width, bool) or not isinstance(width, int) or width < 1):
            raise ValueError('n and width must be positive integers')
        self.n = n
        self.wealth = _score_wealth(wealth)
        self.network = nn.Sequential(
            nn.Linear(n + 1, width), nn.Tanh(),
            nn.Linear(width, width), nn.Tanh(), nn.Linear(width, n),
        ).double()

    def forward(self, t, x):
        t, x = _inputs(t, x, self.n)
        if self.wealth is None:
            return self.network(torch.cat((t, x), dim=1))
        center, spread = self.wealth
        return self.network(torch.cat((t, (x - center) / spread), dim=1)) / spread


class LogScoreNetwork(nn.Module):
    """Score of the physical-wealth density, learned in log-wealth coordinates.

    For z = log x, rho_x(x) = rho_z(z) / prod_j x_j, hence
    d/dx_j log rho_x = (d/dz_j log rho_z(z) - 1) / x_j. The network represents
    the smooth log-coordinate score s_z(t, z) and is trained by implicit score
    matching on z; ``forward`` returns the physical score used by the critic.
    Requires strictly positive wealth (general CRRA model).
    """

    def __init__(self, n, width=64, *, wealth=None):
        super().__init__()
        if (isinstance(n, bool) or not isinstance(n, int) or n < 1
                or isinstance(width, bool) or not isinstance(width, int) or width < 1):
            raise ValueError('n and width must be positive integers')
        self.n = n
        # wealth = (xbar, s) (package 20261208a): the network learns the score of y = (z - log xbar) xbar / s and
        # log_score returns it times xbar / s (the score in z); None: z itself.
        self.wealth = _score_wealth(wealth)
        self.network = nn.Sequential(
            nn.Linear(n + 1, width), nn.Tanh(),
            nn.Linear(width, width), nn.Tanh(), nn.Linear(width, n),
        ).double()

    def log_score(self, t, z):
        t, z = _inputs(t, z, self.n)
        if self.wealth is None:
            return self.network(torch.cat((t, z), dim=1))
        center, spread = self.wealth
        scale = center / spread
        return self.network(torch.cat((t, (z - math.log(center)) * scale), dim=1)) * scale

    def forward(self, t, x):
        t, x = _inputs(t, x, self.n)
        if (x <= 0).any():
            raise ValueError('LogScoreNetwork requires strictly positive wealth')
        return (self.log_score(t, x.log()) - 1.) / x

    def matching_loss(self, t, x):
        """Implicit score matching for the log-wealth density."""
        t, x = _inputs(t, x, self.n)
        if (x <= 0).any():
            raise ValueError('LogScoreNetwork requires strictly positive wealth')
        return score_matching_loss(self.log_score, t, x.log())


def score_matching_loss(score, t, x):
    """Mean half squared score norm plus spatial divergence, with parameter AD."""
    t, x = _inputs(t, x)
    with torch.enable_grad():
        state = x.detach().clone().requires_grad_(True)
        value = _output(score(t.detach(), state), state, state.shape[1], 'score')
        divergence = torch.stack([
            _gradient(value[:, k], state, create_graph=True)[:, k]
            for k in range(state.shape[1])
        ], dim=1).sum(dim=1)
        return (.5 * value.square().sum(dim=1) + divergence).mean()


def constant_reference(game, actions, player, t, x):
    """Evaluation-only CARA value, full derivatives, jumps, and actor direction."""
    actions = _constant_actions(game, actions)
    t, x = _reference_inputs(game, t, x)
    if not 0 <= player < game.n:
        raise ValueError('invalid player index')
    actions = actions.to(dtype=x.dtype, device=x.device)
    value = game.constant_values(t, x, actions)[:, player:player + 1]
    gamma = game.config.risk_aversions[player]
    own_coordinate = torch.nn.functional.one_hot(
        torch.tensor(player, device=x.device), num_classes=game.n,
    ).to(dtype=x.dtype)
    gradient = -gamma * value * own_coordinate
    laplacian = gamma ** 2 * value
    jumps = math.expm1(-gamma * game.config.reward) * value * own_coordinate
    direction = action_direction(game, player, actions.expand_as(x),
                                 gradient[:, player:player + 1], jumps)
    return dict(value=value, gradient=gradient, laplacian=laplacian,
                jumps=jumps, direction=direction)

from __future__ import annotations

from dataclasses import dataclass, replace
import math

import torch


# General CRRA initial wealth (package 20261203b): lognormal with mean 1 and standard deviation 0.5, the scale of
# the CARA and linear initial law N(1, 0.5^2): log-sd sqrt(log(1 + 0.5^2)), median exp(-log-sd^2 / 2).
# Before 20261203b: median 0.5, log-sd 0.75.
CRRA_INITIAL_LOG_STD = math.sqrt(math.log(1.25))
CRRA_INITIAL_MEDIAN = math.exp(-0.5 * math.log(1.25))
# General CRRA low-wealth penalty (package 20261204a): the terminal utility is
# U(x) - M ((L - x)_+ / L)^4 with M = CRRA_RUIN_PENALTY and L = CRRA_RUIN_THRESHOLD. It equals the power utility
# for x >= L, is continuous with three continuous derivatives at L, increasing and concave, and tends to
# U(0) - M as x -> 0. Before 20261204a: no penalty.
CRRA_RUIN_PENALTY = 10.0
CRRA_RUIN_THRESHOLD = 0.2


def with_ruin_penalty(config: GameConfig, ruin_penalty: float | None = None,
                      ruin_threshold: float | None = None) -> GameConfig:
    """config with the low-wealth penalty M = ruin_penalty below L = ruin_threshold (package 20261204b: the
    --ruin-penalty and --ruin-threshold options); both None: config unchanged. Both or neither. M > 0 needs L > 0
    (general CRRA game only); M = 0 with L = 0 is the game without the penalty (package 20261203b). MiningGame and
    FDGame check the values again."""
    if (ruin_penalty is None) != (ruin_threshold is None):
        raise ValueError("give the low-wealth penalty M and threshold L together (both or neither)")
    if ruin_penalty is None:
        return config
    values = []
    for name, value in (("ruin_penalty", ruin_penalty), ("ruin_threshold", ruin_threshold)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and nonnegative")
        values.append(float(value))
    penalty, threshold = values
    if (penalty > 0) != (threshold > 0):
        raise ValueError("ruin_threshold must be positive when ruin_penalty > 0, and 0 when ruin_penalty = 0")
    if penalty > 0 and not is_general_crra(config):
        raise ValueError("the low-wealth penalty is for the general CRRA model only")
    return replace(config, ruin_penalty=penalty, ruin_threshold=threshold)


def with_crra_parameters(config: GameConfig, costs=None, risk_aversions=None, reward=None,
                         block_rate=None) -> GameConfig:
    """config with other costs and/or relative risk aversions (package 20261204c: the --costs and --risk-aversions
    options of the general CRRA game); None keeps the preset's. One value per player; costs finite and positive,
    risk aversions in (0, 1) (the power utility of the general CRRA game). Package 20261210a: also the reward r of
    a block and the block rate K (--reward, --block-rate; finite and positive; None keeps the preset's 0.5 and 2),
    e.g. the parameters of Li, Reppen and Sircar (2024) in units of 90 days. MiningGame and FDGame check again.
    The general CRRA game only (the FD scripts); with_game_parameters also takes the CARA game."""
    if costs is None and risk_aversions is None and reward is None and block_rate is None:
        return config
    if not is_general_crra(config):
        raise ValueError("costs, risk aversions, the reward and the block rate can be set for the general CRRA "
                         "model only")
    return with_game_parameters(config, costs, risk_aversions, reward, block_rate)


def is_cara_euler(config: GameConfig) -> bool:
    """The CARA games of fictitious play (four_player_participation, ten_player_participation): exponential utility,
    Euler drift, no action cap."""
    return (config.terminal_cost_kind == "cara" and config.drift_scheme == "euler" and config.action_caps is None)


def with_game_parameters(config: GameConfig, costs=None, risk_aversions=None, reward=None,
                         block_rate=None) -> GameConfig:
    """with_crra_parameters for the general CRRA game and, from package 20261210b, the CARA game: other costs,
    risk aversions, reward r and block rate K (None keeps the preset's). One value per player; costs, reward and
    block rate finite and positive; risk aversions in (0, 1) for CRRA (relative), finite and positive for CARA
    (absolute). Every other game: an error if any is given."""
    if costs is None and risk_aversions is None and reward is None and block_rate is None:
        return config
    crra = is_general_crra(config)
    if not (crra or is_cara_euler(config)):
        raise ValueError("costs, risk aversions, the reward and the block rate can be set for the general CRRA "
                         "and the CARA models only")
    fields = {}
    for name, value in (("reward", reward), ("block_rate", block_rate)):
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive; got {value!r}")
        fields[name] = float(value)
    gamma_ok = (lambda v: 0 < v < 1) if crra else (lambda v: v > 0)
    gamma_text = "in (0, 1)" if crra else "positive (CARA: absolute risk aversion)"
    for name, values, ok in (("costs", costs, lambda v: v > 0), ("risk_aversions", risk_aversions, gamma_ok)):
        if values is None:
            continue
        values = tuple(values)
        if len(values) != len(config.costs):
            raise ValueError(f"{name}: {len(config.costs)} values expected, one per player, got {len(values)}")
        for v in values:
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not ok(v):
                raise ValueError(f"{name}: costs must be finite and positive, risk aversions {gamma_text}; "
                                 f"got {v!r}")
        fields[name] = tuple(float(v) for v in values)
    return replace(config, **fields)


def evenly_spaced(low: float, high: float, count: int) -> tuple[float, ...]:
    """count values from low to high inclusive, evenly spaced."""
    return tuple(low + (high - low) * i / (count - 1) for i in range(count))


def is_general_crra(config: GameConfig) -> bool:
    """The general CRRA game: power utility, no action cap, exponential (no-overdraft) drift; initial law lognormal
    (the presets) or, from package 20261208a, Gaussian (with_initial_wealth)."""
    return (config.terminal_cost_kind == "crra" and config.action_caps is None
            and config.drift_scheme == "exponential" and config.initial_law in ("lognormal", "gaussian"))


def with_initial_wealth(config: GameConfig, mean: float | None = None, std: float | None = None) -> GameConfig:
    """config with every miner's initial wealth N(mean, std^2), independent across miners (package 20261208a: the
    --initial-wealth-mean and --initial-wealth-std options); both None: config unchanged. Both or neither, mean and
    std finite and positive. Also sets reference_wealth = mean and wealth_spread = std (see GameConfig). CARA, the
    general linear game and the general CRRA game (whose wealth must stay positive: mean >= 8 std)."""
    if (mean is None) != (std is None):
        raise ValueError("give the initial wealth mean and standard deviation together (both or neither)")
    if mean is None:
        return config
    values = []
    for name, value in (("initial wealth mean", mean), ("initial wealth standard deviation", std)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")
        values.append(float(value))
    mean, std = values
    kind = config.terminal_cost_kind
    if not (kind in ("cara", "linear") and config.drift_scheme == "euler" and config.action_caps is None
            or is_general_crra(config)):
        raise ValueError("the initial wealth can be set for CARA, the general linear game and the general CRRA "
                         "game only")
    return replace(config, initial_law="gaussian", initial_mean=mean, initial_std=std,
                   reference_wealth=mean, wealth_spread=std)


def initial_median(config: GameConfig) -> float:
    """Median of every miner's initial wealth: initial_mean (Gaussian law), exp(initial_mean) (lognormal law)."""
    if config.initial_law == "gaussian":
        return float(config.initial_mean)
    if config.initial_law == "lognormal":
        return math.exp(config.initial_mean)
    raise ValueError("the shifted-lognormal law has no common median")


def network_wealth(config: GameConfig):
    """(reference wealth, spread) of the networks' standardized inputs, or None: raw inputs (the default)."""
    if config.reference_wealth == 0:
        return None
    return float(config.reference_wealth), float(config.wealth_spread)


def rate_scale(config: GameConfig) -> float:
    """The wealth xbar of the spending-rate actors' native quantity u xbar (1 by default: u itself)."""
    return float(config.reference_wealth) if config.reference_wealth > 0 else 1.0


@dataclass(frozen=True)
class GameConfig:
    horizon: float = 1.0
    block_rate: float = 2.0
    reward: float = 0.5
    costs: tuple[float, ...] = (0.2, 0.3)
    risk_aversions: tuple[float, ...] = (0.25, 0.5)
    initial_mean: float = 1.0
    initial_std: float = 0.5
    terminal_cost_kind: str = "cara"
    mixture_weights: tuple[float, ...] | None = None
    high_risk_aversions: tuple[float, ...] | None = None
    action_caps: tuple[float, ...] | None = None
    wealth_floor: float = 0.1
    initial_law: str = "gaussian"
    # 'euler': x <- x - c a dt (original). 'exponential': the spending rate
    # u = c a / x is frozen on each segment and x <- x exp(-u dt), which keeps
    # wealth strictly positive for every finite policy (general CRRA model).
    drift_scheme: str = "euler"
    # Low-wealth penalty of the general CRRA game (package 20261204a): terminal utility
    # U(x) - ruin_penalty * ((ruin_threshold - x)_+ / ruin_threshold)^4; 0 = none (every other model).
    ruin_penalty: float = 0.0
    ruin_threshold: float = 0.0
    # Package 20261208a (with_initial_wealth): reference wealth xbar > 0 and spread s of initial wealth N(xbar, s^2).
    # The networks see (x - xbar) / s (and, with log features, (log x - log xbar) xbar / s), the spending-rate actors
    # of the general CRRA game learn u xbar = c a xbar / x, and the CARA cost is exp(-gamma (x - xbar)) / gamma: the
    # usual CARA cost times the constant exp(gamma xbar) > 0, which changes no preference, best response or
    # equilibrium. 0 and 1 (default): none of this, as every earlier package.
    reference_wealth: float = 0.0
    wealth_spread: float = 1.0

    @classmethod
    def three_player(cls) -> GameConfig:
        """Keep the original two miners and add an intermediate-cost/risk miner."""
        return cls(costs=(0.2, 0.3, 0.25), risk_aversions=(0.25, 0.5, 0.375))

    @classmethod
    def four_player_participation(cls) -> GameConfig:
        """Heterogeneous participation benchmark; no activity mask is supplied.

        Keep the three-player costs and add a more expensive fourth miner.
        The analytic equilibrium is never a training target. All four actors
        start positive and retain every training turn, including after exit.
        """
        return cls(costs=(0.2, 0.3, 0.25, 0.65),
                   risk_aversions=(0.25, 0.5, 0.375, 0.75))

    @classmethod
    def four_player_crra(cls) -> GameConfig:
        """Bounded-effort, positive-wealth CRRA benchmark without an activity mask.

        initial_mean and initial_std describe log surplus above the maximum
        expenditure budget plus wealth_floor. Caps are model constraints.
        """
        return cls(costs=(0.2, 0.3, 0.25, 0.65),
                   risk_aversions=(0.5, 1.0, 1.5, 2.0),
                   terminal_cost_kind="crra", action_caps=(2.0,) * 4,
                   initial_law="shifted_lognormal", initial_mean=0.0,
                   initial_std=0.5)

    @classmethod
    def four_player_crra_general(cls, initial_median: float = CRRA_INITIAL_MEDIAN,
                                 initial_log_std: float = CRRA_INITIAL_LOG_STD) -> GameConfig:
        """General CRRA game: no action cap, no budget shift, no-overdraft dynamics.

        Initial wealth is lognormal, X_0 = exp(log(initial_median) + initial_log_std Z),
        identical for all miners; by default (package 20261203b) mean 1 and standard deviation 0.5
        (median 0.894, log-sd 0.472; before: median 0.5, log-sd 0.75). Terminal utility with the low-wealth
        penalty U(x) - 10 ((0.2 - x)_+ / 0.2)^4 (package 20261204a). Effort is unbounded; positivity of wealth is
        enforced dynamically by the spending-rate drift (drift_scheme='exponential').
        Relative risk aversions 0.2, 0.4, 0.6, 0.8 (package 20261203a; before: 0.5, 1, 1.5, 2):
        the power utility of Li, Reppen and Sircar, U(x) = x^(1-gamma) / (1-gamma) with
        gamma in (0, 1), so U(0) is finite (MiningGame enforces 0 < gamma < 1).
        """
        if not (math.isfinite(initial_median) and initial_median > 0):
            raise ValueError("initial_median must be positive and finite")
        return cls(costs=(0.2, 0.3, 0.25, 0.65),
                   risk_aversions=(0.2, 0.4, 0.6, 0.8),
                   ruin_penalty=CRRA_RUIN_PENALTY, ruin_threshold=CRRA_RUIN_THRESHOLD,
                   terminal_cost_kind="crra", action_caps=None,
                   initial_law="lognormal", initial_mean=math.log(initial_median),
                   initial_std=initial_log_std, drift_scheme="exponential")

    @classmethod
    def four_player_linear_general(cls, initial_mean: float = 1.0, initial_std: float = .5) -> GameConfig:
        """General risk-neutral benchmark: g(x) = -x, no action cap, no budget shift.

        Wealth may be negative (the linear cost is defined everywhere), so the
        initial law is Gaussian N(initial_mean, initial_std^2), as in CARA, and the
        drift is the ordinary Euler drift. The analytic Nash is the constant
        Tullock profile; risk_aversions are kept only for the shared schema.
        """
        return cls(costs=(0.2, 0.3, 0.25, 0.65), risk_aversions=(0.5, 1.0, 1.5, 2.0),
                   terminal_cost_kind="linear", action_caps=None, initial_law="gaussian",
                   initial_mean=initial_mean, initial_std=initial_std, drift_scheme="euler")

    # Ten miners (package 20261123b): costs evenly spaced from 0.2 to 0.3, risk aversions evenly
    # spaced over the four-player ranges, in the same order (a costlier miner is more risk averse).
    # General CRRA (package 20261203a): relative risk aversions 0.2 to 0.8, as in four players.
    # Everything else (horizon, block rate, reward, initial law, drift) is as in four players.
    @classmethod
    def ten_player_participation(cls) -> GameConfig:
        """CARA, ten miners. Analytic Nash: miners 1-6 mine, 7-10 do not."""
        return cls(costs=evenly_spaced(0.2, 0.3, 10), risk_aversions=evenly_spaced(0.25, 0.75, 10))

    @classmethod
    def ten_player_linear_general(cls, initial_mean: float = 1.0, initial_std: float = .5) -> GameConfig:
        """Risk neutral, ten miners. Analytic (Tullock) Nash: miners 1-7 mine, 8-10 do not."""
        return cls(costs=evenly_spaced(0.2, 0.3, 10), risk_aversions=evenly_spaced(0.5, 2.0, 10),
                   terminal_cost_kind="linear", action_caps=None, initial_law="gaussian",
                   initial_mean=initial_mean, initial_std=initial_std, drift_scheme="euler")

    @classmethod
    def ten_player_crra_general(cls, initial_median: float = CRRA_INITIAL_MEDIAN,
                                initial_log_std: float = CRRA_INITIAL_LOG_STD) -> GameConfig:
        """General CRRA, ten miners (as four_player_crra_general). No FD reference exists.
        Relative risk aversions evenly spaced from 0.2 to 0.8 (package 20261203a; before 0.5 to 2)."""
        if not (math.isfinite(initial_median) and initial_median > 0):
            raise ValueError("initial_median must be positive and finite")
        return cls(costs=evenly_spaced(0.2, 0.3, 10), risk_aversions=evenly_spaced(0.2, 0.8, 10),
                   ruin_penalty=CRRA_RUIN_PENALTY, ruin_threshold=CRRA_RUIN_THRESHOLD,
                   terminal_cost_kind="crra", action_caps=None,
                   initial_law="lognormal", initial_mean=math.log(initial_median),
                   initial_std=initial_log_std, drift_scheme="exponential")

    @classmethod
    def double_exponential(cls) -> GameConfig:
        """Two-player mixture utility with balanced derivative mass near x=1.

        With gamma_L=0.5, gamma_H=1.5, and low-weight w=0.25, the low/high
        derivative contributions cross at log((1-w)/w)/(gamma_H-gamma_L)=1.10.
        """
        return cls(
            costs=(0.2, 0.3),
            risk_aversions=(0.5, 0.5),
            terminal_cost_kind="double_exponential",
            mixture_weights=(0.25, 0.25),
            high_risk_aversions=(1.5, 1.5),
        )


class MiningGame:
    def __init__(self, config: GameConfig = GameConfig()) -> None:
        self.config = config
        if len(config.costs) != len(config.risk_aversions):
            raise ValueError("costs and risk_aversions must have the same length")
        if len(config.costs) < 2:
            raise ValueError("finite-player game requires n >= 2")
        if config.horizon <= 0:
            raise ValueError("horizon must be positive")
        if config.block_rate <= 0:
            raise ValueError("block_rate must be positive")
        if not (math.isfinite(config.ruin_penalty) and config.ruin_penalty >= 0):
            raise ValueError("ruin_penalty must be finite and nonnegative")
        if config.ruin_penalty > 0:
            if config.terminal_cost_kind != "crra":
                raise ValueError("the low-wealth penalty is for the general CRRA model only")
            if not (math.isfinite(config.ruin_threshold) and config.ruin_threshold > 0):
                raise ValueError("ruin_threshold must be finite and positive when ruin_penalty > 0")
        elif config.ruin_threshold != 0:
            raise ValueError("ruin_threshold needs ruin_penalty > 0")
        if config.reward <= 0:
            raise ValueError("reward must be positive")
        if config.initial_std < 0:
            raise ValueError("initial_std must be nonnegative")
        if not (math.isfinite(config.reference_wealth) and config.reference_wealth >= 0
                and math.isfinite(config.wealth_spread) and config.wealth_spread > 0):
            raise ValueError("reference_wealth must be finite and nonnegative and wealth_spread finite and positive")
        if config.reference_wealth == 0 and config.wealth_spread != 1:
            raise ValueError("wealth_spread needs a positive reference_wealth")
        if config.reference_wealth > 0 and config.terminal_cost_kind not in ("cara", "linear", "crra"):
            raise ValueError("reference_wealth is for CARA, linear and CRRA terminal costs only")
        params = (
            config.horizon,
            config.block_rate,
            config.reward,
            config.initial_mean,
            config.initial_std,
            config.wealth_floor,
            *config.costs,
            *config.risk_aversions,
        )
        if config.high_risk_aversions is not None:
            params = (*params, *config.high_risk_aversions)
        if config.mixture_weights is not None:
            params = (*params, *config.mixture_weights)
        if config.action_caps is not None:
            params = (*params, *config.action_caps)
        if not all(math.isfinite(param) for param in params):
            raise ValueError("config parameters must be finite")
        if any(cost <= 0 for cost in config.costs):
            raise ValueError("costs must be positive")
        if any(gamma <= 0 for gamma in config.risk_aversions):
            raise ValueError("risk_aversions must be positive")
        if config.initial_law not in ("gaussian", "shifted_lognormal", "lognormal"):
            raise ValueError("initial_law must be gaussian, shifted_lognormal, or lognormal")
        if config.drift_scheme not in ("euler", "exponential"):
            raise ValueError("drift_scheme must be euler or exponential")
        if config.action_caps is not None:
            if len(config.action_caps) != len(config.costs) or any(cap <= 0 for cap in config.action_caps):
                raise ValueError("action_caps must contain one positive finite cap per miner")
        if config.wealth_floor <= 0:
            raise ValueError("wealth_floor must be positive")
        if config.initial_law == "shifted_lognormal" and config.action_caps is None:
            raise ValueError("shifted_lognormal initialization requires action_caps")
        if config.terminal_cost_kind == "cara":
            if config.mixture_weights is not None or config.high_risk_aversions is not None:
                raise ValueError("CARA terminal costs do not accept mixture parameters")
        elif config.terminal_cost_kind == "double_exponential":
            if config.mixture_weights is None or config.high_risk_aversions is None:
                raise ValueError("double_exponential requires mixture_weights and high_risk_aversions")
            if len(config.mixture_weights) != len(config.costs):
                raise ValueError("mixture_weights must have the same length as costs")
            if len(config.high_risk_aversions) != len(config.costs):
                raise ValueError("high_risk_aversions must have the same length as costs")
            if any(weight <= 0 or weight >= 1 for weight in config.mixture_weights):
                raise ValueError("mixture_weights must lie strictly between 0 and 1")
            if any(high <= low for low, high in zip(config.risk_aversions, config.high_risk_aversions)):
                raise ValueError("high_risk_aversions must exceed risk_aversions")
        elif config.terminal_cost_kind == "crra":
            if config.mixture_weights is not None or config.high_risk_aversions is not None:
                raise ValueError("CRRA terminal costs do not accept mixture parameters")
            capped = (config.action_caps is not None and config.initial_law == "shifted_lognormal"
                      and config.drift_scheme == "euler")
            general = is_general_crra(config)
            if not (capped or general):
                raise ValueError("CRRA requires either action_caps + shifted_lognormal + euler drift "
                                 "(capped model) or no caps + lognormal (or Gaussian) + exponential drift "
                                 "(general model)")
            if general and config.initial_law == "gaussian" and not config.initial_mean >= 8 * config.initial_std:
                raise ValueError("a Gaussian initial law of the general CRRA game needs mean >= 8 standard "
                                 "deviations (positive wealth)")
            if config.ruin_penalty != 0 and not general:
                raise ValueError("the low-wealth penalty is for the general CRRA model only")
            if general and any(gamma >= 1 for gamma in config.risk_aversions):
                raise ValueError("The general CRRA game uses the power utility of Li, Reppen and Sircar, "
                                 "U(x) = x^(1-gamma)/(1-gamma) with gamma in (0, 1) (finite U(0)); "
                                 "every risk aversion must be below 1")
            if config.initial_std <= 0:
                raise ValueError("CRRA initial_std must be positive for a continuous initial law")
        elif config.terminal_cost_kind == "linear":
            if config.mixture_weights is not None or config.high_risk_aversions is not None:
                raise ValueError("Linear terminal costs do not accept mixture parameters")
            if config.drift_scheme != "euler":
                raise ValueError("The linear model allows any real wealth and uses Euler drift")
        else:
            raise ValueError("terminal_cost_kind must be cara, double_exponential, crra, or linear")
        self.n = len(config.costs)

    def initial_wealth_lower_bound(self, *, dtype=torch.float64, device="cpu") -> torch.Tensor:
        """Sufficient t=0 budget for strictly positive wealth under every policy."""
        if self.config.action_caps is None:
            raise ValueError("A positive-wealth budget requires declared action caps")
        costs = torch.as_tensor(self.config.costs, dtype=dtype, device=device)
        caps = torch.as_tensor(self.config.action_caps, dtype=dtype, device=device)
        return costs * caps * self.config.horizon + self.config.wealth_floor

    def sample_initial(self, batch, generator, *, dtype=torch.float64, device=None):
        """Draw the declared initial law, preserving the original Gaussian RNG order."""
        if batch <= 0:
            raise ValueError("batch must be positive")
        device = generator.device if device is None else device
        normal = torch.randn((batch, self.n), dtype=dtype, device=generator.device,
                             generator=generator).to(device=device)
        transformed = normal * self.config.initial_std + self.config.initial_mean
        if self.config.initial_law == "gaussian":
            if self.config.terminal_cost_kind == "crra" and (transformed <= 0).any():
                raise FloatingPointError("Nonpositive Gaussian initial wealth in the general CRRA game")
            return transformed
        if self.config.initial_law == "lognormal":
            state = transformed.exp()
            if not torch.isfinite(state).all() or (state <= 0).any():
                raise FloatingPointError("Nonfinite or nonpositive lognormal initial wealth")
            return state
        state = self.initial_wealth_lower_bound(dtype=dtype, device=device) + transformed.exp()
        if not torch.isfinite(state).all():
            raise FloatingPointError("Nonfinite shifted-lognormal initial wealth")
        return state

    @staticmethod
    def _validate_crra_wealth(x):
        if not torch.is_floating_point(x) or not torch.isfinite(x).all() or (x <= 0).any():
            raise ValueError("CRRA requires finite, strictly positive wealth; no clipping is applied")

    def _costs_like(self, ref: torch.Tensor) -> torch.Tensor:
        return torch.as_tensor(self.config.costs, dtype=ref.dtype, device=ref.device)

    def _gammas_like(self, ref: torch.Tensor) -> torch.Tensor:
        return torch.as_tensor(self.config.risk_aversions, dtype=ref.dtype, device=ref.device)

    def _high_gammas_like(self, ref: torch.Tensor) -> torch.Tensor:
        return torch.as_tensor(self.config.high_risk_aversions, dtype=ref.dtype, device=ref.device)

    def _weights_like(self, ref: torch.Tensor) -> torch.Tensor:
        return torch.as_tensor(self.config.mixture_weights, dtype=ref.dtype, device=ref.device)

    def _cara_wealth(self, x: torch.Tensor) -> torch.Tensor:
        """x - reference_wealth in the CARA cost exp(-gamma (x - xbar)) / gamma (x itself by default)."""
        if self.config.terminal_cost_kind == "cara" and self.config.reference_wealth != 0:
            return x - self.config.reference_wealth
        return x

    def terminal_cost(self, x: torch.Tensor) -> torch.Tensor:
        if x.shape[-1] != self.n:
            raise ValueError(f"last dimension must be n={self.n}")
        if self.config.terminal_cost_kind == "linear":
            return -x
        gammas = self._gammas_like(x)
        if self.config.terminal_cost_kind == "crra":
            self._validate_crra_wealth(x)
            power = 1.0 - gammas
            log_case = power == 0
            # A safe denominator keeps the unused log branch finite under AD.
            denominator = torch.where(log_case, torch.ones_like(power), power)
            log_x = x.log()
            power_cost = -torch.expm1(power * log_x) / denominator
            cost = torch.where(log_case, -log_x, power_cost)
            if self.config.ruin_penalty > 0:
                # low-wealth penalty: cost = -U(x) + M ((L - x)_+ / L)^4
                depth = (self.config.ruin_threshold - x).clamp_min(0.0) / self.config.ruin_threshold
                cost = cost + self.config.ruin_penalty * depth.pow(4)
            return cost
        low = torch.exp(-gammas * self._cara_wealth(x)) / gammas
        if self.config.terminal_cost_kind == "cara":
            return low
        high_gammas = self._high_gammas_like(x)
        weights = self._weights_like(x)
        high = torch.exp(-high_gammas * x) / high_gammas
        return weights * low + (1.0 - weights) * high

    def terminal_gradient(self, x: torch.Tensor) -> torch.Tensor:
        if x.shape[-1] != self.n:
            raise ValueError(f"last dimension must be n={self.n}")
        if self.config.terminal_cost_kind == "linear":
            return -torch.ones_like(x)
        gammas = self._gammas_like(x)
        if self.config.terminal_cost_kind == "crra":
            self._validate_crra_wealth(x)
            gradient = -torch.exp(-gammas * x.log())
            if self.config.ruin_penalty > 0:
                threshold = self.config.ruin_threshold
                depth = (threshold - x).clamp_min(0.0) / threshold
                gradient = gradient - (4.0 * self.config.ruin_penalty / threshold) * depth.pow(3)
            return gradient
        low = -torch.exp(-gammas * self._cara_wealth(x))
        if self.config.terminal_cost_kind == "cara":
            return low
        high_gammas = self._high_gammas_like(x)
        weights = self._weights_like(x)
        high = -torch.exp(-high_gammas * x)
        return weights * low + (1.0 - weights) * high

    def terminal_effective_rewards(self, x: torch.Tensor) -> torch.Tensor:
        """(g(x)-g(x+r))/(-g'(x)), evaluated without exponential tail overflow."""
        if x.shape[-1] != self.n:
            raise ValueError(f"last dimension must be n={self.n}")
        if self.config.terminal_cost_kind == "linear":
            return torch.full_like(x, float(self.config.reward))
        if self.config.terminal_cost_kind == "crra":
            return ((self.terminal_cost(x) - self.terminal_cost(x + self.config.reward))
                    / (-self.terminal_gradient(x)))
        gammas = self._gammas_like(x)
        low_reward = -torch.expm1(-gammas * self.config.reward) / gammas
        if self.config.terminal_cost_kind == "cara":
            return low_reward.expand_as(x)
        high_gammas = self._high_gammas_like(x)
        weights = self._weights_like(x)
        low_share = torch.sigmoid(weights.log() - torch.log1p(-weights)
                                  + (high_gammas - gammas) * x)
        high_reward = -torch.expm1(-high_gammas * self.config.reward) / high_gammas
        return low_share * low_reward + (1.0 - low_share) * high_reward

    def terminal_nash_actions(self, x: torch.Tensor) -> torch.Tensor:
        """Leading t->T static-game diagnostic, not a finite-horizon solution."""
        if self.config.terminal_cost_kind == "crra":
            raise ValueError("terminal_nash_actions does not solve the capped CRRA game")
        if self.n != 2:
            raise ValueError("terminal_nash_actions is only implemented for two players")
        if x.shape[-1] != self.n:
            raise ValueError(f"last dimension must be n={self.n}")
        effective_rewards = self.terminal_effective_rewards(x)
        costs = self._costs_like(x)
        kappas = costs / effective_rewards.clamp_min(torch.finfo(x.dtype).tiny)
        total_kappa = kappas.sum(dim=-1, keepdim=True)
        actions = torch.cat(
            [
                self.config.block_rate * kappas[..., 1:2] / total_kappa.square(),
                self.config.block_rate * kappas[..., 0:1] / total_kappa.square(),
            ],
            dim=-1,
        )
        return actions

    def intensities(self, actions: torch.Tensor) -> torch.Tensor:
        actions = torch.as_tensor(actions)
        if actions.shape[-1] != self.n:
            raise ValueError(f"last dimension must be n={self.n}")
        if not torch.is_floating_point(actions):
            actions = actions.to(dtype=torch.float64)
        if not torch.isfinite(actions).all():
            raise ValueError("actions must be finite")
        if (actions < 0).any():
            raise ValueError("actions must be nonnegative")
        total = actions.sum(dim=-1, keepdim=True)
        return torch.where(
            total > 0,
            self.config.block_rate * actions / total.clamp_min(torch.finfo(actions.dtype).tiny),
            torch.zeros_like(actions),
        )

    def constant_values(
        self, t: torch.Tensor | float, x: torch.Tensor, actions: torch.Tensor
    ) -> torch.Tensor:
        if self.config.terminal_cost_kind == "crra":
            raise ValueError("constant_values has no implemented CRRA reference; do not use CARA formulas")
        actions = torch.as_tensor(actions, dtype=x.dtype, device=x.device)
        if x.shape[-1] != self.n or actions.shape[-1] != self.n:
            raise ValueError(f"x and actions must have last dimension n={self.n}")
        if not torch.isfinite(actions).all():
            raise ValueError("actions must be finite")
        if (actions < 0).any():
            raise ValueError("actions must be nonnegative")
        t_tensor = torch.as_tensor(t, dtype=x.dtype, device=x.device)
        tau = self.config.horizon - t_tensor
        while tau.ndim < x.ndim:
            tau = tau.unsqueeze(-1)
        costs = self._costs_like(x)
        gammas = self._gammas_like(x)
        lambdas = self.intensities(actions)
        if self.config.terminal_cost_kind == "linear":
            return -x + tau * (costs * actions - self.config.reward * lambdas)
        jump_term = torch.exp(-gammas * self.config.reward) - 1.0
        exponent = tau * (gammas * costs * actions + lambdas * jump_term)
        low = torch.exp(-gammas * self._cara_wealth(x)) / gammas * torch.exp(exponent)
        if self.config.terminal_cost_kind == "cara":
            return low
        high_gammas = self._high_gammas_like(x)
        weights = self._weights_like(x)
        high_jump_term = torch.exp(-high_gammas * self.config.reward) - 1.0
        high_exponent = tau * (high_gammas * costs * actions + lambdas * high_jump_term)
        high = torch.exp(-high_gammas * x) / high_gammas * torch.exp(high_exponent)
        return weights * low + (1.0 - weights) * high

    def constant_value_gradients(
        self, t: torch.Tensor | float, x: torch.Tensor, actions: torch.Tensor
    ) -> torch.Tensor:
        if self.config.terminal_cost_kind == "crra":
            raise ValueError("constant_value_gradients has no implemented CRRA reference; do not use CARA formulas")
        actions = torch.as_tensor(actions, dtype=x.dtype, device=x.device)
        if x.shape[-1] != self.n or actions.shape[-1] != self.n:
            raise ValueError(f"x and actions must have last dimension n={self.n}")
        if not torch.isfinite(actions).all():
            raise ValueError("actions must be finite")
        if (actions < 0).any():
            raise ValueError("actions must be nonnegative")
        t_tensor = torch.as_tensor(t, dtype=x.dtype, device=x.device)
        tau = self.config.horizon - t_tensor
        while tau.ndim < x.ndim:
            tau = tau.unsqueeze(-1)
        costs = self._costs_like(x)
        gammas = self._gammas_like(x)
        lambdas = self.intensities(actions)
        if self.config.terminal_cost_kind == "linear":
            # Match the broadcast shape of constant_values (time, states and actions).
            return -torch.ones_like(x + tau * actions)
        jump_term = torch.exp(-gammas * self.config.reward) - 1.0
        exponent = tau * (gammas * costs * actions + lambdas * jump_term)
        low = -torch.exp(-gammas * self._cara_wealth(x)) * torch.exp(exponent)
        if self.config.terminal_cost_kind == "cara":
            return low
        high_gammas = self._high_gammas_like(x)
        weights = self._weights_like(x)
        high_jump_term = torch.exp(-high_gammas * self.config.reward) - 1.0
        high_exponent = tau * (high_gammas * costs * actions + lambdas * high_jump_term)
        high = -torch.exp(-high_gammas * x) * torch.exp(high_exponent)
        return weights * low + (1.0 - weights) * high

    def constant_best_response(self, player: int, rival_total: float) -> float:
        if self.config.terminal_cost_kind != "cara":
            raise ValueError("constant_best_response is only available for CARA terminal costs")
        if player < 0 or player >= self.n:
            raise IndexError("player index out of range")
        if rival_total < 0:
            raise ValueError("rival_total must be nonnegative")
        if rival_total == 0:
            raise ValueError("constant best response requires positive rival_total")
        gamma = self.config.risk_aversions[player]
        cost = self.config.costs[player]
        gain = self.config.block_rate * (-math.expm1(-gamma * self.config.reward))
        threshold = gain / (gamma * cost)
        response = (threshold * rival_total) ** 0.5 - rival_total
        return float(max(0.0, response))

    def constant_equilibrium(self) -> dict[str, torch.Tensor | float]:
        if self.config.terminal_cost_kind != "cara":
            raise ValueError("constant_equilibrium is only available for CARA terminal costs")
        d = torch.tensor(
            [
                gamma * cost / (self.config.block_rate * (-math.expm1(-gamma * self.config.reward)))
                for gamma, cost in zip(self.config.risk_aversions, self.config.costs)
            ],
            dtype=torch.float64,
        )
        order = torch.argsort(d)
        chosen: tuple[torch.Tensor, torch.Tensor] | None = None
        for m in range(2, self.n + 1):
            active = order[:m]
            total = (m - 1.0) / d[active].sum()
            active_ok = bool((d[active] * total < 1.0 + 1e-12).all())
            inactive = order[m:]
            inactive_ok = inactive.numel() == 0 or bool((d[inactive] * total >= 1.0 - 1e-12).all())
            if active_ok and inactive_ok:
                chosen = (active, total)
                break
        if chosen is None:
            active = order[:2]
            total = 1.0 / d[active].sum()
        else:
            active, total = chosen
        actions = torch.zeros(self.n, dtype=torch.float64)
        actions[active] = total * (1.0 - d[active] * total)
        shares = torch.where(total > 0, actions / total, torch.zeros_like(actions))
        return {"actions": actions, "shares": shares, "total": float(total)}


class ConstantPolicy:
    def __init__(self, actions: torch.Tensor | list[float] | tuple[float, ...]) -> None:
        self.actions = torch.as_tensor(actions, dtype=torch.float64)
        if self.actions.ndim != 1:
            raise ValueError("actions must be one-dimensional")
        if not torch.isfinite(self.actions).all():
            raise ValueError("actions must be finite")
        if (self.actions < 0).any():
            raise ValueError("actions must be nonnegative")

    def __call__(self, t: torch.Tensor, x: torch.Tensor) -> torch.Tensor:
        actions = self.actions.to(dtype=x.dtype, device=x.device)
        if x.shape[-1] != actions.numel():
            raise ValueError("policy action dimension does not match state dimension")
        return actions.expand(x.shape)

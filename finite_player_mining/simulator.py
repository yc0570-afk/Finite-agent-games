from __future__ import annotations

from dataclasses import dataclass

import torch

from .model import MiningGame


@dataclass(frozen=True)
class Rollout:
    times: torch.Tensor
    states: torch.Tensor
    terminal_costs: torch.Tensor
    counts: torch.Tensor
    candidate_counts: torch.Tensor


def _validate_actions(actions: torch.Tensor, batch: int, n: int, caps=None) -> torch.Tensor:
    if actions.shape != (batch, n):
        raise ValueError(f"policy must return actions with shape {(batch, n)}")
    if not torch.isfinite(actions).all():
        raise ValueError("actions must be finite")
    if (actions < 0).any():
        raise ValueError("actions must be nonnegative")
    if caps is not None and (actions > torch.as_tensor(caps, dtype=actions.dtype, device=actions.device)).any():
        raise ValueError("policy actions exceed the declared caps; no clipping is applied")
    return actions


def _drift(state, actions, costs, dt, exponential):
    """Wealth after one drift segment with actions frozen at the left endpoint.

    Euler: x - c a dt (original). Exponential: the spending rate u = c a / x is
    frozen and x exp(-u dt) > 0 is returned; this is the exact solution of
    dx = -u x dt and never crosses zero.
    """
    if not exponential:
        return state - dt * costs * actions
    if (state <= 0).any():
        raise ValueError("Exponential drift requires strictly positive wealth")
    result = state * torch.exp(-(costs * actions / state) * dt)
    if (result <= 0).any() or not torch.isfinite(result).all():
        raise FloatingPointError("Spending rate so large that wealth underflowed to zero in one segment")
    return result


@torch.no_grad()
def simulate(
    game: MiningGame,
    policy,
    batch: int,
    steps: int,
    generator: torch.Generator,
    initial: torch.Tensor | None = None,
    *,
    device: torch.device | str | None = None,
) -> Rollout:
    """Simulate joint paths for a deterministic, row-wise feedback policy.

    Each policy output must depend only on that row's time and joint state.
    Drift inference evaluates only rows that still need to advance, and
    candidate-event allocation evaluates only rows with an event to process;
    policies that couple batch rows or draw randomness are not supported.
    Output defaults to the generator's device. With an explicit different
    device, all random draws stay on the generator's device and are copied
    to the output device, permitting common-random-input CPU/CUDA checks.
    """
    if batch <= 0:
        raise ValueError("batch must be positive")
    if steps <= 0:
        raise ValueError("steps must be positive")

    dtype = torch.float64
    rng_device = generator.device
    device = torch.device(rng_device if device is None else device)
    n = game.n
    config = game.config

    if initial is None:
        state = game.sample_initial(batch, generator, dtype=dtype, device=device)
    else:
        state = initial.to(dtype=dtype, device=device)
        if state.shape != (batch, n):
            raise ValueError(f"initial must have shape {(batch, n)}")
        if not torch.isfinite(state).all():
            raise ValueError("initial must be finite")
        state = state.clone()

    if config.terminal_cost_kind == "crra" and config.initial_law == "shifted_lognormal":
        lower = game.initial_wealth_lower_bound(dtype=dtype, device=device)
        if (state < lower).any():
            raise ValueError("CRRA initial wealth must cover the full capped expenditure budget plus wealth_floor")

    times = torch.linspace(0.0, config.horizon, steps + 1, dtype=dtype, device=device)
    states = torch.empty((steps + 1, batch, n), dtype=dtype, device=device)
    states[0] = state
    counts = torch.zeros((batch, n), dtype=torch.int64, device=device)

    rate = torch.full((batch,), config.block_rate * config.horizon, dtype=dtype, device=device)
    candidate_counts = torch.poisson(rate.to(device=rng_device), generator=generator).to(
        dtype=torch.int64, device=device)
    max_count = int(candidate_counts.max().item()) if batch else 0
    if max_count:
        raw_times = torch.rand((batch, max_count), dtype=dtype, device=rng_device,
                               generator=generator).to(device=device)
        keep = torch.arange(max_count, device=device)[None, :] < candidate_counts[:, None]
        raw_times = torch.where(keep, raw_times, torch.full_like(raw_times, float("inf")))
        event_times = torch.sort(raw_times * config.horizon, dim=1).values
        winner_uniforms = torch.rand((batch, max_count), dtype=dtype, device=rng_device,
                                     generator=generator).to(device=device)
    else:
        event_times = torch.empty((batch, 0), dtype=dtype, device=device)
        winner_uniforms = torch.empty((batch, 0), dtype=dtype, device=device)

    costs = torch.as_tensor(config.costs, dtype=dtype, device=device)
    exponential = getattr(config, "drift_scheme", "euler") == "exponential"
    current_time = torch.zeros(batch, dtype=dtype, device=device)
    event_index = torch.zeros(batch, dtype=torch.int64, device=device)

    for grid_index in range(1, steps + 1):
        grid_time = times[grid_index]
        active = torch.ones(batch, dtype=torch.bool, device=device)
        while bool(active.any()):
            has_event = event_index < candidate_counts
            next_event = torch.full((batch,), float("inf"), dtype=dtype, device=device)
            next_event[has_event] = event_times[has_event, event_index[has_event]]
            event_before_grid = next_event <= grid_time
            next_time = torch.where(event_before_grid, next_event, grid_time)
            segment_active = active & (next_time > current_time)
            if bool(segment_active.any()):
                if bool(segment_active.all()):
                    # Avoid gathering/scattering when every path needs drift.
                    actions = _validate_actions(
                        policy(current_time[:, None], state), batch, n, config.action_caps
                    ).to(dtype=dtype, device=device)
                    dt = (next_time - current_time).clamp_min(0.0)
                    state = _drift(state, actions, costs, dt[:, None], exponential)
                else:
                    # Paths already at this grid endpoint have dt=0. Their
                    # actor outputs cannot affect this segment's evolution.
                    drift_rows = torch.nonzero(segment_active, as_tuple=False).flatten()
                    actions = _validate_actions(
                        policy(current_time[drift_rows, None], state[drift_rows]),
                        drift_rows.numel(), n, config.action_caps,
                    ).to(dtype=dtype, device=device)
                    dt = (next_time[drift_rows] - current_time[drift_rows]).clamp_min(0.0)
                    state[drift_rows] = _drift(state[drift_rows], actions, costs, dt[:, None], exponential)
                current_time = next_time

            jumping = active & event_before_grid & (current_time <= grid_time)
            if bool(jumping.any()):
                jump_rows = torch.nonzero(jumping, as_tuple=False).flatten()
                t_arg = current_time[jump_rows, None]
                actions = _validate_actions(
                    policy(t_arg, state[jump_rows]), jump_rows.numel(), n, config.action_caps
                ).to(dtype=dtype, device=device)
                maxima = actions.amax(dim=1)
                positive = maxima > 0
                if bool(positive.any()):
                    # Scale first to avoid overflow, then normalize the CDF
                    # itself so every trailing zero share has endpoint 1.
                    scaled = actions[positive] / maxima[positive, None]
                    cumulative = torch.cumsum(scaled, dim=1)
                    cumulative = cumulative / cumulative[:, -1:]
                    # Map positions in the event sub-batch back to joint paths.
                    rows = jump_rows[positive]
                    uniforms = winner_uniforms[rows, event_index[rows]]
                    # rand draws from [0,1); the right-sided inverse skips
                    # zero-probability plateaus, including at uniform == 0.
                    winners = (uniforms[:, None] >= cumulative).sum(dim=1)
                    state[rows, winners] += config.reward
                    counts[rows, winners] += 1
                event_index[jumping] += 1
            active = current_time < grid_time
        states[grid_index] = state

    terminal_costs = game.terminal_cost(states[-1])
    return Rollout(
        times=times,
        states=states,
        terminal_costs=terminal_costs,
        counts=counts,
        candidate_counts=candidate_counts,
    )

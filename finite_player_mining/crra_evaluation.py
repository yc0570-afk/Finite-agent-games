"""Independent diagnostics for the capped CRRA game, without an analytic NE.

Confidence intervals use independent simulated games as sampling units.  Time
points from one path are never treated as independent observations.
"""

from contextlib import contextmanager
import math

import torch

from .simulator import simulate


def sample_stats(samples):
    """Mean and normal-approximation 95% CI for independent scalar samples."""
    values = torch.as_tensor(samples, dtype=torch.float64).detach().cpu()
    if values.ndim != 1 or values.numel() < 2 or not torch.isfinite(values).all():
        raise ValueError("sample_stats requires at least two finite scalar samples")
    mean = float(values.mean())
    se = float(values.std(unbiased=True) / math.sqrt(values.numel()))
    return {"mean": mean, "se": se, "ci95": [mean - 1.96 * se, mean + 1.96 * se],
            "n": values.numel()}


@contextmanager
def _evaluation_mode(*objects):
    # Preserve even heterogeneous child-module mode flags, not just the root.
    modes = {}
    for obj in objects:
        if isinstance(obj, torch.nn.Module):
            for module in obj.modules():
                modes.setdefault(module, module.training)
            obj.eval()
    try:
        yield
    finally:
        for module, training in modes.items():
            module.training = training


def _validate_budget(samples, steps, chunk):
    if any(not isinstance(v, int) or isinstance(v, bool) for v in (samples, steps, chunk)):
        raise ValueError("samples, steps, and chunk must be integers")
    if samples < 2 or steps < 1 or chunk < 1:
        raise ValueError("Require samples >= 2, steps >= 1, and chunk >= 1")


def _device(profile):
    if isinstance(profile, torch.nn.Module):
        first = next(profile.parameters(), None)
        if first is not None:
            return first.device
        first = next(profile.buffers(), None)
        if first is not None:
            return first.device
    return torch.device("cpu")


def _generator(seed, device="cpu"):
    return torch.Generator(device=device).manual_seed(int(seed))


def evaluate_profile(game, profile, critics, samples, steps, chunk, seed):
    """Fresh-path cost, action, and clustered terminal-return prediction checks."""
    _validate_budget(samples, steps, chunk)
    if len(critics) != game.n:
        raise ValueError("One critic is required per player")
    device = _device(profile)
    generator = _generator(seed, device)
    costs, prediction_errors = [], []
    sums = torch.zeros(game.n, dtype=torch.float64)
    squares, zeros, capped = sums.clone(), sums.clone(), sums.clone()
    minimum = torch.full_like(sums, float("inf"))
    maximum = torch.full_like(sums, -float("inf"))
    min_wealth = torch.full_like(sums, float("inf"))
    count = 0
    with _evaluation_mode(profile, *critics), torch.no_grad():
        for start in range(0, samples, chunk):
            batch = min(chunk, samples - start)
            rollout = simulate(game, profile, batch, steps, generator, device=device)
            x = rollout.states[:-1].reshape(-1, game.n).detach()
            t = rollout.times[:-1, None, None].expand(steps, batch, 1).reshape(-1, 1)
            actions = profile(t, x).detach().cpu()
            if actions.shape != (steps * batch, game.n) or not torch.isfinite(actions).all():
                raise ValueError("Evaluation policy returned invalid action data")
            sums += actions.sum(0)
            squares += actions.square().sum(0)
            zeros += (actions == 0).sum(0)
            if game.config.action_caps is not None:
                caps = torch.tensor(game.config.action_caps, dtype=actions.dtype)
                capped += (actions == caps).sum(0)
            minimum = torch.minimum(minimum, actions.amin(0))
            maximum = torch.maximum(maximum, actions.amax(0))
            count += actions.shape[0]
            min_wealth = torch.minimum(min_wealth, rollout.states.detach().cpu().amin((0, 1)))
            y = rollout.terminal_costs.detach()
            costs.append(y.cpu())
            per_game = []
            for player, critic in enumerate(critics):
                prediction = critic(t, x).reshape(steps, batch).detach()
                # Average within each game before computing a CI across games.
                per_game.append((prediction - y[None, :, player]).square().mean(0))
            prediction_errors.append(torch.stack(per_game, dim=1).cpu())
    costs = torch.cat(costs)
    prediction_errors = torch.cat(prediction_errors)
    means = sums / count
    variances = (squares / count - means.square()).clamp_min(0)
    players = []
    for i in range(game.n):
        players.append({"player": i + 1, "cost": sample_stats(costs[:, i]),
                        "action": {"mean": float(means[i]), "std": float(variances[i].sqrt()),
                                   "min": float(minimum[i]), "max": float(maximum[i]),
                                   "zero_fraction": float(zeros[i] / count),
                                   "cap_fraction": (float(capped[i] / count)
                                                    if game.config.action_caps is not None else None),
                                   "points": count},
                        "return_prediction_mse": sample_stats(prediction_errors[:, i])})
    return {"samples": samples, "steps": steps, "chunk": chunk, "seed": int(seed),
            "players": players, "min_wealth": float(min_wealth.min()),
            "min_wealth_by_player": min_wealth.tolist(),
            "interpretation": "Costs have Monte Carlo 95% intervals over independent games. "
            "Return-prediction MSE averages nonterminal times within each game before its CI; "
            "its population target equals value-prediction error plus conditional return variance, "
            "not exact-value RMSE. Action statistics describe visited states; exact zero/cap fractions "
            "are descriptive. These diagnostics do not certify Nash equilibrium or measure time-step bias."}


def compare_costs(game, baseline, candidate, samples, steps, chunk, seed):
    """Paired candidate-minus-baseline costs using shared initial/event draws."""
    _validate_budget(samples, steps, chunk)
    device = _device(baseline)
    if _device(candidate) != device:
        raise ValueError("Paired policies must use the same device")
    generator = _generator(seed, device)
    base_costs, candidate_costs = [], []
    with _evaluation_mode(baseline, candidate), torch.no_grad():
        for start in range(0, samples, chunk):
            batch = min(chunk, samples - start)
            before = generator.get_state().clone()
            base = simulate(game, baseline, batch, steps, generator, device=device)
            replay = _generator(seed, device).set_state(before)
            other = simulate(game, candidate, batch, steps, replay, device=device)
            if not torch.equal(generator.get_state(), replay.get_state()):
                raise RuntimeError("Paired simulation consumed different random inputs")
            base_costs.append(base.terminal_costs.detach().cpu())
            candidate_costs.append(other.terminal_costs.detach().cpu())
    base = torch.cat(base_costs)
    other = torch.cat(candidate_costs)
    return {"samples": samples, "steps": steps, "chunk": chunk, "seed": int(seed),
            "players": [{"player": i + 1, "baseline_cost": sample_stats(base[:, i]),
                         "candidate_cost": sample_stats(other[:, i]),
                         "candidate_minus_baseline": sample_stats(other[:, i] - base[:, i])}
                        for i in range(game.n)],
            "interpretation": "Each interval is a paired Monte Carlo 95% interval across independent "
            "games; negative differences favor the candidate because cost is minimized. Comparing two "
            "complete profiles is not a unilateral exploitability test. Intervals exclude simulator bias."}


def common_initial_critic_check(game, profiles, critics, points, continuations,
                               steps, seed, fd_step=.01):
    """t=0 critic checks against conditional MC and CRN finite differences.

    References are simulation estimates, not analytic labels. The same initial
    states and candidate-event random streams are used for every arm.
    """
    _validate_budget(continuations, steps, continuations)
    if not isinstance(points, int) or isinstance(points, bool) or points < 1:
        raise ValueError("points must be a positive integer")
    if not math.isfinite(fd_step) or fd_step <= 0:
        raise ValueError("fd_step must be positive and finite")
    if not profiles or set(profiles) != set(critics):
        raise ValueError("profiles and critics must have identical nonempty arm names")
    for name in profiles:
        if len(critics[name]) != game.n:
            raise ValueError("One critic is required per player in each arm")
    initial = game.sample_initial(points, _generator(seed), dtype=torch.float64, device="cpu").detach()
    if game.config.action_caps is not None and game.config.initial_law == "shifted_lognormal":
        lower = game.initial_wealth_lower_bound(dtype=torch.float64, device="cpu")
    elif game.config.terminal_cost_kind != "crra":  # linear/CARA: any real wealth, no bound
        lower = torch.full((game.n,), -math.inf, dtype=torch.float64)
    else:  # general CRRA model: any positive wealth; finite-difference steps stay inside x > 0
        lower = torch.zeros(game.n, dtype=torch.float64)
    surplus = (initial - lower).amin(dim=1)
    if (surplus <= 0).any():
        raise ValueError("Initial diagnostic states need positive surplus above the expenditure bound")
    all_modules = list(profiles.values()) + [c for arm in critics.values() for c in arm]
    arms = {}
    with _evaluation_mode(*all_modules):
        for name, profile in profiles.items():
            device = _device(profile)
            rows, value_errors, gradient_errors = [], [], []
            for q, state in enumerate(initial):
                h = min(float(fd_step), .25 * float(surplus[q]))
                if h <= 0 or torch.any(state + h == state) or torch.any(state - h == state):
                    raise ValueError("Finite-difference step is not representable at the sampled wealth")
                repeated = state.to(device).expand(continuations, -1).clone()
                stream_seed = int(seed) + 1000003 + q
                with torch.no_grad():
                    base = simulate(game, profile, continuations, steps,
                                    _generator(stream_seed, device), initial=repeated,
                                    device=device).terminal_costs.detach().cpu()
                    derivatives = []
                    for j in range(game.n):
                        plus, minus = repeated.clone(), repeated.clone()
                        plus[:, j] += h
                        minus[:, j] -= h
                        upper = simulate(game, profile, continuations, steps,
                                         _generator(stream_seed, device), initial=plus,
                                         device=device).terminal_costs.detach().cpu()
                        bottom = simulate(game, profile, continuations, steps,
                                          _generator(stream_seed, device), initial=minus,
                                          device=device).terminal_costs.detach().cpu()
                        derivatives.append((upper - bottom) / (2 * h))
                    derivative_samples = torch.stack(derivatives, dim=-1)
                player_rows, point_v_errors, point_g_errors = [], [], []
                for i, critic in enumerate(critics[name]):
                    x = state[None, :].to(device).clone().requires_grad_(True)
                    with torch.enable_grad():
                        prediction = critic(torch.zeros((1, 1), dtype=x.dtype, device=device), x)
                        gradient, = torch.autograd.grad(prediction.sum(), x)
                    predicted_value = float(prediction.detach().reshape(()))
                    predicted_gradient = gradient.detach().cpu().reshape(game.n)
                    mc = sample_stats(base[:, i])
                    fd = [sample_stats(derivative_samples[:, i, j]) for j in range(game.n)]
                    reference_gradient = derivative_samples[:, i].mean(0)
                    point_v_errors.append((predicted_value - mc["mean"]) ** 2)
                    point_g_errors.append(float((predicted_gradient - reference_gradient).square().mean()))
                    player_rows.append({"player": i + 1, "predicted_value": predicted_value,
                                        "predicted_gradient": predicted_gradient.tolist(),
                                        "mc_value": mc, "fd_gradient": fd})
                value_errors.append(point_v_errors)
                gradient_errors.append(point_g_errors)
                rows.append({"initial_state": state.tolist(), "fd_step": h, "players": player_rows})
            v_rmse = torch.tensor(value_errors, dtype=torch.float64).mean(0).sqrt()
            g_rmse = torch.tensor(gradient_errors, dtype=torch.float64).mean(0).sqrt()
            arms[name] = {"point_diagnostics": rows,
                         "players": [{"player": i + 1, "value_rmse_to_mc_mean": float(v_rmse[i]),
                                      "full_gradient_rmse_to_fd_mean": float(g_rmse[i])}
                                     for i in range(game.n)]}
    return {"points": points, "continuations": continuations, "steps": steps,
            "seed": int(seed), "initial_states": initial.tolist(), "arms": arms,
            "interpretation": "Diagnostics at t=0 only on common independent initial states. Value "
            "references are conditional Monte Carlo means; gradient references are central finite "
            "differences with common random numbers over all wealth coordinates. Reported absolute "
            "RMSEs include Monte Carlo noise, finite-difference bias, and simulation time-step bias. "
            "Jump-allocation changes may make finite-difference estimates noisy; small empirical SE "
            "does not rule out rare unresolved switches. No reference is used for training or claimed "
            "to be an exact value gradient or Nash certificate."}

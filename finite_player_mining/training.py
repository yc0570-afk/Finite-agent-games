"""Fixed-profile Monte Carlo evaluation and unilateral actor improvement.

Every critic label is a realized terminal cost of a joint game. An optional
frozen score supplies the integration-by-parts Sobolev term; the default Nash
path remains value-only and has no score or population closure.
"""

import math

import torch

from .networks import action_direction
from .simulator import simulate


def regression_data(paths):
    states = paths.states[:-1]
    steps, batch, n = states.shape
    times = paths.times[:-1, None, None].expand(steps, batch, 1)
    targets = paths.terminal_costs[None].expand(steps, batch, n)
    return times.reshape(-1, 1).detach(), states.reshape(-1, n).detach(), targets.reshape(-1, n).detach()


def fit_critic_batch(critic, optimizer, t, x, y, *, sobolev_weight=0.,
                     score=None, microbatch_size=None, sobolev_form='raw',
                     return_components=False):
    """One Adam step on a complete, already paired batch.

    The zero-weight branch is the original MSE/backward/step, without input
    Hessians or score calls. Sobolev microbatches accumulate a sample-weighted
    gradient before ONE optimizer step, not one step per microbatch.
    ``sobolev_form`` selects the raw or known-terminal residual identity.

    ``return_components=True`` additionally reports the batch MSE and the
    signed, unweighted Sobolev term S (loss = mse + weight * S). The recorded
    floats are read from detached values; parameter updates are unchanged.
    """
    if not math.isfinite(sobolev_weight) or sobolev_weight < 0:
        raise ValueError('sobolev_weight must be finite and nonnegative')
    from .sobolev import is_sobolev_form
    if not is_sobolev_form(sobolev_form):
        raise ValueError('sobolev_form must be raw, residual or residual_log (optionally with modifiers, '
                         'sobolev.parse_sobolev_form)')
    if microbatch_size is not None and (isinstance(microbatch_size, bool)
            or not isinstance(microbatch_size, int) or microbatch_size < 1):
        raise ValueError('microbatch_size must be a positive integer or None')
    if x.ndim != 2 or not len(x) or t.shape != (len(x), 1) or y.shape != (len(x), 1):
        raise ValueError('Expected paired t [Q,1], x [Q,n], y [Q,1], Q > 0')
    t, x, y = t.detach(), x.detach(), y.detach()
    critic.train().requires_grad_(True)
    optimizer.zero_grad(set_to_none=True)
    if sobolev_weight == 0:
        if getattr(critic, 'relative', False):      # Relative / ScaledValueCritic: (V - Y) / g or / s
            loss = ((critic(t, x) - y) / critic.regression_scale(x)).square().mean()
        else:
            loss = (critic(t, x) - y).square().mean()
        if not torch.isfinite(loss):
            raise RuntimeError('Nonfinite terminal-return regression loss')
        loss.backward()
        value = float(loss.detach())
        mse_value, sobolev_value = value, 0.
    else:
        from .sobolev import critic_objective
        size = len(x)
        chunk = size if microbatch_size is None else microbatch_size
        value = mse_value = sobolev_value = 0.
        for start in range(0, size, chunk):
            stop = min(start + chunk, size)
            result = critic_objective(
                critic, t[start:stop], x[start:stop], y[start:stop],
                sobolev_weight=sobolev_weight, score=score, sobolev_form=sobolev_form)
            fraction = (stop - start) / size
            weighted_loss = result['loss'] * fraction
            if not torch.isfinite(weighted_loss):
                raise RuntimeError('Nonfinite Sobolev critic loss')
            weighted_loss.backward()
            value += float(weighted_loss.detach())
            mse_value += fraction * float(result['mc'].detach())
            sobolev_value += fraction * float(result['sobolev'].detach())
        if any(p.grad is not None and not torch.isfinite(p.grad).all()
               for p in critic.parameters()):
            raise RuntimeError('Nonfinite Sobolev critic parameter gradient')
    optimizer.step()
    if return_components:
        return dict(loss=value, mse=mse_value, sobolev=sobolev_value)
    return value


def fit_critics(game, profile, critics, optimizers, updates, batch, steps, generator,
                *, sobolev_weight=0., score=None,
                query_time_mode='original_grid', microbatch_size=None, sobolev_form='raw',
                return_components=False):
    """Fresh independent games each update; one persistent Adam per value critic.

    All time-state pairs on the regular physical grid are used with equal
    weight. Terminal time is excluded because the terminal condition is exact.
    Multiple points from one game have correlated labels; B counts games.
    With ``return_components`` each entry is a dict(loss, mse, sobolev).

    ``sobolev_form`` is one form for every critic, or (package 20261129b) a
    list or tuple with one form per critic, in the order of ``critics``: every
    critic then gets its own form on the same games.
    """
    if query_time_mode not in ('original_grid', 'initial_only'):
        raise ValueError('query_time_mode must be original_grid or initial_only')
    if isinstance(sobolev_form, (list, tuple)):
        forms = tuple(sobolev_form)
        if len(forms) != len(critics):
            raise ValueError('a list of Sobolev forms needs one form per critic')
    else:
        forms = (sobolev_form,) * len(critics)
    from .sobolev import is_sobolev_form
    if any(not is_sobolev_form(form) for form in forms):
        raise ValueError('sobolev_form must be raw, residual or residual_log (optionally with modifiers, '
                         'sobolev.parse_sobolev_form)')
    losses = []
    for _ in range(updates):
        paths = simulate(game, profile, batch, steps, generator)
        t, x, targets = regression_data(paths)
        if query_time_mode == 'initial_only':
            # regression_data is time-major; the first B rows belong to t=0.
            t, x, targets = t[:batch], x[:batch], targets[:batch]
        current = []
        for critic, optimizer, form in zip(critics, optimizers, forms):
            current.append(fit_critic_batch(
                critic, optimizer, t, x, targets[:, critic.player:critic.player + 1],
                sobolev_weight=sobolev_weight, score=score,
                microbatch_size=microbatch_size, sobolev_form=form,
                return_components=return_components))
        losses.append(current)
    return losses


def critic_gradient_components(critic, t, x, y, score, *, sobolev_form='residual',
                               microbatch_size=512):
    """Parameter-gradient norms of the MSE and of the unweighted Sobolev term S.

    Diagnostic only: gradients are obtained with ``torch.autograd.grad`` and
    are never written to ``.grad`` or used by an optimizer. The relative
    influence of the Sobolev term at weight beta is
    ``beta * grad_sobolev_norm / grad_mse_norm``.
    """
    from .sobolev import critic_objective
    parameters = tuple(p for p in critic.parameters() if p.requires_grad)
    if not parameters:
        raise ValueError('critic has no trainable parameters')
    total_mse = [torch.zeros_like(p) for p in parameters]
    total_sobolev = [torch.zeros_like(p) for p in parameters]
    mse = sobolev = 0.
    size = len(x)
    for start in range(0, size, microbatch_size):
        stop = min(start + microbatch_size, size)
        fraction = (stop - start) / size
        result = critic_objective(critic, t[start:stop], x[start:stop], y[start:stop],
                                  sobolev_weight=1., score=score, sobolev_form=sobolev_form)
        gm = torch.autograd.grad(result['mc'], parameters, retain_graph=True, allow_unused=True)
        gs = torch.autograd.grad(result['sobolev'], parameters, allow_unused=True)
        for accumulator, gradients in ((total_mse, gm), (total_sobolev, gs)):
            for k, gradient in enumerate(gradients):
                if gradient is not None:
                    accumulator[k] += fraction * gradient.detach()
        mse += fraction * float(result['mc'].detach())
        sobolev += fraction * float(result['sobolev'].detach())
    gm = torch.cat([g.reshape(-1) for g in total_mse])
    gs = torch.cat([g.reshape(-1) for g in total_sobolev])
    mse_norm, sobolev_norm = float(gm.norm()), float(gs.norm())
    cosine = (float(torch.dot(gm, gs)) / (mse_norm * sobolev_norm)
              if mse_norm > 0 and sobolev_norm > 0 else None)
    result = dict(mse=mse, sobolev=sobolev, grad_mse_norm=mse_norm,
                  grad_sobolev_norm=sobolev_norm, cosine=cosine)
    if any(isinstance(v, float) and not math.isfinite(v) for v in result.values()):
        raise FloatingPointError('Nonfinite critic gradient diagnostic')
    return result


def _unilateral_hamiltonian(own_actions, own_gradient, own_jumps,
                            rival_total_actions, rival_weighted_jumps,
                            cost, block_rate):
    """Action-dependent frozen-critic Hamiltonian, including its value at S=0.

    The zero-total value uses zero intensities. Only positive-total rows are
    divided, with no denominator smoothing or claim of a derivative at zero.
    Rival drift terms cancel from unilateral Hamiltonian differences.
    """
    total = own_actions + rival_total_actions
    value = -cost * own_actions * own_gradient
    positive = total[:, 0] > 0
    value[positive] += block_rate * (
        own_actions[positive] * own_jumps[positive]
        + rival_weighted_jumps[positive]) / total[positive]
    return value


TARGET_RULES = ('gradient_clip', 'damped_br', 'pg_newton', 'pg_fixed')
# Projected policy-gradient rules (Theorem 4.2 / Proposition 5.1 of the notes): the
# target is old - eta(t,x) * D with D = dH/da the unilateral Hamiltonian action
# derivative, i.e. the pointwise policy-gradient density, then projected onto
# [0, U]. They share every safeguard of damped_br (protected p<=0 rows, the
# epsilon-entry rule at B=0, the spending-rate bound, exit latent labels).
PG_RULES = ('pg_newton', 'pg_fixed')
TARGET_STEP_RULES = ('damped_br',) + PG_RULES


@torch.no_grad()
def damped_best_response_targets(old, old_latent, own_gradient, own_jump, rival_total,
                                 rival_jumps, positive, entry_change, *, cost, block_rate,
                                 cap, damping, exit_latent_margin, entry_action, inverse=None,
                                 to_latent=None, upper=None, entry_epsilon=None,
                                 upper_key='br_cap_region_mask', step_rule='damped_br',
                                 pg_step=None, pg_trust=None, pg_scale=None, pg_trust_mode='both'):
    """Damped closed-form best response of the frozen-critic local Hamiltonian.

    With p=-c*G_ii, d=Z_ii, B=sum of rival actions, E=sum_j a_j Z_ij and
    Q=K(E-B d), the local cost H(a)=p a + K(a d+E)/(a+B) has, for B>0 and
    p>0, the unconstrained stationary point s=sqrt(max(Q,0)/p)-B (s=-B when
    Q<=0). With s_c=min(s, U) for an upper bound U, the signed target is
    q=(1-alpha) a + alpha s_c and the physical target is clip(q, 0, U). This
    reaches an exact zero in finitely many steps when s<0, is continuous in s,
    equals the projected best response at alpha=1, and does not increase H
    when p>0, B>0 and the current action is within the same bound.

    Upper bound U: the action cap (capped model, ``cap``), a per-row tensor
    (general model: a safety bound on the spending rate, ``upper``), or none.
    With a per-row bound, every signed target above U is set to U before its
    latent label is formed, so physical targets and latent labels agree. This applies
    to every row, protected rows included. For normal positive-p rows the
    local cost does not rise when s <= U, but it can rise when s > U. Forcing
    a protected p<=0 row down to U can also raise its cost. The mask
    ``br_current_rate_above_bound_mask`` counts old>U, not only forced rows:
    such a row may legitimately target below U or exit to zero.

    Rows where every rival is inactive (B=0):
    * ``entry_epsilon is None`` (original rule): a sole active miner keeps its
      action (protected); with zero total effort the finite entry test with
      ``entry_action`` is used and a failed entry keeps the current latent.
    * ``entry_epsilon = eps`` (epsilon-best response): alone, H(a)=p a + K d
      for a>0, whose infimum K d is not attained. If K d < -eps and p > 0,
      every a in (0, eps/p] is within eps of the infimum; the target is the
      largest such effort delta = eps/p (immediate from zero; damped from a
      current action above delta; a current action already in (0, delta] is
      kept because it is eps-optimal). If K d >= -eps, zero is eps-optimal:
      an inactive miner stays out, a sole active miner exits. These are
      local rules for a frozen critic, not a Nash certificate for the game.
    Rows with p<=0 (the positive-p best-response formula does not apply) and
    nonfinite intermediate values keep the current action and latent label
    (subject only to the per-row bound above). A lone exit can raise the local
    cost by at most eps (it is an eps-best response, not a descent step).

    ``step_rule`` changes ONLY the target of the normal rows (B>0, p>0); every
    other branch above is shared. With D = H'(a) = p - Q/(a+B)^2 (the policy-
    gradient density of Theorem 4.2) and a trust radius r = pg_trust * max(a, pg_scale):
    * 'damped_br' (default): q = (1-alpha) a + alpha s, as above;
    * 'pg_fixed':  q = a + clip(-pg_step * D, -r, r)  (projected gradient step);
    * 'pg_newton': q = a + clip(-pg_step * D / H''(a), -r, r) with
      H''(a) = 2Q/(a+B)^3 > 0 (curvature-preconditioned gradient step, a damped
      Newton step on the local Hamiltonian). Where H''(a) <= 0, H' = p - Q/(a+B)^2 > 0
      and the step is the full trust radius downward.
    Both are -eta(t,x) * D with eta(t,x) > 0, so h = q - a satisfies h * D <= 0
    row by row (a first-order descent direction for the exact critic), before
    the spending-rate bound, which can reverse it (logged).
    pg_trust_mode='both' caps |q - a| <= r; 'up' caps only increases, q - a <= r,
    so a step that crosses zero exits in one turn. In 'up' mode a nonconvex row
    (H'' <= 0, hence D > 0 and best response zero) gets q = -pg_scale (an exit);
    this is still -eta * D with eta = (a + pg_scale) / D > 0.
    """
    if to_latent is None:
        if inverse is None:
            raise ValueError('Provide inverse (bounded actor) or to_latent')
        to_latent = lambda q: inverse(q).clamp_min(-exit_latent_margin)
    if upper is None and cap is not None:
        upper = float(cap)
    p = -cost * own_gradient
    d = own_jump
    B = rival_total
    Q = block_rate * (rival_jumps - B * d)
    has_rivals = B > 0
    positive_p = p > 0
    normal = positive & has_rivals & positive_p
    nonpositive_gradient = positive & has_rivals & ~positive_p
    sole_active = positive & ~has_rivals
    zero_total = ~positive
    # Region tests avoid dividing by a small p: s<=0 iff Q<=p B^2 and
    # s>=U iff Q>=p (B+U)^2 (for p>0, B>0).
    exit_region = normal & (Q <= p * B.square())
    if upper is None:
        cap_region = torch.zeros_like(normal)
    else:
        cap_region = normal & ~exit_region & (Q >= p * (B + upper).square())
    interior = normal & ~exit_region & ~cap_region
    s = torch.zeros_like(old)
    if exit_region.any():
        s[exit_region] = (Q[exit_region].clamp_min(0.) / p[exit_region]).sqrt() - B[exit_region]
    if interior.any():
        s[interior] = (Q[interior] / p[interior]).sqrt() - B[interior]
    if cap_region.any():
        s[cap_region] = (upper if not torch.is_tensor(upper) else upper[cap_region])
    pg_masks = {}
    if step_rule == 'damped_br':
        signed = (1. - damping) * old + damping * s
    else:
        if step_rule not in PG_RULES:
            raise ValueError(f'step_rule must be one of {TARGET_STEP_RULES}')
        total_effort = torch.where(normal, old + B, torch.ones_like(old))
        gradient = torch.where(normal, p - Q / total_effort.square(), torch.zeros_like(p))
        if step_rule == 'pg_fixed':
            raw = -pg_step * gradient
            nonconvex = torch.zeros_like(normal)
        else:
            curvature = torch.where(normal, 2. * Q / total_effort.pow(3), torch.zeros_like(Q))
            convex = normal & (curvature > 0)
            nonconvex = normal & ~convex
            newton = -pg_step * gradient / torch.where(convex, curvature, torch.ones_like(curvature))
            if pg_trust_mode == 'up':
                downhill = torch.where(gradient > 0, -(old + pg_scale), torch.zeros_like(gradient))
            else:
                downhill = torch.where(gradient == 0, torch.zeros_like(gradient),
                                       -gradient.sign() * torch.full_like(gradient, float('inf')))
            raw = torch.where(convex, newton, downhill)
        limit = pg_trust * old.clamp_min(pg_scale)
        if pg_trust_mode == 'up':
            step = torch.minimum(raw, limit)
            clipped = normal & (raw > limit)
        elif pg_trust_mode == 'both':
            step = torch.maximum(torch.minimum(raw, limit), -limit)
            clipped = normal & (raw.abs() > limit)
        else:
            raise ValueError("pg_trust_mode must be 'both' or 'up'")
        signed = torch.where(normal, old + step, old)
        pg_masks = dict(br_pg_trust_clipped_mask=clipped, br_pg_nonconvex_mask=nonconvex)
    failed = normal & ~torch.isfinite(signed)
    update = normal & ~failed
    signed_target = old.clone()
    latent_target = old_latent.clone()
    # The state-dependent inverse consumes a full, row-aligned table. Defer
    # conversion for tensor bounds until every physical safeguard is applied.
    relabel = torch.zeros_like(update)
    masks = dict(pg_masks)
    if update.any():
        if torch.is_tensor(upper):
            signed_target[update] = signed[update]
            relabel |= update
        elif upper is None:
            safe = torch.where(update, signed, torch.zeros_like(signed))
            signed_target[update] = signed[update]
            latent_target[update] = to_latent(safe)[update]
        else:  # original capped path, kept bitwise identical
            q = signed[update]
            signed_target[update] = q
            latent_target[update] = to_latent(q)
    if entry_epsilon is None:
        enter = zero_total & (entry_change < 0)
        if enter.any():
            signed_target[enter] = entry_action
            if torch.is_tensor(upper):
                relabel |= enter
            elif upper is None:
                latent_target[enter] = to_latent(torch.full_like(old, entry_action))[enter]
            else:
                latent_target[enter] = to_latent(old.new_full((int(enter.sum()),), entry_action))
        signed_target[zero_total & ~enter] = 0.
        masks['br_sole_active_mask'] = sole_active
    else:
        alone = sole_active | zero_total
        prize = block_rate * d                     # infimum of the lone local cost
        worth = alone & positive_p & (prize < -entry_epsilon)
        not_worth = alone & positive_p & ~worth
        delta = torch.where(positive_p, entry_epsilon / p.clamp_min(torch.finfo(p.dtype).tiny),
                            torch.zeros_like(p))
        if upper is not None:
            delta = torch.minimum(delta, upper if torch.is_tensor(upper) else torch.full_like(delta, upper))
        enter = zero_total & worth
        # A lone miner already in (0, delta] is epsilon-optimal: keep it, so the
        # local cost never rises (moving up toward delta would add up to alpha*eps).
        lone_within = sole_active & worth & (old <= delta)
        stay_lone = sole_active & worth & ~lone_within
        lone_exit = sole_active & not_worth
        stay_out = zero_total & not_worth
        candidate = torch.where(stay_lone, (1. - damping) * old + damping * delta, delta)
        moving = enter | stay_lone
        if moving.any():
            signed_target[moving] = candidate[moving]
            if torch.is_tensor(upper):
                relabel |= moving
            else:
                latent_target[moving] = to_latent(torch.where(moving, candidate, torch.zeros_like(candidate)))[moving]
        if lone_exit.any():
            signed_target[lone_exit] = 0.
            latent_target[lone_exit] = -exit_latent_margin
        signed_target[stay_out] = 0.
        nonpositive_gradient = nonpositive_gradient | (alone & ~positive_p)
        masks.update(br_sole_active_mask=sole_active, br_lone_moving_to_epsilon_mask=stay_lone,
                     br_lone_within_epsilon_mask=lone_within,
                     br_lone_exit_mask=lone_exit, br_entry_declined_mask=stay_out)
    if upper is None:
        target = signed_target.clamp_min(0.)
    elif torch.is_tensor(upper):
        # Bound the signed target BEFORE any state-dependent inverse call.
        # Do not force all old>U rows to U: their proposed q may already be
        # below U or negative. Preserve negative exit labels and unchanged
        # protected/lone-miner labels. Only actual over-bound targets are cut.
        above = signed_target > upper
        masks['br_current_rate_above_bound_mask'] = old > upper
        if above.any():
            signed_target[above] = upper[above]
            relabel |= above
        if relabel.any():
            safe = torch.where(relabel, signed_target, torch.zeros_like(signed_target))
            latent_target[relabel] = to_latent(safe)[relabel]
        target = signed_target.clamp_min(0.)
    else:
        target = signed_target.clamp(0., float(upper))
    masks.update(br_normal_mask=update, br_exit_region_mask=exit_region & ~failed,
                 br_interior_mask=interior & ~failed,
                 br_nonpositive_gradient_mask=nonpositive_gradient,
                 br_computation_failed_mask=failed, br_entry_mask=enter)
    masks[upper_key] = cap_region & ~failed
    return signed_target, target, latent_target, masks


@torch.no_grad()
def actor_targets(game, profile, critic, paths, eta, *, actor_kind='exponential',
                  actor_target_max_step=.25, entry_action=.01, target_rule='gradient_clip',
                  br_damping=.5, br_exit_latent_margin=.125, entry_epsilon=None,
                  max_spending_rate=None, pg_step=None, pg_trust=None, pg_scale=None,
                  pg_trust_mode='both'):
    """Freeze one physical-action target table before fitting an actor.

    The default branch retains the original exponential actor update. In the
    projected-latent mode, signed physical targets q are fitted in latent
    space using the actor's inverse_target when available (bounded smoothstep
    for CRRA), otherwise the signed cube root. Physical targets are projected
    onto the actor's declared action interval. At S=0, a finite entry
    comparison replaces the undefined action derivative.

    ``target_rule='gradient_clip'`` is the original rule
    a + clip(-eta D, +-actor_target_max_step). ``target_rule='damped_br'``
    uses ``damped_best_response_targets``; eta and the step clip are then
    unused. ``entry_epsilon`` switches the zero-rival rows to the
    epsilon-best-response rule. For a SpendingRateActor (general model,
    damped_br only) there is no action cap; ``max_spending_rate`` optionally
    bounds proposed targets to u = c a / x <= max_spending_rate as a logged
    numerical safeguard (``br_rate_bound_region_fraction``).
    """
    if actor_kind not in ('exponential', 'projected_latent'):
        raise ValueError('Actor kind must be exponential or projected_latent')
    if target_rule not in TARGET_RULES:
        raise ValueError(f'target_rule must be one of {TARGET_RULES}')
    if target_rule in PG_RULES:
        for name, value in (('pg_step', pg_step), ('pg_trust', pg_trust), ('pg_scale', pg_scale)):
            if value is None or not (math.isfinite(value) and value > 0):
                raise ValueError(f'{name} must be finite and positive for {target_rule}')
    if target_rule in TARGET_STEP_RULES:
        if actor_kind != 'projected_latent':
            raise ValueError(f'{target_rule} requires the projected-latent actor branch')
        if not (math.isfinite(br_damping) and 0 < br_damping <= 1):
            raise ValueError('br_damping must lie in (0, 1]')
        if not (math.isfinite(br_exit_latent_margin) and br_exit_latent_margin > 0):
            raise ValueError('br_exit_latent_margin must be finite and positive')
        if entry_epsilon is not None and not (math.isfinite(entry_epsilon) and entry_epsilon > 0):
            raise ValueError('entry_epsilon must be None or finite and positive')
        if max_spending_rate is not None and not (math.isfinite(max_spending_rate) and max_spending_rate > 0):
            raise ValueError('max_spending_rate must be None or finite and positive')
    spending_actor = callable(getattr(profile.actors[critic.player], 'action_to_latent', None))
    if spending_actor and target_rule not in TARGET_STEP_RULES:
        raise ValueError(f'The uncapped spending-rate actor supports only {TARGET_STEP_RULES}')
    t, x, _ = regression_data(paths)
    actions = profile(t, x)
    i = critic.player
    g = critic.gradient(t, x)[:, i:i + 1]
    z = critic.jumps(t, x)
    if actor_kind == 'projected_latent':
        for name, value in (('eta', eta), ('actor_target_max_step', actor_target_max_step),
                            ('entry_action', entry_action)):
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f'{name} must be finite and positive')
        if (not all(torch.isfinite(value).all() for value in (actions, g, z))
                or (actions < 0).any()):
            raise FloatingPointError('Actor targets require finite critic terms and nonnegative actions')
        actor = profile.actors[i]
        bounded_inverse = getattr(actor, 'inverse_target', None)
        cap = getattr(actor, 'cap', None) if callable(bounded_inverse) else None
        if callable(bounded_inverse):
            if cap is None or not torch.isfinite(torch.as_tensor(cap)).all() or float(cap) <= 0:
                raise ValueError('An actor inverse_target requires a positive finite cap')
            if entry_action > float(cap):
                raise ValueError('entry_action must not exceed the actor cap')
            if (actions[:, i:i + 1] > cap).any():
                raise ValueError('Actor outputs exceed their declared cap')
        old = actions[:, i:i + 1]
        total = actions.sum(dim=-1, keepdim=True)
        positive = total[:, 0] > 0
        # Values on zero-total rows are placeholders, explicitly excluded from
        # all directional diagnostics. No derivative exists at those rows.
        direction = torch.zeros_like(old)
        if positive.any():
            direction[positive] = action_direction(
                game, i, actions[positive], g[positive], z[positive])
        if not torch.isfinite(direction).all():
            raise FloatingPointError('Nonfinite positive-total action derivative')
        step = (-eta * direction).clamp(-actor_target_max_step, actor_target_max_step)
        signed_target = old + step
        entry_change = -game.config.costs[i] * entry_action * g + game.config.block_rate * z[:, i:i + 1]
        signed_target[~positive] = torch.where(
            entry_change[~positive] < 0, old.new_tensor(entry_action), old.new_tensor(0.))
        target = signed_target.clamp_min(0.)
        if callable(bounded_inverse):
            target = target.clamp_max(cap)
            latent_target = bounded_inverse(signed_target)
        else:
            latent_target = signed_target.sign() * signed_target.abs().pow(1. / 3.)
        rivals = actions.clone()
        rivals[:, i] = 0.
        rival_total = rivals.sum(dim=-1, keepdim=True)
        rival_jumps = (rivals * z).sum(dim=-1, keepdim=True)
        cost = x.new_tensor(game.config.costs[i])
        block_rate = x.new_tensor(game.config.block_rate)
        clipped_mask = ((eta * direction).abs() > actor_target_max_step) & positive[:, None]
        rule_masks = {}
        if target_rule in TARGET_STEP_RULES:
            old_latent = actor.latent(t, x)
            common = dict(cost=float(game.config.costs[i]), block_rate=float(game.config.block_rate),
                          damping=br_damping, exit_latent_margin=br_exit_latent_margin,
                          entry_action=entry_action, entry_epsilon=entry_epsilon)
            if target_rule in PG_RULES:
                common.update(step_rule=target_rule, pg_step=float(pg_step), pg_trust=float(pg_trust),
                              pg_scale=float(pg_scale), pg_trust_mode=pg_trust_mode)
            if callable(bounded_inverse):
                signed_target, target, latent_target, rule_masks = damped_best_response_targets(
                    old, old_latent, g, z[:, i:i + 1], rival_total, rival_jumps, positive[:, None],
                    entry_change, cap=float(cap), inverse=bounded_inverse, **common)
            elif spending_actor:
                upper = (None if max_spending_rate is None
                         else max_spending_rate * x[:, i:i + 1] / float(game.config.costs[i]))
                signed_target, target, latent_target, rule_masks = damped_best_response_targets(
                    old, old_latent, g, z[:, i:i + 1], rival_total, rival_jumps, positive[:, None],
                    entry_change, cap=None, upper=upper, upper_key='br_rate_bound_region_mask',
                    to_latent=lambda q: actor.action_to_latent(q, x, exit_margin=br_exit_latent_margin),
                    **common)
            else:
                raise TypeError(f'{target_rule} requires a bounded or spending-rate actor')
            clipped_mask = torch.zeros_like(clipped_mask)
        if getattr(actor, 'log_space_labels', False):
            # Positive exponential actors (no exact zero): every label is the log of the
            # clipped signed target, so exits go to the floor and no row keeps a
            # latent-structure label (such as -exit_margin or a cube root).
            latent_target = actor.action_to_latent(signed_target, x)
        hamiltonian_terms = dict(
            own_gradient=g.detach(), own_jumps=z[:, i:i + 1].detach(),
            rival_total_actions=rival_total.detach(),
            rival_weighted_jumps=rival_jumps.detach(), cost=cost, block_rate=block_rate)
        old_hamiltonian = _unilateral_hamiltonian(old, **hamiltonian_terms)
        target_change = _unilateral_hamiltonian(target, **hamiltonian_terms) - old_hamiltonian
        data = dict(
            times=t, states=x, old_actions=old.detach(), directions=direction.detach(),
            targets=target.detach(), signed_action_targets=signed_target.detach(),
            latent_targets=latent_target.detach(), positive_total_mask=positive[:, None],
            zero_total_fallback_mask=(~positive)[:, None],
            entry_hamiltonian_changes=entry_change.detach(),
            old_hamiltonian=old_hamiltonian.detach(),
            target_hamiltonian_changes=target_change.detach(),
            target_step_clipped_mask=clipped_mask,
            **rule_masks, **hamiltonian_terms)
        if any(not torch.isfinite(value).all() for value in data.values()):
            raise FloatingPointError('Nonfinite projected-latent actor target table')
        return data
    direction = action_direction(game, i, actions, g, z)
    old = actions[:, i:i + 1]
    target = (old - eta * direction).clamp_min(0.)
    return dict(times=t, states=x, old_actions=old.detach(), directions=direction.detach(),
                targets=target.detach())


ACTOR_LOSSES = ('latent', 'mixed', 'poisson')
NEAR_ZERO_RULES = (None, 'one_sided')


def fit_actor(actor, optimizer, data, updates, batch, generator, *, loss_kind='latent',
              latent_weight=.1, scale_floor=.05, near_zero=None, near_zero_effort=1e-3):
    """Regress one fixed target table, without differentiating through the critic.

    ``loss_kind='latent'`` (default, v3) fits the signed latent labels only:
    mean (z - z*)^2. ``loss_kind='mixed'`` fits the physical effort directly and keeps
    a latent term:  mean (a(z) - a*)^2 / s^2 + latent_weight * mean (z - z*)^2,
    where a(z) is the actor's own latent-to-effort map and s = max(RMS of a* over
    this table, scale_floor). The effort term matches the evaluation metric; the
    latent term is needed because a(z) has zero slope for z <= 0, so only it can
    move an inactive actor back into entry, and it keeps exit labels below zero.

    ``loss_kind='poisson'`` (package 20261202a; exponential actors only) fits the physical effort with the Poisson
    deviance, the Bregman divergence of the exponential output (the matching loss of a = exp(f)):
    mean (a - y - y log(a / y)) / s, which is a / s at y = 0, with s as above. Its gradient in the actor's log
    output f is (a - y) / s on every row: it does not vanish as a -> 0, needs no label term, no label floor and no
    near-zero rule, and its unique minimizer on each row is a = y (an exit target y = 0 is approached from above).

    ``near_zero='one_sided'`` (package 20261129a; mixed loss and exponential actors only) changes the label term
    of the rows whose physical effort target is at most ``near_zero_effort`` (exits included): there it is
    latent_weight * [f - f_off]_+^2 with f_off = log of the actor's native quantity at that effort, without the
    label floor (CRRA: log(c near_zero_effort / x_i)), so such rows are no longer pulled to log(floor); every
    other row keeps latent_weight * (f - f*)^2. The effort term is unchanged on every row.
    """
    if loss_kind not in ACTOR_LOSSES:
        raise ValueError(f'loss_kind must be one of {ACTOR_LOSSES}')
    actor.train().requires_grad_(True)
    size = data['states'].shape[0]
    latent_fit = 'latent_targets' in data
    if latent_fit:
        if not callable(getattr(actor, 'latent', None)):
            raise TypeError('Signed latent regression requires a projected-latent actor')
        if any(not torch.isfinite(data[name]).all()
               for name in ('latent_targets', 'targets', 'signed_action_targets')):
            raise FloatingPointError('Nonfinite signed actor regression targets')
    mixed = loss_kind == 'mixed'
    poisson = loss_kind == 'poisson'
    if poisson:
        if not latent_fit or not getattr(actor, 'log_space_labels', False) \
                or not callable(getattr(actor, 'log_action', None)):
            raise TypeError('The Poisson actor loss needs an exponential actor')
        if near_zero is not None:
            raise ValueError('The Poisson actor loss has no near-zero rule (near_zero must be None)')
        if not (math.isfinite(scale_floor) and scale_floor > 0):
            raise ValueError('scale_floor must be finite and positive')
        if (data['targets'] < 0).any():
            raise ValueError('The Poisson actor loss needs nonnegative effort targets')
        action_scale = max(float(data['targets'].square().mean().sqrt()), float(scale_floor))
    if near_zero not in NEAR_ZERO_RULES:
        raise ValueError(f'near_zero must be one of {NEAR_ZERO_RULES}')
    one_sided = near_zero == 'one_sided'
    if one_sided:
        if not mixed or not getattr(actor, 'log_space_labels', False):
            raise TypeError('The one-sided near-zero rule needs the mixed loss and an exponential actor')
        if not (math.isfinite(near_zero_effort) and near_zero_effort > 0):
            raise ValueError('near_zero_effort must be finite and positive')
        near_rows = data['targets'] <= near_zero_effort
        with torch.no_grad():
            near_threshold = actor.log_effort_threshold(near_zero_effort, data['states'])
        if not torch.isfinite(near_threshold).all():
            raise FloatingPointError('Nonfinite near-zero thresholds')
    if mixed:
        if not latent_fit or not callable(getattr(actor, 'latent_to_action', None)):
            raise TypeError('The mixed actor loss needs latent targets and an uncapped latent actor')
        if not (math.isfinite(latent_weight) and latent_weight > 0):
            raise ValueError('latent_weight must be finite and positive')
        if not (math.isfinite(scale_floor) and scale_floor > 0):
            raise ValueError('scale_floor must be finite and positive')
        action_scale = max(float(data['targets'].square().mean().sqrt()), float(scale_floor))
    loss = None
    for _ in range(updates):
        index = torch.randint(size, (min(batch, size),), generator=generator,
                              device=generator.device).to(device=data['states'].device)
        if poisson:
            states = data['states'][index]
            prediction = actor.latent(data['times'][index], states)
            effort = actor.latent_to_action(prediction, states)
            target = data['targets'][index]
            loss = (effort - target + torch.special.xlogy(target, target)
                    - target * actor.log_action(prediction, states)).mean() / action_scale
        elif mixed:
            states = data['states'][index]
            prediction = actor.latent(data['times'][index], states)
            effort = actor.latent_to_action(prediction, states)
            if one_sided:
                label_term = torch.where(near_rows[index],
                                         (prediction - near_threshold[index]).clamp_min(0.).square(),
                                         (prediction - data['latent_targets'][index]).square())
                loss = ((effort - data['targets'][index]).square().mean() / action_scale ** 2
                        + latent_weight * label_term.mean())
            else:
                loss = ((effort - data['targets'][index]).square().mean() / action_scale ** 2
                        + latent_weight * (prediction - data['latent_targets'][index]).square().mean())
        elif latent_fit:
            prediction = actor.latent(data['times'][index], data['states'][index])
            loss = (prediction - data['latent_targets'][index]).square().mean()
        else:
            prediction = actor(data['times'][index], data['states'][index])
            loss = (prediction - data['targets'][index]).square().mean()
        if not torch.isfinite(loss):
            raise RuntimeError('Nonfinite actor target regression loss')
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        if latent_fit and any(p.grad is not None and not torch.isfinite(p.grad).all()
                              for p in actor.parameters()):
            raise FloatingPointError('Nonfinite projected-latent actor gradient')
        optimizer.step()
        if latent_fit and any(not torch.isfinite(p).all() for p in actor.parameters()):
            raise FloatingPointError('Nonfinite projected-latent actor parameters')
    with torch.no_grad():
        fitted = actor(data['times'], data['states'])
        if latent_fit:
            latent = actor.latent(data['times'], data['states'])
            positive = data['positive_total_mask']
            zero_total = data['zero_total_fallback_mask']
            fitted_hamiltonian = _unilateral_hamiltonian(fitted, **{
                name: data[name] for name in ('own_gradient', 'own_jumps',
                    'rival_total_actions', 'rival_weighted_jumps', 'cost', 'block_rate')})
            cost_change = fitted_hamiltonian - data['old_hamiltonian']
            if (not torch.isfinite(fitted).all() or (fitted < 0).any()
                    or not torch.isfinite(cost_change).all()):
                raise FloatingPointError('Nonfinite projected-latent fitted action diagnostics')
            linearized = data['directions'][positive] * (fitted - data['old_actions'])[positive]
            target_linearized = data['directions'][positive] * (data['targets'] - data['old_actions'])[positive]
            diagnostics = {
                'target_rmse': float((fitted - data['targets']).square().mean().sqrt()),
                'latent_target_rmse': float((latent - data['latent_targets']).square().mean().sqrt()),
                'linearized_cost_change': float(linearized.mean()) if positive.any() else None,
                'linearized_cost_change_scope': 'positive-total-effort rows only; undefined at zero total',
                'target_linearized_cost_change': (float(target_linearized.mean()) if positive.any() else None),
                'target_ascent_direction_fraction': (float((target_linearized > 1e-12).double().mean())
                                                     if positive.any() else None),
                'hamiltonian_cost_change': float(cost_change.mean()),
                'target_hamiltonian_cost_change': float(data['target_hamiltonian_changes'].mean()),
                'zero_total_fallback_fraction': float(zero_total.double().mean()),
                'entry_hamiltonian_change': (float(data['entry_hamiltonian_changes'][zero_total].mean())
                                              if zero_total.any() else None),
                'target_step_clipped_fraction': float(data['target_step_clipped_mask'].double().mean()),
                'projected_fraction': float((data['targets'] == 0).double().mean()),
                'fitted_zero_fraction': float((fitted == 0).double().mean()),
                'last_batch_loss': None if loss is None else float(loss.detach()),
                'regression_space': getattr(actor, 'regression_space',
                    'signed cube-root latent; action=positive_part(latent)^3'),
            }
            if mixed:
                diagnostics.update(actor_loss='mixed', actor_latent_weight=float(latent_weight),
                                   actor_action_scale=action_scale)
            if poisson:
                diagnostics.update(actor_loss='poisson', actor_action_scale=action_scale)
            if one_sided:
                positive_rows = ~near_rows
                floored = positive_rows & (data['latent_targets'] <= actor.log_floor + 1e-12)
                above = near_rows & (latent > near_threshold)
                diagnostics.update(
                    near_zero_rule='one_sided', near_zero_effort=float(near_zero_effort),
                    near_zero_fraction=float(near_rows.double().mean()),
                    positive_label_floor_fraction=float(floored.double().mean()),
                    near_zero_above_threshold_fraction=float(above.double().mean()),
                    positive_target_rmse=(float((fitted - data['targets'])[positive_rows].square().mean().sqrt())
                                          if positive_rows.any() else None),
                    near_zero_target_rmse=(float((fitted - data['targets'])[near_rows].square().mean().sqrt())
                                           if near_rows.any() else None))
            # Row-level ascent checks: a mean change can hide individual rows
            # whose local frozen-critic cost rises.
            tolerance = 1e-12 * (1. + data['old_hamiltonian'].abs())
            for prefix, change in (('target', data['target_hamiltonian_changes']),
                                   ('fitted', cost_change)):
                rising = change > tolerance
                diagnostics[f'{prefix}_hamiltonian_increase_fraction'] = float(rising.double().mean())
                diagnostics[f'{prefix}_hamiltonian_max_increase'] = float(change.max().clamp_min(0.))
            old_positive = data['old_actions'] > 0
            diagnostics['target_exit_fraction'] = float(
                (old_positive & (data['targets'] == 0)).double().mean())
            for key in sorted(data):
                if key.startswith('br_') and key.endswith('_mask'):
                    diagnostics[key[:-len('_mask')] + '_fraction'] = float(data[key].double().mean())
            if any(isinstance(value, float) and not math.isfinite(value)
                   for value in diagnostics.values()):
                raise FloatingPointError('Nonfinite projected-latent regression diagnostics')
            return diagnostics
        return {'target_rmse': float((fitted - data['targets']).square().mean().sqrt()),
                'linearized_cost_change': float((data['directions'] * (fitted - data['old_actions'])).mean()),
                'projected_fraction': float((data['targets'] == 0).double().mean()),
                'last_batch_loss': None if loss is None else float(loss.detach())}

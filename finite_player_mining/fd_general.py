"""Finite-difference reference for the general CRRA mining game (no action cap).

Model (N players, horizon T): between blocks dX_i = -c_i a_i dt; a block arrives at
total rate K whenever the total effort A = sum_j a_j > 0, and player j wins it with
probability a_j / A, which raises X_j by r. The cost of player i is g_i(X_i(T)) with
the CRRA cost g(x) = -(x^(1-gamma) - 1)/(1 - gamma) (-log x for gamma = 1), plus, from package
20261204a, the low-wealth penalty M ((L - x)_+ / L)^4 (M = ruin_penalty, L = ruin_threshold; 0 = none).

Coordinates: z_i = log x_i on a common uniform grid, so very small positive wealth is
resolved and wealth on the grid is always positive. With the spending rate
u_j = c_j a_j / x_j, dz_j/dt = -u_j between blocks, and a block won by j moves
z_j -> log(exp(z_j) + r) (not z_j + r).

Backward in time, at every node of every time layer:
1. Differences of W^{n+1}: p_i = -c_i dV_i/dx_i from a backward (upwind) difference in
   z_i, and jump differences D_ij = W_i(J_j z) - W_i(z) by linear interpolation along
   axis j.
2. The frozen local game H_i(a) = p_i a_i + K sum_j (a_j / A) D_ij is solved exactly:
   for every active set the first-order conditions are linear in the active efforts
   once A is fixed, so A solves a scalar quadratic; every candidate is then checked
   (positive efforts, p > 0, no inactive player wants to enter). Nothing from the
   neural training rule (damping, latent labels, the u <= 50 safeguard) is used.
3. Value update with the controls frozen on [t_n, t_{n+1}). Main scheme: explicit
   upwind (backward differences in z, since wealth only decreases between blocks) with
   CFL substeps delta * (sum_j u_j / h + K) <= 0.9. It discretizes the PDE in x
   consistently everywhere and is exact up to discretization on the linear test.
   Cross-check: semi-Lagrangian transport (N-linear interpolation, substeps with
   u * delta <= 0.1). Following paths, it cannot represent wealth that the PDE would
   carry below zero, so near the lower boundary it is less reliable when spending
   rates are large. Jumps use positive interpolation weights; both schemes are monotone.

Rows where no equilibrium passes the checks (including any p <= 0) are NOT silently
accepted: they keep the action of the later time layer and are counted. A state where
one miner is alone and no rival wants to enter has no attained best response (the lone
miner's cost tends to K d_i as its effort tends to 0); its value uses that limit (no
drift, the lone miner wins every block) and it is counted separately.

Boundary closures beyond [z_min, z_max]. Rival coordinates: W_i is held constant.
Own coordinate above z_max and, for gamma >= 1, below z_min ("offset"): W_i - g_i(x_i)
is held constant (exact for linear terminal costs; for gamma >= 1, g(0) is infinite and
zero wealth is never reached). Own coordinate below z_min for gamma < 1 ("absorbing"):
g(0) is finite, so a miner can spend down to zero wealth, where it can no longer mine
and its cost is exactly g_i(0); the closure W_i(x) = g_i(0) + (W_i(x_min) - g_i(0))
(x / x_min)^(1 - gamma) keeps that limit and the shape of g near zero. Both are checked
by moving the boundaries. With the low-wealth penalty of package 20261204a,
g(x) = -(x^(1-gamma) - 1)/(1 - gamma) + M ((L - x)_+ / L)^4, the absorbing closure is
W_i(x) = g_i(x) + (W_i(x_min) - g_i(x_min)) (x / x_min)^(1 - gamma), the same function as above
when M = 0, with the same limit g_i(0) = 1/(1 - gamma) + M and the penalty's shape near zero.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import itertools
import json
import math
import os
from pathlib import Path
import time

import torch

DTYPE = torch.float64
SCHEMES = ('upwind2', 'upwind', 'semi_lagrangian')


@dataclass(frozen=True)
class FDGame:
    costs: tuple[float, ...]
    risk_aversions: tuple[float, ...]
    block_rate: float = 2.
    reward: float = .5
    horizon: float = 1.
    terminal: str = 'crra'          # 'crra' or 'linear' (g(x) = -x, exact test)
    # Low-wealth penalty (package 20261204a): g(x) = -U(x) + ruin_penalty ((ruin_threshold - x)_+ / ruin_threshold)^4
    ruin_penalty: float = 0.
    ruin_threshold: float = 0.

    def __post_init__(self):
        if len(self.costs) != len(self.risk_aversions) or not self.costs:
            raise ValueError('costs and risk_aversions must be nonempty and equally long')
        if any(c <= 0 for c in self.costs) or any(g <= 0 for g in self.risk_aversions):
            raise ValueError('costs and risk aversions must be positive')
        if self.terminal not in ('crra', 'linear'):
            raise ValueError("terminal must be 'crra' or 'linear'")
        if not (math.isfinite(self.ruin_penalty) and self.ruin_penalty >= 0):
            raise ValueError('ruin_penalty must be finite and nonnegative')
        if self.ruin_penalty > 0 and (self.terminal != 'crra' or not self.ruin_threshold > 0):
            raise ValueError('the low-wealth penalty needs the crra terminal and a positive ruin_threshold')
        if self.ruin_penalty == 0 and self.ruin_threshold != 0:
            raise ValueError('ruin_threshold needs ruin_penalty > 0')

    @property
    def n(self) -> int:
        return len(self.costs)

    @classmethod
    def from_game_config(cls, config, players=None) -> FDGame:
        players = range(len(config.costs)) if players is None else players
        return cls(costs=tuple(float(config.costs[i]) for i in players),
                   risk_aversions=tuple(float(config.risk_aversions[i]) for i in players),
                   block_rate=float(config.block_rate), reward=float(config.reward),
                   horizon=float(config.horizon), ruin_penalty=float(getattr(config, 'ruin_penalty', 0.)),
                   ruin_threshold=float(getattr(config, 'ruin_threshold', 0.)))

    def terminal_cost(self, i: int, x: torch.Tensor) -> torch.Tensor:
        if self.terminal == 'linear':
            return -x
        gamma = self.risk_aversions[i]
        cost = -x.log() if gamma == 1. else -torch.expm1((1. - gamma) * x.log()) / (1. - gamma)
        if self.ruin_penalty > 0:
            cost = cost + self.ruin_penalty * ((self.ruin_threshold - x).clamp_min(0.) / self.ruin_threshold).pow(4)
        return cost

    def terminal_cost_at_zero(self, i: int) -> float:
        """lim_{x -> 0} g_i(x) for gamma < 1: 1/(1 - gamma), plus the low-wealth penalty M (its depth is 1 at 0)."""
        return 1. / (1. - self.risk_aversions[i]) + self.ruin_penalty


@dataclass(frozen=True)
class FDGrid:
    z_min: float
    z_max: float
    points: int
    time_steps: int

    def __post_init__(self):
        if not (self.z_max > self.z_min and self.points >= 3 and self.time_steps >= 1):
            raise ValueError('Need z_max > z_min, points >= 3, time_steps >= 1')

    @property
    def h(self) -> float:
        return (self.z_max - self.z_min) / (self.points - 1)

    def axis(self) -> torch.Tensor:
        return torch.linspace(self.z_min, self.z_max, self.points, dtype=DTYPE)


# --------------------------------------------------------------------------- local game

def local_cost(a, p, D, block_rate):
    """H_i(a) = p_i a_i + K sum_j (a_j/A) D_ij for A > 0, and 0 when A = 0 (rows: P x N)."""
    A = a.sum(1, keepdim=True)
    share = torch.where(A > 0, a / A.clamp_min(torch.finfo(a.dtype).tiny), torch.zeros_like(a))
    jump = block_rate * (D * share[:, None, :]).sum(2)
    return p * a + torch.where(A > 0, jump, torch.zeros_like(jump))


def stage_nash(p, D, block_rate, *, free=None, fixed=None, previous=None, tol=1e-9):
    """Exact local Nash equilibria of the frozen stage game, vectorized over P nodes.

    p: (P, N) marginal effort costs p_i = -c_i dV_i/dx_i; D: (P, N, N) jump differences
    D[:, i, j] = W_i(J_j z) - W_i(z). Players with free[i] False play fixed[:, i].
    previous: (P, N) actions used to select among several equilibria (closest wins;
    without it the smallest total effort wins).

    For an active set S, with G_ij = D_ij - D_ii, the first-order conditions are
    p_i A^2 = K sum_{j != i} a_j G_ij (i in S). For fixed A they are linear in a_S:
    a_S = y A^2 - w with M y = p_S / K, M w = c_S (M = G restricted to S, c from fixed
    players), and A = sum a_S + A_F gives q A^2 - A + s = 0. A candidate is accepted
    only if every active effort is positive, every free player has p > 0 and no free
    inactive player gains by entering (Q_k <= p_k A^2 with Q_k = K sum_j a_j G_kj). For
    p_i > 0 and Q_i = p_i A^2 > 0 each active player's cost is strictly convex in its own
    effort, so the first-order condition is a global best response.

    Returns actions (P, N), lone (P,) index of a lone-limit miner (-1 if none), and a
    dict of per-node flags: n_valid, multiple, no_equilibrium, nonpositive_p.
    """
    P, N = p.shape
    dtype = p.dtype
    K = float(block_rate)
    free = torch.ones(N, dtype=torch.bool) if free is None else torch.as_tensor(free, dtype=torch.bool)
    free_idx = [i for i in range(N) if bool(free[i])]
    a_fixed = torch.zeros_like(p) if fixed is None else torch.where(free[None, :], torch.zeros_like(p), fixed)
    A_F = a_fixed.sum(1)
    d = D.diagonal(dim1=1, dim2=2)
    G = D - d[:, :, None]
    c = K * (G * a_fixed[:, None, :]).sum(2)                      # K sum_{fixed k} a_k G_ik
    p_free_ok = (p[:, free_idx] > 0).all(1) if free_idx else torch.ones(P, dtype=torch.bool)

    cand_a, cand_ok, cand_lone = [], [], []

    def check(a):
        """Equilibrium checks for complete action rows a (P, N)."""
        A = a.sum(1)
        ok = p_free_ok & torch.isfinite(a).all(1) & (a >= 0).all(1)
        scale = (p.abs() * A[:, None].square() + (K * (a[:, None, :] * G).abs()).sum(2)).clamp_min(1e-300)
        Q = K * (a[:, None, :] * G).sum(2)                        # Q_k for every player k
        pA2 = p * A[:, None].square()
        for k in free_idx:
            active = a[:, k] > 0
            foc = (pA2[:, k] - Q[:, k]).abs() <= 1e3 * tol * scale[:, k]
            no_entry = Q[:, k] <= pA2[:, k] + tol * scale[:, k]
            ok &= torch.where(active, foc, no_entry)
        return ok & (A > 0)

    # Every free player out. With active fixed rivals this is checked like any candidate;
    # with nobody active it is an equilibrium only if no free player gains by entering
    # alone (the lone cost tends to K d_k as the effort tends to 0).
    a = a_fixed.clone()
    if free_idx:
        alone_ok = p_free_ok.clone()
        for k in free_idx:
            alone_ok &= K * d[:, k] >= 0
        cand_a.append(a)
        cand_ok.append(torch.where(A_F > 0, check(a), alone_ok))
        cand_lone.append(torch.full((P,), -1))

    for size in range(1, len(free_idx) + 1):
        for S in itertools.combinations(free_idx, size):
            S = list(S)
            if size == 1:
                i = S[0]
                with torch.no_grad():
                    # Rivals fixed with A_F > 0: p_i A^2 = c_i.
                    A = torch.where((c[:, i] > 0) & (p[:, i] > 0) & (A_F > 0),
                                    (c[:, i].clamp_min(0) / p[:, i].clamp_min(1e-300)).sqrt(),
                                    torch.full_like(A_F, float('nan')))
                a = a_fixed.clone()
                a[:, i] = A - A_F
                ok = check(a) & (a[:, i] > 0)
                cand_a.append(a); cand_ok.append(ok); cand_lone.append(torch.full((P,), -1))
                # Lone-limit candidate: nobody else active, own prize positive, and no
                # free rival wants to enter against an infinitesimal lone miner.
                lone_ok = p_free_ok & (A_F == 0) & (K * d[:, i] < 0)
                for k in free_idx:
                    if k != i:
                        lone_ok &= G[:, k, i] <= 0
                cand_a.append(torch.zeros_like(p)); cand_ok.append(lone_ok)
                cand_lone.append(torch.full((P,), i))
                continue
            M = G[:, S][:, :, S]
            rhs = torch.stack([p[:, S] / K, c[:, S] / K], dim=2)
            sol, info = torch.linalg.solve_ex(M, rhs)
            solvable = info == 0
            y, w = sol[..., 0], sol[..., 1]
            q, s = y.sum(1), A_F - w.sum(1)
            disc = 1. - 4. * q * s
            sq = disc.clamp_min(0).sqrt()
            roots = [2. * s / (1. + sq),                                         # stable small root
                     torch.where(q.abs() > 1e-300, (1. + sq) / (2. * q), torch.full_like(q, float('nan')))]
            for A in roots:
                a = a_fixed.clone()
                a[:, S] = y * A[:, None].square() - w
                ok = solvable & (disc >= 0) & (A > 0) & (a[:, S] > 0).all(1) & check(a)
                cand_a.append(a); cand_ok.append(ok); cand_lone.append(torch.full((P,), -1))

    acts = torch.stack(cand_a, 1)                                  # (P, C, N)
    oks = torch.stack(cand_ok, 1) & torch.isfinite(acts).all(2)
    lones = torch.stack(cand_lone, 1)
    acts = torch.nan_to_num(acts, nan=0., posinf=0., neginf=0.)
    if previous is not None:
        score = (acts - previous[:, None, :]).abs().sum(2)
    else:
        score = acts.sum(2)
    score = torch.where(oks, score, torch.full_like(score, float('inf')))
    best = score.argmin(1)
    rows = torch.arange(P)
    found = oks.any(1)
    chosen = acts[rows, best]
    lone = torch.where(found, lones[rows, best], torch.full((P,), -1))
    differs = ((acts - chosen[:, None, :]).abs().amax(2) > 1e-7 * (1 + chosen.abs().amax(1))[:, None]) \
        | (lones != lone[:, None])
    multiple = (oks & differs).any(1) & found
    if fixed is not None:
        chosen = torch.where(free[None, :], chosen, fixed)
    flags = dict(n_valid=oks.sum(1), multiple=multiple, no_equilibrium=~found,
                 nonpositive_p=~p_free_ok)
    return chosen, lone, flags


# --------------------------------------------------------------------------- grid operators

class Operators:
    """Interpolation, differences and closures on the N-dimensional log-wealth grid."""

    def __init__(self, game: FDGame, grid: FDGrid, lower_closure: str = 'auto'):
        if lower_closure not in ('auto', 'offset'):
            raise ValueError("lower_closure must be 'auto' or 'offset'")
        self.game, self.grid = game, grid
        self.absorbing = [lower_closure == 'auto' and game.terminal == 'crra' and gamma < 1
                          for gamma in game.risk_aversions]
        self.N, self.n, self.h = game.n, grid.points, grid.h
        self.z = grid.axis()
        self.x = self.z.exp()
        self.shape = (self.n,) * self.N
        self.numel = self.n ** self.N
        # Node coordinates as (numel, N) without materializing more than needed.
        mesh = torch.meshgrid(*([self.z] * self.N), indexing='ij')
        self.Z = torch.stack([m.reshape(-1) for m in mesh], 1)
        self.X = self.Z.exp()
        # Jump targets along one axis: log(exp(z) + r).
        target = torch.log(self.x + game.reward)
        pos = (target - grid.z_min) / self.h
        lo = pos.floor().clamp(0, self.n - 1).long()
        self.jump_beyond = target > grid.z_max + 1e-12
        lo = torch.where(self.jump_beyond, torch.full_like(lo, self.n - 1), lo)
        hi = (lo + 1).clamp_max(self.n - 1)
        frac = torch.where(self.jump_beyond, torch.zeros_like(pos), (pos - lo).clamp(0, 1))
        frac = torch.where(hi == lo, torch.zeros_like(frac), frac)
        self.jump_lo, self.jump_hi, self.jump_frac, self.jump_target = lo, hi, frac, target
        self.g_zmax = [float(game.terminal_cost(i, torch.tensor([math.exp(grid.z_max)], dtype=DTYPE)))
                       for i in range(self.N)]
        self.g_zmin = [float(game.terminal_cost(i, torch.tensor([math.exp(grid.z_min)], dtype=DTYPE)))
                       for i in range(self.N)]
        self.jump_offset = [torch.where(self.jump_beyond,
                                        game.terminal_cost(i, target.exp()) - self.g_zmax[i],
                                        torch.zeros_like(target)) for i in range(self.N)]

    def _along(self, values, axis):
        view = [1] * self.N
        view[axis] = self.n
        return values.reshape(view)

    def terminal(self) -> torch.Tensor:
        return torch.stack([self.game.terminal_cost(i, self.X[:, i]).reshape(self.shape)
                            for i in range(self.N)])

    def jump_values(self, W):
        """J[i, j] = W_i(J_j z) on the grid: (N, N, *shape)."""
        out = []
        for i in range(self.N):
            row = []
            for j in range(self.N):
                lo = W[i].index_select(j, self.jump_lo)
                hi = W[i].index_select(j, self.jump_hi)
                f = self._along(self.jump_frac, j)
                v = lo + f * (hi - lo)
                if i == j:
                    v = v + self._along(self.jump_offset[i], j)
                row.append(v)
            out.append(torch.stack(row))
        return torch.stack(out)

    def below(self, i, at_zmin, z):
        """Own-coordinate closure of W_i at z < z_min from its value at z_min."""
        if self.absorbing[i]:
            ratio = torch.exp((1. - self.game.risk_aversions[i]) * (torch.as_tensor(z, dtype=DTYPE) - self.grid.z_min))
            if self.game.ruin_penalty > 0:
                # W_i - g_i decays like x^(1 - gamma), so W_i -> g_i(0) and the shape of the low-wealth penalty
                # near zero is kept; without the penalty this is the same function as the line below.
                g = self.game.terminal_cost(i, torch.as_tensor(z, dtype=DTYPE).exp())
                return g + (at_zmin - self.g_zmin[i]) * ratio
            g0 = self.game.terminal_cost_at_zero(i)
            return g0 + (at_zmin - g0) * ratio
        g = self.game.terminal_cost(i, torch.as_tensor(z, dtype=DTYPE).exp())
        return at_zmin + (g - self.g_zmin[i])

    def backward_difference(self, Wi, i, axis):
        """dW_i/dz_axis by a backward difference; closure ghost below z_min."""
        first = Wi.narrow(axis, 0, 1)
        if i == axis:
            first = self.below(i, first, self.grid.z_min - self.h)
        shifted = torch.cat([first, Wi.narrow(axis, 0, self.n - 1)], dim=axis)
        return (Wi - shifted) / self.h

    def own_backward_difference(self, W):
        """dW_i/dz_i for every player: (N, *shape)."""
        return torch.stack([self.backward_difference(W[i], i, i) for i in range(self.N)])

    def eno2_derivative(self, Wi, i, axis):
        """Second-order ENO upwind derivative dW_i/dz_axis (Osher-Shu), closure ghosts.

        Candidates: (3W_k - 4W_{k-1} + W_{k-2})/(2h) and (W_{k+1} - W_{k-1})/(2h); the
        stencil with the smaller second difference is used.
        """
        n, h = self.n, self.h
        first, last = Wi.narrow(axis, 0, 1), Wi.narrow(axis, n - 1, 1)
        if i == axis:
            g = lambda z: float(self.game.terminal_cost(i, torch.tensor([math.exp(z)], dtype=DTYPE)))
            zl, zh = self.grid.z_min, self.grid.z_max
            below2 = self.below(i, first, zl - 2 * h)
            below1 = self.below(i, first, zl - h)
            above = last + (g(zh + h) - self.g_zmax[i])
        else:
            below2 = below1 = first
            above = last
        P = torch.cat([below2, below1, Wi, above], dim=axis)          # Wi[k] = P[k + 2]
        Dm = (P.narrow(axis, 2, n) - P.narrow(axis, 1, n)) / h          # D^- at k
        Dm_prev = (P.narrow(axis, 1, n) - P.narrow(axis, 0, n)) / h     # D^- at k - 1
        Dm_next = (P.narrow(axis, 3, n) - P.narrow(axis, 2, n)) / h     # D^- at k + 1
        a, b = Dm - Dm_prev, Dm_next - Dm
        return Dm + .5 * torch.where(a.abs() <= b.abs(), a, b)

    def own_eno2_derivative(self, W):
        return torch.stack([self.eno2_derivative(W[i], i, i) for i in range(self.N)])

    def interpolate(self, W, Zq, chunk=1 << 18):
        """N-linear interpolation of every W_i at query points Zq (Q, N), offset closure."""
        Q = Zq.shape[0]
        flatW = W.reshape(self.N, -1)
        out = torch.empty(self.N, Q, dtype=DTYPE)
        strides = [self.n ** (self.N - 1 - k) for k in range(self.N)]
        for start in range(0, Q, chunk):
            zq = Zq[start:start + chunk]
            zc = zq.clamp(self.grid.z_min, self.grid.z_max)
            pos = (zc - self.grid.z_min) / self.h
            lo = pos.floor().clamp(0, self.n - 2).long()
            frac = (pos - lo).clamp(0, 1)
            acc = torch.zeros(self.N, zq.shape[0], dtype=DTYPE)
            for corner in itertools.product((0, 1), repeat=self.N):
                idx = torch.zeros(zq.shape[0], dtype=torch.long)
                weight = torch.ones(zq.shape[0], dtype=DTYPE)
                for k, bit in enumerate(corner):
                    idx += (lo[:, k] + bit) * strides[k]
                    weight *= frac[:, k] if bit else 1. - frac[:, k]
                acc += weight[None, :] * flatW[:, idx]
            for i in range(self.N):
                low = zq[:, i] < self.grid.z_min
                high = zq[:, i] > self.grid.z_max
                if high.any():
                    acc[i, high] += (self.game.terminal_cost(i, zq[high, i].exp())
                                     - self.game.terminal_cost(i, zc[high, i].exp()))
                if low.any():
                    acc[i, low] = self.below(i, acc[i, low], zq[low, i])
            out[:, start:start + chunk] = acc
        return out


# --------------------------------------------------------------------------- solver

@dataclass
class SolveOptions:
    scheme: str = 'upwind2'
    store_steps: int = 64               # store actions/values at t = k T / store_steps
    chunk: int = 1 << 17
    cfl: float = .9                     # upwind: delta * (sum_j u_j / h + K) <= cfl
    cfl2: float = .5                    # upwind2 (ENO2 + SSP-RK2): same bound with cfl2
    sl_max_shift: float = .1            # semi-Lagrangian only: u * delta <= sl_max_shift per substep
    lower_closure: str = 'auto'         # 'auto': absorbing for gamma < 1, offset otherwise; 'offset'
    tol: float = 1e-9
    free: tuple[bool, ...] | None = None  # None: every player optimizes (Nash)


def _layer_controls(ops, W, block_rate, previous, options, fixed):
    """Local Nash controls for every node from W at the later layer."""
    N, numel = ops.N, ops.numel
    if options.scheme == 'upwind2':
        dW = ops.own_eno2_derivative(W).reshape(N, -1)
    else:
        dW = ops.own_backward_difference(W).reshape(N, -1)
    J = ops.jump_values(W).reshape(N, N, -1)
    Wf = W.reshape(N, -1)
    actions = torch.empty(numel, N, dtype=DTYPE)
    lone = torch.empty(numel, dtype=torch.long)
    counts = dict(no_equilibrium=0, multiple=0, nonpositive_p=0, lone_limit=0)
    costs = torch.tensor(ops.game.costs, dtype=DTYPE)
    for start in range(0, numel, options.chunk):
        sl = slice(start, start + options.chunk)
        X = ops.X[sl]
        p = -costs[None, :] * dW[:, sl].T / X                       # p_i = -c_i dV_i/dx_i
        D = (J[:, :, sl] - Wf[:, None, sl]).permute(2, 0, 1)
        prev = None if previous is None else previous[sl]
        fx = None if fixed is None else fixed[sl]
        a, ln, flags = stage_nash(p, D, block_rate, free=options.free, fixed=fx,
                                  previous=prev, tol=options.tol)
        bad = flags['no_equilibrium']
        if bad.any():
            fallback = torch.zeros_like(a) if prev is None else prev
            a = torch.where(bad[:, None], fallback, a)
            ln = torch.where(bad, torch.full_like(ln, -1), ln)
        actions[sl], lone[sl] = a, ln
        counts['no_equilibrium'] += int(bad.sum())
        counts['multiple'] += int(flags['multiple'].sum())
        counts['nonpositive_p'] += int(flags['nonpositive_p'].sum())
        counts['lone_limit'] += int((ln >= 0).sum())
    return actions, lone, J, counts


def _step(ops, W, J, actions, lone, dt, options):
    """W at the earlier layer from W at the later one with frozen controls."""
    N, numel = ops.N, ops.numel
    K = ops.game.block_rate
    Wf = W.reshape(N, -1)
    Jf = J.reshape(N, N, -1)
    A = actions.sum(1)
    share = torch.where(A[:, None] > 0, actions / A.clamp_min(1e-300)[:, None], torch.zeros_like(actions))
    is_lone = lone >= 0
    if is_lone.any():
        share[is_lone] = torch.nn.functional.one_hot(lone[is_lone], N).to(DTYPE)
    blocks = A > 0
    blocks |= is_lone
    jump_mean = (Jf * share.T[None, :, :]).sum(1)                   # sum_j share_j W_i(J_j z)
    costs = torch.tensor(ops.game.costs, dtype=DTYPE)
    u = costs[None, :] * actions / ops.X                            # spending rates (0 for lone)
    info = dict(max_spending_rate=float(u.max()), foot_below_fraction=0., substeps=1)
    if options.scheme == 'semi_lagrangian':
        # Freezing the spending rate over a step is consistent only where u * delta is
        # small, so the transport is split into substeps with u * delta <= sl_max_shift.
        # Each substep reads the previous one at the foot, so the speed is re-evaluated
        # along the characteristic. Jumps are taken from the node at the layer start.
        substeps = max(1, math.ceil(dt * float(u.max()) / options.sl_max_shift))
        delta = dt / substeps
        info['substeps'] = substeps
        moving = (u > 0).any(1)
        foot = ops.Z[moving] - u[moving] * delta
        info['foot_below_fraction'] = float((foot < ops.grid.z_min).any(1).double().sum()) / numel
        cur = W
        for _ in range(substeps):
            flat = cur.reshape(N, -1).clone()
            if moving.any():
                flat[:, moving] = ops.interpolate(cur, foot, chunk=options.chunk)
            cur = flat.reshape(W.shape)
        transported = cur.reshape(N, -1)
        stay = math.exp(-K * dt)
        new = torch.where(blocks[None, :], stay * transported + (1. - stay) * jump_mean, transported)
        return new.reshape(W.shape), info
    if options.scheme == 'upwind2':
        return _step_upwind2(ops, W, Jf, share, blocks, u, dt, options, info)
    # Explicit upwind with CFL substeps (controls frozen over the layer).
    rate = (u / ops.h).sum(1) + K * blocks.double()
    substeps = max(1, math.ceil(dt * float(rate.max()) / options.cfl))
    delta = dt / substeps
    info['substeps'] = substeps
    cur = W
    for s in range(substeps):
        Jc = Jf if s == 0 else ops.jump_values(cur).reshape(N, N, -1)
        jm = jump_mean if s == 0 else (Jc * share.T[None, :, :]).sum(1)
        cf = cur.reshape(N, -1)
        drift = torch.zeros_like(cf)
        for j in range(N):
            back = torch.stack([ops.backward_difference(cur[i], i, j) for i in range(N)]).reshape(N, -1)
            drift -= u[:, j][None, :] * back
        jump_term = K * blocks.double()[None, :] * (jm - cf)
        cur = (cf + delta * (drift + jump_term)).reshape(W.shape)
    return cur, info


def _step_upwind2(ops, W, Jf, share, blocks, u, dt, options, info):
    """ENO2 upwind transport and jumps, SSP-RK2 (Heun) substeps, controls frozen."""
    N = ops.N
    K = ops.game.block_rate
    rate = (u / ops.h).sum(1) + K * blocks.double()
    substeps = max(1, math.ceil(dt * float(rate.max()) / options.cfl2))
    delta = dt / substeps
    info['substeps'] = substeps
    jump_on = K * blocks.double()[None, :]
    shareT = share.T[None, :, :]

    def L(cur, J=None):
        cf = cur.reshape(N, -1)
        J = ops.jump_values(cur).reshape(N, N, -1) if J is None else J
        out = jump_on * ((J * shareT).sum(1) - cf)
        for j in range(N):
            if bool((u[:, j] > 0).any()):
                d = torch.stack([ops.eno2_derivative(cur[i], i, j) for i in range(N)]).reshape(N, -1)
                out -= u[:, j][None, :] * d
        return out

    cur = W
    for s in range(substeps):
        cf = cur.reshape(N, -1)
        w1 = cf + delta * L(cur, Jf if s == 0 else None)
        w1 = w1.reshape(W.shape)
        cur = (.5 * cf + .5 * (w1.reshape(N, -1) + delta * L(w1))).reshape(W.shape)
    return cur, info


def _atomic_save(obj, path: Path):
    tmp = path.with_name(path.name + '.tmp')
    torch.save(obj, tmp)
    os.replace(tmp, path)


def solve(game: FDGame, grid: FDGrid, options: SolveOptions | None = None, *, output=None,
          fixed_policy=None, resume=False, max_seconds=None, checkpoint_every=16, log=print):
    """March backward from T to 0. Returns a dict (in memory when output is None).

    With output (a directory), stored layers go to layer_XXXX.pt, the float64 state to
    state.pt every checkpoint_every layers, and the run can be resumed. fixed_policy(t, X)
    returns (numel, N) actions for players with free[i] False.
    """
    options = options or SolveOptions()
    if options.scheme not in SCHEMES:
        raise ValueError(f'scheme must be one of {SCHEMES}')
    if options.free is not None and len(options.free) != game.n:
        raise ValueError('free must have one entry per player')
    if options.free is not None and not all(options.free) and fixed_policy is None:
        raise ValueError('fixed_policy is required when some players are not free')
    M = grid.time_steps
    if M % options.store_steps:
        raise ValueError('time_steps must be a multiple of store_steps')
    every = M // options.store_steps
    dt = game.horizon / M
    ops = Operators(game, grid, options.lower_closure)
    identity = dict(game=asdict(game), grid=asdict(grid),
                    options={k: v for k, v in asdict(options).items() if k != 'chunk'})
    out_dir = None if output is None else Path(output)
    stored = {}
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        state_path = out_dir / 'state.pt'
        ident_path = out_dir / 'identity.json'
        if resume:
            if json.loads(ident_path.read_text()) != json.loads(json.dumps(identity)):
                raise ValueError('Resume identity mismatch')
            state = torch.load(state_path, weights_only=True)
            n0, W, previous = int(state['layer']), state['W'], state['previous']
            diagnostics = json.loads(state['diagnostics'])
        else:
            if any(out_dir.iterdir()):
                raise ValueError('A new FD run needs an empty output directory')
            ident_path.write_text(json.dumps(identity, indent=2))
            resume = False
    if out_dir is None or not resume:
        n0, W, previous = M, ops.terminal(), None
        diagnostics = []
        _store(stored, out_dir, M, M * dt, None, W, None)
    started = time.time()
    for n in range(n0 - 1, -1, -1):
        t = n * dt
        fixed = None if fixed_policy is None else fixed_policy(t, ops.X)
        actions, lone, J, counts = _layer_controls(ops, W, game.block_rate, previous, options, fixed)
        W, info = _step(ops, W, J, actions, lone, dt, options)
        if not torch.isfinite(W).all():
            raise FloatingPointError(f'Nonfinite value at layer {n}')
        previous = actions
        diagnostics.append(dict(layer=n, t=t, **counts, **info))
        if n % every == 0:
            _store(stored, out_dir, n, t, actions, W, lone)
        done = n == 0
        timed_out = max_seconds is not None and time.time() - started > max_seconds
        if out_dir is not None and (done or timed_out or n % checkpoint_every == 0):
            # Diagnostics travel inside the same atomic file as the state they belong to.
            _atomic_save(dict(layer=n, W=W, previous=previous, diagnostics=json.dumps(diagnostics)),
                         out_dir / 'state.pt')
        if n % max(1, M // 8) == 0:
            log(f'FD layer {n}/{M} t={t:.4f} flags no_eq={counts["no_equilibrium"]} '
                f'multiple={counts["multiple"]} p<=0={counts["nonpositive_p"]} lone={counts["lone_limit"]} '
                f'max_u={info["max_spending_rate"]:.3g} substeps={info["substeps"]}')
        if timed_out and not done:
            log(f'FD paused at layer {n}')
            return dict(status='paused', layer=n)
    summary = summarize_diagnostics(diagnostics, ops)
    if out_dir is not None:
        (out_dir / 'summary.json').write_text(json.dumps(summary, indent=2))
        return dict(status='complete', summary=summary, output=str(out_dir))
    return dict(status='complete', summary=summary, layers=stored, game=game, grid=grid,
                options=options, diagnostics=diagnostics)


def _store(stored, out_dir, n, t, actions, W, lone):
    # Stored layers are float32 in memory and on disk; the march itself is float64.
    item = dict(layer=n, t=t, values=W.float(),
                actions=None if actions is None else actions.float(),
                lone=None if lone is None else lone.to(torch.int8))
    if out_dir is None:
        stored[n] = item
    else:
        _atomic_save({k: v for k, v in item.items() if v is not None}, Path(out_dir) / f'layer_{n:05d}.pt')


def summarize_diagnostics(diagnostics, ops):
    total = ops.numel * max(1, len(diagnostics))
    keys = ('no_equilibrium', 'multiple', 'nonpositive_p', 'lone_limit')
    out = {f'{k}_fraction': sum(d[k] for d in diagnostics) / total for k in keys}
    out.update({f'{k}_layers': sum(d[k] > 0 for d in diagnostics) for k in keys})
    out['max_spending_rate'] = max(d['max_spending_rate'] for d in diagnostics)
    out['max_foot_below_fraction'] = max(d['foot_below_fraction'] for d in diagnostics)
    out['max_substeps'] = max(d['substeps'] for d in diagnostics)
    out['jump_beyond_zmax_fraction_per_axis'] = float(ops.jump_beyond.double().mean())
    out['layers'] = len(diagnostics)
    out['nodes'] = ops.numel
    return out


# --------------------------------------------------------------------------- queries

class FDSolution:
    """Read stored layers (in memory or from a directory) and interpolate at (t, x)."""

    def __init__(self, source):
        if isinstance(source, dict):
            self.game, self.grid = source['game'], source['grid']
            closure = source['options'].lower_closure
            self._layers = source['layers']
            self._dir = None
        else:
            self._dir = Path(source)
            ident = json.loads((self._dir / 'identity.json').read_text())
            self.game, self.grid = FDGame(**{k: tuple(v) if isinstance(v, list) else v
                                             for k, v in ident['game'].items()}), FDGrid(**ident['grid'])
            closure = ident['options'].get('lower_closure', 'offset')
            self._layers = {}
        self.ops = Operators(self.game, self.grid, closure)
        self.dt = self.game.horizon / self.grid.time_steps

    def layer(self, n):
        if n not in self._layers:
            if self._dir is None:
                raise KeyError(f'Layer {n} was not stored')
            self._layers[n] = torch.load(self._dir / f'layer_{n:05d}.pt', weights_only=True)
        return self._layers[n]

    def stored_layer_for(self, t):
        n = int(math.floor(t / self.dt + 1e-9))
        return n

    def values(self, t, x):
        n = self.stored_layer_for(t)
        W = self.layer(n)['values'].to(DTYPE)
        return self.ops.interpolate(W, x.log()).T

    def actions(self, t, x):
        """Effort a_i(t, x) (piecewise constant on the layer); N-linear in z, clamped."""
        n = self.stored_layer_for(t)
        a = self.layer(n)['actions'].to(DTYPE)
        A = a.T.reshape((self.game.n,) + self.ops.shape)
        zc = x.log().clamp(self.grid.z_min, self.grid.z_max)
        # Actions are interpolated without the terminal-cost offset and held constant outside.
        return _plain_interpolate(self.ops, A, zc).T

    def outside_fraction(self, x):
        z = x.log()
        return float(((z < self.grid.z_min) | (z > self.grid.z_max)).any(1).double().mean())


def _plain_interpolate(ops, F, Zq):
    flat = F.reshape(F.shape[0], -1)
    strides = [ops.n ** (ops.N - 1 - k) for k in range(ops.N)]
    pos = (Zq - ops.grid.z_min) / ops.h
    lo = pos.floor().clamp(0, ops.n - 2).long()
    frac = (pos - lo).clamp(0, 1)
    acc = torch.zeros(F.shape[0], Zq.shape[0], dtype=DTYPE)
    for corner in itertools.product((0, 1), repeat=ops.N):
        idx = torch.zeros(Zq.shape[0], dtype=torch.long)
        weight = torch.ones(Zq.shape[0], dtype=DTYPE)
        for k, bit in enumerate(corner):
            idx += (lo[:, k] + bit) * strides[k]
            weight *= frac[:, k] if bit else 1. - frac[:, k]
        acc += weight[None, :] * flat[:, idx]
    return acc

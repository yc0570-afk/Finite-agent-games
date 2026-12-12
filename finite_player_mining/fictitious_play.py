"""Damped simultaneous fictitious play for the N-player mining game (CARA, linear and general CRRA terminal
costs), with converged policy-gradient best responses.

Run from the CRRA directory (the output must be new or empty; --resume continues a paused run in it):
    python -m finite_player_mining.fictitious_play --model cara --players 10 --outer-damping 0.5 \
        --outer-iterations 40 --workers 10 --threads 1 --seed 0 --output /absolute/new/dir
    ... --mode smoke: tiny settings, an execution check only (not an accuracy experiment)

Round k = 0, 1, ..., K - 1:
1. Rivals. Every player faces frozen copies of the damped mixture profile of round k - 1 (round 0: the initial
   actors).
2. Best responses, all players in parallel (--workers processes; the results do not depend on it). Player i
   repeats inner rounds until its policy stops moving (should_stop): fit its critic to fresh games, build the
   projected policy-gradient target q = a - eta(t, x) d_hat with the curvature-scaled ('secant') step, i.e. a
   step of size `damping` towards the minimizer of the frozen-critic local Hamiltonian, and fit the actor.
   The search starts from the player's best response of round k - 1.
3. Acceptance test. The search result C must not be worse than its start S against the same rivals: on
   acceptance_paths paired games C is rejected if a game's cost rises by more than acceptance_catastrophe
   times the range of S's costs, or if mean J(C) - J(S) > max(acceptance_z SE, acceptance_relative |J(S)|).
   A rejected search is undone (actor, critic and both Adam states); after acceptance_reset_after consecutive
   rejections the player's critic is refitted from scratch.
4. Gain (reported). J_i(M) - J_i(C, rest of M) on gap_paths paired games, M the frozen mixture profile: the
   undamped best-response residual in cost, i.e. player i's exploitability of the previous profile.
5. Damping. Every player's policy becomes (1 - eta) x its previous policy + eta x its new best response, the
   EFFORTS mixed at every state (t, x). The mixture is exact: a weighted ensemble of the initial actor and
   every round's best response with weights (1 - eta)^k and eta (1 - eta)^(k - j); members whose weight
   falls below mixture_prune are dropped and the remaining weights renormalized.

Why damping. With exact best responses every eta keeps the same fixed points (the Nash equilibria). eta = 1
is the undamped iteration of Han, Hu and Long (2020); with ten players it cycles: the Jacobian of the joint
best-response map at the Nash point has spectral radius 1.96 (CARA) and 2.46 (linear), its leading
eigenvalue negative, along all active players moving together. The damped map has eigenvalues
1 - eta + eta mu: locally stable for eta < 0.676 (CARA) and 0.578 (linear); spectral radius 0.735 / 0.741
at eta = 0.5. eta_k = 1/k instead of a constant would be classical fictitious play.

Games (--players 4 or 10). Ten players: costs evenly spaced from 0.2 to 0.3, risk aversions over the
four-player ranges (CARA 0.25-0.75, CRRA 0.2-0.8; CRRA was 0.5-2.0 before package 20261203a), every actor
starting at effort 0.32 (total 3.2, as 4 x 0.8). Actors: CARA and linear output effort (Euler drift); CRRA
outputs a spending rate (exponential drift, so wealth stays positive); latent structure q = max(f, 0)^3 with
exact zeros.

Evaluation. CARA and linear: the analytic Nash point (monitor states every round, 24000 held-out games at
the end). CRRA with four players: the finite-difference Nash afterwards (scripts.fp_fd_compare). CRRA with
ten players: no reference (gains and final probes only). Final probes: per player, a fresh converged
best-response search against the final profile and its cost gain.

Exponential actors (--actor exp, package FiniteAgentGames-Clean-DampedFP-Exp-20261126d). The latent output
max(f, 0)^3 (exact zeros) is replaced by q = exp(min(f, log exp_cap)) > 0: effort (CARA, linear) or spending rate
(CRRA), so every effort is strictly positive and the total effort never vanishes. Same network body, same start
(f = log of the latent actors' initial effort or rate, so both forms start from the same policy), same targets;
the regression labels are log(clip(q*, exp_floor, exp_cap)), so an exit target is fitted at log(exp_floor). The
damped mixtures mix exp members exactly as latent ones (efforts at every state). Reports count a player as
inactive at effort <= inactive_threshold (1e-3) instead of exactly 0. --actor latent (default) is bitwise
identical to package 20261126b.

Sobolev critic (--sobolev-beta beta, package FiniteAgentGames-Clean-DampedFP-Sobolev-20261126b). With beta > 0
every critic fit of the training (the shared pretraining, the warm-up before a search, the inner rounds, a fresh
critic after rejections) minimizes MSE + beta S, S the residual Sobolev term of sobolev.critic_objective, which
needs the score (gradient of the log density) of the states of the profile being evaluated. Each player has its
own score network (implicit score matching): pretrained once on the initial profile, then refreshed at the start
of every best-response search on the profile (search start, frozen rivals) and frozen during the search. A
refresh simulates fresh games of that profile once and takes Adam steps on minibatches of their time-state pairs.
Gains, acceptance tests, final probes and evaluations do not use critics' Sobolev terms (probes: fresh value-only
critics, the same yardstick for every beta). beta = 0 creates no score and gives the value-only runs of package
20261126a bitwise.

Package FiniteAgentGames-Clean-DampedFP-Paper-20261202b (Sobolev critics, CRRA). --sobolev-weighting cutoff|utility
weights the gradient error of the physical residual Sobolev term by W = diag(w(x_j)): the cutoff weight
1 / (1 + (c / x_j)^k) (--sobolev-cutoff c, --sobolev-cutoff-power k; defaults 0.5, 4) or the utility weight
x_j^(2 gamma_j); the identity keeps its derivative term, div(W grad R) = sum_j (w_j R_jj + w_j' R_j), so the term
stays unbiased with the exact score and has the same minimizer R = h. --sobolev-control-variate uses the critic's own
residual R_bar (detached) as a control variate in any coordinates: (Y - g) -> (Y - g - R_bar) and
-2 grad R_bar . W grad R added, which leaves the expectation unchanged (integration by parts). Defaults: the forms of
package 20261202a, bitwise. Checkpoint version 12.

Package FiniteAgentGames-Clean-DampedFP-Paper-20261202a. (1) --exp-loss poisson (exp actors): the actor fits the
effort with the Poisson deviance (a - y - y log(a / y)) / s, the Bregman divergence of the exponential output: its
gradient in the log output f is (a - y) / s, so it does not vanish near zero effort and needs no label term, label
floor or near-zero rule (training.fit_actor). (2) --monitor-law initial: the monitor states of every model are
simulated under the constant initial latent profile, as for CRRA, so no step of the algorithm uses the analytic
Nash point (CARA, linear); it is used for evaluation only. With the defaults ('mixed', 'nash') runs are bitwise
identical to package 20261130a. Checkpoint version 11.

Actor initialization (--actor-init, package FiniteAgentGames-Clean-DampedFP-RandomInit-20261130a; exp actors
only). The exp actor's log output is f = f0 + N(t, x): f0 a constant, N the network (its last layer linear2).
'constant' (default): f0 = log of the constant start (initial_action as effort, or the CRRA spending rate cost x
initial_action / median initial wealth) and linear2 starts at zero, so every actor starts exactly at that
constant; runs are bitwise identical to package 20261129b. 'perturbed': the same f0, with linear2 at PyTorch's
default (random) initialization: a random policy around the constant start (on the monitor states, seeds
0-2: the mean of N is between about -1.5 and 1.6 depending on the player, a per-player factor of about 0.2 to 5
on the constant start; its standard deviation across states is about 0.35-0.7; |N| reaches about 2-3).
'random': linear2 random and f0 = 0 (PyTorch's default initialization throughout, as the notebook packages had
with another network body): q = exp(N), near 1 up to those factors (effort, or CRRA spending rate), whatever the
number of players. The hidden layer (linear1) is the same draw in all three; the
random start is drawn from the run's seed (a different seed, a different start). The CRRA monitor states are
simulated under the fixed constant latent profile, so they do not depend on this choice. Latent actors keep the
constant start (a random latent network has exact-zero regions where the effort term has no gradient).
Checkpoint version 10.

Per-player Sobolev coordinates (package FiniteAgentGames-Clean-DampedFP-PlayerCoords-20261129b).
sobolev_coordinates may list one entry per player, comma-separated (e.g. 'physical,physical,physical,log', CRRA if
any entry is 'log'): the Sobolev term of player i's critic is then taken in player i's coordinates in every critic
fit, the shared pretraining of round 1 included (one form per critic on the same games), with the same score
network (LogScoreNetwork: the physical score from forward, s_z from log_score). Equal entries are stored as one
entry, and with one entry runs are bitwise identical to package 20261129a. Checkpoint version 9.

Exp actor loss options (package FiniteAgentGames-Clean-DampedFP-ExpFix-20261129a). actor_latent_weight sets the
label-term weight of the mixed actor loss (default 0.3; the local ratio label term / effort term is 9 a^(-2/3)
times larger for exp actors than for latent ones). exp_near_zero = 'one_sided' (exp actors): rows whose effort
target is at most exp_near_zero_effort keep the effort term but their label term only penalises f above the log
of the native quantity at that effort (CRRA: log(c exp_near_zero_effort / x_i)), instead of pulling them to
log(exp_floor). With the defaults (0.3, 'floor') runs are bitwise identical to package 20261128a.

Sobolev fixes (package FiniteAgentGames-Clean-DampedFP-SobolevFix-20261128a). sobolev_coordinates = 'log' (CRRA
only): the residual Sobolev term in log-wealth coordinates (derivatives in z = log x, the log-coordinate score
s_z), which removes the 1/x factors of the physical score (s_z - 1)/x that, with the heavy-tailed labels Y - g of
the most risk-averse players at low wealth, let a few low-wealth states dominate the term. score_validation_games
> 0: every score fit also simulates that many independent games of the profile and keeps the network (and Adam
state) with the lowest implicit score-matching loss on them, so that repeated warm-started refreshes on small
samples cannot overfit cumulatively. With the defaults ('physical', 0) runs are bitwise identical to package
20261126d.

Package FiniteAgentGames-Clean-DampedFP-20261126a: the damped scheme of package 20261125a with every other
scheme and option removed. A run is bitwise identical to package 20261125a with --scheme simultaneous
--outer-damping eta (same seed, settings and threads per process). Damped runs of package 20261125a can be
read by load_run_profiles (config_from_checkpoint).
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
import fcntl
import io
import json
import math
import os
from pathlib import Path
import time

import torch

from .crra_evaluation import compare_costs
from .crra_experiment import ExperimentConfig, make_critic, make_profile, unilateral_update
from .model import (ConstantPolicy, GameConfig, MiningGame, initial_median, network_wealth, rate_scale,
                    with_crra_parameters, with_game_parameters, with_initial_wealth, with_ruin_penalty)
from .networks import (EffortActor, ExpEffortActor, ExpRateActor, NotebookBody, PolicyProfile, SpendingRateActor,
                       time_column, wealth_features)
from .simulator import simulate
from .sobolev import LogScoreNetwork, ScoreNetwork, score_matching_loss
from .training import fit_critics, regression_data

# 10: this package (actor_init). 9: package 20261129b (per-player Sobolev coordinates). 8: package 20261129a.
# 7: package 20261128a. 6: package 20261126d (actor_form). 5: package 20261126b (score states). 4: package
# 20261126a. 3: package 20261125a. 3-9 are readable by load_run_profiles, not resumable here.
# 14: package 20261204c (config fields crra_costs, crra_risk_aversions); 13: package 20261204b (ruin_penalty,
# ruin_threshold); 12: packages 20261202b-20261204a. 15: package 20261208a (initial_wealth_mean, initial_wealth_std).
# 16: package 20261210a (crra_reward, crra_block_rate; the exp_cap option).
# 17: package 20261211a (critic_wealth_spread, network_wealth_spread).
CHECKPOINT_VERSION = 17
READABLE_CHECKPOINTS = (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17)
ACTOR_INITS = ('constant', 'perturbed', 'random')
EXP_NEAR_ZERO = ('floor', 'one_sided')
EXP_LOSSES = ('mixed', 'poisson')
MONITOR_LAWS = ('nash', 'initial')
SOBOLEV_WEIGHTINGS = ('none', 'cutoff', 'utility')
CRITIC_FORMS = ('additive', 'relative', 'scaled')
SOBOLEV_COORDINATES = ('physical', 'log')


def player_sobolev_coordinates(value, players):
    """The Sobolev coordinates of every player (package 20261129b): `value` is one entry of SOBOLEV_COORDINATES
    for all players, or one comma-separated entry per player (e.g. 'physical,physical,physical,log'). Returns a
    tuple of `players` entries."""
    if not isinstance(value, str):
        raise ValueError('sobolev_coordinates must be a string')
    parts = tuple(part.strip() for part in value.split(','))
    if len(parts) == 1:
        parts = parts * players
    if len(parts) != players:
        raise ValueError(f'sobolev_coordinates needs one entry, or one entry per player ({players})')
    if any(part not in SOBOLEV_COORDINATES for part in parts):
        raise ValueError(f'every sobolev_coordinates entry must be one of {SOBOLEV_COORDINATES}')
    return parts


def coordinates_label(value):
    """'P1-P3 physical, P4 log' for per-player coordinates; None for one entry for every player."""
    parts = [part.strip() for part in str(value).split(',')]
    if len(set(parts)) <= 1:
        return None
    groups, start = [], 0
    for i in range(1, len(parts) + 1):
        if i == len(parts) or parts[i] != parts[start]:
            players = f'P{start + 1}' if i - start == 1 else f'P{start + 1}-P{i}'
            groups.append(f'{players} {parts[start]}')
            start = i
    return ', '.join(groups)


def _sobolev_form(config, player):
    """The residual Sobolev form of player `player` (0-based): 'residual_log' in log coordinates, else 'residual'."""
    coordinates = player_sobolev_coordinates(config.sobolev_coordinates, config.players)[player]
    form = 'residual_log' if coordinates == 'log' else 'residual'
    # Package 20261202b modifiers (sobolev.parse_sobolev_form); none with the defaults (the forms of 20261202a).
    if getattr(config, 'sobolev_weighting', 'none') == 'cutoff':
        form += f'+cut:{config.sobolev_cutoff!r}:{config.sobolev_cutoff_power!r}'
    elif getattr(config, 'sobolev_weighting', 'none') == 'utility':
        form += '+utility'
    if getattr(config, 'sobolev_control_variate', False):
        form += '+cv'
    return form
MODELS = ('cara', 'linear', 'crra')
ACTOR_FORMS = ('latent', 'exp')
PLAYERS = (4, 10)
# Starting effort of every actor: the same total initial effort (3.2) for 4 and 10 players. With 0.8 each,
# ten players start at total effort 8, against which every first best response is 0.
INITIAL_ACTIONS = {4: .8, 10: .32}
# Profile names in reports and load_run_profiles, as in package 20261125a: simultaneous_final, ...
NAME = 'simultaneous'
STEP_RULES = {'secant': 'damped_br', 'newton': 'pg_newton'}
FIT_KEYS = ('near_zero_fraction', 'positive_label_floor_fraction', 'near_zero_above_threshold_fraction',
            'positive_target_rmse', 'near_zero_target_rmse',
            'target_rmse', 'latent_target_rmse', 'hamiltonian_cost_change',
            'target_hamiltonian_cost_change', 'projected_fraction', 'fitted_zero_fraction',
            'br_exit_region_fraction', 'br_nonpositive_gradient_fraction', 'br_entry_fraction',
            'br_sole_active_fraction', 'br_rate_bound_region_fraction', 'br_pg_trust_clipped_fraction')


def game_config(model, players=4):
    """The four-player games, or the ten-player games (costs 0.2-0.3, risk aversions over the four-player
    ranges, all evenly spaced)."""
    if players not in PLAYERS:
        raise ValueError(f'players must be one of {PLAYERS}')
    four = players == 4
    if model == 'cara':
        return GameConfig.four_player_participation() if four else GameConfig.ten_player_participation()
    if model == 'linear':
        return GameConfig.four_player_linear_general() if four else GameConfig.ten_player_linear_general()
    if model == 'crra':
        return GameConfig.four_player_crra_general() if four else GameConfig.ten_player_crra_general()
    raise ValueError(f'model must be one of {MODELS}')


def fp_game_config(config):
    """The game of a run: game_config(model, players) with the low-wealth penalty of the run's config, if it sets
    one (package 20261204b: --ruin-penalty, --ruin-threshold; None, None: the preset, M = 10 below L = 0.2), and its
    costs and risk aversions, if it sets them (package 20261204c: --costs, --risk-aversions; None: the preset)."""
    game = with_ruin_penalty(game_config(config.model, config.players), config.ruin_penalty, config.ruin_threshold)
    game = with_game_parameters(game, config.crra_costs, config.crra_risk_aversions,
                                getattr(config, 'crra_reward', None), getattr(config, 'crra_block_rate', None))
    # Package 20261208a: initial wealth N(mean, sd^2) for every miner (--initial-wealth-mean, --initial-wealth-std).
    game = with_initial_wealth(game, config.initial_wealth_mean, config.initial_wealth_std)
    # Package 20261211a: every network standardizes wealth as (x - xbar) / network_wealth_spread (only the
    # networks' inputs change: GameConfig.wealth_spread is read by model.network_wealth and nothing else).
    spread = getattr(config, 'network_wealth_spread', None)
    return game if spread is None else replace(game, wealth_spread=float(spread))


def scale_spread(config):
    """Package 20261211a (--critic-wealth-spread auto, --network-wealth-spread auto): sqrt(s0^2 + r^2 K T / n) of
    the run's game, the spread of initial wealth (sd s0) and of one player's block rewards over the horizon T when
    the n players share the K T blocks equally. It is s0 when blocks barely move wealth (the wealth-90 games of
    package 20261208a: 5.00) and 11.86 in the paper setting (4 or 10 players)."""
    game = fp_game_config(replace(config, critic_wealth_spread=None, network_wealth_spread=None))
    return math.sqrt(game.initial_std ** 2 + game.reward ** 2 * game.block_rate * game.horizon / config.players)


def _critic_game(game, config):
    """The game the critics are built with: the run's game, whose critics standardize wealth as
    (x - xbar) / critic_wealth_spread when the run sets it (package 20261211a). Only the critics' inputs change."""
    spread = getattr(config, 'critic_wealth_spread', None)
    return game if spread is None else MiningGame(replace(game.config, wealth_spread=float(spread)))


def model_record(game_config):
    """The game recorded in checkpoints and reports: asdict(game_config), without the fields of package 20261208a
    (reference_wealth, wealth_spread) when they have their defaults, so that the record of every earlier game is
    unchanged and earlier runs stay readable."""
    record = _plain(asdict(game_config))
    if record.get('reference_wealth') == 0 and record.get('wealth_spread') == 1:
        del record['reference_wealth'], record['wealth_spread']
    return record


def _spread_argument(text):
    """--critic-wealth-spread / --network-wealth-spread: a positive number or 'auto' (scale_spread)."""
    if text == 'auto':
        return text
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f'expected a positive number or auto, got {text!r}')
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError(f'expected a positive number or auto, got {text!r}')
    return value


def _float_list(text):
    """'0.2,0.3,0.25,0.65' -> (0.2, 0.3, 0.25, 0.65) (command-line lists of the general CRRA game)."""
    try:
        values = tuple(float(v) for v in text.split(','))
    except ValueError:
        raise argparse.ArgumentTypeError(f'expected comma-separated numbers, got {text!r}')
    return values


@dataclass(frozen=True)
class FPConfig:
    """Every setting is the same for all three models."""
    model: str = 'crra'
    seed: int = 0
    players: int = 4
    # Outer damping eta: each round every policy becomes (1 - eta) x its previous policy + eta x its new best
    # response, efforts mixed at every state. Not the inner target damping `damping` below, which acts inside
    # one best-response search.
    outer_damping: float = .5
    # Mixture members whose weight falls below this are dropped (the rest renormalized); 0 keeps all.
    mixture_prune: float = 1e-4
    outer_iterations: int = 40          # rounds
    # Best-response acceptance test (see acceptance_test).
    acceptance_test: bool = True
    acceptance_paths: int = 4096
    acceptance_z: float = 3.
    acceptance_relative: float = .001
    acceptance_catastrophe: float = 10.
    acceptance_reset_after: int = 2
    pg_step: str = 'secant'
    damping: float = .5
    # Converged best responses (see should_stop): after min_rounds, stop once the player's mean policy has
    # stopped moving relative to its own round-to-round noise. first_*: the first round.
    first_min_rounds: int = 20
    first_max_rounds: int = 100
    min_rounds: int = 10
    max_rounds: int = 60
    stop_window: int = 5
    stationarity_ratio: float = 1.
    negligible_change: float = .001
    change_floor: float = .05
    critic_pretrain: int = 800
    critic_warmup: int = 50
    width: int = 64
    initial_action: float | None = None   # None: INITIAL_ACTIONS[players] (0.8 for 4, 0.32 for 10)
    steps: int = 32
    critic_updates: int = 20
    critic_batch: int = 256
    critic_lr: float = .001
    target_paths: int = 512
    actor_updates: int = 200
    actor_batch: int = 2048
    actor_lr: float = .001
    actor_latent_weight: float = .3
    actor_scale_floor: float = .05
    entry_epsilon: float = 1e-4
    exit_margin: float = .125
    max_spending_rate: float = 50.     # spending-rate actors only (CRRA); a logged safeguard
    monitor_paths: int = 512
    gap_paths: int = 4096
    gap_steps: int = 32
    gap_chunk: int = 1024
    evaluation_paths: int = 24000
    evaluation_steps: tuple = (64, 128)
    evaluation_chunk: int = 1000
    probe_critic_pretrain: int = 100
    probe_min_rounds: int = 10
    probe_max_rounds: int = 60
    probe_evaluation_paths: int = 24000
    final_reserve_seconds: int = 3600
    # Sobolev critic (see the module docstring). sobolev_beta = 0: value-only, no score (package 20261126a).
    sobolev_beta: float = 0.
    sobolev_microbatch: int = 512          # critic points per Sobolev backward pass (memory only)
    score_width: int = 64
    score_lr: float = .001
    score_batch: int = 1024                # time-state pairs per score Adam step
    score_pretrain_games: int = 8192       # the initial profile, once
    score_pretrain_updates: int = 5000
    score_refresh_games: int = 2048        # at the start of every search (rounds 2, 3, ...)
    score_refresh_updates: int = 500
    # Package 20261128a. sobolev_coordinates: 'physical' (the residual form of package 20261126b) or 'log' (CRRA
    # only: the residual form in log-wealth coordinates, sobolev.critic_objective(sobolev_form='residual_log')).
    # Package 20261129b: or one comma-separated entry per player, e.g. 'physical,physical,physical,log' (the
    # Sobolev term of player i's critic in player i's coordinates); equal entries are stored as one.
    # score_validation_games > 0: every score fit (pretraining and refreshes) also simulates that many independent
    # games of the same profile and keeps the network and Adam state with the lowest implicit score-matching loss
    # on score_validation_pairs of their time-state pairs, checked before the first step and every
    # score_validation_every steps (0: no validation, the fits of package 20261126b).
    sobolev_coordinates: str = 'physical'
    score_validation_games: int = 0
    score_validation_every: int = 50
    score_validation_pairs: int = 16384
    # Actor output (see the module docstring): 'latent' q = max(f, 0)^3 or 'exp' q = exp(min(f, log exp_cap)).
    actor_form: str = 'latent'
    exp_floor: float = 1e-4                # exp actors: labels of targets <= floor sit at log(floor)
    exp_cap: float = 50.                   # exp actors: numerical safeguard on effort (or CRRA spending rate)
    inactive_threshold: float = 1e-3       # exp actors: effort at or below this is reported inactive
    # Package 20261129a (exp actors only): 'floor' (default, package 20261126d: every label is
    # log(clip(q*, exp_floor, exp_cap))) or 'one_sided': rows whose effort target is <= exp_near_zero_effort get the
    # one-sided label term actor_latent_weight * [f - log(native quantity at that effort)]_+^2 instead
    # (training.fit_actor). actor_latent_weight (above) is the label-term weight of both actor forms.
    exp_near_zero: str = 'floor'
    exp_near_zero_effort: float = 1e-3
    # Package 20261130a (exp actors only): the start of the trained actors, f = f0 + N(t, x). 'constant' (default,
    # package 20261129b): f0 = log(constant start), last layer of N at zero. 'perturbed': the same f0, last layer
    # at PyTorch's default random initialization. 'random': last layer random and f0 = 0 (q = exp(N) near 1).
    actor_init: str = 'constant'
    # Package 20261202a. exp_loss (exp actors only): 'mixed' (default, packages 20261126d-20261130a: effort term plus
    # actor_latent_weight x label term, see exp_near_zero) or 'poisson': the Poisson deviance of the effort,
    # (a - y - y log(a / y)) / s, the Bregman divergence of the exponential output (training.fit_actor), with no label
    # term, label floor or near-zero rule. monitor_law: the law of the fixed monitor states used by the inner stopping
    # rule and the per-round reports. 'nash' (default, as before): the analytic Nash law for CARA and linear, the
    # constant initial latent profile for CRRA. 'initial': the constant initial latent profile for every model, so
    # that no step of the algorithm uses the reference solution (CRRA: identical to 'nash').
    exp_loss: str = 'mixed'
    monitor_law: str = 'nash'
    # Package 20261202b (Sobolev critics). sobolev_weighting (CRRA, physical coordinates only): 'none' (default,
    # W = I), 'cutoff': W = diag(1 / (1 + (sobolev_cutoff / x_j)^sobolev_cutoff_power)), or 'utility':
    # W = diag(x_j^(2 gamma_j));
    # sobolev_control_variate: the critic's own residual (detached) as a control variate of the Sobolev term, any
    # coordinates (sobolev.weighted_sobolev_integrand). Defaults: the forms of package 20261202a, bitwise.
    sobolev_weighting: str = 'none'
    sobolev_cutoff: float = .5
    sobolev_cutoff_power: float = 4.
    sobolev_control_variate: bool = False
    # Package 20261204b (general CRRA only): the low-wealth penalty M ((L - x)_+ / L)^4 of the terminal utility,
    # M = ruin_penalty, L = ruin_threshold (GameConfig fields of the same names). None, None (default): the preset
    # of the game, M = 10 below L = 0.2 (package 20261204a). Both or neither; 0, 0 is the game without the penalty
    # (package 20261203b). fp_game_config builds the game of a run from them.
    ruin_penalty: float | None = None
    ruin_threshold: float | None = None
    # Package 20261204c (general CRRA only): the costs and relative risk aversions of the game, one per player
    # (GameConfig.costs, risk_aversions); None: the preset's (four players: costs 0.2, 0.3, 0.25, 0.65, risk
    # aversions 0.2, 0.4, 0.6, 0.8; ten: evenly spaced 0.2-0.3 and 0.2-0.8).
    crra_costs: tuple[float, ...] | None = None
    crra_risk_aversions: tuple[float, ...] | None = None
    # Package 20261210a (general CRRA only): the reward r of a block and the block rate K (GameConfig.reward,
    # block_rate); None: the preset's (0.5 and 2). With them the game of Li, Reppen and Sircar (2024) can be run in
    # units of 90 days (see della/submit_paper_setting.sh).
    crra_reward: float | None = None
    crra_block_rate: float | None = None
    # Package 20261208a (CARA, linear, general CRRA): every miner's initial wealth N(initial_wealth_mean,
    # initial_wealth_std^2) (model.with_initial_wealth, which also standardizes the networks' wealth inputs, scales
    # the CRRA spending-rate actors and references the CARA cost to the mean). None, None (default): the preset law.
    initial_wealth_mean: float | None = None
    initial_wealth_std: float | None = None
    # Package 20261208a (CARA only): 'relative' critics V = g (1 + (T - t) N) with the relative regression
    # (V - Y) / g (networks.RelativeValueCritic); 'additive' (default): V = g + (T - t) N, as every earlier package.
    # Package 20261209a (every model): 'scaled' critics V = g + s (T - t) N, s = g' / g'(xbar) the marginal terminal
    # cost normalized at the median initial wealth, every regression on (V - Y) / s (networks.ScaledValueCritic).
    critic_form: str = 'additive'
    # Package 20261211a (with initial_wealth_mean and initial_wealth_std, whose networks standardize wealth as
    # (x - xbar) / initial_wealth_std): the spread of the critics' inputs only (critic_wealth_spread) or of every
    # network's, actors, critics and scores (network_wealth_spread; critic_wealth_spread, if also set, wins for the
    # critics). None (default): initial_wealth_std, as before. scale_spread gives the --...-spread auto value.
    critic_wealth_spread: float | None = None
    network_wealth_spread: float | None = None

    def __post_init__(self):
        if self.model not in MODELS:
            raise ValueError(f'model must be one of {MODELS}')
        if self.pg_step not in STEP_RULES:
            raise ValueError(f'pg_step must be one of {tuple(STEP_RULES)}')
        if isinstance(self.players, bool) or self.players not in PLAYERS:
            raise ValueError(f'players must be one of {PLAYERS}')
        for name in ('outer_damping', 'mixture_prune'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f'{name} must be a finite number')
            object.__setattr__(self, name, float(value))
        if not 0. < self.outer_damping < 1.:
            raise ValueError('outer_damping must be in (0, 1); the undamped scheme (1) is in package 20261125a')
        if not 0. <= self.mixture_prune < .01:
            raise ValueError('mixture_prune must be in [0, 0.01)')
        if self.mixture_prune >= self.outer_damping * (1. - self.outer_damping):
            raise ValueError('mixture_prune must be below outer_damping * (1 - outer_damping): the two newest '
                             'members are always kept')
        if self.initial_action is None:
            object.__setattr__(self, 'initial_action', INITIAL_ACTIONS[self.players])
        if isinstance(self.seed, bool) or not isinstance(self.seed, int) or not 0 <= self.seed < 100000:
            raise ValueError('seed must be an integer from 0 through 99999')
        for name in ('damping', 'stationarity_ratio', 'negligible_change', 'change_floor',
                     'initial_action', 'critic_lr', 'actor_lr',
                     'actor_latent_weight', 'actor_scale_floor', 'entry_epsilon', 'exit_margin',
                     'max_spending_rate', 'acceptance_z', 'acceptance_relative', 'acceptance_catastrophe'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) \
                    or not math.isfinite(value) or value <= 0:
                raise ValueError(f'{name} must be finite and positive')
            object.__setattr__(self, name, float(value))
        if self.damping > 1:
            raise ValueError('damping must be in (0, 1]')
        if self.actor_form not in ACTOR_FORMS:
            raise ValueError(f'actor_form must be one of {ACTOR_FORMS}')
        for name in ('exp_floor', 'exp_cap', 'inactive_threshold'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                    or value <= 0:
                raise ValueError(f'{name} must be finite and positive')
            object.__setattr__(self, name, float(value))
        if not self.exp_floor < self.inactive_threshold < self.exp_cap:
            raise ValueError('exp_floor < inactive_threshold < exp_cap is required')
        if self.exp_near_zero not in EXP_NEAR_ZERO:
            raise ValueError(f'exp_near_zero must be one of {EXP_NEAR_ZERO}')
        if self.exp_near_zero != 'floor' and self.actor_form != 'exp':
            raise ValueError("exp_near_zero 'one_sided' applies to exp actors only (--actor exp)")
        value = self.exp_near_zero_effort
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError('exp_near_zero_effort must be finite and positive')
        if self.actor_init not in ACTOR_INITS:
            raise ValueError(f'actor_init must be one of {ACTOR_INITS}')
        if self.actor_init != 'constant' and self.actor_form != 'exp':
            raise ValueError("actor_init 'perturbed' and 'random' apply to exp actors only (--actor exp)")
        object.__setattr__(self, 'exp_near_zero_effort', float(value))
        if self.exp_loss not in EXP_LOSSES:
            raise ValueError(f'exp_loss must be one of {EXP_LOSSES}')
        if self.exp_loss == 'poisson' and self.actor_form != 'exp':
            raise ValueError("exp_loss 'poisson' applies to exp actors only (--actor exp)")
        if self.exp_loss == 'poisson' and self.exp_near_zero != 'floor':
            raise ValueError("exp_loss 'poisson' has no label term: exp_near_zero must stay 'floor'")
        if self.monitor_law not in MONITOR_LAWS:
            raise ValueError(f'monitor_law must be one of {MONITOR_LAWS}')
        if self.sobolev_weighting not in SOBOLEV_WEIGHTINGS:
            raise ValueError(f'sobolev_weighting must be one of {SOBOLEV_WEIGHTINGS}')
        for name in ('sobolev_cutoff', 'sobolev_cutoff_power'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                    or value <= 0:
                raise ValueError(f'{name} must be finite and positive')
            object.__setattr__(self, name, float(value))
        if self.sobolev_weighting != 'cutoff' and (self.sobolev_cutoff, self.sobolev_cutoff_power) != (.5, 4.):
            raise ValueError("sobolev_cutoff and sobolev_cutoff_power apply to sobolev_weighting 'cutoff' only")
        if not isinstance(self.sobolev_control_variate, bool):
            raise ValueError('sobolev_control_variate must be True or False')
        beta = self.sobolev_beta
        if isinstance(beta, bool) or not isinstance(beta, (int, float)) or not math.isfinite(beta) or beta < 0:
            raise ValueError('sobolev_beta must be finite and nonnegative')
        object.__setattr__(self, 'sobolev_beta', float(beta))
        if isinstance(self.score_lr, bool) or not isinstance(self.score_lr, (int, float)) \
                or not math.isfinite(self.score_lr) or self.score_lr <= 0:
            raise ValueError('score_lr must be finite and positive')
        object.__setattr__(self, 'score_lr', float(self.score_lr))
        parts = player_sobolev_coordinates(self.sobolev_coordinates, self.players)
        if 'log' in parts and self.model != 'crra':
            raise ValueError("sobolev_coordinates 'log' needs positive wealth: the general CRRA model only")
        # One entry when every player has the same coordinates (the runs of package 20261129a), else one per player.
        object.__setattr__(self, 'sobolev_coordinates', parts[0] if len(set(parts)) == 1 else ','.join(parts))
        if self.sobolev_weighting != 'none':
            if self.sobolev_beta == 0:
                raise ValueError('sobolev_weighting needs a Sobolev critic (sobolev_beta > 0)')
            if self.model != 'crra':
                raise ValueError('sobolev_weighting needs positive wealth: the general CRRA model only')
            if set(parts) != {'physical'}:
                raise ValueError("sobolev_weighting is a weight in physical coordinates: sobolev_coordinates must be "
                                 "'physical'")
        if self.sobolev_control_variate and self.sobolev_beta == 0:
            raise ValueError('sobolev_control_variate needs a Sobolev critic (sobolev_beta > 0)')
        if (self.ruin_penalty is None) != (self.ruin_threshold is None):
            raise ValueError('ruin_penalty and ruin_threshold go together (both or neither)')
        if self.ruin_penalty is not None:
            if self.model != 'crra':
                raise ValueError('the low-wealth penalty (ruin_penalty, ruin_threshold) is for the general CRRA '
                                 'model only')
            for name in ('ruin_penalty', 'ruin_threshold'):
                value = getattr(self, name)
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                        or value < 0:
                    raise ValueError(f'{name} must be finite and nonnegative')
                object.__setattr__(self, name, float(value))
            if (self.ruin_penalty > 0) != (self.ruin_threshold > 0):
                raise ValueError('ruin_threshold must be positive when ruin_penalty > 0, and 0 when ruin_penalty = 0')
        # The crra_* names are historical (package 20261204c); from package 20261210b they also set the CARA game
        # (risk aversions then absolute: finite and positive).
        gamma_ok, gamma_what = ((lambda v: 0 < v < 1), 'in (0, 1)') if self.model == 'crra' else \
            ((lambda v: v > 0), 'finite and positive')
        for name, ok, what in (('crra_costs', lambda v: v > 0, 'finite and positive'),
                               ('crra_risk_aversions', gamma_ok, gamma_what)):
            values = getattr(self, name)
            if values is None:
                continue
            if self.model not in ('crra', 'cara'):
                raise ValueError(f'{name} is for the general CRRA and the CARA models only')
            if isinstance(values, (str, bytes)) or not hasattr(values, '__len__') or len(values) != self.players:
                raise ValueError(f'{name}: one value per player ({self.players}) expected')
            for v in values:
                if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not ok(v):
                    raise ValueError(f'{name}: values must be {what}; got {v!r}')
            object.__setattr__(self, name, tuple(float(v) for v in values))
        for name in ('crra_reward', 'crra_block_rate'):
            value = getattr(self, name)
            if value is None:
                continue
            if self.model not in ('crra', 'cara'):
                raise ValueError(f'{name} is for the general CRRA and the CARA models only')
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                    or value <= 0:
                raise ValueError(f'{name} must be finite and positive')
            object.__setattr__(self, name, float(value))
        if self.critic_form not in CRITIC_FORMS:
            raise ValueError(f'critic_form must be one of {CRITIC_FORMS}')
        if self.critic_form == 'relative' and self.model != 'cara':
            raise ValueError('the relative critic needs a positive terminal cost: CARA only')
        if self.critic_form in ('relative', 'scaled') and self.sobolev_beta > 0 and (
                self.sobolev_weighting != 'none' or self.sobolev_control_variate
                or set(player_sobolev_coordinates(self.sobolev_coordinates, self.players)) != {'physical'}):
            raise ValueError('the relative and scaled critics take the plain residual Sobolev term in physical '
                             'coordinates')
        if (self.initial_wealth_mean is None) != (self.initial_wealth_std is None):
            raise ValueError('initial_wealth_mean and initial_wealth_std go together (both or neither)')
        if self.initial_wealth_mean is not None:
            for name in ('initial_wealth_mean', 'initial_wealth_std'):
                value = getattr(self, name)
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                        or value <= 0:
                    raise ValueError(f'{name} must be finite and positive')
                object.__setattr__(self, name, float(value))
        for name in ('critic_wealth_spread', 'network_wealth_spread'):
            value = getattr(self, name)
            if value is None:
                continue
            if self.initial_wealth_mean is None:
                raise ValueError(f'{name} needs initial_wealth_mean and initial_wealth_std (the standardized inputs '
                                 'of package 20261208a)')
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                    or value <= 0:
                raise ValueError(f'{name} must be finite and positive')
            object.__setattr__(self, name, float(value))
        if isinstance(self.score_validation_games, bool) or not isinstance(self.score_validation_games, int) \
                or self.score_validation_games < 0:
            raise ValueError('score_validation_games must be a nonnegative integer')
        for name in ('outer_iterations', 'first_min_rounds', 'first_max_rounds', 'min_rounds',
                     'max_rounds', 'stop_window', 'width', 'steps', 'critic_updates', 'critic_batch',
                     'target_paths', 'actor_updates', 'actor_batch', 'monitor_paths', 'gap_paths', 'gap_steps',
                     'gap_chunk', 'evaluation_paths', 'evaluation_chunk', 'probe_min_rounds', 'probe_max_rounds',
                     'probe_evaluation_paths', 'critic_pretrain', 'probe_critic_pretrain',
                     'acceptance_paths', 'acceptance_reset_after', 'sobolev_microbatch', 'score_width',
                     'score_batch', 'score_pretrain_games', 'score_pretrain_updates', 'score_refresh_games',
                     'score_refresh_updates', 'score_validation_every', 'score_validation_pairs'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f'{name} must be a positive integer')
        for name in ('critic_warmup', 'final_reserve_seconds'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f'{name} must be a nonnegative integer')
        for low, high in (('first_min_rounds', 'first_max_rounds'), ('min_rounds', 'max_rounds'),
                          ('probe_min_rounds', 'probe_max_rounds')):
            if getattr(self, low) > getattr(self, high):
                raise ValueError(f'{low} must not exceed {high}')
        if self.outer_iterations >= 1000:
            raise ValueError('outer_iterations must be below 1000 (seed layout)')
        if not isinstance(self.acceptance_test, bool):
            raise ValueError('acceptance_test must be True or False')
        if min(self.gap_paths, self.evaluation_paths, self.probe_evaluation_paths, self.acceptance_paths) < 2:
            raise ValueError('cost comparisons need at least two independent games')
        steps = tuple(self.evaluation_steps)
        if not steps or any(isinstance(s, bool) or not isinstance(s, int) or s < 1 for s in steps):
            raise ValueError('evaluation_steps must be positive integers')
        object.__setattr__(self, 'evaluation_steps', steps)

    @classmethod
    def smoke(cls, model='crra', players=4, **extra):
        """An execution check only, not an accuracy experiment. `extra`: further fields."""
        return cls(model=model, players=players, **extra, width=8, steps=4, outer_iterations=3, first_min_rounds=2,
                   first_max_rounds=3, min_rounds=1, max_rounds=3, stop_window=2, critic_pretrain=4,
                   critic_warmup=2, critic_updates=2, critic_batch=16, target_paths=16, actor_updates=3,
                   actor_batch=32, monitor_paths=16, gap_paths=32, gap_steps=4, gap_chunk=16, acceptance_paths=32,
                   evaluation_paths=64, evaluation_steps=(4, 8), evaluation_chunk=32, probe_critic_pretrain=2,
                   probe_min_rounds=1, probe_max_rounds=2, probe_evaluation_paths=64, final_reserve_seconds=0,
                   score_width=8, score_batch=32, score_pretrain_games=16, score_pretrain_updates=3,
                   score_refresh_games=16, score_refresh_updates=2)


# Fields of package 20261125a that this package does not have: the value a damped run of that package must
# carry (it can then be read here), or None for settings of the removed schemes, which are ignored. A config is
# one of package 20261125a if it has the field 'scheme'. Its actor_form, exp_floor, exp_cap and
# inactive_threshold (fields of this package again) must be the latent defaults: 20261125a's damped runs were
# all latent, and their exp start differed from this package's.
LEGACY_FIELDS = dict(scheme='simultaneous', actor_form='latent', actor_body='default', actor_init='zero',
                     exp_initial_action=None, exp_floor=None, exp_cap=None, inactive_threshold=None,
                     early_stop=None, early_stop_min_rounds=None, exact_rival_iterations=None, distill_paths=None,
                     distill_updates=None, distill_batch=None, distill_lr=None)


def config_from_checkpoint(fields):
    """FPConfig from the config dict of a checkpoint of this package, of package 20261126d, 20261126b or 20261126a, or of a
    damped run of package 20261125a (latent actors, default body). Runs of the other schemes or options are
    refused. Fields added after a run's package take their defaults (value-only critic, latent actors)."""
    fields = {k: tuple(v) if isinstance(v, list) else v for k, v in fields.items()}
    if 'scheme' in fields:                 # package 20261125a
        for name, required in LEGACY_FIELDS.items():
            if name not in fields:
                continue
            value = fields.pop(name)
            if required is not None and name != 'exp_initial_action' and value != required:
                raise ValueError(f'This run has {name} = {value!r}; this package reads damped simultaneous runs '
                                 'of package 20261125a with latent default actors only (use package 20261125a for '
                                 'the others)')
            if name == 'exp_initial_action' and value is not None:
                raise ValueError('This run used exp actors; use package 20261125a')
    if float(fields.get('outer_damping', 1.)) >= 1.:
        raise ValueError('This run is undamped (outer_damping = 1); use package 20261125a')
    return FPConfig(**fields)


def round_config(config):
    """The per-round settings of the training code, identical for every model."""
    return ExperimentConfig(
        width=config.width, initial_action=config.initial_action, steps=config.steps,
        critic_pretrain=config.critic_pretrain, critic_updates=config.critic_updates,
        critic_batch=config.critic_batch, critic_lr=config.critic_lr, target_paths=config.target_paths,
        actor_updates=config.actor_updates, actor_batch=config.actor_batch, actor_lr=config.actor_lr,
        actor_target_rule=STEP_RULES[config.pg_step], probe_actor_target_rule='damped_br',
        br_damping=config.damping, br_exit_latent_margin=config.exit_margin,
        entry_epsilon=config.entry_epsilon,
        max_spending_rate=config.max_spending_rate if config.model == 'crra' else None,
        actor_loss='poisson' if config.exp_loss == 'poisson' else 'mixed',
        actor_latent_weight=config.actor_latent_weight,
        actor_scale_floor=config.actor_scale_floor,
        actor_near_zero=None if config.exp_near_zero == 'floor' else config.exp_near_zero,
        actor_near_zero_effort=config.exp_near_zero_effort,
        pg_step=config.damping, pg_trust=.5, pg_scale=.1, pg_trust_mode='up')


# ---------------------------------------------------------------------------
# Seeds: every random draw flows through an explicit generator (exact resume).
# ---------------------------------------------------------------------------

def rng(seed):
    return torch.Generator().manual_seed(int(seed))


def _streams(seed, n):
    base = 50_000_000 + 1_000_000 * seed
    return [dict(critic=rng(base + 10 * i + 1), targets=rng(base + 10 * i + 2), actor=rng(base + 10 * i + 3))
            for i in range(n)]


def _init_seed(seed, role):
    return 40_000_000 + 1_000_000 * seed + role


def _monitor_seed(seed):
    return 170_000_000 + 1_000_000 * seed


def _gap_seed(seed, iteration, player):
    return 160_000_000 + 1_000_000 * seed + 1_000 * iteration + 10 * player


def _common_seed(seed):
    return 180_000_000 + 1_000_000 * seed


def _probe_base(seed, player):
    return 96_000_000 + 1_000_000 * seed + 10_000 * player


def _acceptance_seed(seed, iteration, player):
    return 190_000_000 + 1_000_000 * seed + 1_000 * iteration + 10 * player


def _reset_critic_seed(seed, iteration, player):
    return _init_seed(seed, 1_000 + 10 * iteration + player)


def _score_init_seed(seed):
    return _init_seed(seed, 30)


def _score_pretrain_seed(seed):
    """Games (this seed) and minibatches (this seed + 1) of the score pretraining on the initial profile."""
    return 210_000_000 + 1_000_000 * seed


def _score_refresh_seed(seed, iteration, player):
    """Games (this seed) and minibatches (+ 1) of player i's score refresh at the start of its search in round k."""
    return 200_000_000 + 1_000_000 * seed + 1_000 * iteration + 10 * player


def _seeded(seed, factory):
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        return factory()


# ---------------------------------------------------------------------------
# Policies
# ---------------------------------------------------------------------------

def initial_actors(game, rounds, seed):
    """Latent-structure actors starting at initial_action (also the fixed CRRA monitor law)."""
    profile = _seeded(seed, lambda: make_profile(game, rounds))
    return [actor.double() for actor in profile.actors]


def training_actors(game, config, rounds, seed):
    """The actors trained by fictitious play. Latent: initial_actors. Exp: networks.ExpRateActor (CRRA) or
    ExpEffortActor (CARA, linear) with the same body and seed. actor_init 'constant' (default): last layer zero
    and the constant start f = log(start) of the latent actors (initial_action as effort, or the CRRA spending
    rate cost x initial_action / median initial wealth), so both forms start from the same policy. 'perturbed':
    the same constant plus the last layer at PyTorch's default random initialization. 'random': the random last
    layer and no constant (f0 = 0). The hidden layer is the same draw in all three."""
    if config.actor_form == 'latent':
        return initial_actors(game, rounds, seed)
    init = 'zero' if config.actor_init == 'constant' else 'default'

    wealth = network_wealth(game.config)

    def build():
        if game.config.drift_scheme == 'exponential':          # general CRRA: spending-rate actors
            median, scale = initial_median(game.config), rate_scale(game.config)
            actors = [ExpRateActor(game.n, i, cost, config.width, config.exp_floor, config.exp_cap, init=init,
                                   wealth=wealth, rate_scale=scale)
                      for i, cost in enumerate(game.config.costs)]
            starts = [cost * config.initial_action * scale / median for cost in game.config.costs]
        else:
            actors = [ExpEffortActor(game.n, i, config.width, config.exp_floor, config.exp_cap, init=init,
                                     wealth=wealth)
                      for i in range(game.n)]
            starts = [config.initial_action] * game.n
        with torch.no_grad():
            for actor, start in zip(actors, starts):
                if not config.exp_floor < start < config.exp_cap:
                    raise ValueError('The starting effort (or rate) must lie between exp_floor and exp_cap')
                if config.actor_init != 'random':
                    actor.initial_latent.fill_(math.log(start))
        return actors
    return [actor.double() for actor in _seeded(seed, build)]


def zero_level(config):
    """Effort at or below which a player is reported inactive: exactly 0 for latent actors, inactive_threshold
    for exp actors (which are never exactly 0)."""
    return 0. if config.actor_form == 'latent' else config.inactive_threshold


class EnsembleMixture(torch.nn.Module):
    """Exact weighted mixture of the efforts of several actors of one player: effort(t, x) = sum_j w_j
    effort_j(t, x), the weights summing to 1.

    Members share the architecture of the template: latent = b0 + W2 (tanh(z) + z) + c, z = W1 [t, features];
    the native quantity is max(latent, 0)^3 (latent actors) or exp(min(latent, log cap)) (exp actors); effort
    is the native quantity (effort actors) or native * x_i / c_i (spending-rate actors). Members are frozen
    copies, evaluated together.
    """

    def __init__(self, template):
        super().__init__()
        self.member_type = type(template)
        if isinstance(template, (SpendingRateActor, ExpRateActor)):
            self.kind, self.log_features, self.cost = 'rate', True, float(template.cost)
        elif isinstance(template, (EffortActor, ExpEffortActor)):
            self.kind, self.log_features, self.cost = 'effort', False, None
        else:
            raise TypeError('Only effort or spending-rate actors can be mixed')
        # Package 20261208a: the members' standardized wealth inputs and rate scale (None and 1 by default).
        self.wealth = getattr(template, 'wealth', None)
        self.rate_scale = float(getattr(template, 'rate_scale', 1.))
        self.rate_denominator = None if self.cost is None else self.cost * self.rate_scale
        if not hasattr(template.residual, 'linear1') or isinstance(template.residual, NotebookBody):
            raise TypeError('Mixtures support actors with the default body only')
        # 'exp': exp(min(latent, log cap)) (exp actors); 'cube': max(latent, 0)^3 (latent actors).
        self.output = 'exp' if getattr(template, 'log_space_labels', False) else 'cube'
        self.log_cap = float(template.log_cap) if self.output == 'exp' else None
        self.n, self.player = template.n, template.player
        weight = template.residual.linear1.weight
        width, inputs = weight.shape
        self.register_buffer('w1', torch.zeros(0, width, inputs, dtype=torch.float64))
        self.register_buffer('b1', torch.zeros(0, width, dtype=torch.float64))
        self.register_buffer('w2', torch.zeros(0, width, dtype=torch.float64))
        self.register_buffer('b2', torch.zeros(0, dtype=torch.float64))
        self.register_buffer('initial_latent', torch.zeros(0, dtype=torch.float64))
        self.register_buffer('weights', torch.zeros(0, dtype=torch.float64))

    @property
    def members(self):
        return int(self.w1.shape[0])

    @torch.no_grad()
    def append(self, actor, weight=1.):
        if type(actor) is not self.member_type or actor.n != self.n or actor.player != self.player:
            raise TypeError('Members must be actors of the same kind, game and player')
        if self.kind == 'rate' and float(actor.cost) != self.cost:
            raise ValueError('Spending-rate members must share the player cost')
        if getattr(actor, 'wealth', None) != self.wealth or float(getattr(actor, 'rate_scale', 1.)) != self.rate_scale:
            raise ValueError('Members must share the wealth standardization and the rate scale')
        if self.output == 'exp' and float(actor.log_cap) != self.log_cap:
            raise ValueError('Exp members must share the cap')
        residual = actor.residual
        if residual.linear1.weight.shape != self.w1.shape[1:] or residual.linear2.weight.shape != (1, self.w1.shape[1]):
            raise ValueError('Member width or inputs do not match the mixture')
        self.w1 = torch.cat([self.w1, residual.linear1.weight.detach().clone()[None]])
        self.b1 = torch.cat([self.b1, residual.linear1.bias.detach().clone()[None]])
        self.w2 = torch.cat([self.w2, residual.linear2.weight.detach().clone()])
        self.b2 = torch.cat([self.b2, residual.linear2.bias.detach().clone()])
        self.initial_latent = torch.cat([self.initial_latent, actor.initial_latent.detach().reshape(1)])
        self.weights = torch.cat([self.weights, torch.tensor([float(weight)], dtype=torch.float64)])

    @torch.no_grad()
    def mix_in(self, actor, eta, prune=0.):
        """policy <- (1 - eta) policy + eta actor; then members with weight below `prune` are dropped and
        the remaining weights renormalized. Returns the number of members dropped."""
        if self.members == 0:
            raise RuntimeError('A mixture starts with its initial member')
        if not 0. < eta <= 1.:
            raise ValueError('eta must be in (0, 1]')
        self.weights = self.weights * (1. - eta)
        self.append(actor, eta)
        keep = self.weights >= prune
        dropped = int((~keep).sum())
        if dropped:
            for name in ('w1', 'b1', 'w2', 'b2', 'initial_latent', 'weights'):
                setattr(self, name, getattr(self, name)[keep])
            self.weights = self.weights / self.weights.sum()
        return dropped

    def forward(self, t, x, chunk=2048):
        if self.members == 0:
            raise RuntimeError('A mixture of zero members is undefined')
        if x.shape[-1] != self.n:
            raise ValueError('Mixture expects the complete joint state')
        t = time_column(t, x)
        flat_x = x.reshape(-1, self.n)
        inputs = torch.cat((t.reshape(-1, 1), wealth_features(flat_x, self.log_features, self.wealth)), dim=-1)
        pieces = []
        for start in range(0, len(inputs), chunk):
            z = torch.einsum('jhd,bd->jbh', self.w1, inputs[start:start + chunk]) + self.b1[:, None, :]
            hidden = torch.tanh(z) + z
            latent = (torch.einsum('jh,jbh->jb', self.w2, hidden) + self.b2[:, None]
                      + self.initial_latent[:, None])
            native = latent.clamp_max(self.log_cap).exp() if self.output == 'exp' else latent.clamp_min(0.).pow(3)
            pieces.append((self.weights[:, None] * native).sum(dim=0))
        mean = torch.cat(pieces)
        if self.kind == 'rate':
            mean = mean * flat_x[:, self.player] / self.rate_denominator
        action = mean.reshape(t.shape)
        if not torch.isfinite(action).all():
            raise FloatingPointError('Mixture produced nonfinite efforts')
        return action


def _profile(modules):
    return PolicyProfile(list(modules))


def _replace(modules, player, module):
    modules = list(modules)
    modules[player] = module
    return modules


def _frozen(modules):
    return [deepcopy(module).eval().requires_grad_(False) for module in modules]


# ---------------------------------------------------------------------------
# Measurements and references
# ---------------------------------------------------------------------------

def _rms(values):
    return float(values.double().square().mean().sqrt())


def _relative(error, reference):
    scale = _rms(reference)
    return _rms(error) / scale if scale > 0 else None


def tullock_actions(config):
    """Risk-neutral (linear) constant Nash efforts."""
    costs = torch.tensor(config.costs, dtype=torch.float64)
    order = torch.argsort(costs, stable=True)
    count = 2
    while count < len(costs):
        if costs[order[count]] >= costs[order[:count]].sum() / (count - 1):
            break
        count += 1
    active = order[:count]
    prize = config.block_rate * config.reward
    total = prize * (count - 1) / costs[active].sum()
    actions = torch.zeros(len(costs), dtype=torch.float64)
    actions[active] = total * (1 - costs[active] * total / prize)
    return actions


def analytic_nash(game):
    if game.config.terminal_cost_kind == 'cara':
        return game.constant_equilibrium()['actions'].double()
    if game.config.terminal_cost_kind == 'linear':
        return tullock_actions(game.config)
    return None


def effective_costs(game):
    config = game.config
    if config.terminal_cost_kind == 'cara':
        return [c * g / -math.expm1(-g * config.reward) for c, g in zip(config.costs, config.risk_aversions)]
    if config.terminal_cost_kind == 'linear':
        return [c / config.reward for c in config.costs]
    return None


def ideal_simultaneous_reference(game, initial_efforts, rounds, entry, damping):
    """CARA and linear only: the damped scheme with exact best responses. Best responses to constant rivals
    are constant (static Tullock contest with effective cost kappa_i), so every round all players best-respond
    to the efforts of the previous round and a <- (1 - eta) a + eta BR(a); a player whose rivals are all at
    zero enters at the small effort `entry`. Row r: the profile after round r."""
    kappa = effective_costs(game)
    nash = analytic_nash(game)
    if kappa is None or nash is None:
        return []
    nash = nash.tolist()
    norm = math.sqrt(sum(a * a for a in nash))
    efforts, rows = [float(a) for a in initial_efforts], []
    for r in range(1, rounds + 1):
        total = sum(efforts)
        responses = [(max(math.sqrt(game.config.block_rate * (total - a) / kappa[i]) - (total - a), 0.)
                      if total - a > 0 else float(entry)) for i, a in enumerate(efforts)]
        efforts = (responses if damping == 1. else
                   [(1. - damping) * a + damping * b for a, b in zip(efforts, responses)])
        rows.append(dict(rounds=r, relative_rmse=math.sqrt(sum((a - b) ** 2 for a, b in zip(efforts, nash))) / norm,
                         efforts=list(efforts)))
    return rows


@torch.no_grad()
def monitor_states(game, config, rounds):
    """Fixed monitor states. monitor_law 'nash' (default): the analytic Nash law (CARA, linear) or the initial
    profile (CRRA). 'initial': the constant initial latent profile for every model (no reference solution)."""
    nash = analytic_nash(game) if config.monitor_law == 'nash' else None
    law = ConstantPolicy(nash) if nash is not None else _profile(
        initial_actors(game, rounds, _init_seed(config.seed, 7)))
    paths = simulate(game, law, config.monitor_paths, config.steps, rng(_monitor_seed(config.seed)))
    t, x, _ = regression_data(paths)
    return t, x


@torch.no_grad()
def accuracy_on(profile, t, x, nash, level=0.):
    """zero_fraction counts efforts <= level (0: exact zeros of the latent actors; inactive_threshold for exp
    actors)."""
    actions = profile(t, x).double()
    reference = nash.expand_as(actions)
    error = actions - reference
    players = [dict(player=i + 1, mean=float(actions[:, i].mean()), max=float(actions[:, i].max()),
                    relative_rmse=_relative(error[:, i], reference[:, i]), absolute_rmse=_rms(error[:, i]),
                    zero_fraction=float((actions[:, i] <= level).double().mean()))
               for i in range(actions.shape[1])]
    return dict(aggregate_relative_rmse=_relative(error, reference), players=players)


@torch.no_grad()
def profile_summary(profile, t, x, level=0.):
    actions = profile(t, x).double()
    return [dict(player=i + 1, mean=float(actions[:, i].mean()), max=float(actions[:, i].max()),
                 zero_fraction=float((actions[:, i] <= level).double().mean())) for i in range(actions.shape[1])]


@torch.no_grad()
def player_gap(game, profile, player, best_response, config, iteration):
    """J_i(profile) - J_i(BR_i, rest of profile) for one player; positive means the best response gains.
    (The keys average_cost / best_response_cost keep the names of the earlier packages' reports.)"""
    baseline = _profile(profile)
    candidate = _profile(_replace(profile, player, best_response))
    result = compare_costs(game, baseline, candidate, config.gap_paths, config.gap_steps,
                           config.gap_chunk, _gap_seed(config.seed, iteration, player))
    stat = result['players'][player]['candidate_minus_baseline']
    return dict(player=player + 1, gap=-stat['mean'], standard_error=stat['se'],
                ci95=[-stat['ci95'][1], -stat['ci95'][0]],
                average_cost=result['players'][player]['baseline_cost']['mean'],
                best_response_cost=result['players'][player]['candidate_cost']['mean'])


# ---------------------------------------------------------------------------
# Sobolev critic: the score of a profile's states, and critic fits with the Sobolev term
# ---------------------------------------------------------------------------

class PlayerScore:
    """One player's score network s(t, x) ~ grad_x log density_t(x) of the states of a profile, with its Adam.

    sobolev.ScoreNetwork (Euler drift: CARA, linear) or sobolev.LogScoreNetwork (exponential drift: CRRA,
    learned in log wealth, returning the score in physical wealth), trained by implicit score matching. A fit
    simulates `games` fresh games of the profile once (seed), then takes `updates` Adam steps on minibatches
    of `batch` of their nonterminal time-state pairs (seed + 1), warm-started from the previous fit. Between
    fits the network is frozen (eval, no gradients). All randomness comes from the seeds, so a resumed run
    repeats a fit exactly; the state to save is the network and its Adam.
    """

    def __init__(self, game, config):
        kind = LogScoreNetwork if game.config.drift_scheme == 'exponential' else ScoreNetwork
        self.lr = config.score_lr
        wealth = network_wealth(game.config)
        self.network = _seeded(_score_init_seed(config.seed),
                               lambda: kind(game.n, config.score_width, wealth=wealth).double())
        self.optimizer = torch.optim.Adam(self.network.parameters(), lr=self.lr)
        self.network.eval().requires_grad_(False)

    def state_dict(self):
        return deepcopy(dict(network=self.network.state_dict(), optimizer=self.optimizer.state_dict()))

    def load_state_dict(self, state):
        self.network.load_state_dict(state['network'])
        self.optimizer = torch.optim.Adam(self.network.parameters(), lr=self.lr)
        self.optimizer.load_state_dict(state['optimizer'])
        self.network.eval().requires_grad_(False)

    def fit(self, game, profile, games, updates, batch, steps, seed, validation_games=0, validation_every=50,
            validation_pairs=16384):
        """validation_games > 0 (package 20261128a): also simulate that many independent games of the profile
        (seed + 2; a random subset of validation_pairs of their time-state pairs, seed + 3) and keep the network
        and Adam state with the lowest implicit score-matching loss on them, checked before the first step, every
        validation_every steps and after the last. The training data and minibatches are the same either way."""
        started = time.perf_counter()
        with torch.no_grad():
            paths = simulate(game, profile, games, steps, rng(seed))
        t, x, _ = regression_data(paths)
        sampler = rng(seed + 1)
        network = self.network
        loss_of = network.matching_loss if hasattr(network, 'matching_loss') else (
            lambda tt, xx: score_matching_loss(network, tt, xx))
        validation = None
        if validation_games:
            with torch.no_grad():
                held = simulate(game, profile, validation_games, steps, rng(seed + 2))
            vt, vx, _ = regression_data(held)
            if len(vx) > validation_pairs:
                keep = torch.randperm(len(vx), generator=rng(seed + 3))[:validation_pairs]
                vt, vx = vt[keep], vx[keep]
            validation = (vt, vx)
        first = last = None
        checks, best = [], None
        network.train().requires_grad_(True)
        try:
            if validation is not None:
                checks.append((0, _score_validation_loss(loss_of, *validation)))
                best = (checks[-1][1], 0, self.state_dict())
            for update in range(1, updates + 1):
                index = torch.randint(len(x), (batch,), generator=sampler)
                self.optimizer.zero_grad(set_to_none=True)
                loss = loss_of(t[index], x[index])
                if not torch.isfinite(loss):
                    raise FloatingPointError('Nonfinite score-matching loss')
                loss.backward()
                self.optimizer.step()
                last = float(loss.detach())
                first = last if first is None else first
                if validation is not None and (update % validation_every == 0 or update == updates):
                    self.optimizer.zero_grad(set_to_none=True)
                    checks.append((update, _score_validation_loss(loss_of, *validation)))
                    if checks[-1][1] < best[0]:
                        best = (checks[-1][1], update, self.state_dict())
        finally:
            self.optimizer.zero_grad(set_to_none=True)
            network.eval().requires_grad_(False)
        record = dict(games=games, pairs=len(x), updates=updates, batch=batch, seed=seed, first_loss=first,
                      last_loss=last)
        if validation is not None:
            if best[1] != updates:
                self.load_state_dict(best[2])
            record.update(validation_games=validation_games, validation_pairs=len(validation[1]),
                          validation_first=checks[0][1], validation_last=checks[-1][1], validation_best=best[0],
                          kept_update=best[1])
        record['seconds'] = time.perf_counter() - started
        return record


def _score_validation_loss(loss_of, t, x, chunk=4096):
    """Implicit score-matching loss on held-out time-state pairs (pair-weighted mean over chunks)."""
    total = 0.
    for start in range(0, len(x), chunk):
        stop = min(start + chunk, len(x))
        total += float(loss_of(t[start:stop], x[start:stop]).detach()) * (stop - start)
    value = total / len(x)
    if not math.isfinite(value):
        raise FloatingPointError('Nonfinite validation score-matching loss')
    return value


def critic_fit(game, profile, critics, optimizers, updates, batch, steps, generator, config, score=None,
               return_components=False):
    """training.fit_critics: value-only (score None: the very call of package 20261126a), or with the residual
    Sobolev term, weight config.sobolev_beta, and this frozen PlayerScore. The critic data are the same games
    from `generator` either way."""
    if score is None:
        if return_components:
            return fit_critics(game, profile, critics, optimizers, updates, batch, steps, generator,
                               return_components=True)
        return fit_critics(game, profile, critics, optimizers, updates, batch, steps, generator)
    return fit_critics(game, profile, critics, optimizers, updates, batch, steps, generator,
                       sobolev_weight=config.sobolev_beta, score=score.network,
                       sobolev_form=_critic_sobolev_forms(config, critics),
                       microbatch_size=config.sobolev_microbatch, return_components=return_components)


def _critic_sobolev_forms(config, critics):
    """One Sobolev form for all critics when their players share coordinates (the call of package 20261129a), else
    one form per critic (package 20261129b): the shared pretraining fits every player's critic on the same games."""
    forms = tuple(_sobolev_form(config, critic.player) for critic in critics)
    return forms[0] if len(set(forms)) == 1 else forms


class SobolevCritics:
    """The `score` argument of crra_experiment.unilateral_update: its critic fit (fit(...)) with the Sobolev term
    and a FROZEN score; unlike sobolev_nash.ScorePolicyEvaluator it never refits the score."""

    def __init__(self, score, config):
        self.score, self.config = score, config

    def fit(self, game, profile, critics, optimizers, updates, batch, steps, generator, *, phase=None,
            score_updates=None, return_components=False):
        if score_updates:
            raise ValueError('The score is frozen during a search')
        return critic_fit(game, profile, critics, optimizers, updates, batch, steps, generator, self.config,
                          self.score, return_components=return_components)


# ---------------------------------------------------------------------------
# Best response (converged policy gradient)
# ---------------------------------------------------------------------------

def window_drift(snapshots, window, floor):
    """Movement of the mean policy, and the noise around it, over the last 2 * window rounds.

    snapshots: the player's actions on the monitor states after each round (oldest first).
    drift  = RMS(mean of the last `window` - mean of the `window` before) / scale;
    spread = RMS deviation of each snapshot from the mean of its own window / scale,
    with scale = max(RMS(mean of the last window), floor).
    """
    now, before = torch.stack(snapshots[-window:]), torch.stack(snapshots[-2 * window:-window])
    mean_now, mean_before = now.mean(dim=0), before.mean(dim=0)
    scale = max(_rms(mean_now), floor)
    squares = sum(_rms(a - mean_now) ** 2 for a in now) + sum(_rms(a - mean_before) ** 2 for a in before)
    return _rms(mean_now - mean_before) / scale, math.sqrt(squares / (2 * window)) / scale


def should_stop(rounds, drift, spread, min_rounds, ratio, negligible):
    """Has the mean policy stopped moving? Returns the reason or None.

    'negligible' if drift <= negligible; 'stationary' if drift <= ratio * spread, i.e. the
    two window means differ by less than the round-to-round noise allows. While a best
    response is still converging (including the slow phase in which the critic catches
    up), the window means move systematically and drift exceeds the spread.
    """
    if rounds < min_rounds or drift is None:
        return None
    if drift <= negligible:
        return 'negligible'
    if drift <= ratio * spread:
        return 'stationary'
    return None


def best_response(game, rivals, player, actor, critic, critic_optimizer, actor_optimizer, rounds_config,
                  stream, *, warmup, min_rounds, max_rounds, config, monitor_t, monitor_x, score=None):
    """Repeat policy-gradient rounds against frozen rivals until the policy is stationary. With a (frozen)
    PlayerScore every critic fit of the search, warm-up included, has the Sobolev term."""
    started = time.perf_counter()
    profile = _profile(_replace(rivals, player, actor))
    warmup_loss = None
    if warmup:
        flags = [(p, p.requires_grad) for p in profile.parameters()]
        profile.requires_grad_(False)
        try:
            losses = critic_fit(game, profile, [critic], [critic_optimizer], warmup, rounds_config.critic_batch,
                                rounds_config.steps, stream['critic'], config, score)
            warmup_loss = losses[-1][0] if losses else None
        finally:
            for parameter, flag in flags:
                parameter.requires_grad_(flag)
    critics_fit = None if score is None else SobolevCritics(score, config)
    window = config.stop_window
    with torch.no_grad():
        snapshots = [actor(monitor_t, monitor_x).double()]
    trace, changes = [], []
    while True:
        record = unilateral_update(game, profile, critic, critic_optimizer, actor_optimizer,
                                   rounds_config, stream, critics_fit)
        with torch.no_grad():
            current = actor(monitor_t, monitor_x).double()
        change = _rms(current - snapshots[-1]) / max(_rms(current), config.change_floor)
        changes.append(change)
        snapshots = (snapshots + [current])[-2 * window:]
        drift, spread = (window_drift(snapshots, window, config.change_floor)
                         if len(snapshots) == 2 * window else (None, None))
        trace.append(dict(round=len(changes), relative_change=change, window_drift=drift,
                          window_spread=spread, monitor_mean_action=float(current.mean()),
                          critic_last_loss=(record['critic_losses'] or {}).get('loss_last'),
                          **{key: record.get(key) for key in FIT_KEYS if key in record}))
        if score is not None:          # the MSE and the unweighted Sobolev term of the last critic update
            losses = record['critic_losses'] or {}
            trace[-1].update(critic_last_mse=losses.get('mse_last'), critic_last_sobolev=losses.get('sobolev_last'))
        reason = should_stop(len(changes), drift, spread, min_rounds, config.stationarity_ratio,
                             config.negligible_change)
        if reason is not None or len(changes) >= max_rounds:
            break
    return dict(player=player + 1, rounds=len(changes), converged=reason is not None,
                stop_reason=reason or 'max_rounds', critic_warmup=warmup,
                critic_warmup_last_loss=warmup_loss, final_relative_change=changes[-1],
                final_window_drift=trace[-1]['window_drift'], final_window_spread=trace[-1]['window_spread'],
                seconds=time.perf_counter() - started, trace=trace)


# ---------------------------------------------------------------------------
# Best-response acceptance test
# ---------------------------------------------------------------------------

@torch.no_grad()
def paired_player_costs(game, baseline, candidate, player, paths, steps, chunk, seed):
    """Costs of `player` in the same games under two profiles (common random inputs, as in
    compare_costs). Returns (baseline costs, candidate costs, error); if simulating the
    candidate fails, candidate costs are None and error is the message. A failure of the
    baseline (a previously accepted policy) is raised."""
    generator = rng(seed)
    base, other = [], []
    for start in range(0, paths, chunk):
        size = min(chunk, paths - start)
        before = generator.get_state().clone()
        base.append(simulate(game, baseline, size, steps, generator).terminal_costs[:, player].clone())
        replay = torch.Generator().set_state(before)
        try:
            other.append(simulate(game, candidate, size, steps, replay).terminal_costs[:, player].clone())
        except (FloatingPointError, ValueError, RuntimeError) as error:
            return torch.cat(base), None, f'{type(error).__name__}: {error}'
        if not torch.equal(generator.get_state(), replay.get_state()):
            raise RuntimeError('Paired simulation consumed different random inputs')
    return torch.cat(base), torch.cat(other), None


def acceptance_test(game, rivals, player, start, candidate, config, seed):
    """Is the search result C at least as good as its start S against the same frozen rivals?

    On acceptance_paths paired games, with d_g = J_i(C; game g) - J_i(S; game g):
      catastrophic games: d_g > acceptance_catastrophe * max(range of S's costs, |J_i(S)|);
      regression: mean(d) > max(acceptance_z * SE(d), acceptance_relative * |J_i(S)|).
    C is rejected if either occurs or if it cannot be simulated. The mean is the plain mean,
    an unbiased estimate of J_i(C) - J_i(S); the catastrophe test exists because a single
    ruinous game (CRRA wealth driven to ~0) inflates the standard error as much as the mean.
    """
    baseline = _profile(_replace(rivals, player, start))
    proposal = _profile(_replace(rivals, player, candidate))
    base, other, error = paired_player_costs(game, baseline, proposal, player, config.acceptance_paths,
                                             config.gap_steps, config.gap_chunk, seed)
    start_cost = float(base.mean())
    result = dict(player=player + 1, paths=config.acceptance_paths, steps=config.gap_steps, seed=seed,
                  start_cost=start_cost)
    if error is not None or not torch.isfinite(other).all():
        result.update(accepted=False, reason='candidate could not be simulated' if error is not None
                      else 'nonfinite candidate cost', error=error)
        return result
    difference = other - base
    mean = float(difference.mean())
    se = float(difference.std(unbiased=True) / math.sqrt(difference.numel()))
    cost_range = float(base.max() - base.min())
    threshold = config.acceptance_catastrophe * max(cost_range, abs(start_cost), 1e-12)
    catastrophic = int((difference > threshold).sum())
    tolerance = max(config.acceptance_z * se, config.acceptance_relative * abs(start_cost))
    if catastrophic:
        accepted, reason = False, 'catastrophic games'
    elif mean > tolerance:
        accepted, reason = False, 'worse than the start'
    else:
        accepted, reason = True, 'accepted'
    result.update(accepted=accepted, reason=reason, candidate_cost=float(other.mean()),
                  candidate_minus_start=mean, standard_error=se, tolerance=tolerance,
                  catastrophic_games=catastrophic, catastrophe_threshold=threshold,
                  largest_increase=float(difference.max()), start_cost_range=cost_range)
    return result


def _snapshot_pieces(actor, critic, actor_optimizer, critic_optimizer):
    """Everything a best-response search changes for one player (deep copies)."""
    return deepcopy(dict(actor=actor.state_dict(), critic=critic.state_dict(),
                         actor_optimizer=actor_optimizer.state_dict(),
                         critic_optimizer=critic_optimizer.state_dict()))


def _restore_pieces(snapshot, actor, critic, actor_optimizer, critic_optimizer):
    actor.load_state_dict(snapshot['actor'])
    critic.load_state_dict(snapshot['critic'])
    actor_optimizer.load_state_dict(snapshot['actor_optimizer'])
    critic_optimizer.load_state_dict(snapshot['critic_optimizer'])


def _fresh_critic(game, config, critic, rivals, start, player, iteration, stream, score=None):
    """Replace the critic's weights by a fresh initialization, with a new Adam, fitted to the profile
    (rivals, start) for critic_pretrain updates, as in the first round (with the Sobolev term if `score`, which
    was fitted to that same profile at the start of the search). Returns the new optimizer and a record."""
    tick = time.perf_counter()
    fresh = _seeded(_reset_critic_seed(config.seed, iteration, player),
                    lambda: make_critic(_critic_game(game, config), player, config.width, config.critic_form).double())
    critic.load_state_dict(fresh.state_dict())
    optimizer = torch.optim.Adam(critic.parameters(), lr=config.critic_lr)
    losses = critic_fit(game, _profile(_replace(rivals, player, start)), [critic], [optimizer],
                        config.critic_pretrain, config.critic_batch, config.steps, stream['critic'], config, score)
    return optimizer, dict(updates=config.critic_pretrain, seconds=time.perf_counter() - tick,
                           last_loss=losses[-1][0] if losses else None)


def _score_validation(config):
    return dict(validation_games=config.score_validation_games, validation_every=config.score_validation_every,
                validation_pairs=config.score_validation_pairs)


def _refresh_score(game, config, rivals, player, iteration, actor, score):
    """Fit player i's score to the profile (its search start, the frozen rivals) before its search of round
    k >= 1 (round 1 needs none: its profile is the initial profile of the pretraining)."""
    with torch.no_grad():
        start = deepcopy(actor).eval().requires_grad_(False)
    profile = _profile(_replace(rivals, player, start))
    return score.fit(game, profile, config.score_refresh_games, config.score_refresh_updates, config.score_batch,
                     config.steps, _score_refresh_seed(config.seed, iteration, player),
                     **_score_validation(config))


def _player_turn(game, config, rounds, rivals, player, iteration, actor, critic, actor_optimizer,
                 critic_optimizer, stream, rejections, monitor_t, monitor_x, score=None):
    """Player i's part of round k against the frozen rivals: the converged search, the acceptance test (a
    rejected search is undone) and the gap estimate J_i(rivals) - J_i(best response, rest of rivals).

    Uses only this player's actor, critic, optimizers, random streams and score (changed in place) and the
    frozen rivals, so the players' turns are independent. The same function runs in the main process (one
    worker) and in worker processes, which therefore give identical results. Critic warm-up before the search:
    0 in the first round (the critics were pretrained together), critic_warmup later.
    With a PlayerScore (Sobolev critic): in rounds k >= 1 the score is first refitted to the profile (start,
    rivals) and then stays frozen; a rejected search leaves it as it is, fitted to that same start.
    Returns (record, critic optimizer); after a critic reset the optimizer is a new Adam."""
    k, i = iteration, player
    low, high = ((config.first_min_rounds, config.first_max_rounds) if k == 0
                 else (config.min_rounds, config.max_rounds))
    warmup = 0 if k == 0 else config.critic_warmup
    refresh = None
    if score is not None and k > 0:
        refresh = _refresh_score(game, config, rivals, i, k, actor, score)
    if config.acceptance_test:
        start = deepcopy(actor).eval().requires_grad_(False)
        snapshot = _snapshot_pieces(actor, critic, actor_optimizer, critic_optimizer)
    actor.train().requires_grad_(True)
    search = best_response(game, rivals, i, actor, critic, critic_optimizer, actor_optimizer, rounds, stream,
                           warmup=warmup, min_rounds=low, max_rounds=high,
                           config=config, monitor_t=monitor_t, monitor_x=monitor_x, score=score)
    check = None
    if config.acceptance_test:
        # Accept the search result only if it is not worse than where the search started.
        tick = time.perf_counter()
        candidate = deepcopy(actor).eval().requires_grad_(False)
        check = acceptance_test(game, rivals, i, start, candidate, config, _acceptance_seed(config.seed, k, i))
        if check['accepted']:
            rejections = 0
        else:          # undo the search: the start stays the best response
            _restore_pieces(snapshot, actor, critic, actor_optimizer, critic_optimizer)
            rejections += 1
        check['consecutive_rejections'] = rejections
        check['critic_reset'] = None
        if rejections >= config.acceptance_reset_after:
            critic_optimizer, check['critic_reset'] = _fresh_critic(game, config, critic, rivals, start, i, k,
                                                                    stream, score)
            rejections = 0
        check['seconds'] = time.perf_counter() - tick
    best = deepcopy(actor).eval().requires_grad_(False)
    tick = time.perf_counter()
    gap = player_gap(game, rivals, i, best, config, k)
    gap_seconds = time.perf_counter() - tick
    record = dict(search=search, check=check, gap=gap, gap_seconds=gap_seconds, rejections=rejections)
    if score is not None:
        record['score_refresh'] = refresh
    return record, critic_optimizer


def _search_summary(search, accepted):
    """The record of one best-response search in a history row."""
    s = search
    return dict(player=s['player'], accepted=accepted, rounds=s['rounds'], converged=s['converged'],
                stop_reason=s['stop_reason'],
                final_relative_change=s['final_relative_change'],
                final_window_drift=s['final_window_drift'],
                final_window_spread=s['final_window_spread'],
                critic_warmup=s['critic_warmup'],
                critic_warmup_last_loss=s['critic_warmup_last_loss'],
                seconds=s['seconds'],
                relative_change_by_round=[r['relative_change'] for r in s['trace']],
                last_round=s['trace'][-1])


def _improvement(record, config):
    """(accepted, gain record) of one search: gain = J(player's mixture) - J(C) from the gap games, C the
    best response used (the search result, or its start after a rejection): the undamped best-response
    residual in cost. Significant if C was accepted and the gain exceeds max(acceptance_z SE,
    acceptance_relative |J|). The acceptance test (search start against result) decides `accepted`."""
    check, gap = record['check'], record['gap']
    accepted = True if check is None else check['accepted']
    gain, se, start_cost = gap['gap'], gap['standard_error'], gap['average_cost']
    tolerance = max(config.acceptance_z * se, config.acceptance_relative * abs(start_cost))
    return accepted, dict(gain=gain, standard_error=se, tolerance=tolerance, start_cost=start_cost,
                          significant=bool(accepted and gain > tolerance),
                          source="gap games: the player's damped mixture and its best response against the "
                                 'same rivals')


# ---------------------------------------------------------------------------
# Worker processes: the players' turns and the final probes of one round are independent, so they run
# in parallel. Everything crosses the process boundary as torch.save bytes.
# ---------------------------------------------------------------------------

def _dumps(value):
    buffer = io.BytesIO()
    torch.save(value, buffer)
    return buffer.getvalue()


def _loads(data):
    # Our own objects from our own processes (modules, configs), hence weights_only=False.
    return torch.load(io.BytesIO(data), map_location='cpu', weights_only=False)


_WORKER = {}


def _worker_start(payload):
    setup = _loads(payload)
    torch.set_num_threads(setup['threads'])
    config = setup['config']
    game = MiningGame(fp_game_config(config))
    _WORKER.update(config=config, game=game, rounds=round_config(config), template=_State(game, config),
                   monitor_t=setup['monitor_t'], monitor_x=setup['monitor_x'])


def _generators(states):
    return {key: torch.Generator().set_state(value) for key, value in states.items()}


def _turn_task(task):
    w, i = _WORKER, task['player']
    config = w['config']
    actor, critic = w['template'].working[i], w['template'].critics[i]
    actor.load_state_dict(task['actor'])
    critic.load_state_dict(task['critic'])
    actor_optimizer = torch.optim.Adam(actor.parameters(), lr=config.actor_lr)
    actor_optimizer.load_state_dict(task['actor_optimizer'])
    critic_optimizer = torch.optim.Adam(critic.parameters(), lr=config.critic_lr)
    critic_optimizer.load_state_dict(task['critic_optimizer'])
    stream = _generators(task['stream'])
    score = None
    if task.get('score') is not None:
        score = w['template'].scores[i]
        score.load_state_dict(task['score'])
    record, critic_optimizer = _player_turn(w['game'], config, w['rounds'], task['rivals'], i, task['iteration'],
                                            actor, critic, actor_optimizer, critic_optimizer, stream,
                                            task['rejections'], w['monitor_t'], w['monitor_x'], score)
    back = dict(record=record, actor=actor.state_dict(), critic=critic.state_dict(),
                actor_optimizer=actor_optimizer.state_dict(), critic_optimizer=critic_optimizer.state_dict(),
                stream={key: g.get_state() for key, g in stream.items()})
    if score is not None:
        back['score'] = score.state_dict()
    return back


def _probe_task(task):
    w = _WORKER
    return _probe(w['game'], w['config'], w['rounds'], task['rivals'], task['rival_kind'], task['player'],
                  task['last'], w['monitor_t'], w['monitor_x'])


_TASKS = dict(turn=_turn_task, probe=_probe_task)


def _worker_call(kind, payload):
    return _dumps(_TASKS[kind](_loads(payload)))


class _Workers:
    """Persistent worker processes (spawn), each with `threads` torch threads like the main process."""

    def __init__(self, workers, threads, config, monitor_t, monitor_x):
        import multiprocessing
        from concurrent.futures import ProcessPoolExecutor
        self.workers = workers
        payload = _dumps(dict(config=config, threads=threads, monitor_t=monitor_t, monitor_x=monitor_x))
        self.executor = ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn'),
                                            initializer=_worker_start, initargs=(payload,))

    def run(self, kind, tasks):
        """Run the tasks (one per player) and return the results in the same order."""
        futures = [self.executor.submit(_worker_call, kind, _dumps(task)) for task in tasks]
        return [_loads(future.result()) for future in futures]

    def close(self):
        self.executor.shutdown(wait=True, cancel_futures=True)


# ---------------------------------------------------------------------------
# State, checkpoint, resume
# ---------------------------------------------------------------------------

class _Lock:
    """One writer per output directory for the lifetime of the process."""

    def __init__(self, output):
        self.path = output / '.fictitious_play.lock'
        self.handle = open(self.path, 'a+')
        try:
            fcntl.flock(self.handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.handle.close()
            raise RuntimeError(f'Another process is writing to {output}; refusing a second writer')
        self.handle.seek(0)
        self.handle.truncate()
        self.handle.write(f'pid {os.getpid()}\n')
        self.handle.flush()

    def release(self):
        try:
            fcntl.flock(self.handle.fileno(), fcntl.LOCK_UN)
        finally:
            self.handle.close()


def _plain(value):
    return json.loads(json.dumps(value))


def _save_json(path, data):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
    temporary.replace(path)


def source_hash():
    import hashlib
    digest = hashlib.sha256()
    here = Path(__file__).resolve().parent
    for path in sorted(here.glob('*.py')) + [here.parent / 'network.py']:
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


class _State:
    def __init__(self, game, config):
        self.game, self.config = game, config
        self.rounds = round_config(config)
        n = game.n
        # The working actor of player i is its latest best response (the start of its next search).
        self.working = training_actors(game, config, self.rounds, _init_seed(config.seed, 1))
        critic_game = _critic_game(game, config)
        self.critics = [_seeded(_init_seed(config.seed, 10 + i),
                                lambda i=i: make_critic(critic_game, i, config.width, config.critic_form).double())
                        for i in range(n)]
        self.actor_optimizers = [torch.optim.Adam(a.parameters(), lr=config.actor_lr) for a in self.working]
        self.critic_optimizers = [torch.optim.Adam(c.parameters(), lr=config.critic_lr) for c in self.critics]
        self.best_responses = [[] for _ in range(n)]       # every round's best response (state dicts)
        self.streams = _streams(config.seed, n)
        self.completed, self.history, self.training_seconds = 0, [], 0.
        self.rejections = [0] * n          # consecutive acceptance-test rejections per player
        # Sobolev critic only: every player's score (all pretrained together in round 1); none for beta = 0.
        self.scores = [PlayerScore(game, config) for _ in range(n)] if config.sobolev_beta > 0 else []
        # The initial actors and every player's damped mixture (an exact weighted ensemble), rebuilt from
        # best_responses on load.
        self.initial = [deepcopy(actor).eval().requires_grad_(False) for actor in self.working]
        self.mixtures = self.mixtures_after(0)

    def mixtures_after(self, rounds):
        """New mixtures of the profile after `rounds` rounds, built from the initial actors and the best
        responses of the first `rounds` rounds (the same operations as during training)."""
        mixtures = []
        for i, actor in enumerate(self.initial):
            mixture = EnsembleMixture(actor)
            mixture.append(actor, 1.)
            mixtures.append(mixture.eval())
        for r in range(rounds):
            for i, mixture in enumerate(mixtures):
                self.mix(mixture, i, self.best_responses[i][r])
        return mixtures

    def mix(self, mixture, player, weights):
        """mixture <- (1 - eta) mixture + eta (player's actor with these weights); returns the members dropped."""
        member = deepcopy(self.initial[player])
        member.load_state_dict(weights)
        return mixture.mix_in(member.eval().requires_grad_(False), self.config.outer_damping,
                              self.config.mixture_prune)

    def checkpoint(self, source):
        return dict(
            version=CHECKPOINT_VERSION, config=_plain(asdict(self.config)),
            model=model_record(self.game.config), source_sha256=source,
            completed_iterations=self.completed, training_seconds=self.training_seconds,
            best_responses=self.best_responses,
            working=[a.state_dict() for a in self.working],
            critics=[c.state_dict() for c in self.critics],
            actor_optimizers=[o.state_dict() for o in self.actor_optimizers],
            critic_optimizers=[o.state_dict() for o in self.critic_optimizers],
            streams=[{k: g.get_state() for k, g in s.items()} for s in self.streams],
            history=self.history, consecutive_rejections=list(self.rejections),
            scores=[score.state_dict() for score in self.scores])

    def load(self, saved):
        """A checkpoint of this package, or of a damped run of package 20261126a or 20261125a (its extra entries
        of the removed schemes are empty or unused and are ignored)."""
        if saved.get('version') not in READABLE_CHECKPOINTS:
            raise ValueError(f"Unknown checkpoint version {saved.get('version')}")
        if self.scores:
            if len(saved.get('scores') or []) != len(self.scores):
                raise ValueError('A Sobolev run needs the score of every player in the checkpoint')
            for score, state in zip(self.scores, saved['scores']):
                score.load_state_dict(state)
        for group, states in ((self.working, saved['working']), (self.critics, saved['critics'])):
            for module, weights in zip(group, states):
                module.load_state_dict(weights)
        for group, states in ((self.actor_optimizers, saved['actor_optimizers']),
                              (self.critic_optimizers, saved['critic_optimizers'])):
            for optimizer, state in zip(group, states):
                optimizer.load_state_dict(state)
        for stream, states in zip(self.streams, saved['streams']):
            for key, generator in stream.items():
                generator.set_state(states[key])
        self.best_responses = [list(rows) for rows in saved['best_responses']]
        self.mixtures = self.mixtures_after(len(self.best_responses[0]))
        self.completed = saved['completed_iterations']
        self.history = saved['history']
        self.training_seconds = saved['training_seconds']
        self.rejections = list(saved.get('consecutive_rejections', [0] * self.game.n))


def load_run_profiles(output, every_round=False):
    """The damped mixture profile after the last round (simultaneous_final), after the round before
    (simultaneous_previous_round), the last best responses (simultaneous_last_best_responses) and, with
    every_round, the mixture profile after every completed round (simultaneous_round_R, R from 1). Reads runs
    of this package and damped runs of package 20261125a. Returns (config, game, profiles, completed rounds)."""
    output = Path(output)
    saved = torch.load(output / 'checkpoint.pt', map_location='cpu', weights_only=True)
    config = config_from_checkpoint(saved['config'])
    game = MiningGame(fp_game_config(config))
    if model_record(game.config) != saved['model']:
        raise ValueError('Saved game differs from the game of this config (model preset with the run\'s '
                         'low-wealth penalty)')
    state = _State(game, config)
    state.load(saved)
    if state.completed == 0:
        raise ValueError('No completed round in this run')
    profiles = {f'{NAME}_final': _profile(state.mixtures),
                f'{NAME}_last_best_responses': _profile([deepcopy(a) for a in state.working])}
    if state.completed >= 2:
        profiles[f'{NAME}_previous_round'] = _profile(state.mixtures_after(state.completed - 1))
    if every_round:
        for r in range(state.completed):
            profiles[f'{NAME}_round_{r + 1}'] = _profile(state.mixtures_after(r + 1))
    for profile in profiles.values():
        profile.eval().requires_grad_(False)
    return config, game, profiles, state.completed


def _save_checkpoint(output, state, source):
    temporary = output / 'checkpoint.pt.tmp'
    torch.save(state.checkpoint(source), temporary)
    temporary.replace(output / 'checkpoint.pt')


# ---------------------------------------------------------------------------
# One round
# ---------------------------------------------------------------------------

def run_round(state, monitor_t, monitor_x, nash, pool=None):
    """Round k = state.completed. Every player computes a converged best response (search, acceptance test,
    gap estimate) against frozen copies of the damped mixture profile of round k - 1 (k = 0: the initial
    actors), its search starting from its best response of round k - 1; then every player mixes its new
    best response into its mixture. The turns are independent, so with a pool they run in worker processes,
    with identical results."""
    game, config, rounds = state.game, state.config, state.rounds
    k = state.completed
    started = time.perf_counter()
    # Round 1 faces the initial actors themselves (as the undamped scheme), later rounds the mixtures.
    rivals = _frozen(state.mixtures if k > 0 else state.working)
    shared = None
    if k == 0:
        # Every player first faces the same initial profile: pretrain the critics together (Sobolev critic:
        # after pretraining one score on that profile, copied to every player).
        tick = time.perf_counter()
        score, score_pretrain = None, None
        if state.scores:
            score = state.scores[0]
            score_pretrain = score.fit(game, _profile(rivals), config.score_pretrain_games,
                                       config.score_pretrain_updates, config.score_batch, config.steps,
                                       _score_pretrain_seed(config.seed), **_score_validation(config))
            for other in state.scores[1:]:
                other.load_state_dict(score.state_dict())
        losses = critic_fit(game, _profile(rivals), state.critics, state.critic_optimizers, config.critic_pretrain,
                            config.critic_batch, config.steps, state.streams[0]['critic'], config, score)
        shared = dict(updates=config.critic_pretrain, seconds=time.perf_counter() - tick,
                      last_losses=losses[-1] if losses else None)
        if score is not None:
            shared['score_pretrain'] = score_pretrain
    with torch.no_grad():
        before = [rival(monitor_t, monitor_x).double() for rival in rivals]
    tick = time.perf_counter()
    if pool is None:
        records = []
        for i in range(game.n):
            record, state.critic_optimizers[i] = _player_turn(
                game, config, rounds, rivals, i, k, state.working[i], state.critics[i], state.actor_optimizers[i],
                state.critic_optimizers[i], state.streams[i], state.rejections[i], monitor_t, monitor_x,
                state.scores[i] if state.scores else None)
            records.append(record)
    else:
        backs = pool.run('turn', [dict(player=i, iteration=k, rivals=rivals, actor=state.working[i].state_dict(),
                                       critic=state.critics[i].state_dict(),
                                       actor_optimizer=state.actor_optimizers[i].state_dict(),
                                       critic_optimizer=state.critic_optimizers[i].state_dict(),
                                       stream={key: g.get_state() for key, g in state.streams[i].items()},
                                       rejections=state.rejections[i],
                                       score=state.scores[i].state_dict() if state.scores else None)
                                  for i in range(game.n)])
        records = []
        for i, back in enumerate(backs):
            record = back['record']
            state.working[i].load_state_dict(back['actor'])
            state.critics[i].load_state_dict(back['critic'])
            state.actor_optimizers[i].load_state_dict(back['actor_optimizer'])
            if record['check'] is not None and record['check'].get('critic_reset'):
                state.critic_optimizers[i] = torch.optim.Adam(state.critics[i].parameters(), lr=config.critic_lr)
            state.critic_optimizers[i].load_state_dict(back['critic_optimizer'])
            for key, value in back['stream'].items():
                state.streams[i][key].set_state(value)
            if state.scores:
                state.scores[i].load_state_dict(back['score'])
            records.append(record)
    players_wall = time.perf_counter() - tick
    turns = []
    for i, record in enumerate(records):
        state.rejections[i] = record['rejections']
        accepted, improvement = _improvement(record, config)
        with torch.no_grad():
            after = state.working[i](monitor_t, monitor_x).double()
        state.best_responses[i].append({key: value.detach().clone()
                                        for key, value in state.working[i].state_dict().items()})
        check = record['check']
        # The undamped best-response residual: the new best response against the player's previous policy.
        residual = _rms(after - before[i]) / max(_rms(after), config.change_floor)
        dropped = state.mix(state.mixtures[i], i, state.best_responses[i][-1])
        with torch.no_grad():
            after = state.mixtures[i](monitor_t, monitor_x).double()
        turns.append(dict(round=k, player=i + 1,
                          rivals=('the damped mixture profile of the previous round (frozen)' if k > 0
                                  else 'the profile of the previous round (frozen)'),
                          search=_search_summary(record['search'], accepted), acceptance_test=check,
                          improvement=improvement,
                          policy_change=_rms(after - before[i]) / max(_rms(after), config.change_floor),
                          seconds=dict(total=record['search']['seconds']
                                       + (check['seconds'] if check is not None else 0.) + record['gap_seconds'],
                                       best_response=record['search']['seconds'],
                                       acceptance_test=check['seconds'] if check is not None else 0.,
                                       gain_estimate=record['gap_seconds']),
                          best_response_residual=residual, mixture_members=state.mixtures[i].members,
                          mixture_members_dropped=dropped))
        if 'score_refresh' in record:          # Sobolev critic: the refit of the player's score (None in round 1)
            refresh = record['score_refresh']
            turns[-1]['score_refresh'] = refresh
            if refresh is not None:
                turns[-1]['seconds']['score_refresh'] = refresh['seconds']
                turns[-1]['seconds']['total'] += refresh['seconds']
    profile = _profile(_frozen(state.mixtures))
    level = zero_level(config)
    monitor = dict(profile_summary=profile_summary(profile, monitor_t, monitor_x, level))
    if nash is not None:
        monitor['profile'] = accuracy_on(profile, monitor_t, monitor_x, nash, level)
    responses = _profile(_frozen(state.working))
    monitor['last_best_responses_summary'] = profile_summary(responses, monitor_t, monitor_x, level)
    if nash is not None:
        monitor['last_best_responses'] = accuracy_on(responses, monitor_t, monitor_x, nash, level)
    gains = [turn['improvement']['gain'] for turn in turns if turn['improvement']['gain'] is not None]
    # Exploitability of the previous profile as found by this round's searches: the sum over players of the
    # gain of the best response each one uses. A lower estimate: the searches are not exact best responses.
    # SE from independent per-player games.
    kept = [turn['improvement'] for turn in turns if turn['improvement']['gain'] is not None]
    row = dict(round=k, shared_critic_pretrain=shared, turns=turns, monitor=monitor,
               significant_improvements=[turn['player'] for turn in turns if turn['improvement']['significant']],
               positive_gain_sum=sum(max(g, 0.) for g in gains),
               exploitability_estimate=dict(
                   gain_sum=sum(g['gain'] for g in kept),
                   standard_error=math.sqrt(sum(g['standard_error'] ** 2 for g in kept)),
                   players=len(kept), what=('sum over players of J_i(previous profile) - J_i(best response used, '
                                            'rest of previous profile), undamped')),
               largest_policy_change=max(turn['policy_change'] for turn in turns),
               seconds=dict(total=time.perf_counter() - started, players_wall=players_wall,
                            workers=1 if pool is None else pool.workers))
    row.update(outer_damping=config.outer_damping,
               largest_best_response_residual=max(turn['best_response_residual'] for turn in turns))
    state.history.append(row)
    state.completed += 1
    return row


# ---------------------------------------------------------------------------
# Final evaluation
# ---------------------------------------------------------------------------

@torch.no_grad()
def common_state_evaluation(game, profiles, nash, config, steps):
    """CARA and linear: accuracy on held-out states from the analytic Nash law."""
    law = ConstantPolicy(nash)
    sums = {name: torch.zeros(game.n, dtype=torch.float64) for name in profiles}
    means = {name: torch.zeros(game.n, dtype=torch.float64) for name in profiles}
    zeros = {name: torch.zeros(game.n, dtype=torch.float64) for name in profiles}
    exact_sets = {name: 0. for name in profiles}
    count = 0
    seed = _common_seed(config.seed)
    active = nash > 0
    level = zero_level(config)
    for index, offset in enumerate(range(0, config.evaluation_paths, config.evaluation_chunk)):
        size = min(config.evaluation_chunk, config.evaluation_paths - offset)
        paths = simulate(game, law, size, steps, rng(seed + index))
        times, states, _ = regression_data(paths)
        count += len(states)
        for start in range(0, len(states), 4096):
            tt, xx = times[start:start + 4096], states[start:start + 4096]
            for name, profile in profiles.items():
                actions = profile(tt, xx).double()
                sums[name] += (actions - nash).square().sum(dim=0)
                means[name] += actions.sum(dim=0)
                zeros[name] += (actions <= level).double().sum(dim=0)
                exact_sets[name] += float(((actions > level) == active).all(dim=-1).double().sum())
    norm = float(nash.square().sum())
    result = dict(steps=steps, seed=seed, independent_games=config.evaluation_paths,
                  time_state_pairs=count, reference_actions=nash.tolist(), inactive_at_or_below=level,
                  policies={})
    for name in profiles:
        rmse = (sums[name] / count).sqrt()
        result['policies'][name] = dict(
            aggregate_action_relative_rmse=float((sums[name].sum() / count / norm).sqrt()),
            active_set_exact_recovery=exact_sets[name] / count,
            players=[dict(player=i + 1, action_mean=float(means[name][i] / count), action_rmse=float(rmse[i]),
                          action_relative_rmse=float(rmse[i] / nash[i]) if nash[i] != 0 else None,
                          action_zero_fraction=float(zeros[name][i] / count)) for i in range(game.n)])
    return result


def _probe(game, config, rounds, rivals, rival_kind, player, last_best_response, monitor_t, monitor_x):
    """A fresh converged best-response search of `player` against the frozen final profile, from its last
    best response with a fresh critic, and the cost of the result minus the cost of the player's policy."""
    base = _probe_base(config.seed, player)
    actor = deepcopy(last_best_response).train().requires_grad_(True)
    critic = _seeded(base + 5, lambda: make_critic(_critic_game(game, config), player, config.width,
                                                   config.critic_form).double())
    critic_optimizer = torch.optim.Adam(critic.parameters(), lr=config.critic_lr)
    actor_optimizer = torch.optim.Adam(actor.parameters(), lr=config.actor_lr)
    stream = dict(critic=rng(base + 1), targets=rng(base + 2), actor=rng(base + 3))
    search = best_response(game, rivals, player, actor, critic, critic_optimizer, actor_optimizer,
                           rounds, stream, warmup=config.probe_critic_pretrain,
                           min_rounds=config.probe_min_rounds, max_rounds=config.probe_max_rounds,
                           config=config, monitor_t=monitor_t, monitor_x=monitor_x)
    actor.eval().requires_grad_(False)
    baseline = _profile(rivals)
    candidate = _profile(_replace(rivals, player, actor))
    evaluations = []
    for steps in config.evaluation_steps:
        result = compare_costs(game, baseline, candidate, config.probe_evaluation_paths, steps,
                               config.evaluation_chunk, base + 1000)
        evaluations.append(dict(steps=steps, **result['players'][player]['candidate_minus_baseline']))
    return dict(player=player + 1, rounds=search['rounds'], converged=search['converged'],
                stop_reason=search['stop_reason'],
                final_relative_change=search['final_relative_change'], seconds=search['seconds'],
                start='last best response (fresh critic)', rivals=f'final {rival_kind}',
                evaluations=evaluations,
                interpretation='probe minus final-policy cost against the final profile; negative favors '
                               'deviation; finite search, not exact exploitability')


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def actor_description(config):
    kind = 'spending-rate actor, exponential drift' if config.model == 'crra' else 'effort actor, Euler drift'
    if config.actor_form == 'latent':
        return f'{kind}; latent structure q = max(f, 0)^3 (exact zeros), start at initial action {config.initial_action:g}'
    if config.exp_loss == 'poisson':
        text = (f'{kind}; exponential output q = exp(min(f, log {config.exp_cap:g})) > 0 (never exactly zero), effort '
                'fitted with the Poisson deviance (a - y - y log(a / y)) / s (the Bregman divergence of the exponential '
                f'output; no label term), inactive at effort <= {config.inactive_threshold:g}, start at initial action '
                f'{config.initial_action:g} (as the latent actors)')
    else:
        text = (f'{kind}; exponential output q = exp(min(f, log {config.exp_cap:g})) > 0 (never exactly zero), labels '
                f'log(clip(q*, {config.exp_floor:g}, {config.exp_cap:g})), inactive at effort <= '
                f'{config.inactive_threshold:g}, start at initial action {config.initial_action:g} (as the latent actors)')
    if config.exp_near_zero == 'one_sided':
        text += (f'; one-sided near-zero label term: rows with effort target <= {config.exp_near_zero_effort:g} only '
                 f'penalise f above log(native quantity at effort {config.exp_near_zero_effort:g})')
    if config.actor_latent_weight != .3 and config.exp_loss != 'poisson':
        text += f'; label-term weight {config.actor_latent_weight:g}'
    if config.actor_init == 'perturbed':
        text += ('; perturbed start: the constant start plus the last layer at PyTorch\'s default random '
                 'initialization (drawn from the seed)')
    elif config.actor_init == 'random':
        text += ('; random start: the last layer at PyTorch\'s default random initialization and no constant '
                 '(q = exp(N) near 1; drawn from the seed), instead of the constant start above')
    return text


def critic_loss_description(config):
    if config.critic_form == 'relative':
        return _critic_loss_description(config) + (
            '. Relative critics (package 20261208a): V_i = g_i (1 + (T - t) N_i), every regression on '
            '(V_i - Y) / g_i(x_i) (the Sobolev term on R = (T - t) N_i with target (Y - g_i) / g_i)')
    if config.critic_form == 'scaled':
        return _critic_loss_description(config) + (
            ". Scaled critics (package 20261209a): V_i = g_i + s_i (T - t) N_i with s_i(x_i) = g_i'(x_i) / g_i'(xbar), "
            'the marginal terminal cost normalized at the median initial wealth xbar, every regression on '
            '(V_i - Y) / s_i(x_i) (the Sobolev term on R = (T - t) N_i with target (Y - g_i) / s_i)')
    return _critic_loss_description(config)


def _critic_loss_description(config):
    if config.sobolev_beta == 0:
        return ('value-only: Monte Carlo regression of V_i on realized terminal costs (MSE); final probes use '
                'fresh value-only critics')
    by_player = coordinates_label(config.sobolev_coordinates)
    if by_player:
        coordinates = (f'in per-player coordinates ({by_player}: player i\'s critic in player i\'s coordinates; '
                       'log = derivatives in z = log x with the log-coordinate score, physical = derivatives in x '
                       'with the physical score)')
    else:
        coordinates = ('in log-wealth coordinates (derivatives in z = log x, the log-coordinate score)'
                       if config.sobolev_coordinates == 'log' else 'in physical coordinates')
    if config.sobolev_weighting == 'cutoff':
        coordinates += (f' with the gradient error weighted by w(x_j) = 1 / (1 + ({config.sobolev_cutoff:g} / x_j)^'
                        f'{config.sobolev_cutoff_power:g}) (and its derivative term)')
    elif config.sobolev_weighting == 'utility':
        coordinates += ' with the gradient error weighted by w(x_j) = x_j^(2 gamma_j) (and its derivative term)'
    if config.sobolev_control_variate:
        coordinates += (', with the control variate (Y - g - R_bar) and -2 grad R_bar . W grad R, R_bar the critic\'s '
                        'own residual, detached (same expectation)')
    validation = (f'; every score fit keeps the network with the lowest score-matching loss on '
                  f'{config.score_validation_games} independent games ({config.score_validation_pairs} time-state '
                  f'pairs, checked every {config.score_validation_every} steps and before the first)'
                  if config.score_validation_games else '')
    return (f'Sobolev, beta = {config.sobolev_beta:g}: MSE + beta x the residual Sobolev term {coordinates} in every '
            f'critic fit of the training, with a frozen score per player (implicit score matching, width '
            f'{config.score_width}): pretrained on the initial profile ({config.score_pretrain_games} games, '
            f'{config.score_pretrain_updates} Adam steps of {config.score_batch} time-state pairs), refitted at '
            f'the start of every later search to the profile (search start, frozen rivals) '
            f'({config.score_refresh_games} fresh games, {config.score_refresh_updates} steps) and frozen during '
            f'the search{validation}. Gains, acceptance tests and evaluations use no critic; final probes use fresh '
            'value-only critics (the same yardstick for every beta)')


def _report_base(game, config, mode, source, output):
    nash = analytic_nash(game)
    report = dict(
        status='training', experiment='damped_fictitious_play', model=config.model, mode=mode, output=str(output),
        scheme=NAME, outer_damping=config.outer_damping,
        scope=(f'Damped simultaneous fictitious play, eta = {config.outer_damping:g}: in every round each player '
               'computes a converged best response against the damped mixture profile of the previous round, frozen '
               '(round 1: the initial actors); then all players move at once, every policy becoming (1 - eta) x its '
               'previous policy + eta x its new best response, the efforts mixed at every state (an exact weighted '
               f'ensemble of the initial actor and the best responses; members below weight {config.mixture_prune:g} '
               "dropped, the rest renormalized). The search starts from the player's previous best response; the "
               'gain is J_i(mixture) - J_i(best response), the undamped residual in cost. With exact best responses '
               'the fixed points are the Nash equilibria for every eta. Best responses: converged rounds of the '
               'projected policy-gradient update with a curvature-scaled step, with the acceptance test. '
               f'{config.outer_iterations} rounds.'),
        actor_form=actor_description(config),
        averaging=(f'outer damping eta = {config.outer_damping:g}: the output is the damped mixture of the last '
                   'round (exact weighted ensemble)'),
        acceptance_test=(None if not config.acceptance_test else
                         f'each search result C is compared with its start S (the previous best response) '
                         f'against the same rivals on {config.acceptance_paths} paired games; rejected if a '
                         f'game cost rises by more than {config.acceptance_catastrophe:g} x the range of S\'s '
                         f'costs, or if mean J(C) - J(S) > max({config.acceptance_z:g} SE, '
                         f'{config.acceptance_relative:g} |J(S)|); a rejected search is undone (actor, critic, '
                         f'Adam states) and S is the best response; a fresh critic after '
                         f'{config.acceptance_reset_after} consecutive rejections'),
        critic_loss=critic_loss_description(config),
        players=game.n,
        benchmark={'cara': 'analytic constant Nash (never a training target)',
                   'linear': 'analytic Tullock Nash (never a training target)',
                   'crra': ('finite-difference Nash, compared afterwards with scripts.fp_fd_compare'
                            if game.n == 4 else 'none: no finite-difference reference exists for ten '
                            'players; exploitability estimates and final probes only')}[config.model],
        config=_plain(asdict(config)), round_settings=_plain(asdict(round_config(config))),
        model_config=model_record(game.config),
        analytic_nash=None if nash is None else nash.tolist(),
        source_sha256=source, torch_version=torch.__version__, history=[])
    if nash is not None:
        report['benchmark'] += '; ideal damped scheme (exact best responses from the initial mean efforts) for comparison'
    return report


def run_fictitious_play(config=None, output=None, mode='formal', resume=False, max_seconds=None,
                        threads=2, stop_after=None, workers=1):
    """`stop_after` (tests only) pauses after that many rounds in this call. `workers` > 1 runs the players'
    turns and final probes in that many processes (`threads` each). The results do not depend on `workers`."""
    if mode not in ('smoke', 'formal'):
        raise ValueError('mode must be smoke or formal')
    if config is None:
        raise ValueError('Pass an FPConfig (FPConfig(model=...) or FPConfig.smoke(model))')
    if output is None:
        raise ValueError('An explicit output directory is required')
    output = Path(output).expanduser()
    if not output.is_absolute():
        raise ValueError('Use an absolute output path')
    output = output.resolve()
    if resume:
        if not (output / 'checkpoint.pt').is_file() or not (output / 'report.json').is_file():
            raise FileNotFoundError('--resume requires checkpoint.pt and report.json in the output')
    else:
        if output.exists() and any(output.iterdir()):
            raise FileExistsError('A new run needs a new or empty output directory; use --resume to continue')
        output.mkdir(parents=True, exist_ok=True)
    if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
        raise ValueError('workers must be a positive integer')
    torch.set_num_threads(threads)
    lock = _Lock(output)
    try:
        return _run_locked(config, output, mode, resume, max_seconds, stop_after, workers, threads)
    finally:
        lock.release()


def _run_locked(config, output, mode, resume, max_seconds, stop_after, workers=1, threads=2):
    job_started = time.perf_counter()
    game = MiningGame(fp_game_config(config))
    source = source_hash()
    state = _State(game, config)
    if resume:
        saved = torch.load(output / 'checkpoint.pt', map_location='cpu', weights_only=True)
        if saved.get('version') != CHECKPOINT_VERSION or saved['config'] != _plain(asdict(config)) \
                or saved['model'] != model_record(game.config):
            raise ValueError('Checkpoint configuration differs from this run; refusing to resume')
        if saved['source_sha256'] != source:
            raise ValueError('Source code differs from the checkpoint; resume with the same package')
        state.load(saved)
        report = json.loads((output / 'report.json').read_text())
        report['history'] = state.history
        report.setdefault('resumes', []).append(datetime.now(timezone.utc).isoformat())
        print(f'Resuming after {state.completed} completed rounds', flush=True)
    else:
        report = _report_base(game, config, mode, source, output)
        report.update(started_utc=datetime.now(timezone.utc).isoformat(), completed_iterations=0,
                      training_seconds=0.)
        _save_checkpoint(output, state, source)
        _save_json(output / 'report.json', report)
    nash = analytic_nash(game)
    monitor_t, monitor_x = monitor_states(game, config, state.rounds)
    workers = min(workers, game.n)
    report.setdefault('parallel', []).append(dict(started_utc=datetime.now(timezone.utc).isoformat(),
                                                  workers=workers, threads_per_process=threads,
                                                  from_iteration=state.completed + 1))
    if not resume:
        # The starting profile, and the same scheme with exact best responses from it (CARA, linear).
        with torch.no_grad():
            efforts = _profile(_frozen(state.working))(monitor_t, monitor_x).double().mean(dim=0).tolist()
        report['initial_mean_efforts'] = efforts
        report['ideal_simultaneous'] = ideal_simultaneous_reference(
            game, efforts, config.outer_iterations, config.entry_epsilon, config.outer_damping)
        _save_json(output / 'report.json', report)
    pool = _Workers(workers, threads, config, monitor_t, monitor_x) if workers > 1 else None
    try:
        return _train(state, report, output, source, game, config, nash, monitor_t, monitor_x, pool,
                      job_started, max_seconds, stop_after)
    finally:
        if pool is not None:
            pool.close()


def _train(state, report, output, source, game, config, nash, monitor_t, monitor_x, pool,
           job_started, max_seconds, stop_after):
    """Rounds with the players in worker processes (or one after another, with identical results), a
    checkpoint after each round, then the final evaluation. Pauses cleanly (resumable) before max_seconds."""
    ideal = {row['rounds']: row for row in report.get('ideal_simultaneous', [])}
    durations = [row['seconds']['total'] for row in state.history[-3:]]
    done_here = 0
    while state.completed < config.outer_iterations:
        elapsed = time.perf_counter() - job_started
        estimate = max(durations) if durations else 0.
        if (max_seconds is not None and elapsed + estimate + config.final_reserve_seconds > max_seconds) \
                or (stop_after is not None and done_here >= stop_after):
            report['status'] = 'paused'
            _save_json(output / 'report.json', report)
            print(f'Paused after {state.completed} rounds; resubmit with --resume', flush=True)
            return report
        report['status'] = 'training'
        row = run_round(state, monitor_t, monitor_x, nash, pool)
        state.training_seconds += row['seconds']['total']
        durations = (durations + [row['seconds']['total']])[-3:]
        done_here += 1
        report.update(history=state.history, completed_iterations=state.completed, completed_rounds=state.completed,
                      training_seconds=state.training_seconds)
        _save_checkpoint(output, state, source)
        _save_json(output / 'report.json', report)
        turns = row['turns']
        measured = [t for t in turns if t['improvement']['gain'] is not None]
        best = max(measured, key=lambda t: t['improvement']['gain']) if measured else None
        rejected = [t['player'] for t in turns if t['acceptance_test'] is not None and not t['acceptance_test']['accepted']]
        resets = [t['player'] for t in turns if (t['acceptance_test'] or {}).get('critic_reset')]
        accuracy = ''
        if nash is not None:
            reference = ideal.get(row['round'] + 1)
            accuracy = (f", profile vs Nash {100 * row['monitor']['profile']['aggregate_relative_rmse']:.2f}%"
                        + (f" (ideal simultaneous damped {100 * reference['relative_rmse']:.3g}%)" if reference else '')
                        + f", last best responses vs Nash "
                          f"{100 * row['monitor']['last_best_responses']['aggregate_relative_rmse']:.2f}%")
        accuracy += f", largest best-response residual {100 * row['largest_best_response_residual']:.2f}%"
        print(f"Round {row['round'] + 1}/{config.outer_iterations}: search rounds {[t['search']['rounds'] for t in turns]}, "
              f"significant gains {row['significant_improvements'] or 'none'}"
              + (f", largest gain P{best['player']} {best['improvement']['gain']:.2e}" if best else '')
              + f", sum of gains {row['exploitability_estimate']['gain_sum']:.2e} "
                f"(SE {row['exploitability_estimate']['standard_error']:.1e})"
              + (f", rejected (start kept) {rejected}" if rejected else '')
              + (f", fresh critic {resets}" if resets else '')
              + f"{accuracy}, largest policy change {100 * row['largest_policy_change']:.2f}%, "
              f"{row['seconds']['total']:.0f}s", flush=True)
    elapsed = time.perf_counter() - job_started
    if max_seconds is not None and config.final_reserve_seconds > 0 \
            and elapsed + config.final_reserve_seconds > max_seconds:
        report['status'] = 'paused'
        _save_json(output / 'report.json', report)
        print('Paused before the final evaluation; resubmit with --resume', flush=True)
        return report
    return _final_evaluation(state, report, output, game, config, nash, monitor_t, monitor_x, pool=pool)


def _final_evaluation(state, report, output, game, config, nash, monitor_t, monitor_x, pool=None):
    """Accuracy of the final mixture profile, of the profile after the previous round and of the last best
    responses (CARA, linear: held-out Nash-law states), and one probe per player against the final profile
    (in `pool` if given, else one after another)."""
    report['status'] = 'final_evaluation'
    _save_json(output / 'report.json', report)
    started = time.perf_counter()
    final = _frozen(state.mixtures)
    if nash is not None:
        profiles = {f'{NAME}_final': _profile(final)}
        if state.completed >= 2:
            profiles[f'{NAME}_previous_round'] = _profile(state.mixtures_after(state.completed - 1))
        profiles[f'{NAME}_last_best_responses'] = _profile(_frozen(state.working))
        report['final_common_state_evaluations'] = [common_state_evaluation(game, profiles, nash, config, s)
                                                    for s in config.evaluation_steps]
    kind = 'profile (the damped mixtures)'
    report['final_probes'] = []
    if pool is not None:
        print(f'Final probes: players 1-{game.n} on {pool.workers} workers', flush=True)
        report['final_probes'] = pool.run('probe', [dict(player=i, rivals=final, rival_kind=kind,
                                                         last=state.working[i]) for i in range(game.n)])
    else:
        for i in range(game.n):
            print(f'Final probe: player {i + 1}', flush=True)
            report['final_probes'].append(_probe(game, config, state.rounds, final, kind, i, state.working[i],
                                                 monitor_t, monitor_x))
            _save_json(output / 'report.json', report)
    report['final_seconds'] = time.perf_counter() - started
    report['status'] = 'complete'
    report['finished_utc'] = datetime.now(timezone.utc).isoformat()
    _save_json(output / 'report.json', report)
    write_summary(report, output)
    try:
        save_figure(report, output)
    except Exception as error:      # the figure is optional; never lose results over it
        print(f'Figure skipped: {type(error).__name__}: {error}', flush=True)
    print(f'Damped fictitious play complete: {output}', flush=True)
    return report


# ---------------------------------------------------------------------------
# Outputs
# ---------------------------------------------------------------------------

def _pct(value):
    return 'n/a' if value is None else f'{100 * value:.2f}%'


def _acceptance_table(rows, label, note):
    """rows: (round, acceptance-test record) pairs."""
    if not rows:
        return []
    players = sorted({c['player'] for _, c in rows})
    lines = ['## Best-response acceptance test', '',
             '| Player | Searches | Rejected | Catastrophic | Worse than start | Fresh critics |',
             '|---:|---:|---:|---:|---:|---:|']
    for p in players:
        mine = [c for _, c in rows if c['player'] == p]
        lines.append(f"| {p} | {len(mine)} | {sum(not c['accepted'] for c in mine)} | "
                     f"{sum(c['reason'] == 'catastrophic games' for c in mine)} | "
                     f"{sum(c['reason'] == 'worse than the start' for c in mine)} | "
                     f"{sum(bool(c.get('critic_reset')) for c in mine)} |")
    rejected = [(k, c) for k, c in rows if not c['accepted']]
    if rejected:
        lines += ['', f'| {label} | Player | Reason | J(C) - J(S) | Tolerance | Catastrophic games | '
                  'Largest game increase |', '|---:|---:|---|---:|---:|---:|---:|']
        for k, c in rejected:
            if 'candidate_minus_start' in c:
                lines.append(f"| {k} | {c['player']} | {c['reason']} | {c['candidate_minus_start']:.3e} | "
                             f"{c['tolerance']:.1e} | {c['catastrophic_games']} | {c['largest_increase']:.2e} |")
            else:
                lines.append(f"| {k} | {c['player']} | {c['reason']} | n/a | n/a | n/a | n/a |")
    lines += ['', note, '']
    return lines


def _final_evaluation_lines(report):
    """The final accuracy tables (CARA, linear) of the summary."""
    lines = []
    for evaluation in report.get('final_common_state_evaluations', []):
        lines += [f"## Final accuracy on held-out Nash-law states ({evaluation['independent_games']} games, "
                  f"{evaluation['steps']} intervals)", '']
        names = list(evaluation['policies'])
        lines += ['| Policy | Aggregate rel. RMSE | Active set exact |', '|---|---:|---:|']
        for name in names:
            policy = evaluation['policies'][name]
            lines.append(f"| {name} | {_pct(policy['aggregate_action_relative_rmse'])} | "
                         f"{100 * policy['active_set_exact_recovery']:.1f}% |")
        level = evaluation.get('inactive_at_or_below') or 0.
        zero = ('exactly zero.' if not level else
                f'at or below {level:g} (exp actors are never exactly zero; active set judged at this level).')
        lines += ['', 'Per player: relative RMSE where the Nash effort is positive, absolute RMSE where it '
                  f'is zero; zero fraction = share of states with effort {zero}', '',
                  '| Player | Nash effort | ' + ' | '.join(f'{name} | zero' for name in names) + ' |',
                  '|---:|---:|' + '---:|---:|' * len(names)]
        for i, reference in enumerate(evaluation['reference_actions']):
            cells = [str(i + 1), f'{reference:.4f}']
            for name in names:
                row = evaluation['policies'][name]['players'][i]
                cells += [_pct(row['action_relative_rmse']) if row['action_relative_rmse'] is not None
                          else f"abs {row['action_rmse']:.2e}", f"{100 * row['action_zero_fraction']:.1f}%"]
            lines.append('| ' + ' | '.join(cells) + ' |')
        lines.append('')
    return lines


def _probe_lines(report):
    if not report.get('final_probes'):
        return []
    lines = ['## Final probes (fresh converged best-response search against the final profile)', '',
             '| Player | Rounds | Steps | Probe minus final-policy cost (95% CI) |', '|---:|---:|---:|---|']
    for probe in report['final_probes']:
        for e in probe['evaluations']:
            lines.append(f"| {probe['player']} | {probe['rounds']}{'' if probe['converged'] else '*'} | "
                         f"{e['steps']} | {e['mean']:.2e} [{e['ci95'][0]:.1e}, {e['ci95'][1]:.1e}] |")
    lines += ['', 'Negative values favor the deviation. A finite search that finds no improvement is '
              'evidence, not a Nash certificate.', '']
    return lines


def _near_zero_lines(history):
    """Exp actors with the one-sided near-zero rule: the last inner round's actor-fit diagnostics per player."""
    players = len(history[0]['turns']) if history else 0
    lines = ['## Exp actors, one-sided near-zero rule: actor fit in the last inner round of each search', '',
             'Per player (P1, P2, ...): effort-fit RMSE on rows with effort target > tolerance (positive) and on '
             'near-zero rows; share of near-zero rows; share of all rows whose positive target was labelled at the '
             'label floor; share of all rows that are near-zero but fitted above the one-sided threshold.', '',
             '| Round | Positive-row RMSE | Near-zero-row RMSE | Near-zero share | Positive rows at label floor | '
             'Near-zero rows above threshold |', '|---:|---|---|---|---|---|']

    def cell(row, key, fmt):
        values = []
        for turn in row['turns']:
            value = turn['search']['last_round'].get(key)
            values.append('-' if value is None else format(value, fmt))
        return ' / '.join(values)

    for row in history:
        lines.append(f"| {row['round'] + 1} | {cell(row, 'positive_target_rmse', '.4f')} | "
                     f"{cell(row, 'near_zero_target_rmse', '.4f')} | {cell(row, 'near_zero_fraction', '.3f')} | "
                     f"{cell(row, 'positive_label_floor_fraction', '.1e')} | "
                     f"{cell(row, 'near_zero_above_threshold_fraction', '.3f')} |")
    return lines + ['', f'({players} players per cell, in player order.)', '']


def _score_lines(history):
    """Sobolev critic: the score pretraining, the refits per round, and the critics' last Sobolev terms."""
    if not history or not (history[0].get('shared_critic_pretrain') or {}).get('score_pretrain'):
        return []
    pretrain = history[0]['shared_critic_pretrain']['score_pretrain']
    validated = 'validation_best' in pretrain
    lines = ['## Sobolev critic: scores and critic losses', '',
             f"Score pretraining on the initial profile: {pretrain['games']} games ({pretrain['pairs']} time-state "
             f"pairs), {pretrain['updates']} steps, loss {pretrain['first_loss']:.4g} -> {pretrain['last_loss']:.4g}"
             + (f"; validation {pretrain['validation_first']:.4g} -> best {pretrain['validation_best']:.4g} "
                f"(kept step {pretrain['kept_update']})" if validated else '')
             + f", {pretrain['seconds']:.0f} s.", '',
             '| Round | Score refit loss, first -> last (mean over players) | '
             + ('Validation loss, start -> kept (mean) | Kept step (min-max) | ' if validated else '')
             + 'Refit seconds (max) | Critic MSE, last inner round (mean) | Sobolev term S, last inner round (mean) |',
             '|---:|---|' + ('---|---|' if validated else '') + '---:|---:|---:|']
    for row in history:
        refits = [t['score_refresh'] for t in row['turns'] if t.get('score_refresh')]
        lasts = [t['search']['last_round'] for t in row['turns']]
        mse = [r['critic_last_mse'] for r in lasts if r.get('critic_last_mse') is not None]
        sob = [r['critic_last_sobolev'] for r in lasts if r.get('critic_last_sobolev') is not None]
        extra = []
        if refits:
            refit = (f"{sum(r['first_loss'] for r in refits) / len(refits):.4g} -> "
                     f"{sum(r['last_loss'] for r in refits) / len(refits):.4g}")
            seconds = f"{max(r['seconds'] for r in refits):.0f}"
            if validated:
                kept = [r['kept_update'] for r in refits]
                extra = [f"{sum(r['validation_first'] for r in refits) / len(refits):.4g} -> "
                         f"{sum(r['validation_best'] for r in refits) / len(refits):.4g}", f'{min(kept)}-{max(kept)}']
        else:
            refit, seconds = '- (the pretrained score)', '-'
            extra = ['-', '-'] if validated else []
        cells = [str(row['round'] + 1), refit] + extra + [seconds, f'{sum(mse) / len(mse):.4g}' if mse else 'n/a',
                 f'{sum(sob) / len(sob):.4g}' if sob else 'n/a']
        lines.append('| ' + ' | '.join(cells) + ' |')
    lines += ['', 'Score-matching loss: mean of |s|^2 / 2 + div s (lower is better; it has no fixed zero). '
              'S is the unweighted Sobolev term; the critic loss is MSE + beta S.', '']
    return lines


def write_summary(report, output):
    """fp_summary.md: settings, one row per round, acceptance tests, final accuracy and probes."""
    config, history = report['config'], report['history']
    beta = config.get('sobolev_beta', 0.)
    game = report.get('model_config') or {}
    lines = [f"# Damped simultaneous fictitious play ({report['model']}, {report['players']} players, "
             + (f"low-wealth penalty M = {game['ruin_penalty']:g} below L = {game.get('ruin_threshold', 0.):g}, "
                if game.get('ruin_penalty') else '')
             + (f"initial wealth N({config['initial_wealth_mean']:g}, {config['initial_wealth_std']:g}^2), "
                if config.get('initial_wealth_mean') is not None else '')
             + ({'relative': 'relative critics, ', 'scaled': 'scaled critics, '}.get(
                 config.get('critic_form', 'additive'), ''))
             + (f"network wealth inputs (x - xbar) / {config['network_wealth_spread']:.4g}, "
                if config.get('network_wealth_spread') is not None else '')
             + (f"critic wealth inputs (x - xbar) / {config['critic_wealth_spread']:.4g}, "
                if config.get('critic_wealth_spread') is not None else '')
             + (f"costs {'/'.join(format(v, 'g') for v in game['costs'])}, risk aversions "
                f"{'/'.join(format(v, 'g') for v in game['risk_aversions'])}, "
                if report['model'] in ('crra', 'cara') and game.get('costs') and game.get('risk_aversions')
                and (config.get('crra_costs') or config.get('crra_risk_aversions')) else '')
             + (f"reward {game['reward']:g}, block rate {game['block_rate']:g}, "
                if config.get('crra_reward') is not None or config.get('crra_block_rate') is not None else '')
             + f"eta = {config['outer_damping']:g}" + (', exp actors' if config.get('actor_form') == 'exp' else '')
             + (f", label weight {config['actor_latent_weight']:g}" if config.get('actor_latent_weight', .3) != .3 else '')
             + (', one-sided near-zero' if config.get('exp_near_zero', 'floor') == 'one_sided' else '')
             + (f", {config['actor_init']} start" if config.get('actor_init', 'constant') != 'constant' else '')
             + (', Poisson actor loss' if config.get('exp_loss', 'mixed') == 'poisson' else '')
             + (', initial-law monitor states' if config.get('monitor_law', 'nash') == 'initial' else '')
             + (f', Sobolev critic beta = {beta:g}' if beta else '')
             + (', log coordinates' if beta and config.get('sobolev_coordinates') == 'log' else '')
             + (f", coordinates {coordinates_label(config.get('sobolev_coordinates'))}"
                if beta and coordinates_label(config.get('sobolev_coordinates', 'physical')) else '')
             + (', validated score' if beta and config.get('score_validation_games') else '')
             + (f", cutoff weight c = {config.get('sobolev_cutoff', .5):g}, "
                f"k = {config.get('sobolev_cutoff_power', 4.):g}"
                if beta and config.get('sobolev_weighting', 'none') == 'cutoff' else '')
             + (', utility weight' if beta and config.get('sobolev_weighting', 'none') == 'utility' else '')
             + (', control variate' if beta and config.get('sobolev_control_variate', False) else '') + ')', '',
             f"Mode **{report['mode']}**, seed {config['seed']}, status **{report['status']}**, "
             f"{report.get('completed_rounds', len(history))} completed rounds of {config['outer_iterations']}.",
             '', report['scope'], '',
             f"Actor: {report['actor_form']}. Benchmark: {report['benchmark']}.", '',
             f"Critic: {report.get('critic_loss', 'value-only')}.", '',
             f"Best-response acceptance test: {report.get('acceptance_test') or 'off'}.", '',
             'Gain of player i in round k = J_i(M) - J_i(C) against the damped mixtures of round k - 1, M its '
             'mixture and C its new best response: the undamped best-response residual in cost, i.e. its '
             'exploitability of the previous profile (gap games). Sum of gains = the sum over players: an '
             'estimate of the exploitability of the previous profile, a lower one because a search is not an '
             f"exact best response; significant if C is accepted and the gain exceeds max({config['acceptance_z']:g} "
             f"SE, {config['acceptance_relative']:g} |J|). Policy change = RMS change of the player's damped mixture "
             'in the round on the monitor states, relative. Best-response residual = RMS(C - M) on the monitor '
             'states, relative: the step an undamped scheme would take; the mixture moves by '
             f"{config['outer_damping']:g} of it.", '',
             '## Rounds', '']
    has_nash = report.get('analytic_nash') is not None
    ideal = {row['rounds']: row for row in report.get('ideal_simultaneous', [])}
    header = (f"| Round | Search rounds (players 1-{report['players']}) | Significant gains | Largest gain (SE) | "
              'Sum of gains (SE) | Rejected (start kept) | Largest policy change | Largest best-response residual |')
    rule = '|---:|---|---|---|---:|---|---:|---:|'
    if has_nash:
        header += (f" Profile vs Nash | Ideal damped (eta {config['outer_damping']:g}) | "
                   'Last best responses vs Nash |')
        rule += '---:|---:|---:|'
    lines += [header + ' Seconds |', rule + '---:|']
    for row in history:
        turns = row['turns']
        rounds = ', '.join(f"{t['search']['rounds']}{'' if t['search']['converged'] else '*'}" for t in turns)
        measured = [t for t in turns if t['improvement']['gain'] is not None]
        best = max(measured, key=lambda t: t['improvement']['gain']) if measured else None
        largest = (f"P{best['player']}: {best['improvement']['gain']:.2e} ({best['improvement']['standard_error']:.1e})"
                   if best else 'n/a')
        checks = [t['acceptance_test'] for t in turns if t['acceptance_test'] is not None]
        rejected = ', '.join(f"P{c['player']}{' (fresh critic)' if c.get('critic_reset') else ''}"
                             for c in checks if not c['accepted']) or ('-' if checks else 'off')
        estimate = row['exploitability_estimate']
        cells = [str(row['round'] + 1), rounds, ', '.join(f'P{p}' for p in row['significant_improvements']) or 'none',
                 largest, f"{estimate['gain_sum']:.2e} ({estimate['standard_error']:.1e})", rejected,
                 _pct(row['largest_policy_change']), _pct(row['largest_best_response_residual'])]
        if has_nash:
            reference = ideal.get(row['round'] + 1)
            cells += [_pct(row['monitor']['profile']['aggregate_relative_rmse']),
                      _pct(reference['relative_rmse']) if reference else 'n/a',
                      _pct(row['monitor']['last_best_responses']['aggregate_relative_rmse'])]
        lines.append('| ' + ' | '.join(cells + [f"{row['seconds']['total']:.0f}"]) + ' |')
    lines += ['', '`*` = stopped at the maximum number of search rounds before the mean policy stopped moving.', '']
    if history:
        lines += ['Mixture members per player after the last round: '
                  + ', '.join(str(t['mixture_members']) for t in history[-1]['turns']) + '.', '']
    if report.get('initial_mean_efforts'):
        lines += ['Initial mean efforts on the monitor states: '
                  + ', '.join(f'{a:.3g}' for a in report['initial_mean_efforts']) + '.', '']
    lines += _score_lines(history)
    if config.get('exp_near_zero', 'floor') == 'one_sided' and history:
        lines += _near_zero_lines(history)
    lines += _acceptance_table([(t['round'] + 1, t['acceptance_test']) for row in history for t in row['turns']
                                if t['acceptance_test'] is not None], 'Round',
                               "A rejected search is undone; the player's previous best response is mixed in again "
                               '(the acceptance test compares each search with its own start).')
    lines += _final_evaluation_lines(report)
    lines += _probe_lines(report)
    if not has_nash:
        lines += (['No analytic Nash exists for this model: compare the saved run with the FD reference using '
                   '`python -m scripts.fp_fd_compare` (final profile, previous round and every round).', '']
                  if report['players'] == 4 else
                  ['No reference exists for this model with ten players: gains, policy changes and probes only.', ''])
    (output / 'fp_summary.md').write_text('\n'.join(lines) + '\n')


def save_figure(report, output):
    """fp_progress.png: gains, search rounds and accuracy (CARA, linear) or policy changes (CRRA) per round."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    history = report['history']
    if not history:
        return
    n = len(history[0]['turns'])
    rounds = [row['round'] + 1 for row in history]
    columns = 2 if n > 4 else 1
    figure, axes = plt.subplots(1, 3, figsize=(15, 4))
    for p in range(n):
        gains = [row['turns'][p]['improvement']['gain'] for row in history]
        axes[0].plot(rounds, [float('nan') if g is None else g for g in gains], '.-', label=f'player {p + 1}')
    axes[0].set_yscale('symlog', linthresh=1e-5)
    axes[0].axhline(0, color='gray', lw=.8)
    axes[0].set(xlabel='round', ylabel='gain J(M) - J(C)', title='Best-response gain against the previous profile')
    for p in range(n):
        searches = [row['turns'][p]['search'] for row in history]
        line, = axes[1].plot(rounds, [s['rounds'] for s in searches], '.-', label=f'player {p + 1}')
        rejected = [(r, s['rounds']) for r, s in zip(rounds, searches) if not s['accepted']]
        if rejected:
            axes[1].plot(*zip(*rejected), 'x', ms=8, color=line.get_color())
    axes[1].set(xlabel='round', ylabel='search rounds', title='Rounds to a converged best response (x = rejected)')
    if report.get('analytic_nash') is not None:
        axes[2].semilogy(rounds, [100 * row['monitor']['profile']['aggregate_relative_rmse'] for row in history], 'o-',
                         ms=3, label='profile after the round')
        ideal = {row['rounds']: row for row in report.get('ideal_simultaneous', [])}
        if all(r in ideal for r in rounds):
            axes[2].semilogy(rounds, [max(100 * ideal[r]['relative_rmse'], 1e-6) for r in rounds], '--',
                             label='ideal damped scheme (exact BRs, floor 1e-6 %)')
        axes[2].set(xlabel='round', ylabel='aggregate relative RMSE vs Nash (%)', title='Accuracy on monitor states (' + ('initial-profile' if report['config'].get('monitor_law', 'nash') == 'initial' else 'Nash') + ' law)')
    else:
        for p in range(n):
            axes[2].semilogy(rounds, [100 * max(row['turns'][p]['policy_change'], 1e-12) for row in history], '.-',
                             label=f'player {p + 1}')
        axes[2].set(xlabel='round', ylabel='policy change in the round (%)', title='How much each policy still moves')
    for axis in axes:
        if axis.lines:
            axis.legend(fontsize=7, ncol=columns)
    figure.tight_layout()
    figure.savefig(output / 'fp_progress.png', dpi=150)
    plt.close(figure)


def _coordinates_argument(text):
    """--sobolev-coordinates: one entry, or comma-separated entries, of SOBOLEV_COORDINATES (the number of entries
    is checked against --players by FPConfig)."""
    parts = [part.strip() for part in text.split(',')]
    if any(part not in SOBOLEV_COORDINATES for part in parts):
        raise argparse.ArgumentTypeError(f'entries must be one of {SOBOLEV_COORDINATES}, comma-separated')
    return ','.join(parts)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--model', choices=MODELS, required=True)
    parser.add_argument('--players', type=int, choices=PLAYERS, default=4)
    parser.add_argument('--outer-damping', type=float, default=.5,
                        help='eta in (0, 1): each round every policy becomes (1 - eta) x its previous policy + eta x '
                             'its new best response (default 0.5)')
    parser.add_argument('--outer-iterations', type=int, default=None,
                        help='rounds (default 40; smoke mode 3)')
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--output', required=True, help='absolute path of a new or empty directory')
    parser.add_argument('--resume', action='store_true', help='continue a paused run in --output')
    parser.add_argument('--mode', choices=('smoke', 'formal'), default='formal')
    parser.add_argument('--workers', type=int, default=1,
                        help="processes for the players' turns and final probes (results do not depend on it); use "
                             'the number of players, with workers x threads CPUs')
    parser.add_argument('--threads', type=int, default=2, help='torch threads per process')
    parser.add_argument('--max-seconds', type=float, default=None,
                        help='pause cleanly (resumable) before this many seconds of wall time')
    parser.add_argument('--mixture-prune', type=float, default=None,
                        help='drop mixture members below this weight (default 1e-4; 0 keeps all)')
    parser.add_argument('--no-acceptance-test', action='store_true', help='accept every search result')
    parser.add_argument('--actor', choices=ACTOR_FORMS, default='latent',
                        help="actor output: 'latent' max(f, 0)^3 with exact zeros (default, as package 20261126b) "
                             "or 'exp' exp(min(f, log 50)) > 0")
    parser.add_argument('--sobolev-beta', type=float, default=0.,
                        help='weight of the Sobolev term in every critic fit of the training (default 0: value-only, '
                             'as package 20261126a); e.g. 0.025')
    parser.add_argument('--sobolev-coordinates', type=_coordinates_argument, default='physical',
                        help="coordinates of the Sobolev term: 'physical' (default, as package 20261126b) or 'log' "
                             "(log wealth; CRRA only), or one per player, comma-separated, e.g. "
                             "physical,physical,physical,log")
    parser.add_argument('--score-validation-games', type=int, default=0,
                        help='independent games per score fit for validation and keeping the best network '
                             '(default 0: none, as package 20261126b)')
    parser.add_argument('--score-refresh-games', type=int, default=None,
                        help='games simulated for each score refresh (default 2048)')
    parser.add_argument('--actor-latent-weight', type=float, default=None,
                        help='weight of the label term of the mixed actor loss (default 0.3; e.g. 0.03 for exp actors)')
    parser.add_argument('--exp-near-zero', choices=EXP_NEAR_ZERO, default='floor',
                        help="exp actors: 'floor' (default, as package 20261126d) or 'one_sided' near-zero label term")
    parser.add_argument('--exp-near-zero-effort', type=float, default=None,
                        help='effort tolerance of the one-sided near-zero rows (default 1e-3)')
    parser.add_argument('--sobolev-weighting', choices=SOBOLEV_WEIGHTINGS, default='none',
                        help="CRRA, physical coordinates: weight of the Sobolev gradient error: 'none' (default), "
                             "'cutoff' (1 / (1 + (c / x)^k)) or 'utility' (x^(2 gamma))")
    parser.add_argument('--sobolev-cutoff', type=float, default=None, help='c of the cutoff weight (default 0.5)')
    parser.add_argument('--sobolev-cutoff-power', type=float, default=None,
                        help='k of the cutoff weight (default 4)')
    parser.add_argument('--sobolev-control-variate', action='store_true',
                        help="control variate of the Sobolev term: the critic's own residual (detached)")
    parser.add_argument('--exp-loss', choices=EXP_LOSSES, default='mixed',
                        help="exp actors: 'mixed' (default, as package 20261130a) or 'poisson' (Poisson deviance of "
                             "the effort, no label term)")
    parser.add_argument('--monitor-law', choices=MONITOR_LAWS, default='nash',
                        help="law of the monitor states: 'nash' (default, as package 20261130a: analytic Nash law for "
                             "CARA and linear) or 'initial' (the constant initial profile for every model)")
    parser.add_argument('--actor-init', choices=ACTOR_INITS, default='constant',
                        help="exp actors: 'constant' start (default, as package 20261129b), 'perturbed' (constant "
                             "start plus a random last layer) or 'random' (random last layer, no constant)")
    parser.add_argument('--ruin-penalty', type=float, default=None,
                        help='general CRRA: M of the low-wealth penalty M ((L - x)_+ / L)^4 of the terminal utility '
                             '(default: the preset, 10); give together with --ruin-threshold')
    parser.add_argument('--ruin-threshold', type=float, default=None,
                        help='general CRRA: L of the low-wealth penalty (default: the preset, 0.2); give together '
                             'with --ruin-penalty')
    parser.add_argument('--costs', type=_float_list, default=None,
                        help='general CRRA and (package 20261210b) CARA: the costs, one per player, comma-separated '
                             '(default: the preset)')
    parser.add_argument('--risk-aversions', type=_float_list, default=None,
                        help='general CRRA: the relative risk aversions in (0, 1); CARA (package 20261210b): the '
                             'absolute risk aversions, positive; one per player, comma-separated (default: the preset)')
    parser.add_argument('--reward', type=float, default=None,
                        help='general CRRA and CARA: the reward r of a block (default: the preset, 0.5)')
    parser.add_argument('--block-rate', type=float, default=None,
                        help='general CRRA and CARA: the block rate K, blocks per unit time (default: the preset, 2)')
    parser.add_argument('--exp-cap', type=float, default=None,
                        help='exp actors: the safeguard cap of the effort, or of the CRRA spending quantity '
                             'u xbar (default 50); raise it when equilibrium spending per unit time approaches it')
    parser.add_argument('--initial-wealth-mean', type=float, default=None,
                        help='every model: initial wealth N(mean, sd^2) for every miner (default: the preset law); '
                             'give together with --initial-wealth-std')
    parser.add_argument('--initial-wealth-std', type=float, default=None,
                        help='the standard deviation of that initial wealth; give together with --initial-wealth-mean')
    parser.add_argument('--critic-wealth-spread', type=_spread_argument, default=None,
                        help='with --initial-wealth-mean/-std: the critics standardize wealth as (x - xbar) / S '
                             '(default S = the initial sd); auto: sqrt(sd^2 + r^2 K T / n) (package 20261211a)')
    parser.add_argument('--network-wealth-spread', type=_spread_argument, default=None,
                        help='the same for every network (actors, critics, scores) (package 20261211a)')
    parser.add_argument('--critic-form', choices=CRITIC_FORMS, default='additive',
                        help="'scaled' (every model): critics V = g + s (T - t) N with s = g' / g'(xbar) and the "
                             "regression (V - Y) / s; CARA only: 'relative' critics V = g (1 + (T - t) N) with the "
                             "regression (V - Y) / g; default 'additive': V = g + (T - t) N")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    fields = dict(outer_damping=args.outer_damping, acceptance_test=not args.no_acceptance_test,
                  sobolev_beta=args.sobolev_beta, actor_form=args.actor,
                  sobolev_coordinates=args.sobolev_coordinates, score_validation_games=args.score_validation_games)
    if args.score_refresh_games is not None:
        fields['score_refresh_games'] = args.score_refresh_games
    if args.actor_latent_weight is not None:
        fields['actor_latent_weight'] = args.actor_latent_weight
    if args.exp_near_zero != 'floor':
        fields['exp_near_zero'] = args.exp_near_zero
    if args.exp_near_zero_effort is not None:
        fields['exp_near_zero_effort'] = args.exp_near_zero_effort
    if args.actor_init != 'constant':
        fields['actor_init'] = args.actor_init
    if args.exp_loss != 'mixed':
        fields['exp_loss'] = args.exp_loss
    if args.monitor_law != 'nash':
        fields['monitor_law'] = args.monitor_law
    if args.sobolev_weighting != 'none':
        fields['sobolev_weighting'] = args.sobolev_weighting
    if args.sobolev_cutoff is not None:
        fields['sobolev_cutoff'] = args.sobolev_cutoff
    if args.sobolev_cutoff_power is not None:
        fields['sobolev_cutoff_power'] = args.sobolev_cutoff_power
    if args.sobolev_control_variate:
        fields['sobolev_control_variate'] = True
    if args.mixture_prune is not None:
        fields['mixture_prune'] = args.mixture_prune
    if args.ruin_penalty is not None or args.ruin_threshold is not None:
        fields.update(ruin_penalty=args.ruin_penalty, ruin_threshold=args.ruin_threshold)
    if args.costs is not None:
        fields['crra_costs'] = args.costs
    if args.risk_aversions is not None:
        fields['crra_risk_aversions'] = args.risk_aversions
    if args.reward is not None:
        fields['crra_reward'] = args.reward
    if args.block_rate is not None:
        fields['crra_block_rate'] = args.block_rate
    if args.exp_cap is not None:
        fields['exp_cap'] = args.exp_cap
    if args.initial_wealth_mean is not None or args.initial_wealth_std is not None:
        fields.update(initial_wealth_mean=args.initial_wealth_mean, initial_wealth_std=args.initial_wealth_std)
    if args.critic_form != 'additive':
        fields['critic_form'] = args.critic_form
    config = (FPConfig(model=args.model, players=args.players, **fields) if args.mode == 'formal'
              else FPConfig.smoke(args.model, args.players, **fields))
    overrides = dict(seed=args.seed)
    if args.outer_iterations is not None:
        overrides['outer_iterations'] = args.outer_iterations
    for name in ('critic_wealth_spread', 'network_wealth_spread'):        # package 20261211a
        value = getattr(args, name)
        if value is not None:
            overrides[name] = scale_spread(config) if value == 'auto' else value
    config = replace(config, **overrides)
    run_fictitious_play(config, args.output, args.mode, args.resume, args.max_seconds, args.threads,
                        workers=args.workers)


if __name__ == '__main__':
    # Run the copy imported under the package name, so that worker processes (spawn) can find
    # every function and class by that name.
    from finite_player_mining.fictitious_play import main as _package_main
    _package_main()

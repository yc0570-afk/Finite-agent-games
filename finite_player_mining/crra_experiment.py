"""Paired, resumable CRRA feedback-policy experiments (no analytic Nash labels)."""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import time

import torch

from .crra_actor import BoundedActor
from .crra_evaluation import compare_costs, common_initial_critic_check, evaluate_profile
from .model import GameConfig, MiningGame, initial_median, network_wealth
from .networks import (EffortActor, PolicyProfile, RelativeValueCritic, ScaledValueCritic, SpendingRateActor,
                       ValueCritic)
from .simulator import simulate
from .sobolev_nash import ScorePolicyEvaluator, SobolevNashConfig, profile_fingerprint
from .training import (ACTOR_LOSSES, NEAR_ZERO_RULES, PG_RULES, TARGET_RULES, TARGET_STEP_RULES, actor_targets, critic_gradient_components,
                       fit_actor, fit_critics, regression_data)


@dataclass(frozen=True)
class ExperimentConfig:
    width: int = 64
    initial_action: float = .8
    steps: int = 32
    rounds: int = 101
    critic_pretrain: int = 800
    critic_updates: int = 20
    critic_batch: int = 256
    critic_lr: float = .001
    target_paths: int = 512
    actor_updates: int = 5
    # Adam steps per actor turn in the independent probes; None = actor_updates.
    # run_crra keeps the mode default here when --actor-updates is changed, so all
    # versions face probes with the same search budget.
    probe_actor_updates: int | None = None
    actor_batch: int = 2048
    actor_lr: float = .001
    eta: float = 1.
    actor_target_max_step: float = .25
    entry_action: float = .01
    final_critic_updates: int = 80
    diagnostic_every: int = 5
    evaluation_paths: int = 24000
    evaluation_steps: tuple[int, ...] = (64, 128)
    evaluation_chunk: int = 1000
    probe_rounds: int = 31
    probe_critic_pretrain: int = 100
    critic_check_points: int = 8
    critic_check_continuations: int = 512
    fd_step: float = .01
    # Actor update rule. 'gradient_clip' is the original rule a + clip(-eta D, +-0.25);
    # 'damped_br' moves a fraction br_damping toward the frozen-critic local best
    # response (see training.damped_best_response_targets).
    actor_target_rule: str = 'gradient_clip'
    br_damping: float = .5
    br_exit_latent_margin: float = .125
    # Unilateral probes keep the original rule unless changed explicitly.
    probe_actor_target_rule: str = 'gradient_clip'
    # Fresh games per player for the in-loop Sobolev gradient-share diagnostic
    # (positive-beta arms, diagnostic rounds only); 0 disables it.
    gradient_diagnostic_games: int = 256
    # Epsilon-best-response rule for rows where every rival is inactive
    # (None keeps the original 0.01 entry test). Required by the general model.
    entry_epsilon: float | None = None
    # General model only: proposed targets satisfy u = c a / x <= this bound
    # (logged numerical safeguard, not an action cap of the game); None = off.
    max_spending_rate: float | None = None
    # Actor regression loss: 'latent' (v3, default) or 'mixed' (effort error / s^2 +
    # actor_latent_weight * latent error); see training.fit_actor. Probes always use 'latent'.
    actor_loss: str = 'latent'
    actor_latent_weight: float = .1
    actor_scale_floor: float = .05
    # Package 20261129a: None (default) or 'one_sided' (exponential actors, mixed loss): the label term of rows
    # whose effort target is <= actor_near_zero_effort becomes one-sided; see training.fit_actor.
    actor_near_zero: str | None = None
    actor_near_zero_effort: float = 1e-3
    # Final critic fit: batch (None = critic_batch) and Adam learning rate (None = keep).
    final_critic_batch: int | None = None
    final_critic_lr: float | None = None
    # After the final critic fit: polish_rounds rounds of actor-only turns against the
    # frozen critics, then polish_critic_updates more critic updates (same batch and
    # learning rate as the final fit) so the saved critics evaluate the polished policy.
    polish_rounds: int = 0
    polish_critic_updates: int = 0
    # Projected policy-gradient training rules (actor_target_rule 'pg_newton' or 'pg_fixed'):
    # step size eta (pg_newton: multiplies D / H''), trust radius pg_trust * max(a, pg_scale).
    # Unused by gradient_clip and damped_br.
    pg_step: float = .5
    pg_trust: float = .5
    pg_scale: float = .1
    # 'both': |q - a| <= trust radius; 'up': only increases are capped (exits in one turn).
    pg_trust_mode: str = 'both'

    def __post_init__(self):
        for name, value in asdict(self).items():
            if name in ('entry_epsilon', 'max_spending_rate'):
                if value is not None and (type(value) is not float or not math.isfinite(value) or value <= 0):
                    raise ValueError(f'{name} must be None or a positive finite float')
            elif name in ('actor_target_rule', 'probe_actor_target_rule'):
                if value not in TARGET_RULES:
                    raise ValueError(f'{name} must be one of {TARGET_RULES}')
            elif name == 'gradient_diagnostic_games':
                if type(value) is not int or value < 0:
                    raise ValueError('gradient_diagnostic_games must be a nonnegative integer')
            elif name == 'br_damping':
                if type(value) is not float or not math.isfinite(value) or not 0 < value <= 1:
                    raise ValueError('br_damping must be a float in (0, 1]')
            elif name == 'evaluation_steps':
                if not value or any(type(v) is not int or v < 1 for v in value):
                    raise ValueError('evaluation_steps must contain positive integers')
            elif name == 'probe_actor_updates':
                if value is not None and (type(value) is not int or value < 1):
                    raise ValueError('probe_actor_updates must be None or a positive integer')
            elif name == 'actor_loss':
                if value not in ACTOR_LOSSES:
                    raise ValueError(f'actor_loss must be one of {ACTOR_LOSSES}')
            elif name == 'actor_near_zero':
                if value not in NEAR_ZERO_RULES:
                    raise ValueError(f'actor_near_zero must be one of {NEAR_ZERO_RULES}')
            elif name == 'final_critic_batch':
                if value is not None and (type(value) is not int or value < 1):
                    raise ValueError('final_critic_batch must be None or a positive integer')
            elif name == 'final_critic_lr':
                if value is not None and (type(value) is not float or not math.isfinite(value) or value <= 0):
                    raise ValueError('final_critic_lr must be None or a positive finite float')
            elif name in ('polish_rounds', 'polish_critic_updates'):
                if type(value) is not int or value < 0:
                    raise ValueError(f'{name} must be a nonnegative integer')
            elif name == 'pg_trust_mode':
                if value not in ('both', 'up'):
                    raise ValueError("pg_trust_mode must be 'both' or 'up'")
            elif isinstance(value, float):
                if not math.isfinite(value) or value <= 0:
                    raise ValueError(f'{name} must be finite and positive')
            elif type(value) is not int or value < 1:
                raise ValueError(f'{name} must be a positive integer')
        if self.evaluation_paths < 2 or self.critic_check_continuations < 2:
            raise ValueError('Monte Carlo intervals need at least two games')

    @classmethod
    def smoke(cls):
        return cls(width=8, steps=3, rounds=2, critic_pretrain=2, critic_updates=1,
                   critic_batch=8, target_paths=8, actor_updates=1, actor_batch=16,
                   final_critic_updates=2, diagnostic_every=1, evaluation_paths=32,
                   evaluation_steps=(3, 6), evaluation_chunk=16, probe_rounds=1,
                   probe_critic_pretrain=2, critic_check_points=2,
                   critic_check_continuations=16)

    @classmethod
    def pilot(cls):
        return cls(width=32, steps=16, rounds=15, critic_pretrain=200,
                   critic_updates=10, critic_batch=64, target_paths=128,
                   actor_updates=5, actor_batch=512, final_critic_updates=40,
                   evaluation_paths=2048, evaluation_steps=(32, 64),
                   evaluation_chunk=256, probe_rounds=5, probe_critic_pretrain=50,
                   critic_check_points=4, critic_check_continuations=256)


def mode_configs(mode, beta):
    if mode not in ('smoke', 'pilot', 'formal'):
        raise ValueError('mode must be smoke, pilot, or formal')
    config = ExperimentConfig() if mode == 'formal' else getattr(ExperimentConfig, mode)()
    if mode == 'smoke':
        score = replace(SobolevNashConfig.smoke(), width=8, pretrain_updates=2,
                        refresh_updates=1, final_updates=1, batch=8, microbatch_size=16)
    elif mode == 'pilot':
        score = SobolevNashConfig(width=32, pretrain_updates=200, refresh_updates=20,
                                 final_updates=20, batch=256, microbatch_size=256)
    else:
        score = SobolevNashConfig()
    return config, replace(score, weight=beta, form='residual')


def rng(seed):
    return torch.Generator(device='cpu').manual_seed(seed)


def atomic_json(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    os.replace(temporary, path)


def atomic_checkpoint(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    torch.save(value, temporary)
    os.replace(temporary, path)


def source_hashes():
    root = Path(__file__).resolve().parents[1]
    paths = [root / 'network.py', *sorted((root / 'finite_player_mining').glob('*.py')),
             root / 'scripts' / 'run_crra.py']
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in paths if p.is_file()}


@contextmanager
def study_lock(output):
    output.parent.mkdir(parents=True, exist_ok=True)
    with open(str(output) + '.lock', 'a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError('Another process holds this study lock') from exc
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def is_general_model(game):
    """General CRRA model: no action cap, lognormal wealth, exponential drift."""
    return getattr(game.config, 'drift_scheme', 'euler') == 'exponential'


def is_uncapped(game):
    """No action cap: the general CRRA model or the general linear model."""
    return game.config.action_caps is None


def validate_general_config(config):
    if config.actor_target_rule not in TARGET_STEP_RULES or config.probe_actor_target_rule != 'damped_br':
        raise ValueError(f'The general (uncapped) model trains with one of {TARGET_STEP_RULES} '
                         'and probes with damped_br')
    if config.entry_epsilon is None:
        raise ValueError('The general model requires entry_epsilon (epsilon-best-response entry rule)')


def make_profile(game, config):
    """Capped model: bounded actors starting at initial_action. General model:
    spending-rate actors whose effort equals initial_action at the median
    initial wealth (a = u x / c with constant initial u)."""
    wealth = network_wealth(game.config)
    if is_general_model(game):
        median = initial_median(game.config)
        return PolicyProfile([
            SpendingRateActor(game.n, i, cost, config.width, cost * config.initial_action / median, wealth=wealth)
            for i, cost in enumerate(game.config.costs)])
    if is_uncapped(game):          # general linear model: wealth may be negative
        return PolicyProfile([EffortActor(game.n, i, config.width, config.initial_action, wealth=wealth)
                              for i in range(game.n)])
    return PolicyProfile([BoundedActor(game.n, config.width, config.initial_action, cap)
                          for cap in game.config.action_caps])


def make_critic(game, player, width, form='additive'):
    """ValueCritic (form 'additive', V = g + (T - t) N); package 20261208a, RelativeValueCritic (form 'relative',
    V = g (1 + (T - t) N), CARA only); package 20261209a, ScaledValueCritic (form 'scaled', V = g + s (T - t) N with
    s = g' / g'(xbar), every model)."""
    if form == 'additive':
        return ValueCritic(game, player, width, log_features=is_general_model(game))
    if form == 'relative':
        return RelativeValueCritic(game, player, width, log_features=is_general_model(game))
    if form == 'scaled':
        return ScaledValueCritic(game, player, width, log_features=is_general_model(game))
    raise ValueError("critic form must be 'additive', 'relative' or 'scaled'")


class Arm:
    """State of one arm, including independent critic/target/score RNG streams."""
    def __init__(self, game, config, score_config, seed):
        self.game, self.config, self.seed = game, config, seed
        if is_uncapped(game):
            validate_general_config(config)
        elif any(config.initial_action >= cap for cap in game.config.action_caps):
            raise ValueError('Initial actions must be strictly inside the caps')
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(500000000 + seed * 10000000000)
            self.profile = make_profile(game, config)
            self.critics = [make_critic(game, i, config.width) for i in range(game.n)]
        self.initial_hash = profile_fingerprint(
            torch.nn.ModuleList([self.profile, *self.critics]))
        self.critic_optimizers = [torch.optim.Adam(c.parameters(), lr=config.critic_lr)
                                  for c in self.critics]
        self.actor_optimizers = [torch.optim.Adam(a.parameters(), lr=config.actor_lr)
                                 for a in self.profile.actors]
        base = 10000000000 * seed
        self.streams = [dict(critic=rng(base + 1000 + 10*i),
                             targets=rng(base + 1001 + 10*i),
                             actor=rng(base + 1002 + 10*i)) for i in range(game.n)]
        self.pretrain_rng = rng(base + 2000)
        self.final_rng = rng(base + 3000)
        self.score = ScorePolicyEvaluator(game, score_config, 100000000 + base)
        self.pretrained = self.final_fitted = False
        self.final_critic_done = False
        self.next_turn = 0
        self.polish_turn = 0
        self.history = []
        self.polish_history = []
        self.phase_records = []
        self.gradient_diagnostics = []
        self.training_seconds = 0.

    def state_dict(self):
        return dict(profile=self.profile.state_dict(),
                    critics=[c.state_dict() for c in self.critics],
                    critic_optimizers=[o.state_dict() for o in self.critic_optimizers],
                    actor_optimizers=[o.state_dict() for o in self.actor_optimizers],
                    streams=[{k: r.get_state() for k, r in s.items()} for s in self.streams],
                    pretrain_rng=self.pretrain_rng.get_state(), final_rng=self.final_rng.get_state(),
                    score=self.score.state_dict(self.profile), initial_hash=self.initial_hash,
                    pretrained=self.pretrained, final_fitted=self.final_fitted,
                    final_critic_done=self.final_critic_done, polish_turn=self.polish_turn,
                    polish_history=self.polish_history,
                    next_turn=self.next_turn, history=self.history,
                    phase_records=self.phase_records,
                    gradient_diagnostics=self.gradient_diagnostics,
                    training_seconds=self.training_seconds)

    def load(self, state):
        if state['initial_hash'] != self.initial_hash:
            raise ValueError('Initial networks differ from saved checkpoint')
        self.profile.load_state_dict(state['profile'])
        for modules, key in ((self.critics, 'critics'),
                             (self.critic_optimizers, 'critic_optimizers'),
                             (self.actor_optimizers, 'actor_optimizers')):
            if len(modules) != len(state[key]):
                raise ValueError('Invalid player count in checkpoint')
            for module, saved in zip(modules, state[key]):
                module.load_state_dict(saved)
        for stream, saved in zip(self.streams, state['streams']):
            for key, generator in stream.items():
                generator.set_state(saved[key])
        self.pretrain_rng.set_state(state['pretrain_rng'])
        self.final_rng.set_state(state['final_rng'])
        self.score.load_state_dict(state['score'])
        for key in ('pretrained', 'final_fitted', 'next_turn', 'history', 'training_seconds'):
            setattr(self, key, state[key])
        # Checkpoints written before these logs existed load with empty logs.
        self.phase_records = state.get('phase_records', [])
        self.gradient_diagnostics = state.get('gradient_diagnostics', [])
        # Checkpoints from before the polish phase: the final fit was the last step.
        self.final_critic_done = state.get('final_critic_done', state['final_fitted'])
        self.polish_turn = state.get('polish_turn', 0)
        self.polish_history = state.get('polish_history', [])
        return self


def _loss_summary(losses):
    """Mean and last MSE / unweighted Sobolev term over updates, per critic."""
    if not losses:
        return None
    columns = list(zip(*losses))
    return [dict(mse_mean=sum(r['mse'] for r in rows) / len(rows), mse_last=rows[-1]['mse'],
                 sobolev_mean=sum(r['sobolev'] for r in rows) / len(rows),
                 sobolev_last=rows[-1]['sobolev'], loss_last=rows[-1]['loss'], updates=len(rows))
            for rows in columns]


def unilateral_update(game, profile, critic, critic_optimizer, actor_optimizer,
                      config, stream, score=None, target_rule=None, fit_critic=True):
    """Physical projected targets, then signed latent regression; rivals frozen.

    ``target_rule`` defaults to ``config.actor_target_rule``; probes pass
    ``config.probe_actor_target_rule`` explicitly.
    """
    rule = config.actor_target_rule if target_rule is None else target_rule
    player = critic.player
    rivals = [profile_fingerprint(a) for a in profile.actors]
    flags = [p.requires_grad for p in profile.parameters()]
    profile.requires_grad_(False)
    try:
        if not fit_critic:                       # polish turns: the critic stays frozen
            losses = None
        elif score is None:
            losses = fit_critics(game, profile, [critic], [critic_optimizer], config.critic_updates,
                                 config.critic_batch, config.steps, stream['critic'],
                                 return_components=True)
        else:
            losses = score.fit(game, profile, [critic], [critic_optimizer], config.critic_updates,
                               config.critic_batch, config.steps, stream['critic'],
                               phase=f'player_{player+1}', return_components=True)
        paths = simulate(game, profile, config.target_paths, config.steps, stream['targets'])
        data = actor_targets(game, profile, critic, paths, config.eta,
                             actor_kind='projected_latent',
                             actor_target_max_step=config.actor_target_max_step,
                             entry_action=config.entry_action, target_rule=rule,
                             br_damping=config.br_damping,
                             br_exit_latent_margin=config.br_exit_latent_margin,
                             entry_epsilon=config.entry_epsilon,
                             max_spending_rate=config.max_spending_rate,
                             pg_step=config.pg_step, pg_trust=config.pg_trust, pg_scale=config.pg_scale,
                             pg_trust_mode=config.pg_trust_mode)
        if config.actor_loss == 'latent':
            result = fit_actor(profile.actors[player], actor_optimizer, data,
                               config.actor_updates, config.actor_batch, stream['actor'])
        else:
            near_zero = ({} if config.actor_near_zero is None else
                         dict(near_zero=config.actor_near_zero, near_zero_effort=config.actor_near_zero_effort))
            result = fit_actor(profile.actors[player], actor_optimizer, data,
                               config.actor_updates, config.actor_batch, stream['actor'],
                               loss_kind=config.actor_loss, latent_weight=config.actor_latent_weight,
                               scale_floor=config.actor_scale_floor, **near_zero)
    finally:
        for parameter, flag in zip(profile.parameters(), flags):
            parameter.requires_grad_(flag)
    if any(profile_fingerprint(a) != rivals[i] for i, a in enumerate(profile.actors) if i != player):
        raise AssertionError('A rival actor changed during a unilateral turn')
    result['actor_target_rule'] = rule
    result['critic_losses'] = None if losses is None else _loss_summary(losses)[0]
    return result


def sobolev_gradient_diagnostic(arm, round_number):
    """Relative size of beta * grad S versus grad MSE for every critic.

    Uses fresh games from a dedicated generator, so training streams, actor and
    critic parameters and optimizer states are untouched. The score is the
    last refreshed one (fitted before the final player's actor update).
    """
    game, config = arm.game, arm.config
    beta = arm.score.config.weight
    generator = rng(800000000 + arm.seed * 10000000000 + round_number)
    rows = []
    with torch.no_grad():
        paths = simulate(game, arm.profile, config.gradient_diagnostic_games, config.steps, generator)
    t, x, targets = regression_data(paths)
    for i, critic in enumerate(arm.critics):
        g = critic_gradient_components(critic, t, x, targets[:, i:i + 1], arm.score.score,
                                       sobolev_form=arm.score.config.form,
                                       microbatch_size=arm.score.config.microbatch_size)
        share = (beta * g['grad_sobolev_norm'] / g['grad_mse_norm']
                 if g['grad_mse_norm'] > 0 else None)
        rows.append(dict(player=i + 1, beta=beta, beta_times_sobolev_over_mse_gradient=share, **g))
    return dict(round=round_number, games=config.gradient_diagnostic_games, players=rows)


def save_arm(arm, folder):
    atomic_checkpoint(folder / 'checkpoint.pt', arm.state_dict())
    atomic_json(folder / 'progress.json', dict(
        completed_rounds=arm.next_turn // arm.game.n,
        completed_turns=arm.next_turn, target_rounds=arm.config.rounds,
        polish_turns=arm.polish_turn, final_critic_done=arm.final_critic_done,
        pretrained=arm.pretrained, final_fitted=arm.final_fitted,
        training_seconds=arm.training_seconds, score_updates=arm.score.updates_completed,
        score_paths=arm.score.actual_paths, initial_network_hash=arm.initial_hash))


def train_arm(arm, folder, deadline):
    config, game = arm.config, arm.game
    if not arm.pretrained:
        if time.monotonic() >= deadline:
            return False
        started = time.perf_counter()
        print(f'Pretraining {config.critic_pretrain} critic updates; '
              f'beta={arm.score.config.weight:g}', flush=True)
        losses = arm.score.fit(game, arm.profile, arm.critics, arm.critic_optimizers,
                               config.critic_pretrain, config.critic_batch, config.steps,
                               arm.pretrain_rng, phase='pretrain',
                               score_updates=arm.score.config.pretrain_updates,
                               return_components=True)
        arm.phase_records.append(dict(phase='pretrain', critics=_loss_summary(losses)))
        arm.pretrained = True
        arm.training_seconds += time.perf_counter() - started
        save_arm(arm, folder)
    while arm.next_turn < config.rounds * game.n:
        if time.monotonic() >= deadline:
            return False
        i = arm.next_turn % game.n
        started = time.perf_counter()
        result = unilateral_update(game, arm.profile, arm.critics[i], arm.critic_optimizers[i],
                                   arm.actor_optimizers[i], config, arm.streams[i], arm.score)
        arm.training_seconds += time.perf_counter() - started
        arm.next_turn += 1
        result.update(completed_turn=arm.next_turn, player=i+1)
        arm.history.append(result)
        if arm.next_turn % game.n == 0:
            round_number = arm.next_turn // game.n
            if round_number == 1 or round_number % config.diagnostic_every == 0 or round_number == config.rounds:
                if (arm.score.config.weight > 0 and config.gradient_diagnostic_games > 0
                        and not any(r['round'] == round_number for r in arm.gradient_diagnostics)):
                    arm.gradient_diagnostics.append(sobolev_gradient_diagnostic(arm, round_number))
                with torch.no_grad():
                    x = game.sample_initial(128, rng(700000000 + arm.seed*10000000000))
                    actions = arm.profile(x.new_zeros((len(x), 1)), x)
                print(f'CRRA beta={arm.score.config.weight:g} round {round_number}/{config.rounds}; '
                      f't=0 mean actions {actions.mean(0).tolist()}', flush=True)
        save_arm(arm, folder)
    if arm.final_fitted:
        return True
    final_batch = config.critic_batch if config.final_critic_batch is None else config.final_critic_batch
    if not arm.final_critic_done:
        if time.monotonic() >= deadline:
            return False
        started = time.perf_counter()
        if config.final_critic_lr is not None:
            for optimizer in arm.critic_optimizers:
                for group in optimizer.param_groups:
                    group['lr'] = config.final_critic_lr
        losses = arm.score.fit(game, arm.profile, arm.critics, arm.critic_optimizers,
                               config.final_critic_updates, final_batch, config.steps,
                               arm.final_rng, phase='final',
                               score_updates=arm.score.config.final_updates,
                               return_components=True)
        arm.phase_records.append(dict(phase='final', critics=_loss_summary(losses)))
        arm.final_critic_done = True
        if config.polish_rounds == 0:
            arm.final_fitted = True
        arm.training_seconds += time.perf_counter() - started
        save_arm(arm, folder)
    while arm.polish_turn < config.polish_rounds * game.n:
        if time.monotonic() >= deadline:
            return False
        i = arm.polish_turn % game.n
        started = time.perf_counter()
        result = unilateral_update(game, arm.profile, arm.critics[i], arm.critic_optimizers[i],
                                   arm.actor_optimizers[i], config, arm.streams[i], arm.score,
                                   fit_critic=False)
        arm.training_seconds += time.perf_counter() - started
        arm.polish_turn += 1
        result.update(completed_polish_turn=arm.polish_turn, player=i+1)
        arm.polish_history.append(result)
        if arm.polish_turn % game.n == 0:
            with torch.no_grad():
                x = game.sample_initial(128, rng(700000000 + arm.seed*10000000000))
                actions = arm.profile(x.new_zeros((len(x), 1)), x)
            print(f'CRRA beta={arm.score.config.weight:g} polish round {arm.polish_turn // game.n}/'
                  f'{config.polish_rounds}; t=0 mean actions {actions.mean(0).tolist()}', flush=True)
        save_arm(arm, folder)
    if not arm.final_fitted:
        if time.monotonic() >= deadline:
            return False
        started = time.perf_counter()
        if config.polish_critic_updates > 0:
            losses = arm.score.fit(game, arm.profile, arm.critics, arm.critic_optimizers,
                                   config.polish_critic_updates, final_batch, config.steps,
                                   arm.final_rng, phase='final_after_polish',
                                   score_updates=arm.score.config.final_updates,
                                   return_components=True)
            arm.phase_records.append(dict(phase='final_after_polish', critics=_loss_summary(losses)))
        arm.final_fitted = True
        arm.training_seconds += time.perf_counter() - started
        save_arm(arm, folder)
    return True


def run_probe(arm, player, path, deadline):
    """Same value-only search in both arms, reset critic and Adam, final candidate only."""
    config, game = arm.config, arm.game
    base = 900000000 + arm.seed * 10000000000 + player * 10000
    source_hash = profile_fingerprint(arm.profile)
    candidate = deepcopy(arm.profile)
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(base)
        critic = make_critic(game, player, config.width)
    critic_hash = profile_fingerprint(critic)
    critic_optimizer = torch.optim.Adam(critic.parameters(), lr=config.critic_lr)
    actor_optimizer = torch.optim.Adam(candidate.actors[player].parameters(), lr=config.actor_lr)
    stream = dict(critic=rng(base+1), targets=rng(base+2), actor=rng(base+3))
    round_number, pretrained, seconds = 0, False, 0.
    if path.exists():
        saved = torch.load(path, map_location='cpu', weights_only=True)
        if saved['source_hash'] != source_hash or saved['critic_initial_hash'] != critic_hash:
            raise ValueError('Probe checkpoint belongs to another source or initialization')
        candidate.load_state_dict(saved['profile'])
        critic.load_state_dict(saved['critic'])
        critic_optimizer.load_state_dict(saved['critic_optimizer'])
        actor_optimizer.load_state_dict(saved['actor_optimizer'])
        for key, generator in stream.items():
            generator.set_state(saved['streams'][key])
        round_number, pretrained, seconds = saved['round'], saved['pretrained'], saved['seconds']
    rival_hashes = [profile_fingerprint(a) for a in arm.profile.actors]

    def save():
        atomic_checkpoint(path, dict(source_hash=source_hash, critic_initial_hash=critic_hash,
            profile=candidate.state_dict(), critic=critic.state_dict(),
            critic_optimizer=critic_optimizer.state_dict(), actor_optimizer=actor_optimizer.state_dict(),
            streams={k: v.get_state() for k, v in stream.items()},
            round=round_number, pretrained=pretrained, seconds=seconds))

    if not pretrained:
        if time.monotonic() >= deadline:
            return None
        started = time.perf_counter()
        fit_critics(game, candidate, [critic], [critic_optimizer], config.probe_critic_pretrain,
                    config.critic_batch, config.steps, stream['critic'])
        seconds += time.perf_counter() - started
        pretrained = True
        save()
    while round_number < config.probe_rounds:
        if time.monotonic() >= deadline:
            return None
        started = time.perf_counter()
        probe_config = (config if config.probe_actor_updates is None
                        else replace(config, actor_updates=config.probe_actor_updates))
        if probe_config.actor_loss != 'latent':     # probes keep the v3 search
            probe_config = replace(probe_config, actor_loss='latent')
        unilateral_update(game, candidate, critic, critic_optimizer, actor_optimizer,
                          probe_config, stream, score=None, target_rule=config.probe_actor_target_rule)
        seconds += time.perf_counter() - started
        round_number += 1
        save()
    if profile_fingerprint(arm.profile) != source_hash or any(
            profile_fingerprint(a) != rival_hashes[i]
            for i, a in enumerate(candidate.actors) if i != player):
        raise AssertionError('Probe changed its source or a rival policy')
    evaluations = [compare_costs(game, arm.profile, candidate, config.evaluation_paths,
                    steps, config.evaluation_chunk, base+1000)
                   for steps in config.evaluation_steps]
    return dict(player=player+1, rounds=round_number, training_seconds=seconds,
                critic_initial_hash=critic_hash, rival_unchanged=True, source_unchanged=True,
                fed_back=False, protocol='common_value_only_reset_critic_and_optimizers',
                actor_target_rule=config.probe_actor_target_rule,
                evaluations=[dict(steps=e['steps'], **e['players'][player]) for e in evaluations])


def summarize_actor_updates(history):
    """Means over all recorded player turns of the actor-update diagnostics."""
    if not history:
        return {}
    keys = sorted({k for row in history for k, v in row.items()
                   if (k.endswith('_fraction') or k in ('target_rmse', 'latent_target_rmse',
                       'hamiltonian_cost_change', 'target_hamiltonian_cost_change'))
                   and isinstance(v, (int, float)) and not isinstance(v, bool)})
    summary = {}
    for key in keys:
        values = [row[key] for row in history if isinstance(row.get(key), (int, float))]
        summary[key] = dict(mean=sum(values) / len(values), max=max(values), turns=len(values))
    for key in ('target_hamiltonian_max_increase', 'fitted_hamiltonian_max_increase'):
        values = [row[key] for row in history if isinstance(row.get(key), (int, float))]
        if values:
            summary[key] = dict(max=max(values), turns=len(values))
    rules = sorted({row.get('actor_target_rule', 'gradient_clip') for row in history})
    summary['actor_target_rules'] = rules
    return summary


def _fmt(stat):
    lo, hi = stat['ci95']
    return f"{stat['mean']:.6g} [{lo:.6g}, {hi:.6g}]"


def write_summary(report, output):
    training = report['identity']['training']
    lines = ['# CRRA: value-only versus residual Sobolev', '',
             f"Mode: **{report['mode']}**; beta={report['beta']:g}; arms={report.get('arms')}; status={report['status']}.", '',
             f"Actor target rule (training): **{training.get('actor_target_rule', 'gradient_clip')}**"
             + (f" with br_damping={training['br_damping']:g}, br_exit_latent_margin={training['br_exit_latent_margin']:g}"
                if training.get('actor_target_rule') == 'damped_br' else
                (f" (projected policy gradient: step {training['pg_step']:g}"
                 + (" x D / H''" if training.get('actor_target_rule') == 'pg_newton' else ' x D')
                 + f", trust radius {training['pg_trust']:g} x max(a, {training['pg_scale']:g})"
                 + (' on increases only' if training.get('pg_trust_mode', 'both') == 'up' else '') + ", "
                 f"br_exit_latent_margin={training['br_exit_latent_margin']:g})")
                if training.get('actor_target_rule') in PG_RULES else
                f" with eta={training['eta']:g}, step clip={training['actor_target_max_step']:g}")
             + f"; probe rule: **{training.get('probe_actor_target_rule', 'gradient_clip')}**.", '',
             f"Actor loss: **{training.get('actor_loss', 'latent')}**"
             + (f" (effort error / s^2 + {training['actor_latent_weight']:g} x latent error, s floor "
                f"{training['actor_scale_floor']:g}; probes use the latent loss)"
                if training.get('actor_loss') == 'mixed' else '')
             + f"; actor Adam steps per turn {training.get('actor_updates')}"
             + f"; final critic fit {training.get('final_critic_updates')} updates, batch "
             + f"{training.get('final_critic_batch') or training.get('critic_batch')}, lr "
             + f"{training.get('final_critic_lr') or 'unchanged'}"
             + (f"; then {training['polish_rounds']} actor-only polish rounds against the frozen critics and "
                f"{training.get('polish_critic_updates', 0)} more critic updates"
                if training.get('polish_rounds') else '') + '.', '',
             'Smoke checks execution only; pilot results are exploratory.', '',
             ('General CRRA model: no action cap, lognormal initial wealth without budget shift, '
              'spending-rate actors with exponential (never-negative) wealth drift, epsilon-entry rule '
              f"(epsilon={training.get('entry_epsilon')}, target spending-rate safeguard={training.get('max_spending_rate')}). "
              'No numerical Nash reference exists for this model yet.'
              if report['identity']['game'].get('drift_scheme') == 'exponential' else
              ('General linear (risk-neutral) model: g(x) = -x, no action cap, Gaussian initial wealth '
               'without budget shift (negative wealth allowed), Euler drift, uncapped effort actors, '
               f"epsilon-entry rule (epsilon={training.get('entry_epsilon')}). The analytic Nash is the constant "
               'Tullock profile; compare with scripts/linear_general_compare.py.'
               if report['identity']['game'].get('terminal_cost_kind') == 'linear' else
               'This is a capped, positive-wealth CRRA model. No exact feedback Nash reference is supplied.')), '',
             '| Seed | Arm | Player | Expected terminal cost (95% MC interval) | Mean action | Zero fraction | Cap fraction |',
             '|---:|---|---:|---|---:|---:|---:|']
    for row in report['seeds']:
        for name, data in row['arms'].items():
            for p in data['evaluations'][-1]['players']:
                a = p['action']
                lines.append(f"| {row['seed']} | {name} | {p['player']} | {_fmt(p['cost'])} | "
                             f"{a['mean']:.5g} | {a['zero_fraction']:.3%} | "
                             f"{'—' if a['cap_fraction'] is None else format(a['cap_fraction'], '.3%')} |")
    lines += ['', '## Matched joint-profile cost comparison', '',
              'Candidate is Sobolev; baseline is value-only. Negative differences favor Sobolev for that player. Both full profiles change; this does not rank distance to Nash.', '',
              '| Seed | Steps | Player | Sobolev minus value-only cost (95% MC interval) |',
              '|---:|---:|---:|---|']
    for row in report['seeds']:
        for e in row['paired_costs']:
            for p in e['players']:
                lines.append(f"| {row['seed']} | {e['steps']} | {p['player']} | {_fmt(p['candidate_minus_baseline'])} |")
    lines += ['', '## Independent unilateral probes', '',
              'All probes use the same value-only search budget with fresh critics and Adam states. Final candidates are evaluated on held-out paired games; negative cost differences indicate a candidate improvement. These are finite-budget searches, not exact exploitability.', '',
              '| Seed | Arm | Player | Steps | Probe minus saved-policy cost (95% MC interval) |',
              '|---:|---|---:|---:|---|']
    for row in report['seeds']:
        for name, data in row['arms'].items():
            for probe in data['probes']:
                for e in probe['evaluations']:
                    lines.append(f"| {row['seed']} | {name} | {probe['player']} | {e['steps']} | {_fmt(e['candidate_minus_baseline'])} |")
    lines += ['', '## Critic checks at common initial states', '',
              'Each arm is compared to independent conditional simulations under its own frozen profile, at the same t=0 states. References contain MC error; gradient references also contain finite-difference and time-discretization bias. These are not exact RMSEs.', '',
              '| Seed | Arm | Player | Value RMSE to MC mean | Full spatial gradient RMSE to FD mean |',
              '|---:|---|---:|---:|---:|']
    for row in report['seeds']:
        for name, data in row['critic_check']['arms'].items():
            for p in data['players']:
                lines.append(f"| {row['seed']} | {name} | {p['player']} | {p['value_rmse_to_mc_mean']:.6g} | {p['full_gradient_rmse_to_fd_mean']:.6g} |")
    actor_rows = [(row['seed'], name, data.get('actor_update_diagnostics', {}))
                  for row in report['seeds'] for name, data in row['arms'].items()]
    rate_bound = any('br_current_rate_above_bound_fraction' in d for _, _, d in actor_rows)
    lines += ['', '## Actor-update diagnostics (means over all player turns)', '',
              'Fractions are of target-table rows. br_* rows exist only for damped_br. A Hamiltonian increase is '
              'measured on the frozen-critic local cost. Under damped_br the target cost can rise on lone exits '
              '(by at most epsilon) or on rows forced down to the spending-rate safeguard, including protected '
              'p<=0 rows. Current rate above bound does not imply that the target equals the bound. '
              'Fitted cost can also rise on other rows because finite actor regression need not reach its target.', '',
              '| Seed | Arm | Step-clipped | Target exits | BR protected (p<=0) | BR sole active | BR cap / rate-bound region | '
              + ('Current rate above bound | ' if rate_bound else '')
              + 'Target H increase | Fitted H increase | Target RMSE |',
              '|---:|---|---:|---:|---:|---:|---:|' + ('---:|' if rate_bound else '') + '---:|---:|---:|']
    for seed, name, d in actor_rows:
        def m(key):
            return f"{d[key]['mean']:.4g}" if key in d else '—'
        lines.append(f"| {seed} | {name} | {m('target_step_clipped_fraction')} | {m('target_exit_fraction')} | "
                     f"{m('br_nonpositive_gradient_fraction')} | {m('br_sole_active_fraction')} | "
                     f"{m('br_cap_region_fraction') if 'br_cap_region_fraction' in d else m('br_rate_bound_region_fraction')} | "
                     + (f"{m('br_current_rate_above_bound_fraction')} | " if rate_bound else '')
                     + f"{m('target_hamiltonian_increase_fraction')} | {m('fitted_hamiltonian_increase_fraction')} | {m('target_rmse')} |")
    epsilon_rows = [(row['seed'], name, data.get('actor_update_diagnostics', {}))
                    for row in report['seeds'] for name, data in row['arms'].items()]
    if any('br_entry_declined_fraction' in d for _, _, d in epsilon_rows):
        lines += ['', '## Epsilon-entry rule (rows where every rival is inactive; means over turns)', '',
                  '| Seed | Arm | All-zero rows | Entered (delta=eps/p) | Declined (prize <= eps) | Sole active | Lone kept (0<a<=delta) | Lone moving to delta | Lone exit |',
                  '|---:|---|---:|---:|---:|---:|---:|---:|---:|']
        for seed, name, d in epsilon_rows:
            def m(key):
                return f"{d[key]['mean']:.4g}" if key in d else '—'
            lines.append(f"| {seed} | {name} | {m('zero_total_fallback_fraction')} | {m('br_entry_fraction')} | "
                         f"{m('br_entry_declined_fraction')} | {m('br_sole_active_fraction')} | "
                         f"{m('br_lone_within_epsilon_fraction')} | {m('br_lone_moving_to_epsilon_fraction')} | {m('br_lone_exit_fraction')} |")
    lines += ['', '## Sobolev gradient share (positive-beta arms)', '',
              'beta * |grad S| / |grad MSE| on fresh games at the last diagnostic round, with the cosine between the two gradients. Values far below 1 mean the Sobolev term barely changes critic updates.', '',
              '| Seed | Arm | Round | Player | Share | Cosine |', '|---:|---|---:|---:|---:|---:|']
    for row in report['seeds']:
        for name, data in row['arms'].items():
            diagnostics = data.get('sobolev_gradient_diagnostics') or []
            if diagnostics:
                last = diagnostics[-1]
                for p in last['players']:
                    share = p['beta_times_sobolev_over_mse_gradient']
                    cosine = p['cosine']
                    lines.append(f"| {row['seed']} | {name} | {last['round']} | {p['player']} | "
                                 f"{'—' if share is None else f'{share:.4g}'} | {'—' if cosine is None else f'{cosine:.3f}'} |")
    lines += ['', '## Computation', '',
              '| Seed | Arm | Training seconds | Extra score updates | Extra score trajectories |',
              '|---:|---|---:|---:|---:|']
    for row in report['seeds']:
        for name, data in row['arms'].items():
            lines.append(f"| {row['seed']} | {name} | {data['training_seconds']:.2f} | {data['score_updates']} | {data['score_paths']} |")
    lines += ['', '- Equal actor/critic budgets and paired seeds; Sobolev uses additional simulation and compute. This is not an equal-time comparison.',
              '- Predictive return MSE is available in report.json; its policy-dependent conditional variance prevents using it alone to rank value accuracy.',
              '- Intervals quantify simulation sampling uncertainty, not training-seed variation, solver bias, or unsuccessful probe search.',
              '- Smoothness and score integration-by-parts boundary conditions along feedback laws remain assumptions.',
              '- Full configuration, source hashes, per-point MC standard errors, history and checkpoints are saved beside this file.', '']
    (output / 'summary.md').write_text('\n'.join(lines))


ARMS = ('value_only', 'sobolev')


def run_comparison(output, *, mode='smoke', seeds=(0,), beta=.025, resume=False,
                   max_seconds=None, config=None, score_config=None, arms=ARMS, game_config=None):
    """Paired value-only/Sobolev study. ``arms=('value_only',)`` trains only the
    baseline arm (for actor-rule pilots); paired costs then are not computed."""
    if not math.isfinite(beta) or beta <= 0:
        raise ValueError('Choose a positive beta; the paired baseline already uses beta=0')
    arms = tuple(arms)
    if arms not in (ARMS, ('value_only',), ('sobolev',)):
        raise ValueError(f'arms must be {ARMS}, (\'value_only\',) or (\'sobolev\',)')
    seeds = tuple(seeds)
    if not seeds or len(set(seeds)) != len(seeds) or any(type(s) is not int or not 0 <= s < 100000 for s in seeds):
        raise ValueError('seeds must be distinct integers in [0,100000)')
    if max_seconds is not None and (not math.isfinite(max_seconds) or max_seconds <= 0):
        raise ValueError('max_seconds must be positive')
    default_config, default_score = mode_configs(mode, beta)
    config = config or default_config
    score_config = score_config or default_score
    if score_config.weight != beta:
        raise ValueError('score configuration beta differs from study beta')
    if score_config.form != 'residual':
        raise ValueError('This CRRA comparison uses residual Sobolev form')
    game = MiningGame(GameConfig.four_player_crra() if game_config is None else game_config)
    if is_uncapped(game):
        validate_general_config(config)
    identity = json.loads(json.dumps(dict(version=1, mode=mode, seeds=seeds, beta=beta,
        arms=list(arms),
        game=asdict(game.config), training=asdict(config), score=asdict(score_config),
        source_hashes=source_hashes(), runtime=dict(torch=str(torch.__version__),
        python=platform.python_version(), threads=torch.get_num_threads(),
        interop_threads=torch.get_num_interop_threads(), machine=platform.machine()))))
    output = Path(output).expanduser().resolve()
    deadline = float('inf') if max_seconds is None else time.monotonic() + max_seconds
    with study_lock(output):
        state_file = output / 'study.json'
        if resume:
            if not state_file.is_file():
                raise ValueError('No CRRA study to resume')
            if json.loads(state_file.read_text())['identity'] != identity:
                raise ValueError('Resume requires identical configuration, code and runtime; use a new directory')
        else:
            if output.exists() and any(output.iterdir()):
                raise ValueError('A new CRRA study requires an empty directory')
            output.mkdir(parents=True, exist_ok=True)
            atomic_json(state_file, dict(identity=identity, status='training'))
        atomic_json(state_file, dict(identity=identity, status='training'))
        try:
            report = dict(status='training', mode=mode, beta=beta, arms=list(arms), seeds=[],
                          identity=identity)

            def paused():
                atomic_json(state_file, dict(identity=identity, status='paused'))
                return dict(status='paused', output=str(output))

            for seed in seeds:
                trained = {}
                seed_report = dict(seed=seed, arms={})
                for name, weight in (('value_only', 0.), ('sobolev', beta)):
                    if name not in arms:
                        continue
                    folder = output / f'seed{seed}' / name
                    folder.mkdir(parents=True, exist_ok=True)
                    arm = Arm(game, config, replace(score_config, weight=weight), seed)
                    if (folder / 'checkpoint.pt').exists():
                        arm.load(torch.load(folder / 'checkpoint.pt', map_location='cpu', weights_only=True))
                    print(f'CRRA seed={seed} arm={name}', flush=True)
                    if not train_arm(arm, folder, deadline):
                        return paused()
                    trained[name] = arm
                    result_file = folder / 'evaluation.json'
                    if result_file.exists():
                        result = json.loads(result_file.read_text())
                    else:
                        if time.monotonic() >= deadline:
                            return paused()
                        started = time.perf_counter()
                        evaluations = [evaluate_profile(game, arm.profile, arm.critics,
                            config.evaluation_paths, steps, config.evaluation_chunk,
                            200000000 + seed*10000000000) for steps in config.evaluation_steps]
                        result = dict(evaluations=evaluations, evaluation_seconds=time.perf_counter()-started)
                        atomic_json(result_file, result)
                    probes = []
                    for player in range(game.n):
                        probe_file = folder / f'probe{player+1}.json'
                        if probe_file.exists():
                            probe = json.loads(probe_file.read_text())
                        else:
                            print(f'Independent probe: seed={seed} arm={name} player={player+1}', flush=True)
                            probe = run_probe(arm, player, folder / f'probe{player+1}.pt', deadline)
                            if probe is None:
                                return paused()
                            atomic_json(probe_file, probe)
                        probes.append(probe)
                    seed_report['arms'][name] = dict(**result, probes=probes,
                        initial_network_hash=arm.initial_hash, training_seconds=arm.training_seconds,
                        score_updates=arm.score.updates_completed, score_paths=arm.score.actual_paths,
                        actor_update_diagnostics=summarize_actor_updates(arm.history),
                        **({'polish_update_diagnostics': summarize_actor_updates(arm.polish_history)}
                           if arm.polish_history else {}),
                        critic_phase_losses=arm.phase_records,
                        sobolev_gradient_diagnostics=arm.gradient_diagnostics)
                seed_report['paired_costs'] = []
                if len(trained) == 2:
                    if trained['value_only'].initial_hash != trained['sobolev'].initial_hash:
                        raise AssertionError('Paired arms must start from identical actors and critics')
                    paired_path = output / f'seed{seed}' / 'paired_costs.json'
                    if not paired_path.exists():
                        if time.monotonic() >= deadline:
                            return paused()
                        atomic_json(paired_path, [compare_costs(game, trained['value_only'].profile,
                            trained['sobolev'].profile, config.evaluation_paths, steps,
                            config.evaluation_chunk, 300000000 + seed*10000000000)
                            for steps in config.evaluation_steps])
                    seed_report['paired_costs'] = json.loads(paired_path.read_text())
                check_path = output / f'seed{seed}' / 'critic_check.json'
                if not check_path.exists():
                    if time.monotonic() >= deadline:
                        return paused()
                    atomic_json(check_path, common_initial_critic_check(game,
                        {name: arm.profile for name, arm in trained.items()},
                        {name: arm.critics for name, arm in trained.items()},
                        config.critic_check_points, config.critic_check_continuations,
                        max(config.evaluation_steps), 400000000 + seed*10000000000, config.fd_step))
                seed_report['critic_check'] = json.loads(check_path.read_text())
                report['seeds'].append(seed_report)
            report['status'] = 'complete'
            atomic_json(output / 'report.json', report)
            write_summary(report, output)
            atomic_json(state_file, dict(identity=identity, status='complete'))
            return report
        except Exception as error:
            atomic_json(state_file, dict(identity=identity, status='failed',
                        error=f'{type(error).__name__}: {error}'))
            raise

"""On-policy score fitting for sequential Sobolev actor--critic learning.

One time-conditioned joint score is warm-started whenever a policy profile is
evaluated. Each score update uses fresh games and one uniform nonterminal time
per game. The score is then frozen while the selected value critics are fitted.
No constant-policy density formula or analytical derivative labels enter here.
"""

from copy import deepcopy
from dataclasses import asdict, dataclass, fields
import hashlib
import json
import math
import time

import torch

from .simulator import simulate
from .sobolev import LogScoreNetwork, ScoreNetwork, score_matching_loss
from .training import fit_critics


def _same_game_config(saved, config):
    """Compare a saved game config, filling fields added later with their defaults."""
    if not isinstance(saved, dict):
        return False
    current = asdict(config)
    defaults = {f.name: f.default for f in fields(type(config))}
    if set(saved) - set(current):
        return False
    return all(saved.get(key, defaults[key]) == value for key, value in current.items())


def _integer(value, name, *, minimum=1):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        qualifier = 'nonnegative' if minimum == 0 else 'positive'
        raise ValueError(f'{name} must be a {qualifier} integer')


@dataclass(frozen=True)
class SobolevNashConfig:
    """Declared score budget and critic penalty; beta is ``weight``."""

    weight: float = .025
    form: str = 'residual'
    width: int = 64
    lr: float = .001
    pretrain_updates: int = 5000
    refresh_updates: int = 100
    final_updates: int = 100
    batch: int = 1024
    microbatch_size: int = 512

    def __post_init__(self):
        if not math.isfinite(self.weight) or self.weight < 0:
            raise ValueError('weight must be finite and nonnegative')
        if self.form not in ('raw', 'residual'):
            raise ValueError('form must be raw or residual')
        if not math.isfinite(self.lr) or self.lr <= 0:
            raise ValueError('lr must be finite and positive')
        for name in ('width', 'pretrain_updates', 'refresh_updates',
                     'final_updates', 'batch', 'microbatch_size'):
            _integer(getattr(self, name), name)

    @classmethod
    def smoke(cls):
        """An implementation check, not an accuracy experiment."""
        return cls(width=16, pretrain_updates=4, refresh_updates=2,
                   final_updates=2, batch=16, microbatch_size=32)


def profile_fingerprint(profile):
    """Hash policy tensors, actor types, and non-tensor action scales.

    Evaluation/training mode and requires-grad flags do not affect this hash.
    It identifies the profile that generated score data, not score accuracy.
    ProjectedLatentActor's cube-root initial action is a registered buffer and
    is included with the state tensors below; factory-selected types are part
    of module metadata, so different action maps cannot share a fingerprint.
    """
    digest = hashlib.sha256()
    for name, module in profile.named_modules():
        metadata = [name, type(module).__module__, type(module).__qualname__]
        # ExponentialActor's initial scale is deliberately not a tensor buffer.
        metadata += [(key, getattr(module, key)) for key in ('n', 'log_initial_action')
                     if hasattr(module, key)]
        digest.update(json.dumps(metadata, sort_keys=True).encode())
    for name, value in sorted(profile.state_dict().items()):
        digest.update(name.encode())
        if not isinstance(value, torch.Tensor):
            digest.update(json.dumps(value, sort_keys=True).encode())
            continue
        value = value.detach().cpu().contiguous()
        digest.update(str((value.dtype, tuple(value.shape))).encode())
        digest.update(value.numpy().tobytes())
    return digest.hexdigest()


class ScorePolicyEvaluator:
    """Persistent score/Adam state with score data independent of critic data."""

    def __init__(self, game, config, seed, *, device='cpu'):
        if not isinstance(config, SobolevNashConfig):
            raise TypeError('config must be a SobolevNashConfig')
        _integer(seed, 'seed', minimum=0)
        if config.weight > 0 and game.config.initial_std <= 0:
            raise ValueError('positive Sobolev weight requires positive initial_std')
        self.game = game
        self.config = config
        self.seed = seed
        self.device = torch.device(device)
        self.score = self.optimizer = None
        self.data_rng = self.sampling_rng = None
        self.updates_completed = self.actual_paths = self.actual_pairs = 0
        self.history = []
        self.score_profile_fingerprint = None
        if config.weight > 0:
            # Score construction cannot advance the baseline actor/critic RNG.
            with torch.random.fork_rng(devices=[]), torch.device('cpu'):
                torch.random.default_generator.manual_seed(self._stream_seed(seed, 101))
                # The general CRRA model (exponential drift, wealth > 0) learns
                # its score in log-wealth coordinates; the capped model is unchanged.
                network = (LogScoreNetwork if getattr(game.config, 'drift_scheme', 'euler')
                           == 'exponential' else ScoreNetwork)
                self.score = network(game.n, config.width)
            self.score.to(self.device)
            self.optimizer = torch.optim.Adam(self.score.parameters(), lr=config.lr)
            self._reset_rng(seed)
            self._freeze_score()

    @staticmethod
    def _stream_seed(seed, offset):
        return (seed + offset) % (2 ** 63 - 1)

    def _reset_rng(self, seed):
        self.data_rng = torch.Generator(device=self.device).manual_seed(
            self._stream_seed(seed, 1100003))
        self.sampling_rng = torch.Generator(device=self.device).manual_seed(
            self._stream_seed(seed, 2200003))

    def _freeze_score(self):
        if self.score is not None:
            self.optimizer.zero_grad(set_to_none=True)
            self.score.eval().requires_grad_(False)

    def _refresh(self, game, profile, steps, updates, phase, fingerprint):
        started = time.perf_counter()
        first_loss = last_loss = None
        time_counts = torch.zeros(steps, dtype=torch.int64, device=self.device)
        before_updates = self.updates_completed
        if updates == 0 and self.score_profile_fingerprint != fingerprint:
            raise ValueError('cannot reuse a score before fitting it to this policy profile')
        if updates > 0:
            # A failed partial refresh must not retain the old provenance tag.
            self.score_profile_fingerprint = None
        self.score.train().requires_grad_(True)
        try:
            for _ in range(updates):
                paths = simulate(game, profile, self.config.batch, steps, self.data_rng)
                indices = torch.randint(steps, (self.config.batch,),
                                        generator=self.sampling_rng, device=self.device)
                times = paths.times[indices, None].detach()
                states = paths.states[indices, torch.arange(
                    self.config.batch, device=self.device)].detach()
                self.optimizer.zero_grad(set_to_none=True)
                loss = (self.score.matching_loss(times, states)
                        if hasattr(self.score, 'matching_loss')
                        else score_matching_loss(self.score, times, states))
                if not torch.isfinite(loss):
                    raise FloatingPointError('nonfinite score-matching loss')
                loss.backward()
                if any(p.grad is not None and not torch.isfinite(p.grad).all()
                       for p in self.score.parameters()):
                    raise FloatingPointError('nonfinite score-matching gradient')
                self.optimizer.step()
                if any(not torch.isfinite(p).all() for p in self.score.parameters()):
                    raise FloatingPointError('nonfinite score parameters after Adam step')
                last_loss = float(loss.detach())
                if first_loss is None:
                    first_loss = last_loss
                time_counts += torch.bincount(indices, minlength=steps)
                self.updates_completed += 1
                self.actual_paths += self.config.batch
                self.actual_pairs += self.config.batch
            self.score_profile_fingerprint = fingerprint
        finally:
            self._freeze_score()
        record = dict(
            phase=str(phase), profile_fingerprint=fingerprint,
            score_updates=updates, score_steps=updates, recording_steps=steps,
            batch=self.config.batch, actual_paths=updates * self.config.batch,
            actual_pairs=updates * self.config.batch,
            updates_before=before_updates, updates_completed=self.updates_completed,
            total_paths=self.actual_paths, total_pairs=self.actual_pairs,
            time_counts=time_counts.tolist(), first_loss=first_loss,
            last_loss=last_loss, score_seconds=time.perf_counter() - started,
        )
        self.history.append(record)
        return record

    def fit(self, game, profile, critics, optimizers, updates, batch, steps,
            generator, *, phase, score_updates=None, return_components=False):
        """Refresh under frozen latest actors, then fit the selected critics.

        The caller chooses pretrain/final budgets explicitly; the default is
        ``refresh_updates``. The caller's generator is used only by critics.
        With weight zero this is exactly the original ``fit_critics`` call.
        """
        if game.n != self.game.n or asdict(game.config) != asdict(self.game.config):
            raise ValueError('evaluator and fit must use the same game configuration')
        if self.config.weight == 0:
            return fit_critics(game, profile, critics, optimizers,
                               updates, batch, steps, generator,
                               return_components=return_components)
        _integer(steps, 'steps')
        score_updates = (self.config.refresh_updates if score_updates is None
                         else score_updates)
        _integer(score_updates, 'score_updates', minimum=0)
        fingerprint = profile_fingerprint(profile)
        snapshot = deepcopy(profile.state_dict())
        module_flags = [(module, module.training) for module in profile.modules()]
        parameter_flags = [(parameter, parameter.requires_grad)
                           for parameter in profile.parameters()]
        profile.eval().requires_grad_(False)
        started = time.perf_counter()
        record = None
        try:
            record = self._refresh(game, profile, steps, score_updates, phase, fingerprint)
            critic_started = time.perf_counter()
            losses = fit_critics(
                game, profile, critics, optimizers, updates, batch, steps, generator,
                sobolev_weight=self.config.weight, score=self.score,
                sobolev_form=self.config.form,
                microbatch_size=self.config.microbatch_size,
                return_components=return_components,
            )
            record['critic_seconds'] = time.perf_counter() - critic_started
            record['critic_updates'] = updates
            return losses
        finally:
            self._freeze_score()
            changed = profile_fingerprint(profile) != fingerprint
            if changed:
                profile.load_state_dict(snapshot)
                self.score_profile_fingerprint = None
            for parameter, requires_grad in parameter_flags:
                parameter.requires_grad_(requires_grad)
            for module, training in module_flags:
                module.training = training
            if record is not None:
                record['seconds'] = time.perf_counter() - started
                record['actors_unchanged'] = not changed
            if changed:
                raise RuntimeError('actor profile changed during score/critic evaluation')

    def state_dict(self, profile=None):
        """A detached, independent checkpoint, including the score data streams.

        ``score_matches_profile`` checks provenance only; it does not assert
        convergence or an accurate marginal score under the supplied profile.
        """
        matches = None if profile is None else (
            self.score_profile_fingerprint is not None
            and self.score_profile_fingerprint == profile_fingerprint(profile))
        return deepcopy(dict(
            version=1, n=self.game.n, game_config=asdict(self.game.config),
            config=asdict(self.config), seed=self.seed,
            score=None if self.score is None else self.score.state_dict(),
            optimizer=None if self.optimizer is None else self.optimizer.state_dict(),
            data_rng=None if self.data_rng is None else self.data_rng.get_state(),
            sampling_rng=None if self.sampling_rng is None else self.sampling_rng.get_state(),
            updates_completed=self.updates_completed, actual_paths=self.actual_paths,
            actual_pairs=self.actual_pairs, history=self.history,
            score_profile_fingerprint=self.score_profile_fingerprint,
            score_matches_profile=matches,
        ))

    def load_state_dict(self, state):
        """Restore a compatible evaluator without changing global torch RNG."""
        if (state.get('version') != 1 or state.get('n') != self.game.n
                or not _same_game_config(state.get('game_config'), self.game.config)
                or state.get('config') != asdict(self.config)):
            raise ValueError('incompatible Sobolev evaluator checkpoint configuration')
        for name in ('seed', 'updates_completed', 'actual_paths', 'actual_pairs'):
            _integer(state[name], name, minimum=0)
        if not isinstance(state['history'], list):
            raise ValueError('checkpoint history must be a list')
        if self.config.weight == 0:
            if any(state[name] is not None for name in
                   ('score', 'optimizer', 'data_rng', 'sampling_rng')):
                raise ValueError('zero-weight checkpoint must not contain score state')
        else:
            current = self.score.state_dict()
            incoming = state['score']
            if not isinstance(incoming, dict) or current.keys() != incoming.keys():
                raise ValueError('incompatible score parameter names')
            if any(not isinstance(incoming[key], torch.Tensor)
                   or incoming[key].shape != value.shape
                   or incoming[key].dtype != value.dtype
                   or not torch.isfinite(incoming[key]).all()
                   for key, value in current.items()):
                raise ValueError('invalid score checkpoint dimensions, dtype or values')
            # Load into a copy first so invalid optimizer/RNG state cannot leave
            # the live evaluator partly restored.
            restored = deepcopy(self)
            restored.score.load_state_dict(incoming)
            restored.optimizer.load_state_dict(deepcopy(state['optimizer']))
            for parameter, values in restored.optimizer.state.items():
                for key, value in values.items():
                    if isinstance(value, torch.Tensor):
                        if not torch.isfinite(value).all():
                            raise ValueError('nonfinite score optimizer checkpoint')
                        if key != 'step' and value.shape != parameter.shape:
                            raise ValueError('incompatible score optimizer dimensions')
            restored.data_rng.set_state(state['data_rng'])
            restored.sampling_rng.set_state(state['sampling_rng'])
            self.score, self.optimizer = restored.score, restored.optimizer
            self.data_rng, self.sampling_rng = restored.data_rng, restored.sampling_rng
        self.seed = state['seed']
        self.updates_completed = state['updates_completed']
        self.actual_paths = state['actual_paths']
        self.actual_pairs = state['actual_pairs']
        self.history = deepcopy(state['history'])
        self.score_profile_fingerprint = state['score_profile_fingerprint']
        self._freeze_score()
        return self

    def fork(self, seed):
        """Copy score and Adam for a unilateral probe with independent data RNG."""
        _integer(seed, 'seed', minimum=0)
        child = deepcopy(self)
        child.seed = seed
        if child.score is not None:
            child._reset_rng(seed)
            child._freeze_score()
        return child

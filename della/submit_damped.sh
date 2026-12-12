#!/usr/bin/env bash
# Usage: bash della/submit_damped.sh MODEL PLAYERS ETA ROUNDS /absolute/OUTPUT [SEED] [--actor exp] [--sobolev-beta BETA]
#            [--sobolev-coordinates log|C1,C2,...] [--score-validation-games N] [--score-refresh-games N]
#            [--actor-latent-weight W] [--exp-near-zero one_sided] [--exp-near-zero-effort E]
#            [--actor-init constant|perturbed|random] [--exp-loss mixed|poisson] [--monitor-law nash|initial]
#            [--sobolev-weighting none|cutoff|utility] [--sobolev-cutoff C] [--sobolev-cutoff-power K]
#            [--sobolev-control-variate] [--ruin-penalty M --ruin-threshold L]
#            [--costs C1,C2,... --risk-aversions G1,G2,...] [--initial-wealth-mean M --initial-wealth-std S]
#            [--critic-form relative|scaled] [--reward R --block-rate K] [--exp-cap C]
#            [--critic-wealth-spread S|auto] [--network-wealth-spread S|auto] [--resume]
#   MODEL   cara | linear | crra
#   PLAYERS 4 | 10            (one worker process per player, 1 thread each: PLAYERS CPUs)
#   ETA     outer damping in (0, 1), e.g. 0.5
#   ROUNDS  number of rounds, e.g. 40
#   OUTPUT  absolute path of a NEW (or empty) folder outside the code folder
#   SEED    default 0
#   --actor exp           exponential actors (default latent, as package 20261126b)
#   --sobolev-beta BETA   Sobolev critic weight (default 0: value-only, as package 20261126a), e.g. 0.025
#   --sobolev-coordinates log      Sobolev term in log-wealth coordinates (CRRA only; default physical, as 20261126b)
#   --sobolev-coordinates physical,physical,physical,log   one entry per player (package 20261129b), CRRA if any log
#   --score-validation-games N     validate every score fit on N independent games and keep the best (default 0)
#   --score-refresh-games N        games per score refresh (default 2048)
#   --actor-latent-weight W        label-term weight of the actor loss (default 0.3), e.g. 0.03 with --actor exp
#   --exp-near-zero one_sided      exp actors: one-sided label term on near-zero targets (default floor)
#   --exp-near-zero-effort E       effort tolerance of the near-zero rows (default 0.001)
#   --actor-init perturbed|random  exp actors: start = constant + random last layer, or random last layer and no
#                                  constant (default constant, as package 20261129b); drawn from SEED
#   --exp-loss poisson             exp actors: Poisson deviance of the effort, no label term (default mixed, as 20261130a)
#   --monitor-law initial          monitor states from the constant initial profile for every model (default nash:
#                                  the analytic Nash law for CARA and linear, as 20261130a)
#   --sobolev-weighting cutoff|utility   CRRA, physical coordinates, beta > 0: weight w(x_j) on the gradient error of
#                                  the Sobolev term: cutoff 1 / (1 + (C / x_j)^K) or utility x_j^(2 gamma_j)
#                                  (default none, as 20261202a)
#   --sobolev-cutoff C --sobolev-cutoff-power K   the cutoff weight (defaults 0.5 and 4; with cutoff only)
#   --sobolev-control-variate      beta > 0: the critic's own residual (detached) as a control variate of the
#                                  Sobolev term, physical or log coordinates (default off)
#   --ruin-penalty M --ruin-threshold L   CRRA: the low-wealth penalty M ((L - x)_+ / L)^4 of the terminal utility
#                                  (package 20261204b; default the preset, M = 10, L = 0.2; both or neither; 0 0 is
#                                  the game without the penalty). Its FD reference: della/submit_fd_penalty.sh M L
#   --costs C1,... --risk-aversions G1,...   CRRA: the costs and risk aversions in (0, 1), one per player, comma-
#                                  separated (package 20261204c; default the preset; each may be given alone). FD
#                                  reference: della/submit_fd_penalty.sh --costs ... --risk-aversions ... M L
#                                  CARA (package 20261210b): the costs and the absolute risk aversions (positive)
#   --initial-wealth-mean M --initial-wealth-std S   every model: initial wealth N(M, S^2) for every miner (package
#                                  20261208a; default the preset law; both or neither; CRRA needs M >= 8 S)
#   --critic-form relative         CARA: critics V = g (1 + (T - t) N) fitted on (V - Y) / g (package 20261208a;
#                                  default additive, V = g + (T - t) N)
#   --critic-form scaled           every model: critics V = g + s (T - t) N fitted on (V - Y) / s, s = g'(x) / g'(xbar)
#                                  the marginal terminal cost at the median initial wealth xbar (package 20261209a;
#                                  linear: the additive critic bit for bit; CARA: the relative critic up to N / gamma)
#   --reward R --block-rate K      CRRA and (package 20261210b) CARA: the reward of a block and the block rate
#                                  (package 20261210a; default the preset, 0.5 and 2; each may be given alone)
#   --exp-cap C                    exp actors: the safeguard cap of the effort or CRRA spending quantity (default 50)
#   --critic-wealth-spread S|auto  with --initial-wealth-mean/-std: the critics standardize wealth as (x - xbar) / S
#                                  instead of (x - xbar) / sd (package 20261211a); auto: sqrt(sd^2 + r^2 K T / n),
#                                  the spread of initial wealth and of one player's block rewards (11.86 in the
#                                  Sircar setting, 5.00 in the wealth-90 games)
#   --network-wealth-spread S|auto the same for every network: actors, critics and scores (package 20261211a)
# Examples:
#   bash della/submit_damped.sh cara 10 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd10_cara_eta05_exp_seed0_v1 0 --actor exp
#   bash della/submit_damped.sh cara 10 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd10_cara_eta05_exp_seed0_v1 0 --actor exp --resume
#   bash della/submit_damped.sh crra 4 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd4_crra_eta05_sobfix_seed0_v1 0 --sobolev-beta 0.025 --sobolev-coordinates log --score-validation-games 2048 --score-refresh-games 8192
#   bash della/submit_damped.sh crra 4 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd4_crra_eta05_expfix_seed0_v1 0 --actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided
#   bash della/submit_damped.sh crra 4 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd4_crra_eta05_sobmix3_seed0_v1 0 --sobolev-beta 0.025 --sobolev-coordinates physical,physical,physical,log --score-validation-games 2048 --score-refresh-games 8192
#   bash della/submit_damped.sh crra 4 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd4_crra_eta05_expfix_random_seed0_v1 0 --actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided --actor-init random
#   bash della/submit_damped.sh cara 10 0.5 60 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpp10_cara_seed0_v1 0 --actor exp --exp-loss poisson --actor-init random --sobolev-beta 0.1 --score-validation-games 2048 --score-refresh-games 8192 --monitor-law initial
#   bash della/submit_damped.sh crra 4 0.5 60 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpp4_crra_eta05_cut05k4_seed0_v1 0 --actor exp --exp-loss poisson --actor-init random --sobolev-beta 0.1 --score-validation-games 2048 --score-refresh-games 8192 --monitor-law initial --sobolev-weighting cutoff --sobolev-cutoff 0.5 --sobolev-cutoff-power 4
# A run pauses cleanly after 11 hours (log: "Paused ... resubmit with --resume"); resubmit the SAME command
# with --resume (the same --actor, --sobolev-beta, score, weighting, actor-loss, --actor-init, --ruin-*, --costs, --risk-aversions, --initial-wealth-* and --critic-form options: other values are refused). The script refuses a second job
# for an output that already has one queued or running.
set -euo pipefail
usage() { sed -n '2,70p' "$0" >&2; exit 2; }
[[ $# -ge 5 ]] || usage
model=$1 players=$2 eta=$3 rounds=$4 output=$5
shift 5
seed=0
if [[ $# -gt 0 && $1 != --* ]]; then seed=$1; shift; fi
beta=0 actor=latent resume='' coordinates=physical validation=0 refresh=2048 auxweight=0.3 nearzero=floor nzeffort=0.001
actorinit=constant exploss=mixed monitorlaw=nash weighting=none cutoff=0.5 cpower=4 cv=no
rpenalty=preset rthreshold=preset rcosts=preset rgammas=preset wmean=preset wstd=preset criticform=additive
reward=preset blockrate=preset expcap=preset cspread=preset nspread=preset
while [[ $# -gt 0 ]]; do
    case $1 in
        --actor-latent-weight) [[ $# -ge 2 ]] || usage; auxweight=$2; shift 2 ;;
        --exp-near-zero) [[ $# -ge 2 ]] || usage; nearzero=$2; shift 2 ;;
        --exp-near-zero-effort) [[ $# -ge 2 ]] || usage; nzeffort=$2; shift 2 ;;
        --actor-init) [[ $# -ge 2 ]] || usage; actorinit=$2; shift 2 ;;
        --exp-loss) [[ $# -ge 2 ]] || usage; exploss=$2; shift 2 ;;
        --monitor-law) [[ $# -ge 2 ]] || usage; monitorlaw=$2; shift 2 ;;
        --sobolev-weighting) [[ $# -ge 2 ]] || usage; weighting=$2; shift 2 ;;
        --sobolev-cutoff) [[ $# -ge 2 ]] || usage; cutoff=$2; shift 2 ;;
        --sobolev-cutoff-power) [[ $# -ge 2 ]] || usage; cpower=$2; shift 2 ;;
        --sobolev-control-variate) cv=yes; shift ;;
        --ruin-penalty) [[ $# -ge 2 ]] || usage; rpenalty=$2; shift 2 ;;
        --ruin-threshold) [[ $# -ge 2 ]] || usage; rthreshold=$2; shift 2 ;;
        --costs) [[ $# -ge 2 ]] || usage; rcosts=$2; shift 2 ;;
        --risk-aversions) [[ $# -ge 2 ]] || usage; rgammas=$2; shift 2 ;;
        --initial-wealth-mean) [[ $# -ge 2 ]] || usage; wmean=$2; shift 2 ;;
        --initial-wealth-std) [[ $# -ge 2 ]] || usage; wstd=$2; shift 2 ;;
        --critic-form) [[ $# -ge 2 ]] || usage; criticform=$2; shift 2 ;;
        --reward) [[ $# -ge 2 ]] || usage; reward=$2; shift 2 ;;
        --block-rate) [[ $# -ge 2 ]] || usage; blockrate=$2; shift 2 ;;
        --exp-cap) [[ $# -ge 2 ]] || usage; expcap=$2; shift 2 ;;
        --critic-wealth-spread) [[ $# -ge 2 ]] || usage; cspread=$2; shift 2 ;;
        --network-wealth-spread) [[ $# -ge 2 ]] || usage; nspread=$2; shift 2 ;;
        --sobolev-beta) [[ $# -ge 2 ]] || usage; beta=$2; shift 2 ;;
        --sobolev-coordinates) [[ $# -ge 2 ]] || usage; coordinates=$2; shift 2 ;;
        --score-validation-games) [[ $# -ge 2 ]] || usage; validation=$2; shift 2 ;;
        --score-refresh-games) [[ $# -ge 2 ]] || usage; refresh=$2; shift 2 ;;
        --actor) [[ $# -ge 2 ]] || usage; actor=$2; shift 2 ;;
        --resume) resume=--resume; shift ;;
        *) usage ;;
    esac
done
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)

# Preflight only: never creates or modifies the output directory.
read -r output tag < <(python3 - "$model" "$players" "$eta" "$rounds" "$output" "$seed" "$resume" "$root" "$beta" "$actor" "$coordinates" "$validation" "$refresh" "$auxweight" "$nearzero" "$nzeffort" "$actorinit" "$exploss" "$monitorlaw" "$weighting" "$cutoff" "$cpower" "$cv" "$rpenalty" "$rthreshold" "$rcosts" "$rgammas" "$wmean" "$wstd" "$criticform" "$reward" "$blockrate" "$expcap" "$cspread" "$nspread" <<'PY'
import hashlib, math, sys
from pathlib import Path
model, players, eta, rounds, raw_output, seed, resume, raw_root, beta, actor, coordinates, validation, refresh, auxweight, nearzero, nzeffort, actorinit, exploss, monitorlaw, weighting, cutoff, cpower, cv, rpenalty, rthreshold, rcosts, rgammas, wmean, wstd, criticform, reward, blockrate, expcap, cspread, nspread = sys.argv[1:]
for flag, text in (('--critic-wealth-spread', cspread), ('--network-wealth-spread', nspread)):   # package 20261211a
    if text in ('preset', 'auto'):
        if text == 'auto' and wmean == 'preset':
            raise SystemExit(f'{flag} needs --initial-wealth-mean and --initial-wealth-std (standardized inputs)')
        continue
    if wmean == 'preset':
        raise SystemExit(f'{flag} needs --initial-wealth-mean and --initial-wealth-std (standardized inputs)')
    try:
        value = float(text)
    except ValueError:
        raise SystemExit(f'{flag} must be a positive number or auto')
    if not (math.isfinite(value) and value > 0):
        raise SystemExit(f'{flag} must be a positive number or auto')
for flag, text, game_only in (('--reward', reward, True), ('--block-rate', blockrate, True), ('--exp-cap', expcap, False)):
    if text == 'preset':
        continue
    if game_only and model not in ('crra', 'cara'):
        raise SystemExit(f'{flag} is for the CRRA and CARA models only')
    try:
        value = float(text)
    except ValueError:
        raise SystemExit(f'{flag} must be a number')
    if not (math.isfinite(value) and value > 0):
        raise SystemExit(f'{flag} must be finite and positive')
if expcap != 'preset' and actor != 'exp':
    raise SystemExit('--exp-cap needs --actor exp')
if criticform not in ('additive', 'relative', 'scaled'):
    raise SystemExit('--critic-form must be additive, relative or scaled')
if criticform == 'relative' and model != 'cara':
    raise SystemExit('--critic-form relative is for the CARA model only')
if (wmean == 'preset') != (wstd == 'preset'):
    raise SystemExit('--initial-wealth-mean and --initial-wealth-std go together (both or neither)')
if wmean != 'preset':
    try:
        mean, std = float(wmean), float(wstd)
    except ValueError:
        raise SystemExit('--initial-wealth-mean and --initial-wealth-std must be numbers')
    if not (math.isfinite(mean) and math.isfinite(std) and mean > 0 and std > 0):
        raise SystemExit('--initial-wealth-mean and --initial-wealth-std must be finite and positive')
    if model == 'crra' and not mean >= 8 * std:
        raise SystemExit('CRRA: --initial-wealth-mean must be at least 8 x --initial-wealth-std (positive wealth)')
gamma_ok, gamma_what = ((lambda v: 0 < v < 1), 'in (0, 1)') if model == 'crra' else ((lambda v: v > 0), 'positive')
for flag, text, ok, what in (('--costs', rcosts, lambda v: v > 0, 'finite and positive'),
                             ('--risk-aversions', rgammas, gamma_ok, gamma_what)):
    if text == 'preset':
        continue
    if model not in ('crra', 'cara'):
        raise SystemExit(f'{flag} is for the CRRA and CARA models only')
    try:
        parts = [float(v) for v in text.split(',')]
    except ValueError:
        raise SystemExit(f'{flag}: comma-separated numbers expected, got {text!r}')
    if len(parts) != int(players) or not all(math.isfinite(v) and ok(v) for v in parts):
        raise SystemExit(f'{flag}: {players} values, each {what}, expected; got {text!r}')
if (rpenalty == 'preset') != (rthreshold == 'preset'):
    raise SystemExit('--ruin-penalty and --ruin-threshold go together (both or neither)')
if rpenalty != 'preset':
    if model != 'crra':
        raise SystemExit('--ruin-penalty and --ruin-threshold are for the CRRA model only')
    try:
        penalty, threshold = float(rpenalty), float(rthreshold)
    except ValueError:
        raise SystemExit('--ruin-penalty and --ruin-threshold must be numbers')
    if not (math.isfinite(penalty) and math.isfinite(threshold) and penalty >= 0 and threshold >= 0):
        raise SystemExit('--ruin-penalty and --ruin-threshold must be finite and nonnegative')
    if (penalty > 0) != (threshold > 0):
        raise SystemExit('--ruin-threshold must be positive when --ruin-penalty > 0, and 0 when --ruin-penalty is 0')
for name, text in (('--actor-latent-weight', auxweight), ('--exp-near-zero-effort', nzeffort),
                   ('--sobolev-cutoff', cutoff), ('--sobolev-cutoff-power', cpower)):
    try:
        value = float(text)
    except ValueError:
        raise SystemExit(f'{name} must be a number')
    if not (math.isfinite(value) and value > 0):
        raise SystemExit(f'{name} must be finite and positive')
if nearzero not in ('floor', 'one_sided'):
    raise SystemExit('--exp-near-zero must be floor or one_sided')
if nearzero == 'one_sided' and actor != 'exp':
    raise SystemExit('--exp-near-zero one_sided needs --actor exp')
if actor not in ('latent', 'exp'):
    raise SystemExit('--actor must be latent or exp')
if actorinit not in ('constant', 'perturbed', 'random'):
    raise SystemExit('--actor-init must be constant, perturbed or random')
if actorinit != 'constant' and actor != 'exp':
    raise SystemExit('--actor-init perturbed or random needs --actor exp')
if exploss not in ('mixed', 'poisson'):
    raise SystemExit('--exp-loss must be mixed or poisson')
if exploss == 'poisson' and actor != 'exp':
    raise SystemExit('--exp-loss poisson needs --actor exp')
if exploss == 'poisson' and nearzero != 'floor':
    raise SystemExit('--exp-loss poisson has no label term: do not combine it with --exp-near-zero one_sided')
if monitorlaw not in ('nash', 'initial'):
    raise SystemExit('--monitor-law must be nash or initial')
if weighting not in ('none', 'cutoff', 'utility'):
    raise SystemExit('--sobolev-weighting must be none, cutoff or utility')
if weighting != 'cutoff' and (float(cutoff), float(cpower)) != (0.5, 4.0):
    raise SystemExit('--sobolev-cutoff and --sobolev-cutoff-power need --sobolev-weighting cutoff')
if not validation.isdigit() or int(validation) > 10**6:
    raise SystemExit('--score-validation-games must be an integer from 0 through 1000000')
if not refresh.isdigit() or not 1 <= int(refresh) <= 10**6:
    raise SystemExit('--score-refresh-games must be an integer from 1 through 1000000')
if model not in ('cara', 'linear', 'crra'):
    raise SystemExit('MODEL must be cara, linear or crra')
if players not in ('4', '10'):
    raise SystemExit('PLAYERS must be 4 or 10')
parts = coordinates.split(',')
if any(part not in ('physical', 'log') for part in parts):
    raise SystemExit('--sobolev-coordinates entries must be physical or log, comma-separated without spaces')
if len(parts) not in (1, int(players)):
    raise SystemExit(f'--sobolev-coordinates needs one entry or one entry per player ({players})')
if 'log' in parts and model != 'crra':
    raise SystemExit('--sobolev-coordinates log is for the CRRA model only')
if weighting != 'none' and (model != 'crra' or set(parts) != {'physical'}):
    raise SystemExit('--sobolev-weighting is for the CRRA model in physical coordinates only')
try:
    value = float(eta)
except ValueError:
    raise SystemExit('ETA must be a number in (0, 1)')
if not 0 < value < 1:
    raise SystemExit('ETA must be in (0, 1)')
if not rounds.isdigit() or not 1 <= int(rounds) < 1000:
    raise SystemExit('ROUNDS must be an integer from 1 through 999')
if not seed.isdigit() or not 0 <= int(seed) < 100000:
    raise SystemExit('SEED must be an integer from 0 through 99999')
try:
    weight = float(beta)
except ValueError:
    raise SystemExit('--sobolev-beta must be a number >= 0')
if not (math.isfinite(weight) and weight >= 0):
    raise SystemExit('--sobolev-beta must be a number >= 0')
if (weighting != 'none' or cv == 'yes') and weight == 0:
    raise SystemExit('--sobolev-weighting and --sobolev-control-variate need --sobolev-beta > 0')
output = Path(raw_output).expanduser()
if not output.is_absolute():
    raise SystemExit('Use an absolute output path outside the code folder')
output, root = output.resolve(), Path(raw_root).resolve()
if output == root or root in output.parents or output in root.parents:
    raise SystemExit('Output must be outside, and not an ancestor of, the code folder')
if resume:
    if not (output / 'checkpoint.pt').is_file() or not (output / 'report.json').is_file():
        raise SystemExit('--resume requires checkpoint.pt and report.json in the output')
elif output.exists() and any(output.iterdir()):
    raise SystemExit('A new run needs a new or empty folder; add --resume to continue a paused run')
print(output, hashlib.sha256(str(output).encode()).hexdigest()[:10])
PY
)
name="fpd-$tag"
if squeue -u "$USER" -h -n "$name" -o '%i' | grep -q .; then
    echo "A job for this output is already queued or running ($name); not submitting a second writer." >&2
    squeue -u "$USER" -n "$name"
    exit 3
fi
cpus=$players
memory=$(( players >= 10 ? 20 : 12 ))
echo "Code: $root"
echo "Output: $output | model $model | players $players | eta $eta | rounds $rounds | seed $seed | actor $actor | Sobolev beta $beta | coordinates $coordinates | score validation games $validation | score refresh games $refresh | actor label weight $auxweight | exp near-zero $nearzero ($nzeffort) | actor init $actorinit | exp loss $exploss | monitor law $monitorlaw | Sobolev weighting $weighting (cutoff $cutoff, power $cpower) | control variate $cv | low-wealth penalty M $rpenalty L $rthreshold | costs $rcosts | risk aversions $rgammas | initial wealth mean $wmean sd $wstd | critic form $criticform | reward $reward | block rate $blockrate | exp cap $expcap | critic wealth spread $cspread | network wealth spread $nspread | resume ${resume:-no}"
echo "Job name $name | $cpus CPUs ($players workers x 1 thread), ${memory}G memory, 12 h limit (pauses at 11 h)"
mkdir -p "$root/logs"
args=("$model" "$players" "$eta" "$rounds" "$output" "$seed" "$beta" "$actor" "$coordinates" "$validation" "$refresh" "$auxweight" "$nearzero" "$nzeffort" "$actorinit" "$exploss" "$monitorlaw" "$weighting" "$cutoff" "$cpower" "$cv" "$rpenalty" "$rthreshold" "$rcosts" "$rgammas" "$wmean" "$wstd" "$criticform")
[[ $reward == preset ]] || args+=(--reward "$reward")
[[ $blockrate == preset ]] || args+=(--block-rate "$blockrate")
[[ $expcap == preset ]] || args+=(--exp-cap "$expcap")
[[ $cspread == preset ]] || args+=(--critic-wealth-spread "$cspread")
[[ $nspread == preset ]] || args+=(--network-wealth-spread "$nspread")
[[ -z $resume ]] || args+=("$resume")
sbatch --job-name="$name" --chdir="$root" --output="$root/logs/fpd-%j.out" --cpus-per-task="$cpus" \
    --mem="${memory}G" "$root/della/damped.slurm" "${args[@]}"

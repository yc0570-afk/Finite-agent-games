#!/usr/bin/env bash
# Usage: bash della/submit_damped.sh MODEL PLAYERS ETA ROUNDS /absolute/OUTPUT [SEED] [--actor exp] [--sobolev-beta BETA]
#            [--sobolev-coordinates log|C1,C2,...] [--score-validation-games N] [--score-refresh-games N]
#            [--actor-latent-weight W] [--exp-near-zero one_sided] [--exp-near-zero-effort E]
#            [--actor-init constant|perturbed|random] [--resume]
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
# Examples:
#   bash della/submit_damped.sh cara 10 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd10_cara_eta05_exp_seed0_v1 0 --actor exp
#   bash della/submit_damped.sh cara 10 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd10_cara_eta05_exp_seed0_v1 0 --actor exp --resume
#   bash della/submit_damped.sh crra 4 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd4_crra_eta05_sobfix_seed0_v1 0 --sobolev-beta 0.025 --sobolev-coordinates log --score-validation-games 2048 --score-refresh-games 8192
#   bash della/submit_damped.sh crra 4 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd4_crra_eta05_expfix_seed0_v1 0 --actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided
#   bash della/submit_damped.sh crra 4 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd4_crra_eta05_sobmix3_seed0_v1 0 --sobolev-beta 0.025 --sobolev-coordinates physical,physical,physical,log --score-validation-games 2048 --score-refresh-games 8192
#   bash della/submit_damped.sh crra 4 0.5 40 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpd4_crra_eta05_expfix_random_seed0_v1 0 --actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided --actor-init random
# A run pauses cleanly after 11 hours (log: "Paused ... resubmit with --resume"); resubmit the SAME command
# with --resume (the same --actor, --sobolev-beta, score, actor-loss and --actor-init options: other values are refused). The script refuses a second job
# for an output that already has one queued or running.
set -euo pipefail
usage() { sed -n '2,32p' "$0" >&2; exit 2; }
[[ $# -ge 5 ]] || usage
model=$1 players=$2 eta=$3 rounds=$4 output=$5
shift 5
seed=0
if [[ $# -gt 0 && $1 != --* ]]; then seed=$1; shift; fi
beta=0 actor=latent resume='' coordinates=physical validation=0 refresh=2048 auxweight=0.3 nearzero=floor nzeffort=0.001
actorinit=constant
while [[ $# -gt 0 ]]; do
    case $1 in
        --actor-latent-weight) [[ $# -ge 2 ]] || usage; auxweight=$2; shift 2 ;;
        --exp-near-zero) [[ $# -ge 2 ]] || usage; nearzero=$2; shift 2 ;;
        --exp-near-zero-effort) [[ $# -ge 2 ]] || usage; nzeffort=$2; shift 2 ;;
        --actor-init) [[ $# -ge 2 ]] || usage; actorinit=$2; shift 2 ;;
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
read -r output tag < <(python3 - "$model" "$players" "$eta" "$rounds" "$output" "$seed" "$resume" "$root" "$beta" "$actor" "$coordinates" "$validation" "$refresh" "$auxweight" "$nearzero" "$nzeffort" "$actorinit" <<'PY'
import hashlib, math, sys
from pathlib import Path
model, players, eta, rounds, raw_output, seed, resume, raw_root, beta, actor, coordinates, validation, refresh, auxweight, nearzero, nzeffort, actorinit = sys.argv[1:]
for name, text in (('--actor-latent-weight', auxweight), ('--exp-near-zero-effort', nzeffort)):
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
echo "Output: $output | model $model | players $players | eta $eta | rounds $rounds | seed $seed | actor $actor | Sobolev beta $beta | coordinates $coordinates | score validation games $validation | score refresh games $refresh | actor label weight $auxweight | exp near-zero $nearzero ($nzeffort) | actor init $actorinit | resume ${resume:-no}"
echo "Job name $name | $cpus CPUs ($players workers x 1 thread), ${memory}G memory, 12 h limit (pauses at 11 h)"
mkdir -p "$root/logs"
args=("$model" "$players" "$eta" "$rounds" "$output" "$seed" "$beta" "$actor" "$coordinates" "$validation" "$refresh" "$auxweight" "$nearzero" "$nzeffort" "$actorinit")
[[ -z $resume ]] || args+=("$resume")
sbatch --job-name="$name" --chdir="$root" --output="$root/logs/fpd-%j.out" --cpus-per-task="$cpus" \
    --mem="${memory}G" "$root/della/damped.slurm" "${args[@]}"

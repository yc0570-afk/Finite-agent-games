#!/usr/bin/env bash
# Called by damped.slurm inside the allocation:
#   MODEL PLAYERS ETA ROUNDS OUTPUT SEED BETA ACTOR COORDINATES VALIDATION_GAMES REFRESH_GAMES
#   LABEL_WEIGHT NEAR_ZERO NEAR_ZERO_EFFORT ACTOR_INIT EXP_LOSS MONITOR_LAW WEIGHTING CUTOFF CUTOFF_POWER
#   CONTROL_VARIATE RUIN_PENALTY RUIN_THRESHOLD COSTS RISK_AVERSIONS [--resume]
# (BETA: the Sobolev critic weight, 0 = value-only; ACTOR: latent or exp; COORDINATES: physical or log, or one
#  entry per player, comma-separated, e.g. physical,physical,physical,log;
#  VALIDATION_GAMES: score validation games, 0 = none; REFRESH_GAMES: games per score refresh;
#  LABEL_WEIGHT: actor label-term weight; NEAR_ZERO: floor or one_sided; NEAR_ZERO_EFFORT: its effort tolerance;
#  ACTOR_INIT: constant, perturbed or random; EXP_LOSS: mixed or poisson; MONITOR_LAW: nash or initial;
#  WEIGHTING: none, cutoff or utility; CUTOFF, CUTOFF_POWER: the cutoff weight (used with cutoff only);
#  CONTROL_VARIATE: yes or no; RUIN_PENALTY, RUIN_THRESHOLD: M and L of the low-wealth penalty, or preset preset
#  for the preset of the game (package 20261204b); COSTS, RISK_AVERSIONS: comma-separated values or preset (package
#  20261204c))
set -eo pipefail
[[ -n ${SLURM_JOB_ID:-} ]] || {
    echo 'Training must run in a Slurm allocation. Use bash della/submit_damped.sh ...' >&2
    exit 2
}
[[ $# -ge 25 ]] || { echo 'Expected MODEL PLAYERS ETA ROUNDS OUTPUT SEED BETA ACTOR COORDINATES VALIDATION_GAMES REFRESH_GAMES LABEL_WEIGHT NEAR_ZERO NEAR_ZERO_EFFORT ACTOR_INIT EXP_LOSS MONITOR_LAW WEIGHTING CUTOFF CUTOFF_POWER CONTROL_VARIATE RUIN_PENALTY RUIN_THRESHOLD COSTS RISK_AVERSIONS [--resume]' >&2; exit 2; }
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
cd "$root"
model=$1 players=$2 eta=$3 rounds=$4 output=$5 seed=$6 beta=$7 actor=$8 coordinates=$9 validation=${10} refresh=${11}
auxweight=${12} nearzero=${13} nzeffort=${14} actorinit=${15} exploss=${16} monitorlaw=${17}
weighting=${18} cutoff=${19} cpower=${20} cv=${21} rpenalty=${22} rthreshold=${23} rcosts=${24} rgammas=${25}
shift 25
args=(--model "$model" --players "$players" --outer-damping "$eta" --outer-iterations "$rounds"
      --output "$output" --seed "$seed" --sobolev-beta "$beta" --actor "$actor" --sobolev-coordinates "$coordinates"
      --score-validation-games "$validation" --score-refresh-games "$refresh" --actor-latent-weight "$auxweight"
      --exp-near-zero "$nearzero" --exp-near-zero-effort "$nzeffort" --actor-init "$actorinit"
      --exp-loss "$exploss" --monitor-law "$monitorlaw" --sobolev-weighting "$weighting"
      --workers "$players" --threads 1
      --max-seconds 39600)
if [[ $weighting == cutoff ]]; then args+=(--sobolev-cutoff "$cutoff" --sobolev-cutoff-power "$cpower"); fi
if [[ $cv == yes ]]; then args+=(--sobolev-control-variate); fi
if [[ $rpenalty != preset || $rthreshold != preset ]]; then
    args+=(--ruin-penalty "$rpenalty" --ruin-threshold "$rthreshold")
fi
if [[ $rcosts != preset ]]; then args+=(--costs "$rcosts"); fi
if [[ $rgammas != preset ]]; then args+=(--risk-aversions "$rgammas"); fi
if [[ ${1:-} == --resume ]]; then args+=(--resume); shift; fi
[[ $# -eq 0 ]] || { echo "Unexpected arguments: $*" >&2; exit 2; }

set +u
module purge
module load anaconda3/2026.7
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate finite-agent
set -u
export PYTHONUNBUFFERED=1 PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export MPLCONFIGDIR="${SLURM_TMPDIR:-${TMPDIR:-/tmp}}/fpd-matplotlib-${SLURM_JOB_ID}"
mkdir -p "$MPLCONFIGDIR"
echo "Job $SLURM_JOB_ID | code $root"
echo "python -m finite_player_mining.fictitious_play ${args[*]}"
python -u -m finite_player_mining.fictitious_play "${args[@]}"

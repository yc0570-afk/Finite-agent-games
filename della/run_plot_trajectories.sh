#!/usr/bin/env bash
# Usage (inside a Slurm job): run_plot_trajectories.sh plot_actor_trajectories flags
# (package 20261208a: the learned effort against time, with the analytic Nash or the FD reference)
set -eo pipefail
[[ -n ${SLURM_JOB_ID:-} ]] || { echo 'Run through della/submit_wealth_pipeline.sh' >&2; exit 2; }
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
cd "$root"
threads=${SLURM_CPUS_PER_TASK:-2}
set +u
module purge
module load anaconda3/2026.7
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate finite-agent
set -u
export PYTHONUNBUFFERED=1 PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
export OMP_NUM_THREADS=$threads MKL_NUM_THREADS=$threads OPENBLAS_NUM_THREADS=$threads
export MPLCONFIGDIR="${SLURM_TMPDIR:-${TMPDIR:-/tmp}}/fptraj-matplotlib-${SLURM_JOB_ID}"
mkdir -p "$MPLCONFIGDIR"
echo "python -m scripts.plot_actor_trajectories --threads $threads $*"
python -u -m scripts.plot_actor_trajectories --threads "$threads" "$@"

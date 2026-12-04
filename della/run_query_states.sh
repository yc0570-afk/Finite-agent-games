#!/usr/bin/env bash
# Usage (inside a Slurm job): run_query_states.sh make_query_states flags
set -eo pipefail
[[ -n ${SLURM_JOB_ID:-} ]] || { echo 'Run through della/submit_query_states.sh' >&2; exit 2; }
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
cd "$root"
threads=${SLURM_CPUS_PER_TASK:-2}
set +u
module purge
module load anaconda3/2026.7
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate finite-agent
set -u
export PYTHONUNBUFFERED=1 PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=$threads MKL_NUM_THREADS=$threads OPENBLAS_NUM_THREADS=$threads
echo "python -m scripts.make_query_states --threads $threads $*"
python -u -m scripts.make_query_states --threads "$threads" "$@"

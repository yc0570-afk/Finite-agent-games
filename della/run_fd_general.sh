#!/usr/bin/env bash
# Usage (inside a Slurm job): run_fd_general.sh OUTPUT [--resume] -- run_fd_general flags
set -eo pipefail
[[ -n ${SLURM_JOB_ID:-} ]] || {
    echo 'The FD solver must run in a Slurm allocation. Use bash della/submit_fd_general.sh ...' >&2
    exit 2
}
[[ $# -ge 1 ]] || { echo 'Expected OUTPUT [--resume] -- flags' >&2; exit 2; }
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
cd "$root"
output=$1
shift
threads=${SLURM_CPUS_PER_TASK:-2}
args=(--output "$output" --threads "$threads" --max-seconds 39600)
if [[ ${1:-} == --resume ]]; then args+=(--resume); shift; fi
if [[ ${1:-} == -- ]]; then shift; args+=("$@"); elif [[ $# -gt 0 ]]; then
    echo "Unexpected arguments: $*" >&2; exit 2
fi

set +u
module purge
module load anaconda3/2026.7
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate finite-agent
set -u
export PYTHONUNBUFFERED=1 PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=$threads MKL_NUM_THREADS=$threads OPENBLAS_NUM_THREADS=$threads
echo "python -m scripts.run_fd_general ${args[*]}"
python -u -m scripts.run_fd_general "${args[@]}"

#!/usr/bin/env bash
#SBATCH --job-name=fp-fd-compare
#SBATCH --partition=cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --time=03:00:00

set -euo pipefail
root=$(pwd -P)
[[ -f "$root/della/run_fp_fd_compare.sh" ]] || {
    echo 'Submit using bash /path/to/CRRA/della/submit_fp_fd_compare.sh ...' >&2
    exit 2
}
bash "$root/della/run_fp_fd_compare.sh" "$@"

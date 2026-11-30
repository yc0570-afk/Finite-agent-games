#!/usr/bin/env bash
#SBATCH --job-name=fpd
#SBATCH --partition=cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=12G
#SBATCH --time=12:00:00

set -euo pipefail
# submit_damped.sh supplies --chdir (the CRRA code folder), the job name, CPUs and memory.
root=$(pwd -P)
[[ -f "$root/della/run_damped.sh" ]] || {
    echo 'Submit using bash /path/to/CRRA/della/submit_damped.sh ...' >&2
    exit 2
}
bash "$root/della/run_damped.sh" "$@"

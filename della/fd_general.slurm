#!/usr/bin/env bash
#SBATCH --job-name=fd-general
#SBATCH --partition=cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --time=12:00:00

set -euo pipefail
# submit_fd_general.sh supplies --chdir, --mem and --cpus-per-task.
root=$(pwd -P)
[[ -f "$root/della/run_fd_general.sh" ]] || {
    echo 'Submit using bash /path/to/CRRA/della/submit_fd_general.sh ...' >&2
    exit 2
}
bash "$root/della/run_fd_general.sh" "$@"

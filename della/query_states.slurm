#!/usr/bin/env bash
#SBATCH --job-name=fd-query-states
#SBATCH --partition=cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --time=02:00:00

set -euo pipefail
root=$(pwd -P)
[[ -f "$root/della/run_query_states.sh" ]] || {
    echo 'Submit using bash /path/to/CRRA/della/submit_query_states.sh' >&2
    exit 2
}
bash "$root/della/run_query_states.sh" "$@"

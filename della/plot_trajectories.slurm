#!/usr/bin/env bash
#SBATCH --job-name=fptraj
#SBATCH --partition=cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=02:00:00
set -euo pipefail
# della/submit_wealth_pipeline.sh supplies --chdir (the CRRA code folder), the job name and the dependencies.
root=$(pwd -P)
[[ -f "$root/della/run_plot_trajectories.sh" ]] || {
    echo 'Submit through bash /path/to/CRRA/della/submit_wealth_pipeline.sh' >&2
    exit 2
}
bash "$root/della/run_plot_trajectories.sh" "$@"

#!/usr/bin/env bash
# Usage: bash della/submit_10pB_eta03.sh [RESUMES]
# Added 12-13 to package 20261211a (a submit script only; the solver code is unchanged, so runs in progress still
# resume): the ten-player CARA B-align game of the paper's setting with outer damping eta 0.3, otherwise exactly the
# nws40 rerun of submit_scale_10pB.sh (every network's wealth input (x - 90) / 40, Sobolev beta 0.1, 60 rounds, seed 0).
# At eta 0.5 both reruns alternate between two profiles every round; at 0.3 the iteration stays stable when all ten
# miners mine. The mixtures keep about 23 best responses instead of 13, so rounds take longer: RESUMES (default 20, at
# most 30) resume jobs, each after the previous (afterany; a resume job that finds the run complete exits at once),
# then the trajectory figure against the analytic Nash in actor_trajectories_paper_cara_v1. Submits nothing if the run
# folder or the figure exists, or if a job of either is queued or running.
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,10p' "$0" >&2; exit 2; }
[[ $# -le 1 ]] || usage
RESUMES=${1:-20}
if ! [[ $RESUMES =~ ^[1-9][0-9]?$ ]] || (( RESUMES > 30 )); then
    echo "RESUMES must be a whole number from 1 to 30, got $RESUMES" >&2
    exit 2
fi
N=10 G=B-align ETA=0.3 SPREAD=40 BETA=0.1
RUN=$FD_ROOT/fpp10_cara_paperB_galign_scaled_nws${SPREAD}_eta03_mixed_seed0_v1
PLOTS=$FD_ROOT/actor_trajectories_paper_cara_v1
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
names() { python3 "$root/della/paper_setting_names.py" "$FD_ROOT" "$@"; }
job() { python3 "$root/della/paper_setting_names.py" job "$1" "$2"; }
jobid() { awk '/Submitted batch job/{print $4}' <<< "$1" | tail -n 1; }

# Preflight: nothing is submitted unless the run and its figure are new and none of their jobs is queued.
FIGURE=$PLOTS/$(basename "$RUN")_trajectories.png
for path in "$RUN" "$FIGURE"; do
    if [[ -e $path ]]; then
        echo "$path exists; nothing submitted (outputs are never reused)." >&2
        exit 2
    fi
done
run_job=$(job fpd "$RUN") fig_job=$(job fptraj "$PLOTS/$(basename "$RUN")")
for name in "$run_job" "$fig_job"; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job named $name is already queued or running; nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done

read -r -a FLAGS <<< "$(names cara "$N" "$G" flags)"
flag() { local k; for (( k = 0; k < ${#FLAGS[@]}; k++ )); do [[ ${FLAGS[k]} != "$1" ]] || { echo "${FLAGS[k+1]}"; return; }; done; echo preset; }
costs=$(flag --costs) gammas=$(flag --risk-aversions) reward=$(flag --reward) rate=$(flag --block-rate)
mean=$(flag --initial-wealth-mean) sd=$(flag --initial-wealth-std)
# As the nws runs of submit_scale_10pB.sh: the first job's options, and the same settings as damped.slurm arguments.
options=(--actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided --actor-init random
         --sobolev-beta "$BETA" --sobolev-coordinates physical --score-validation-games 2048
         --score-refresh-games 8192 --monitor-law initial --critic-form scaled --network-wealth-spread "$SPREAD")
main=("$BETA" exp physical 2048 8192 0.03 one_sided 0.001 random mixed initial none 0.5 4 no)
mkdir -p "$root/logs"
echo "cara $N players, $G, nws$SPREAD: eta $ETA | Sobolev beta $BETA | costs $costs | risk aversions $gammas | reward $reward | block rate $rate | initial wealth N($mean, $sd^2) | $RESUMES resume jobs"
out=$(bash "$root/della/submit_damped.sh" cara "$N" "$ETA" 60 "$RUN" 0 "${options[@]}" "${FLAGS[@]}" < /dev/null)
echo "$out"
id=$(jobid "$out"); [[ -n $id ]] || { echo "run submission failed" >&2; exit 4; }
first=$id
for (( k = 1; k <= RESUMES; k++ )); do
    out=$(sbatch --dependency="afterany:$id" --job-name="$run_job" --chdir="$root" \
        --output="$root/logs/fpd-%j.out" --cpus-per-task="$N" --mem=20G "$root/della/damped.slurm" \
        cara "$N" "$ETA" 60 "$RUN" 0 "${main[@]}" preset preset "$costs" "$gammas" "$mean" "$sd" scaled \
        --reward "$reward" --block-rate "$rate" --network-wealth-spread "$SPREAD" --resume < /dev/null)
    id=$(jobid "$out"); [[ -n $id ]] || { echo "resume submission $k failed" >&2; exit 4; }
done
out=$(sbatch --dependency="afterany:$id" --job-name="$fig_job" --chdir="$root" --output="$root/logs/fptraj-%j.out" \
    "$root/della/plot_trajectories.slurm" --output "$PLOTS" --runs "$RUN" < /dev/null)
f_id=$(jobid "$out"); [[ -n $f_id ]] || { echo "figure submission failed" >&2; exit 4; }
echo "Submitted: run $first, $RESUMES resume jobs (the last $id), figure $f_id"
echo "Run: $RUN"
echo "Job name: $run_job"

#!/usr/bin/env bash
# Usage: bash della/submit_paper_setting.sh [all|A|B]
# Package 20261210a: the four-player CRRA games in the setting of Li, Reppen and Sircar (2024), scaled critics, NO
# low-wealth penalty (every job gets --ruin-penalty 0 --ruin-threshold 0; della/paper_setting_names.py has the units):
#   block rate K' = 4 x 90 / (1001 x 0.007) = 51.377 blocks per 90 days, reward r = 3, cost c' = 18 (the paper's
#   2e-5 per day, time in units of 90 days, effort in units of 1e4 hashes), initial wealth N(90, 5^2).
#   A  the paper's miners: costs 18, 18, 18, 18, risk aversions 0.8, 0.8, 0.8, 0.8;
#   B  costs 18, 27, 22.5, 58.5, risk aversions 0.2, 0.4, 0.6, 0.8;
#   all  both (the default).
# For each game, linked by Slurm dependencies (names from della/paper_setting_names.py, under FD_ROOT):
#   1. three FD runs on the log-wealth grid from 50 to 230 (p31 m64, p41 m64, p61 m128);
#   2. the fictitious-play run, with two resume jobs (afterany; a resume job does nothing if the run is complete);
#      the main configuration: eta 0.5, 60 rounds, exp actors (cap 500 on the spending quantity u xbar, see the
#      README), mixed loss (label weight 0.03, one-sided near-zero), random start, Sobolev beta 0.1 in physical
#      coordinates, validated scores (2048 / 8192), initial-law monitor states, seed 0, scaled critics;
#   3. the query states, after p61 (afterok), with Poisson blocks (--blocks poisson);
#   4. the FD comparison of the run, after the query states, p31 and p41 (afterok) and the last resume job (afterany);
#   5. its trajectory figure against FD p61 in actor_trajectories_paper_setting_v1, after p61 (afterok) and the last resume
#      job (afterany).
# Checks everything first: if any output exists or any of these jobs is queued or running, nothing is submitted.
# If an FD run pauses (11 h), the jobs after it fail or wait with DependencyNeverSatisfied: resume it with
# della/submit_fd_general.sh OUTPUT MEM CPUS --resume -- (the same flags), scancel the waiting jobs and submit them
# again by hand (the sbatch lines below).
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,23p' "$0" >&2; exit 2; }
[[ $# -le 1 ]] || usage
SET=${1:-all}
case $SET in all) GAMES=(A B) ;; A|B) GAMES=("$SET") ;; *) usage ;; esac
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
names() { python3 "$root/della/paper_setting_names.py" "$FD_ROOT" "$@"; }
job() { python3 "$root/della/paper_setting_names.py" job "$1" "$2"; }

# Preflight for every game before anything is submitted.
to_check=()
for G in "${GAMES[@]}"; do
    read -r tag XMIN XMAX FD31 FD41 FD61 QUERY COMPARE RUN PLOTS <<< "$(names "$G" names)"
    read -r -a FLAGS <<< "$(names "$G" flags)"
    # No penalty, ever: exactly one --ruin-penalty 0 and one --ruin-threshold 0 in the game flags.
    penalty=$(printf '%s\n' "${FLAGS[@]}" | grep -c '^--ruin-' || true)
    if [[ $penalty -ne 2 || " ${FLAGS[*]} " != *" --ruin-penalty 0 --ruin-threshold 0 "* ]]; then
        echo "Game $G: the game flags must set no low-wealth penalty (--ruin-penalty 0 --ruin-threshold 0); nothing submitted." >&2
        exit 2
    fi
    for path in "$FD31" "$FD41" "$FD61" "$QUERY" "$COMPARE" "$RUN" "$PLOTS/$(basename "$RUN")_trajectories.png"; do
        if [[ -e $path ]]; then
            echo "$path exists; nothing submitted (outputs are never reused)." >&2
            exit 2
        fi
    done
    to_check+=("$(job fpd "$RUN")" "$(job fdq "$QUERY")" "$(job fpfd "$COMPARE")" "$(job fptraj "$PLOTS/$tag")")
    while read -r output mem cpus points steps name; do to_check+=("$name"); done <<< "$(names "$G" fd)"
done
for name in "${to_check[@]}"; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job named $name is already queued or running; nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done
echo "paper-setting four-player CRRA games (${GAMES[*]}), scaled critics, no low-wealth penalty; code $root"
jobid() { awk '/Submitted batch job/{print $4}' <<< "$1" | tail -n 1; }
mkdir -p "$root/logs"

options=(--actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided --actor-init random --sobolev-beta 0.1
         --sobolev-coordinates physical --score-validation-games 2048 --score-refresh-games 8192 --monitor-law initial
         --critic-form scaled --exp-cap 500)
main=(0.1 exp physical 2048 8192 0.03 one_sided 0.001 random mixed initial none 0.5 4 no)
summary=()
for G in "${GAMES[@]}"; do
    read -r tag XMIN XMAX FD31 FD41 FD61 QUERY COMPARE RUN PLOTS <<< "$(names "$G" names)"
    read -r -a FLAGS <<< "$(names "$G" flags)"
    flag() { local k; for (( k = 0; k < ${#FLAGS[@]}; k++ )); do [[ ${FLAGS[k]} != "$1" ]] || { echo "${FLAGS[k+1]}"; return; }; done; }
    costs=$(flag --costs) gammas=$(flag --risk-aversions) reward=$(flag --reward) rate=$(flag --block-rate)
    mean=$(flag --initial-wealth-mean) sd=$(flag --initial-wealth-std)
    echo "Game $G ($tag): costs $costs | risk aversions $gammas | reward $reward | block rate $rate | initial wealth N($mean, $sd^2) | no penalty | FD grid x from $XMIN to $XMAX"

    # 1. FD runs
    fd_ids=()
    while read -r output mem cpus points steps name; do
        out=$(bash "$root/della/submit_fd_general.sh" "$output" "$mem" "$cpus" -- --points "$points" \
            --time-steps "$steps" --x-min "$XMIN" --x-max "$XMAX" "${FLAGS[@]}" < /dev/null)
        echo "$out"
        id=$(jobid "$out"); [[ -n $id ]] || { echo "FD submission failed for $output" >&2; exit 4; }
        fd_ids+=("$id")
    done <<< "$(names "$G" fd)"

    # 2. the run and two resume jobs
    out=$(bash "$root/della/submit_damped.sh" crra 4 0.5 60 "$RUN" 0 "${options[@]}" "${FLAGS[@]}" < /dev/null)
    echo "$out"
    id=$(jobid "$out"); [[ -n $id ]] || { echo "Game $G: run submission failed" >&2; exit 4; }
    run_id=$id
    for k in 1 2; do
        out=$(sbatch --dependency="afterany:$id" --job-name="$(job fpd "$RUN")" --chdir="$root" \
            --output="$root/logs/fpd-%j.out" --cpus-per-task=4 --mem=12G "$root/della/damped.slurm" crra 4 0.5 60 \
            "$RUN" 0 "${main[@]}" 0 0 "$costs" "$gammas" "$mean" "$sd" scaled --reward "$reward" --block-rate "$rate" \
            --exp-cap 500 --resume < /dev/null)
        echo "$out (resume of $id)"
        id=$(jobid "$out"); [[ -n $id ]] || { echo "Game $G: resume submission failed" >&2; exit 4; }
    done
    last=$id

    # 3. query states after p61
    out=$(sbatch --dependency="afterok:${fd_ids[2]}" --job-name="$(job fdq "$QUERY")" --chdir="$root" \
        --output="$root/logs/fdq-%j.out" --mem=16G --cpus-per-task=4 "$root/della/query_states.slurm" --fd "$FD61" \
        --output "$QUERY" --blocks poisson "${FLAGS[@]}" < /dev/null)
    echo "$out"
    q_id=$(jobid "$out"); [[ -n $q_id ]] || { echo "Game $G: query-state submission failed" >&2; exit 4; }

    # 4. FD comparison
    out=$(sbatch --dependency="afterok:$q_id:${fd_ids[0]}:${fd_ids[1]},afterany:$last" \
        --job-name="$(job fpfd "$COMPARE")" --chdir="$root" --output="$root/logs/fpfd-%j.out" --mem=16G \
        --cpus-per-task=4 "$root/della/fp_fd_compare.slurm" "$COMPARE" -- --fd "$FD31" "$FD41" "$FD61" \
        --runs "$RUN" --query-states "$QUERY" "${FLAGS[@]}" < /dev/null)
    echo "$out"
    c_id=$(jobid "$out"); [[ -n $c_id ]] || { echo "Game $G: comparison submission failed" >&2; exit 4; }

    # 5. trajectory figure against FD p61
    out=$(sbatch --dependency="afterok:${fd_ids[2]},afterany:$last" --job-name="$(job fptraj "$PLOTS/$tag")" \
        --chdir="$root" --output="$root/logs/fptraj-%j.out" "$root/della/plot_trajectories.slurm" --output "$PLOTS" \
        --runs "$RUN" --fd "$FD61" < /dev/null)
    echo "$out"
    f_id=$(jobid "$out"); [[ -n $f_id ]] || { echo "Game $G: figure submission failed" >&2; exit 4; }
    summary+=("$G: FD ${fd_ids[*]} | run $run_id, last resume $last | query states $q_id | comparison $c_id | figure $f_id")
done
echo "Submitted: ${summary[*]}"
for G in "${GAMES[@]}"; do
    read -r tag XMIN XMAX FD31 FD41 FD61 QUERY COMPARE RUN PLOTS <<< "$(names "$G" names)"
    echo "Game $G: run $RUN; comparison $COMPARE"
done
echo "Figures: $FD_ROOT/actor_trajectories_paper_setting_v1"

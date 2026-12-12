#!/usr/bin/env bash
# Usage: bash della/submit_wealth_pipeline.sh [MEAN SD]          (default: 90 5)
#   The experiment with initial wealth N(MEAN, SD^2) for every miner (package 20261208a); everything else as the
#   main runs: damped fictitious play eta 0.5, 60 rounds, exp actors, label weight 0.03, one-sided near-zero, random
#   start, Sobolev beta 0.1 in physical coordinates, validated score 2048 / 8192, initial-law monitor states, seed 0.
#   Submits, linked by Slurm dependencies (names from della/wealth_names.py; MEAN 90, SD 5: tag w90s5):
#     1. the three FD runs of the four-player general CRRA game without the low-wealth penalty (M = 0) on the
#        log-wealth grid from MEAN - 6 SD to MEAN + 7 SD (p31 m64, p41 m64, p61 m128),
#     2. four fictitious-play runs: ten-player CARA (as requested), ten-player CARA with relative critics
#        (--critic-form relative, see the package README), ten-player linear and four-player CRRA (M = 0), each
#        followed by one resume job (afterany; it does nothing if the first job completed the run),
#     3. the query states, after p61 (afterok),
#     4. the FD comparison of the CRRA run, after the query states, p31 and p41 (afterok) and its resume job (afterany),
#     5. the trajectory figures (scripts.plot_actor_trajectories) in FD_ROOT/actor_trajectories_{tag}_v1: the CARA
#        and linear runs after their resume jobs (afterany); CRRA with the FD reference after p61 (afterok) and its
#        resume job.
#   Checks everything first: if any output exists or any of these jobs is queued or running, nothing is submitted.
#   If an FD run pauses (11 h), the jobs after it fail or wait with DependencyNeverSatisfied: resume it with
#   della/submit_fd_general.sh OUTPUT MEM CPUS --resume -- (the same flags), scancel the waiting jobs and submit
#   them again by hand (the sbatch lines below).
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,20p' "$0" >&2; exit 2; }
[[ $# -eq 0 || $# -eq 2 ]] || usage
MEAN_IN=${1:-90} SD_IN=${2:-5}
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
names=$(python3 "$root/della/wealth_names.py" "$FD_ROOT" "$MEAN_IN" "$SD_IN" names)
read -r MEAN SD XMIN XMAX tag FD31 FD41 FD61 QUERY COMPARE RCARA RCARAREL RLIN RCRRA PLOTS <<< "$names"
rows=$(python3 "$root/della/wealth_names.py" "$FD_ROOT" "$MEAN_IN" "$SD_IN" fd)
for path in "$RCARA" "$RCARAREL" "$RLIN" "$RCRRA" "$QUERY" "$COMPARE" "$PLOTS"; do
    if [[ -e $path ]]; then
        echo "$path exists; nothing submitted (outputs are never reused)." >&2
        exit 2
    fi
done
job() { python3 "$root/della/wealth_names.py" job "$1" "$2"; }
qname=$(job fdq "$QUERY") cname=$(job fpfd "$COMPARE")
p1name=$(job fptraj "$PLOTS/cara_linear") p2name=$(job fptraj "$PLOTS/crra")
names_to_check=("$qname" "$cname" "$p1name" "$p2name" "$(job fpd "$RCARA")" "$(job fpd "$RCARAREL")"
                "$(job fpd "$RLIN")" "$(job fpd "$RCRRA")")
while read -r output mem cpus points steps name; do names_to_check+=("$name"); done <<< "$rows"
for name in "${names_to_check[@]}"; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job named $name is already queued or running; nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done
echo "Initial wealth N($MEAN, $SD^2) (tag $tag); FD grid x from $XMIN to $XMAX; code $root"
jobid() { awk '/Submitted batch job/{print $4}' <<< "$1" | tail -n 1; }
mkdir -p "$root/logs"

# 1. FD runs (M = 0)
fd_ids=()
while read -r output mem cpus points steps name; do
    out=$(bash "$root/della/submit_fd_general.sh" "$output" "$mem" "$cpus" -- --points "$points" --time-steps "$steps" \
        --ruin-penalty 0 --ruin-threshold 0 --x-min "$XMIN" --x-max "$XMAX" < /dev/null)
    echo "$out"
    id=$(jobid "$out"); [[ -n $id ]] || { echo "FD submission failed for $output" >&2; exit 4; }
    fd_ids+=("$id")
done <<< "$rows"

# 2. fictitious-play runs, each with one resume job (the same 28 arguments as submit_damped.sh passes, + --resume)
main=(0.1 exp physical 2048 8192 0.03 one_sided 0.001 random mixed initial none 0.5 4 no)
fp_ids=() resume_ids=()
for spec in "cara 10 $RCARA preset preset additive" "cara 10 $RCARAREL preset preset relative" \
            "linear 10 $RLIN preset preset additive" "crra 4 $RCRRA 0 0 additive"; do
    read -r model players output pen thr form <<< "$spec"
    extra=()
    [[ $pen == preset ]] || extra=(--ruin-penalty "$pen" --ruin-threshold "$thr")
    [[ $form == additive ]] || extra+=(--critic-form "$form")
    out=$(bash "$root/della/submit_damped.sh" "$model" "$players" 0.5 60 "$output" 0 --actor exp \
        --actor-latent-weight 0.03 --exp-near-zero one_sided --actor-init random --sobolev-beta 0.1 \
        --sobolev-coordinates physical --score-validation-games 2048 --score-refresh-games 8192 --monitor-law initial \
        ${extra[@]+"${extra[@]}"} --initial-wealth-mean "$MEAN" --initial-wealth-std "$SD" < /dev/null)
    echo "$out"
    id=$(jobid "$out"); [[ -n $id ]] || { echo "Fictitious-play submission failed for $output" >&2; exit 4; }
    fp_ids+=("$id")
    memory=$(( players >= 10 ? 20 : 12 ))
    out=$(sbatch --dependency="afterany:$id" --job-name="$(job fpd "$output")" --chdir="$root" \
        --output="$root/logs/fpd-%j.out" --cpus-per-task="$players" --mem="${memory}G" "$root/della/damped.slurm" \
        "$model" "$players" 0.5 60 "$output" 0 "${main[@]}" "$pen" "$thr" preset preset "$MEAN" "$SD" "$form" --resume)
    echo "$out (resume of $id)"
    rid=$(jobid "$out"); [[ -n $rid ]] || { echo "Resume submission failed for $output" >&2; exit 4; }
    resume_ids+=("$rid")
done

# 3. query states after p61
out=$(sbatch --dependency="afterok:${fd_ids[2]}" --job-name="$qname" --chdir="$root" --output="$root/logs/fdq-%j.out" \
    --mem=16G --cpus-per-task=4 "$root/della/query_states.slurm" --fd "$FD61" --output "$QUERY" \
    --ruin-penalty 0 --ruin-threshold 0 --initial-wealth-mean "$MEAN" --initial-wealth-std "$SD")
echo "$out"
q_id=$(jobid "$out"); [[ -n $q_id ]] || { echo "Query-state submission failed" >&2; exit 4; }

# 4. FD comparison of the CRRA run
out=$(sbatch --dependency="afterok:$q_id:${fd_ids[0]}:${fd_ids[1]},afterany:${resume_ids[3]}" --job-name="$cname" \
    --chdir="$root" --output="$root/logs/fpfd-%j.out" --mem=16G --cpus-per-task=4 "$root/della/fp_fd_compare.slurm" \
    "$COMPARE" -- --fd "$FD31" "$FD41" "$FD61" --runs "$RCRRA" --query-states "$QUERY" --ruin-penalty 0 \
    --ruin-threshold 0 --initial-wealth-mean "$MEAN" --initial-wealth-std "$SD")
echo "$out"
c_id=$(jobid "$out"); [[ -n $c_id ]] || { echo "Comparison submission failed" >&2; exit 4; }

# 5. trajectory figures
out=$(sbatch --dependency="afterany:${resume_ids[0]}:${resume_ids[1]}:${resume_ids[2]}" --job-name="$p1name" \
    --chdir="$root" --output="$root/logs/fptraj-%j.out" "$root/della/plot_trajectories.slurm" --output "$PLOTS" \
    --runs "$RCARA" "$RCARAREL" "$RLIN")
echo "$out"
t1_id=$(jobid "$out"); [[ -n $t1_id ]] || { echo "Figure submission failed (CARA, linear)" >&2; exit 4; }
out=$(sbatch --dependency="afterok:${fd_ids[2]},afterany:${resume_ids[3]}" --job-name="$p2name" --chdir="$root" \
    --output="$root/logs/fptraj-%j.out" "$root/della/plot_trajectories.slurm" --output "$PLOTS" --runs "$RCRRA" \
    --fd "$FD61")
echo "$out"
t2_id=$(jobid "$out"); [[ -n $t2_id ]] || { echo "Figure submission failed (CRRA)" >&2; exit 4; }

echo "Submitted for $tag: FD ${fd_ids[*]} | runs ${fp_ids[*]} (CARA, CARA relative critics, linear, CRRA) | resumes ${resume_ids[*]} | query states $q_id | comparison $c_id | figures $t1_id $t2_id"
echo "Runs: $RCARA $RCARAREL $RLIN $RCRRA"
echo "Comparison: $COMPARE"
echo "Figures: $PLOTS"

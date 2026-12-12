#!/usr/bin/env bash
# Usage: bash della/submit_paper_setting_cara.sh [all|4|10]
# Package 20261210b: the CARA versions of the paper-setting games (della/paper_setting_names.py has the parameters), scaled
# critics; the CARA game has no low-wealth penalty (no penalty flag is passed, and the run refuses one):
#   block rate K' = PLAYERS x 90 / (1001 x 0.007) per 90 days (51.377 for four miners, 128.443 for ten), reward 3,
#   initial wealth N(90, 5^2), costs and absolute risk aversions by game:
#     A-align   costs 18 each, risk aversions 0.8 / 90 each (the paper's miner at wealth 90);
#     A-preset  costs 18 each, the CARA preset's risk aversions;
#     B-align   costs 18, 27, 22.5, 58.5 (ten: 18, ..., 27), risk aversions 0.2, 0.4, 0.6, 0.8 (ten: 0.2, ..., 0.8) / 90;
#     B-preset  the same costs, the CARA preset's risk aversions.
#   4    the four four-player games;  10   the four ten-player games;  all  both (the default).
# For each game: the run (main configuration: eta 0.5, 60 rounds, exp actors, mixed loss with label weight 0.03 and
# one-sided near-zero, random start, Sobolev beta 0.1 in physical coordinates, validated scores 2048 / 8192,
# initial-law monitor states, seed 0, scaled critics), resume jobs (afterany; two for four players, four for ten),
# and its trajectory figure against the analytic Nash in actor_trajectories_paper_setting_cara_v1 after the last resume job.
# The run itself reports its error against the analytic Nash (held-out final evaluation).
# Checks everything first: if any output exists or any of these jobs is queued or running, nothing is submitted.
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,17p' "$0" >&2; exit 2; }
[[ $# -le 1 ]] || usage
SET=${1:-all}
case $SET in all) SIZES=(4 10) ;; 4|10) SIZES=("$SET") ;; *) usage ;; esac
GAMES=(A-align A-preset B-align B-preset)
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
names() { python3 "$root/della/paper_setting_names.py" "$FD_ROOT" cara "$@"; }
job() { python3 "$root/della/paper_setting_names.py" job "$1" "$2"; }
PLOTS=$FD_ROOT/actor_trajectories_paper_setting_cara_v1

# Preflight for every run before anything is submitted.
to_check=()
for N in "${SIZES[@]}"; do
    for G in "${GAMES[@]}"; do
        RUN=$(names "$N" "$G" run)
        read -r -a FLAGS <<< "$(names "$N" "$G" flags)"
        if printf '%s\n' "${FLAGS[@]}" | grep -q '^--ruin-'; then
            echo "CARA $N $G: a penalty flag in the game flags; nothing submitted (the CARA game has no penalty)." >&2
            exit 2
        fi
        for path in "$RUN" "$PLOTS/$(basename "$RUN")_trajectories.png"; do
            if [[ -e $path ]]; then
                echo "$path exists; nothing submitted (outputs are never reused)." >&2
                exit 2
            fi
        done
        to_check+=("$(job fpd "$RUN")" "$(job fptraj "$PLOTS/$(basename "$RUN")")")
    done
done
for name in "${to_check[@]}"; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job named $name is already queued or running; nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done
echo "paper-setting CARA games (${SIZES[*]} players: ${GAMES[*]}), scaled critics; code $root"
jobid() { awk '/Submitted batch job/{print $4}' <<< "$1" | tail -n 1; }
mkdir -p "$root/logs"

options=(--actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided --actor-init random --sobolev-beta 0.1
         --sobolev-coordinates physical --score-validation-games 2048 --score-refresh-games 8192 --monitor-law initial
         --critic-form scaled)
main=(0.1 exp physical 2048 8192 0.03 one_sided 0.001 random mixed initial none 0.5 4 no)
summary=()
for N in "${SIZES[@]}"; do
    resumes=$(( N >= 10 ? 4 : 2 )) memory=$(( N >= 10 ? 20 : 12 ))
    for G in "${GAMES[@]}"; do
        RUN=$(names "$N" "$G" run)
        read -r -a FLAGS <<< "$(names "$N" "$G" flags)"
        flag() { local k; for (( k = 0; k < ${#FLAGS[@]}; k++ )); do [[ ${FLAGS[k]} != "$1" ]] || { echo "${FLAGS[k+1]}"; return; }; done; echo preset; }
        costs=$(flag --costs) gammas=$(flag --risk-aversions) reward=$(flag --reward) rate=$(flag --block-rate)
        mean=$(flag --initial-wealth-mean) sd=$(flag --initial-wealth-std)
        echo "CARA $N players, $G: costs $costs | risk aversions $gammas | reward $reward | block rate $rate | initial wealth N($mean, $sd^2)"
        out=$(bash "$root/della/submit_damped.sh" cara "$N" 0.5 60 "$RUN" 0 "${options[@]}" "${FLAGS[@]}" < /dev/null)
        echo "$out"
        id=$(jobid "$out"); [[ -n $id ]] || { echo "CARA $N $G: run submission failed" >&2; exit 4; }
        run_id=$id
        for (( k = 1; k <= resumes; k++ )); do
            out=$(sbatch --dependency="afterany:$id" --job-name="$(job fpd "$RUN")" --chdir="$root" \
                --output="$root/logs/fpd-%j.out" --cpus-per-task="$N" --mem="${memory}G" "$root/della/damped.slurm" \
                cara "$N" 0.5 60 "$RUN" 0 "${main[@]}" preset preset "$costs" "$gammas" "$mean" "$sd" scaled \
                --reward "$reward" --block-rate "$rate" --resume < /dev/null)
            echo "$out (resume of $id)"
            id=$(jobid "$out"); [[ -n $id ]] || { echo "CARA $N $G: resume submission failed" >&2; exit 4; }
        done
        out=$(sbatch --dependency="afterany:$id" --job-name="$(job fptraj "$PLOTS/$(basename "$RUN")")" \
            --chdir="$root" --output="$root/logs/fptraj-%j.out" "$root/della/plot_trajectories.slurm" \
            --output "$PLOTS" --runs "$RUN" < /dev/null)
        echo "$out"
        f_id=$(jobid "$out"); [[ -n $f_id ]] || { echo "CARA $N $G: figure submission failed" >&2; exit 4; }
        summary+=("${N}p $G: run $run_id, last resume $id, figure $f_id")
    done
done
echo "Submitted: ${summary[*]}"
for N in "${SIZES[@]}"; do for G in "${GAMES[@]}"; do echo "Run: $(names "$N" "$G" run)"; done; done
echo "Figures: $PLOTS"

#!/usr/bin/env bash
# Usage: bash della/submit_scaled_nopen.sh [all|w90|w1]
# Package 20261209b: the scaled critic (--critic-form scaled, package 20261209a) on the games without the low-wealth
# penalty that have not been run with it yet.
#   w90  initial wealth N(90, 5^2) (the games of package 20261208a):
#        1. ten-player CRRA, scaled critics, with two resume jobs, and its trajectory figure with the risk-neutral
#           Tullock efforts as an approximate reference (--tullock) in actor_trajectories_w90s5_v1.
#   w1   the wealth-one presets (CRRA: lognormal, mean 1, sd 0.5; CARA: N(1, 0.5^2)):
#        2. four-player CRRA game C without the penalty (M = 0), scaled critics, with one resume job, and its FD
#           comparison against the FD runs of package 20261203a on the query states of package 20261203b, the
#           states of the additive run fpg4_crra_eta05_mixed_phys_seed0_v1 in fp_fd_compare_crra_g0208_m1s05_v1;
#        3. ten-player CRRA without the penalty, scaled critics, with two resume jobs;
#        4. ten-player CARA, scaled critics, with two resume jobs;
#        and the trajectory figures of 2 (FD p61), 3 (no reference) and 4 (analytic Nash) in actor_trajectories_w1_v1.
#   all  both (the default).
# The ten-player linear games need no new run: there the scaled critic is the additive critic bit for bit.
# Everything else is the main configuration: eta 0.5, 60 rounds, exp actors, mixed loss (label weight 0.03,
# one-sided near-zero), random start, Sobolev beta 0.1 in physical coordinates, validated scores (2048 / 8192),
# initial-law monitor states, seed 0. Nothing is submitted if an output exists, an input is missing or a job of
# the same name is queued.
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,22p' "$0" >&2; exit 2; }
[[ $# -le 1 ]] || usage
SET=${1:-all}
[[ $SET == all || $SET == w90 || $SET == w1 ]] || usage
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
R90=$FD_ROOT/fpp10_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1
P90=$FD_ROOT/actor_trajectories_w90s5_v1
R4=$FD_ROOT/fpg4_crra_g0208_pen0_scaled_eta05_mixed_phys_seed0_v1
R10=$FD_ROOT/fpg10_crra_g0208_pen0_scaled_eta05_mixed_phys_seed0_v1
RC=$FD_ROOT/fpp10_cara_scaled_eta05_mixed_seed0_v1
FD31=$FD_ROOT/fd_general_4p_g0208_p31_m64_v1
FD41=$FD_ROOT/fd_general_4p_g0208_p41_m64_v1
FD61=$FD_ROOT/fd_general_4p_g0208_p61_m128_v1
QUERY=$FD_ROOT/fd_query_states_g0208_m1s05_p61.pt
COMPARE=$FD_ROOT/fp_fd_compare_crra_g0208_m1s05_pen0_scaled_v1
P1=$FD_ROOT/actor_trajectories_w1_v1
w90=yes w1=yes
[[ $SET != w1 ]] || w90=no
[[ $SET != w90 ]] || w1=no

needed=() outputs=()
[[ $w90 == no ]] || outputs+=("$R90")
if [[ $w1 == yes ]]; then
    needed+=("$FD31/summary.json" "$FD41/summary.json" "$FD61/summary.json" "$QUERY")
    outputs+=("$R4" "$R10" "$RC" "$COMPARE")
fi
for path in ${needed[@]+"${needed[@]}"}; do
    [[ -e $path ]] || { echo "$path is missing (the complete FD runs of package 20261203a and the query states of package 20261203b are needed); nothing submitted." >&2; exit 2; }
done
for path in "${outputs[@]}"; do
    if [[ -e $path ]]; then
        echo "$path exists; nothing submitted (outputs are never reused)." >&2
        exit 2
    fi
done
job() { python3 "$root/della/wealth_names.py" job "$1" "$2"; }
names=()
[[ $w90 == no ]] || names+=("$(job fpd "$R90")" "$(job fptraj "$P90/crra10_scaled")")
if [[ $w1 == yes ]]; then
    names+=("$(job fpd "$R4")" "$(job fpd "$R10")" "$(job fpd "$RC")" "$(job fpfd "$COMPARE")"
            "$(job fptraj "$P1/crra4_scaled")" "$(job fptraj "$P1/crra10_scaled")" "$(job fptraj "$P1/cara10_scaled")")
fi
for name in "${names[@]}"; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job named $name is already queued or running; nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done
echo "Scaled critics without the low-wealth penalty ($SET); code $root"
jobid() { awk '/Submitted batch job/{print $4}' <<< "$1" | tail -n 1; }
mkdir -p "$root/logs"

options=(--actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided --actor-init random --sobolev-beta 0.1
         --sobolev-coordinates physical --score-validation-games 2048 --score-refresh-games 8192 --monitor-law initial
         --critic-form scaled)
main=(0.1 exp physical 2048 8192 0.03 one_sided 0.001 random mixed initial none 0.5 4 no)
resume() {          # MODEL PLAYERS OUTPUT PENALTY THRESHOLD WEALTH_MEAN WEALTH_STD AFTER: a resume job, after job AFTER
    local memory=$(( $2 >= 10 ? 20 : 12 ))
    sbatch --dependency="afterany:$8" --job-name="$(job fpd "$3")" --chdir="$root" --output="$root/logs/fpd-%j.out" \
        --cpus-per-task="$2" --mem="${memory}G" "$root/della/damped.slurm" "$1" "$2" 0.5 60 "$3" 0 "${main[@]}" "$4" "$5" \
        preset preset "$6" "$7" scaled --resume < /dev/null
}
run() {             # LABEL RESUMES MODEL PLAYERS OUTPUT PENALTY THRESHOLD WEALTH_MEAN WEALTH_STD [submit_damped flags]:
    local label=$1 resumes=$2 model=$3 players=$4 output=$5 penalty=$6 threshold=$7 mean=$8 sd=$9 out id k
    shift 9         # the first job and RESUMES resume jobs; sets LAST to the last job
    out=$(bash "$root/della/submit_damped.sh" "$model" "$players" 0.5 60 "$output" 0 "${options[@]}" "$@" < /dev/null)
    echo "$out"
    id=$(jobid "$out"); [[ -n $id ]] || { echo "$label: submission failed" >&2; exit 4; }
    for (( k = 1; k <= resumes; k++ )); do
        out=$(resume "$model" "$players" "$output" "$penalty" "$threshold" "$mean" "$sd" "$id"); echo "$out (resume of $id)"
        id=$(jobid "$out"); [[ -n $id ]] || { echo "$label: resume submission failed" >&2; exit 4; }
    done
    LAST=$id
}
figure() {          # NAME AFTER plot_actor_trajectories flags: a figure job after job AFTER; sets FIG
    local name=$1 after=$2 out
    shift 2
    out=$(sbatch --dependency="afterany:$after" --job-name="$name" --chdir="$root" --output="$root/logs/fptraj-%j.out" \
        "$root/della/plot_trajectories.slurm" "$@" < /dev/null)
    echo "$out"
    FIG=$(jobid "$out"); [[ -n $FIG ]] || { echo "Figure submission failed ($name)" >&2; exit 4; }
}

summary=()
if [[ $w90 == yes ]]; then
    run 'ten-player CRRA, N(90, 5^2)' 2 crra 10 "$R90" 0 0 90 5 --ruin-penalty 0 --ruin-threshold 0 \
        --initial-wealth-mean 90 --initial-wealth-std 5
    a=$LAST
    figure "$(job fptraj "$P90/crra10_scaled")" "$a" --output "$P90" --runs "$R90" --tullock
    summary+=("w90: CRRA-10 last job $a, figure $FIG")
fi
if [[ $w1 == yes ]]; then
    run 'four-player CRRA, wealth one' 1 crra 4 "$R4" 0 0 preset preset --ruin-penalty 0 --ruin-threshold 0
    b=$LAST
    out=$(sbatch --dependency="afterany:$b" --job-name="$(job fpfd "$COMPARE")" --chdir="$root" \
        --output="$root/logs/fpfd-%j.out" --mem=16G --cpus-per-task=4 "$root/della/fp_fd_compare.slurm" "$COMPARE" -- \
        --fd "$FD31" "$FD41" "$FD61" --runs "$R4" --query-states "$QUERY" --ruin-penalty 0 --ruin-threshold 0 < /dev/null)
    echo "$out"
    f=$(jobid "$out"); [[ -n $f ]] || { echo "Comparison submission failed" >&2; exit 4; }
    figure "$(job fptraj "$P1/crra4_scaled")" "$b" --output "$P1" --runs "$R4" --fd "$FD61"
    summary+=("w1: CRRA-4 last job $b, FD comparison $f, figure $FIG")
    run 'ten-player CRRA, wealth one' 2 crra 10 "$R10" 0 0 preset preset --ruin-penalty 0 --ruin-threshold 0
    c=$LAST
    figure "$(job fptraj "$P1/crra10_scaled")" "$c" --output "$P1" --runs "$R10"
    summary+=("w1: CRRA-10 last job $c, figure $FIG")
    run 'ten-player CARA, wealth one' 2 cara 10 "$RC" preset preset preset preset
    d=$LAST
    figure "$(job fptraj "$P1/cara10_scaled")" "$d" --output "$P1" --runs "$RC"
    summary+=("w1: CARA-10 last job $d, figure $FIG")
fi
echo "Submitted: ${summary[*]}"
[[ $w90 == no ]] || echo "Run (w90): $R90; figure in $P90"
if [[ $w1 == yes ]]; then
    echo "Runs (w1): $R4 $R10 $RC"
    echo "Comparison: $COMPARE (additive run: fp_fd_compare_crra_g0208_m1s05_v1, same FD and query states)"
    echo "Figures (w1): $P1"
fi

#!/usr/bin/env bash
# Usage: bash della/submit_scaled_w90.sh [CRRA10_LAST_JOB]
# Package 20261209a: the scaled critic (--critic-form scaled: V = g + s (T - t) N, s = g'(x) / g'(xbar), one critic for
# every model) on the wealth-90 games of package 20261208a, against the references of that package:
#   1. ten-player CARA, scaled critics, with two resume jobs (the analytic Nash is its reference);
#   2. four-player CRRA without the penalty (M = 0), scaled critics, with one resume job;
#   3. the FD comparison of both four-player CRRA runs (additive, of 20261208a, and scaled) against the FD runs and the
#      query states of 20261208a;
#   4. the trajectory figures of both new runs (CARA: analytic Nash; CRRA: FD) into actor_trajectories_w90s5_v1;
#   5. with CRRA10_LAST_JOB (the last job of the ten-player CRRA run of 20261208a, e.g. its second resume): the
#      trajectory figure of that run with the risk-neutral Tullock efforts as an approximate reference (--tullock),
#      after that job (at once if it has left the queue).
# The ten-player linear game needs no new run: there the scaled critic is the additive critic bit for bit.
# Everything else is the main configuration of 20261208a: eta 0.5, 60 rounds, exp actors, mixed loss (label weight
# 0.03, one-sided near-zero), random start, Sobolev beta 0.1 in physical coordinates, validated scores (2048 / 8192),
# initial-law monitor states, seed 0, initial wealth N(90, 5^2).
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
[[ $# -le 1 ]] || { sed -n '2,17p' "$0" >&2; exit 2; }
LAST10=${1:-}
[[ -z $LAST10 || $LAST10 =~ ^[0-9]+$ ]] || { echo "CRRA10_LAST_JOB must be a job number" >&2; exit 2; }
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
MEAN=90 SD=5
RCARA=$FD_ROOT/fpp10_cara_w90s5_scaled_eta05_mixed_seed0_v1
RCRRA=$FD_ROOT/fpg4_crra_g0208_pen0_w90s5_scaled_eta05_mixed_phys_seed0_v1
OLD_CRRA=$FD_ROOT/fpg4_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1
CRRA10=$FD_ROOT/fpp10_crra_g0208_pen0_w90s5_eta05_mixed_phys_seed0_v1
FD31=$FD_ROOT/fd_general_4p_g0208_pen0_w90s5_p31_m64_v1
FD41=$FD_ROOT/fd_general_4p_g0208_pen0_w90s5_p41_m64_v1
FD61=$FD_ROOT/fd_general_4p_g0208_pen0_w90s5_p61_m128_v1
QUERY=$FD_ROOT/fd_query_states_g0208_w90s5_pen0_p61.pt
COMPARE=$FD_ROOT/fp_fd_compare_crra_g0208_w90s5_pen0_scaled_v1
PLOTS=$FD_ROOT/actor_trajectories_w90s5_v1
needed=("$FD31" "$FD41" "$FD61" "$QUERY" "$OLD_CRRA")
[[ -z $LAST10 ]] || needed+=("$CRRA10")
for path in "${needed[@]}"; do
    [[ -e $path ]] || { echo "$path is missing (an output of package 20261208a); nothing submitted." >&2; exit 2; }
done
for path in "$RCARA" "$RCRRA" "$COMPARE"; do
    if [[ -e $path ]]; then
        echo "$path exists; nothing submitted (outputs are never reused)." >&2
        exit 2
    fi
done
job() { python3 "$root/della/wealth_names.py" job "$1" "$2"; }
cname=$(job fpfd "$COMPARE") p1name=$(job fptraj "$PLOTS/cara_scaled") p2name=$(job fptraj "$PLOTS/crra_scaled")
p3name=$(job fptraj "$PLOTS/crra10_tullock")
for name in "$cname" "$p1name" "$p2name" "$p3name" "$(job fpd "$RCARA")" "$(job fpd "$RCRRA")"; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job named $name is already queued or running; nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done
echo "Scaled critics on initial wealth N($MEAN, $SD^2); code $root"
jobid() { awk '/Submitted batch job/{print $4}' <<< "$1" | tail -n 1; }
mkdir -p "$root/logs"

options=(--actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided --actor-init random --sobolev-beta 0.1
         --sobolev-coordinates physical --score-validation-games 2048 --score-refresh-games 8192 --monitor-law initial
         --initial-wealth-mean "$MEAN" --initial-wealth-std "$SD" --critic-form scaled)
main=(0.1 exp physical 2048 8192 0.03 one_sided 0.001 random mixed initial none 0.5 4 no)
resume() {          # MODEL PLAYERS OUTPUT PENALTY THRESHOLD AFTER: a resume job of the run, after job AFTER
    local memory=$(( $2 >= 10 ? 20 : 12 ))
    sbatch --dependency="afterany:$6" --job-name="$(job fpd "$3")" --chdir="$root" --output="$root/logs/fpd-%j.out" \
        --cpus-per-task="$2" --mem="${memory}G" "$root/della/damped.slurm" "$1" "$2" 0.5 60 "$3" 0 "${main[@]}" "$4" "$5" \
        preset preset "$MEAN" "$SD" scaled --resume < /dev/null
}

out=$(bash "$root/della/submit_damped.sh" cara 10 0.5 60 "$RCARA" 0 "${options[@]}" < /dev/null)
echo "$out"
c1=$(jobid "$out"); [[ -n $c1 ]] || { echo "CARA submission failed" >&2; exit 4; }
out=$(resume cara 10 "$RCARA" preset preset "$c1"); echo "$out (resume of $c1)"
c2=$(jobid "$out"); [[ -n $c2 ]] || { echo "CARA resume submission failed" >&2; exit 4; }
out=$(resume cara 10 "$RCARA" preset preset "$c2"); echo "$out (resume of $c2)"
c3=$(jobid "$out"); [[ -n $c3 ]] || { echo "CARA resume submission failed" >&2; exit 4; }

out=$(bash "$root/della/submit_damped.sh" crra 4 0.5 60 "$RCRRA" 0 "${options[@]}" --ruin-penalty 0 --ruin-threshold 0 \
    < /dev/null)
echo "$out"
r1=$(jobid "$out"); [[ -n $r1 ]] || { echo "CRRA submission failed" >&2; exit 4; }
out=$(resume crra 4 "$RCRRA" 0 0 "$r1"); echo "$out (resume of $r1)"
r2=$(jobid "$out"); [[ -n $r2 ]] || { echo "CRRA resume submission failed" >&2; exit 4; }

out=$(sbatch --dependency="afterany:$r2" --job-name="$cname" --chdir="$root" --output="$root/logs/fpfd-%j.out" \
    --mem=16G --cpus-per-task=4 "$root/della/fp_fd_compare.slurm" "$COMPARE" -- --fd "$FD31" "$FD41" "$FD61" \
    --runs "$OLD_CRRA" "$RCRRA" --query-states "$QUERY" --ruin-penalty 0 --ruin-threshold 0 \
    --initial-wealth-mean "$MEAN" --initial-wealth-std "$SD" < /dev/null)
echo "$out"
f_id=$(jobid "$out"); [[ -n $f_id ]] || { echo "Comparison submission failed" >&2; exit 4; }

out=$(sbatch --dependency="afterany:$c3" --job-name="$p1name" --chdir="$root" --output="$root/logs/fptraj-%j.out" \
    "$root/della/plot_trajectories.slurm" --output "$PLOTS" --runs "$RCARA" < /dev/null)
echo "$out"
t1=$(jobid "$out"); [[ -n $t1 ]] || { echo "Figure submission failed (CARA)" >&2; exit 4; }
out=$(sbatch --dependency="afterany:$r2" --job-name="$p2name" --chdir="$root" --output="$root/logs/fptraj-%j.out" \
    "$root/della/plot_trajectories.slurm" --output "$PLOTS" --runs "$RCRRA" --fd "$FD61" < /dev/null)
echo "$out"
t2=$(jobid "$out"); [[ -n $t2 ]] || { echo "Figure submission failed (CRRA)" >&2; exit 4; }
t3=none
if [[ -n $LAST10 ]]; then
    dependency=()
    if squeue -h -j "$LAST10" -o '%i' < /dev/null 2> /dev/null | grep -q .; then
        dependency=(--dependency="afterany:$LAST10")
    fi
    out=$(sbatch ${dependency[@]+"${dependency[@]}"} --job-name="$p3name" --chdir="$root" \
        --output="$root/logs/fptraj-%j.out" "$root/della/plot_trajectories.slurm" --output "$PLOTS" --runs "$CRRA10" \
        --tullock < /dev/null)
    echo "$out ${dependency[*]:-(no dependency: job $LAST10 has left the queue)}"
    t3=$(jobid "$out"); [[ -n $t3 ]] || { echo "Figure submission failed (ten-player CRRA)" >&2; exit 4; }
fi

echo "Submitted: CARA $c1 (resumes $c2 $c3) | CRRA $r1 (resume $r2) | FD comparison $f_id | figures $t1 $t2 $t3"
echo "Runs: $RCARA $RCRRA"
echo "Comparison: $COMPARE (the additive run of 20261208a and the scaled run)"
echo "Figures: $PLOTS"

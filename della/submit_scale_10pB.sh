#!/usr/bin/env bash
# Usage: bash della/submit_scale_10pB.sh [SPREAD]
# Package 20261211a (added 12-11 afternoon, in place of the ten-player A-align reruns of submit_scale_reruns.sh):
# the ten-player CARA B-align game (heterogeneous: costs 18, 19, ..., 27, absolute risk aversions (0.2, ..., 0.8) / 90;
# Nash: seven miners) with wider standardized wealth inputs (x - 90) / SPREAD (default 40), for the critics only
# (tag cws<SPREAD>) and for every network (tag nws<SPREAD>), eta 0.5 (stable for this game: spectral radius 0.74), 60
# rounds; everything else as the original run fpp10_cara_paperB_galign_scaled_eta05_mixed_seed0_v1. Each run with
# seven resume jobs (about 1.1 h per round) and its trajectory figure against the analytic Nash. Checks everything
# first: if any output exists or any of these jobs is queued or running, nothing is submitted.
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,9p' "$0" >&2; exit 2; }
[[ $# -le 1 ]] || usage
SET=10B SPREAD_VALUE=${1:-40}
if [[ $SPREAD_VALUE == auto ]]; then
    S=auto
elif python3 -c 'import math, sys; v = float(sys.argv[1]); sys.exit(0 if math.isfinite(v) and v > 0 else 1)' "$SPREAD_VALUE" 2>/dev/null; then
    S=$(python3 -c 'import sys; print(format(float(sys.argv[1]), "g").replace(".", "p"))' "$SPREAD_VALUE")
else
    echo "SPREAD must be a positive number or auto, got $SPREAD_VALUE" >&2; exit 2
fi
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
names() { python3 "$root/della/paper_setting_names.py" "$FD_ROOT" "$@"; }
job() { python3 "$root/della/paper_setting_names.py" job "$1" "$2"; }
CARA_PLOTS=$FD_ROOT/actor_trajectories_paper_setting_cara_v1

base_run() {   # MODEL PLAYERS GAME -> the original run folder
    if [[ $1 == cara ]]; then names cara "$2" "$3" run; else read -r -a n <<< "$(names "$3" names)"; echo "${n[8]}"; fi
}
variant_run() {   # ORIGINAL TAG ETA -> the rerun folder
    local insert
    if [[ $3 == 0.5 ]]; then insert="_$2_eta05_"; elif [[ $2 == eta036 ]]; then insert=_eta036_; else insert="_${2%_eta036}_eta036_"; fi
    [[ $1 == *_eta05_* ]] || { echo "unexpected run name $1" >&2; exit 2; }
    echo "${1/_eta05_/$insert}"
}

# MODEL PLAYERS GAME TAG SPREAD_FLAG BETA ETA: the reruns (SPREAD_FLAG none: inputs as before).
RUNS=("cara 10 B-align cws$S --critic-wealth-spread 0.1 0.5"
      "cara 10 B-align nws$S --network-wealth-spread 0.1 0.5")

# Preflight for every run before anything is submitted.
to_check=()
for entry in "${RUNS[@]}"; do
    read -r MODEL N G TAG SPREAD BETA ETA <<< "$entry"
    RUN=$(variant_run "$(base_run "$MODEL" "$N" "$G")" "$TAG" "$ETA")
    if [[ $MODEL == cara ]]; then PLOTS=$CARA_PLOTS; else read -r -a n <<< "$(names "$G" names)"; PLOTS=${n[9]}; fi
    for path in "$RUN" "$PLOTS/$(basename "$RUN")_trajectories.png"; do
        if [[ -e $path ]]; then
            echo "$path exists; nothing submitted (outputs are never reused)." >&2
            exit 2
        fi
    done
    to_check+=("$(job fpd "$RUN")" "$(job fptraj "$PLOTS/$(basename "$RUN")")")
done
for name in "${to_check[@]}"; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job named $name is already queued or running; nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done
echo "Ten-player CARA B-align reruns with wider wealth inputs (${#RUNS[@]} runs, SPREAD $SPREAD_VALUE); code $root"
jobid() { awk '/Submitted batch job/{print $4}' <<< "$1" | tail -n 1; }
mkdir -p "$root/logs"

summary=()
declare -A last_of            # CRRA game -> the last resume job ids of its reruns
for entry in "${RUNS[@]}"; do
    read -r MODEL N G TAG SPREAD BETA ETA <<< "$entry"
    RUN=$(variant_run "$(base_run "$MODEL" "$N" "$G")" "$TAG" "$ETA")
    resumes=$(( N >= 10 ? 7 : 2 )) memory=$(( N >= 10 ? 20 : 12 ))
    if [[ $MODEL == cara ]]; then
        read -r -a FLAGS <<< "$(names cara "$N" "$G" flags)"
        penalty=(preset preset) cap=() PLOTS=$CARA_PLOTS figure_ref=()
    else
        read -r tag XMIN XMAX FD31 FD41 FD61 QUERY COMPARE ORIGINAL PLOTS <<< "$(names "$G" names)"
        read -r -a FLAGS <<< "$(names "$G" flags)"
        penalty=(0 0) cap=(--exp-cap 500) figure_ref=(--fd "$FD61")
    fi
    flag() { local k; for (( k = 0; k < ${#FLAGS[@]}; k++ )); do [[ ${FLAGS[k]} != "$1" ]] || { echo "${FLAGS[k+1]}"; return; }; done; echo preset; }
    costs=$(flag --costs) gammas=$(flag --risk-aversions) reward=$(flag --reward) rate=$(flag --block-rate)
    mean=$(flag --initial-wealth-mean) sd=$(flag --initial-wealth-std)
    spread=()
    [[ $SPREAD == none ]] || spread=("$SPREAD" "$SPREAD_VALUE")
    options=(--actor exp --actor-latent-weight 0.03 --exp-near-zero one_sided --actor-init random
             --sobolev-beta "$BETA" --sobolev-coordinates physical --score-validation-games 2048
             --score-refresh-games 8192 --monitor-law initial --critic-form scaled ${cap[@]+"${cap[@]}"} ${spread[@]+"${spread[@]}"})
    main=("$BETA" exp physical 2048 8192 0.03 one_sided 0.001 random mixed initial none 0.5 4 no)
    echo "$MODEL $N players, $G, $TAG: eta $ETA | Sobolev beta $BETA | wealth inputs ${spread[*]:-as before} | costs $costs | risk aversions $gammas | reward $reward | block rate $rate | initial wealth N($mean, $sd^2)"
    out=$(bash "$root/della/submit_damped.sh" "$MODEL" "$N" "$ETA" 60 "$RUN" 0 "${options[@]}" "${FLAGS[@]}" < /dev/null)
    echo "$out"
    id=$(jobid "$out"); [[ -n $id ]] || { echo "$MODEL $N $G $TAG: run submission failed" >&2; exit 4; }
    run_id=$id
    for (( k = 1; k <= resumes; k++ )); do
        out=$(sbatch --dependency="afterany:$id" --job-name="$(job fpd "$RUN")" --chdir="$root" \
            --output="$root/logs/fpd-%j.out" --cpus-per-task="$N" --mem="${memory}G" "$root/della/damped.slurm" \
            "$MODEL" "$N" "$ETA" 60 "$RUN" 0 "${main[@]}" "${penalty[@]}" "$costs" "$gammas" "$mean" "$sd" scaled \
            --reward "$reward" --block-rate "$rate" ${cap[@]+"${cap[@]}"} ${spread[@]+"${spread[@]}"} --resume < /dev/null)
        echo "$out (resume of $id)"
        id=$(jobid "$out"); [[ -n $id ]] || { echo "$MODEL $N $G $TAG: resume submission failed" >&2; exit 4; }
    done
    out=$(sbatch --dependency="afterany:$id" --job-name="$(job fptraj "$PLOTS/$(basename "$RUN")")" \
        --chdir="$root" --output="$root/logs/fptraj-%j.out" "$root/della/plot_trajectories.slurm" \
        --output "$PLOTS" --runs "$RUN" ${figure_ref[@]+"${figure_ref[@]}"} < /dev/null)
    echo "$out"
    f_id=$(jobid "$out"); [[ -n $f_id ]] || { echo "$MODEL $N $G $TAG: figure submission failed" >&2; exit 4; }
    [[ $MODEL != crra ]] || last_of[$G]="${last_of[$G]:+${last_of[$G]}:}$id"
    summary+=("${N}p $MODEL $G $TAG: run $run_id, last resume $id, figure $f_id")
done
echo "Submitted: ${summary[*]}"
for entry in "${RUNS[@]}"; do
    read -r MODEL N G TAG SPREAD BETA ETA <<< "$entry"
    echo "Run: $(variant_run "$(base_run "$MODEL" "$N" "$G")" "$TAG" "$ETA")"
done

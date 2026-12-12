#!/usr/bin/env bash
# Usage: bash della/submit_scale_reruns.sh [all|4|10] [SPREAD]
# Package 20261211a: reruns of the paper-setting games with wider standardized wealth inputs, (x - 90) / SPREAD
# instead of (x - 90) / 5 (the initial sd), for the critics only (--critic-wealth-spread SPREAD, tag cws<SPREAD>) or
# for every network (--network-wealth-spread SPREAD, tag nws<SPREAD>). SPREAD is a positive number (25 -> tag cws25,
# 12.5 -> cws12p5) or auto (the default; sqrt(5^2 + 3^2 K' / n) = 11.86, fictitious_play.scale_spread; tag
# cwsauto). Everything else is the configuration of the original runs (della/submit_paper_setting.sh, submit_paper_setting_cara.sh:
# 60 rounds, exp actors, mixed loss, random start, Sobolev beta 0.1 in physical coordinates, validated scores
# 2048 / 8192, initial-law monitor states, seed 0, scaled critics; CRRA also --exp-cap 500 and no penalty):
#   4   four players, eta 0.5 (tags for SPREAD auto):
#         CARA B-align  cwsauto, nwsauto          CARA A-align  cwsauto, nwsauto
#         CRRA B        cwsauto, nwsauto, cwsauto_b0 (Sobolev beta 0)
#         CRRA A        cwsauto, nwsauto
#       each with two resume jobs and its trajectory figure; for each CRRA game one FD comparison of the original
#       run and its reruns (the FD runs and query states of package 20261210a), after the last resume jobs, in
#       fp_fd_compare_crra_paper{A,B}_pen0_scaled_spread<SPREAD>_v1;
#   10  ten players, CARA A-align with eta 0.36 (the damping 4 (n - 1) / n^2 at which the symmetric mode of ten
#       equal miners is stable; 0.5 diverges): eta036 (inputs as before) and cwsauto_eta036, each with seven resume
#       jobs (about 1.3 h per round, 60 rounds) and its trajectory figure;
#   all  both (the default).
# Run folders: the original run's name with _eta05_ replaced by _<tag>_eta05_ (or _eta036_, _cws<SPREAD>_eta036_),
# under FD_ROOT; the eta036 run without wider inputs is submitted once (skipped when it exists or is queued).
# Checks everything first: if any output exists, an FD input is missing, or any of these jobs is queued or
# running, nothing is submitted.
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,24p' "$0" >&2; exit 2; }
[[ $# -le 2 ]] || usage
SET=${1:-all} SPREAD_VALUE=${2:-auto}
case $SET in all|4|10) ;; *) usage ;; esac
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
RUNS=()
if [[ $SET != 10 ]]; then
    RUNS+=("cara 4 B-align cws$S --critic-wealth-spread 0.1 0.5"
           "cara 4 B-align nws$S --network-wealth-spread 0.1 0.5"
           "cara 4 A-align cws$S --critic-wealth-spread 0.1 0.5"
           "cara 4 A-align nws$S --network-wealth-spread 0.1 0.5"
           "crra 4 B cws$S --critic-wealth-spread 0.1 0.5"
           "crra 4 B nws$S --network-wealth-spread 0.1 0.5"
           "crra 4 B cws${S}_b0 --critic-wealth-spread 0 0.5"
           "crra 4 A cws$S --critic-wealth-spread 0.1 0.5"
           "crra 4 A nws$S --network-wealth-spread 0.1 0.5")
fi
if [[ $SET != 4 ]]; then
    RUNS+=("cara 10 A-align cws${S}_eta036 --critic-wealth-spread 0.1 0.36")
    # eta 0.36 with the inputs as before: once for every SPREAD (skipped when its output exists or its job runs).
    plain=$(variant_run "$(base_run cara 10 A-align)" eta036 0.36)
    if [[ -e $plain ]] || squeue -u "$USER" -h -n "$(job fpd "$plain")" -o '%i' < /dev/null | grep -q .; then
        echo "Skipping $plain (it exists or is queued: submitted with another SPREAD)."
    else
        RUNS+=("cara 10 A-align eta036 none 0.1 0.36")
    fi
fi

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
if [[ $SET != 10 ]]; then
    for G in A B; do
        read -r tag XMIN XMAX FD31 FD41 FD61 QUERY COMPARE RUN PLOTS <<< "$(names "$G" names)"
        for path in "$FD31" "$FD41" "$FD61"; do
            [[ -f $path/summary.json ]] || { echo "FD run $path not found or not complete; nothing submitted." >&2; exit 2; }
        done
        [[ -f $QUERY ]] || { echo "Query states $QUERY not found; nothing submitted." >&2; exit 2; }
        [[ -f $RUN/checkpoint.pt ]] || { echo "Original run $RUN not found; nothing submitted." >&2; exit 2; }
        SCOMPARE=${COMPARE%_v1}_spread${S}_v1
        [[ ! -e $SCOMPARE ]] || { echo "$SCOMPARE exists; nothing submitted (outputs are never reused)." >&2; exit 2; }
        to_check+=("$(job fpfd "$SCOMPARE")")
    done
fi
for name in "${to_check[@]}"; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job named $name is already queued or running; nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done
echo "paper-setting reruns with wider wealth inputs (${#RUNS[@]} runs, set $SET); code $root"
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
if [[ $SET != 10 ]]; then
    for G in A B; do
        read -r tag XMIN XMAX FD31 FD41 FD61 QUERY COMPARE ORIGINAL PLOTS <<< "$(names "$G" names)"
        read -r -a FLAGS <<< "$(names "$G" flags)"
        SCOMPARE=${COMPARE%_v1}_spread${S}_v1
        runs=("$ORIGINAL")
        for entry in "${RUNS[@]}"; do
            read -r MODEL N GG TAG SPREAD BETA ETA <<< "$entry"
            [[ $MODEL == crra && $GG == "$G" ]] && runs+=("$(variant_run "$ORIGINAL" "$TAG" "$ETA")")
        done
        out=$(sbatch --dependency="afterany:${last_of[$G]}" --job-name="$(job fpfd "$SCOMPARE")" --chdir="$root" \
            --output="$root/logs/fpfd-%j.out" --mem=16G --cpus-per-task=4 "$root/della/fp_fd_compare.slurm" \
            "$SCOMPARE" -- --fd "$FD31" "$FD41" "$FD61" --runs "${runs[@]}" --query-states "$QUERY" "${FLAGS[@]}" < /dev/null)
        echo "$out"
        c_id=$(jobid "$out"); [[ -n $c_id ]] || { echo "CRRA $G: comparison submission failed" >&2; exit 4; }
        summary+=("CRRA $G comparison $c_id -> $SCOMPARE")
    done
fi
echo "Submitted: ${summary[*]}"
for entry in "${RUNS[@]}"; do
    read -r MODEL N G TAG SPREAD BETA ETA <<< "$entry"
    echo "Run: $(variant_run "$(base_run "$MODEL" "$N" "$G")" "$TAG" "$ETA")"
done

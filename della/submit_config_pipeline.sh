#!/usr/bin/env bash
# Usage: bash della/submit_config_pipeline.sh --costs C1,C2,C3,C4 --risk-aversions G1,G2,G3,G4 [M L]
#   One four-player general CRRA configuration end to end (package 20261204c), linked by Slurm dependencies:
#     1. its three FD runs (della/submit_fd_penalty.sh: p31 m64, p41 m64, p61 m128),
#     2. the main fictitious-play run (della/submit_damped.sh: eta 0.5, 60 rounds, exp actors, label weight 0.03,
#        one-sided near-zero, random start, Sobolev beta 0.1 in physical coordinates, validated score 2048 / 8192,
#        initial-law monitor states, seed 0) to FD_ROOT/fpg4_crra_{game}_{pen}_eta05_mixed_phys_seed0_v1,
#     3. its query states, after p61 (afterok),
#     4. the FD comparison of the run, after the query states, the run, p31 and p41 (afterok), to
#        FD_ROOT/fp_fd_compare_crra_{game}_m1s05_{pen}_v1.
#   Names from della/game_names.py; M L default 10 0.2. Everything is checked first: if any output exists (an FD
#   folder that is not empty) or has a job queued or running, nothing is submitted. The preset costs and risk
#   aversions (the game of package 20261204a, whose runs exist) are refused.
#   If an FD run or the fictitious-play run pauses (both at 11 h), the jobs after it fail or wait with
#   DependencyNeverSatisfied: resume the paused job, scancel the waiting ones and submit the query states and the
#   comparison with della/submit_query_states.sh and della/submit_fp_fd_compare.sh.
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,16p' "$0" >&2; exit 2; }
costs='' gammas=''
while [[ $# -gt 0 && $1 == --* ]]; do
    case $1 in
        --costs) [[ $# -ge 2 ]] || usage; costs=$2; shift 2 ;;
        --risk-aversions) [[ $# -ge 2 ]] || usage; gammas=$2; shift 2 ;;
        *) usage ;;
    esac
done
[[ -n $costs && -n $gammas && $# -le 2 ]] || usage
[[ $# -eq 0 || $# -eq 2 ]] || usage
M_IN=${1:-10} L_IN=${2:-0.2}
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
names=$(python3 "$root/della/game_names.py" "$FD_ROOT" "$M_IN" "$L_IN" "$costs" "$gammas" names)
read -r M L C G tag FD31 FD41 FD61 QUERY COMPARE RUN <<< "$names"
if [[ $tag == g0208_* ]]; then
    echo "The preset costs and risk aversions (game of package 20261204a) are refused: its runs exist." >&2
    exit 2
fi
rows=$(python3 "$root/della/game_names.py" "$FD_ROOT" "$M_IN" "$L_IN" "$costs" "$gammas" fd)
for path in "$RUN" "$QUERY" "$COMPARE"; do
    if [[ -e $path ]]; then
        echo "$path exists; nothing submitted (outputs are never reused)." >&2
        exit 2
    fi
done
qname=$(python3 "$root/della/game_names.py" job fdq "$QUERY")
cname=$(python3 "$root/della/game_names.py" job fpfd "$COMPARE")
rname=$(python3 "$root/della/game_names.py" job fpd "$RUN")
names_to_check=("$qname" "$cname" "$rname")
while read -r output mem cpus points steps name; do names_to_check+=("$name"); done <<< "$rows"
for name in "${names_to_check[@]}"; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job named $name is already queued or running; nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done
echo "Game: costs $C, risk aversions $G, low-wealth penalty M = $M below L = $L (tag $tag)"
jobid() { awk '/Submitted batch job/{print $4}' <<< "$1" | tail -n 1; }
fd_ids=()
while read -r output mem cpus points steps name; do
    out=$(bash "$root/della/submit_fd_general.sh" "$output" "$mem" "$cpus" -- --points "$points" \
        --time-steps "$steps" --ruin-penalty "$M" --ruin-threshold "$L" --costs "$C" --risk-aversions "$G" < /dev/null)
    echo "$out"
    id=$(jobid "$out"); [[ -n $id ]] || { echo "FD submission failed for $output" >&2; exit 4; }
    fd_ids+=("$id")
done <<< "$rows"
out=$(bash "$root/della/submit_damped.sh" crra 4 0.5 60 "$RUN" 0 --actor exp --actor-latent-weight 0.03 \
    --exp-near-zero one_sided --actor-init random --sobolev-beta 0.1 --sobolev-coordinates physical \
    --score-validation-games 2048 --score-refresh-games 8192 --monitor-law initial --ruin-penalty "$M" \
    --ruin-threshold "$L" --costs "$C" --risk-aversions "$G" < /dev/null)
echo "$out"
fp_id=$(jobid "$out"); [[ -n $fp_id ]] || { echo "Fictitious-play submission failed" >&2; exit 4; }
mkdir -p "$root/logs"
out=$(sbatch --dependency="afterok:${fd_ids[2]}" --job-name="$qname" --chdir="$root" --output="$root/logs/fdq-%j.out" \
    --mem=16G --cpus-per-task=4 "$root/della/query_states.slurm" --fd "$FD61" --output "$QUERY" \
    --ruin-penalty "$M" --ruin-threshold "$L" --costs "$C" --risk-aversions "$G")
echo "$out"
q_id=$(jobid "$out"); [[ -n $q_id ]] || { echo "Query-state submission failed" >&2; exit 4; }
out=$(sbatch --dependency="afterok:$q_id:$fp_id:${fd_ids[0]}:${fd_ids[1]}" --job-name="$cname" --chdir="$root" \
    --output="$root/logs/fpfd-%j.out" --mem=16G --cpus-per-task=4 "$root/della/fp_fd_compare.slurm" "$COMPARE" -- \
    --fd "$FD31" "$FD41" "$FD61" --runs "$RUN" --query-states "$QUERY" --ruin-penalty "$M" --ruin-threshold "$L" \
    --costs "$C" --risk-aversions "$G")
echo "$out"
c_id=$(jobid "$out"); [[ -n $c_id ]] || { echo "Comparison submission failed" >&2; exit 4; }
echo "Submitted for $tag: FD ${fd_ids[*]} | run $fp_id | query states $q_id (after ${fd_ids[2]}) | comparison $c_id (after $q_id $fp_id ${fd_ids[0]} ${fd_ids[1]})"
echo "Run: $RUN"
echo "Comparison: $COMPARE"

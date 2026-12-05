#!/usr/bin/env bash
# Usage: bash della/submit_query_states.sh [--costs C1,C2,C3,C4] [--risk-aversions G1,G2,G3,G4] M L
#   Makes the query states of the FD comparisons (scripts.make_query_states) from the finest FD run (p61 m128) of the
#   four-player general CRRA game with the low-wealth penalty M ((L - x)_+ / L)^4 and the given costs and risk
#   aversions (default the preset; initial law lognormal with mean 1 and sd 0.5), once, after that FD run is complete.
#   File names from della/game_names.py (preset, M 10, L 0.2: fd_general_4p_g0208_pen10_p61_m128_v1 and
#   fd_query_states_g0208_m1s05_pen10_p61.pt, as package 20261204a). Package 20261204c: the job is named
#   fdq-<hash of the output>, so query states of different games can be made at the same time.
#   Refuses if the file exists, the FD run is not complete or a job for this output is queued or running.
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,9p' "$0" >&2; exit 2; }
costs=preset gammas=preset
while [[ $# -gt 0 && $1 == --* ]]; do
    case $1 in
        --costs) [[ $# -ge 2 ]] || usage; costs=$2; shift 2 ;;
        --risk-aversions) [[ $# -ge 2 ]] || usage; gammas=$2; shift 2 ;;
        *) usage ;;
    esac
done
[[ $# -eq 2 ]] || usage
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
read -r M L C G tag _ _ FINEST OUTPUT _ < <(python3 "$root/della/game_names.py" "$FD_ROOT" "$1" "$2" "$costs" "$gammas" names)
[[ -f "$FINEST/summary.json" ]] || { echo "FD run not found or not complete: $FINEST" >&2; exit 2; }
[[ ! -e "$OUTPUT" ]] || { echo "Query states already exist (never overwritten): $OUTPUT" >&2; exit 2; }
name=$(python3 "$root/della/game_names.py" job fdq "$OUTPUT")
if squeue -u "$USER" -h -n "$name" -o '%i' | grep -q .; then
    echo "A job for these query states is already queued or running ($name); not submitting another." >&2
    squeue -u "$USER" -n "$name"
    exit 3
fi
echo "Code: $root"
echo "Game: costs $C, risk aversions $G, low-wealth penalty M = $M below L = $L (tag $tag)"
echo "Finest FD run: $FINEST"
echo "Query states: $OUTPUT (job name $name)"
mkdir -p "$root/logs"
sbatch --job-name="$name" --chdir="$root" --output="$root/logs/fdq-%j.out" --mem=16G --cpus-per-task=4 \
    "$root/della/query_states.slurm" --fd "$FINEST" --output "$OUTPUT" --ruin-penalty "$M" --ruin-threshold "$L" \
    --costs "$C" --risk-aversions "$G"

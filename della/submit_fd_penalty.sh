#!/usr/bin/env bash
# Usage: bash della/submit_fd_penalty.sh [--costs C1,C2,C3,C4] [--risk-aversions G1,G2,G3,G4] M L
#   Submits the three FD runs of the four-player general CRRA game with the low-wealth penalty M ((L - x)_+ / L)^4
#   and the given costs and risk aversions (default: the preset, 0.2,0.3,0.25,0.65 and 0.2,0.4,0.6,0.8; package
#   20261204c): p31 m64 and p41 m64 (16 GB, 8 CPUs) and p61 m128 (32 GB, 16 CPUs), named by della/game_names.py
#   (preset: FD_ROOT/fd_general_4p_g0208_pen10_{p31_m64,...}_v1 as package 20261204a).
#   Checks all three first: if any folder is not empty or has a job queued or running, submits none.
#   A paused FD run continues with della/submit_fd_general.sh OUTPUT MEM CPUS --resume -- (the same flags).
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,8p' "$0" >&2; exit 2; }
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
read -r M L C G tag _ < <(python3 "$root/della/game_names.py" "$FD_ROOT" "$1" "$2" "$costs" "$gammas" names)
rows=$(python3 "$root/della/game_names.py" "$FD_ROOT" "$1" "$2" "$costs" "$gammas" fd)
while read -r output mem cpus points steps name; do
    if squeue -u "$USER" -h -n "$name" -o '%i' < /dev/null | grep -q .; then
        echo "A job for $output is already queued or running ($name); nothing submitted." >&2
        squeue -u "$USER" -n "$name"
        exit 3
    fi
done <<< "$rows"
echo "Game: costs $C, risk aversions $G, low-wealth penalty M = $M below L = $L (tag $tag)"
while read -r output mem cpus points steps name; do
    bash "$root/della/submit_fd_general.sh" "$output" "$mem" "$cpus" -- --points "$points" --time-steps "$steps" \
        --ruin-penalty "$M" --ruin-threshold "$L" --costs "$C" --risk-aversions "$G" < /dev/null
done <<< "$rows"

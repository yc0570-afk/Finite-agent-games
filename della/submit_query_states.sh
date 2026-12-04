#!/usr/bin/env bash
# Usage: bash della/submit_query_states.sh
#   Makes the query states of the FD comparisons (scripts.make_query_states) from the finest FD run of the
#   game of this package (risk aversions 0.2, 0.4, 0.6, 0.8; initial law lognormal with mean 1 and sd 0.5),
#   with the low-wealth penalty of package 20261204a (M = 10 below L = 0.2), once, after the finest FD run
#   fd_general_4p_g0208_pen10_p61_m128_v1 is complete.
#   Writes FD_ROOT/fd_query_states_g0208_m1s05_pen10_p61.pt; refuses if the file exists or the FD run is not complete.
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
FINEST=$FD_ROOT/fd_general_4p_g0208_pen10_p61_m128_v1
OUTPUT=$FD_ROOT/fd_query_states_g0208_m1s05_pen10_p61.pt
[[ $# -eq 0 ]] || { sed -n '2,7p' "$0" >&2; exit 2; }
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
[[ -f "$FINEST/summary.json" ]] || { echo "FD run not found or not complete: $FINEST" >&2; exit 2; }
[[ ! -e "$OUTPUT" ]] || { echo "Query states already exist (never overwritten): $OUTPUT" >&2; exit 2; }
if squeue -u "$USER" -h -n fd-query-states -o '%i' | grep -q .; then
    echo 'An fd-query-states job is already queued or running; not submitting another.' >&2
    squeue -u "$USER" -n fd-query-states
    exit 3
fi
echo "Code: $root"
echo "Finest FD run: $FINEST"
echo "Query states: $OUTPUT"
mkdir -p "$root/logs"
sbatch --job-name=fd-query-states --chdir="$root" --output="$root/logs/fdq-%j.out" --mem=16G --cpus-per-task=4 \
    "$root/della/query_states.slurm" --fd "$FINEST" --output "$OUTPUT"

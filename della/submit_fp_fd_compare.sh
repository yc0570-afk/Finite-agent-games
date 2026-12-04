#!/usr/bin/env bash
# Usage: bash della/submit_fp_fd_compare.sh /absolute/NEW_OUTPUT RUN [RUN ...]
#   Compares four-player CRRA damped runs of this package (absolute paths of their output folders) with the
#   FD reference of the game of this package (risk aversions 0.2, 0.4, 0.6, 0.8; low-wealth penalty M = 10
#   below L = 0.2) on its saved query states (initial law lognormal with mean 1 and sd 0.5).
# Example:
#   bash della/submit_fp_fd_compare.sh /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fp_fd_compare_crra_g0208_m1s05_pen10_v1 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpg4_crra_pen10_eta05_mixed_phys_seed0_v1
# Read-only on the FD runs and the fictitious-play runs; writes report.json and report.md to OUTPUT.
# Runs without the penalty are compared with their FD only by package 20261203b (the games differ).
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
FD_RUNS=("$FD_ROOT/fd_general_4p_g0208_pen10_p31_m64_v1" "$FD_ROOT/fd_general_4p_g0208_pen10_p41_m64_v1"
         "$FD_ROOT/fd_general_4p_g0208_pen10_p61_m128_v1")
QUERY_STATES=$FD_ROOT/fd_query_states_g0208_m1s05_pen10_p61.pt
usage() { sed -n '2,9p' "$0" >&2; exit 2; }
[[ $# -ge 2 ]] || usage
output=$1
shift
runs=("$@")
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
output=$(python3 - "$output" "$root" "$QUERY_STATES" "${FD_RUNS[@]}" -- "${runs[@]}" <<'PY'
import sys
from pathlib import Path
raw_output, raw_root, query, *rest = sys.argv[1:]
split = rest.index('--')
fd_runs, runs = rest[:split], rest[split + 1:]
output = Path(raw_output).expanduser()
if not output.is_absolute():
    raise SystemExit('Use an absolute output path outside the code folder')
output, root = output.resolve(), Path(raw_root).resolve()
if output == root or root in output.parents or output in root.parents:
    raise SystemExit('Output must be outside, and not an ancestor of, the code folder')
if output.exists() and any(output.iterdir()):
    raise SystemExit('The comparison needs an empty or new output folder')
if not Path(query).is_file():
    raise SystemExit(f'Query states not found: {query} (make them with della/submit_query_states.sh)')
for path in fd_runs:
    if not (Path(path) / 'summary.json').is_file():
        raise SystemExit(f'FD run not found or not complete: {path}')
for path in runs:
    if not Path(path).is_absolute() or not (Path(path) / 'checkpoint.pt').is_file():
        raise SystemExit(f'Not a run folder (absolute path with checkpoint.pt): {path}')
print(output)
PY
)
if squeue -u "$USER" -h -n fp-fd-compare -o '%i' | grep -q .; then
    echo 'An fp-fd-compare job is already queued or running; not submitting another.' >&2
    squeue -u "$USER" -n fp-fd-compare
    exit 3
fi
echo "Code: $root"
echo "Comparison output: $output"
echo "Runs: ${runs[*]}"
mkdir -p "$root/logs"
sbatch --job-name=fp-fd-compare --chdir="$root" --output="$root/logs/fpfd-%j.out" --mem=16G --cpus-per-task=4 \
    "$root/della/fp_fd_compare.slurm" "$output" -- --fd "${FD_RUNS[@]}" --runs "${runs[@]}" \
    --query-states "$QUERY_STATES"

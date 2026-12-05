#!/usr/bin/env bash
# Usage: bash della/submit_fp_fd_compare.sh [--costs C1,C2,C3,C4] [--risk-aversions G1,G2,G3,G4] M L /absolute/NEW_OUTPUT RUN [RUN ...]
#   Compares four-player CRRA damped runs (absolute paths of their output folders) with the FD reference of the
#   general CRRA game with the low-wealth penalty M ((L - x)_+ / L)^4 and the given costs and risk aversions (default
#   the preset) on its saved query states (initial law lognormal with mean 1 and sd 0.5). File names from
#   della/game_names.py; the FD runs, the query states and every run must be of that game, and every run complete.
#   Package 20261204c: the job is named fpfd-<hash of the output>, so comparisons of different games can run at once.
# Example (preset game of package 20261204a):
#   bash della/submit_fp_fd_compare.sh 10 0.2 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fp_fd_compare_crra_g0208_m1s05_pen10_v2 /scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame/fpg4_crra_pen10_eta05_mixed_phys_seed0_v1
# Read-only on the FD runs and the fictitious-play runs; writes report.json and report.md to OUTPUT.
set -euo pipefail
FD_ROOT=/scratch/gpfs/SIRCAR/yc0570/FiniteAgentGame
usage() { sed -n '2,10p' "$0" >&2; exit 2; }
costs=preset gammas=preset
while [[ $# -gt 0 && $1 == --* ]]; do
    case $1 in
        --costs) [[ $# -ge 2 ]] || usage; costs=$2; shift 2 ;;
        --risk-aversions) [[ $# -ge 2 ]] || usage; gammas=$2; shift 2 ;;
        *) usage ;;
    esac
done
[[ $# -ge 4 ]] || usage
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
read -r M L C G tag FD31 FD41 FD61 QUERY_STATES _ < <(python3 "$root/della/game_names.py" "$FD_ROOT" "$1" "$2" "$costs" "$gammas" names)
FD_RUNS=("$FD31" "$FD41" "$FD61")
output=$3
shift 3
runs=("$@")
output=$(python3 - "$output" "$root" "$QUERY_STATES" "${FD_RUNS[@]}" -- "${runs[@]}" <<'PY'
import json, sys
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
    try:
        status = json.loads((Path(path) / 'report.json').read_text()).get('status')
    except (OSError, ValueError):
        status = None
    if status != 'complete':
        raise SystemExit(f'Run not complete (report.json status {status!r}): {path}; compare it once it is complete')
print(output)
PY
)
name=$(python3 "$root/della/game_names.py" job fpfd "$output")
if squeue -u "$USER" -h -n "$name" -o '%i' | grep -q .; then
    echo "A comparison job for this output is already queued or running ($name); not submitting another." >&2
    squeue -u "$USER" -n "$name"
    exit 3
fi
echo "Code: $root"
echo "Game: costs $C, risk aversions $G, low-wealth penalty M = $M below L = $L (tag $tag)"
echo "Comparison output: $output (job name $name)"
echo "Runs: ${runs[*]}"
mkdir -p "$root/logs"
sbatch --job-name="$name" --chdir="$root" --output="$root/logs/fpfd-%j.out" --mem=16G --cpus-per-task=4 \
    "$root/della/fp_fd_compare.slurm" "$output" -- --fd "${FD_RUNS[@]}" --runs "${runs[@]}" \
    --query-states "$QUERY_STATES" --ruin-penalty "$M" --ruin-threshold "$L" --costs "$C" --risk-aversions "$G"

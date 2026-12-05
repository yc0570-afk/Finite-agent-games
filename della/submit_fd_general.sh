#!/usr/bin/env bash
# Usage: bash della/submit_fd_general.sh /absolute/OUTPUT MEM_GB CPUS [--resume] -- run_fd_general flags
# Example:
#   bash della/submit_fd_general.sh /scratch/.../fd_general_p41_m128 32 8 -- --points 41 --time-steps 128
#   bash della/submit_fd_general.sh /scratch/.../fd_general_p41_m128 32 8 --resume -- --points 41 --time-steps 128
# A resumed job must repeat exactly the same run_fd_general flags (identity.json is checked).
# Package 20261204b: the job is named fd- and the first 10 hex digits of the SHA-256 of the output path; the script
# refuses a second job for an output that already has one queued or running. The penalty flags --ruin-penalty M
# --ruin-threshold L go with the other run_fd_general flags (della/submit_fd_penalty.sh submits all three grids).
set -euo pipefail
usage() { sed -n '2,6p' "$0" >&2; exit 2; }
[[ $# -ge 3 ]] || usage
output=$1 mem=$2 cpus=$3
shift 3
resume=''
if [[ ${1:-} == --resume ]]; then resume=--resume; shift; fi
[[ ${1:-} == -- ]] || usage
shift
extra=("$@")
[[ ${#extra[@]} -gt 0 ]] || usage
[[ $mem =~ ^[0-9]+$ && $mem -ge 1 && $mem -le 900 ]] || { echo 'MEM_GB must be an integer from 1 to 900' >&2; exit 2; }
[[ $cpus =~ ^[0-9]+$ && $cpus -ge 1 && $cpus -le 64 ]] || { echo 'CPUS must be an integer from 1 to 64' >&2; exit 2; }
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)

# Preflight only: never creates or modifies the output directory.
read -r output tag < <(python3 - "$output" "$resume" "$root" <<'PY'
import hashlib, sys
from pathlib import Path
raw_output, resume, raw_root = sys.argv[1:]
output = Path(raw_output).expanduser()
if not output.is_absolute():
    raise SystemExit('Use an absolute output path outside the code folder')
output, root = output.resolve(), Path(raw_root).resolve()
if output == root or root in output.parents or output in root.parents:
    raise SystemExit('Output must be outside, and not an ancestor of, the code folder')
if resume:
    if not (output / 'state.pt').is_file():
        raise SystemExit('--resume requires an existing state.pt')
elif output.exists() and any(output.iterdir()):
    raise SystemExit('A new FD run needs an empty directory; use --resume for an existing run')
print(output, hashlib.sha256(str(output).encode()).hexdigest()[:10])
PY
)
name="fd-$tag"
if squeue -u "$USER" -h -n "$name" -o '%i' | grep -q .; then
    echo "A job for this FD output is already queued or running ($name); not submitting a second writer." >&2
    squeue -u "$USER" -n "$name"
    exit 3
fi
args=("$output")
[[ -z $resume ]] || args+=("$resume")
args+=(-- "${extra[@]}")
echo "Code: $root"
echo "FD output: $output | memory ${mem}G | cpus $cpus | resume ${resume:-no} | job name $name"
echo "Flags: ${extra[*]}"
mkdir -p "$root/logs"
sbatch --job-name="$name" --chdir="$root" --output="$root/logs/fd-%j.out" --mem="${mem}G" --cpus-per-task="$cpus" \
    "$root/della/fd_general.slurm" "${args[@]}"

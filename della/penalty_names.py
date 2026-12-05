#!/usr/bin/env python3
"""Names of the FD runs and query states of the four-player general CRRA game with the low-wealth penalty
M ((L - x)_+ / L)^4 (package 20261204b). Used by della/submit_fd_penalty.sh, submit_query_states.sh and
submit_fp_fd_compare.sh, so that the three always agree. Standard library only (runs on the login node).

  python3 della/penalty_names.py FD_ROOT M L names
      one line: M L TAG FD_P31 FD_P41 FD_P61 QUERY_STATES
  python3 della/penalty_names.py FD_ROOT M L fd
      one line per FD grid: OUTPUT MEM_GB CPUS POINTS TIME_STEPS JOB_NAME; refuses (exit 2) if any OUTPUT exists
      and is not empty

M and L are printed as Python floats (the values the programs parse). M = 10, L = 0.2 (package 20261204a) keeps
its names (tag pen10); any other pair gets the tag pen{M}_L{L} with '.' written 'p', e.g. M = 10, L = 0.3:
pen10_L0p3, so FD_ROOT/fd_general_4p_g0208_pen10_L0p3_p61_m128_v1 and
FD_ROOT/fd_query_states_g0208_m1s05_pen10_L0p3_p61.pt. JOB_NAME is the name della/submit_fd_general.sh gives the
job of OUTPUT: fd- and the first 10 hex digits of the SHA-256 of the resolved path.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
import sys

# (name, points, time steps, memory GB, CPUs): the grids and resources of package 20261204a (README N.4).
GRIDS = (('p31_m64', 31, 64, 16, 8), ('p41_m64', 41, 64, 16, 8), ('p61_m128', 61, 128, 32, 16))
PRESET = (10.0, 0.2)


def value(text, name):
    try:
        number = float(text)
    except ValueError:
        raise SystemExit(f'{name} must be a number, got {text!r}')
    if not (math.isfinite(number) and number > 0):
        raise SystemExit(f'{name} must be finite and positive (the game without the penalty is package 20261203b)')
    return number


def label(number):
    return format(number, 'g').replace('.', 'p')


def tag(penalty, threshold):
    return 'pen10' if (penalty, threshold) == PRESET else f'pen{label(penalty)}_L{label(threshold)}'


def job_name(output):
    """The job name of della/submit_fd_general.sh for this output folder."""
    return 'fd-' + hashlib.sha256(str(Path(output).expanduser().resolve()).encode()).hexdigest()[:10]


def names(root, penalty, threshold):
    t = tag(penalty, threshold)
    fd = [f'{root}/fd_general_4p_g0208_{t}_{grid}_v1' for grid, *_ in GRIDS]
    return t, fd, f'{root}/fd_query_states_g0208_m1s05_{t}_p61.pt'


def main(argv):
    if len(argv) != 4 or argv[3] not in ('names', 'fd'):
        raise SystemExit(__doc__.split('\n\n')[1])
    root, mode = argv[0].rstrip('/'), argv[3]
    if not root.startswith('/'):
        raise SystemExit('FD_ROOT must be an absolute path')
    penalty, threshold = value(argv[1], 'M (--ruin-penalty)'), value(argv[2], 'L (--ruin-threshold)')
    t, fd, query = names(root, penalty, threshold)
    if mode == 'names':
        print(repr(penalty), repr(threshold), t, *fd, query)
        return
    rows = []
    for (grid, points, steps, memory, cpus), output in zip(GRIDS, fd):
        path = Path(output)
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            raise SystemExit(f'{output} exists and is not empty: these FD runs were submitted before (nothing '
                             'submitted now)')
        rows.append(f'{output} {memory} {cpus} {points} {steps} {job_name(output)}')
    print('\n'.join(rows))


if __name__ == '__main__':
    main(sys.argv[1:])

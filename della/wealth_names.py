#!/usr/bin/env python3
"""Names and FD grid of the experiment with initial wealth N(MEAN, SD^2) (package 20261208a): the ten-player CARA
and linear runs, the four-player general CRRA run without the low-wealth penalty (the preset costs 0.2, 0.3, 0.25,
0.65 and risk aversions 0.2, 0.4, 0.6, 0.8), its three FD runs on the log-wealth grid from MEAN - 6 SD to MEAN + 7 SD,
the query states, the FD comparison and the trajectory figures. Standard library only.

  python3 della/wealth_names.py FD_ROOT MEAN SD names
      one line: MEAN SD X_MIN X_MAX TAG FD_P31 FD_P41 FD_P61 QUERY_STATES COMPARE RUN_CARA RUN_CARA_RELATIVE RUN_LINEAR
      RUN_CRRA PLOTS
  python3 della/wealth_names.py FD_ROOT MEAN SD fd
      one line per FD grid: OUTPUT MEM_GB CPUS POINTS TIME_STEPS JOB_NAME
  python3 della/wealth_names.py job PREFIX PATH
      the job name PREFIX-<first 10 hex digits of the SHA-256 of the resolved PATH>

Tag w{MEAN}s{SD} ('.' written 'p'), e.g. w90s5. Files under FD_ROOT: fd_general_4p_g0208_pen0_{tag}_{grid}_v1,
fd_query_states_g0208_{tag}_pen0_p61.pt, fp_fd_compare_crra_g0208_{tag}_pen0_v1, fpp10_cara_{tag}_eta05_mixed_seed0_v1,
fpp10_cara_{tag}_relcritic_eta05_mixed_seed0_v1 (relative critics), fpp10_linear_{tag}_eta05_mixed_seed0_v1, fpg4_crra_g0208_pen0_{tag}_eta05_mixed_phys_seed0_v1 and the figures folder
actor_trajectories_{tag}_v1. Every path is printed resolved (as submit_damped.sh resolves its output).
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
import sys

GRIDS = (('p31_m64', 31, 64, 16, 8), ('p41_m64', 41, 64, 16, 8), ('p61_m128', 61, 128, 32, 16))
LOW_SD, HIGH_SD = 6, 7          # FD grid from MEAN - 6 SD to MEAN + 7 SD (blocks only raise wealth)


def number(text, name):
    try:
        value = float(text)
    except ValueError:
        raise SystemExit(f'{name} must be a number, got {text!r}')
    if not (math.isfinite(value) and value > 0):
        raise SystemExit(f'{name} must be finite and positive, got {text!r}')
    return value


def label(value):
    return format(value, 'g').replace('.', 'p')


def job_name(prefix, output):
    return f'{prefix}-' + hashlib.sha256(str(Path(output).expanduser().resolve()).encode()).hexdigest()[:10]


def names(root, mean, sd):
    tag = f'w{label(mean)}s{label(sd)}'
    path = lambda name: str(Path(f'{root}/{name}').resolve())
    fd = [path(f'fd_general_4p_g0208_pen0_{tag}_{grid}_v1') for grid, *_ in GRIDS]
    return dict(tag=tag, fd=fd, query=path(f'fd_query_states_g0208_{tag}_pen0_p61.pt'),
                compare=path(f'fp_fd_compare_crra_g0208_{tag}_pen0_v1'),
                cara=path(f'fpp10_cara_{tag}_eta05_mixed_seed0_v1'),
                cara_relative=path(f'fpp10_cara_{tag}_relcritic_eta05_mixed_seed0_v1'),
                linear=path(f'fpp10_linear_{tag}_eta05_mixed_seed0_v1'),
                crra=path(f'fpg4_crra_g0208_pen0_{tag}_eta05_mixed_phys_seed0_v1'),
                plots=path(f'actor_trajectories_{tag}_v1'))


def main(argv):
    if len(argv) == 3 and argv[0] == 'job':
        print(job_name(argv[1], argv[2]))
        return
    if len(argv) != 4 or argv[3] not in ('names', 'fd'):
        raise SystemExit(__doc__.split('\n\n')[1])
    root, mode = argv[0].rstrip('/'), argv[3]
    if not root.startswith('/'):
        raise SystemExit('FD_ROOT must be an absolute path')
    mean, sd = number(argv[1], 'MEAN'), number(argv[2], 'SD')
    if not mean >= 8 * sd:
        raise SystemExit('MEAN must be at least 8 SD (positive wealth in the CRRA game)')
    x_min, x_max = mean - LOW_SD * sd, mean + HIGH_SD * sd
    n = names(root, mean, sd)
    if mode == 'names':
        print(repr(mean), repr(sd), repr(x_min), repr(x_max), n['tag'], *n['fd'], n['query'], n['compare'], n['cara'],
              n['cara_relative'], n['linear'], n['crra'], n['plots'])
        return
    rows = []
    for (grid, points, steps, memory, cpus), output in zip(GRIDS, n['fd']):
        path = Path(output)
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            raise SystemExit(f'{output} exists and is not empty: these FD runs were submitted before (nothing '
                             'submitted now)')
        rows.append(f'{output} {memory} {cpus} {points} {steps} {job_name("fd", output)}')
    print('\n'.join(rows))


if __name__ == '__main__':
    main(sys.argv[1:])

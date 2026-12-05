#!/usr/bin/env python3
"""Names of the FD runs, query states, the main fictitious-play run and the FD comparison of a four-player general
CRRA game with costs C, risk aversions G and the low-wealth penalty M ((L - x)_+ / L)^4 (package 20261204c; package
20261204b's della/penalty_names.py is the special case of the preset costs and risk aversions). Standard library only.

  python3 della/game_names.py FD_ROOT M L COSTS GAMMAS names
      one line: M L COSTS GAMMAS TAG FD_P31 FD_P41 FD_P61 QUERY_STATES COMPARE RUN_PHYS
  python3 della/game_names.py FD_ROOT M L COSTS GAMMAS fd
      one line per FD grid: OUTPUT MEM_GB CPUS POINTS TIME_STEPS JOB_NAME; refuses (exit 2) if any OUTPUT exists
      and is not empty
  python3 della/game_names.py job PREFIX PATH
      the job name PREFIX-<first 10 hex digits of the SHA-256 of the resolved PATH>

COSTS and GAMMAS: four comma-separated numbers, or preset (costs 0.2,0.3,0.25,0.65; risk aversions 0.2,0.4,0.6,0.8).
Printed as comma lists of Python floats. Tag: the game part is g0208 for the preset costs and risk aversions (the
names of packages 20261204a/b) and g{G}_c{C} otherwise, each value with '.' written 'p' and values joined by '-'
(risk aversions 0.5 x 4, costs 0.25 x 4: g0p5-0p5-0p5-0p5_c0p25-0p25-0p25-0p25); the penalty part is pen10 for
M = 10, L = 0.2 and pen{M}_L{L} otherwise. Files: FD_ROOT/fd_general_4p_{game}_{pen}_{grid}_v1,
FD_ROOT/fd_query_states_{game}_m1s05_{pen}_p61.pt, FD_ROOT/fp_fd_compare_crra_{game}_m1s05_{pen}_v1 and the main run
FD_ROOT/fpg4_crra_{game}_{pen}_eta05_mixed_phys_seed0_v1.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
import sys

GRIDS = (('p31_m64', 31, 64, 16, 8), ('p41_m64', 41, 64, 16, 8), ('p61_m128', 61, 128, 32, 16))
PRESET_PENALTY = (10.0, 0.2)
PRESET_COSTS = (0.2, 0.3, 0.25, 0.65)
PRESET_GAMMAS = (0.2, 0.4, 0.6, 0.8)


def number(text, name, ok, what):
    try:
        value = float(text)
    except ValueError:
        raise SystemExit(f'{name} must be a number, got {text!r}')
    if not (math.isfinite(value) and ok(value)):
        raise SystemExit(f'{name} must be {what}, got {text!r}')
    return value


def values(text, name, preset, ok, what):
    if text == 'preset':
        return preset
    parts = text.split(',')
    if len(parts) != 4:
        raise SystemExit(f'{name}: four comma-separated values (one per player) expected, got {text!r}')
    return tuple(number(p, name, ok, what) for p in parts)


def label(value):
    return format(value, 'g').replace('.', 'p')


def tag(penalty, threshold, costs, gammas):
    game = ('g0208' if (costs, gammas) == (PRESET_COSTS, PRESET_GAMMAS)
            else f"g{'-'.join(label(v) for v in gammas)}_c{'-'.join(label(v) for v in costs)}")
    pen = 'pen10' if (penalty, threshold) == PRESET_PENALTY else f'pen{label(penalty)}_L{label(threshold)}'
    return game, pen


def job_name(prefix, output):
    return f'{prefix}-' + hashlib.sha256(str(Path(output).expanduser().resolve()).encode()).hexdigest()[:10]


def names(root, penalty, threshold, costs, gammas):
    game, pen = tag(penalty, threshold, costs, gammas)
    fd = [f'{root}/fd_general_4p_{game}_{pen}_{grid}_v1' for grid, *_ in GRIDS]
    return (f'{game}_{pen}', fd, f'{root}/fd_query_states_{game}_m1s05_{pen}_p61.pt',
            f'{root}/fp_fd_compare_crra_{game}_m1s05_{pen}_v1', f'{root}/fpg4_crra_{game}_{pen}_eta05_mixed_phys_seed0_v1')


def main(argv):
    if len(argv) == 3 and argv[0] == 'job':
        print(job_name(argv[1], argv[2]))
        return
    if len(argv) != 6 or argv[5] not in ('names', 'fd'):
        raise SystemExit(__doc__.split('\n\n')[1])
    root, mode = argv[0].rstrip('/'), argv[5]
    if not root.startswith('/'):
        raise SystemExit('FD_ROOT must be an absolute path')
    positive = (lambda v: v > 0), 'finite and positive'
    penalty = number(argv[1], 'M (--ruin-penalty)', *positive)
    threshold = number(argv[2], 'L (--ruin-threshold)', *positive)
    costs = values(argv[3], 'costs', PRESET_COSTS, *positive)
    gammas = values(argv[4], 'risk aversions', PRESET_GAMMAS, lambda v: 0 < v < 1, 'in (0, 1)')
    t, fd, query, compare, run = names(root, penalty, threshold, costs, gammas)
    if mode == 'names':
        print(repr(penalty), repr(threshold), ','.join(repr(v) for v in costs), ','.join(repr(v) for v in gammas),
              t, *fd, query, compare, run)
        return
    rows = []
    for (grid, points, steps, memory, cpus), output in zip(GRIDS, fd):
        path = Path(output)
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            raise SystemExit(f'{output} exists and is not empty: these FD runs were submitted before (nothing '
                             'submitted now)')
        rows.append(f'{output} {memory} {cpus} {points} {steps} {job_name("fd", output)}')
    print('\n'.join(rows))


if __name__ == '__main__':
    main(sys.argv[1:])

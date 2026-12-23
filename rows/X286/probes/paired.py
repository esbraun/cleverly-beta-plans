"""Paired probe: coverage and SE ratio of the 95% tilted interval between the study's cells.

Every replicate reads all gammas off one fit, so the columns differ by gamma alone. Seeds are
the probe's own. Not registered evidence. Run from the cleverly-tmle root:
    OMP_NUM_THREADS=1 PYTHONPATH=. .venv/bin/python <this file> <scenario> <n> <replicates> <seed0>
"""
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

GRID = (-1.0, -0.5, -0.25, 0.25, 0.5, 1.0, 1.5, 2.0)


def one(job):
    warnings.simplefilter("ignore")
    from tests.studies import missingness_tilt_inference as study
    from tests.studies import missingness_tilt_law as law

    scenario, n, seed = job
    weighted = scenario == study.WEIGHTED
    result = study.fit(law.sample(n, seed, weighted=weighted), scenario)
    targets = study.SCENARIOS[scenario].targets
    rows = dict(study.tilt(result, targets, GRID).rows)
    out = []
    for i, name in enumerate(rows["estimand"]):
        truth = law.truths(rows["gamma"][i], weighted=weighted)[name]
        lo, hi, psi = rows["ci_lower"][i], rows["ci_upper"][i], rows["psi"][i]
        ratio = name == "rr"
        out.append((name, rows["gamma"][i], lo <= truth <= hi, np.log(psi) if ratio else psi,
                    rows["std_err"][i]))
    return out


if __name__ == "__main__":
    scenario, n, reps, seed0 = sys.argv[1], *map(int, sys.argv[2:5])
    with ProcessPoolExecutor(int(sys.argv[5]) if len(sys.argv) > 5 else 1) as pool:
        draws = list(pool.map(one, [(scenario, n, seed0 + r) for r in range(reps)], chunksize=10))
    print(f"{scenario}, n = {n}, {reps} fits, seeds from {seed0}; coverage, SE ratio")
    print("target ", *(f"{g:>12}" for g in GRID))
    names = list(dict.fromkeys(row[0] for row in draws[0]))
    for name in names:
        cells = []
        for g in GRID:
            part = [row for d in draws for row in d if row[0] == name and row[1] == g]
            psi, se = np.array([p[3] for p in part]), np.array([p[4] for p in part])
            cells.append(f"{np.mean([p[2] for p in part]):.3f}, {np.sqrt(np.mean(se**2)) / psi.std(ddof=1):.3f}")
        print(f"{name:7}", *(f"{c:>12}" for c in cells))

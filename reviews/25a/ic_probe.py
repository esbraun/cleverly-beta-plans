"""Row 25a probe: survival LTMLE horizon-3 SE against the efficient SE and the Monte Carlo SD.

Law S (LAW_D of tests/discrete_law_longitudinal_incremental.py), cross-fitted LTMLE, static arms
always and never, CellMeans for every nuisance, five folds, learner_folds 2, g_bounds (0.01, 1):
the X46 pilot settings (plans _x46/rem/pilot.py:ltmle), one draw per sample.

Per sample and name it records the estimate, the reported SE, the empirical SD of the fitted
influence curve over sqrt(n), and the oracle SE: the empirical SD of the exact efficient
influence function (law.eif at the true law) on the same sample, over sqrt(n).  The oracle SE
removes nuisance estimation from the variance estimate, so reported/oracle isolates it.
MODE "known" declares the true treatment and censoring factors (treatment_probabilities=,
censoring_probabilities=), so no mechanism is estimated: the control that isolates the
mechanism's share of the SE excess.
Usage: ic_probe.py N SAMPLES [JOBS] [SEED0] [MODE]   (run from the cleverly-tmle clone)
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import sys
import time
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.getcwd())
from cleverly.longitudinal import LTMLE  # noqa: E402
from tests import discrete_law_longitudinal_incremental as law  # noqa: E402
from tests.discrete_law_longitudinal import CellMeans  # noqa: E402
from tests.studies import longitudinal_incremental_common as common  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
LAW = law.LAW_D
ARMS = {"always": tuple(law.arm(1) for _ in range(3)), "never": tuple(law.arm(0) for _ in range(3))}
NAMES = [
    "risk_regimen[always @ t=3]", "risk_regimen[never @ t=3]",
    "ate_regimen[always vs never @ t=2]", "ate_regimen[always vs never @ t=3]",
]


def _eif_cells(name):
    left, right, cause, horizon = common.parse(name)
    options = {"horizon": horizon}
    if right is not None:
        options["other"] = ARMS[right]
    cells, coefficient = law.eif(LAW, ARMS[left], **options)
    assert not np.any(coefficient)  # survival: the cell part is the whole function
    return np.nan_to_num(cells).reshape(-1)


EIF = {name: _eif_cells(name) for name in NAMES}
EIF_SD = {name: common.eif_sd(LAW, ARMS, name) for name in NAMES}
TRUTH = {name: common.truth(LAW, ARMS, name) for name in NAMES}
AXES = [a.name if a.kind != "event" else f"Y{a.node}" for a in LAW.axes]


def known_factors(frame):
    """(n, T) arrays of the true P(A_t = 1 | past) and P(C_t = 1 | past) on each row."""
    n = len(frame)
    g = np.full((n, LAW.n_times), np.nan)
    r = np.full((n, LAW.n_times), np.nan)
    values = frame[AXES].fillna(0).to_numpy(int)
    cache = {}
    for i in range(n):
        for position, axis in enumerate(LAW.axes):
            if axis.kind not in ("treatment", "censoring"):
                continue
            key = (position, tuple(values[i, :position]))
            if key not in cache:
                prefix = {a.name: int(v) for a, v in zip(LAW.axes[:position], key[1])}
                cache[key] = None if LAW._structural(prefix, axis) else float(LAW.conditional(axis, prefix)[1])
            value = cache[key]
            if value is not None:
                (g if axis.kind == "treatment" else r)[i, axis.node - 1] = value
    return g, r


def fit(frame, state, mode="estimated"):
    extra = {}
    if mode == "known":
        g, r = known_factors(frame)
        extra = {"treatment_probabilities": g, "censoring_probabilities": r}
    return LTMLE(
        common.regimens(ARMS), reference="never", horizons=[1, 2, 3],
        outcome_learner=CellMeans(), pseudo_learner=CellMeans(), treatment_learner=CellMeans(),
        censoring_learner=CellMeans(), n_folds=5, learner_folds=2, g_bounds=common.G_BOUNDS,
        q_bounds=None, simultaneous=False, random_state=state, max_iter=100, tol=1e-10,
    ).fit(frame, **law.columns(LAW), **extra)


def one(args):
    n, seed, mode = args
    warnings.simplefilter("ignore")
    frame = law.sample(LAW, n, seed)
    cell = np.ravel_multi_index(
        tuple(frame[c].fillna(0).to_numpy(int) for c in AXES), LAW.shape
    )
    result = fit(frame, seed, mode)
    curves = result.influence_curves
    rows = []
    for name in NAMES:
        e = result.estimates[name]
        oracle = EIF[name][cell]
        rows.append((seed, name, e.psi, e.std_error, float(np.std(curves[name]) / np.sqrt(n)),
                     float(np.std(oracle) / np.sqrt(n))))
    return rows


if __name__ == "__main__":
    n, reps = int(sys.argv[1]), int(sys.argv[2])
    jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    seed0 = int(sys.argv[4]) if len(sys.argv) > 4 else 25_100_000
    mode = sys.argv[5] if len(sys.argv) > 5 else "estimated"
    t0 = time.time()
    with Pool(jobs) as pool:
        rows = [r for part in pool.imap_unordered(one, [(n, seed0 + s, mode) for s in range(reps)], chunksize=4) for r in part]
    frame = pd.DataFrame(rows, columns=["seed", "name", "psi", "se", "ic_se", "oracle_se"])
    frame.to_csv(f"{OUT}/ic_probe_{mode}_{n}.csv.gz" if mode != "estimated" else f"{OUT}/ic_probe_{n}.csv.gz", index=False)
    print(f"mode {mode} n {n} samples {reps} wall {time.time() - t0:.0f}s", flush=True)
    for name in NAMES:
        p = frame[frame.name == name]
        eif = EIF_SD[name] / np.sqrt(n)
        sd = p.psi.std(ddof=1)
        m = len(p)
        cov = np.mean(np.abs(p.psi - TRUTH[name]) <= 1.96 * p.se)
        print(f"  {name}: sd/eif {sd / eif:.3f} (mcse {1 / np.sqrt(2 * (m - 1)):.3f}) "
              f"mean se/eif {p.se.mean() / eif:.4f} median se/eif {p.se.median() / eif:.4f} "
              f"mean oracle/eif {p.oracle_se.mean() / eif:.4f} paired se/oracle {(p.se / p.oracle_se).mean():.4f} "
              f"q99 se/eif {p.se.quantile(0.99) / eif:.3f} | se ratio {p.se.mean() / sd:.3f} cov {cov:.3f} "
              f"bias/sd {(p.psi.mean() - TRUTH[name]) / sd:+.3f} | ic_se=se max dev {np.max(np.abs(p.ic_se / p.se - 1)):.1e}",
              flush=True)

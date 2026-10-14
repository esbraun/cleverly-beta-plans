"""X46 rev 2 pilot (M2): single-draw bias, SE ratio and coverage per law at a candidate n.

Usage: pilot.py LAW N REPS [JOBS] [SEED0]
LAW in {I, S, C}.  I: IPSI on law A (three tilts, five folds, cell means; the X19 helper fit).
S: LTMLE static arms on survival law D, horizons 1-3, five folds, cell means.
C: LTMLE static arms on clustered law Ck, clusters of 10, id=, five folds, cell means.
Writes _x46/rem/pilot_<LAW>_<N>.csv (one row per replicate and name) and prints a summary.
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

sys.path.insert(0, "/home/claude/cleverly-tmle")
from cleverly.longitudinal import LTMLE  # noqa: E402
from tests import discrete_law_longitudinal_incremental as law  # noqa: E402
from tests.discrete_law_longitudinal import CellMeans  # noqa: E402
from tests.studies import longitudinal_incremental_common as common  # noqa: E402

OUT = "/home/claude/cleverly-beta-plans/_x46/rem"
TILTS = common.constant_plans(law.DELTAS)
ARMS = {"always": tuple(law.arm(1) for _ in range(3)), "never": tuple(law.arm(0) for _ in range(3))}
CLUSTER_SIZE = 10


def ltmle(frame, target, horizons=None, state=0, **extra):
    censored = any(axis.kind == "censoring" for axis in target.axes)
    est = LTMLE(
        common.regimens(ARMS), reference="never",
        horizons=None if horizons is None else list(horizons),
        outcome_learner=CellMeans(), pseudo_learner=CellMeans(), treatment_learner=CellMeans(),
        censoring_learner=CellMeans() if censored else None,
        n_folds=5, learner_folds=2, g_bounds=common.G_BOUNDS,
        q_bounds=None if target.survival else common.Q_BOUNDS,
        simultaneous=False, random_state=state, max_iter=100, tol=1e-10,
    )
    return est.fit(frame, **law.columns(target), **extra)


def law_d(cls, frame, state=0):
    from tests import discrete_law_longitudinal as dlaw
    from tests.studies.ltmle_crossfit_properties import REGIMENS, REFERENCE
    from tests.studies.canonical_ltmle_crossfit import G_BOUNDS
    kw = dict(reference=REFERENCE, outcome_learner=dlaw.CellMeans(), pseudo_learner=dlaw.CellMeans(),
              treatment_learner=dlaw.CellMeans(), censoring_learner=dlaw.CellMeans(), n_folds=5,
              learner_folds=2, g_bounds=(float(os.environ['X46_G']), 1.0) if os.environ.get('X46_G') else G_BOUNDS, simultaneous=False, random_state=state)
    if cls is LTMLE:
        kw.update(max_iter=100, tol=1e-10)
    return cls(REGIMENS, **kw).fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"],
                                   time_varying=[[], ["L2"]], censoring=["C1", "C2"])


def law_m(frame, state=0):
    from tests import discrete_law_longitudinal as dlaw
    from tests.studies import crossfit_longitudinal_msm_properties as m
    return LTMLE(m.REGIMENS, msm=m.working_model(), outcome_learner=dlaw.CellMeans(),
                 pseudo_learner=dlaw.CellMeans(), treatment_learner=dlaw.CellMeans(),
                 censoring_learner=dlaw.CellMeans(), n_folds=5, learner_folds=2,
                 g_bounds=(float(os.environ['X46_G']), 1.0) if os.environ.get('X46_G') else m.G_BOUNDS, simultaneous=False, max_iter=100, tol=1e-10,
                 random_state=state).fit(frame, **m.COLUMNS)


def one(args):
    which, n, seed = args
    warnings.simplefilter("ignore")
    t0 = time.process_time()
    if which == "I":
        frame = law.sample(law.LAW_A, n, seed)
        r = common.fit(frame, law.LAW_A, TILTS, n_folds=5, reference=law.REFERENCE)
    elif which == "S":
        frame = law.sample(law.LAW_D, n, seed)
        r = ltmle(frame, law.LAW_D, horizons=(1, 2, 3))
    elif which in ("DL", "DS"):
        from cleverly.longitudinal import SDR
        from tests import discrete_law_longitudinal as dlaw
        from tests.studies.ltmle_crossfit_properties import sample
        r = law_d(LTMLE if which == "DL" else SDR, sample(dlaw.PROBS, n, seed))
    elif which == "M":
        from tests import discrete_law_longitudinal as dlaw
        from tests.studies import longitudinal_msm_properties as ms
        r = law_m(ms.sample(dlaw.PROBS, n, seed))
    else:
        frame = law.sample_clustered(n, CLUSTER_SIZE, seed)
        r = ltmle(frame, law.LAW_CK.marginal, id="id")
    cpu = time.process_time() - t0
    return [(seed, k, e.psi, e.std_error, cpu) for k, e in r.estimates.items()]


def truth_of(which, name):
    if which == "I":
        return common.truth(law.LAW_A, TILTS, name)
    if which == "S":
        return common.truth(law.LAW_D, ARMS, name)
    if which in ("DL", "DS"):
        from tests import discrete_law_longitudinal as dlaw
        return float(dlaw.TRUTH[name])
    if which == "M":
        from tests.studies import longitudinal_msm_properties as ms
        return float(ms.TRUTH[name])
    return common.truth(law.LAW_CK.marginal, ARMS, name)


if __name__ == "__main__":
    which, n, reps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    seed0 = int(sys.argv[5]) if len(sys.argv) > 5 else 46_000_000
    t0 = time.time()
    with Pool(jobs) as pool:
        rows = [row for part in pool.imap_unordered(one, [(which, n, seed0 + s) for s in range(reps)]) for row in part]
    frame = pd.DataFrame(rows, columns=["seed", "name", "psi", "se", "cpu"])
    frame.to_csv(f"{OUT}/pilot_{which}_{n}.csv", index=False)
    print(f"law {which} n {n} reps {reps} wall {time.time() - t0:.0f}s cpu/fit median "
          f"{frame.groupby('seed').cpu.first().median():.2f}s", flush=True)
    for name, part in frame.groupby("name", sort=False):
        truth = truth_of(which, name)
        est, se = part.psi.to_numpy(), part.se.to_numpy()
        sd = est.std(ddof=1)
        b = (est.mean() - truth) / sd
        print(f"  {name}: truth {truth:.5f} bias/sd {b:+.3f} (mcse {1/np.sqrt(len(est)):.3f}) "
              f"se_ratio {se.mean()/sd:.3f} coverage {np.mean(np.abs(est-truth) <= 1.96*se):.3f}", flush=True)

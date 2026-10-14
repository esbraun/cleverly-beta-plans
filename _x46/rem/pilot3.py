"""X46 rev 2 pilot (M2): an emulation of the repeated fit, R = 3, per law at a candidate n.

Each sample is fitted at the three seeds CrossFitPlan(n_folds=5, random_state=seed,
repeats=3).seeds() gives, and the three estimate maps are combined by the shipped
cleverly.inference.influence.median_estimates (the X46 rule for in-fit names).  The cell-mean
learners draw nothing, so a draw differs from another only by its fold partition, as an X46
draw would.  Rows hold draw 0 (the one-repeat reading) and the median.
Usage: pilot3.py LAW N REPS [JOBS] [SEED0]   (LAW as in pilot.py)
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

sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/rem")
import pilot  # noqa: E402
from cleverly.inference.influence import median_estimates  # noqa: E402
from cleverly.learners.crossfit import CrossFitPlan  # noqa: E402
from cleverly.longitudinal import LTMLE, SDR  # noqa: E402
from tests import discrete_law_longitudinal_incremental as law  # noqa: E402
from tests.studies import longitudinal_incremental_common as common  # noqa: E402


def fit_at(which, frame, state):
    if which == "I":
        from cleverly.longitudinal import IPSI
        from tests.discrete_law_longitudinal import CellMeans
        settings = dict(reference=law.REFERENCE, horizons=None, msm=None, outcome_learner=CellMeans(),
                        pseudo_learner=CellMeans(), treatment_learner=CellMeans(), censoring_learner=None,
                        n_folds=5, learner_folds=2, g_bounds=common.G_BOUNDS, q_bounds=common.Q_BOUNDS,
                        simultaneous=False, random_state=state)
        return IPSI(common.regimens(pilot.TILTS), **settings).fit(frame, **law.columns(law.LAW_A))
    if which in ("DL", "DS"):
        r = pilot.law_d(LTMLE if which == "DL" else SDR, frame, state)
        return r
    if which == "M":
        return pilot.law_m(frame, state)
    if which == "S":
        return pilot.ltmle(frame, law.LAW_D, horizons=(1, 2, 3), state=state)
    return pilot.ltmle(frame, law.LAW_CK.marginal, id="id", state=state)


def sample(which, n, seed):
    if which == "I":
        return law.sample(law.LAW_A, n, seed)
    if which in ("DL", "DS"):
        from tests import discrete_law_longitudinal as dlaw
        from tests.studies.ltmle_crossfit_properties import sample as s
        return s(dlaw.PROBS, n, seed)
    if which == "M":
        from tests import discrete_law_longitudinal as dlaw
        from tests.studies import longitudinal_msm_properties as ms
        return ms.sample(dlaw.PROBS, n, seed)
    if which == "S":
        return law.sample(law.LAW_D, n, seed)
    return law.sample_clustered(n, pilot.CLUSTER_SIZE, seed)


def one(args):
    which, n, seed = args
    warnings.simplefilter("ignore")
    frame = sample(which, n, seed)
    t0 = time.process_time()
    seeds = CrossFitPlan(n_folds=5, random_state=seed, repeats=3).seeds()
    fits = [fit_at(which, frame, s) for s in seeds]
    cpu = (time.process_time() - t0) / 3
    combined = median_estimates([f.estimates for f in fits])
    rows = []
    for k, e in combined.items():
        parts = [f.estimates[k] for f in fits]
        psis = np.array([p.psi for p in parts])
        disp = float(np.median((psis - e.psi) ** 2))
        rows.append((seed, k, parts[0].psi, parts[0].std_error, e.psi, e.std_error,
                     float(np.median([p.variance for p in parts])), disp, cpu))
    return rows


if __name__ == "__main__":
    which, n, reps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    seed0 = int(sys.argv[5]) if len(sys.argv) > 5 else 46_100_000
    t0 = time.time()
    with Pool(jobs) as pool:
        rows = [r for part in pool.imap_unordered(one, [(which, n, seed0 + s) for s in range(reps)]) for r in part]
    cols = ["seed", "name", "psi0", "se0", "psi_med", "se_med", "median_var", "median_disp", "cpu_per_draw"]
    frame = pd.DataFrame(rows, columns=cols)
    tag = "g01_" if os.environ.get("X46_G") else ""
    frame.to_csv(f"{pilot.OUT}/pilot3_{tag}{which}_{n}.csv", index=False)
    print(f"law {which} n {n} samples {reps} (3 draws each) wall {time.time() - t0:.0f}s "
          f"cpu/draw median {frame.groupby('seed').cpu_per_draw.first().median():.2f}s", flush=True)
    for name, part in frame.groupby("name", sort=False):
        truth = pilot.truth_of(which, name)
        out = []
        for label, p, s in (("draw0", "psi0", "se0"), ("median", "psi_med", "se_med")):
            est, se = part[p].to_numpy(), part[s].to_numpy()
            sd = est.std(ddof=1)
            out.append(f"{label}: bias/sd {(est.mean() - truth) / sd:+.3f} se_ratio {se.mean() / sd:.3f} "
                       f"cov {np.mean(np.abs(est - truth) <= 1.96 * se):.3f}")
        share = (part.median_disp / part.se_med ** 2).mean()
        sdr = part.psi_med.std(ddof=1) / part.psi0.std(ddof=1)
        print(f"  {name} (mcse {1/np.sqrt(len(part)):.3f}): " + " | ".join(out)
              + f" | disp share {share:.3f} sd(med)/sd(draw0) {sdr:.3f}", flush=True)

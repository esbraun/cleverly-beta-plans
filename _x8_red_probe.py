"""X8 S1 red cells: is the logit-MSM slope SE shortfall in stratum 2 a stratification defect?

Arms, on independent seeds:
  pooled   the declared stratified fit at total n (stratum 2 has about 0.2 n rows);
  subset   the shipped unstratified logit MSM fit on a sample drawn from the law given V = 2,
           of the size stratum 2 has in the pooled fit.
Prints the empirical SD, the mean reported SE and their ratio for msm[a] in stratum 2 (and 1).
"""
import sys
import warnings

import numpy as np
import pandas as pd

warnings.simplefilter("ignore")
from cleverly.estimators import TMLE
from cleverly.utils.parallel import map_parallel
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as props


def pooled(args):
    n, seed = args
    frame = law.sample(n, seed)
    result = props.fit_msm(frame)
    return [(s, result[f"msm[a][V={s}]"].psi, result[f"msm[a][V={s}]"].std_error) for s in (1, 2)]


def subset(args):
    n, seed, stratum = args
    frame = law.sample(int(n / law.base.P_V[stratum] * 1.6), seed)
    frame = frame[frame["V"] == stratum].iloc[:n].reset_index(drop=True)
    result = (
        TMLE(msm=props.L1_MSM, outcome_learner=props.logistic(), treatment_learner=props.logistic(),
             cross_fit=False, simultaneous=False, max_iter=100, tol=1e-10, random_state=0)
        .fit(frame, outcome="Y", treatment="A", covariates=["W"])
        .single()
    )
    return [(stratum, result["msm[a]"].psi, result["msm[a]"].std_error)]


def report(label, rows, truth_of):
    d = pd.DataFrame(rows, columns=["s", "est", "se"])
    for s, x in d.groupby("s"):
        sd = x.est.std()
        boot = [np.mean(b.se) / np.std(b.est, ddof=1) for b in
                (x.sample(len(x), replace=True, random_state=i) for i in range(400))]
        cover = np.mean(np.abs(x.est - truth_of(s)) <= 1.959964 * x.se)
        print(f"{label} V={s} R={len(x)} sd {sd:.4f} se {x.se.mean():.4f} ratio {x.se.mean() / sd:.3f} "
              f"[{np.quantile(boot, 0.005):.3f}, {np.quantile(boot, 0.995):.3f}] cover {cover:.3f} "
              f"bias/sd {(x.est.mean() - truth_of(s)) / sd:+.3f}", flush=True)


truth = lambda s: law.TRUTH_MSM["logit"][f"msm[a][V={s}]"]  # noqa: E731
which, n, reps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
base = 7_700_000 + n
if which == "pooled":
    out = map_parallel(pooled, [((n, base + r),) for r in range(reps)], n_jobs=16)
    report(f"pooled n={n}", [row for rows in out for row in rows], truth)
else:
    stratum = int(which[-1])
    out = map_parallel(subset, [((n, base + r, stratum),) for r in range(reps)], n_jobs=16)
    report(f"subset n_s={n}", [row for rows in out for row in rows], truth)

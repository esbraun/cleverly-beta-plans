"""X331: the allowance and the unsettled share of the EP rule's fits, through the package.

python -I ep_pilot.py CHECKOUT OUT.csv SECONDS JOBS [FIRST_SEED]
The fit is `_learned_rule_ep_law.optimal_estimator` on the standing law `non_exceptional` (2,000 rows,
2 covariates, 10 folds, known mechanism). `FoldRule.margin` gives each fold's EP curve at every row;
the allowance and U are the formulas of plan section 2. Columns as in regret_pilot.py.
"""
import os, sys, time, warnings
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
sys.path.insert(0, sys.argv[1])
from multiprocessing import Pool
import numpy as np
import pandas as pd
from scipy.stats import norm


def one(seed):
    warnings.filterwarnings("ignore")
    from cleverly.interventions import _rule_learners as rl
    from tests.studies import _learned_rule_ep_law as ep
    from tests.studies import _learned_rule_law as base
    from tests.studies import _learned_rule_optimal_law as law
    curves, treat = [], rl.FoldRule.treat

    def seen(self, covariates):
        curves.append(np.asarray(self.margin(covariates), dtype=float))
        return treat(self, covariates)

    rl.FoldRule.treat = seen
    try:
        frame = law.draw("non_exceptional", 2000, 3310000 + seed)
        result = ep.optimal_estimator(seed).fit(
            frame, outcome="Y", treatment="A", covariates=list(base.COVARIATES),
            treatment_probabilities=law.known_probabilities(frame)).single()
    finally:
        rl.FoldRule.treat = treat
    slab = np.column_stack([c for c in curves if len(c) == 2000])
    if slab.shape[1] != 10:
        raise RuntimeError(f"{slab.shape[1]} fold curves, not 10")
    e = result.estimates[law.ESTIMAND]
    mean = slab.mean(1)
    s = np.sqrt(((slab - mean[:, None]) ** 2).sum(1))
    tail = norm.cdf(-np.abs(mean) / np.maximum(s, 1e-12))
    z, hat = (e.psi - law.law_limit("non_exceptional")["truth"]) / e.std_error, np.mean(np.abs(mean) * tail) / e.std_error
    return dict(seed=seed, z_optimal=z, z_hat=hat, unsettled=np.mean(2 * tail), covers_optimal=abs(z) < 1.96,
                covers_extended=-1.96 - hat < z < 1.96)


if __name__ == "__main__":
    seconds, jobs = float(sys.argv[3]), int(sys.argv[4])
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    start, rows = time.time(), []
    with Pool(jobs) as pool:
        while time.time() - start < seconds:
            rows += pool.map(one, range(seed, seed + 2 * jobs))
            seed += 2 * jobs
    d = pd.DataFrame(rows)
    d.to_csv(sys.argv[2], index=False)
    on = (d.unsettled <= 0.35) & (d.z_hat <= 0.8)
    print(len(d), "hat %.3f sd %.3f U %.3f" % (d.z_hat.mean(), d.z_hat.std(), d.unsettled.mean()), "labelled %.3f" % on.mean(),
          "today %.3f extended %.3f labelled %.3f" % (d.covers_optimal.mean(), d.covers_extended.mean(), d[on].covers_extended.mean()))

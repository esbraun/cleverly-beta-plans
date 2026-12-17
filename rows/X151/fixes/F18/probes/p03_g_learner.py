"""X151-F18 probe 3: which part of the propensity fit carries the missing variance (development).

n = 8,000 scale law (J 400, 120 high clusters at 0.9, lo 0.0065), unclustered TMLE with D2's
outcome learner. Arms:
  d2      D2's treatment learner (penalized logistic on W and v), cross-fitted (p02's "est")
  v_only  unpenalized logistic on v alone (the correct parametric g, 2 parameters), cross-fitted
  d2_is   D2's treatment learner, in sample (cross_fit=False)
  v_is    unpenalized logistic on v alone, in sample
Reads coverage and SE/SD of EY1 and ATE on every fit.

    PYTHONPATH=src:. python p03_g_learner.py <reps> <jobs> <out.txt>
"""

import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from tests.studies import cluster_mass_concentration_laws as d2
from tests.studies import sparse_arm_support as s
from tests.studies import sparse_arm_support_laws as laws

TRUTH = s.inputs()["truths"]["scale_L0.0065_noid"]
EST = ("ey1", "ate")
ARMS = ("d2", "v_only", "d2_is", "v_is")


def v_only(cov):
    j = cov.index("v")
    sel = ColumnTransformer([("v", "passthrough", [j])], remainder="drop")
    return Pipeline([("sel", sel), ("lr", LogisticRegression(penalty=None, max_iter=2000))])


def one(task):
    from cleverly.estimators import TMLE

    arm, rep = task
    law = s._mix(120, 0.9, 0.0065, J=400, M=20)
    d, cov = laws.draw(law, np.random.default_rng([18, 3, rep]))
    q, g = d2.learners()
    if arm.startswith("v"):
        g = v_only(cov)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = TMLE(outcome_learner=q, treatment_learner=g, estimands=EST,
                 cross_fit=not arm.endswith("_is"), random_state=rep).fit(
            d, outcome="Y", treatment="A", covariates=cov).single()
    return arm, {e: (float(r[e].psi), *map(float, r[e].ci)) for e in EST}


def main():
    reps, jobs, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    res = {}
    with ProcessPoolExecutor(jobs) as ex:
        for arm, out in ex.map(one, [(a, i) for a in ARMS for i in range(reps)], chunksize=4):
            res.setdefault(arm, []).append(out)
    lines = []
    for arm, lst in res.items():
        for e in EST:
            a = np.array([o[e] for o in lst])
            t = TRUTH[e]
            cov = ((a[:, 1] <= t) & (t <= a[:, 2])).mean()
            se = (a[:, 2] - a[:, 1]) / (2 * 1.96)
            lines.append(f"{arm:7s} {e} n={len(a)} cov={cov:.3f} se/sd={se.mean() / a[:, 0].std():.3f} "
                         f"sd={a[:, 0].std():.4f} bias/sd={(a[:, 0].mean() - t) / a[:, 0].std():.3f}")
    open(path, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

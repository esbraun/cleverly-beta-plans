"""X151-F18 probe 2: estimated vs known treatment mechanism on p01's rungs (development probe).

Same laws and seeds family as p01 (own seeds here); unclustered cross-fitted TMLE with D2's
learners. Arm "est" fits g; arm "known" passes the true propensity (hi in high clusters, lo
elsewhere) as treatment_probabilities=. Reads coverage and SE/SD of the EY1 and ATE intervals
on every fit (labels ignored: known-g fits take no count label).

    PYTHONPATH=src:. python p02_known_g.py <reps> <jobs> <out.txt>
"""

import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tests.studies import cluster_mass_concentration_laws as d2
from tests.studies import sparse_arm_support as s
from tests.studies import sparse_arm_support_laws as laws

RUNGS = {"n2000": (100, 0.026), "n8000": (400, 0.0065)}
TRUTH = s.inputs()["truths"]["scale_L0.0065_noid"]
EST = ("ey1", "ate")


def one(task):
    from cleverly.estimators import TMLE

    rung, rep, known = task
    J, lo = RUNGS[rung]
    law = s._mix(int(0.3 * J), 0.9, lo, J=J, M=20)
    rng = np.random.default_rng([18, 2, J, rep])
    d, cov = laws.draw(law, rng)
    q, g = d2.learners()
    kw = {"outcome": "Y", "treatment": "A", "covariates": cov}
    if known:
        p1 = np.where(d["v"] == 1, 0.9, lo)
        d["g1"], d["g0"] = p1, 1 - p1
        kw["treatment_probabilities"] = {1: "g1", 0: "g0"}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = TMLE(outcome_learner=q, treatment_learner=g, estimands=EST, cross_fit=True,
                 random_state=rep).fit(d, **kw).single()
    out = {}
    for e in EST:
        x = r[e]
        lo_, hi_ = x.ci
        out[e] = (float(x.psi), float(lo_), float(hi_))
    return rung, known, out


def main():
    reps, jobs, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    tasks = [(r, i, k) for r in RUNGS for k in (False, True) for i in range(reps)]
    res = {}
    with ProcessPoolExecutor(jobs) as ex:
        for rung, known, out in ex.map(one, tasks, chunksize=4):
            res.setdefault((rung, known), []).append(out)
    lines = []
    for (rung, known), lst in res.items():
        for e in EST:
            a = np.array([o[e] for o in lst])
            t = TRUTH[e]
            cov = ((a[:, 1] <= t) & (t <= a[:, 2])).mean()
            se = (a[:, 2] - a[:, 1]) / (2 * 1.96)
            lines.append(f"{rung} {'known' if known else 'est  '} {e} n={len(a)} cov={cov:.3f} "
                         f"se/sd={se.mean() / a[:, 0].std():.3f} bias/sd={(a[:, 0].mean() - t) / a[:, 0].std():.3f}")
    open(path, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

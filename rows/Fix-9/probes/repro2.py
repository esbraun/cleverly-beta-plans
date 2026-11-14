"""Fix-9 reproduction on main: point TMLE, Shift(+1), Gaussian dose. Routes x n x draws.

Prints per fit: route, n, draw, K, SD(IC - EIF)/bound, L2 ratio error / L2 r0, the estimate's
error in SE, and the ratio at the sample maximum against r0 there.
"""
from __future__ import annotations

import json
import time
import sys
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import law  # noqa: E402

from cleverly.estimators import TMLE  # noqa: E402
from cleverly.interventions import Shift  # noqa: E402
import os
if os.environ.get("FIX9_PATCH"):
    import patch; patch.apply()
import cleverly.learners.density as _D
from cleverly.learners.density import default_density_bins  # noqa: E402
bin_edges = lambda a, k: _D.bin_edges(a, k)

PSI = {False: None, True: None}


def oracle_bins(n):
    import math

    return math.ceil(320 * (n / 2000.0) ** (2.0 / 3.0))


def fit(frame, route, truncated):
    n = len(frame)
    a = frame["A"].to_numpy(float)
    kw = {}
    if route.startswith("sl") or route.startswith("hgb"):
        kw["q_bounds"] = (-40.0, 40.0)
    if route == "classifier":
        tl = LogisticRegression(C=1e6, max_iter=1000)
        kw["ratio"] = "classifier"
    elif route == "slclassifier":
        tl = None
        kw["ratio"] = "classifier"
    elif route == "sldensity":
        tl = None
        kw["ratio"] = "density"
    else:
        kind, binrule = route.split(":")
        k = default_density_bins(n) if binrule == "default" else oracle_bins(n)
        kw["density_bins"] = k
        kw["ratio"] = "density"
        if kind == "oracle":
            tl = law.OracleHazard(tuple(bin_edges(a, k)), truncated)
        elif kind == "hgb":
            from sklearn.ensemble import HistGradientBoostingClassifier
            tl = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                                min_samples_leaf=20, early_stopping=False, random_state=0)
        elif kind == "interacted":
            tl = law.InteractedHazard(C=10.0)
        else:
            tl = LogisticRegression(C=1e6, max_iter=2000)
    pol = Shift(law.DELTA, cap=law.HI if truncated else None)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = (
            TMLE(
                policies=(pol,),
                outcome_learner=law.LinearOutcome(0),
                treatment_learner=tl,
                cross_fit=route.startswith("sl") or route.startswith("hgb"),
                simultaneous=False,
                max_iter=100,
                tol=1e-10,
                random_state=0,
                **kw,
            )
            .fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"])
            .single()
        )
    return res, kw.get("density_bins")


def main():
    route, n, draws, truncated = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] == "1"
    psi, bound = json.load(open("/tmp/claude-0/fix9-plan/truth.json"))[str(int(truncated))]
    for d in range(draws):
        T0 = time.time()
        frame = law.draw(n, 1000 * n + d + (500 if truncated else 0), truncated)
        res, k = fit(frame, route, truncated)
        names = [s for s in res.names if s.startswith("ey_policy")] if hasattr(res, "names") else None
        name = names[0] if names else list(res.estimates.keys())[0]
        est = res[name]
        ic = np.asarray(est.influence_curve)
        e = law.eif(frame, psi, truncated)
        gap = float(np.std(ic - e) / bound)
        w1, w2, a = (frame[c].to_numpy(float) for c in ("W1", "W2", "A"))
        r_true = law.r0(a, w1, w2, truncated)
        r_hat = np.asarray(res.nuisance.policies.policy_ratio[:, 0], float)
        l2 = float(np.sqrt(np.mean((r_hat - r_true) ** 2)))
        top = int(np.argmax(a))
        order = np.argsort(a)[::-1]
        top20 = order[:20]
        share = float(np.sum((r_hat - r_true)[top20] ** 2) / np.sum((r_hat - r_true) ** 2))
        out = dict(
            mmin=int(os.environ.get("MMIN", "20")), grid=os.environ.get("FIX9_GRID","hybrid"), rep=os.environ.get("FIX9_REPR","mm"), sec=round(time.time()-T0,1), route=route, n=n, draw=d, trunc=int(truncated), K=k, gap=round(gap, 4),
            l2=round(l2, 4), err_se=round((float(est.psi) - psi) / float(np.sqrt(est.variance)), 3),
            se_ratio=round(float(np.sqrt(est.variance)) * np.sqrt(n) / bound, 4),
            rmax_hat=round(float(r_hat[top]), 4), rmax_true=round(float(r_true[top]), 4),
            top20_share=round(share, 3),
        )
        print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()

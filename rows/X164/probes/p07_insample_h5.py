"""X164 p07: the in-sample horizon-5 alarm of p02, beside LTMLE on the same draws, and whether
the fit warns (``SparseInfluenceWarning``) on the horizon-5 estimates.

Usage: python p07_insample_h5.py <reps>.  Same law, n and learners as p02, n_folds=1.
"""
from __future__ import annotations

import sys
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import _law5  # noqa: E402

N = 2000


def one(rep):
    from sklearn.linear_model import LinearRegression, LogisticRegression

    from cleverly import Repeated
    from cleverly.longitudinal import LTMLE, SDR

    frame = _law5.draw(N, 1000 + rep)
    rows = []
    for est in (SDR, LTMLE):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            r = est({"always": 1, "never": 0}, reference="never", n_folds=1,
                    outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
                    treatment_learner=LogisticRegression(max_iter=1000),
                    censoring_learner=LogisticRegression(max_iter=1000),
                    random_state=rep, simultaneous=False).fit(
                frame, outcome=Repeated([f"Y{t}" for t in range(1, 6)]), **_law5.roles())
        sparse = " ".join(str(w.message) for w in caught if type(w.message).__name__ == "SparseInfluenceWarning")
        for k, e in r.estimates.items():
            if "t=5" in k:
                rows.append(dict(rep=rep, est=est.__name__, estimand=k, psi=e.psi, se=e.std_error,
                                 lo=e.interval[0] if hasattr(e, "interval") else np.nan,
                                 warned=(k.replace(" @", " @") in sparse)))
    return rows


if __name__ == "__main__":
    reps = int(sys.argv[1])
    truth = _law5.truth()
    with Pool(4) as pool:
        out = pool.map(one, range(reps))
    d = pd.DataFrame([r for rows in out for r in rows])
    d["truth"] = d.estimand.map(truth)
    d["z"] = (d.psi - d.truth) / d.se
    d["cover"] = d.z.abs() <= 1.959964
    s = d.groupby(["est", "estimand"]).agg(sd=("psi", "std"), se=("se", "mean"), cover_wald_identity=("cover", "mean"),
                                           warned=("warned", "mean"))
    s["se_ratio"] = s.se / s.sd
    print(s.round(3).to_string())

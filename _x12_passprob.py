"""Pass probability of the DR and mechanism/density-only positive cells at their declared n.

usage: _x12_passprob.py STUDY DRAWS JOBS   (STUDY in s1, s2). Not committed.
The bias verdict passes when the 99% interval of the mean error lies inside 0.25 empirical SDs.
"""
import json, sys, warnings
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
from joblib import Parallel, delayed
from scipy.stats import norm, t as student

which, draws, jobs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])

def one(d):
    import os; os.environ["OPENBLAS_NUM_THREADS"] = "1"
    warnings.simplefilter("ignore")
    if which == "s2":
        from tests.studies import longitudinal_mtp_common as c, longitudinal_mtp_properties as p
        f = c.sample_continuous(2000, 20261251 + d)
        return {
            "up__both_correct": p.continuous_fit(f, "both_correct")[p.UP].psi,
            "up__outcome_correct": p.continuous_fit(f, "outcome_correct")[p.UP].psi,
            "up__mechanism_correct": p.continuous_fit(f, "mechanism_correct")[p.UP].psi,
            "history__declared_inverse": p.history_fit(f)[p.HISTORY].psi,
        }
    from tests.studies import canonical_policy_point_mtp as s, policy_point_mtp_properties as p
    f = s.sample(2000, 20261251 + d)
    out = {}
    for cfg in ("both_correct", "outcome_correct", "density_correct"):
        out[f"x1_25__{cfg}"] = s.fit(f, configuration=cfg, chosen=p._pair("x1.25"))[p.X125].psi
    out["halve__declared_inverse"] = s.fit(f, configuration="density_correct", chosen=p._pair("halve below 3"))[p.HALVE].psi
    return out

rows = Parallel(n_jobs=jobs)(delayed(one)(d) for d in range(draws))
if which == "s2":
    from tests.studies import longitudinal_mtp_properties as p
    truth = {k: p.TRUTH[p.CONTINUOUS][p.HISTORY if k.startswith("history") else p.UP] for k in rows[0]}
else:
    from tests.studies import canonical_policy_point_mtp as s, policy_point_mtp_properties as p
    truth = {k: s.TRUTH[p.HALVE if k.startswith("halve") else p.X125] for k in rows[0]}
R = 1000
half = student.ppf(0.995, R - 1) / np.sqrt(R)
out = {}
for k in rows[0]:
    v = np.array([r[k] for r in rows]); sd = v.std(ddof=1)
    mu = (v.mean() - truth[k]) / sd; mc = 1 / np.sqrt(len(v))
    # the cell's mean standardized error ~ N(mu, 1/sqrt(R)); pass if |mean| + half < 0.25
    spread = 1 / np.sqrt(R)
    lim = 0.25 - half
    pp = norm.cdf((lim - mu) / spread) - norm.cdf((-lim - mu) / spread)
    out[k] = {"standardized_bias": round(float(mu), 4), "mc_se": round(mc, 4), "pass_probability": round(float(pp), 4)}
print(json.dumps({"study": which, "draws": draws, "cells": out}), flush=True)

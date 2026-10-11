"""S2 second-declaration probe at n = 2,000 (160 oracle bins). Not committed.

Per arm: mean standardized error (empirical SD), mean reported SE / bound, empirical SD / bound.
"""
import json, sys, warnings
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
from joblib import Parallel, delayed

def one(d):
    import warnings; warnings.simplefilter("ignore")
    from tests.studies import longitudinal_mtp_common as c, longitudinal_mtp_properties as p
    f = c.sample_continuous(2000, 20261601 + d)
    out = {}
    for cfg in ("both_correct", "outcome_correct", "mechanism_correct", "both_wrong"):
        e = p.continuous_fit(f, cfg)[p.UP]; out["up__" + cfg] = (float(e.psi), float(e.std_error))
    e = p.history_fit(f)[p.HISTORY]; out["history__declared"] = (float(e.psi), float(e.std_error))
    e = p.history_fit(f, drop_inverse=True)[p.HISTORY]; out["history__dropped"] = (float(e.psi), float(e.std_error))
    e = p.random_fit(f)[p.RANDOM_NAME]; out["randomized"] = (float(e.psi), float(e.std_error))
    e = p.msm_fit(f)[p.MSM_NAME]; out["msm"] = (float(e.psi), float(e.std_error))
    out["untargeted"] = (float(p.untargeted(f, "mechanism_correct")), float("nan"))
    return out

from tests.studies import longitudinal_mtp_properties as p, canonical_longitudinal_mtp as s
draws, jobs = int(sys.argv[1]), int(sys.argv[2])
rows = Parallel(n_jobs=jobs)(delayed(one)(d) for d in range(draws))
T = s.TRUTH[s.CONTINUOUS]
truth = {k: T[p.UP] for k in rows[0] if k.startswith("up") or k == "untargeted"}
truth.update({"history__declared": T[p.HISTORY], "history__dropped": T[p.HISTORY], "randomized": p.RANDOM_TRUTH, "msm": p.MSM_TRUTH})
bound = {"up__both_correct": p.EFFICIENCY_SD["up"], "randomized": p.EFFICIENCY_SD["randomized_mtp"], "msm": p.EFFICIENCY_SD["msm_mtp"]}
out = {}
for k in rows[0]:
    est = np.array([r[k][0] for r in rows]); se = np.array([r[k][1] for r in rows])
    sd = est.std(ddof=1); err = est - truth[k]
    rec = {"std_bias_empirical": round(float(err.mean() / sd), 4) if sd > 0 else None,
           "std_bias_bound_2000": round(float(err.mean() / (p.EFFICIENCY_SD["up"] / np.sqrt(2000))), 4),
           "se_ratio": round(float(np.nanmean(se) / sd), 4) if sd > 0 else None}
    if k in bound:
        b = bound[k] / np.sqrt(2000)
        rec.update({"empirical_over_bound": round(float(sd / b), 4), "reported_over_bound": round(float(np.nanmean(se) / b), 4)})
    out[k] = rec
print(json.dumps({"draws": draws, "cells": out}, indent=1), flush=True)

"""S1 fresh-declaration probe at n = 2,000 (320 oracle bins). Not committed."""
import json, sys, warnings
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
from joblib import Parallel, delayed

def one(d):
    import warnings; warnings.simplefilter("ignore")
    from tests.studies import canonical_policy_point_mtp as s, policy_point_mtp_properties as p
    f = s.sample(2000, 20261701 + d)
    out = {}
    for cfg in ("both_correct", "outcome_correct", "density_correct", "both_wrong"):
        e = s.fit(f, configuration=cfg, chosen=p._pair("x1.25"))[p.X125]; out["x1_25__" + cfg] = (float(e.psi), float(e.std_error))
    e = s.fit(f, chosen=p._pair("piecewise"))[p.NAMES["piecewise"]]; out["piecewise"] = (float(e.psi), float(e.std_error))
    e = s.fit(f, chosen=p._pair("halve below 3"))[p.HALVE]; out["halve"] = (float(e.psi), float(e.std_error))
    e = s.fit(f, configuration="density_correct", chosen=p._pair("halve below 3"))[p.HALVE]; out["halve__density"] = (float(e.psi), float(e.std_error))
    with p._inverse_dropped(True):
        e = s.fit(f, configuration="density_correct", chosen=p._pair("halve below 3"))[p.HALVE]; out["halve__dropped"] = (float(e.psi), float(e.std_error))
    return out

from tests.studies import canonical_policy_point_mtp as s, policy_point_mtp_properties as p
draws, jobs = int(sys.argv[1]), int(sys.argv[2])
rows = Parallel(n_jobs=jobs)(delayed(one)(d) for d in range(draws))
truth = {k: (s.TRUTH[p.HALVE] if k.startswith("halve") else s.TRUTH[p.NAMES["piecewise"]] if k == "piecewise" else s.TRUTH[p.X125]) for k in rows[0]}
bound = {"x1_25__both_correct": p.EFFICIENCY_SD["x1_25"], "piecewise": p.EFFICIENCY_SD["piecewise"], "halve": p.EFFICIENCY_SD["halve"]}
out = {}
for k in rows[0]:
    est = np.array([r[k][0] for r in rows]); se = np.array([r[k][1] for r in rows])
    sd = est.std(ddof=1); err = est - truth[k]
    rec = {"std_bias_empirical": round(float(err.mean() / sd), 4) if sd > 0 else None, "se_ratio": round(float(se.mean() / sd), 4) if sd > 0 else None,
           "std_bias_bound": round(float(err.mean() / (p.EFFICIENCY_SD["x1_25"] / np.sqrt(2000))), 4)}
    if k in bound:
        b = bound[k] / np.sqrt(2000); rec.update({"empirical_over_bound": round(float(sd / b), 4), "reported_over_bound": round(float(se.mean() / b), 4)})
    out[k] = rec
print(json.dumps({"draws": draws, "cells": out}, indent=1), flush=True)

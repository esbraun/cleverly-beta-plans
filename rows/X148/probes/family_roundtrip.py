"""X148 probe 2: per family: summary vs to_frame numbers, save/load round trip, global state."""
import sys, re, time, warnings, traceback, json, io, pickle
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.unit.test_plotting_result_matrix import FAMILIES
from cleverly.estimators.serialize import dumps, loads
only = sys.argv[1:] 
out = []
def nums(line):
    return [float(x) for x in re.findall(r"-?\d+\.\d+(?:e-?\d+)?|-?\d+(?:e-?\d+)", line.replace(",", ""))]
for name, fit in FAMILIES.items():
    if only and name not in only: continue
    rec = {"family": name}
    try:
        np.random.seed(123); st0 = np.random.get_state()[1][:5].copy()
        filt0 = list(warnings.filters); figs0 = plt.get_fignums()
        t = time.time()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = fit()
        rec["fit_s"] = round(time.time()-t, 1)
        rec["type"] = type(r).__name__
        rec["rng_touched"] = bool((np.random.get_state()[1][:5] != st0).any())
        rec["filters_changed"] = list(warnings.filters) != filt0
        rec["figs_left"] = plt.get_fignums() != figs0
        s = str(r.summary()); fr = r.to_frame()
        rec["frame_cols"] = list(fr.columns)
        # summary vs frame
        mism = []
        lines = s.splitlines()
        namecol = "estimand" if "estimand" in fr.columns else None
        if namecol and "psi" in fr.columns:
            for _, row in fr.iterrows():
                alias = str(row[namecol])
                cand = [l for l in lines if l.strip().startswith(alias + " ") or l.strip().split("  ")[0].strip() == alias]
                if not cand:
                    mism.append(f"{alias}: not in summary"); continue
                v = nums(cand[0][len(alias)+cand[0].index(alias):])
                if not v: mism.append(f"{alias}: no numbers"); continue
                psi = row["psi"]
                if not np.isfinite(psi): continue
                if not any(abs(x - psi) <= max(6e-4*abs(psi), 6e-4) or (abs(psi)>0 and abs(x/psi-1)<6e-3) for x in v[:1]):
                    mism.append(f"{alias}: summary first number {v[0]} vs psi {psi:.5g} | {cand[0].strip()}")
                if "ci_lower" in fr.columns and np.isfinite(row.get("ci_lower", np.nan)):
                    lo, hi = row["ci_lower"], row["ci_upper"]
                    if not (any(abs(x-lo) <= max(6e-3*abs(lo),6e-4) for x in v) and any(abs(x-hi) <= max(6e-3*abs(hi),6e-4) for x in v)):
                        mism.append(f"{alias}: CI [{lo:.4g},{hi:.4g}] not in line | {cand[0].strip()}")
        rec["summary_mismatch"] = mism
        # covariance diag vs se
        try:
            names = list(r.estimates)
            cov = np.asarray(r.covariance(names))
            se = np.array([r.estimates[n].std_error for n in names], float)
            d = np.sqrt(np.diag(cov))
            bad = [(n, float(a), float(b)) for n, a, b in zip(names, d, se) if np.isfinite(b) and abs(a-b) > 1e-6*max(1,b)]
            rec["cov_vs_se"] = bad[:5]
        except Exception as e:
            rec["cov_vs_se"] = f"{type(e).__name__}: {str(e)[:150]}"
        # round trip
        t = time.time(); b = dumps(r); rec["bytes"] = len(b); rec["dump_s"] = round(time.time()-t,2)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r2 = loads(b)
        rec["load_warnings"] = sorted({x.category.__name__ for x in w})
        rec["summary_same"] = str(r2.summary()) == s
        f2 = r2.to_frame()
        rec["frame_same"] = f2.equals(fr) if isinstance(fr, pd.DataFrame) else str(f2)==str(fr)
        rec["type_same"] = type(r2) is type(r)
        # double round trip byte stable
        rec["redump_same"] = dumps(r2) == b
    except Exception as e:
        rec["error"] = f"{type(e).__name__}: {str(e)[:300]}"
        rec["tb"] = traceback.format_exc()[-800:]
    print(json.dumps(rec, default=str), flush=True)

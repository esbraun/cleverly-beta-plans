"""Post-run probe: is H3's logit-MSM SE shortfall a fit_msm defect or a finite-sample red?

Exploratory, not a declared run. Seeds are 2**40 + offset + r (above every 32-bit
stream_seed of the declared run, so disjoint). Run from the cleverly-tmle root:

    python <this file> <out.csv> <mode>

mode "eff":  print H3's exact efficiency SDs (contamination EIF on the 36-point law)
mode "n2000" / "n8000": fits of fit_msm at that n, rows appended incrementally
mode "big":  one fit at n = 400,000, sqrt(n) SE against the efficiency SD, and the fitted
             curve per support point against the exact EIF
"""
import sys, os, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.getcwd())
from tests.studies import small_sample_laws as L
from tests.studies import stratified_alternating_law as alt
from tests import discrete_law

NAMES = L.H3_NAMES
SUPPORT = [(i,) for i in range(len(alt.SUPPORT))]


def eff():
    p = L.h3_probs()
    out = {}
    for name in NAMES:
        e = np.real(np.asarray(discrete_law.contamination_eif(alt.functional(name, "logit"), p, SUPPORT)))
        out[name] = (float(np.sum(p * e)), float(np.sqrt(np.sum(p * e**2))), e)
    return out


def one(n, r, offset):
    seed = 2**40 + offset + r
    frame = L.h3_sample(n, seed)
    try:
        fit = L.h3_fit(frame)
    except Exception as exc:  # noqa: BLE001
        return [dict(n=n, r=r, name=nm, err=repr(exc)[:80]) for nm in NAMES]
    rows = []
    for nm in NAMES:
        est = fit[nm]
        rows.append(dict(n=n, r=r, name=nm, psi=float(est.psi), se=float(est.plugin_std_error)))
    return rows


if __name__ == "__main__":
    out, mode = sys.argv[1], sys.argv[2]
    warnings.simplefilter("ignore")
    if mode == "eff":
        for nm, (m, sd, _) in eff().items():
            print(nm, "truth", L.h3_truths()[nm], "eif mean", m, "eff sd", sd)
        sys.exit()
    if mode == "big":
        n = 400_000
        frame = L.h3_sample(n, 2**40 + 9_000_000)
        fit = L.h3_fit(frame)
        e = eff()
        cell = np.array([alt.SUPPORT.index(tuple(x)) for x in frame[["V", "W", "A", "Y"]].to_numpy().tolist()])
        for nm in NAMES:
            est = fit[nm]
            ic = np.asarray(est.influence_curve, float)
            # per support point mean of the fitted curve, rescaled to unit-sum form
            scale = np.sqrt(np.mean(ic**2)) / e[nm][1] if e[nm][1] > 0 else np.nan
            per = pd.Series(ic).groupby(cell).mean()
            exact = e[nm][2][per.index]
            ratio = np.corrcoef(per.to_numpy(), exact)[0, 1]
            slope = np.polyfit(exact, per.to_numpy(), 1)[0]
            print(nm, "psi", est.psi, "truth", L.h3_truths()[nm], "sqrt(n) se", np.sqrt(n) * est.plugin_std_error,
                  "eff sd", e[nm][1], "corr(fitted curve, exact eif) over cells", ratio, "slope", slope,
                  "max abs diff after slope", np.max(np.abs(per.to_numpy() / slope - exact)))
        sys.exit()
    n = {"n2000": 2000, "n8000": 8000}[mode]
    R = int(sys.argv[3])
    start = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    offset = {"n2000": 0, "n8000": 1_000_000}[mode]
    from joblib import Parallel, delayed
    for lo in range(start, R, 200):
        res = Parallel(n_jobs=4)(delayed(one)(n, r, offset) for r in range(lo, min(lo + 200, R)))
        pd.DataFrame([x for rows in res for x in rows]).to_csv(out, mode="a", header=not os.path.exists(out), index=False)
        print("done", min(lo + 200, R), flush=True)

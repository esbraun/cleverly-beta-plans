"""X151-F5/F4 probe 3: the calibrated propensity in the variance only (iso) and before targeting (isoT).

SPEC is mix:K:LO (D2's mix law with K clusters at 0.9 and LO elsewhere; truths do not depend on
the propensity) or cell:NAME (a D2 cell, its own law and truths). Per replicate:
  lib  - D2's learners; se (library, F1 lead) and se_iso, the same curve with the residual part
         re-weighted by g_n / g_iso (treated) and the matching control weights; for the ATT the
         control weight g/(1-g) is replaced by g_iso/(1-g_iso). psi unchanged.
  isoT - (plattT: the same with Platt scaling, a logistic regression of A on logit g_n) the library refitted with treatment_probabilities = g_iso (the isotonic regression of A
         on the lib fit's cross-fitted, bounded g_n), so the targeting and the curve read it.
Usage: python f5_iso.py SPEC R OUT.csv [variants=lib,isoT] [tag]
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, zlib, json, warnings
import numpy as np, pandas as pd
D2 = "/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2"
sys.path.insert(0, D2)
import d2, cells as C  # noqa: E402
from sklearn.isotonic import IsotonicRegression  # noqa: E402

TR = json.load(open(os.path.join(D2, "truths.json")))
EST = ("ate", "ey1", "ey0", "att")


def setup(spec):
    if spec.startswith("mix:"):
        _, k, lo = spec.split(":"); C.MIX30 = (int(k), 0.9, float(lo))
        return [x for x in C.build_cells() if x["name"] == "iid_mix30"][0], TR["mix30"]
    name = spec.split(":", 1)[1]; c = [x for x in C.build_cells() if x["name"] == name][0]
    return c, TR[c["law"]]


def fit(d, cov, rep, probs=None, lb=None):
    from cleverly.estimators import TMLE
    q, g = d2.learners(); kw = {}; tk = {}
    if probs is not None:
        d = d.assign(p1=probs, p0=1 - probs); kw["treatment_probabilities"] = {1: "p1", 0: "p0"}
        tk["g_bounds"] = (lb, 1 - lb)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return TMLE(outcome_learner=q, treatment_learner=g, random_state=rep, estimands=EST, **tk).fit(
            d, outcome="Y", treatment="A", covariates=cov, id="cl", **kw).single()


def one(args):
    spec, rep, variants, tag = args
    cell, truth = setup(spec)
    rng = np.random.default_rng(np.random.SeedSequence([zlib.crc32(f"f5i:{tag}:{spec}".encode()), rep]))
    d, cov, cl, w = d2.point_draw(cell, rng)
    from cleverly.inference.cluster import influence_variance
    A = d["A"].to_numpy().astype(bool); n = len(d); lb = 5 / (np.sqrt(n) * np.log(n))
    r = fit(d, cov, rep)
    g1 = np.clip(np.asarray(r.nuisance.propensity.values, float)[:, 1], lb, 1 - lb)
    iso = np.clip(IsotonicRegression(out_of_bounds="clip").fit(g1, A.astype(float)).predict(g1), lb, 1 - lb)
    kt = (np.sum(1 / g1[A]))**2 / np.sum(1 / g1[A]**2)
    kc = (np.sum(1 / (1 - g1[~A])))**2 / np.sum(1 / (1 - g1[~A])**2)
    kti = (np.sum(1 / iso[A]))**2 / np.sum(1 / iso[A]**2)
    kci = (np.sum(1 / (1 - iso[~A])))**2 / np.sum(1 / (1 - iso[~A])**2)
    nblocks = len(np.unique(iso))
    from sklearn.linear_model import LogisticRegression
    lg = np.log(g1 / (1 - g1)).reshape(-1, 1)
    platt = np.clip(LogisticRegression(C=np.inf, max_iter=2000).fit(lg, A).predict_proba(lg)[:, 1], lb, 1 - lb)
    cal = {"iso": iso, "platt": platt}
    rows = []
    fits = {"lib": r}
    if "isoT" in variants:
        fits["isoT"] = fit(d, cov, rep, probs=iso, lb=lb)
    if "plattT" in variants:
        fits["plattT"] = fit(d, cov, rep, probs=platt, lb=lb)
    for v, rr in fits.items():
        fl = rr.fluctuations["mean"].targeted.arms
        Q = {1: np.asarray(fl[1.0], float), 0: np.asarray(fl[0.0], float)}
        for e in EST:
            est = rr[e]; psi = float(est.psi); ic = np.asarray(rr.influence_curves[e], float)
            row = dict(spec=spec, rep=rep, variant=v, est=e, truth=truth[e], psi=psi,
                       se=float(est.std_error), lo_ci=float(est.ci[0]), hi_ci=float(est.ci[1]),
                       label=str(est.support.label),
                       df=float(est.reference_df) if est.reference_df is not None else np.inf,
                       kish_t=kt, kish_c=kc, kish_t_iso=kti, kish_c_iso=kci, nblocks=nblocks)
            if v == "lib":
                for nm, gc in cal.items():
                    if e != "att":
                        P = {"ate": Q[1] - Q[0], "ey1": Q[1], "ey0": Q[0]}[e] - psi
                        s = np.where(A, g1 / gc, (1 - g1) / (1 - gc))
                        row["se_" + nm] = float(np.sqrt(influence_variance(P + (ic - P) * s, cl)))
                    else:
                        # control rows of the ATT curve carry -g/(1-g) (Y - Q0)/p only
                        ga = np.clip(g1, 0.025, 0.975)  # the att default bounds
                        s = np.where(A, 1.0, (gc / (1 - gc)) / (ga / (1 - ga)))
                        row["se_" + nm] = float(np.sqrt(influence_variance(ic * s, cl, centring=A.astype(float))))
            rows.append(row)
    return rows


if __name__ == "__main__":
    from multiprocessing import Pool
    spec, R, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    variants = sys.argv[4].split(",") if len(sys.argv) > 4 else ["lib", "isoT"]
    tag = sys.argv[5] if len(sys.argv) > 5 else "a"
    with Pool(int(os.environ.get("JOBS", "4"))) as p:
        rows = [x for rs in p.imap_unordered(one, [(spec, r, variants, tag) for r in range(R)], chunksize=4) for x in rs]
    pd.DataFrame(rows).to_csv(out, index=False)

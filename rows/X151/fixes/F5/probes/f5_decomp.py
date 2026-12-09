"""X151-F5/F4 probe: decompose the point TMLE variance shortfall on D2's mix6 / mix30 laws.

Per replicate (D2's point_draw, seeds SeedSequence([crc32("f5p:" + cell), rep])) and per fit
variant, per estimand: psi, the library SE (clustered, the F1 lead), the unclustered Var_n(IC)/n,
the variance of the curve's residual and plug-in parts, and the oracle linear term
L = P_n D(Q0, g0) with the true outcome regression and propensity.

Usage: python f5_decomp.py CELL R OUT.csv [variants]
variants (comma list): lib (D2's learners), kg (known propensity), oq (oracle Q, learned g),
oqkg (both), gb (D2's learners, g_bounds (0.001, 0.999)), ins (D2's learners, cross_fit=False)
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, zlib, json, warnings
import numpy as np, pandas as pd
D2 = "/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2"
sys.path.insert(0, D2)
import d2, cells as C  # noqa: E402
from _law import Q_bin, OracleQ  # noqa: E402  (S1's law, on d2's path)
from sklearn.linear_model import LogisticRegression  # noqa: E402

TRUTH = json.load(open(os.path.join(D2, "truths.json")))
EST = ("ate", "ey1", "ey0", "att")


def oracle_ic(d, law):
    W = d[[f"w{j}" for j in range(6)]].to_numpy(); A = d["A"].to_numpy(); Y = d["Y"].to_numpy()
    hi, lo = (C.MIX if law == "mix6" else C.MIX30)[1:]
    g = np.where(d["v"].to_numpy() > 0.5, hi, lo)
    q1, q0 = Q_bin(1, W), Q_bin(0, W); t = TRUTH[law] if law in TRUTH else TRUTH[f"iid_{law}"]
    d1 = A / g * (Y - q1) + q1 - t["ey1"]
    d0 = (1 - A) / (1 - g) * (Y - q0) + q0 - t["ey0"]
    p = g.mean()
    datt = ((A - (1 - A) * g / (1 - g)) * (Y - q0) + A * (q1 - q0 - t["att"])) / p
    return {"ey1": d1, "ey0": d0, "ate": d1 - d0, "att": datt}, g


def fit(variant, d, cov, g0, rep):
    from cleverly.estimators import TMLE
    q, g = d2.learners()
    kw = {}
    if variant in ("oq", "oqkg"):
        q = OracleQ()
    if variant in ("kg", "oqkg"):
        d = d.assign(p1=g0, p0=1 - g0); kw["treatment_probabilities"] = {1: "p1", 0: "p0"}
    tk = {"cross_fit": False} if variant == "ins" else {}
    if variant in ("kg", "oqkg", "gb"):
        tk["g_bounds"] = (0.001, 0.999)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = TMLE(outcome_learner=q, treatment_learner=g, random_state=rep, estimands=EST, **tk).fit(
            d, outcome="Y", treatment="A", covariates=cov, id="cl", **kw)
    return res.single()


def one(args):
    cell, rep, variants = args
    c = [x for x in C.build_cells() if x["name"] == cell][0]
    rng = np.random.default_rng(np.random.SeedSequence([zlib.crc32(("f5p:" + cell).encode()), rep]))
    d, cov, cl, w = d2.point_draw(c, rng)
    D0, g0 = oracle_ic(d, c["law"])
    A = d["A"].to_numpy().astype(bool); n = len(d)
    rows = []
    for v in variants:
        r = fit(v, d, cov, g0, rep)
        fl = r.fluctuations["mean"].targeted.arms
        Q1, Q0 = np.asarray(fl[1.0], float), np.asarray(fl[0.0], float)
        gn = None
        for e in EST:
            ic = np.asarray(r.influence_curves[e], float); est = r[e]
            psi = float(est.psi)
            row = dict(cell=cell, rep=rep, variant=v, est=e, psi=psi, L=float(D0[e].mean()),
                       varL=float(np.var(D0[e], ddof=1) / n),
                       se=float(est.std_error), lo=float(est.ci[0]), hi=float(est.ci[1]),
                       df=float(est.reference_df) if est.reference_df is not None else np.inf,
                       label=str(est.support.label), var_uncl=float(np.var(ic, ddof=1) / n))
            if e != "att":
                P = {"ate": Q1 - Q0, "ey1": Q1, "ey0": Q0}[e] - psi
                R = ic - P
                row.update(var_R=float(np.sum(R**2) / n**2), var_P=float(np.var(P, ddof=1) / n),
                           cov_RP=float(2 * np.sum((R - R.mean()) * (P - P.mean())) / n**2),
                           var_R_lowtr=float(np.sum((R * (A & (g0 < 0.5)))**2) / n**2),
                           var_R_hictl=float(np.sum((R * (~A & (g0 > 0.5)))**2) / n**2))
            # true-curve second moment restricted to the same rows, for comparison
            row["varD0_lowtr"] = float(np.sum((D0[e] * (A & (g0 < 0.5)))**2) / n**2)
            row["varD0_hictl"] = float(np.sum((D0[e] * (~A & (g0 > 0.5)))**2) / n**2)
            row["n_lowtr"] = int((A & (g0 < 0.5)).sum()); row["n_hictl"] = int((~A & (g0 > 0.5)).sum())
            rows.append(row)
    return rows


if __name__ == "__main__":
    from multiprocessing import Pool
    cell, R, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    variants = sys.argv[4].split(",") if len(sys.argv) > 4 else ["lib", "kg", "oq", "oqkg", "ins"]
    start = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    with Pool(int(os.environ.get("JOBS", "4"))) as p:
        rows = [x for rs in p.imap_unordered(one, [(cell, r, variants) for r in range(start, start + R)], chunksize=4) for x in rs]
    pd.DataFrame(rows).to_csv(out, index=False)

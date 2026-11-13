# Rev 2.2 pilot for rows/Fix-8/plan.md (Part G, law LG2 of 5.8). Run from /home/user/cleverly-tmle with its .venv python
# and one BLAS thread; it writes per-draw CSVs under /tmp/claude-0/fix8-review, so create that directory first.
# Arguments: R seed0 n h2 gs tag mode [b1] [lin]. mode "cov" fits each draw at LogisticRegression tol 1e-13 and reads
# coverage, SE ratio, binding share and move/SE per regimen and horizon; any other mode fits each draw at tol 1e-10 and
# 1e-13 and compares the moves. "lin" as the ninth argument fits the node-1 outcome learner with LinearRegression too.
# Readings: pilots/rev2-results.txt, section "isotonic_continuous_pilot.py".
import sys, warnings, numpy as np, pandas as pd; warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/home/user/cleverly-tmle/src")
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE
MODE = 'cov' if len(sys.argv) > 7 and sys.argv[7] == 'cov' else 'tol'
R = int(sys.argv[1]); seed0 = int(sys.argv[2]); n = int(sys.argv[3]); h2 = float(sys.argv[4]); gs = float(sys.argv[5]); tag = sys.argv[6]
B1 = float(sys.argv[8]) if len(sys.argv) > 8 else 0.8
LIN = len(sys.argv) > 9 and sys.argv[9] == "lin"
def draw(rng):
    W = rng.normal(size=n)
    A1 = rng.binomial(1, expit(gs * W)); C1 = rng.binomial(1, expit(2.5 - 0.5 * W))
    Y1 = rng.binomial(1, expit(-1.5 + B1 * W - 0.5 * A1)).astype(float)
    L2 = rng.binomial(1, expit(-0.3 + 0.6 * W + 0.4 * A1)).astype(float)
    A2 = rng.binomial(1, expit(gs * W + 0.8 * L2 + 0.5 * A1)); C2 = rng.binomial(1, expit(2.0 - 0.5 * W + 0.5 * L2))
    Y2 = rng.binomial(1, h2 * expit(-0.5 + 1.2 * W * W - 0.4 * A2)).astype(float)
    f = pd.DataFrame(dict(W=W, A1=A1.astype(float), C1=C1.astype(float), Y1=Y1, L2=L2, A2=A2.astype(float), C2=C2.astype(float), Y2=Y2))
    f.loc[f.C1 == 0, ["Y1", "L2", "A2", "C2", "Y2"]] = np.nan
    f.loc[f.Y1 == 1, ["L2", "A2", "C2", "Y2"]] = np.nan
    f.loc[f.C2 == 0, ["Y2"]] = np.nan
    return f
def fit(fr, tol):
    L = lambda: LogisticRegression(C=np.inf, max_iter=100000, tol=tol)
    return LTMLE({"never": 0, "always": 1}, reference="never", n_folds=1, random_state=0, isotonic=True, simultaneous=False,
                 g_bounds=(1e-8, 1.0), max_iter=100, tol=1e-10, outcome_learner=LinearRegression() if LIN else L(), pseudo_learner=LinearRegression(),
                 treatment_learner=L(), censoring_learner=L()).fit(fr, outcome=["Y1", "Y2"], treatment=["A1", "A2"], baseline=["W"],
                 time_varying=[[], ["L2"]], censoring=["C1", "C2"])
x, wq = np.polynomial.hermite_e.hermegauss(120); wq = wq / wq.sum()
def truth(a):
    p1 = expit(-1.5 + B1 * x - 0.5 * a)
    t1 = float(np.sum(wq * p1)); t2 = t1 + float(np.sum(wq * (1 - p1) * h2 * expit(-0.5 + 1.2 * x * x - 0.4 * a)))
    return t1, t2
if MODE == 'cov':
    TR = {rg: truth(a) for rg, a in (("never", 0), ("always", 1))}
    out = []
    for rep in range(R):
        fr = draw(np.random.default_rng(seed0 + rep)); r = fit(fr, 1e-13)
        mv = {(rg, h): (b, a) for rg, _c, h, b, a in r.isotonic_moves}
        for rg in ("never", "always"):
            for h in (1, 2):
                e = r[f"risk_regimen[{rg} @ t={h}]"]; se = float(e.plugin_std_error); after = float(e.psi)
                try: e.std_error; has = True
                except Exception: has = False
                before = mv.get((rg, h), (after, after))[0]; tv = TR[rg][h - 1]
                out.append(dict(rep=rep, rg=rg, h=h, before=before, after=after, se=se, has_se=has, truth=tv,
                                move=abs(after - before) / se, cov_after=abs(after - tv) <= 1.96 * se, cov_before=abs(before - tv) <= 1.96 * se))
    d = pd.DataFrame(out); d.to_csv(f"/tmp/claude-0/fix8-review/iso3cov_{tag}.csv", index=False)
    print(tag, "truths", {k: tuple(round(t, 5) for t in v) for k, v in TR.items()})
    for (rg, h), g in d.groupby(["rg", "h"]):
        gs_ = g[g.has_se]; b = gs_[gs_.move > 1e-6]
        print(tag, rg, h, "R", len(g), "with se", round(g.has_se.mean(), 3), "bind", round((g.move > 1e-6).mean(), 3),
              "cov proj", round(gs_.cov_after.mean(), 4), "cov unproj", round(gs_.cov_before.mean(), 4),
              "sd(after)/mean se", round(gs_.after.std() / gs_.se.mean(), 3), "bias/sd", round((gs_.after - gs_.truth).mean() / gs_.after.std(), 3),
              "move on bound draws mean", round(b.move.mean(), 4) if len(b) else 0, "q90", round(b.move.quantile(0.9), 4) if len(b) else 0, "max", round(g.move.max(), 4),
              "cov proj | bound", round(b.cov_after.mean(), 4) if len(b) else None, "cov unproj | bound", round(b.cov_before.mean(), 4) if len(b) else None)
    sys.exit(0)
rows = []
for rep in range(R):
    fr = draw(np.random.default_rng(seed0 + rep)); rec = {}
    for tol in (1e-10, 1e-13):
        r = fit(fr, tol)
        for rg, _c, h, b, a in r.isotonic_moves:
            e = r[f"risk_regimen[{rg} @ t={h}]"]
            try: e.std_error; has = True
            except Exception: has = False
            rec.setdefault((rg, h), {})[tol] = (abs(a - b) / float(e.plugin_std_error), has)
    for (rg, h), v in rec.items():
        rows.append(dict(rep=rep, rg=rg, h=h, m10=v.get(1e-10, (0.0, None))[0], m13=v.get(1e-13, (0.0, None))[0], has_se=v.get(1e-13, (0, None))[1]))
    if not rec: rows.append(dict(rep=rep, rg="", h=0, m10=0.0, m13=0.0, has_se=None))
d = pd.DataFrame(rows); d.to_csv(f"/tmp/claude-0/fix8-review/iso3_{tag}.csv", index=False)
for thr in (1e-6,):
    mv13 = d[d.m13 > thr]; mv10 = d[d.m10 > thr]
    print(tag, "n", n, "h2", h2, "gs", gs, "R", R, "share(tol1e-13)", round(mv13.rep.nunique()/R, 3), "share(tol1e-10)", round(mv10.rep.nunique()/R, 3),
          "max move/SE", f"{d.m13.max():.3e}", "median on moved", f"{mv13.m13.median() if len(mv13) else 0:.3e}",
          "max rel tol diff", f"{(abs(mv13.m10 - mv13.m13)/mv13.m13).max() if len(mv13) else 0:.2e}",
          "moved with se", round(mv13.has_se.mean(), 3) if len(mv13) else None, mv13.groupby(["rg", "h"]).size().to_dict())

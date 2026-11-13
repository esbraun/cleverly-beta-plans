# Rev 2.2 pilot for rows/Fix-8/plan.md (Part G, 2.7): structural binding on make_point_survival (five horizons, W1 binary,
# W2 four-level, main-terms logistic node regressions, which are not saturated), solved at LogisticRegression tol 1e-10 and
# 1e-13. Run from /home/user/cleverly-tmle with its .venv python and one BLAS thread; arguments are read from sys.argv as
# the first lines show (hazard_scale factors must lie in (0, 1]); per-draw CSVs go under /tmp/claude-0/fix8-plan.
# Readings: pilots/rev2-results.txt, section "isotonic_point_survival_pilot.py".
import sys, warnings, numpy as np, pandas as pd; warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/home/user/cleverly-tmle/src")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_point_survival
from cleverly.longitudinal import LTMLE
R = int(sys.argv[1]); seed0 = int(sys.argv[2]); n = int(sys.argv[3]); node = int(sys.argv[4]); scale = float(sys.argv[5]); tag = sys.argv[6]
COLUMNS = {"outcome": [f"Y{k}" for k in range(1, 6)], "treatment": "A", "baseline": ["W1", "W2"], "censoring": [f"C{k}" for k in range(1, 6)]}
def fit(fr, tol):
    L = lambda: LogisticRegression(C=np.inf, max_iter=100000, tol=tol)
    return LTMLE({"a1": 1, "a0": 0}, n_folds=1, random_state=0, isotonic=True, simultaneous=False, max_iter=100, tol=1e-10,
                 outcome_learner=L(), pseudo_learner=LinearRegression(), treatment_learner=L(), censoring_learner=L()).fit(fr, **COLUMNS)
rows = []
for rep in range(R):
    fr, _ = make_point_survival(n=n, seed=seed0 + rep, layout="wide", hazard_scale={node: scale})
    rec = {}
    for tol in (1e-10, 1e-13):
        r = fit(fr, tol)
        for rg, _c, h, b, a in r.isotonic_moves:
            e = r[f"risk_regimen[{rg} @ t={h}]"]
            try: e.std_error; has = True
            except Exception: has = False
            rec.setdefault((rg, h), {})[tol] = (abs(a - b) / float(e.plugin_std_error), has)
    for (rg, h), v in rec.items():
        m10 = v.get(1e-10, (0.0, None))[0]; m13 = v.get(1e-13, (0.0, None))[0]
        rows.append(dict(rep=rep, rg=rg, h=h, m10=m10, m13=m13, has_se=v.get(1e-13, (0, None))[1]))
    if not rec:
        rows.append(dict(rep=rep, rg="", h=0, m10=0.0, m13=0.0, has_se=None))
    if rep % 25 == 24:
        pd.DataFrame(rows).to_csv(f"/tmp/claude-0/fix8-plan/iso2_{tag}.csv", index=False)
d = pd.DataFrame(rows); d.to_csv(f"/tmp/claude-0/fix8-plan/iso2_{tag}.csv", index=False)
mv = d[d.m13 > 1e-6]
print(tag, "n", n, "node", node, "scale", scale, "R", R, "share of draws with a move > 1e-6 SE:", round(mv.rep.nunique()/R, 3),
      "max move/SE", f"{d.m13.max():.3e}", "q90 on moved", f"{mv.m13.quantile(0.9) if len(mv) else 0:.3e}",
      "max |m10-m13|/m13", f"{(abs(mv.m10 - mv.m13)/mv.m13).max() if len(mv) else 0:.2e}",
      "moved levels with se", round(mv.has_se.mean(), 3) if len(mv) else None, "levels", mv.groupby(["rg", "h"]).size().to_dict())

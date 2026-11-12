# Rev 2 pilot for rows/Fix-8/plan.md. Run from /home/user/cleverly-tmle with its .venv python and one BLAS thread;
# arguments are read from sys.argv as the first lines of the script show.
# It writes per-draw CSVs under /tmp/claude-0/fix8-plan; create that directory first.
# Part G: does the horizon-1 level move materially when the always-arm node-2 hazard is small?
import warnings, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.longitudinal import LTMLE
from tests import discrete_law_survival as m
from tests.studies.ltmle_survival_properties import sample
from tests.studies.canonical_ltmle import G_BOUNDS, declared_regimens
R = int(sys.argv[1]); seed0 = int(sys.argv[2]); eps = float(sys.argv[3]); lrn = sys.argv[4]; c2 = float(sys.argv[5])
h2 = m.H2.copy(); h2[:, 1, :, 1] = eps          # always-arm node-2 hazard
C2 = m.C2.copy(); C2[:, 1, :, 1] = c2; m.C2 = C2 # retention at node 2 on the always path
probs = np.array([m._mass_of(p, None, h2) for p in m.SUPPORT]); probs = probs / probs.sum()
T1 = float(m.functional(probs, "risk_regimen[always @ t=1]")); T2 = float(m.functional(probs, "risk_regimen[always @ t=2]"))
def learners():
    if lrn == "cells":
        return dict(outcome_learner=m.CellMeans(), pseudo_learner=m.CellMeans(), treatment_learner=m.CellMeans(), censoring_learner=m.CellMeans())
    return dict(outcome_learner=LogisticRegression(C=np.inf, max_iter=2000), pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(C=np.inf, max_iter=2000), censoring_learner=LogisticRegression(C=np.inf, max_iter=2000))
rows = []
for rep in range(R):
    fr = sample(probs, 2000, seed0 + rep)
    try:
        res = LTMLE(declared_regimens(m.REGIMEN_SPEC), reference=m.REGIMEN_REFERENCE, n_folds=1, g_bounds=G_BOUNDS,
                    simultaneous=False, isotonic=True, max_iter=100, tol=1e-10, random_state=0, **learners()).fit(
            fr, outcome=["Y1", "Y2"], treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
    except Exception as ex:
        rows.append(dict(err=type(ex).__name__)); continue
    mv = {(rg, h): after - before for rg, _c, h, before, after in res.isotonic_moves}
    e1 = res.estimates["risk_regimen[always @ t=1]"]
    try: se1 = float(e1.std_error)
    except Exception: se1 = float(e1.plugin_std_error)
    move1 = mv.get(("always", 1), 0.0)
    rows.append(dict(err="", move1=move1, se1=se1, psi1=float(e1.psi), cov1=abs(float(e1.psi) - T1) <= 1.96*se1))
d = pd.DataFrame(rows); d.to_csv(f"/tmp/claude-0/fix8-plan/iso_{eps}_{lrn}_{c2}_{seed0}.csv", index=False)
ok = d[d.err == ""]; b = ok[ok.move1.abs() > 1e-12]
print(f"eps={eps} lrn={lrn} c2={c2} T1={T1:.4f} T2={T2:.4f} inc={T2-T1:.4f} R={len(ok)} errs={len(d)-len(ok)} bind={len(b)/max(len(ok),1):.3f} "
      f"mean|move|/se={ (b.move1.abs()/b.se1).mean() if len(b) else 0:.3f} q90={ (b.move1.abs()/b.se1).quantile(0.9) if len(b) else 0:.3f} "
      f"max={(b.move1.abs()/b.se1).max() if len(b) else 0:.3f} sd1/se1={ok.psi1.std()/ok.se1.mean():.3f} cov1={ok.cov1.mean():.3f}")

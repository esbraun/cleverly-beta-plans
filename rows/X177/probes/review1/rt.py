import warnings, numpy as np
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE, node_weights
frame, truth = make_longitudinal(n=2000, seed=1)
SPEC = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
def fit(**kw):
    return LTMLE({"always": 1, "never": 0}, n_folds=1, outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(C=1e6, max_iter=2000), censoring_learner=LogisticRegression(C=1e6, max_iter=2000), **kw).fit(frame, **SPEC)
r0=fit(); r=fit(ratio_trim=0.8)
print({k:(round(v.psi,5), round(r0.estimates[k].psi,5)) for k,v in r.estimates.items()})
for res,lab in ((r0,"untrimmed"),(r,"trim0.8")):
    nw=node_weights(res, regimen="always"); f=nw.followed
    print(lab, "used==1/cum:", np.allclose(nw.used[f],(1/nw.cumulative)[f]), "max used", np.nanmax(nw.used), "max 1/cum on followers", (1/nw.cumulative)[f].max(), "share_beyond", nw.share_beyond_bounds)
try:
    c=r.diagnostics.truncation_curve(bounds=[0.01, r.config.g_bounds if hasattr(r,'config') else 0.02]); print(c.to_frame().iloc[:, :8].to_string())
except Exception as e: print("curve", type(e).__name__, str(e)[:300])
try:
    s=r.diagnostics.support(); print(type(s).__name__); print(str(s.summary())[:1500])
except Exception as e: print("support", type(e).__name__, str(e)[:300])

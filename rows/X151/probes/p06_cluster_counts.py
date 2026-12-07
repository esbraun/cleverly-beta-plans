"""K2/K3: cluster counts around the thresholds (2, 3, 9, 10, 39, 40), zero-weight clusters, the
reference df, the label and status; psi unchanged by cluster= in sample; folds respect clusters."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
LR = lambda: LogisticRegression(max_iter=1000)
f, _ = make_binary_outcome(n=1200, seed=9)
def fit(J, cf, zero=0):
    d = f.copy(); d["cl"] = np.arange(len(d)) % (J + zero); d["w"] = np.where(d.cl >= J, 0.0, 1.0)
    st = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), cluster="cl", weights="w"))
    try:
        r = st.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=cf, random_state=0, n_folds=5 if cf else None) if cf else st.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0)
        e = r["ate"]
        return f"psi {e.psi:.4f} se {e.std_error:.4f} df {e.reference_df} ci {None if e.ci is None else tuple(round(x,3) for x in e.ci)} {e.support.label} status {getattr(r, 'inference_status', None)}"
    except Exception as ex:
        return f"{type(ex).__name__}: {str(ex)[:160]}"
for cf in (False, True):
    for J in (2, 3, 4, 9, 10, 39, 40):
        print(f"cf={cf} J={J}:", fit(J, cf))
    print(f"cf={cf} J=10 +3 zero-weight clusters:", fit(10, cf, zero=3))
d = f.copy(); r_plain = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))).estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=False)
d["cl"] = np.arange(len(d)) % 50
r_cl = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), cluster="cl")).estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=False)
print("in-sample psi with and without cluster=:", r_plain["ate"].psi - r_cl["ate"].psi)

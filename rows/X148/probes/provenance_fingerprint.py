import warnings, numpy as np
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
f, _ = make_linear_ate(n=800, seed=2)
rng = np.random.default_rng(0)
f["w1"] = 1.0; f["w2"] = rng.uniform(0.2, 3, len(f)); f["c1"] = np.arange(len(f)) // 8; f["c2"] = np.arange(len(f)) % 100
L = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
def fit(**kw):
    d = PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), **kw)
    return CausalStudy(f, design=d).identify(ATE()).estimate(**L)
for label, kw in [("plain", {}), ("weights w2", {"weights": "w2"}), ("cluster c1", {"cluster": "c1"}), ("cluster c2", {"cluster": "c2"})]:
    r = fit(**kw)
    p = r.provenance
    print(label.ljust(12), p.data_fingerprint, p.fold_fingerprint, p.n_clusters, round(r.psi("ate"),5), round(r["ate"].std_error,5), sorted(p.package_versions))
L2 = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), q_bounds=(-20,20), random_state=0, n_folds=5)
r0 = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"))).identify(ATE()).estimate(**L2)
plan = r0.split_plan; print(plan)
dc = PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), cluster="c1")
try:
    rc = CausalStudy(f, design=dc).identify(ATE()).estimate(**{**L2, "split_plan": plan})
    folds = rc.split_plan
    import numpy as np
    # check folds respect clusters
    assign = np.asarray(folds.draws[0]) if hasattr(folds, "draws") else None
    print("reused plan on clustered design:", rc.psi("ate"), folds)
    if assign is not None:
        import pandas as pd
        print("clusters split across folds:", (pd.Series(assign).groupby(f["c1"].values).nunique() > 1).sum())
except Exception as e:
    print("refused:", type(e).__name__, str(e)[:400])

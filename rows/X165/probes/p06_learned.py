"""X165 p06: LTMLE(regimens=LearnedRegimen()) doc example, record, path agreement, refusals, edges."""
import warnings, tempfile, os, time
import numpy as np, pandas as pd
import cleverly
from sklearn.linear_model import LinearRegression, LogisticRegression, LogisticRegressionCV
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM, SuperLearner
from cleverly.longitudinal import LTMLE, LearnedRegimen, DynamicRegimen, SDR, Repeated
warnings.simplefilter("ignore")
frame, truth = make_longitudinal(n=2000, seed=0)
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
def LT(reg=None, **o):
    a = dict(regimens=reg or LearnedRegimen(), outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
             treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000), n_folds=10, random_state=0)
    a.update(o); return LTMLE(**a)
t = time.time(); r = LT().fit(frame, **kw); print(f"fit {time.time()-t:.1f}s")
v = r["ey_regimen[learned regimen]"]; print("ci", v.ci, v.support.label, "truth always:", truth.get("always", truth))
print(r.learned_regimen.describe())
rec = r.learned_regimen
print("fold_rules shape", np.shape(rec.fold_rules), "weights sum", sum(rec.fold_weights))
base = r.to_frame()["psi"].to_numpy()
print("repeat:", np.abs(LT().fit(frame, **kw).to_frame()["psi"].to_numpy() - base).max())
print("n_jobs=4:", np.abs(LT(n_jobs=4).fit(frame, **kw).to_frame()["psi"].to_numpy() - base).max())
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "r.pkl"); r.save(p); rl = cleverly.load(p)
    print("save/load:", np.abs(rl.to_frame()["psi"].to_numpy() - base).max(), type(rl.learned_regimen).__name__)
print(r.summary())
def show(tag, fn):
    t = time.time()
    try:
        x = fn(); lab = x.to_frame()["support"].iloc[0] if hasattr(x, "to_frame") else x
        print(f"{tag:55s} FIT ({time.time()-t:.1f}s) {lab}")
    except Exception as e:
        print(f"{tag:55s} {type(e).__name__} [{getattr(getattr(e,'refusal',None),'reason',None)}] ({time.time()-t:.1f}s): {str(e)[:230]}")
show("uncensored panel", lambda: LT().fit(make_longitudinal(n=2000, seed=0, censoring=False)[0], outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[], ["L2"]]))
show("one node", lambda: LT().fit(frame, outcome="Y", treatment=["A1"], baseline=["W1","W2"], censoring=["C1"]))
show("beside a static regimen", lambda: LT({"learned": LearnedRegimen(), "never": 0}).fit(frame, **kw))
show("n_folds=1", lambda: LT(n_folds=1).fit(frame, **kw))
show("repeats=2", lambda: LT(repeats=2).fit(frame, **kw))
show("n_bootstrap=50", lambda: LT(n_bootstrap=50).fit(frame, **kw))
show("markov_order=1", lambda: LT(markov_order=1).fit(frame, **kw))
show("weights=", lambda: LT().fit(frame.assign(w=1.0), weights="w", **kw))
show("id=", lambda: LT().fit(frame.assign(c=np.arange(len(frame)) % 100), id="c", **kw))
show("targeting one_step", lambda: LT(targeting="one_step").fit(frame, **kw))
show("pseudo_learner SuperLearner", lambda: LT(pseudo_learner=SuperLearner([LinearRegression()])).fit(frame, **kw))
show("pseudo LogisticRegressionCV-like name", lambda: LT(pseudo_learner=LogisticRegressionCV()).fit(frame, **kw))
show("pseudo_learner None, outcome default library", lambda: LT(pseudo_learner=None, outcome_learner=None).fit(frame, **kw))
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import RidgeCV
show("pseudo pipeline(Scaler, RidgeCV)", lambda: LT(pseudo_learner=make_pipeline(StandardScaler(), RidgeCV())).fit(frame, **kw))
from sklearn.model_selection import GridSearchCV
show("pseudo GridSearchCV", lambda: LT(pseudo_learner=GridSearchCV(LinearRegression(), {"fit_intercept": [True, False]})).fit(frame, **kw))
show("msm=", lambda: LT(msm="x").fit(frame, **kw))
show("SDR with LearnedRegimen", lambda: SDR(regimens=LearnedRegimen(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(), n_folds=5).fit(frame, **kw))
show("DynamicRegimen rule_kind=estimated", lambda: DynamicRegimen("x", (1, lambda h: np.ones(len(h))), rule_kind="estimated"))
show("node_bounds", lambda: LT(node_bounds=(0.05, 0.95)).fit(frame, **kw) if "node_bounds" in LTMLE.__init__.__code__.co_varnames else "n/a")
show("refit()", lambda: r.refit())
show("truncation_curve", lambda: r.diagnostics.truncation_curve([0.01, 0.05]))
show("refute()", lambda: r.diagnostics.refute())
show("3-level treatment node", lambda: LT().fit(frame.assign(A2=np.where(np.arange(len(frame)) % 7 == 0, 2, frame.A2).astype(float)).assign(A2=lambda d: d.A2.where(d.C1 == 1)), **kw))
show("string treatment labels", lambda: LT().fit(frame.assign(A1=frame.A1.map({0: "n", 1: "y"}), A2=frame.A2.map({0: "n", 1: "y"})), **kw))
show("boolean treatment", lambda: LT().fit(frame.assign(A1=frame.A1.astype("boolean"), A2=frame.A2.astype("boolean")), **kw))
show("polars", lambda: LT().fit(__import__("polars").from_pandas(frame), **kw))
show("3 nodes, branch empty", lambda: LT(n_folds=10).fit(frame.head(60).assign(A3=1.0, L3=0.0, C3=1.0), outcome="Y", treatment=["A1","A2","A3"], baseline=["W1","W2"], time_varying=[[], ["L2"], ["L3"]], censoring=["C1","C2","C3"]))

import time, warnings, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly.estimators import TMLE, CTMLE
from cleverly.longitudinal import LTMLE, SDR
from cleverly.datasets import make_longitudinal
from tests.studies.fractional_glm import QuasiBinomialGLM

rng = np.random.default_rng(1)
def point_frame(n, p=6, seed=0):
    r = np.random.default_rng(seed)
    W = r.normal(size=(n, p))
    g = 1/(1+np.exp(-(0.4*W[:,0]-0.5*W[:,1]+0.6*W[:,2])))
    A = r.binomial(1, g)
    q = 1/(1+np.exp(-(-0.3+0.5*A+0.8*W[:,0]+0.6*W[:,1]-0.4*W[:,3]+0.3*A*W[:,0])))
    Y = r.binomial(1, q)
    df = pd.DataFrame(W, columns=[f"W{i+1}" for i in range(p)]); df["A"]=A; df["Y"]=Y
    return df
cov=[f"W{i+1}" for i in range(6)]
def T(label, f, reps=3):
    t=time.perf_counter()
    for i in range(reps): f(i)
    print(f"{label}: {(time.perf_counter()-t)/reps:.3f} s/fit", flush=True)

def lr(): return LogisticRegression(C=1e6, max_iter=2000)
for n in ():
    fr = point_frame(n)
    base=dict(outcome_learner=lr(), treatment_learner=lr(), cross_fit=False, simultaneous=False, random_state=0, max_iter=100)
    T(f"TMLE relative n={n}", lambda i: TMLE(**base).fit(fr, outcome="Y", treatment="A", covariates=cov).single())
    T(f"TMLE scaled_var n={n}", lambda i: TMLE(**base, stopping="scaled_var").fit(fr, outcome="Y", treatment="A", covariates=cov).single())
    T(f"TMLE one_step scaled_var n={n}", lambda i: TMLE(**base, targeting="one_step", stopping="scaled_var").fit(fr, outcome="Y", treatment="A", covariates=cov).single())
    T(f"TMLE by_arm n={n}", lambda i: TMLE(**base, outcome_by_arm=True).fit(fr, outcome="Y", treatment="A", covariates=cov).single())
    T(f"TMLE treatment_cov n={n}", lambda i: TMLE(**base).fit(fr, outcome="Y", treatment="A", covariates=cov, treatment_covariates=cov[:3]).single())
fr = point_frame(2000)
for strat, opts in (("greedy", {}), ("ordered", {"ordering": cov})):
    for pat in (None, 2):
        T(f"CTMLE {strat} patience={pat} n=2000", lambda i: CTMLE(strategy=strat, outcome_learner=lr(), treatment_learner=lr(), cross_fit=False, selection_folds=5, penalty=False, simultaneous=False, random_state=0, patience=pat, max_iter=100, estimands=("ate",), ctmle_estimand="ate", **opts).fit(fr, outcome="Y", treatment="A", covariates=cov).single(), reps=2)
frame, truth = make_longitudinal(n=2000, seed=0, censoring=True, backend="pandas")
kw=dict(outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"])
T("LTMLE 2-node n=2000", lambda i: LTMLE({"never":0,"always":1}, reference="never", outcome_learner=QuasiBinomialGLM(), pseudo_learner=QuasiBinomialGLM(), treatment_learner=lr(), censoring_learner=lr(), n_folds=1, simultaneous=False, max_iter=100).fit(frame, **kw))
T("LTMLE 2-node scaled_var n=2000", lambda i: LTMLE({"never":0,"always":1}, reference="never", outcome_learner=QuasiBinomialGLM(), pseudo_learner=QuasiBinomialGLM(), treatment_learner=lr(), censoring_learner=lr(), n_folds=1, simultaneous=False, max_iter=100, stopping="scaled_var").fit(frame, **kw))
T("LTMLE 2-node trim n=2000", lambda i: LTMLE({"never":0,"always":1}, reference="never", outcome_learner=QuasiBinomialGLM(), pseudo_learner=QuasiBinomialGLM(), treatment_learner=lr(), censoring_learner=lr(), n_folds=1, simultaneous=False, max_iter=100, ratio_trim=0.99).fit(frame, **kw))
T("SDR 2-node n=2000", lambda i: SDR({"never":0,"always":1}, reference="never", outcome_learner=QuasiBinomialGLM(), pseudo_learner=QuasiBinomialGLM(), treatment_learner=lr(), censoring_learner=lr(), n_folds=1, simultaneous=False).fit(frame, **kw))
T("SDR 2-node trim n=2000", lambda i: SDR({"never":0,"always":1}, reference="never", outcome_learner=QuasiBinomialGLM(), pseudo_learner=QuasiBinomialGLM(), treatment_learner=lr(), censoring_learner=lr(), n_folds=1, simultaneous=False, ratio_trim=0.99).fit(frame, **kw))

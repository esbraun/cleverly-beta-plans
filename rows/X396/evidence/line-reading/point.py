from pathlib import Path
import warnings
from dataclasses import replace
import numpy as np
import pandas as pd
import cleverly
from cleverly.inference import _hidden as h
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.interventions import Rule, Static
from sklearn.linear_model import LogisticRegression

assert Path(cleverly.__file__).resolve() == (Path("tmle/src/cleverly/__init__.py")).resolve()
warnings.filterwarnings("ignore", category=FutureWarning)
policies = [Static(0, name="never"),
            Rule(lambda w: np.asarray(w["S"], int), name="d", rule_kind="known")]

def fit(est, s, a, y, g, **extra):
    data = pd.DataFrame(dict(S=s, A=a, Y=y, **extra))
    f = est.fit(data, outcome="Y", treatment="A", covariates=["S", *extra],
                treatment_probabilities=np.column_stack([1-g, g])).single()
    return next(v for k,v in f.estimates.items() if k.startswith("ate"))


def point(seed, q, n=1200):
    rng = np.random.default_rng(seed)
    s = rng.binomial(1,.15,n)
    g = np.full(n,.06)
    a = rng.binomial(1,g)
    y = rng.binomial(1,np.where(s,.001,.2))
    e = fit(TMLE(outcome_learner=q, simultaneous=False, random_state=seed,
                 cross_fit=True, n_folds=5, interventions=policies), s,a,y,g)
    one,zero = [v._record for v in e.components]
    assert (s.sum(),sum(s*a),sum(s*y)) == (190,14,0)
    assert e.supplies_inference
    assert np.isclose(h.hidden_variance(one,zero,.05),e._added)
    print(seed,q,e.support.label,e.psi,e.std_error,e.ci)
    for j in [1,0]:
        x = one.predictions[0][s==1,j]
        print(j,[(v,int(m.sum()),int((a[s==1][m]==j).sum()))
                 for v in np.unique(x) for m in [x==v]])
    cut = h._cuts
    def tied(w,m,y,p,b):
        return cut(w,m,y,np.where(p<1e-8,0,p),b)
    try:
        h._cuts = tied
        alt = replace(e)
        print("tie below 1e-8",alt.std_error,alt.ci)
        assert alt.psi == e.psi and alt.variance == e.variance
        h._cuts = lambda w,m,y,p,b: cut(w,m,y,np.zeros_like(p),b)
        print("tie entire subgroup",replace(e).std_error)
    finally:
        h._cuts = cut

seed = 81726950
for q in [LogisticRegression(solver="newton-cg", C=np.inf, tol=1e-12, max_iter=500),
          LogisticRegression(C=np.inf), LogisticRegression()]:
    point(seed,q)

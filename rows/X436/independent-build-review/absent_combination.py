"""A joint policy that needs (A=1, B=1) where no row has it. Run from the library root."""
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import JointPolicy, ModifiedPolicy
def one(a, h): return np.ones(len(a))
def fit(seed, ratio, n=600, folds=False):
    r = np.random.default_rng(seed); a, b = r.binomial(1, .18, (2, n)); w, d = r.normal(size=(2, n))
    y = r.binomial(1, 1/(1+np.exp(-(.3*w+.4*a+.3*b-1.5*a*b+.2*d))))
    f = pd.DataFrame(dict(A=a, B=b, W=w, D=d, Y=y))[a*b == 0]
    c = ModifiedPolicy("one", apply=one, policy_kind="known")
    pol = JointPolicy("both", components={"A": c, "B": c}, policy_kind="known")
    lr = LogisticRegression(max_iter=500)
    return TMLE(policies=[pol], ratio=ratio, outcome_learner=lr, treatment_learner=lr, cross_fit=folds, simultaneous=False, random_state=1).fit(
        f, outcome="Y", covariates=["W"], treatment=["A", "B", "D"], continuous_treatment=["D"]).single()
x = np.random.default_rng(0).normal(size=(2, 10**6)); print("true", (1/(1+np.exp(-(.3*x[0]+.2*x[1]-.8)))).mean().round(3))
for ratio in ("classifier", "density"):
    for s in range(5):
        try:
            e = fit(s, ratio)["ey_policy[both]"]; lo, hi = e.ci if not callable(getattr(e,'ci',None)) else e.ci()
            print(ratio, s, round(e.psi, 3), (round(lo, 3), round(hi, 3)), e.inference, e.support.label)
        except Exception as x: print(ratio, s, type(x).__name__, str(x)[:160])

"""X164 p08 follow-up: global state outside any warnings context; affine equivariance with an exact
GLM mechanism; Markov order witnesses on the five-node law.  Run from the cleverly-tmle root."""
import sys, warnings, random, numpy as np, pandas as pd, sklearn
exec(open(__file__.rsplit("/", 1)[0] + "/p08_gaps.py").read().split("base = fit()")[0])
warnings.simplefilter("ignore")
# global state, outside any catch_warnings
import random, sklearn
def G(): return (np.random.get_state()[1].tobytes(), random.getstate(), list(warnings.filters), np.geterr(), sklearn.get_config(), np.get_printoptions())
np.random.seed(11); random.seed(11); g0=G(); fit(n_folds=5); fit(est=LTMLE,n_folds=5); g1=G()
print("global", [i for i,(a,b) in enumerate(zip(g0,g1)) if a!=b])
from cleverly.learners.glm import GLM
def L2():
    return dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
                treatment_learner=GLM(family="binomial"), censoring_learner=GLM(family="binomial"))
d=frame.copy(); u=np.random.default_rng(3)
for c in Y: d[c]=d[c]+0.3*u.uniform(size=len(d))
f=lambda df: SDR(REG,reference="never",n_folds=1,**L2()).fit(df,outcome=Repeated(Y),**ROLES)
r1=f(d); d2=d.copy()
for c in Y: d2[c]=3+2.5*d2[c]
r2=f(d2)
print("affine unpenalized g: psi", max(abs(r2.estimates[k].psi-((3 if k.startswith("ey") else 0)+2.5*e.psi)) for k,e in r1.estimates.items()), "SE", max(abs(r2.estimates[k].std_error-2.5*e.std_error) for k,e in r1.estimates.items()))
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import _law5  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import Repeated
from cleverly.longitudinal import LongitudinalData
warnings.simplefilter("ignore")
f=_law5.draw(3000,77)
data=LongitudinalData.from_frame(f,outcome=Repeated([f"Y{t}" for t in range(1,6)]),**_law5.roles())
L=dict(outcome_learner=LogisticRegression(max_iter=1000),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),censoring_learner=LogisticRegression(max_iter=1000))
full=SDR({"always":1,"never":0},reference="never",n_folds=1,**L).fit(data)
for k in (0,1,2,3):
    m=SDR({"always":1,"never":0},reference="never",n_folds=1,**L).fit(data.with_markov_order(k))
    print("5-node markov",k,"max|diff| vs full", max(abs(m.estimates[n].psi-e.psi) for n,e in full.estimates.items()), "t=1 diff", max(abs(m.estimates[n].psi-e.psi) for n,e in full.estimates.items() if "t=1]" in n))

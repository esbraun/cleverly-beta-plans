import inspect,textwrap,warnings,numpy as np,pandas as pd
from cleverly.estimators.tmle import TMLE
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(345)
a=g.integers(3,size=1200)
f=pd.DataFrame(dict(A=a,Y=(a!=2)*g.binomial(1,.4,len(a)),W=g.normal(size=len(a))))
def fit():
 return TMLE(estimands=["att","atc"],random_state=0,outcome_learner=LogisticRegression(),
  treatment_learner=LogisticRegression()).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()
old=TMLE._estimates_for
r=fit()
src=textwrap.dedent(inspect.getsource(old))
# Only for this fixture with reference 0 and nonreference levels 1 and 2
src=src.replace("else frozenset(codes)","else frozenset((0,1 if '[1.' in estimate.name else 2))")
d=old.__globals__.copy()
exec(src,d)
TMLE._estimates_for=d["_estimates_for"]
try:u=fit()
finally:TMLE._estimates_for=old
for k in r.estimates:
 print(k,r[k].inference,u[k].inference,r[k].psi==u[k].psi,np.round(u[k].plugin_interval,4))

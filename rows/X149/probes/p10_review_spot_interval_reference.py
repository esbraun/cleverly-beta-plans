import warnings, numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.inference import interval_reference, simultaneous_bands
warnings.simplefilter("ignore")
def fit(frame, **kw):
    return TMLE(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000),
                cross_fit=False, random_state=0).fit(frame, outcome="Y", treatment="A", covariates=["W1"], **kw).single()
rng = np.random.default_rng(1)
# 1. interval_reference reproduces ci
n=2000; w=rng.normal(size=n); a=rng.binomial(1,expit(.3*w)); y=rng.binomial(1,expit(-.2+.5*a+.4*w)).astype(float)
r=fit(pd.DataFrame({"Y":y,"A":a,"W1":w}))
for k,e in r.estimates.items():
    ir=interval_reference(e)
    print("IR", k, e.inference if hasattr(e,'inference') else '', np.allclose(ir.limits if hasattr(ir,'limits') else (ir.lower,ir.upper), e.ci, rtol=1e-9), )
# 2. constant arm
y2=y.copy(); y2[a==1]=1.0
r2=fit(pd.DataFrame({"Y":y2,"A":a,"W1":w}))
for k,e in r2.estimates.items():
    try: ci=e.ci
    except Exception as ex: ci=type(ex).__name__
    print("CA",k,getattr(e,'inference',None),ci)
print("CA band", r2.simultaneous)
try: simultaneous_bands({k:r2.estimates[k] for k in ("ey0","ey1")}); print("CA direct band built!")
except Exception as ex: print("CA direct", type(ex).__name__, str(ex)[:120])
# 3. few clusters
for J in (3,5,8,12,39):
    cl=np.repeat(np.arange(J), n//J+1)[:n]
    r3=fit(pd.DataFrame({"Y":y,"A":a,"W1":w,"cl":cl}), id="cl")
    e=r3.estimates["ate"]
    try: ci=e.ci
    except Exception as ex: ci=type(ex).__name__
    print("FC",J,getattr(e,'inference',None),e.reference_df,ci,e.support, "band" if r3.simultaneous else "noband")

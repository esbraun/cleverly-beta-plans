"""Findings 11 and 12 on the shipped library: learner preflight, partial construction, fit counts."""
import warnings; warnings.simplefilter("ignore")
import dataclasses
import numpy as np, measure as M
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import reduced as R
CALLS=[]
class Counting(LinearRegression):
    def fit(self,*a,**k): CALLS.append(1); return super().fit(*a,**k)
f,_=M.draw("two","binary",600,np.random.default_rng(1))
def go(**k):
    try: M.fit(f,"binary","two",**k); print("  fits")
    except Exception as e: print("  ",type(e).__name__,str(e)[:170])
print("11a declared p, guard Q,g, residual slot unset"); go(guard=("Q","g"),reduced_outcome_learner=LinearRegression(),reduced_treatment_learner=LogisticRegression())
print("11b declared p, guard g, both regression slots unset"); go(guard=("g",),reduced_treatment_learner=LogisticRegression())
print("11c declared p, guard g, both named"); go(guard=("g",),reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression(),reduced_treatment_learner=LogisticRegression())
r=M.fit(f,"binary","two",guard=("Q","g"),reduced_outcome_learner=Counting(),reduced_mechanism_residual_learner=Counting(),reduced_treatment_learner=LogisticRegression(),max_outer=1)
print("12 clones fitted (2 arms):",len(CALLS))
x=next(iter(r.fluctuations.values())).reduction; print("  rounds",x.rounds,"qr shape",{a:np.shape(v) for a,v in (x.reduced.qr.items() if hasattr(x.reduced.qr,'items') else enumerate([x.reduced.qr]))})
nu=dataclasses.replace(r.nuisance,reduced=None)
import inspect; s=inspect.signature(R.fit_reduced); print("  signature",list(s.parameters))
kw={}
try:
    R.fit_reduced(r.data,nu,**{k:LinearRegression() for k in s.parameters if k.endswith("learner")},families=("qr",),basis=np.ones((600,3)),g_bounds=(.01,.99))
except Exception as e: print("  qr alone, no base:",type(e).__name__,str(e)[:200])
import inspect
from cleverly.estimators import DRTMLE
print("  plan API",[m for m in dir(DRTMLE) if "plan" in m.lower()])

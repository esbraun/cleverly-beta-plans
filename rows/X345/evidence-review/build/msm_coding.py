import warnings; warnings.filterwarnings("ignore")
import numpy as np,sys

import cleverly as c
from cleverly.estimators import CTMLE,TMLE
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
from tests.unit.test_constant_arm_any_outcome import *
d=two_visits(5.)
def ind(label,h,rows):
    return np.column_stack([np.full(len(rows),float(label==k)) for k in ("never","always")])
f=LTMLE({"never":0,"always":1},msm=MSM(design=ind,terms=("never","always"),design_kind="known"),n_folds=2,**settings()).fit(d,outcome="Y",treatment=["B","A"],baseline=["W"])
print({k:(e.inference,e.support.label) for k,e in f.estimates.items()})
x=frame(5.); m=(x.A==0)&(x.M==0); x.loc[m,"Y"]=np.arange(m.sum())%2
try:
    f=CTMLE(estimands=("ate","ey0","ey1"),strategy="discrete",candidates=[("W","V")],**settings()).fit(x,outcome="Y",treatment="A",covariates=["W","V"],intermediate="M")
    for l in (0.,1.): print("ctmle cde",l,{k:e.inference for k,e in f[l].estimates.items()})
except Exception as e: print("CTMLE cde:",type(e).__name__,str(e)[:200])
f=TMLE(estimands=("ate","ey0","ey1"),**settings()).fit(x,outcome="Y",treatment="A",covariates=["W","V"],intermediate="M")
for l in (0.,1.): print("tmle cde",l,{k:(e.inference,e.support.label) for k,e in f[l].estimates.items()})
v=x.assign(Y=np.random.default_rng(0).gamma(2,2.5,len(x)))
print("vary",{k:e.inference for k,e in point(v,("ate","ey0","ey1","att")).estimates.items()})

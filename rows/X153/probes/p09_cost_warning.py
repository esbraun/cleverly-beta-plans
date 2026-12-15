import sys,warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from cleverly import CausalStudy, PointTreatment, ATE, CollaborativeTMLEMethod, DRTMLEMethod, TMLEMethod
n,p=100000,100
rng=np.random.default_rng(0); W=rng.normal(size=(n,p)); a=rng.binomial(1,expit(W[:,0]))
f=pd.DataFrame(W,columns=[f"x{j}" for j in range(p)]); f["A"]=a; f["Y"]=rng.binomial(1,expit(a+W[:,1])).astype(float)
st=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=tuple(f.columns[:p])))
for name,m in (("tmle",TMLEMethod()),("ctmle",CollaborativeTMLEMethod()),("ctmle_ordered",CollaborativeTMLEMethod(strategy="ordered")),("drtmle",DRTMLEMethod())):
    try:
        pf=st.planned_fits(ATE(),method=m); print(name, pf, "default_core_hours", pf.default_core_hours)
    except Exception as e: print(name, type(e).__name__, str(e)[:200])

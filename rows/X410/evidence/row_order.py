"""No row of weight 0. The same fit under a change of the weights' unit, and under neighbouring weights."""
import warnings; warnings.simplefilter("ignore")
import numpy as np,pandas as pd,cleverly
from cleverly.longitudinal import LTMLE
from tests.discrete_law_longitudinal import CellMeans
print(cleverly.__file__)
def go(heavy,scale,model,order=None):
    rows=[(g%2,a,j%2 if j else np.nan,float(j==0),float(j==0 or(not a and j==1)),(heavy if j in(2,4) else 1.)*scale) for g in range(32) for a in(0,1) for j in range(6)]
    d=pd.DataFrame(rows,columns="W A B Y1 Y2 wt".split())
    if order is not None: d=d.sample(frac=1,random_state=order).reset_index(drop=True)
    kw=dict(pseudo_learner=CellMeans()) if model=="iterated_mean" else {}
    e=LTMLE({"a":1,"b":0},reference="b",horizons=[2],n_folds=1,random_state=31,simultaneous=False,survival_model=model,outcome_learner=CellMeans(),treatment_learner=CellMeans(),**kw).fit(d,outcome=["Y1","Y2"],treatment=["A","B"],baseline=["W"],weights="wt")["risk_regimen[a @ t=2]"]
    return "%.6f [%.4f %.4f] %s %s"%(e.std_error,*e.ci,e.inference,e.support.label)
h=1.000000000468753
for m in("iterated_mean","hazard"):
    for s in(1,2,3,7,17,.1): print(m,"unit",s,go(h,s,m))
    for i in(-8,-4,4,8): print(m,"weight %+d ulp"%i,go(h+i*2**-52,1,m))
    for o in(1,2,3,4): print(m,"row order",o,go(h,1,m,o))
    for x in(1e-10,1e-9,1e-8): print(m,"weight 1+%g"%x,go(1+x,1,m))

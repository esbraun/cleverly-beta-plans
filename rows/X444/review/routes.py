import sys,warnings; warnings.simplefilter("ignore")
sys.path.insert(0,"/home/user/x440")
import numpy as np
from tests.unit.test_longitudinal_mixed_clusters import *
def show(t,f):
    try:
        r=f(); print(t,{k:(round(float(e.effective_clusters),2),e.reference_df,str(e.inference)) for k,e in r.estimates.items()})
    except Exception as x: print(t,type(x).__name__,str(x)[:200])
d=panel(); nat=Shift(0.0,cap=None)
L=LogisticRegression
show("fixed vs natural tilt",lambda:fit((1,1),other=(Incremental(1.0),Incremental(1.0)),cls=ParametricGFormula))
c=d.assign(B=np.random.default_rng(3).normal(size=720))
o={"ratio":"classifier","treatment_learner":L()}
show("(1,shift) vs (1,natural)",lambda:fit((1,Shift(.2,cap=None)),other=(1,nat),frame=c,continuous_treatment=["B"],options=o))
c2=d.assign(B=np.where(d.g%2,1.0,np.random.default_rng(3).normal(size=720)))
show("gform fixed dose",lambda:fit((1,0.5),frame=c2,continuous_treatment=["B"],cls=ParametricGFormula))
show("gform shift both",lambda:fit((1,Shift(.2,cap=None)),frame=c2,continuous_treatment=["B"],cls=ParametricGFormula))

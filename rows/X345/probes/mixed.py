"""One-node LTMLE of a yes/no outcome under regimens that mix levels, arm 0 rare (p0=.01).
Flags the last node per received level by a patch. usage: mixed.py SEED0 REPS N P0 P1"""
import sys,warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
import cleverly.longitudinal.sequential as S, cleverly.longitudinal.estimator as E
from cleverly.longitudinal import LTMLE
from cleverly.interventions import Stochastic
from cleverly.inference.influence import supplies_inference
old=S.boundary_cells; oldc=S.constant_nodes; ST={"on":False,"A":None,"Y":None}
def cells(fit):
    base=old(fit)
    if base or not ST["on"]: return base
    st=fit.steps[-1]; out=[]
    use=np.asarray(st.trained_on,bool)&(np.asarray(st.clever)!=0)
    for a in (0,1):
        r=use&(ST["A"]==a); y=ST["Y"][r]
        if y.size and (y==y[0]).all(): out.append(S.BoundaryCell(st.time,r,float(y[0])))
    return tuple(out)
S.boundary_cells=cells; E.boundary_cells=cells if hasattr(E,"boundary_cells") else None
cn=lambda fit: tuple(c.time for c in cells(fit)); S.constant_nodes=cn; E.constant_nodes=cn
s0,R,n=map(int,sys.argv[1:4]); p0,p1=map(float,sys.argv[4:6])
def half(f): return np.full(len(f),.5)
for s in range(s0,s0+R):
    rng=np.random.default_rng(s);W=rng.normal(size=n);V=rng.binomial(1,.1,n);A=rng.binomial(1,.5,n);Y=rng.binomial(1,np.where(A==1,p1,p0))
    z=int(Y[A==0].sum()==0); d=pd.DataFrame(dict(W=W,V=V,A=A,Y=Y)); ST["A"]=A;ST["Y"]=Y
    from cleverly.longitudinal import DynamicRegimen
    regs={"dyn":DynamicRegimen("dyn",(lambda h:(np.asarray(h["V"])>0).astype(int),),rule_kind="known") if s0>=0 else None}
    for on in (False,True):
        ST["on"]=on
        try: r=LTMLE(regs,outcome_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=1).fit(d,outcome="Y",treatment=["A"],baseline=["W","V"],time_varying=[[]])
        except Exception as x: print(s,z,on,"ERR",type(x).__name__,str(x)[:300]); sys.exit()
        e=r.estimates["ey_regimen[dyn]"]; sh=supplies_inference(e.inference); lo,hi=e.ci if sh else (np.nan,)*2
        print(s,z,int(on),e.inference,e.psi,e.std_error if sh else np.nan,int(lo<=.9*p0+.1*p1<=hi),sep=",")

import sys,warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
import cleverly.longitudinal.sequential as S, cleverly.longitudinal.estimator as E
import cleverly.inference.node_variance as NV
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.inference.influence import supplies_inference
ST={"A":None,"Y":None,"on":True}; old=S.boundary_cells
def cells(fit):
    base=old(fit)
    if base or not ST["on"]: return base
    st=fit.steps[-1]; out=[]; use=np.asarray(st.trained_on,bool)&(np.asarray(st.clever)!=0)
    for a in (0,1):
        r=use&(ST["A"]==a); y=ST["Y"][r]
        if y.size and (y==y[0]).all(): out.append(S.BoundaryCell(st.time,r,float(y[0])))
    return tuple(out)
S.boundary_cells=cells; cn=lambda f: tuple(sorted({c.time for c in cells(f)})); S.constant_nodes=cn; E.constant_nodes=cn
hb=NV.hazard_bound; NV.hazard_bound=lambda m,a: min(.5,hb(m,a))
n=300;p1=.5;p0=.1
def half(h): return np.full((n,2),.5)
for m in (1,2,3,5):
    res={}
    for s in range(60):
        rng=np.random.default_rng(1000*m+s); W=rng.normal(size=n); A=np.zeros(n,int); A[rng.choice(n,m,False)]=1
        Y=rng.binomial(1,np.where(A==1,p1,p0)); 
        if m>1 and np.unique(Y[A==1]).size>1: continue
        ST["A"]=A;ST["Y"]=Y; d=pd.DataFrame(dict(W=W,A=A,Y=Y))
        for on in (False,True):
            ST["on"]=on
            r=LTMLE({"half":DynamicRegimen("half",(Stochastic(half,"half",density_kind="known"),))},outcome_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=1).fit(d,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
            e=r.estimates["ey_regimen[half]"]; sh=supplies_inference(e.inference); lo,hi=e.ci if sh else (np.nan,)*2
            res.setdefault(on,[]).append((sh,lo<=.5*(p1+p0)<=hi,e.std_error if sh else np.nan,e.inference,float(np.abs(r.fits[list(r.fits)[0]].steps[-1].clever).max()) if hasattr(r,"fits") else 0))
    for on,z in res.items(): print("m",m,"cell",on,"draws",len(z),"shown",sum(x[0] for x in z),"covered",sum(x[1] for x in z),"mean SE",np.nanmean([x[2] for x in z]).round(3),{x[3] for x in z},"max clever",round(max(x[4] for x in z),1))

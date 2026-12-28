"""The two study cells of pilot.py with covariates in the mechanism, with the added variance of plan section 2, on pilot.py's draws."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from pilot import *
from pilot_reach import IX
from hidden_variance import group
def fit(a):
    c,i,tr=a;rng=np.random.default_rng([8,["ate","lt"].index(c),i])
    if c=="ate":
        f=ate_law(2000,rng);n=len(f);A,Y=f.A.to_numpy(),f.Y.to_numpy(float)
        e=TMLE(outcome_learner=IX(),treatment_learner=LR(),cross_fit=False,simultaneous=False,random_state=0).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()["ate"]
        g=f.groupby("W").A.transform("mean").to_numpy();gap=np.ones(n);seen=np.ones(n,bool);Q=f.groupby(['W','A']).Y.transform('mean').to_numpy();QL=lambda lev:f.Y.where(f.A==lev).groupby(f.W).transform('mean').to_numpy()
    else:
        f=lt_law(3000,rng);n=len(f);A,Y=f.A2.to_numpy(),f.Y.to_numpy(float)
        r=LTMLE({"always":(1,1),"adapt":DynamicRegimen("adapt",(1,rule),rule_kind="known")},reference="adapt",n_folds=1,simultaneous=False,random_state=0,outcome_learner=LR(),pseudo_learner=LinearRegression(),treatment_learner=LR()).fit(f,outcome="Y",treatment=("A1","A2"),baseline=("W",),time_varying=((),("L2",)))
        e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
        g1=LR().fit(f[["W"]],f.A1).predict_proba(f[["W"]])[:,1];x=f[["W","A1","L2"]];g=LR().fit(x,A).predict_proba(x)[:,1]
        gap=(f.A1.to_numpy()==1)*(f.L2.to_numpy()<=-.4)/g1;seen=f.A1.to_numpy()==1;X_=f[['W','A1','L2','A2']];qm=LR().fit(X_,Y);Q=qm.predict_proba(X_)[:,1];QL=lambda lev:qm.predict_proba(X_.assign(A2=lev))[:,1]
    if e.components is None: return None
    rr=implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance);x=y=e
    if rr>.3: x=replace(e,components=None,skew_interval=True);y=replace(x,variance=e.variance+sum(group(gap*np.ones(n),gl,np.where((A==lev)&seen,Y,np.nan),np.where((A==lev)&seen,Y-Q,0),n,None,QL(lev)) for lev,gl in((1,g),(0,1-g))))
    M=lambda z:(float(z.ci[0]>tr),float(z.ci[1]<tr));L=lambda z:z.ci[1]-z.ci[0]
    return c,e.support.label,*M(e),*M(x),*M(y),rr,L(y)/L(x),L(e)/L(x)
if __name__=="__main__":
    c=sys.argv[1];t=ATE_TRUTH if c=="ate" else lt_truth()
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for x in P.map(fit,[(c,i,t) for i in range(int(sys.argv[2]))],chunksize=20) if x],columns="c label ml mh nl nh al ah r len mlen".split())
    print(c,len(D),D.label.value_counts().to_dict(),"r %.3f"%D.r.median()," | ".join("%s %.4f (%.4f, %.4f)"%(k,1-D[a+"l"].mean()-D[a+"h"].mean(),D[a+"l"].mean(),D[a+"h"].mean()) for k,a in(("MOVER","m"),("nothing added","n"),("added","a"))),"| length over nothing added: median %.4f mean %.4f, MOVER %.3f"%(D.len.median(),D.len.mean(),D.mlen.mean()))

"""four doses: nobody with A1=0 takes any dose at visit 2. policy spreads its late start over the doses, so each history asks for less than 10"""
import warnings, proto2, proto3 as zz; warnings.filterwarnings("ignore")
import proto2 as proto; from late import lr,ex; import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression
K=5
def hz(w,first,a): return np.where((first==0)&(a>0),.45,ex(-1.7+.4*w-.9*(a>0)))
def one(a):
    n,late,m,s=a; r=np.random.default_rng(s); w=r.integers(0,2,n)*1.; A1=np.where(r.random(n)<.5,0,r.integers(1,K,n)); y1=(r.random(n)<ex(-1.7+.4*w-.9*(A1>0)))*1.
    A2=np.where(A1==0,0,np.where(r.random(n)<.7,r.integers(1,K,n),0)); y2=np.maximum(y1,(r.random(n)<hz(w,A1,A2))*1.)
    d=pd.DataFrame(dict(W=w,A1=A1,A2=np.where(y1==1,np.nan,A2),Y1=y1,Y2=y2))
    p1=np.r_[.5,np.full(4,.125)]
    def f2(h):
        z=np.asarray(h["A1"])==0; o=np.empty((len(z),K)); o[z]=np.r_[1-late,np.full(4,late/4)]; o[~z]=np.r_[.3,np.full(4,.175)]; return o
    reg=DynamicRegimen("late",(Stochastic(lambda h:np.tile(p1,(len(h),1)),"a",density_kind="known"),Stochastic(f2,"b",density_kind="known")))
    proto.MODE=m; proto.LOG.clear()
    k=dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression())
    R=LTMLE({"late":reg},reference="late",horizons=[2],outcome_learner=lr(),treatment_learner=lr(),random_state=0,n_folds=1,simultaneous=False,**k).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"])
    t=0
    for x in (0.,1.):
        h0=ex(-1.7+.4*x); h1=ex(-2.6+.4*x)
        t+=.5*(.5*(1-(1-h0)*((1-late)*(1-h0)+late*.55))+.5*(1-(1-h1)*(.3*(1-h0)+.7*(1-h1))))
    e=next(iter(R.estimates.values())); z=(e.psi-t)/e.plugin_std_error
    return n,late,m,zz.read(R,d[["W"]].values)[-1][4],z,abs(z)<1.96,e.inference
if __name__=="__main__":
    J=[(n,l,m,s) for n,l in ((300,.3),(1000,.09)) for m in ("hazard","iter") for s in range(int(__import__("sys").argv[1]))]
    with ProcessPoolExecutor(2) as e: R=pd.DataFrame(list(e.map(one,J,chunksize=5)),columns="n late model Dmax z cov inf".split())
    R["pass10"]=R.Dmax<.5
    print(R.groupby(["n","late","model","pass10"]).agg(D=("Dmax","mean"),z=("z","mean"),cov=("cov","mean"),N=("z","count")).round(3)); print(R.inf.value_counts())

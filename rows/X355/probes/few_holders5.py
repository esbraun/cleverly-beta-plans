"""a level at visit 1 that few units take, none of whom continues. The policy sends 45% there and on. Coverage, main-effect logistic learners."""
import warnings, proto2, proto3 as zz; warnings.filterwarnings("ignore")
import proto2 as proto; from late import lr,ex; import numpy as np,pandas as pd,sys
from concurrent.futures import ProcessPoolExecutor
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression
H0=.12
def one(a):
    n,rate,m,s=a; r=np.random.default_rng(s); w=r.integers(0,2,n)*1.; A1=(r.random(n)<rate)*1; y1=(r.random(n)<H0)*1.
    A2=np.where(A1==1,0,r.integers(0,2,n)); y2=np.maximum(y1,(r.random(n)<.2)*1.)
    d=pd.DataFrame(dict(W=w,A1=A1,A2=np.where(y1==1,np.nan,A2),Y1=y1,Y2=y2))
    # truth: hazard .2 at visit 2 in every history seen, .4 after (1,1), which no sample shows
    reg=DynamicRegimen("q",(Stochastic(lambda h:np.tile([.5,.5],(len(h),1)),"a",density_kind="known"),Stochastic(lambda h:(lambda z:np.c_[1-z,z])(np.where(np.asarray(h["A1"])==1,.9,.5)),"b",density_kind="known")))
    proto.MODE=m; proto.LOG.clear(); k=dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression())
    try: R=LTMLE({"q":reg},reference="q",horizons=[2],outcome_learner=lr(),treatment_learner=lr(),random_state=0,n_folds=1,simultaneous=False,**k).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"])
    except Exception as e: return n,rate,m,np.nan,np.nan,np.nan,np.nan,str(e)[:60]
    t=1-(1-H0)*(.5*.8+.5*(.1*.8+.9*.6)); e=next(iter(R.estimates.values())); z=(e.psi-t)/e.plugin_std_error
    return n,rate,m,zz.read(R,d[["W"]].values)[-1][4],z,abs(z)<1.96,float(e.plugin_std_error),e.inference
if __name__=="__main__":
    J=[(n,rt,m,s) for n,rt in ((2000,.005),(500,.02)) for m in ("hazard","iter") for s in range(int(__import__("sys").argv[1]))]
    with ProcessPoolExecutor(2) as e: R=pd.DataFrame(list(e.map(one,J,chunksize=5)),columns="n rate model D z cov se inf".split())
    R["pass10"]=R.D<.5; print(R.groupby(["n","rate","model","pass10"]).agg(D=("D","mean"),z=("z","median"),cov=("cov","mean"),se=("se","mean"),N=("z","count")).round(3)); print(R.inf.value_counts())

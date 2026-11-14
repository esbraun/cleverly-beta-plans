import matplotlib, warnings; matplotlib.use("Agg"); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import *
from cleverly.datasets import make_point_survival, make_longitudinal_survival, make_linear_ate
from cleverly.longitudinal import LTMLE
import cleverly.plotting as P
R={}
f,_=make_linear_ate(n=300,seed=0)
st=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W1","W2","W3","W4")))
R["point_tmle_rep"]=st.identify(ATE()).estimate(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),n_folds=3,repeats=2,q_bounds=(-10,10),random_state=0)
fr,_=make_longitudinal_survival(n=400,seed=0)
R["ltmle_rep"]=LTMLE({"always":1,"never":0},n_folds=2,repeats=2,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),censoring_learner=LogisticRegression(max_iter=1000)).fit(fr,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"])
ps,_=make_point_survival(n=600,seed=4,n_times=4)
d=TimeToEvent(time="time",event="event",treatment="A",baseline=("W1","W2"),grid=(1,2,3,4))
kk=dict(outcome_learner=LogisticRegression(max_iter=1000),cross_fit=False)
R["tte_ltmle"]=CausalStudy(ps,design=d).estimate(RegimeMean({"arm1":1,"arm0":0},horizons=(1,2,3,4)),outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False)
R["tte_ctmle"]=CausalStudy(ps,design=d).estimate(RegimeMean({"arm1":1,"arm0":0},horizons=(2,4)),method=CollaborativeTMLEMethod(),**kk)
R["tte_drtmle"]=CausalStudy(ps,design=d).estimate(RegimeMean({"arm1":1,"arm0":0},horizons=(2,4)),method=DRTMLEMethod(),**kk)
rng=np.random.default_rng(0); n=500
x=rng.normal(size=n); t=rng.binomial(1,1/(1+np.exp(-x)))
r1=np.exp(-1.5+0.5*x-t); r2=np.exp(-2.0-0.5*x-0.5*t)
et=rng.exponential(1/(r1+r2)); c=np.where(rng.uniform(size=n)<r1/(r1+r2),1,2); dr=rng.exponential(1/0.15,size=n)
df=pd.DataFrame({"time":np.minimum(et,dr),"event":np.where(et<=dr,c,0),"treated":t,"x":x})
R["cont_surv"]=CausalStudy(df,design=TimeToEvent(time="time",event="event",treatment="treated",baseline=("x",),grid="continuous",causes={1:"relapse",2:"death"})).estimate(RegimeContrast({"treated":1,"control":0},reference="control",horizons=(1.0,2.0)),random_state=0)
w=rng.normal(size=n); s=rng.binomial(1,0.4,size=n); a=np.where(s==1,rng.binomial(1,0.5,size=n),rng.binomial(1,1/(1+np.exp(-w)),size=n))
y=w+0.5*a+rng.normal(size=n)
ad=CausalStudy(pd.DataFrame(dict(score=y,program=a,risk=w,in_trial=s)),design=TrialWithExternalData(outcome="score",treatment="program",adjustment=("risk",),source="in_trial"))
R["adaptive"]=ad.identify(TrialATE(population="trial")).estimate(method=AdaptiveTMLEMethod(models=ModelSpec(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000)),runtime=Runtime(random_state=1)))
plots=["forest","curve","influence","overlap","weights","balance","learners","calibration","repeats","bootstrap"]
for k,res in R.items():
    print("==",k,type(res).__name__)
    for p in plots:
        try: fig=getattr(P,p)(res); plt.close(fig); print(f"  {p:12s} OK")
        except Exception as e: print(f"  {p:12s} {type(e).__name__}: {str(e)[:150]}")

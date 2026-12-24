import sys,tracemalloc,warnings; warnings.simplefilter("ignore")
import numpy as np,pandas as pd,cleverly
from cleverly.longitudinal import LTMLE,SurvivalDRTMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
import inspect
from cleverly.msm import MSM
kind,n,p,T=sys.argv[1],*map(int,sys.argv[2:5]); r=np.random.default_rng(0)
W=r.normal(size=(n,p)); f={f"W{j}":W[:,j] for j in range(p)}
kw=dict(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),n_folds=3,random_state=0)
if kind=="drift":
    A=r.binomial(1,.5,n); f["A"]=A; alive=np.ones(n,bool); ev=np.zeros(n); Y=[]
    for t in range(1,T+1): e=alive&(r.random(n)<.1+.05*(W[:,0]>0)); ev=np.maximum(ev,e); alive&=~e; f[f"Y{t}"]=ev.copy(); Y.append(f"Y{t}")
    est=SurvivalDRTMLE({"a":1,"b":0},**kw); fit=dict(outcome=Y,treatment="A",baseline=[f"W{j}" for j in range(p)]); H=p+1
else:
    tr=[]
    for t in range(1,T+1): f[f"A{t}"]=r.binomial(1,1/(1+np.exp(-.3*W[:,0]))); tr.append(f"A{t}")
    f["Y"]=(r.random(n)<.4).astype(float); H=p+T
    import itertools
    regs={"".join(map(str,c)):list(c) for c in itertools.product((0,1),repeat=T)}
    est=LTMLE(regs,msm=None if kind=='many' else MSM(design=lambda c,h,V:np.column_stack([np.ones(len(V)),np.full(len(V),float(sum(map(int,c))))]),terms=('(intercept)','duration'),design_kind='known'),**kw,pseudo_learner=LinearRegression()) 
    fit=dict(outcome="Y",treatment=tr,baseline=[f"W{j}" for j in range(p)])
df=pd.DataFrame(f); tracemalloc.start(); est.fit(df,**fit); print(kind,n,p,T,"designs",round(tracemalloc.get_traced_memory()[1]/(8*n*H),2),"n-vectors",round(tracemalloc.get_traced_memory()[1]/(8*n)))

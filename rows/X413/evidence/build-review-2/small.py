import cross as C,numpy as np,pandas as pd,time
from cleverly._cautions import Caution,merge,variance_refit,REFIT
m=merge([Caution("not_solved","not_solved",v,.01,"score") for v in(.02,.5)]); print("merge keeps",m[0].count,"of .02 and .5 over a line of .01")
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
r=np.random.default_rng(1); n=10000; x=r.normal(size=(n,2)); a=r.binomial(1,1/(1+np.exp(-x[:,0]))); d=pd.DataFrame(dict(X1=x[:,0],X2=x[:,1],A=a,Y=r.binomial(1,1/(1+np.exp(-1+x[:,0]+.4*a)))))
k=lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate"),outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(C=1e6),random_state=1).fit(d,outcome="Y",treatment="A",covariates=["X1","X2"])
def on(): return k()
def off():
    with variance_refit(): return k()
on();off(); T={f:[] for f in("on","off")}
for i in range(15):
    for nm,f in(("on",on),("off",off)): t=time.perf_counter(); f(); T[nm].append(time.perf_counter()-t)
print({k:round(np.median(v)*1e3,1) for k,v in T.items()})

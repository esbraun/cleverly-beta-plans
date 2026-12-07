import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
import time, warnings, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import covariate_balance
from cleverly.sensitivity import _balance_bands as BB
warnings.simplefilter("ignore")
n=50000; rng=np.random.default_rng(0)
for K,p in ((3,2),(5,2)):
    X=rng.normal(size=(n,p)); eta=np.column_stack([np.zeros(n)]+[0.5*k*X[:,0] for k in range(1,K)]); P=np.exp(eta)/np.exp(eta).sum(1,keepdims=True)
    a=(rng.random(n)[:,None]>P.cumsum(1)).sum(1).astype(float)
    f=pd.DataFrame(X,columns=[f"W{i}" for i in range(p)]); f["A"]=a; f["Y"]=a+X[:,0]+rng.normal(size=n)
    res=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),q_bounds=(-30.,30.),random_state=0,estimands=("ey",)).fit(f,outcome="Y",treatment="A").single()
    m=len(covariate_balance(res,draws=0).to_frame()); B=max(40*m,1000)
    t0=time.perf_counter(); b=covariate_balance(res,random_state=0,draws=B); dt=time.perf_counter()-t0
    print(f"K={K} p={p} rows m={m} B={B} t={dt:.2f}s ns/(B n)={dt/(B*n)*1e9:.1f} real/counted={dt/(6*B*n*m/2e9):.2f}  default B would be {max(2000,800*m)}", flush=True)

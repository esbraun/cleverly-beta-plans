import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
import time, warnings, numpy as np, pandas as pd, sys
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import covariate_balance
warnings.simplefilter("ignore")
n=int(sys.argv[1]); B=int(sys.argv[2])
for p in [int(x) for x in sys.argv[3].split(",")]:
    rng=np.random.default_rng(0); X=rng.normal(size=(n,p)); g=1/(1+np.exp(-0.8*X[:,0]))
    a=(rng.random(n)<g).astype(float); f=pd.DataFrame(X,columns=[f"W{i}" for i in range(p)]); f["A"]=a; f["Y"]=a+X[:,0]+rng.normal(size=n)
    res=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),q_bounds=(-30.,30.),random_state=0).fit(f,outcome="Y",treatment="A").single()
    covariate_balance(res,random_state=0,draws=max(40*p,2000))
    t0=time.perf_counter(); b=covariate_balance(res,random_state=0,draws=B); dt=time.perf_counter()-t0
    t1=time.perf_counter(); covariate_balance(res,random_state=0,draws=0); d0=time.perf_counter()-t1
    m=len(b.to_frame()); net=dt-d0
    print(f"n={n} p={p} m={m} B={b.draws} t={dt:.2f}s draws0={d0:.2f}s ns/(B n)={net/(B*n)*1e9:.2f} ratio real/counted={net/(6*B*n*m/2e9):.2f}", flush=True)

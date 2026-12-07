import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
import time, warnings, numpy as np, pandas as pd, sys
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import covariate_balance
warnings.simplefilter("ignore")
n=int(sys.argv[1]); p=int(sys.argv[2])
rng=np.random.default_rng(0); X=rng.normal(size=(n,p)); g=1/(1+np.exp(-0.8*X[:,0]))
a=(rng.random(n)<g).astype(float); f=pd.DataFrame(X,columns=[f"W{i}" for i in range(p)]); f["A"]=a; f["Y"]=a+X[:,0]+rng.normal(size=n)
t0=time.perf_counter()
res=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),q_bounds=(-30.,30.),random_state=0).fit(f,outcome="Y",treatment="A").single()
print(f"fit {time.perf_counter()-t0:.1f}s", flush=True)
t0=time.perf_counter(); b=covariate_balance(res,random_state=0); dt=time.perf_counter()-t0
print(f"n={n} p={p} rows={len(b.to_frame())} draws={b.draws} reference={b.reference} t={dt:.1f}s documented_cap_s={6*b.draws*n*len(b.to_frame())/2e9:.1f}", flush=True)

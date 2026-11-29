import os, time, numpy as np, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
import pandas as pd
rng=np.random.default_rng(11); n=2000; ex=lambda x:1/(1+np.exp(-x))
W=rng.uniform(-1,1,(n,3)); A=rng.binomial(1,ex(W@[.8,-.6,.4])); Y=rng.binomial(1,ex(-.5+.5*A+W@[.4,-.3,.2]))
f=pd.DataFrame(dict(W1=W[:,0],W2=W[:,1],W3=W[:,2],A=A,Y=Y))
eff=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W1","W2","W3"))).identify(ATE(reference=0))
for rep in range(3):
    t=time.perf_counter()
    eff.estimate(outcome_learner=LogisticRegression(C=np.inf,max_iter=1000),treatment_learner=LogisticRegression(C=np.inf,max_iter=1000),random_state=rep)
    print(f"cleverly cross-fitted ATE TMLE (default folds, 2 GLM nuisances), n=2000: {time.perf_counter()-t:.2f} s")

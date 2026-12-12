import os
os.environ["OMP_NUM_THREADS"]="1"
import time, numpy as np
from cleverly.learners.library import default_library
from cleverly.learners._cost import core_seconds
rng=np.random.default_rng(0)
for n,w in [(1752,44),(5000,44),(20000,30)]:
    X=rng.normal(size=(n,w)); X[:, :w//2]=rng.integers(0,2,size=(n,w//2))
    y=(rng.random(n)<1/(1+np.exp(-X[:,0]-X[:,1]))).astype(int)
    sw=rng.uniform(0.5,3,size=n)
    for name,est in default_library("classification", random_state=0):
        for wt in (None, sw):
            t=time.process_time(); est.fit(X,y,**({} if wt is None else ({"model__sample_weight":wt} if name=="lasso" else {"sample_weight":wt}))); c=time.process_time()-t
            print(n,w,name,"weighted" if wt is not None else "plain",round(c,2),"model",round(core_seconds(name,"classification",n,w),2), flush=True)

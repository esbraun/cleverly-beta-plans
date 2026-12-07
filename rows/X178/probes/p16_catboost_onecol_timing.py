"""X178 probe 16 (findings review 1): CatBoost (500 iterations, depth 6, 4 threads) per-fit time on one-column designs, behind X178-F2's cost estimate."""
import time, numpy as np
from catboost import CatBoostRegressor, CatBoostClassifier
rng=np.random.default_rng(0); X=rng.uniform(size=(40000,1)); y=np.sin(6*X[:,0])+rng.normal(size=40000); yb=(rng.uniform(size=40000)<X[:,0]).astype(int)
for M,t in ((CatBoostRegressor,y),(CatBoostClassifier,yb),(CatBoostRegressor,y)):
    t0=time.time(); M(iterations=500,depth=6,thread_count=4,verbose=0).fit(X,t); print(M.__name__, round(time.time()-t0,2))

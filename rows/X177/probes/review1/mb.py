import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
import numpy as np, time
n=300000; B=27; m=6; rng=np.random.default_rng(0)
X=rng.normal(size=(n,m)); g=rng.uniform(0.1,0.9,n); base=np.ones(n)
reps=20
t=time.perf_counter()
for _ in range(reps): u=rng.random((B,n))
tu=time.perf_counter()-t
t=time.perf_counter()
for _ in range(reps):
    u=rng.random((B,n)); a=u<g
    w=np.where(a,1/g,1/(1-g))      # ATE weights
    w1=np.where(a,w,0.0)
    s1=w1@X; s=w@X; s2=w1@(X*X); s2t=w@(X*X); t1=w1.sum(1); tt=w.sum(1)
tm=time.perf_counter()-t
print(f"uniform only {tu/(reps*B*n)*1e9:.1f} ns/elt; minimal binary pass {tm/(reps*B*n)*1e9:.1f} ns/elt")

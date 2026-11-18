import sys, tracemalloc, time
import numpy as np, pandas as pd
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.survival import engine as E, _targeting as T

def law(n, J, seed=1):
    r = np.random.default_rng(seed)
    w = r.normal(size=n); a = r.binomial(1, 1/(1+np.exp(-0.3*w)))
    times = [r.exponential(1/np.exp(-1+0.3*w-0.4*a)) for _ in range(J)]
    c = r.exponential(1/0.15, n)
    t = np.minimum.reduce(times+[c]); d = np.zeros(n, int)
    for j,tj in enumerate(times): d[tj==t]=j+1
    return pd.DataFrame(dict(t=t, d=d, a=a, w=w))

n, J = int(sys.argv[1]), int(sys.argv[2])
df = law(n, J)
est = ContinuousSurvivalTMLE((1.0, 2.0), simultaneous=False, random_state=0, cross_fit=False)
peaks = {}
orig_initial, orig_walk = E.ContinuousSurvivalTMLE._initial, E.walk
def wrap(name, f):
    def g(*a, **k):
        base = tracemalloc.get_traced_memory()[0]
        tracemalloc.reset_peak()
        out = f(*a, **k)
        peaks[name] = (tracemalloc.get_traced_memory()[1] - base)
        return out
    return g
E.ContinuousSurvivalTMLE._initial = wrap("initial", orig_initial)
E.walk = wrap("walk", orig_walk)
tracemalloc.start()
t0=time.time()
res = est.fit(df, time="t", event="d", treatment="a", baseline=["w"])
cur, peak = tracemalloc.get_traced_memory()
M = res.record.grid_size
nM = n*M
print(dict(n=n, J=J, M=M, steps=res.record.steps, s=round(time.time()-t0,1),
           peak_total_nM=round(peak/nM,1), **{k: round(v/nM,1) for k,v in peaks.items()}))

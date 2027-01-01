"""Does the added time of a fit under set_thread_limit(1), with torch loaded, grow with the rows? Prints ms per fit."""
import sys,time,statistics,os
from pathlib import Path
import tests.unit.test_threads_per_fit as t
from cleverly.learners import set_thread_limit
import torch; torch.set_num_threads(4); set_thread_limit(1); t._Logged._note=lambda *_: None
def one(f):
    est=t._tmle(Path(os.devnull),threads_per_fit=None,n_jobs=1); est.n_folds=5
    a=time.perf_counter(); est.fit(f,outcome="Y",treatment="A",covariates=["W1","W2"]); return (time.perf_counter()-a)*1e3
frames={n:t._frame(n=n) for n in (300,3000,20000)}
for f in frames.values(): one(f)
print("ready",flush=True)
for _ in sys.stdin: print(*(round(statistics.median(one(f) for _ in range(3)),1) for f in frames.values()),flush=True)

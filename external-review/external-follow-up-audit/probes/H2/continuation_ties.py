"""One seeded cause count per process. Stop BEFORE the large allocation."""
import os
for var in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[var] = "1"
import sys, json, time, threading
import psutil
if psutil.virtual_memory().available < 3*2**30:
    raise SystemExit("Postponed: shared RAM")
import numpy as np
import pandas as pd
import cleverly as cl
from cleverly.sensitivity import ConfounderStrengthGrid
import cleverly.sensitivity._simulated_confounding_continuous as replay

J = int(sys.argv[1])
assert 2 <= J <= 24
seed = 1219
rng = np.random.default_rng(seed)
event = np.r_[np.ones(200, int), 2+np.arange(300)%(J-1), np.zeros(100,int)]
frame = pd.DataFrame(dict(a=rng.integers(2,size=600), x=rng.normal(size=600),
                          t=np.where(event==0,J+1,event), event=event))
study = cl.CausalStudy(frame, design=cl.TimeToEvent(time="t",event="event",
    treatment="a",baseline=("x",),grid="continuous",
    causes={i:f"c{i}" for i in range(1,J+1)}))
target = cl.RegimeContrast({"on":1,"off":0},reference="off",horizons=(J,))
budget = 256*2**20
class StopLarge(BaseException):
    pass

# Only replace the replay module's local numpy reference. Retain real work below 32 MiB.
class Tap:
    def __getattr__(self, name):
        return getattr(np,name)
    def zeros(self, shape, *args, **kw):
        if sys._getframe(1).f_code.co_name=="_tied_sets":
            if isinstance(shape,tuple) and shape[0] == 1<<(J-1):
                h=sys._getframe(1).f_locals["h"]
                size=8*shape[0]*shape[1]
                requests.append((shape, size, int(np.max((h>0).sum(axis=0)))))
                if size>32*2**20:
                    raise StopLarge
        return np.zeros(shape,*args,**kw)
replay.np = Tap()
proc=psutil.Process()
def rss():
    return sum(p.memory_info().rss for p in [proc]+proc.children(recursive=True) if p.is_running())
def track():
    while not done.wait(.01):
        samples.append(rss())
for rep in range(4):
    if psutil.virtual_memory().available < 3*2**30:
        raise SystemExit("Postponed: shared RAM")
    result=study.estimate(target,cross_fit=False,variance="influence_curve",
        max_memory_bytes=budget,n_jobs=1,random_state=seed)
    name=next(k for k in result.estimates if k.startswith("ate_regimen[") and ", c1 " in k)
    requests=[]
    samples=[rss()]
    done=threading.Event()
    t=threading.Thread(target=track,daemon=True)
    t.start()
    start=time.perf_counter()
    try:
        surface=result.sensitivity.simulated_confounding(estimand=name,
            grid=ConfounderStrengthGrid((0.,), (0.,.05)),random_state=seed)
        status=[c.failure is None for c in surface.cells]
    except StopLarge:
        status="probe stopped before allocation"
    wall=time.perf_counter()-start
    done.set()
    t.join()
    samples.append(rss())
    print(json.dumps(dict(J=J,rep=rep,expected="one possible subset per row or guard",
        outcome=status,requests=len(requests),largest=max(requests,key=lambda a:a[1],default=None),
        budget=budget,base=samples[0],peak=max(samples),seconds=wall)),flush=True)
    if not requests or status=="probe stopped before allocation":
        break
    del result,surface

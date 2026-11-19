import sys, tracemalloc, json
import numpy as np, pandas as pd
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.survival import engine as E, _targeting as T
from cleverly.survival.data import ContinuousSurvivalData

def law(n, J, seed=1):
    r = np.random.default_rng(seed)
    w = r.normal(size=n); a = r.binomial(1, 1/(1+np.exp(-0.3*w)))
    times = [r.exponential(1/np.exp(-1+0.3*w-0.4*a)) for _ in range(J)]
    c = r.exponential(1/0.15, n)
    t = np.minimum.reduce(times+[c]); d = np.zeros(n, int)
    for j,tj in enumerate(times): d[tj==t]=j+1
    return t,d,a,w

n, J = int(sys.argv[1]), int(sys.argv[2])
opts = dict(a.split("=") for a in sys.argv[3:])
t,d,a,w = law(n, J, int(opts.get("seed", 1)))
data = ContinuousSurvivalData(t, d, a, w[:,None], ("t","d","a","w"), None, "pandas")
kw = dict(simultaneous=opts.get("band","0")=="1", random_state=0, cross_fit=opts.get("cf","0")=="1",
          n_folds=3, learner_folds=3, restricted_horizons=(2.0,) if opts.get("rmst")=="1" else ())
if opts.get("tilt"): kw["tilt"]=opts["tilt"]
est = ContinuousSurvivalTMLE((1.0, 2.0), **kw)
peaks = {}
base = [0]
openw = []
def fold():
    p = tracemalloc.get_traced_memory()[1] - base[0]
    for nm in openw: peaks[nm] = max(peaks.get(nm, 0), p)
    peaks["all"] = max(peaks.get("all", 0), p)
    tracemalloc.reset_peak()
def wrap(mod, name, attr):
    f = getattr(mod, attr)
    def g(*args, **k):
        fold(); openw.append(name)
        try:
            return f(*args, **k)
        finally:
            fold(); openw.remove(name)
    setattr(mod, attr, g)
import cleverly.survival.engine as EE
wrap(E.ContinuousSurvivalTMLE, "initial", "_initial")
wrap(E.ContinuousSurvivalTMLE, "target", "_target")
for nm in ("_off_grid_share", "build_estimates"):
    wrap(EE, nm, nm)
import cleverly.inference.multiplier as MM
wrap(MM, "bands", "simultaneous_bands")
tracemalloc.start()
base[0] = tracemalloc.get_traced_memory()[0]
if opts.get("curve")=="1":
    res = est.fit_data(data)
    from cleverly.survival.diagnostics import continuous_truncation_curve
    peaks.clear(); base[0]=tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak()
    continuous_truncation_curve(res)
else:
    res = est.fit_data(data)
fold()
M = res.record.grid_size; A = n*M
print(json.dumps(dict(n=n, J=J, M=M, steps=res.record.steps, opts=opts, 
      **{k: round(v/A,2) for k,v in peaks.items()})))
from cleverly.survival._memory import peak_bytes
Q = 2 + (1 if opts.get("rmst")=="1" else 0)
fs = n if not kw["cross_fit"] else -(-n//3)+J+1
est_ = peak_bytes(n, J, M, Q, covariates=1, fold_size=fs, simultaneous=kw["simultaneous"], n_multiplier=10000,
     retained=opts.get("curve")=="1", factual_tilt=opts.get("tilt")=="factual")
print("pred", {k: round(v/A,2) for k,v in est_.phases.items()}, "ratio", round(est_.bytes/peaks["all"],3))

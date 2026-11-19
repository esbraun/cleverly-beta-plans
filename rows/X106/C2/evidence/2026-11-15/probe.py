import sys, time, json
import numpy as np, pandas as pd
from scipy.special import expit
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.survival import engine as E, _targeting as T

def law(n, seed):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 4))
    treatment = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
    _ = rng.binomial(1, expit(-0.4 + 0.5 * treatment + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
    event_time = rng.exponential(1 / np.exp(-1 + 0.3 * w[:, 0] - 0.4 * treatment))
    drop = rng.exponential(1 / 0.15, size=n)
    t = np.minimum(event_time, drop); d = (event_time <= drop).astype(int)
    return pd.DataFrame(dict(t=t, d=d, a=treatment, **{f"w{k}": w[:, k] for k in range(4)}))

n = int(sys.argv[1]); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
cf = (sys.argv[3] != "insample") if len(sys.argv) > 3 else True
df = law(n, seed)
timers = {"evaluate": [0, 0.0], "direction": [0, 0.0], "tilt": [0, 0.0], "curves": [0, 0.0]}
def wrap(mod, name):
    f = getattr(mod, name)
    def g(*a, **k):
        t0 = time.perf_counter(); out = f(*a, **k)
        timers[name][0] += 1; timers[name][1] += time.perf_counter() - t0
        return out
    setattr(mod, name, g)
for nm in ("evaluate", "_direction", "tilt_jumps"):
    pass
wrap(T, "evaluate"); 
f_dir = T._direction
def gd(*a, **k):
    t0 = time.perf_counter(); out = f_dir(*a, **k); timers["direction"][0]+=1; timers["direction"][1]+=time.perf_counter()-t0; return out
T._direction = gd
f_tilt = T.tilt_jumps
def gt(*a, **k):
    t0 = time.perf_counter(); out = f_tilt(*a, **k); timers["tilt"][0]+=1; timers["tilt"][1]+=time.perf_counter()-t0; return out
T.tilt_jumps = gt
phase = {}
oi, ow = E.ContinuousSurvivalTMLE._initial, E.walk
def wi(*a, **k):
    t0 = time.perf_counter(); out = oi(*a, **k); phase["initial"] = time.perf_counter() - t0; return out
def ww(*a, **k):
    t0 = time.perf_counter(); out = ow(*a, **k); phase["walk"] = time.perf_counter() - t0; return out
E.ContinuousSurvivalTMLE._initial = wi; E.walk = ww
est = ContinuousSurvivalTMLE([1.0, 2.0], n_folds=3, learner_folds=3, random_state=20261114, cross_fit=cf)
t0 = time.perf_counter()
res = est.fit(df, time="t", event="d", treatment="a", baseline=[f"w{k}" for k in range(4)])
wall = time.perf_counter() - t0
M = res.record.grid_size
tt = df.t.to_numpy(); dd = df.d.to_numpy()
Me = np.unique(tt[(dd > 0) & (tt <= 2.0)]).size
cells = 2 * 1 * n * M
print(json.dumps(dict(n=n, seed=seed, cf=cf, M=M, M_events=int(Me), steps=res.record.steps, halvings=res.record.halvings,
    converged=bool(res.record.converged), wall=round(wall, 2), **{k: round(v, 2) for k, v in phase.items()},
    **{k: [v[0], round(v[1], 3), round(v[1] / max(v[0], 1) / cells * 1e9, 2)] for k, v in timers.items()})))

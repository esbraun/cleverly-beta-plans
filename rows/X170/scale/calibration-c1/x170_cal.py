"""X170-F3 profile: phase split and retry count of a default ContinuousSurvivalTMLE fit (one core)."""
import os, sys, time, json, warnings
from collections import defaultdict
import numpy as np, pandas as pd
n, p = int(sys.argv[1]), int(sys.argv[2]); J = int(sys.argv[3]) if len(sys.argv) > 3 else 2
from cleverly.survival import ContinuousSurvivalTMLE, engine, _chunked
B = {1: (-1.5, (0.5, 0.3), -1.0), 2: (-2.0, (-0.5, 0.2), -0.5)}; K = (-1.9, (0.2, 0.0))
rng = np.random.default_rng(7)
W = rng.normal(size=(n, p)); a = (rng.random(n) < 1 / (1 + np.exp(-0.4 * W[:, 0]))).astype(float)
lam = {j: np.exp(b0 + b[0] * W[:, 0] + b[1] * W[:, 1] + c * a) for j, (b0, b, c) in B.items()}
tot = lam[1] + (lam[2] if J == 2 else 0); t = rng.exponential(1 / tot); cause = np.where(rng.uniform(size=n) < lam[1] / tot, 1, 2) if J == 2 else 1
c = rng.exponential(1 / np.exp(K[0] + K[1][0] * W[:, 0]))
f = pd.DataFrame(W, columns=[f"x{j}" for j in range(p)]); f["A"] = a; f["time"] = np.minimum(t, c); f["event"] = np.where(t <= c, cause, 0)
spent = defaultdict(float); counts = defaultdict(int)
def timed(owner, name, key, count=None):
    orig = getattr(owner, name)
    def wrap(*args, **kw):
        t0 = time.perf_counter(); out = orig(*args, **kw); spent[key] += time.perf_counter() - t0
        if count: counts[count(args, kw, out)] += 1
        return out
    setattr(owner, name, wrap)
timed(engine.ContinuousSurvivalTMLE, "_initial", "nuisance")
timed(engine.ContinuousSurvivalTMLE, "_target", "target (walk + final)")
timed(engine._Predictable, "_flush", "final: predictable")
timed(engine._OffGrid, "add", "final: off-grid (block thread part)")
timed(_chunked._Walker, "trial", "trials", count=lambda a, k, o: "retry trial" if (a[7] if len(a) > 7 else k.get("held")) is not None else "first trial")
grid = {}
orig_fp = engine._FitPlan.__init__
def fp(self, initial, floor):
    orig_fp(self, initial, floor); grid.update(full=int(initial.grid.size), kept=int(initial.kept.size))
engine._FitPlan.__init__ = fp
warnings.simplefilter("ignore")
t0 = time.perf_counter()
r = ContinuousSurvivalTMLE((0.5, 1.0, 2.0), random_state=0, n_jobs=int(os.environ.get("JOBS", "1"))).fit(f, time="time", event="event", treatment="A", baseline=[f"x{j}" for j in range(p)])
wall = time.perf_counter() - t0
rec = r.record
out = dict(n=n, p=p, J=J, events=int((f['event'] > 0).sum()), wall=round(wall, 1), steps=rec.steps, halvings=rec.halvings, **grid,
           phases={k: round(v, 1) for k, v in spent.items()}, counts=dict(counts))
print(json.dumps(out))

"""R15, R19, C6 extra focus: memory held and fits counted when ranking many candidates.

Each configuration runs in a fresh subprocess. Reports peak RSS above the frame, RSS held with
the result alive, counted learner fits (sklearn fit calls) against rank_exposures_plan.
Usage: python p08_many_candidates.py [n] [p_cont] [m ...]
"""

import json
import subprocess
import sys

CHILD = r'''
import gc, json, resource, sys, time
import numpy as np, pandas as pd, psutil
import sklearn.linear_model as lm
n, p, m, keep, cross = map(int, sys.argv[1:6])
counts = {"fit": 0}
for cls in (lm.LinearRegression, lm.LogisticRegression):
    orig = cls.fit
    def wrapped(self, *a, _o=orig, **k):
        counts["fit"] += 1
        return _o(self, *a, **k)
    cls.fit = wrapped
from cleverly import rank_exposures, rank_exposures_plan
from cleverly.estimators import TMLE
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p))
cols = {f"W{j}": W[:, j] for j in range(p)}
y = W[:, 0] * 0.3 + rng.normal(size=n)
for j in range(m):
    x = rng.binomial(1, 1 / (1 + np.exp(-0.3 * W[:, j % p])))
    cols[f"X{j:03d}"] = x.astype(np.int8)
    y = y + (0.05 if j < 3 else 0.0) * x
cols["Y"] = y
frame = pd.DataFrame(cols)
frame_bytes = int(frame.memory_usage(deep=True).sum())
gc.collect()
proc = psutil.Process()
base = proc.memory_info().rss
est = TMLE(outcome_learner=lm.LinearRegression(), treatment_learner=lm.LogisticRegression(max_iter=500),
           cross_fit=bool(cross), simultaneous=False, random_state=1,
           **({"q_bounds": (-8.0, 8.0)} if cross else {}))
kw = dict(outcome="Y", candidates=tuple(f"X{j:03d}" for j in range(m)),
          covariates=tuple(f"W{j}" for j in range(p)), estimator=est)
plan = rank_exposures_plan(frame, **kw)
planned = int(plan.total_fits)
import threading
peak = [base]
stop = []
def poll():
    while not stop:
        peak[0] = max(peak[0], proc.memory_info().rss); time.sleep(0.05)
th = threading.Thread(target=poll); th.start()
t0 = time.time()
res = rank_exposures(frame, keep_fits=bool(keep), **kw)
wall = time.time() - t0
stop.append(1); th.join()
gc.collect()
held = proc.memory_info().rss
design = 8 * n * (p + m)  # float64 design of one candidate's fit (covariates + other candidates + treatment)
print(json.dumps({"n": n, "p": p, "m": m, "keep_fits": keep, "cross_fit": cross,
                  "wall_s": round(wall, 1), "frame_MB": round(frame_bytes / 1e6, 1),
                  "design_MB": round(design / 1e6, 1),
                  "peak_above_base_MB": round((peak[0] - base) / 1e6, 1),
                  "held_above_base_MB": round((held - base) / 1e6, 1),
                  "peak_in_designs": round((peak[0] - base) / design, 1),
                  "counted_fits": counts["fit"], "planned": planned, "plan_repr": str(plan)[:0]}))
'''

n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
p = int(sys.argv[2]) if len(sys.argv) > 2 else 20
ms = [int(a) for a in sys.argv[3:]] or [10, 25, 50, 100]
for cross in (0,):
    for m in ms:
        for keep in (1, 0):
            out = subprocess.run([sys.executable, "-c", CHILD, str(n), str(p), str(m), str(keep), str(cross)],
                                 capture_output=True, text=True)
            line = [l for l in out.stdout.splitlines() if l.startswith("{")]
            print(line[-1] if line else out.stderr[-2000:], flush=True)

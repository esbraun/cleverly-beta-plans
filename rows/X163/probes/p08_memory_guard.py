"""X163 probe 08: memory-guard prediction against measured peak RSS at 5 nodes (extra focus).
Run: python p08_memory_guard.py N P0 PL R NFOLDS   (fresh process per cell)."""
import sys, re, resource, warnings, gc, os
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE

warnings.simplefilter("ignore")
n, p0, pl, R, F = (int(x) for x in sys.argv[1:6]); T = 5
rng = np.random.default_rng(0)
cols = {f"W{j}": rng.normal(size=n) for j in range(p0)}
alive = np.ones(n, bool); hist = np.zeros(n)
tv = []
for t in range(1, T + 1):
    names = []
    for j in range(pl):
        x = rng.normal(size=n) + 0.3 * hist; x[~alive] = np.nan; cols[f"L{j}_{t}"] = x; names.append(f"L{j}_{t}")
    tv.append(names if t > 1 else [])
    if t == 1:
        for nm in names: del cols[nm]
    a = (rng.random(n) < 1 / (1 + np.exp(-0.3 * cols["W0"]))).astype(float); a[~alive] = np.nan; cols[f"A{t}"] = a
    hist = hist + np.nan_to_num(a)
    c = (rng.random(n) < 0.97).astype(float); c[~alive] = np.nan; cols[f"C{t}"] = c
    alive = alive & (c == 1)
y = (rng.random(n) < 1 / (1 + np.exp(-(0.2 * hist - 0.5)))).astype(float); y[~alive] = np.nan; cols["Y"] = y
df = pd.DataFrame(cols)
regs = {f"r{k}": tuple(int(b) for b in np.binary_repr(k * 7 % 32, width=5)) for k in range(R - 2)}
regs.update({"always": 1, "never": 0})
spec = dict(outcome="Y", treatment=[f"A{t}" for t in range(1, T + 1)], baseline=[f"W{j}" for j in range(p0)],
            time_varying=tv, censoring=[f"C{t}" for t in range(1, T + 1)])
kw = dict(outcome_learner=LogisticRegression(max_iter=200), pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=200), censoring_learner=LogisticRegression(max_iter=200),
          n_folds=F, random_state=0, simultaneous=False)
try:
    LTMLE(regs, reference="never", max_memory_bytes=1, **kw).fit(df, **spec)
except Exception as e:
    m = re.search(r"([0-9.]+) (MiB|GiB|KiB|B)\b", str(e)); msg = str(e)
    print("guard:", msg[:400].replace("\n", " "))
gc.collect()
base = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
with open("/proc/self/status") as f: cur = [l for l in f if l.startswith("VmRSS")][0]
LTMLE(regs, reference="never", **kw).fit(df, **spec)
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(f"n={n} p0={p0} pl={pl} R={R} F={F}: RSS before fit {cur.split()[1]} kB, maxrss before {base/1024:.0f} MiB, peak {peak/1024:.0f} MiB, fit increment (peak-current) {(peak-int(cur.split()[1]))/1024:.0f} MiB")

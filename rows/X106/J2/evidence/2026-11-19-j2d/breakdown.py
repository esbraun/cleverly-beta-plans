"""J2d stage 0: where a fit's retained bytes sit. Usage: breakdown.py N EST T R FOLDS H

Walks the fitted result and sums the bytes of every distinct numpy buffer by the attribute path
that first reaches it (depth-first, fields in declaration order), grouped by the last two names.
"""
import collections, dataclasses, gc, sys, warnings
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.interventions import Incremental
SEED = 20261114
def learners(folds):
    return dict(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000),
                n_folds=folds, random_state=SEED, simultaneous=False, pseudo_learner=LinearRegression())
def static(R, T):
    regs = {"always": 1, "never": 0, "first": (1,) + (0,) * (T - 1), "last": (0,) * (T - 1) + (1,)}
    return dict(list(regs.items())[:R])
def tilts(R):
    return dict(list({"double": Incremental(2.0), "half": Incremental(0.5), "up": Incremental(1.5), "down": Incremental(0.75)}.items())[:R])
from tfix import make
from cleverly.longitudinal import IPSI, LTMLE, SDR

n, est, T, R, folds, H = int(sys.argv[1]), sys.argv[2], *map(int, sys.argv[3:7])
survival = est == "ltmle_surv"
frame, tv = make(n, T, survival=survival)
cols = dict(outcome=[f"Y{t}" for t in range(1, T + 1)] if survival else "Y",
            treatment=[f"A{t}" for t in range(1, T + 1)], baseline=["W1", "W2"], time_varying=tv)
kw = learners(folds)
if survival:
    kw["horizons"] = list(range(T - H + 1, T + 1))
cls = {"ltmle_eos": LTMLE, "ltmle_surv": LTMLE, "sdr": SDR, "ipsi": IPSI}[est]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = cls(tilts(R) if est == "ipsi" else static(R, T), **kw).fit(frame, **cols)
seen, sizes = set(), collections.Counter()
def base(a):
    while a.base is not None and isinstance(a.base, np.ndarray):
        a = a.base
    return a
def walk(obj, path, depth):
    if depth > 14 or id(obj) in seen:
        return
    if isinstance(obj, np.ndarray):
        b = base(obj)
        if id(b) not in seen:
            seen.add(id(b)); seen.add(id(obj))
            sizes[".".join(path[-2:])] += b.nbytes
        return
    seen.add(id(obj))
    if isinstance(obj, (str, bytes, int, float, type(None))):
        return
    if isinstance(obj, (pd.DataFrame, pd.Series)):
        sizes[".".join(path[-2:]) + "[pd]"] += int(obj.memory_usage(deep=False).sum() if hasattr(obj, "columns") else obj.memory_usage())
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            walk(v, path + [type(v).__name__ if not isinstance(k, str) else k], depth + 1)
        return
    if isinstance(obj, (list, tuple)):
        for v in obj:
            walk(v, path + ["[]"], depth + 1)
        return
    if dataclasses.is_dataclass(obj):
        names = [f.name for f in dataclasses.fields(obj)]
    elif hasattr(obj, "__dict__"):
        names = list(vars(obj))
    else:
        names = [s for c in type(obj).__mro__ for s in getattr(c, "__slots__", ())]
    for name in names:
        try:
            walk(getattr(obj, name), path + [name], depth + 1)
        except Exception:
            pass
walk(res, [type(res).__name__], 0)
tot = sum(sizes.values()); unit = n * T * R * 8
print(f"{est} n={n} T={T} R={R} folds={folds} H={H}: walked {tot/2**20:.1f} MiB = {tot/unit:.2f} x 8nTR")
for k, v in sizes.most_common(25):
    print(f"  {v/2**20:8.2f} MiB {v/unit:6.2f}  {k}")

"""Re-measure the multi-node hazard PEAKS fixtures (X106 J2c c2).

Traced peak (MB) of a whole fit of a known coin policy at every node, logistic learners.
Usage: TARGETING=one_step|iterative ITERATE=best|last N_FOLDS=1|10 python peaks.py I [I ...]
with PYTHONPATH=<arm>/src and the five thread variables at 1. Each line records the imported
path and the J2c sentinels (PATH_SLOT_BYTES, PATH_STATE_BYTES, and the code hash of _target)."""
import sys, gc, time, tracemalloc, json, os
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal import DynamicRegimen
from cleverly.interventions import Stochastic
def coin(node):
    def density(history): return np.full((len(history), 2), 0.5)
    return Stochastic(density, f"coin {node}", density_kind="known")
def panel(n, T, causes, extra):
    rng = np.random.default_rng(0)
    data = {"W": rng.normal(size=n)}
    for j in range(extra): data[f"X{j}"] = rng.normal(size=n)
    alive = np.ones(n, bool); arm = rng.integers(0, 2, n)
    for k in range(1, T + 1):
        arm = np.where(rng.random(n) < 0.1, 1 - arm, arm)
        data[f"A{k}"] = np.where(alive, arm, np.nan)
        data[f"C{k}"] = np.where(alive, 1.0, np.nan)
        if causes == 1:
            ev = rng.random(n) < 0.02
            data[f"Y{k}"] = np.where(alive, ev, np.nan); alive &= ~ev
        else:
            u = rng.random(n); e1 = u < 0.015; e2 = (u >= 0.015) & (u < 0.03)
            data[f"Y{k}"] = np.where(alive, e1, np.nan); data[f"D{k}"] = np.where(alive, e2, np.nan)
            alive &= ~(e1 | e2)
    nodes = range(1, T + 1)
    if causes == 1: outcome = [f"Y{k}" for k in nodes]
    else: outcome = {"y": [f"Y{k}" for k in nodes], "d": [f"D{k}" for k in nodes]}
    order = ["W"] + [f"X{j}" for j in range(extra)]
    for k in nodes:
        order += [f"A{k}", f"C{k}", f"Y{k}"] + ([f"D{k}"] if causes == 2 else [])
    cols = dict(treatment=[f"A{k}" for k in nodes], outcome=outcome, censoring=[f"C{k}" for k in nodes], baseline=["W"] + [f"X{j}" for j in range(extra)])
    return pd.DataFrame(data)[order], cols
def lr(): return LogisticRegression(max_iter=1000)
def run(n, T, J, p, U, targeting="one_step", iterate="best", n_folds=1):
    extra = p - 1 - T
    frame, cols = panel(n, T, J, extra)
    reg = DynamicRegimen("coin", tuple(coin(k) for k in range(1, T + 1)))
    est = LTMLE({"coin": reg}, survival_model="hazard", n_folds=n_folds, outcome_learner=lr(), treatment_learner=lr(), censoring_learner=lr(), iterate=iterate, simultaneous=False, targeting=targeting)
    gc.collect(); tracemalloc.start(); t0 = time.perf_counter()
    r = est.fit(frame, **cols)
    el = time.perf_counter() - t0; cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
    return peak / 1e6, el
PEAKS = [(20_000, 4, 1, 5, 16, 367.7),(20_000, 5, 1, 6, 32, 874.0),(20_000, 4, 2, 5, 16, 522.6),(20_000, 4, 1, 44, 16, 362.2),(40_000, 4, 1, 5, 16, 711.9),(2_000, 6, 1, 7, 64, 219.8),(10_000, 4, 2, 5, 16, 261.4),(1_000, 7, 1, 8, 128, 241.8)]
import hashlib, types, cleverly
from cleverly.longitudinal import hazard as _hazard
def _code_hash(code):
    h = hashlib.sha256(code.co_code)
    for const in code.co_consts:
        h.update(_code_hash(const).encode() if isinstance(const, types.CodeType) else repr(const).encode())
    return h.hexdigest()
SENTINEL = dict(path=cleverly.__file__, slot=_hazard.PATH_SLOT_BYTES, state=_hazard.PATH_STATE_BYTES, target=_code_hash(_hazard._target.__code__)[:16], solve=_code_hash(_hazard.solve_per_horizon.__code__)[:16], walk=_code_hash(_hazard.walk_curve.__code__)[:16], head=__import__("subprocess").run(["git", "-C", os.path.dirname(os.path.dirname(os.path.dirname(cleverly.__file__))), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip(), dirty=bool(__import__("subprocess").run(["git", "-C", os.path.dirname(os.path.dirname(os.path.dirname(cleverly.__file__))), "status", "--porcelain", "src"], capture_output=True, text=True).stdout.strip()))
if __name__ == '__main__':
    run(500, 3, 1, 4, 8)
    for i in map(int, sys.argv[1:]):
        n, T, J, p, U, rec = PEAKS[i]
        mode = dict(targeting=os.environ.get("TARGETING", "one_step"), iterate=os.environ.get("ITERATE", "best"), n_folds=int(os.environ.get("N_FOLDS", "1")))
        peak, el = run(n, T, J, p, U, **mode)
        print(json.dumps(dict(**mode, **SENTINEL, i=i, n=n, T=T, J=J, p=p, U=U, recorded=rec, peak_mb=round(peak, 1), wall=round(el, 2))), flush=True)

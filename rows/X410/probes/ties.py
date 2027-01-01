"""Paired randomized designs. Only the reach is changed in memory."""
import math
import time
import warnings
import numpy as np
import pandas as pd
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.interventions import Stochastic
import sys
import cleverly.inference.node_variance as nv
from tests.discrete_law_longitudinal import CellMeans

base = nv.cell_reach
mixed = "--mix" in sys.argv

def coin(history):
    return np.full((len(history),2), .5)

class Coin(CellMeans):
    def predict(self, X):
        return np.full(len(X), .5)

def membership(units, order, mass, coefficient, *, alpha, n):
    old = base(units, order, mass, coefficient, alpha=alpha, n=n)
    outside = (mass > 0) & (coefficient == 0)
    return max(old, math.fsum(mass[outside])/n)

def draw(n, size, visits, p, j):
    rng = np.random.default_rng([10410771, n, size, visits, int(1000*p)+1, j+1])
    ids = np.arange(n)//size
    w = rng.integers(2, size=n//size)[ids]
    d = pd.DataFrame(dict(W=w, unit=ids, wt=1.))
    alive = np.ones(n, bool)
    for t in range(1, visits+1):
        a = rng.integers(2, size=n)
        h = np.where(a == 1, p, .15) if t == visits else .15+.1*w
        event = rng.random(n) < h
        d[f"A{t}"] = np.where(alive, a, np.nan)
        d[f"Y{t}"] = (~alive | event).astype(float)
        alive &= ~event
    return d

def fit(d, size, visits, method):
    nv.cell_reach = method
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ts = range(1, visits+1)
            plan = DynamicRegimen("a", (Stochastic(coin, "draw", density_kind="known"),)) if mixed else 1
            r = LTMLE({"a":plan,"b":0}, reference="b", horizons=[visits],
                      n_folds=1, random_state=10410773, simultaneous=False,
                      survival_model="hazard", treatment_learner=Coin(),
                      outcome_learner=CellMeans()).fit(
                d, outcome=[f"Y{t}" for t in ts], treatment=[f"A{t}" for t in ts],
                baseline=["W"], weights="wt", id="unit" if size>1 else None)
            return r[f"risk_regimen[a @ t={visits}]"]
    finally:
        nv.cell_reach = base

def run(reps):
    start = time.process_time()
    print("visits hazard size n pairs valid changed median max CPU_s", flush=True)
    for visits,p in ((1,.1),(1,0.),(2,.1),(2,.005),(2,0.),(3,.005)):
        if mixed and (visits != 1 or p != 0):
            continue
        for size in (1,4):
            for n in (240,600,1200):
                ratios = []
                changed = 0
                for j in range(reps):
                    d = draw(n,size,visits,p,j)
                    a,b = [fit(d,size,visits,f) for f in (base,membership)]
                    assert abs(a.psi-b.psi)<1e-12
                    assert a.inference == b.inference
                    if a.psi in (0.,1.):
                        continue
                    if not (0 < a.std_error and np.isfinite([*a.ci,*b.ci]).all()):
                        continue
                    changed += int(max(abs(x-y) for x,y in zip(a.ci,b.ci))>1e-10)
                    ratios.append(b.std_error/a.std_error)
                print(visits,p,size,n,reps,len(ratios),changed,
                      round(np.median(ratios),4) if ratios else "-",
                      round(max(ratios),4) if ratios else "-",
                      round(time.process_time()-start,3),flush=True)

if __name__ == "__main__":
    run(24)

"""Run once per source tree with the same start and stop, redirect stdout to CSV."""
import sys
import warnings
from itertools import product
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.stats import binomtest
from cleverly.interventions import Incremental, Stochastic
from cleverly.learners import GLM
from cleverly.longitudinal import DynamicRegimen, ParametricGFormula

seed, n = 76402183, 720
def outcome(w, a, l, b):
    return expit(-1.6 + .2*w + .75*a + .8*l + 1.15*b)

def mean(plan):
    total = 0.
    for w, a, l, b in product(range(2), repeat=4):
        pa, pb = {"q": (.5, .5 if l else .2), "other": (.25, .25),
                  "always": (1., 1.)}[plan]
        pl = .25 + .5*a
        mass = .5*(pa if a else 1-pa)*(pl if l else 1-pl)*(pb if b else 1-pb)
        total += mass*outcome(w, a, l, b)
    return total

def quarter(h):
    return np.tile([.75, .25], (len(h), 1))

p = Stochastic(quarter, "quarter", density_kind="known")
plans = {k: DynamicRegimen(k, v) for k, v in {
    "q": (Incremental(2.), Incremental(.5)), "other": (p, p), "always": (1, 1)
}.items()}

def run(i, size):
    rng = np.random.default_rng([seed, size, i])
    w = rng.binomial(1, .5, n)
    a = rng.binomial(1, 1/3, n)
    l = rng.binomial(1, .25 + .5*a)
    b = rng.binomial(1, (1+l)/3)
    group = np.arange(n)//size
    y = (rng.random(n//size)[group] < outcome(w, a, l, b)).astype(int)
    d = pd.DataFrame(dict(W=w, A=a, L=l, B=b, Y=y, group=group))
    r = ParametricGFormula(plans, reference="q", n_draws=12, simultaneous=False,
        treatment_learner=GLM(), random_state=seed+10000*size+i).fit(
        d, outcome="Y", baseline=["W"], treatment=["A","B"],
        time_varying=[[],["L"]], id="group" if size>1 else None)
    for name in ("other", "always"):
        x = r[f"ate_regimen[{name} vs q]"]
        assert x.supplies_inference and np.isfinite([x.psi, x.std_error, *x.ci]).all()
        print(size,i,name,x.psi,x.std_error,*x.ci,sep=",",flush=True)

def compare(paths):
    keys = ["size","i","plan"]
    a,b = [pd.read_csv(path,float_precision="round_trip").set_index(keys).sort_index()
           for path in paths]
    assert a.index.is_unique and a.index.equals(b.index) and len(a)==1600
    assert a.psi.to_numpy().tobytes()==b.psi.to_numpy().tobytes()
    for label,frame in zip(("BASE","repair"),(a,b)):
        for (size,name),g in frame.groupby(level=["size","plan"]):
            truth = mean(name)-mean("q")
            m = len(g)
            assert m==400
            hits = int(((g.lo<=truth)&(truth<=g.hi)).sum())
            c = hits/m
            print(label,size,name,truth,hits,c,(c*(1-c)/m)**.5,g.se.mean(),
                  g.psi.std(),g.psi.mean()-truth,binomtest(hits,m,.95,alternative="less").pvalue)

if sys.argv[1]=="compare":
    compare(sys.argv[2:])
else:
    warnings.simplefilter("ignore")
    print("size,i,plan,psi,se,lo,hi")
    for i in range(*map(int,sys.argv[1:])):
        for size in (1,4):
            run(i,size)

"""Compare the two counts to rev 3. Run from the workspace root."""
from pathlib import Path
import runpy
import sys
import timeit

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
import cleverly
from cleverly.estimators import TMLE
from cleverly.inference import thin_data as t
from cleverly.inference.influence import bound_hides

sys.stdout.reconfigure(newline="\n")
assert Path(cleverly.__file__).resolve() == Path("tmle/src/cleverly/__init__.py").resolve()
print("import verified in tmle")
ref = runpy.run_path(str(Path(__file__).resolve().parents[1]/"rev3/simple.py"))
rng = np.random.default_rng(754201891)
differences = []
for rep in range(500):
    n = int(rng.integers(50, 500))
    clusters = rng.integers(0, 20, n)
    curve = rng.normal(size=n)
    nse = np.linalg.norm(np.bincount(clusters, weights=curve))
    weights = rng.choice([.5, 1., 2.], n)
    visits = []
    eligible = np.ones(n, bool)
    raw = np.ones(n)
    for j in range(1+rep%4):
        g = rng.choice([.01, .1, .3, .5, .7, .99], n) if rep%2 else rng.uniform(.001,.999,n)
        prior = np.maximum(raw,.05)
        raw *= g
        c = weights/np.maximum(raw,.05)
        if not eligible.any():
            break
        visits.append((c[eligible],g[eligible],(weights/prior)[eligible]))
        eligible &= rng.random(n) < g
    rho = other = 1.
    for c,g,h in reversed(visits):
        actual = np.array([t.half_weight_followers(c,g), t.one_follower_shift(c,g,h,1.,nse,rho)])
        wanted = np.array([ref["half"](c,g),ref["unit"](c,g,h,1.,nse,other)])
        differences.append([*(abs(actual-wanted)), *(actual!=wanted),
                            (actual[0]<12)!=(wanted[0]<12), (actual[1]>1)!=(wanted[1]>1)])
        rho = t.stay_chance(h,g,rho)
        other *= h.sum()/(h/g).sum()
d = np.array(differences)
print("visits",len(d),"maximum absolute errors",d[:,:2].max(axis=0))
print("different floats then different decisions",d[:,2:].sum(axis=0))
assert not d[:,4:].any()
print("unchanged bound_hides(.96,.65)",bound_hides(.96,.65),
      "over",.65>.65,"at least",.65>=.65)

n = 10000
x = np.arange(n)
a = x%2
y = (x//2)%2
frame = pd.DataFrame(dict(A=a,Y=y,X=x%7))
model = TMLE(cross_fit=False,simultaneous=False,outcome_learner=DummyClassifier(strategy="prior"))
fit = model.fit(frame,outcome="Y",treatment="A",covariates=["X"],treatment_probabilities=np.full(n,.5)).single()
def target():
    return model.retarget(fit.data,fit.nuisance,estimands=["ate"])
target()
h = np.ones(n)
g = np.full(n,.5)
q = np.full(n,.5)
def count():
    for arm in (0,1):
        c = h/g
        t.half_weight_followers(c,g)
        t.one_follower_shift(c,g,h,1.,70.)
        t.limit_bias(h,g,g,q,1.,.007)
        t.rarer_events(y[a==arm])
seconds = timeit.timeit(target,number=20)/20
added = timeit.timeit(count,number=200)/200
print("10k learner-free retarget seconds",seconds,"two-arm count seconds",added,"percent",100*added/seconds)

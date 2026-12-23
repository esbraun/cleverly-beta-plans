"""EFA-003 replay: same rows and reference meaning, only the spelling of the arms changes."""
import warnings, sys
import numpy as np, pandas as pd, cleverly as cl
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")
def run(name, a, y, x, h, w, enc, target, ref, **kw):
    f = pd.DataFrame(dict(x=x, h=h, w=w, a=np.array([enc[i] for i in a]), y=y))
    d = cl.PointTreatment(outcome='y', treatment='a', adjustment=('x',), **kw)
    try:
        r = cl.CausalStudy(f, design=d).identify(target(reference=enc[ref])).estimate(
            outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
            cross_fit=False, random_state=669)
        for k, e in r.estimates.items():
            ec = e.effective_clusters
            print(f"{name:34s} {str(enc):22s} {k:22s} psi={e.psi:.6f} se={e.std_error:.6f} ci=({e.ci[0]:.6f},{e.ci[1]:.6f}) K={ec} {e.support.label} {e.inference}")
    except Exception as ex:
        print(f"{name:34s} {str(enc):22s} {type(ex).__name__}: {str(ex)[:140]}")
g = np.random.default_rng(669); n = 4000
x = g.normal(size=n); h = np.arange(n) % 80; w = 1 + abs(x)
a = g.binomial(1, np.where(h < 10, .93, .2)); y = g.binomial(1, 1/(1+np.exp(-.9*x-.5*a)))
two = [(0,1),(10,20),("0","1"),("no","yes"),(-1,0)]
for t in (cl.ATE, cl.ATT, cl.ATC):
    for kw in ({}, {'cluster':'h'}, {'cluster':'h','weights':'w'}):
        for enc in two: run(f"{t.__name__} {sorted(kw)}", a, y, x, h, w, enc, t, 0, **kw)
print("--- reference is the upper arm")
for t in (cl.ATE, cl.ATT, cl.ATC):
    for enc in two: run(f"{t.__name__} ref=upper", a, y, x, h, w, enc, t, 1, cluster='h')
print("--- three arms")
p = np.where((h < 10)[:,None], [.1,.1,.8], [.4,.4,.2]); a3 = (g.random(n)[:,None] > p.cumsum(1)).sum(1)
y3 = g.binomial(1, 1/(1+np.exp(-.9*x-.5*a3)))
for t in (cl.ATE, cl.ATT, cl.ATC):
    for ref in (0,1,2):
        for enc in [(0,1,2),(10,20,30),("a","b","c"),(-1,0,1),(0,.5,1.)]:
            run(f"{t.__name__} 3arm ref={ref}", a3, y3, x, h, w, enc, t, ref, cluster='h')

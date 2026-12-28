"""Paired fits of the report's findings; run in each worktree: python fits.py <tag>"""
import sys, warnings
from types import SimpleNamespace as NS
import numpy as np, pandas as pd
sys.path.insert(0, ".")
import cleverly, importlib
try:
    import cleverly._model_scope
except ImportError:  # the merge base: give the test module names it can import
    import types, cleverly.estimators._estimand_kinds as K
    m = types.ModuleType("cleverly._model_scope"); sys.modules[m.__name__] = m; cleverly._model_scope = m
    K.PointModelScope = K.point_model_scope = types.SimpleNamespace(unread=lambda: None)
from tests.unit.test_estimand_floors import TestThePointModelScope as T, _model
from cleverly._summary import vocabulary as v
from cleverly._summary._estimates import plain_status_reason as plain
t = T(); t.CLUSTERS = 32; d = t.frame()
cov = ("W", "V", "S")
def short(r): return {k: (x[0], x[2]) for k, x in t.reads(r).items()}
def psi(r): return np.array([(e.psi, e.plugin_std_error) for e in r.estimates.values()])
def cond(r):
    z = r.nuisance.msm.design.reshape(-1, 4); return np.linalg.cond(z.T @ z)
print("== B1")
for c in (0., 1.):
    f = lambda b: t.fit(_model(lambda a, w: (1, a, w.W if a else c + b*w.S, w.V)), d, covariates=cov)
    r, r0 = f(1e-10), f(0.)
    print(c, f"{cond(r):.3g}", short(r), "without site part", short(r0), "max move", np.abs(psi(r)-psi(r0)).max())
print("== B2")
f = lambda b: t.fit(_model(lambda a, w: (1, a, w.W+b*a*w.S, a*(w.W+b*a*w.S))), d, covariates=cov)
r0 = f(0.)
for b in (.1, 1e-6, 1e-10, 1e-12, 0.):
    r = f(b); print(b, short(r), "max move from b=0", np.abs(psi(r)-psi(r0)).max())
print("== M1")
w2 = d.assign(W=np.tile([-1., 1.], 640))
for c in (1., 1.1):
    r = t.fit(_model(lambda a, w: (1, a, w.W if a else c+2**-25*w.W, w.V)), w2); print(c, short(r))
print("== M2")
for x in (1., 1e9):
    z = np.exp(np.random.default_rng(3).normal(size=len(d))); z[0] = x
    r = t.fit("difference", d.assign(V=z, wt=(d.index > 0)*1.), roles={"weights": "wt"}); print(x, short(r))
print("== M3")
for n in (8, 10, 40):
    r = t.fit(_model(weights=t.by_row), d.groupby("id").head(n))
    txt = [" ".join(s.split()) for s in (r.summary().as_text(), r.summary().as_html())]
    print(n, "summary rows/arm", [(v.SPARSE_ROWS in s, v.SPARSE_ARM_PROJECTION in s) for s in txt])
    rt = r.estimator.retarget(r.data, r.nuisance, estimands=("msm",))[0]
    for lab, es in (("fit", r.estimates), ("retarget", rt)):
        for i, e in es.items():
            if e.inference == "influence_curve": print("  ", lab, i, "influence_curve"); continue
            p = plain(e)
            print("  ", lab, i, e.inference, "deciding", len(e.deciding), "both in reason", ("inverse-propensity weights" in e.support.reason, "Few rows decide" in e.support.reason), "|", p[:75])
print("== m1")
s = np.where(d.id < 24, np.tile([-1., 1.], 640), 0.)
print(short(t.fit("difference", d.assign(V=s))))

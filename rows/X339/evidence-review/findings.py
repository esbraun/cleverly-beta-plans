"""Reproduce the deterministic findings on real fits: python findings.py

Needs the plan's evidence/hard.py on PYTHONPATH and cleverly at 45645f68 (or the prototype).
Prints, per case and coefficient, the status, the floor and the support label of the fit, and what checks B, C and D read.
"""
import types, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy.special import expit
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.msm import MSM
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.longitudinal import _estimand_kinds as L
S = types.SimpleNamespace

def data(seed, J=32, m=40):
    g = np.random.default_rng([3390, seed]); n = J * m; c = np.repeat(np.arange(J), m)
    W = g.normal(size=n); site = np.where(np.arange(J) % 2, 1., -1.)[c]
    A = (g.random(n) < expit(.4 * W)).astype(int); u = g.normal(scale=.3, size=J)[c]
    Y = (g.random(n) < expit(-.4 + .4 * W + .5 * A + u)).astype(int)
    return pd.DataFrame(dict(Y=Y, A=A, W=W, S=site, id=c, k6=((c < 6) & (g.random(n) < .5)) * 1., Z=g.normal(size=J)[c]))

def show(name, d, design, terms, weights=None, link="logit", **kw):
    extra = {} if weights is None else dict(weights=weights, weights_kind="known")
    covariates = ["W", "S", "k6", "Z"]
    try:
        f = TMLE(outcome_learner=GLM(), treatment_learner=GLM(), estimands=None, cross_fit=False, simultaneous=False,
             random_state=1, msm=MSM(design=design, terms=terms, design_kind="known", link=link, **extra)).fit(
             d, outcome="Y", treatment="A", covariates=covariates, id="id", **kw).single()
    except Exception as e:
        print(f"{name:34s} REFUSED {type(e).__name__}: {str(e)[:90]}"); return None
    m = f.nuisance.msm; ns = S(weights=np.ones(len(d)), cluster=d.id.to_numpy()); mod = S(design=np.asarray(m.design), weights=np.asarray(m.weights))
    w = mod.weights
    print(f"{name:34s} B {np.allclose(w, w.flat[0], rtol=1e-12, atol=0)} exact {np.ptp(w) == 0}  C {L._between_cluster_term(mod.design, ns)}  D", np.round(L._cluster_shares(mod, ns), 6))
    for k, e in f.estimates.items():
        print(f"    {k:14s} {e.inference:28s} floor {f.estimand_floors[k]} {f.estimand_floor_reasons.get(k)}  {e.support.label} psi {e.psi:.4g} se {e.std_error:.4g}")
    return f

def four(v): return lambda a, w: np.column_stack([np.ones(len(w["W"])), np.full(len(w["W"]), float(a)), v(a, w), float(a) * v(a, w)])
def arr(w, k): return np.asarray(w[k], float)
T = ("1", "a", "V", "aV")
if __name__ == "__main__":
    d = data(1)
    show("ordinary", d, four(lambda a, w: arr(w, "W")), T)
    for b in (1, 1e-2, 1e-3, 1e-4, 5e-5, 3e-5, 1e-5):
        show(f"B1 (1,a,W,W+bS) b={b}", d, lambda a, w, b=b: np.column_stack([np.ones(len(w["W"])), np.full(len(w["W"]), float(a)), arr(w, "W"), arr(w, "W") + b * arr(w, "S")]), ("1", "a", "W", "W2"))
    show("B3 weights 1+5e-13 a", d, four(lambda a, w: arr(w, "W")), T, weights=lambda a, w: np.ones(len(w["W"])) * (1 + float(a) * 5e-13))
    show("B3 weights .1+.2 against .3", d, four(lambda a, w: arr(w, "W")), T, weights=lambda a, w: np.full(len(w["W"]), .1 + .2 if a else .3))
    d["V1"] = d.S + .01 * (d.id == 0) * d.W
    d["W"], keep = d.V1, d.W; show("M1 balanced S, noise in 1 cluster", d, four(lambda a, w: arr(w, "W")), T)
    d["W"] = d.S + .01 * keep; show("M1 balanced S, 1% noise by row", d, four(lambda a, w: arr(w, "W")), T)
    d["W"] = keep
    show("M2 U=W+.1aS", d, four(lambda a, w: arr(w, "W") + .1 * float(a) * arr(w, "S")), T)
    show("M3 indicator in 6", d, four(lambda a, w: arr(w, "k6")), T)
    show("M3 site-only normal", d, four(lambda a, w: arr(w, "Z")), T)

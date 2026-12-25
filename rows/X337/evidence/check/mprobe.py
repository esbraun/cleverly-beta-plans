"""Probes for M2, M3, M4 and the frequency-weighted bootstrap.  usage: mprobe.py ROOT PART"""
import os, sys, warnings, inspect
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
root, part = sys.argv[1:]; sys.path.insert(0, root); warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.utils import bounds as B
from cleverly.fluctuation import iterative as I
expit = lambda x: 1 / (1 + np.exp(-x))
def r_of(y, w=None, freq=False):
    w = np.ones(len(y)) if w is None else np.asarray(w, float); s = (w * y).sum()
    E = s * s / ((w * y * y).sum() if freq else ((w * y) ** 2).sum())
    return s / w.sum() / (np.sqrt(E) * max(1, np.log(E))), E

if part == "m2":  # the same sample under wider and wider declared ranges, pair of the rule
    from cleverly.fluctuation.submodel import Submodel
    r = np.random.default_rng(0); n = 5000
    w = np.clip(r.normal(size=n), -3, 3); A = (r.random(n) < expit(w)) * 1.0
    m = np.c_[np.exp(6.5 + 1.2 * w), np.exp(6.9 + 1.2 * w)]; Y = m[np.arange(n), A.astype(int)] * r.gamma(2, .5, n)
    H = np.c_[(1 - A) / .5, A / .5]; arms = {0.: np.tile([2., 0], (n, 1)), 1.: np.tile([0, 2.], (n, 1))}
    tiny = 1e-14 * np.ones(n)
    print("logit guard: a prediction of 1e-14 becomes", float(B.expit(B.logit(tiny))[0]))
    for rng in (1e6, 1e8, 1e10, 1e11, 1e12, 1e13, 1e15):
        y = Y / rng; q = m / rng; lo = min(r_of(y[A == a])[0] for a in (0, 1))
        old = I.shrink_probabilities; I.shrink_probabilities = lambda p, a: np.clip(p, lo, .9995)
        f = I.solve_fluctuation(y, I.InitialFit(q[np.arange(n), A.astype(int)], {0.: q[:, 0], 1.: q[:, 1]}), Submodel(observed=H, arms=arms, names=("e0", "e1"), group="mean"), np.ones(n), warn=False)
        I.shrink_probabilities = old
        print(f"range {rng:.0e}: rule {lo:.2e}, estimates {rng*f.targeted.arms[0.].mean():.6f} {rng*f.targeted.arms[1.].mean():.6f}, converged {f.converged}")

if part == "m3":  # the selector's own copy of the clip, when only the solver takes the pair
    from cleverly.estimators import CTMLE
    from cleverly.estimators import ctmle as C
    r = np.random.default_rng(1); n = 20000
    W = r.normal(size=(n, 3)); A = (r.random(n) < expit(1.2 * W[:, 0] + .5 * W[:, 1])) * 1
    Y = r.binomial(1, expit(-8.2 + 1.5 * W[:, 0] + .5 * A)); print("events by arm", Y[A == 0].sum(), Y[A == 1].sum())
    d = pd.DataFrame(W, columns=list("abc")).assign(A=A, Y=Y)
    low = min(r_of(Y[A == a].astype(float))[0] for a in (0, 1)); print("rule floor", low)
    shr = B.shrink_probabilities
    def go(solver, apply):
        I.shrink_probabilities = lambda p, a: np.clip(p, solver if DEPTH[0] else apply, .9995)
        return CTMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=2000), treatment_learner=LogisticRegression(C=1e6), n_folds=1, cross_fit=False, random_state=0, estimands=["ey0", "ey1", "ate"]).fit(d, outcome="Y", treatment="A", covariates=list("abc")).single()
    import cleverly.estimators.targeting as T; DEPTH = [0]; s0 = T.solve_fluctuation
    def s(*a, **k):
        DEPTH[0] += 1
        try: return s0(*a, **k)
        finally: DEPTH[0] -= 1
    T.solve_fluctuation = s
    for name, a, b in (("today", 5e-4, 5e-4), ("pair in the solve only", low, 5e-4), ("pair in both", low, low)):
        res = go(a, b); print(name, {k: (round(res[k].psi, 7), round(res[k].plugin_std_error, 7)) for k in ("ey0", "ey1", "ate") })

if part == "m4":  # an explicit .995 with the mechanism margin moved to .0005
    from cleverly.longitudinal import drift as D
    sys.argv = ["x"]; from tests.unit import test_survival_drtmle as T
    r = np.random.default_rng(5); n = 2000
    f = T.sample_frame(n, 5); f["A"] = np.where(r.random(n) < expit(2.6 * f.W1), "a1", "a0") if f["A"].dtype == object else (r.random(n) < expit(2.6 * f.W1)).astype(int)
    f["event"] = (r.random(n) < .3).astype(int); data = T.container(f)
    def show(tag, **k):
        res = T.fit(data, **k); print(tag, {a: (round(float(e.psi), 5), round(float(e.std_error), 5)) for a, e in list(res.estimates.items())[:3]})
    show("alpha .9995", g_bounds=(1e-3, 1.0)); show("alpha .995, as today", alpha=.995, g_bounds=(1e-3, 1.0))
    src = inspect.getsource(D.paper_view).replace("shrink = 1.0 - alpha", "shrink = 0.0005"); exec(compile(src, "d", "exec"), D.__dict__)
    src = inspect.getsource(D.fluctuate_once).replace("eps[0] * covariates.h_a, -clip, clip", "eps[0] * covariates.h_a, -7.6004, 7.6004").replace("eps[1] * covariates.h_r[:, m], -clip, clip", "eps[1] * covariates.h_r[:, m], -7.6004, 7.6004"); exec(compile(src, "d", "exec"), D.__dict__)
    show("alpha .995, mechanism at .0005", alpha=.995, g_bounds=(1e-3, 1.0))

if part == "freq":  # E of a resample: counts as frequencies, as weights, and the materialized rows
    r = np.random.default_rng(0)
    for n, p in ((20000, .001), (20000, .01), (50000, .3)):
        y = (r.random(n) < p) * 1.0; idx = r.integers(0, n, n); c = np.bincount(idx, minlength=n)
        a, b, m = r_of(y, c), r_of(y, c, True), r_of(y[idx])
        print(f"n {n} risk {p}: materialized r {m[0]:.3e} E {m[1]:.0f}; counts as weights r {a[0]:.3e} E {a[1]:.0f} (ratio {a[0]/m[0]:.2f}); as frequencies r {b[0]:.3e}")

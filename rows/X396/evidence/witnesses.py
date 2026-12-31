"""Numerical witnesses for the static route, contrasts, price and bands on main."""
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.inference import implied_correlation
from cleverly.inference.multiplier import simultaneous_bands

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "probes"))
from reproduce import TMLE, Static, Rule, ai, fit, contrast
from trial import addition, draws, oracle


def static():
    rng = np.random.default_rng([78, 0])
    x, z = rng.normal(size=(1000, 2)).T
    a = rng.binomial(1, .5, 1000)
    y = rng.binomial(1, 1/(1+np.exp(-(-2+3*x+1.5*z))))
    f = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
             cross_fit=True, n_folds=5, repeats=3, simultaneous=False, random_state=0).fit(
                 pd.DataFrame(dict(A=a, Y=y, X1=x, X2=z)), outcome="Y",
                 treatment="A", covariates=["X1", "X2"]).single()
    e = f.estimates["ate"]
    for r in f.repeats:
        p = r.estimates["ate"]
        rho = implied_correlation(p._default_variance(), *map(p._arm_variance, p._difference_arms()))
        print("static split", rho, p._added)
        assert rho > .3 and p._mover_arms() is None and p._added == 0
    print(e.support.label, e.ci, replace(e, skew_interval=True).ci)


def custom(n):
    draws.clear()
    f, _ = ai(4, n, interventions=[
        Static(0, name="never"),
        Rule(lambda w: np.asarray(w["S"]).astype(int), name="d", rule_kind="known"),
        Rule(lambda w: (np.asarray(w["S"])*(np.asarray(w["X"])>0)).astype(int),
             name="h", rule_kind="known")])
    def difference(prefix):
        keys = [k for k in f.estimates if k.startswith(prefix)]
        return f.contrast(lambda v: v[0]-v[1], keys[-2:])
    a, b = difference("ate"), difference("ey")
    print(n, "splits, points and main SE", a.psi, b.psi, a.std_error, b.std_error)
    assert np.isclose(a.psi, b.psi, atol=1e-12, rtol=0)
    for j, k in [(1,0), (2,0), (1,2)]:
        ts = [addition(d, one=j, zero=k) for d in draws]
        print(j, "-", k, "T", ts)
        if n == 1 and k == 2:
            print("direct SE", np.sqrt(b.std_error**2+ts[0]))


def median(i, law):
    f, _ = fit(i, law)
    k, e = contrast(f)
    parts = [r.estimates[k] for r in f.repeats]
    v = np.median([p.variance+p._added+(p.psi-e.psi)**2 for p in parts])
    z = replace(e, variance=v, skew_interval=True)
    if law == "long":
        bench = 3.92*np.sqrt(oracle(law,.1))
        print(i, "length ratio, main and repair / benchmark, repair / first",
              np.ptp(z.ci)/np.ptp(e.ci), np.ptp(e.ci)/bench,
              np.ptp(z.ci)/bench, np.ptp(z.ci)/np.ptp(parts[0].ci))
    else:
        other = next(v for n, v in f.estimates.items() if n != k)
        for x in (e, z):
            band = simultaneous_bands({k:x, other.name:other}, random_state=1)
            print(k, other.name, x.std_error, band.critical_value)


static()
custom(1)
custom(5)
median(5, "point")
median(2, "long")
median(24, "long")

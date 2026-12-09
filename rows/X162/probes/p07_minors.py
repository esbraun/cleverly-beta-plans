"""X162 p07: small checks behind the minor findings and the refusal table (C3, C4, P18, P20).

Run from the cleverly-tmle root: ``python -I <plans>/rows/X162/probes/p07_minors.py``.
"""
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import (ATE, CausalStudy, ControlledDirectEffect, IncrementalMediation,
                      InterventionalMediation, MediatedTreatment, PointTreatment)
from cleverly.interventions import Incremental

warnings.simplefilter("ignore")
rng = np.random.default_rng(0)
n = 1500
w1, w2 = rng.normal(size=n), rng.normal(size=n)
a = rng.binomial(1, expit(0.4 * w1))
z = rng.binomial(1, expit(-0.4 + a))
m = 0.5 * a + 0.6 * z + rng.normal(size=n)
y = rng.binomial(1, expit(-0.8 + 0.5 * a + 0.5 * m))
f = pd.DataFrame(dict(W1=w1, W2=w2, A=a, Z=z, M=m, Y=y))
D = MediatedTreatment(outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2"),
                      intermediate_confounder="Z")
L = dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
         intermediate_learner=LogisticRegression(), pseudo_learner=LinearRegression(),
         random_state=0)


def tryit(tag, fn):
    try:
        out = fn()
        print(f"OK   {tag}: {out}")
    except Exception as exc:
        print(f"ERR  {tag}: {type(exc).__name__}({getattr(exc, 'reason', None)}): {str(exc)[:220]}")


P = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))
tryit("point TMLE all-zero outcome", lambda: CausalStudy(f.assign(Y=0), design=P).estimate(
    ATE(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression()))
tryit("mediation all-zero outcome", lambda: CausalStudy(f.assign(Y=0), design=D).estimate(
    InterventionalMediation(), **L))
tryit("point no adjustment", lambda: CausalStudy(f, design=PointTreatment(
    outcome="Y", treatment="A")).identify(ATE()))
tryit("mediation no adjustment", lambda: CausalStudy(f, design=MediatedTreatment(
    outcome="Y", treatment="A", mediators=("M",))).identify(InterventionalMediation()))
tryit("mediation estimand on PointTreatment", lambda: CausalStudy(f, design=P).identify(
    InterventionalMediation()))
tryit("ATE on MediatedTreatment", lambda: CausalStudy(f, design=D).identify(ATE()))
tryit("CDE on MediatedTreatment", lambda: CausalStudy(f, design=D).identify(
    ControlledDirectEffect(intermediate="Z")))
tryit("incremental 3 arms", lambda: CausalStudy(f.assign(A=np.arange(n) % 3), design=D).identify(
    IncrementalMediation([Incremental(2.0)])))
s = CausalStudy(f, design=D)
r1 = s.estimate(InterventionalMediation(), **dict(L, g_bounds=0.001))
r2 = s.estimate(InterventionalMediation(), **dict(L, g_bounds=(0.001, 0.6)))
print("g_bounds 0.001 vs (0.001, 0.6): identical =",
      all(r1[k].psi == r2[k].psi for k in r1), "max g:", float(r2.nuisance.oof.g.max()),
      "max h:", float(r2.nuisance.oof.h.max()))
inc = s.estimate(IncrementalMediation([Incremental(2.0)]), **dict(L, g_bounds=0.05))
print("incremental g_bounds=0.05 reason:", inc["de_ipsi[odds x2]"].support.reason[-330:])
print("incremental settings:", [sec for sec in str(inc.summary(detail="full")).split("Settings")[1:]][0][:300])


class G(LogisticRegression):
    pass


class Q(LogisticRegression):
    pass


class H(LogisticRegression):
    pass


class R(LogisticRegression):
    pass


r = s.estimate(InterventionalMediation(), **dict(L, treatment_learner=G(), intermediate_learner=Q(),
                                                  mediated_treatment_learner=H(),
                                                  mediated_intermediate_learner=R()))
m0 = r.nuisance.models[0]
print("declared roles:", type(m0.g).__name__, type(m0.h).__name__, type(m0.q).__name__,
      type(m0.r).__name__)
r = s.estimate(InterventionalMediation(), **dict(L, treatment_learner=G(), intermediate_learner=Q()))
m0 = r.nuisance.models[0]
print("None reuses:", type(m0.h).__name__, type(m0.r).__name__)

# A treatment level absent from some training folds: 5 treated rows, 10 folds (C3).
few = f.copy()
few["A"] = 0
few.loc[few.index[:5], "A"] = 1
tryit("5 treated rows, 10 folds", lambda: {k: round(v.psi, 4) for k, v in CausalStudy(
    few, design=D).estimate(InterventionalMediation(), **L).items()})
tryit("all-one outcome", lambda: CausalStudy(f.assign(Y=1), design=D).estimate(
    InterventionalMediation(), **L))
tryit("integer treatment column label", lambda: MediatedTreatment(
    outcome="Y", treatment=3, mediators=("M",), adjustment=("W1",)))

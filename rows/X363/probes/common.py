import copy, os, sys, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
import cleverly as cl
from cleverly._support import FLOOR_OPENING
from cleverly.longitudinal import estimator as m
from tests.studies.support_cases import CASES, study_fit
def case(row=None, slug=None):
    return study_fit(next(c for c in CASES if (c.row == row if row else c.slug == slug)))
def few(x): return FLOOR_OPENING in str(x.support.reason)
def labels(r): return {n: (x.support.label, few(x)) for n, x in r.estimates.items()}
def fit(e, d, k, **kw):
    e = copy.copy(e)
    for a, b in kw.items(): setattr(e, a, b)
    return e.fit(d, **k)
def flags(r):
    return [(z.regimen, z.cause, z.horizon, z.time if hasattr(z,'time') else None, round(z.outcome_floor.events,1))
            for z in r.diagnostics.score_equations().rows if z.outcome_floor and z.outcome_floor.few_events]
def comps(r):
    return {(n, j.name): (j.support.label, few(j), r.estimates[j.name].support.label if j.name in r.estimates else None)
            for n, x in r.estimates.items() for j in x.components or ()}
def sparse_iso(arm):
    b, f, g = case("G31.isotonic"); f = f.copy()
    ix = f.query(f"A1=={arm} and A2=={arm} and Y2==1").index
    f.loc[ix[5:], "Y2"] = 0
    return b, f, g

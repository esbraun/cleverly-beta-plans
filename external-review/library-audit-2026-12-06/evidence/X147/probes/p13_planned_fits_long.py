"""planned_fits against counted fits on longitudinal and time-to-event designs, every available method."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np
import _count
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as cv
from cleverly import CausalStudy, LongitudinalTreatment, TimeToEvent, RegimeContrast, RegimeMean
from cleverly.datasets import make_longitudinal, make_point_survival
from cleverly.interventions import Incremental
frame, _ = make_longitudinal(n=400, seed=11)
lt = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
sframe, _ = make_point_survival(n=400, seed=4, n_times=4)
tte = CausalStudy(sframe, design=TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4)))
L = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=500), censoring_learner=LogisticRegression(max_iter=500), random_state=0)
cases = [
  ("long", lt, RegimeContrast({"always": 1, "never": 0}, reference="never")),
  ("long", lt, RegimeMean({"always": 1})),
  ("long", lt, cv.IncrementalMean([Incremental(2.0)])),
  ("tte", tte, RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(2, 4))),
]
for dn, study, est in cases:
    try:
        eff = study.identify(est)
        methods = [m.name for m in eff.available_methods() if m.available]
    except Exception as e:
        print(dn, type(est).__name__, "identify", type(e).__name__, str(e)[:200]); continue
    for m in methods:
        for cf in (True, False):
            kw = dict(L, cross_fit=cf)
            try:
                plan = eff.planned_fits(m, **kw)
            except Exception as e:
                print(dn, type(est).__name__, m, cf, "| planned_fits", type(e).__name__, str(e)[:160]); continue
            _count.reset()
            try:
                eff.estimate(m, **kw)
            except Exception as e:
                print(dn, type(est).__name__, m, cf, "| estimate", type(e).__name__, str(e)[:160], "[plan", plan.total_candidate_fits, "]"); continue
            got = _count.total()
            ok = got == plan.total_candidate_fits if plan.exact else plan.min_fits <= got <= plan.total_candidate_fits
            print(dn, type(est).__name__, m, "cf" if cf else "in", "|", "OK" if ok else "MISMATCH", "planned", plan.total_candidate_fits, "exact" if plan.exact else f"upper(min {plan.min_fits})", "counted", got, dict(_count.COUNTS))

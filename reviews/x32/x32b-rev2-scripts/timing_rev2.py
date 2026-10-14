"""Single-thread fit times (rev 1 timing.py plus n = 12,000 SDR and n = 16,000 IPSI). One fit of every cell."""
import sys, inspect, warnings, time
sys.path.insert(0, "/home/claude/cleverly-tmle")
import numpy as np
import cleverly.longitudinal.estimator as est
est.refuse_repeated_outcome = lambda *a, **k: None
for fn in (est._run_sdr, est._run_ipsi):
    exec(compile(inspect.getsource(fn).replace("data.is_survival", "data.reports_curve"), "p", "exec"), est.__dict__)
from cleverly.longitudinal import SDR, IPSI
from cleverly.interventions import Incremental
from cleverly.datasets import make_longitudinal_repeated
from tests.studies.ltmle_repeated_properties import CellMeansBackoff, regimens
import tests.studies.ltmle_repeated_properties as PR
from tests.studies.canonical_ltmle_repeated import COLUMNS, G_BOUNDS
from tests.studies.fractional_glm import QuasiBinomialGLM
from threadpoolctl import threadpool_limits

def booster(kind):
    return PR._learners("crossfit_boosted")[0 if kind == "q" else 1]

def run(kind, n, folds, q="backoff"):
    frame, _ = make_longitudinal_repeated(n=n, seed=3, backend="pandas")
    if q == "backoff":
        qq, pp = CellMeansBackoff(), CellMeansBackoff()
    else:
        qq, pp = PR._learners("crossfit_boosted")[:2]
    common = dict(outcome_learner=qq, pseudo_learner=pp, treatment_learner=QuasiBinomialGLM(), censoring_learner=QuasiBinomialGLM(),
                  n_folds=folds, g_bounds=G_BOUNDS, simultaneous=True, random_state=0)
    t0 = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if kind == "sdr":
            SDR(regimens(), reference="never", **common).fit(frame, **COLUMNS)
        else:
            IPSI([Incremental(0.5), Incremental(1.0), Incremental(2.0)], reference="natural course", **common).fit(frame, **COLUMNS)
    return time.perf_counter() - t0

CASES = {"sdr": ((2000, 1, "backoff"), (8000, 1, "backoff"), (8000, 5, "backoff"), (8000, 5, "boosted"), (12000, 1, "backoff"), (12000, 5, "backoff")),
         "ipsi": ((2000, 1, "backoff"), (8000, 1, "backoff"), (8000, 5, "backoff"), (8000, 5, "boosted"), (16000, 1, "backoff"), (16000, 5, "backoff"))}
with threadpool_limits(1):
    for kind in ("sdr", "ipsi"):
        for n, folds, q in CASES[kind]:
            print(kind, n, folds, q, f"{run(kind, n, folds, q):.2f}s")

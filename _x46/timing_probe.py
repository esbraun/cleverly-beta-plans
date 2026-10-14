"""X46 timing probe: one-draw LTMLE and SDR fits on the discrete longitudinal law."""
import os, sys, time, warnings
import numpy as np
sys.path.insert(0, "/home/claude/cleverly-tmle")
from cleverly.longitudinal import LTMLE, SDR
from tests import discrete_law_longitudinal as law
from tests.studies.ltmle_crossfit_properties import sample, REGIMENS, REFERENCE
from tests.studies.canonical_ltmle_crossfit import G_BOUNDS

def fit(cls, frame, seed, simultaneous=False):
    kw = dict(reference=REFERENCE, outcome_learner=law.CellMeans(), pseudo_learner=law.CellMeans(),
              treatment_learner=law.CellMeans(), censoring_learner=law.CellMeans(), n_folds=5,
              learner_folds=5, g_bounds=G_BOUNDS, simultaneous=simultaneous, random_state=seed)
    if cls is LTMLE:
        kw.update(max_iter=100, tol=1e-10)
    return cls(REGIMENS, **kw).fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"],
        time_varying=[[], ["L2"]], censoring=["C1", "C2"])

warnings.simplefilter("ignore")
for n in (2000, 8000):
    for cls in (LTMLE, SDR):
        times, psis = [], []
        for rep in range(6):
            frame = sample(law.PROBS, n, 1000 + rep)
            t0 = time.process_time(); r = fit(cls, frame, rep); times.append(time.process_time() - t0)
            psis.append(r["ate_regimen[always vs never]"].psi)
        print(f"{cls.__name__} n={n}: cpu s/fit median {np.median(times):.3f} max {max(times):.3f}", flush=True)
    # split noise on one sample: 20 fold seeds
    frame = sample(law.PROBS, n, 7)
    for cls in (LTMLE, SDR):
        vals = [fit(cls, frame, s) for s in range(20)]
        ate = np.array([v["ate_regimen[always vs never]"].psi for v in vals])
        se = np.median([v["ate_regimen[always vs never]"].std_error for v in vals])
        print(f"{cls.__name__} n={n}: split sd {ate.std(ddof=1):.5f} se {se:.5f} ratio {ate.std(ddof=1)/se:.3f}", flush=True)
t0 = time.process_time(); fit(LTMLE, sample(law.PROBS, 2000, 3), 0, simultaneous=True); print("band fit", time.process_time()-t0)

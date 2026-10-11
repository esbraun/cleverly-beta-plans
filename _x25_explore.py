import time, warnings
import numpy as np
from tests.studies import clustered_longitudinal_laws as law
from tests.studies import canonical_ltmle_crossfit as base
from cleverly.longitudinal import LTMLE
NODES = dict(treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"])
def subject(**kw):
    s = dict(reference=base.REFERENCE, outcome_learner=base.QuasiBinomialGLM(), pseudo_learner=base.QuasiBinomialGLM(),
        treatment_learner=base.KnownLongitudinalMechanism("treatment"), censoring_learner=base.KnownLongitudinalMechanism("censoring"),
        n_folds=5, learner_folds=2, g_bounds=base.G_BOUNDS, simultaneous=False, max_iter=100, tol=1e-10, random_state=0)
    s.update(kw)
    return LTMLE(base.REGIMENS, **s)
for J, sizes, seed in [(60,"unequal40",20261101),(40,"equal40",1),(12,"equal40",1),(9,"equal40",1)]:
    frame, truth = law.draw_end_of_study(J, sizes, seed)
    t=time.time()
    try:
        r = subject().fit(frame, outcome="Y", id="id", **NODES)
    except Exception as e:
        print(J, "FAIL", e); continue
    print(J, sizes, round(time.time()-t,2), r.inference_status, {e.reference_df for e in r.estimates.values()})
    codes = r.data.cluster; n = r.n
    for k, e in r.estimates.items():
        ic = np.asarray(e.influence_curve); S = np.bincount(codes, weights=ic)
        cl = len(S)*np.var(S, ddof=1)/n**2; row = np.var(ic, ddof=1)/n
        print("  ", k, "se2/cl", e.plugin_std_error**2/cl, "cl/row", round(cl/row,3), "mean ic", ic.mean())
    if J == 60:
        fit = r.fits
        print(list(fit))

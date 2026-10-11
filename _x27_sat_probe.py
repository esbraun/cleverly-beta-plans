import sys
sys.path[:0]=["C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x27"]
import numpy as np
from tests.e2e.test_ltmle_msm import *
frame, _ = make_longitudinal(n=1500, seed=1)
labels = ("always", "never", "early")
spec = {label: SPEC[label] for label in labels}
for tol in (1e-10, 1e-12, 1e-14):
  for k in (1,5):
    settings = {**FAST, "n_folds": k, "tol": tol}
    plain = LTMLE(spec, reference="never", **settings).fit(frame, **COLUMNS)
    model = LTMLE(spec, msm=saturated(labels), **settings).fit(frame, **COLUMNS)
    d=[abs(model[f"msm_regimen[{l}]"].psi/plain[f"ey_regimen[{l}]"].psi-1) for l in labels]
    ic=[np.max(np.abs(model.influence_curves[f"msm_regimen[{l}]"]-plain.influence_curves[f"ey_regimen[{l}]"])) for l in labels]
    print(tol,k,max(d),max(ic), [s.fluctuation.n_iter for f in plain.fits.values() for s in f.steps], [n.n_iter for n in model.msm_fits[0].nodes])

from change_common import *
from cleverly.data import CausalData
from cleverly.inference import run_bootstrap
from cleverly.estimators._projection_rank import unidentified_update
x = CausalData.from_frame(frame([]), outcome="Y", treatment="A", covariates=["W"])
for bad in ("oops", 3.0):
    it = iter([bad]*3 + [{"m": (1., 1.)}, {"m": (2., 1.)}])
    try:
        b = run_bootstrap(x, lambda _: next(it), n_replicates=5, random_state=0); print(repr(bad), b.n_failed,b.n_unidentified, b.interval("m").ci)
    except Exception as e: print(repr(bad), type(e).__name__, e)
for g in (1.8e-6, 2.3e-6, 3e-6):
    print(g, unidentified_update(np.array([[1., 1.]]*30), lambda: iter([np.array([[1., 1.+g]])])))
x = frame(np.arange(24), treated=np.tile([0., 1., 2.], 8), arms=3)
for E,o in ((TMLE,{}),(DRTMLE,{}),(CTMLE,dict(strategy="oat", oat_design="per_arm"))):
    for c in CODINGS: print(E.__name__, c, slope(fit(coded(x, c), E, **o, **contrast(treatment=1., reference=0.)).single(), c))

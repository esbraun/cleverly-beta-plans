import time, numpy as np, warnings
warnings.simplefilter("ignore")
from cleverly.longitudinal import LTMLE
from tests.studies import survival_grid_law as L
from tests.discrete_law_longitudinal import CellMeans
t0=time.time()
fr = L.weighted_frame()
r = LTMLE({k: list(v) for k,v in L.REGIMENS.items()}, reference="never", outcome_learner=CellMeans(), pseudo_learner=CellMeans(), treatment_learner=CellMeans(), censoring_learner=CellMeans(), n_folds=1, g_bounds=(1e-8,1-1e-8), simultaneous=False).fit(fr, weights="w", **L.fit_columns())
print("fit", time.time()-t0)
for reg in L.REGIMENS:
    for tau in range(2, 6):
        e = r.rmst(reg, tau)
        print(reg, tau, e.psi - L.rmst_truth(reg, tau), r.rmtl(reg,tau).psi - L.rmtl_truth(reg,tau))
w = r.data.weights
curve = r.rmst("always", 5).influence_curve
expected = w * -sum(L.eif("always", t) for t in range(1,5))
print(np.max(abs(curve-expected)))

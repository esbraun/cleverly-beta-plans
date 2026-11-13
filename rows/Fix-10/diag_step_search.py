import warnings, sys, time
import numpy as np
from cleverly.longitudinal import LTMLE, hazard as H
from tests.discrete_law_point_survival import CellMeans, CellProbabilities, survival_law
from tests.unit.test_hazard_survival_law import ArmOnly, _internals
causes=int(sys.argv[1])
law = survival_law(causes=causes)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = LTMLE({"a0":0,"a1":1,"a2":2}, n_folds=1, survival_model="hazard",
              outcome_learner=ArmOnly(), treatment_learner=CellProbabilities(), censoring_learner=CellMeans(),
              targeting="iterative").fit(law.frame(), **law.fit_columns())
inputs, state0 = _internals(r)
print("n", inputs.n, "R", inputs.n_regimens, "J", inputs.n_causes)
orig = H._bounded_hazard_step
log=[]
def spy(state, inputs, basis, score, step_bound, step_search):
    out = orig(state, inputs, basis, score, step_bound, step_search)
    cur = score.reshape(-1); norm=np.linalg.norm(cur)
    move = np.tensordot(cur/norm, np.asarray(basis), axes=1)
    total=float(np.sum(inputs.weights))
    f=lambda t: H.walk_loss(state.moved(t*move, inputs.bounds), inputs)/total
    # recover t: compare with moved
    from scipy.optimize import minimize_scalar
    found = minimize_scalar(f, bounds=(0.0, step_bound), method="bounded", options={"xatol": H._STEP_SEARCH_XATOL})
    # numeric derivative of loss along d at found.x  (central diff)
    e=1e-6
    g = (f(found.x+e)-f(found.x-e))/(2*e)
    log.append((found.x, norm, g, found.nfev))
    return out
H._bounded_hazard_step = spy
for t in (1,2,3):
    log.clear()
    targets = tuple((p, None, t) for p in ("a0","a1","a2") for _ in range(causes))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        st, fit = H.solve_per_horizon(state0, inputs, t, targets, max_iter=int(sys.argv[2]), tol=1e-10, step_bound=0.5)
    tr=np.array(fit.trace)
    print(f"t={t} conv={fit.converged} n_iter={fit.n_iter} final={tr[-1]:.2e} min={tr.min():.2e}")
    for k,(x,nrm,g,nf) in enumerate(log):
        if k<6 or k>len(log)-6: print(f"   it{k}: t*={x:.6e} |s|={nrm:.2e} dL/dt={g:.2e} nfev={nf} rel_after={tr[k+1]:.2e}")

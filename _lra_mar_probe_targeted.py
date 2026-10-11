"""Proxy refinement on law M (pislow, KAPPA = 2): the linear term with the targeted Qbar* in place of the
initial Qbar_n. e*_0 = E[Q0 - Qbar* | g0] is estimated in sample by a cubic regression of
(Q0 - Qbar*) on logit pi0 (true index), which is the exact conditional mean up to smoothing.
Prints mean(term)/SD(psi) next to mean(bias)/SD(psi) over R replicates."""
import sys
sys.argv = ["x", "none"]
import numpy as np
from scipy.special import logit
import _lra_mar_sim as s
from cleverly.estimators import DRTMLE

s.init()
n, R = int(sys.argv[-2]) if False else 4000, 40
rows = {"ey[1]": [], "ey[0]": []}
for rep in range(R):
    d = s.draw(n, 555_000 + rep)
    res = DRTMLE(randomized=True, cross_fit=False, outcome_learner=s.Glm(columns=(0, 1)),
                 missingness_learner=s.missingness_learner("pislow", n), reduced_outcome_learner=s.PolyReg(),
                 reduced_treatment_learner=s.PolyClf(), estimands=("ey", "ate"), simultaneous=False,
                 g_bounds=(0.01, 0.99), guard=("Q", "g"), random_state=0).fit(
        d, outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta",
        treatment_probabilities=np.full(n, 0.5)).single()
    rep0 = res.repeats[0]
    tq = rep0.fluctuations["mean"].targeted
    miss = np.asarray(rep0.nuisance.missingness, dtype=float)
    w1, w2 = d.W1.to_numpy(), d.W2.to_numpy()
    for j, arm in enumerate(rep0.nuisance.arms):
        name = f"ey[{int(arm)}]"
        qs = np.asarray(tq.arms[arm], dtype=float)
        p0 = s.pi0(arm, w1, w2)
        F = s.q0(arm, w1, w2) - qs
        z = logit(p0)
        B = np.column_stack([np.ones(n), z, z**2, z**3])
        e = B @ np.linalg.lstsq(B, F, rcond=None)[0]
        rho = (p0 - miss[:, j]) / miss[:, j]
        rows[name].append((float(res.estimates[name].psi) - s.TRUTH[name], float(np.mean((F - e) * rho))))
for name, v in rows.items():
    v = np.asarray(v)
    sd = v[:, 0].std(ddof=1)
    print(name, "n", n, "R", R, "bias/SD", round(v[:, 0].mean() / sd, 3), "targeted-term/SD", round(v[:, 1].mean() / sd, 3), flush=True)

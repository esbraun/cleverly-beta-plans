import sys
sys.argv = ["x", "none"]
import numpy as np
import _lra_mar_sim as s
from cleverly.estimators import DRTMLE
s.init()
for n in (1000, 16000):
    d = s.draw(n, 99)
    est = DRTMLE(randomized=True, cross_fit=False, outcome_learner=s.Glm(columns=(0, 1)),
                 missingness_learner=s.missingness_learner("pislow", n), reduced_outcome_learner=s.PolyReg(),
                 reduced_treatment_learner=s.PolyClf(), estimands=("ey", "ate"), simultaneous=False,
                 g_bounds=(0.01, 0.99), guard=("Q", "g"), random_state=0)
    res = est.fit(d, outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta",
                  treatment_probabilities=np.full(n, 0.5)).single()
    nu = res.repeats[0].nuisance
    m = np.asarray(nu.missingness)
    w1, w2 = d.W1.to_numpy(), d.W2.to_numpy()
    for j, arm in enumerate(nu.arms):
        p0 = s.pi0(arm, w1, w2)
        print(n, arm, m.shape, "mean|pi0-pin|", np.abs(p0 - m[:, j]).mean().round(4), "corr(pi0-pin, W2)", np.corrcoef(p0 - m[:, j], w2)[0, 1].round(3))
    # learner-level prediction
    L = s.missingness_learner("pislow", n)
    obsX = np.column_stack([d.A, d.W1, d.W2])
    L.fit(obsX, d.Delta.to_numpy())
    for arm in (0.0, 1.0):
        X = np.column_stack([np.full(n, arm), w1, w2])
        print("  learner direct", arm, np.abs(s.pi0(arm, w1, w2) - L.predict_proba(X)[:, 1]).mean().round(4))

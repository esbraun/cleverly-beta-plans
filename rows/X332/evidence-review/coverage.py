"""Coverage of the learned rule's value and contrasts, with and without the term, no effect."""
from scipy.special import expit
import sys
from dropped_and_repeats import *
from joblib import Parallel, delayed
P0 = float(expit(-.2 + .5*np.linspace(-1, 1, 200_001)).mean())
def one(s, eff, cv, V_):
    warnings.simplefilter("ignore"); n = 1000; d = law(n, 10_000 + s, eff)
    kw = dict(outcome_learner=L(), interventions=KN, cv_evaluation=cv)
    r = run(d, "plug", V_, **kw); out = []
    for k in (V, "ate_learned_rule[learned rule vs none]", "ate_learned_rule[learned rule vs all]"):
        e = r[k]; t = P0 if k == V else 0.0; c = e.folds.influence_variance**.5
        out += [e.ci[0] <= t <= e.ci[1], abs(e.psi - t) <= 1.959964*c + 1e-12, e.psi - t, e.variance, c*c]
    return out
N = 300
for cv, V_ in ((True, 10), (False, 5)):
    a = np.array(Parallel(2, backend="multiprocessing")(delayed(one)(s, 0., cv, V_) for s in range(N)), float)
    for i, k in enumerate(("value", "vs none", "vs all")):
        b = a[:, 5*i:5*i+5]; print("cv_evaluation", cv, "folds", V_, k, f"coverage {b[:,0].mean():.3f}, without the term {b[:,1].mean():.3f}; MSE/variance {np.mean(b[:,2]**2)/b[:,3].mean():.2f}, without {np.mean(b[:,2]**2)/b[:,4].mean():.2f}", flush=True)

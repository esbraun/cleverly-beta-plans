"""Today's package interval with a main-terms logistic outcome model, 10 folds, and the shipped-form term with and without the plan's pairing.
python pkg.py OUT SECONDS EFFECT SEED. The pair rules are main-terms refits here; every rule is a constant, so T needs no more than the fold curves."""
import os, sys, time, warnings
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[k] = "1"
warnings.filterwarnings("ignore"); sys.path[:0] = ["rows/X331/evidence"]
import numpy as np, pandas as pd, regret_pilot as r
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule, Static
c = float(sys.argv[3]); r.BLIPS["k"] = lambda w: c + 0 * w; s = int(sys.argv[4]); t0 = time.time(); q = []
w = np.linspace(-1, 1, 4001); tx = np.concatenate([np.column_stack([w, 0 * w + z]) for z in (0, 1)]); m0, m1 = r.q0(0., tx, "k").mean(), r.q0(1., tx, "k").mean()
while time.time() - t0 < float(sys.argv[2]):
    n = 2000; rng = np.random.default_rng([3331, s]); x = r.covariates(rng, n, 2); g = r.g1(x); a = rng.binomial(1, g) * 1.; y = rng.binomial(1, r.q0(a, x, "k")) * 1.
    f = pd.DataFrame(dict(W1=x[:, 0], W2=x[:, 1], A=a, Y=y)); L = LogisticRegression(C=np.inf, solver="newton-cholesky", max_iter=200)
    res = TMLE(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=True, estimands=["ey_learned_rule", "ate_learned_rule"], interventions=[Static(0), Static(1)], outcome_learner=L, random_state=s).fit(f, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_probabilities=np.column_stack([1 - g, g])).single()
    at = np.asarray(res.repeats[0].nuisance.folds.assignment); X = np.column_stack([a, x]); sig = lambda m: LogisticRegression(C=np.inf, solver="newton-cholesky", max_iter=200).fit(X[m], y[m]).coef_[0, 0] > 0
    d = np.array([sig(at != v) for v in range(10)]); k = d.mean(); o = dict(seed=s, share=k)
    if not q: print(res.estimates.keys() if hasattr(res, "estimates") else res); print(res["ey_learned_rule[learned rule]"].inference if hasattr(res["ey_learned_rule[learned rule]"], "inference") else "")
    for nm in res.estimates:
        e = res[nm]; tr = k * m1 + (1 - k) * m0 if nm.startswith("ey") else k * m1 + (1 - k) * m0 - (m1 if nm.endswith("always 1]") else m0); lo, hi = e.ci; o |= {nm + "|err": e.psi - tr, nm + "|cov": lo - 1e-9 <= tr <= hi + 1e-9, nm + "|se": e.variance**.5, nm + "|inf": str(e.inference)}
    q.append(o); s += 1
d = pd.DataFrame(q); d.to_csv(sys.argv[1], index=False); print(len(d), "draws effect", c)
for nm in [c[:-4] for c in d if c.endswith("|cov")]: print(nm, "coverage", d[nm + "|cov"].mean(), "meanSE/sd", d[nm + "|se"].mean() / d[nm + "|err"].std(), "bias/sd", d[nm + "|err"].mean() / d[nm + "|err"].std(), d[nm+"|inf"].unique())

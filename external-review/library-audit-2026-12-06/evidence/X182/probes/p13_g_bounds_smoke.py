"""X182 probe 13 (smoke, plan C2 alarm rule): coverage of the 'supported' ATE interval under a
user g_bounds far inside the propensity range, with correctly specified GLMs (in sample, T01)
and with a misspecified outcome GLM. 200 replicates, n = 2000. An alarm here is not a finding;
it needs a declared study (plan section 2).
Run: PYTHONPATH=. .venv/bin/python <this file> <g_bounds lower> <q: correct|wrong>
"""
import sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as L
import cleverly as cl
warnings.simplefilter("ignore")
lo = sys.argv[1]; qspec = sys.argv[2]
gb = "auto" if lo == "auto" else (float(lo), 1 - float(lo))
expit = lambda x: 1 / (1 + np.exp(-x))
cov, est, labels = [], [], set()
truth = None
for rep in range(200):
    rng = np.random.default_rng(1000 + rep)
    n = 2000
    W = rng.normal(size=n); W2 = W ** 2
    g = expit(2.0 * W); A = rng.binomial(1, g)
    Y = rng.binomial(1, expit(0.5 * A + 1.5 * W - 0.8 * W2))
    if truth is None:
        Wb = np.random.default_rng(7).normal(size=2_000_000)
        truth = np.mean(expit(0.5 + 1.5 * Wb - 0.8 * Wb**2) - expit(1.5 * Wb - 0.8 * Wb**2))
    cols = {"W": W, "W2": W2} if qspec == "correct" else {"W": W}
    f = pd.DataFrame({**cols, "A": A, "Y": Y})
    adj = tuple(cols)
    eff = cl.CausalStudy(f, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=adj)).identify(cl.ATE(reference=0))
    r = eff.estimate(outcome_learner=L(C=np.inf, max_iter=500), treatment_learner=L(C=np.inf, max_iter=500), g_bounds=gb, cross_fit=False, random_state=rep)
    e = r["ate"]; labels.add(e.support.label)
    est.append(e.psi); cov.append(e.ci[0] <= truth <= e.ci[1])
est = np.array(est); c = np.mean(cov)
print(f"g_bounds={gb} Q={qspec} truth={truth:.4f} bias={est.mean()-truth:.4f} (MC SE {est.std()/np.sqrt(len(est)):.4f}) sd={est.std():.4f} coverage={c:.3f} (MC SE {np.sqrt(c*(1-c)/len(cov)):.3f}) labels={labels}")

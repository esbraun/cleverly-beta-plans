import json, sys, time, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from cleverly import *
from sklearn.linear_model import LinearRegression, LogisticRegression
variant = sys.argv[1]; seeds = range(int(sys.argv[2]), int(sys.argv[3]))
def simulate(n, seed):
    rng = np.random.default_rng(seed)
    r = rng.normal(size=n); age = rng.normal(size=n); u = rng.normal(size=n)
    s = rng.binomial(1, expit(-1.6 + 0.7 * r))
    a = np.where(s == 1, rng.binomial(1, 0.5, n), rng.binomial(1, expit(0.8 * r)))
    shift = {"A": 3 + 2 * u, "B": 3 + 0 * u, "C": 3 + 1 * u}[variant]
    y = 50 + (5 + 2 * r) * a + 3 * r + 2 * age + (1 - s) * shift + rng.normal(0, 8, n)
    return pd.DataFrame(dict(in_pilot=s, transition_navigation=a, transition_score=y, discharge_risk=r, age=age, prior_utilization=u))
T = 5 + 2 * 0.5249  # placeholder replaced below
large = simulate(2_000_000, 99); T = float(5 + 2 * large.loc[large.in_pilot == 1, "discharge_risk"].mean())
cov = ("discharge_risk", "age", "prior_utilization")
fast = ModelSpec(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000))
for seed in seeds:
    fr = simulate(3000, seed); pilot = fr[fr.in_pilot == 1]
    al = CausalStudy(pilot, design=PointTreatment(outcome="transition_score", treatment="transition_navigation", adjustment=cov)).identify(ATE()).estimate(method=TMLEMethod(models=fast, cross_fitting=CrossFitting(enabled=False)))
    de = CausalStudy(fr, design=TrialWithExternalData(outcome="transition_score", treatment="transition_navigation", adjustment=cov, source="in_pilot")).identify(TrialATE(population="trial")).estimate(method=AdaptiveTMLEMethod(models=fast, runtime=Runtime(random_state=1)))
    print(json.dumps(dict(v=variant, seed=seed, ratio=de.estimate.std_error / al.estimate.std_error, cov=bool(de.estimate.ci[0] <= T <= de.estimate.ci[1]), err=de.estimate.psi - T)), flush=True)

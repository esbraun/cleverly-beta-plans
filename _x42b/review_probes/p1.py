import time, sys, numpy as np, pandas as pd
from scipy.special import expit
import tests.studies.mtp_pricing_common as P
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast, TMLEMethod, ModelSpec, CrossFitting, Runtime, Targeting
TAU=3
def sample_c(n, seed, cens=True):
    f = P.sample(n, seed, TAU)
    rng = np.random.default_rng(seed+99)
    alive = np.ones(n, bool)
    for t in range(1, TAU+1):
        l = f[f"L{t}"].to_numpy(); gap = f[f"A{t}"].to_numpy() - P.centre(l)
        p = expit(2.6 + 0.8*l - 0.5*gap + 0.2*f["W1"].to_numpy()) if cens else np.ones(n)
        stay = rng.random(n) < p
        alive = alive & stay
        f[f"C{t}"] = alive.astype(float)
    # mask after censoring
    for t in range(1, TAU+1):
        dead = f[f"C{t}"]==0
        later = [f"L{s}" for s in range(t+1,TAU+1)]+[f"A{s}" for s in range(t+1,TAU+1)]+["Y","R"]
        f.loc[dead, later] = np.nan
    return f
n=int(sys.argv[1]) if len(sys.argv)>1 else 5000
f = sample_c(n, 1000)
print("censored share", 1-f[f"C{TAU}"].mean())
design = LongitudinalTreatment(outcome="Y", treatment=[f"A{t}" for t in range(1,TAU+1)], baseline=["W1"],
   time_varying=[[f"L{t}"] for t in range(1,TAU+1)], censoring=[f"C{t}" for t in range(1,TAU+1)],
   continuous_treatment={f"A{t}": P.support(t) for t in range(1,TAU+1)})
study = CausalStudy(f, design=design)
plans = P.regimens(P.LABELS, TAU)
eff = study.identify(RegimeContrast(plans, reference="natural_prices"))
clf = make_pipeline(PolynomialFeatures(2, include_bias=False), StandardScaler(), LogisticRegression(C=1e6, max_iter=2000))
logit = LogisticRegression(max_iter=1000)
m = TMLEMethod(models=ModelSpec(outcome_learner=logit, pseudo_learner=LinearRegression(), treatment_learner=clf, censoring_learner=logit, ratio="classifier"),
    cross_fitting=CrossFitting(enabled=False), runtime=Runtime(random_state=1, n_jobs=1))
t0=time.time(); res = eff.estimate(method=m); print("ltmle s", time.time()-t0)
print(res.summary())
for k in ("ate[price_up]","ate[price_down]"):
    print(k, P.truth(3,k))

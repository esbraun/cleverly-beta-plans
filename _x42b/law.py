import numpy as np, pandas as pd
from scipy.special import expit
import tests.studies.mtp_pricing_common as P
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast, TMLEMethod, ModelSpec, CrossFitting, Runtime, Targeting
TAU=3
CENS=(2.6, 0.8, -0.5, 0.2)
def sample_c(n, seed, cens=True, tau=TAU, coef=None):
    c0,cl,cg,cw = coef or CENS
    f = P.sample(n, seed, tau)
    rng = np.random.default_rng(seed+99)
    alive = np.ones(n, bool)
    if cens:
        for t in range(1, tau+1):
            l = f[f"L{t}"].to_numpy(); gap = f[f"A{t}"].to_numpy() - P.centre(l)
            p = expit(c0 + cl*l + cg*gap + cw*f["W1"].to_numpy())
            alive = alive & (rng.random(n) < p)
            f[f"C{t}"] = alive.astype(float)
        for t in range(1, tau+1):
            dead = f[f"C{t}"]==0
            later = [f"L{s}" for s in range(t+1,tau+1)]+[f"A{s}" for s in range(t+1,tau+1)]+["Y","R"]
            f.loc[dead, later] = np.nan
    return f
def design(cens=True, tau=TAU, outcome="Y"):
    return LongitudinalTreatment(outcome=outcome, treatment=[f"A{t}" for t in range(1,tau+1)], baseline=["W1"],
       time_varying=[[f"L{t}"] for t in range(1,tau+1)], censoring=[f"C{t}" for t in range(1,tau+1)] if cens else None,
       continuous_treatment={f"A{t}": P.support(t) for t in range(1,tau+1)})
def clf_poly():
    return make_pipeline(PolynomialFeatures(2, include_bias=False), StandardScaler(), LogisticRegression(C=1e6, max_iter=2000, random_state=42))
logit = LogisticRegression(max_iter=1000, random_state=42)
def method(cens=True, q_bounds=None, seed=1, outcome_learner=None):
    kw = dict(outcome_learner=outcome_learner or logit, pseudo_learner=LinearRegression(), treatment_learner=clf(), ratio="classifier")
    if cens: kw["censoring_learner"]=logit
    t = Targeting(q_bounds=q_bounds) if q_bounds else Targeting()
    return TMLEMethod(models=ModelSpec(**kw), targeting=t, cross_fitting=CrossFitting(enabled=False), runtime=Runtime(random_state=seed, n_jobs=1))
import os
def clf():
    if os.environ.get("CLF","quad")=="quad": return P.QuadraticLogistic()
    return clf_poly()

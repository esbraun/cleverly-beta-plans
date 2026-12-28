import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy, RiskRatioTilt
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
rng = np.random.default_rng(0); n = 4000
d = pd.DataFrame(dict(W=rng.integers(0, 2, n), A1=rng.integers(0, 2, n), A2=rng.integers(0, 3, n)))
d["Y"] = d.A2 + .1 * rng.normal(size=n)
as_is = ModifiedPolicy("as is", apply=lambda a, h: np.asarray(a), policy_kind="known")
zero = ModifiedPolicy("zero", apply=lambda a, h: np.zeros(len(a)), policy_kind="known")
def fitted(order):
    calls = []
    def learn(frame):
        calls.append(1)
        return order[(len(calls) - 1) % len(order)]
    return FittedPolicy("fitted", fit=learn, target="fold_average")
def fit(E, node, **k):
    r = E([DynamicRegimen("q", (as_is, node))], outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), n_folds=4, q_bounds=(-1., 3.), random_state=0, simultaneous=False).fit(d, outcome="Y", treatment=["A1", "A2"], baseline=["W"])
    return next(iter(r.estimates.values()))
for E in (LTMLE, SDR):
    for name, node in (("as is", as_is), ("zero", zero), ("as is in folds 1, 3", fitted((as_is, zero))), ("zero in folds 1, 3", fitted((zero, as_is)))):
        e = fit(E, node); print(E.__name__, name, round(e.psi, 4), round(e.plugin_std_error, 4), e.inference, e.support.label)
print("LTMLE again with the density of each row's own fold (the proposed fix)")
import dataclasses
import cleverly.longitudinal.regimen as R
stitched = R._stitched_plan
def fixed(regimen, fold_plans, folds, tunings):
    plan = stitched(regimen, fold_plans, folds, tunings)
    owner = np.asarray(folds.assignment)
    policy = []
    for t, first in enumerate(plan.policy):
        if first is None:
            policy.append(None); continue
        q = np.array(first, copy=True)
        for k, p in enumerate(fold_plans):
            q[owner == k] = p.policy[t][owner == k]
        policy.append(q)
    return dataclasses.replace(plan, policy=tuple(policy))
R._stitched_plan = fixed
for E in (LTMLE, SDR):
    for name, node in (("as is in folds 1, 3", fitted((as_is, zero))), ("zero in folds 1, 3", fitted((zero, as_is)))):
        e = fit(E, node); print(E.__name__, name, round(e.psi, 4), round(e.plugin_std_error, 4))
R._stitched_plan = stitched
print("A flag and a dose at visit 2, and the fitted step returns a JointPolicy that sets the flag")
from cleverly.interventions import JointPolicy
d["F2"] = rng.integers(0, 2, n); d["D2"] = rng.normal(size=n); d["Y"] = 2. * d.F2 + .1 * rng.normal(size=n)
keep = JointPolicy("keep", {"F2": ModifiedPolicy("k", apply=lambda a, h: np.asarray(a), policy_kind="known")}, policy_kind="known")
off = JointPolicy("off", {"F2": ModifiedPolicy("o", apply=lambda a, h: np.zeros(len(a)), policy_kind="known")}, policy_kind="known")
for ratio in ("density", "classifier"):
    for E in (LTMLE, SDR):
        for name, node in (("keep", keep), ("off", off), ("keep in folds 1, 3", fitted((keep, off))), ("off in folds 1, 3", fitted((off, keep)))):
            try:
                r = E([DynamicRegimen("q", (as_is, node))], ratio=ratio, outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), n_folds=4, q_bounds=(-1., 3.), random_state=0, simultaneous=False).fit(d, outcome="Y", treatment=["A1", ["F2", "D2"]], baseline=["W"], continuous_treatment=["D2"])
                print(E.__name__, ratio, name, round(next(iter(r.estimates.values())).psi, 4))
            except Exception as error:
                print(E.__name__, ratio, name, type(error).__name__, str(error)[:160])

"""X8 impl review probes (read-only on the repo; run from the X8 worktree with PYTHONPATH)."""
import sys
import warnings

import numpy as np
import pandas as pd

warnings.simplefilter("ignore")
import cleverly
from cleverly.estimators import DRTMLE, TMLE
from cleverly.interventions import Incremental
from cleverly.msm import MSM
from tests.studies import stratified_law as law
from tests.unit._stratified_alternating_support import PerturbedOutcome, PerturbedTreatment
from tests.unit.test_stratified_drtmle_exact import ArmOutcome, WOnlyTreatment, rows
from tests.discrete_law_longitudinal import CellMeans

print("cleverly", cleverly.__file__)
which = sys.argv[1]
frame = law.sample(3000, 777)
rng = np.random.default_rng(5)
frame["wt"] = rng.uniform(0.3, 2.5, len(frame))


def ipsi(frame, strata, subset=None, weights=True):
    roles = {"strata": ["V"]} if strata else {}
    if weights:
        roles["weights"] = "wt"
    return (
        TMLE(
            incremental=[Incremental(2.0), Incremental(0.5)],
            outcome_learner=PerturbedOutcome(subset),
            treatment_learner=PerturbedTreatment(subset),
            cross_fit=False, simultaneous=False, max_iter=100, tol=1e-10, random_state=0,
        )
        .fit(frame, outcome="Y", treatment="A", covariates=["W", "V"], **roles)
        .single()
    )


if which == "weighted_ipsi":
    full = ipsi(frame, True)
    worst = 0.0
    for s in law.STRATA:
        sub = frame[frame.V == s].reset_index(drop=True)
        alone = ipsi(sub, False, subset=s)
        for name, est in alone.estimates.items():
            d = abs(full[f"{name}[V={s}]"].psi - est.psi)
            worst = max(worst, d)
            se_ratio = full[f"{name}[V={s}]"].std_error / est.std_error
            print(s, name, f"psi diff {d:.2e}", f"se ratio {se_ratio:.6f}")
    print("WEIGHTED IPSI worst psi diff", worst)

if which == "weighted_dr":
    f = rows(1500, 20261104)
    f["wt"] = np.random.default_rng(3).uniform(0.3, 2.5, len(f))

    def dr(frame, subset=None, strata=True):
        extra = {"strata": ["V"]} if strata else {}
        return DRTMLE(
            estimands=("ey", "ate"), outcome_learner=ArmOutcome(2, subset),
            treatment_learner=WOnlyTreatment(2), reduced_outcome_learner=CellMeans(),
            reduced_treatment_learner=CellMeans(), cross_fit=False, simultaneous=False,
            g_bounds=(1e-6, 1 - 1e-6), max_iter=100, tol=1e-10, max_outer=1, random_state=0,
        ).fit(frame, outcome="Y", treatment="A", covariates=["W", "V"], weights="wt", **extra).single()

    full = dr(f)
    worst = 0.0
    for s in law.STRATA:
        sub = f[f.V == s].reset_index(drop=True)
        alone = dr(sub, subset=s, strata=False)
        for name, est in alone.estimates.items():
            d = abs(full[f"{name}[V={s}]"].psi - est.psi)
            worst = max(worst, d)
            print(s, name, f"psi diff {d:.2e}", f"se ratio {full[f'{name}[V={s}]'].std_error / est.std_error:.6f}")
    print("WEIGHTED DR worst psi diff", worst)

if which == "weighted_nc":
    from tests.unit.test_stratified_drtmle_exact import FixedResponse
    f = rows(2000, 20261105)
    f["wt"] = np.random.default_rng(4).uniform(0.3, 2.5, len(f))

    def nc(frame, subset=None, strata=True):
        extra = {"strata": ["V"]} if strata else {}
        return TMLE(
            estimands=("ey_obs",), outcome_learner=ArmOutcome(2, subset),
            treatment_learner=WOnlyTreatment(2), missingness_learner=FixedResponse(stratum=subset),
            cross_fit=False, simultaneous=False, max_iter=100, tol=1e-10, random_state=0,
        ).fit(frame, outcome="Yobs", treatment="A", covariates=["W", "V"], delta="Delta",
              weights="wt", **extra).single()

    full = nc(f)
    for s in law.STRATA:
        sub = f[f.V == s].reset_index(drop=True)
        alone = nc(sub, subset=s, strata=False)
        d = abs(full[f"ey_obs[V={s}]"].psi - alone["ey_obs"].psi)
        print(s, f"psi diff {d:.2e}", f"se ratio {full[f'ey_obs[V={s}]'].std_error / alone['ey_obs'].std_error:.6f}")

if which == "companion_subset":
    # Evaluation companion holding only strata 1 and 2: is the label mapping exercised?
    from sklearn.linear_model import LinearRegression, LogisticRegression
    f = rows(600, 99)[["V", "W", "A", "Y"]]
    comp = f[f.V > 0].reset_index(drop=True)
    est = DRTMLE(
        estimands=("ey", "ate"), outcome_learner=LogisticRegression(max_iter=1000),
        treatment_learner=LogisticRegression(max_iter=1000),
        reduced_outcome_learner=LinearRegression(),
        reduced_treatment_learner=LogisticRegression(max_iter=1000), n_folds=3,
        simultaneous=False, random_state=0, evaluation=comp,
    )
    r = est.fit(f, outcome="Y", treatment="A", covariates=["W", "V"], strata=["V"]).single()
    cd = r.fluctuations["mean"].reduction.evaluation
    print("companion ok; folds", cd.n_folds)
    from cleverly.estimators import _strata
    print("fit levels", r.data.strata_levels)

if which == "crossfit":
    for kind, est in {
        "ipsi": TMLE(incremental=[Incremental(2.0)], n_folds=3, simultaneous=False, random_state=0,
                     outcome_learner=PerturbedOutcome(), treatment_learner=PerturbedTreatment()),
        "msm_logit": TMLE(msm=MSM.linear(modifiers=("W",), link="logit"), n_folds=3,
                          simultaneous=False, random_state=0,
                          outcome_learner=PerturbedOutcome(), treatment_learner=PerturbedTreatment()),
    }.items():
        r = est.fit(frame, outcome="Y", treatment="A", covariates=["W", "V"], strata=["V"]).single()
        print(kind, sorted(n for n in r.estimates if "[V=" in n)[:3], "ok")

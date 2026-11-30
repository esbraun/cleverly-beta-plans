"""Plan rev 2 (M1): which other point estimates each clustered floor family computes at 8 clusters, with status.

Run from a checkout of cleverly-tmle 69f2ff1e7 with PYTHONPATH=src:. ; one process, about a minute.
Output: probe_scope.txt (one line per family and option: the estimate names and statuses, or the refusal).
"""
import warnings
warnings.simplefilter("ignore")
import numpy as np
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.interventions import Incremental, LearnedRule, NaturalCourse, RiskRatioTilt, Rule, Static, Stochastic
from cleverly.learners import GLM
from tests.studies import few_cluster_floor_tmle as src

J = 8
frame = src.draw("equal10", J, 5)
frame["S"] = (frame["W1"] > 0).astype(float)
three = frame.copy()
three["A"] = np.random.default_rng(2).integers(0, 3, size=len(three)).astype(float)
cov = ["W1", "W2"]


def rule(w):
    return (np.asarray(w["W1"]) > 0).astype(float)


def density(w):
    return np.column_stack([np.full(len(w), 0.3), np.full(len(w), 0.7)])


OPTIONS = {
    "ey_obs par paf": (frame, dict(estimands=("ate", "ey_obs", "par", "paf"))),
    "att atc rr or": (frame, dict(estimands=("ate", "att", "atc", "rr", "or"))),
    "known rule": (frame, dict(estimands=None, interventions=[Rule(rule, "w1pos", rule_kind="known"), Static(0.0, "never")])),
    "known stochastic": (frame, dict(estimands=None, interventions=[Stochastic(density, "p07", density_kind="known"), Static(0.0, "never")])),
    "ipsi": (frame, dict(estimands=None, incremental=[Incremental(2.0)], g_bounds="auto")),
    "rr tilt": (frame, dict(estimands=None, policies=[RiskRatioTilt(2.0)])),
    "learned rule": (frame, dict(estimands=None, learned_rule=LearnedRule(loss="plug_in"), interventions=[Static(1.0, "treat"), NaturalCourse()])),
    "projection": (frame, dict(estimands=None, effect_modification=EffectModification(Linear(["W1"]), Modifiers(["W1"]), "difference"))),
    "three-arm": (three, dict(estimands=None, treatment_learner=GLM(family="multinomial"))),
    "three-arm means": (three, dict(estimands=("ey", "ate"), treatment_learner=GLM(family="multinomial"))),
}
FITS = ("tmle_in_sample_known", "tmle_stacked_estimated", "tmle_fold_evaluated_known", "drtmle_known")
for fit in FITS:
    for tag, (data, options) in OPTIONS.items():
        if tag.startswith("three-arm") and fit == "drtmle_known":
            continue  # its declared mechanism names two arms; the three-arm law of 5.1 declares three
        if tag.startswith("three-arm") and "known" in fit:
            fit_name = fit.replace("known", "estimated") if fit != "drtmle_known" else fit
        else:
            fit_name = fit
        try:
            result = src.point_result(fit_name, data, J, **options)
            print(f"{fit_name:28s} {tag:17s}", {k: v.inference for k, v in result.estimates.items()})
        except Exception as error:  # a refusal is the finding
            print(f"{fit_name:28s} {tag:17s} REFUSED {type(error).__name__}: {str(error)[:200]}")
    # Stratum estimates: point_result's roles carry no strata=, so wrap fit() to add S as a
    # stratum and an adjustment covariate.
    from unittest import mock
    from cleverly.estimators import DRTMLE, TMLE

    def stratified(original):
        def fit_with_strata(self, data, **roles):
            roles["covariates"] = [*roles["covariates"], "S"]
            return original(self, data, strata=["S"], **roles)
        return fit_with_strata

    cls = DRTMLE if fit.startswith("drtmle") else TMLE
    names = ("ate", "ey1") if fit.startswith(("drtmle", "tmle_fold")) else ("ate", "ey1", "att", "rr")
    with mock.patch.object(cls, "fit", stratified(cls.fit)):
        try:
            result = src.point_result(fit, frame, J, estimands=names)
            print(f"{fit:28s} {'strata':17s}", {k: v.inference for k, v in result.estimates.items()})
        except Exception as error:
            print(f"{fit:28s} {'strata':17s} REFUSED {type(error).__name__}: {str(error)[:200]}")

import contextlib,io,sys
_buf=io.StringIO()
_ctx=contextlib.redirect_stdout(_buf)
_ctx.__enter__()
import warnings
from dataclasses import replace

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

import cleverly

pd.set_option("display.width", 130)
pd.set_option("display.max_columns", 20)
print("cleverly", cleverly.__version__)

from cleverly.datasets import navigation_data, nonlinear_bounded_dgp

frame, truth = navigation_data(n=3_000, seed=31)
law = nonlinear_bounded_dgp()


def effect_of_offer(latent):
    return law.outcome_mean(latent, 1.0, None) - law.outcome_mean(latent, 0.0, None)


screen_truth = law.expectation(lambda latent: effect_of_offer(latent) * (latent[:, 0] > 0))
print("rows and columns:", frame.shape)
print(frame.head().round(3))
print()
flagged = frame["discharge_risk"] > 0
current = frame.groupby(flagged)["transition_navigation"].agg(["size", "mean"])
current.index = ["not flagged", "flagged"]
current.columns = ["patients", "share offered now"]
print(current.round(3))
print()
print("known values of the synthetic law:")
print(f"  offer to all vs offer to none (the ATE): {truth['ate']:.3f}")
print(f"  screen on risk vs offer to none:         {screen_truth:.3f}")
print(f"  share of the ATE the screen keeps:       {screen_truth / truth['ate']:.3f}")

from cleverly.datasets import navigation_protocol

program = navigation_protocol()
regime_protocol = replace(
    program,
    treatment_strategies=(
        "Offer navigation to no eligible patient",
        "Offer navigation to every eligible patient",
        "Offer navigation when baseline discharge risk is above the population average",
    ),
    treatment_versions=(
        program.treatment_versions[1],
        program.treatment_versions[0],
        "The standard offer for a flagged patient, and usual support for every other patient",
    ),
    assumption_rationale=(
        *program.assumption_rationale,
        "The screen reads only discharge risk recorded before the offer",
    ),
)
print("\n".join(regime_protocol.summary_lines()))

from cleverly import CausalStudy, PointTreatment, RegimeContrast
from cleverly.interventions import Rule, Static

study = CausalStudy(
    frame,
    design=PointTreatment(
        outcome="transition_score",
        treatment="transition_navigation",
        adjustment=("discharge_risk", "prior_utilization", "medication_burden", "age"),
    ),
    protocol=regime_protocol,
)
plans = (
    Static(0, name="offer to none"),
    Static(1, name="offer to all"),
    Rule(
        lambda data: (data["discharge_risk"] > 0).astype(float),
        name="screen on risk",
        rule_kind="known",
    ),
)
regimes = study.identify(RegimeContrast(plans, reference="offer to none"))
print(regimes.summary(protocol="fingerprint"))

from cleverly import CrossFitting, ModelSpec, Runtime, Targeting, TMLEMethod

method = TMLEMethod(
    models=ModelSpec(
        outcome_learner=HistGradientBoostingRegressor(random_state=31),
        treatment_learner=make_pipeline(
            StandardScaler(), PolynomialFeatures(2), LogisticRegression(C=1000.0, max_iter=5000)
        ),
    ),
    cross_fitting=CrossFitting(n_folds=3),
    targeting=Targeting(q_bounds=(0.0, 1.0)),
    runtime=Runtime(random_state=31, n_jobs=1),
)
regime_result = regimes.estimate(method=method)
print(regime_result.summary(protocol="fingerprint"))
print()
OFFER_ALL = "ate_regime[offer to all vs offer to none]"
SCREEN = "ate_regime[screen on risk vs offer to none]"
regime_truth = {OFFER_ALL: truth["ate"], SCREEN: screen_truth}


def against_truth(result, population_values):
    """Each estimate and its interval beside the population value of its estimand."""
    table = result.to_frame()[["estimand", "psi", "ci_lower", "ci_upper"]]
    table["population value"] = table["estimand"].map(population_values)
    return table


print(against_truth(regime_result, regime_truth).round(3).to_string(index=False))
print()
given_up = regime_result.contrast(
    lambda p: p[0] - p[1], [OFFER_ALL, SCREEN], name="offer to all - screen"
)
print(
    f"gain the screen gives up: {given_up.psi:.3f} "
    f"(95% CI {given_up.ci[0]:.3f} to {given_up.ci[1]:.3f}); "
    f"population value {truth['ate'] - screen_truth:.3f}"
)

regime_assessment = regime_result.assess()
print("needs attention:", tuple(item.name for item in regime_assessment.attention))
print()
regime_support = regime_assessment.report("support")
print(regime_support.summary())

from cleverly import IncrementalEffect
from cleverly.interventions import Incremental

incremental_protocol = replace(
    program,
    treatment_strategies=(
        "Keep each patient's current conditional odds of a navigation offer",
        "Multiply each patient's current conditional odds of a navigation offer by two",
    ),
    treatment_versions=(
        "The offer as the current discharge-team process assigns it",
        "The standard offer, assigned at random with the doubled odds given the recorded "
        "baseline variables",
    ),
    assumption_rationale=(
        *program.assumption_rationale,
        "The program can run a randomized offer at the doubled odds",
    ),
)
incremental_truth = law.incremental_truth((1.0, 2.0))
incremental_study = CausalStudy(frame, design=study.design, protocol=incremental_protocol)
incremental_effect = incremental_study.identify(
    IncrementalEffect(
        (
            Incremental(1.0, name="current odds"),
            Incremental(2.0, name="double odds"),
        )
    )
)
print(incremental_effect.summary())

incremental_result = incremental_effect.estimate(method=method)
double_odds = incremental_truth["ate_ipsi[odds x2 vs natural course]"]
incremental_table = against_truth(
    incremental_result, {"ate_ipsi[double odds vs current odds]": double_odds}
)
print(incremental_table.round(3).to_string(index=False))
tilt = incremental_result["ate_ipsi[double odds vs current odds]"]
distance = (tilt.psi - double_odds) / tilt.std_error
print(f"distance from the population value: {distance:.1f} standard errors")
print("protocol fingerprint on the result:", incremental_result.provenance.protocol_fingerprint)
print()
incremental_assessment = incremental_result.assess()
print("needs attention:", tuple(item.name for item in incremental_assessment.attention))
print()
print(incremental_assessment.report("nuisance_models").summary())
print()
print("score-equation check:")
for row in incremental_assessment.report("score_equations").rows:
    size = "below 0.01" if row.ratio < 0.01 else f"{row.ratio:.2f}"
    verdict = "solved" if row.passed else "not solved"
    print(f"  {row.name:38s} {row.kind:16s} {verdict}; |score| / threshold {size}")

from cleverly.datasets import make_shift_dose

dose_frame, dose_truth = make_shift_dose(
    n=3_000,
    seed=32,
    policies=(
        (0.0, None, "current practice"),
        (0.5, 5.0, "+0.5 capped at 5"),
        (0.5, None, "+0.5 uncapped"),
        (1.0, None, "+1.0 uncapped"),
    ),
)
dose_frame = dose_frame.rename(
    columns={
        "Y": "transition_score",
        "A": "assigned_navigation_intensity",
        "W1": "discharge_risk",
        "W2": "navigator_caseload",
        "W3": "caregiver_support",
    }
)
intensity = dose_frame["assigned_navigation_intensity"]
print("rows and columns:", dose_frame.shape)
print(dose_frame.head().round(3))
print()
print(
    f"assigned intensity: mean {intensity.mean():.3f}, minimum {intensity.min():.3f}, "
    f"maximum {intensity.max():.3f}, share below zero {np.mean(intensity < 0):.1%}"
)
print()
print("known values of the synthetic law:")
for name, value in dose_truth.items():
    print(f"  {name:50s} {value:.4f}")

from cleverly import ModifiedTreatmentPolicyEffect
from cleverly.interventions import Shift

dose_protocol = replace(
    program,
    outcome="Patient-reported transition score on a continuous composite scale with no fixed range",
    time_zero=(
        "Discharge-home order, after baseline measurement and before the navigation "
        "intensity is assigned"
    ),
    treatment_strategies=(
        "Keep the navigation intensity that current practice assigns",
        "Raise the assigned intensity by 0.5 index units unless the result would exceed "
        "the declared capacity of 5 index units",
        "Raise the assigned intensity by 0.5 index units",
        "Raise the assigned intensity by 1.0 index unit",
    ),
    treatment_versions=(
        "Navigator support at the intensity current practice assigns",
        "Navigator support at the raised intensity, or at the current intensity where "
        "the raise would exceed 5 index units",
        "Navigator support at the raised intensity",
        "Navigator support at the raised intensity",
    ),
    intercurrent_event_handling=(
        program.intercurrent_event_handling[0],
        "Analyze the assigned intensity regardless of the contacts delivered",
        program.intercurrent_event_handling[2],
    ),
    assumption_rationale=(
        "Discharge risk, navigator caseload, and caregiver support cover the measured "
        "common causes",
        "Intensity records on the program's navigation intensity index support consistency",
        "The staffing plan sets the capacity of 5 index units before fitting, not these data",
        program.assumption_rationale[2],
    ),
)
dose_study = CausalStudy(
    dose_frame,
    design=PointTreatment(
        outcome="transition_score",
        treatment="assigned_navigation_intensity",
        adjustment=("discharge_risk", "navigator_caseload", "caregiver_support"),
        treatment_kind="continuous",
    ),
    protocol=dose_protocol,
)
policies = (
    Shift(0.0, cap=None, name="current practice"),
    Shift(0.5, cap=5.0, name="+0.5 capped at 5"),
    Shift(0.5, cap=None, name="+0.5 uncapped"),
    Shift(1.0, cap=None, name="+1.0 uncapped"),
)
shift_effect = dose_study.identify(ModifiedTreatmentPolicyEffect(policies))
print(shift_effect.summary())

from cleverly import PositivityWarning

shift_method = TMLEMethod(
    models=ModelSpec(
        outcome_learner=make_pipeline(PolynomialFeatures(2), LinearRegression()),
        treatment_learner=HistGradientBoostingClassifier(
            max_depth=2,
            learning_rate=0.05,
            max_iter=200,
            l2_regularization=1.0,
            random_state=32,
        ),
        density_bins=40,
    ),
    cross_fitting=CrossFitting(enabled=False),
    runtime=Runtime(random_state=32, n_jobs=1),
)
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always", PositivityWarning)
    shift_result = shift_effect.estimate(method=shift_method)
positivity_warnings = [str(w.message) for w in caught if w.category is PositivityWarning]
print("\n".join(positivity_warnings))
print()
shift_table = against_truth(shift_result, dose_truth)
shift_table["interval width"] = shift_table["ci_upper"] - shift_table["ci_lower"]
print(shift_table.round(3).to_string(index=False))
print()
print("protocol fingerprint on the result:", shift_result.provenance.protocol_fingerprint)

dose = intensity.to_numpy()
capped_name = "ate_policy[+0.5 capped at 5 vs current practice]"
uncapped_name = "ate_policy[+0.5 uncapped vs current practice]"
capped, uncapped = shift_result[capped_name], shift_result[uncapped_name]
gap = shift_result.contrast(
    lambda p: p[0] - p[1], [uncapped_name, capped_name], name="uncapped - capped"
)
print(f"rows the cap holds back:              {np.mean(dose + 0.5 > 5.0):.1%}")
print(
    "population value, uncapped - capped: "
    f"{dose_truth[uncapped_name] - dose_truth[capped_name]:.3f}"
)
print(f"estimate, uncapped - capped:          {gap.psi:.3f}")
print(f"95% interval of the gap:              {gap.ci[0]:.3f} to {gap.ci[1]:.3f}")
print(f"standard error of the gap:            {gap.std_error:.4f}")
print(
    f"standard error of each estimate:      {capped.std_error:.4f} (capped), "
    f"{uncapped.std_error:.4f} (uncapped)"
)

shift_assessment = shift_result.assess()
print("needs attention:", tuple(item.name for item in shift_assessment.attention))
print()
for report in shift_assessment.report("support").values():
    print(report.summary())
for delta in (0.5, 1.0):
    print(f"Kish fraction under the true density ratio for +{delta}: {np.exp(-(delta**2)):.1%}")
_ctx.__exit__(None,None,None)

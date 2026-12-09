"""X172-F10 lead (from X163): a negative control equal to an adjusted baseline column on the sequential-offers LTMLE fit."""
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly

pd.set_option("display.width", 130)
pd.set_option("display.max_columns", 20)
print("cleverly", cleverly.__version__)
from cleverly.datasets import make_sequential_offers

# With your own data, load a long table here: one row per customer and week until the customer
# withdraws, with the offer, the covariates, a flag for still being tracked after the send, and
# the outcome repeated on each of the customer's rows.
# Real data have no `truth`, so drop every line that uses it.
panel, truth = make_sequential_offers(20_000, seed=1000)
print("rows and columns:", panel.shape)
print("customers:", panel["customer"].nunique())
print(list(panel.columns))
print(panel.head(6).round(3))
print()
left = (panel.groupby("customer")["consent"].min() == 0).sum()
print(f"customers who withdrew consent before week 4: {left} of {panel['customer'].nunique()}")
print("true values of the simulated data:")
for name, value in truth.items():
    print(f"  {name:36s} {value:.4f}")
from cleverly.datasets import offers_protocol

# For your own study, fill in the same ten fields, in the order the output prints them:
#   target_population, eligibility: who the answer is about, and the entry rules;
#   time_zero, horizon: when follow-up starts, and when the outcome is measured;
#   treatment_strategies, treatment_versions: the policies compared, and exactly what each sends;
#   outcome: the measured result;
#   intercurrent_event_handling: how events such as consent withdrawal count;
#   interference_unit: the unit whose offers can affect only its own outcome;
#   assumption_rationale: why the design makes the causal assumptions believable.
# protocol = cleverly.StudyProtocol(
#     target_population=..., eligibility=(...), time_zero=..., treatment_strategies=(...),
#     treatment_versions=(...), outcome=..., horizon=..., intercurrent_event_handling=(...),
#     interference_unit=..., assumption_rationale=(...),
# )
protocol = offers_protocol()
print("\n".join(protocol.summary_lines()))
from cleverly import CausalStudy, LongPanel, RegimeContrast
from cleverly.datasets import OFFER_WEEKS, win_back, win_back_then_ship
from cleverly.longitudinal import DynamicRegimen, each_node

# For your own data, map each offer to its logged-probability column. Without logged
# probabilities, leave out treatment_probabilities and pass a treatment_learner to ModelSpec.
# The offers' exchangeability then becomes an assumption, as it is for consent, and the
# estimate needs either the outcome models or both the treatment and consent models to be right.
LOGGED = {"none": "p_none", "discount": "p_discount", "shipping": "p_shipping"}


def offers_design(*, time_varying=("engaged",)):
    # For your own data, change the column names.
    return LongPanel(
        unit="customer",
        time="week",
        treatment="offer",
        baseline=["tenure"],
        time_varying=list(time_varying),
        censoring="consent",
        outcome="full_price",
        treatment_probabilities=LOGGED,
    )


def rule(label, offer_for):
    # offer_for takes an array of 0/1 engagement scores and returns one offer name per customer;
    # win_back returns "discount" where the score is 0 and "none" where it is 1. The rule reads
    # the customer's record at each week, where column x is named "x@<week>". rule_kind="known"
    # says the rule was fixed in advance, not estimated from these data.
    return DynamicRegimen(
        label,
        each_node(lambda history, week: offer_for(history[f"engaged@{week}"]), OFFER_WEEKS),
        rule_kind="known",
    )


# For your own data, OFFER_WEEKS is your number of decision weeks. Each entry of plans is one
# policy: a tuple with one offer per week, or rule(name, f) with your own function f.
study = CausalStudy(panel, design=offers_design(), protocol=protocol)
plans = {
    "none": ("none",) * OFFER_WEEKS,
    "discount": ("discount",) * OFFER_WEEKS,
    "shipping": ("shipping",) * OFFER_WEEKS,
    "win_back": rule("win_back", win_back),
    "win_back_ship": rule("win_back_ship", win_back_then_ship),
}
effect = study.identify(RegimeContrast(plans, reference="none"))
print(effect.summary())
from cleverly import CrossFitting, ModelSpec, Runtime, TMLEMethod

# For your own data, swap in your learners. With flexible learners such as gradient boosting,
# use CrossFitting(n_folds=5), so each row's predictions come from models trained without it.
logistic = LogisticRegression(max_iter=1000, random_state=42)
ltmle = TMLEMethod(
    models=ModelSpec(
        outcome_learner=logistic,  # the week-4 order (0 or 1) from the week-3 record
        pseudo_learner=LinearRegression(),  # earlier weeks, whose targets are predictions
        censoring_learner=logistic,  # the chance of staying tracked each week
    ),
    cross_fitting=CrossFitting(enabled=False),  # fit these simple models on all rows
    runtime=Runtime(random_state=42, n_jobs=1),  # fix the seed
)
result = effect.estimate(method=ltmle)
print(result.summary())


def against_truth(fit):
    rows = []
    for key, estimate in fit.estimates.items():
        low, high = estimate.ci
        rows.append(
            {
                "contrast": key.removeprefix("ate_regimen[").removesuffix(" vs none]"),
                "estimate": estimate.psi,
                "std_error": estimate.std_error,
                "ci_low": low,
                "ci_high": high,
                "truth": truth[key],
                "covers": bool(low <= truth[key] <= high),
            }
        )
    return pd.DataFrame(rows).set_index("contrast")


print()
print(against_truth(result).round(3).to_string())

from cleverly.validation import refute
tenure = panel.groupby("customer")["tenure"].first().to_numpy()
rep = refute(result, tests=("negative_control_outcome",), negative_control_outcome=tenure, estimand="ate_regimen[discount vs none]", random_state=0)
print(rep.to_frame().T.to_string())
print(rep.summary())

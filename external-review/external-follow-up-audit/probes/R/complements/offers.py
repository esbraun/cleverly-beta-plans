"""X172-F10. Archived offers analysis, default control kind, one planted comparison."""
from pathlib import Path
import sys
import cleverly

if Path(cleverly.__file__).resolve() != Path(sys.argv[1]).resolve() / "src/cleverly/__init__.py":
    raise RuntimeError("Expected the pinned library source")
print("begin", Path(__file__).stem, cleverly.__version__)

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_sequential_offers
panel, truth = make_sequential_offers(20_000, seed=1000)
print("rows and columns:", panel.shape)
print("customers:", panel["customer"].nunique())
from cleverly.datasets import offers_protocol
protocol = offers_protocol()
from cleverly import CausalStudy, LongPanel, RegimeContrast
from cleverly.datasets import OFFER_WEEKS, win_back, win_back_then_ship
from cleverly.longitudinal import DynamicRegimen, each_node
LOGGED = {"none": "p_none", "discount": "p_discount", "shipping": "p_shipping"}


def offers_design(*, time_varying=("engaged",)):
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
    return DynamicRegimen(
        label,
        each_node(lambda history, week: offer_for(history[f"engaged@{week}"]), OFFER_WEEKS),
        rule_kind="known",
    )

study = CausalStudy(panel, design=offers_design(), protocol=protocol)
plans = {
    "none": ("none",) * OFFER_WEEKS,
    "discount": ("discount",) * OFFER_WEEKS,
    "shipping": ("shipping",) * OFFER_WEEKS,
    "win_back": rule("win_back", win_back),
    "win_back_ship": rule("win_back_ship", win_back_then_ship),
}
effect = study.identify(RegimeContrast(plans, reference="none"))
from cleverly import CrossFitting, ModelSpec, Runtime, TMLEMethod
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
print("estimates", list(result.estimates))

from cleverly.validation import refute
tenure = panel.groupby("customer")["tenure"].first().to_numpy()
discount = panel.groupby("customer")["offer"].first().eq("discount").to_numpy(dtype=float)
print("first discount count", int(discount.sum()))
planted = tenure + 2.0 * discount + np.random.default_rng(173).normal(size=len(tenure))
for name, control in (("tenure", tenure), ("planted", planted)):
    print(name, "expect", "named degeneracy refusal" if name == "tenure"
          else "positive contrast near 2 with Wald statistic")
    try:
        rep = refute(result, tests=("negative_control_outcome",), negative_control_outcome=control,
                     estimand="ate_regimen[discount vs none]", random_state=0)
    except cleverly.CleverlyError as err:
        print(name, "observed", type(err).__name__, str(err))
    else:
        print(name, "observed")
        print(rep.to_frame().T.to_string())
        print(rep.summary())
print("end offers")

"""P03: planned_refits against counted learner fits for each X172 test, in-sample and cross-fitted."""
import numpy as np
from _common import *
from cleverly.validation import refute, planned_refits, BootstrapMeasurementError

df = frame(600, seed=2)
ctrl = df.W1.to_numpy() + np.random.default_rng(0).normal(size=len(df))
cases = {
    "placebo": {}, "random_common_cause": {}, "subset": {},
    "rcc_seed_spread": dict(tests=("random_common_cause",), seed_spread=True),
    "negative_control_outcome": dict(negative_control_outcome=ctrl),
    "nco_pre": dict(tests=("negative_control_outcome",), negative_control_outcome=ctrl, negative_control_kind="pre_treatment"),
    "bootstrap_stability": dict(n_replicates=10),
    "bootstrap_measurement_error": dict(n_replicates=40, bootstrap_measurement_error=BootstrapMeasurementError(variables=("W1",))),
    "subset_ladder": dict(tests=("subset",), subset_fraction=(0.7, 0.3)),
    "sampled_default": dict(tests=("placebo", "random_common_cause", "subset"), sample_limit=300),
}
for cf in (False, True):
    kw = dict(cross_fit=cf, random_state=5)
    if cf: kw["q_bounds"] = (df.Y.min() - 1, df.Y.max() + 1)
    res = CausalStudy(df, design=design()).estimate(ATE(), outcome_learner=CountedReg(), treatment_learner=CountedClf(), **kw)
    for name, extra in cases.items():
        call = dict(extra)
        call.setdefault("tests", (name,))
        plan = planned_refits(res, random_state=3, **call)
        COUNT["fit"] = 0
        refute(res, random_state=3, **call)
        fits = COUNT["fit"]
        tot = getattr(plan, "model_fits", None)
        rows = plan.to_frame() if hasattr(plan, "to_frame") else plan
        print(f"cf={cf} {name:28s} counted={fits:5d} plan: {plan.summary().splitlines()[-2] if False else ''}")
        print(rows.to_string() if hasattr(rows, "to_string") else rows)

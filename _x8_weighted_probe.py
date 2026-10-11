"""X8 remediation: how a weighted stratum curve relates to its weighted subset fit's curve."""
import warnings

import numpy as np

warnings.simplefilter("ignore")
from tests.studies import stratified_law as law
from tests.unit import test_stratified_incremental_exact as inc

frame = law.sample(3000, 777)
frame["wt"] = np.random.default_rng(5).uniform(0.3, 2.5, len(frame))


def fit(f, strata, subset=None):
    roles = {"strata": ["V"]} if strata else {}
    return inc.estimator(stratum=subset).fit(
        f, outcome="Y", treatment="A", covariates=["W", "V"], weights="wt", **roles
    ).single()


full = fit(frame, True)
v = frame["V"].to_numpy()
w = frame["wt"].to_numpy()
for s in law.STRATA:
    inside = v == s
    alone = fit(frame[inside].reset_index(drop=True), False, s)
    name = "ey_ipsi[odds x2]"
    a = alone[name].influence_curve
    b = full[f"{name}[V={s}]"].influence_curve[inside]
    ratio = a / b
    print(s, "psi", full[f"{name}[V={s}]"].psi - alone[name].psi, "ratio range", ratio.min(), ratio.max(),
          "unweighted share", inside.mean(), "weighted share", w[inside].sum() / w.sum(),
          "outside max", np.abs(full[f"{name}[V={s}]"].influence_curve[~inside]).max(),
          "se", full[f"{name}[V={s}]"].std_error / alone[name].std_error)

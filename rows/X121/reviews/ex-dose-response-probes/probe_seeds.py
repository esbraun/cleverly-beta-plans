"""Influence-curve Kish at doses 15, 20 and 25 across data seeds (notebook configuration)."""

import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression

from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE


def renewal_chance(discount, usage, tenure):
    lift = 1.6 * (1.0 - np.exp(-discount / 8.0))
    return 1.0 / (1.0 + np.exp(-(-1.2 + 0.9 * usage + 0.4 * tenure + lift)))


def simulate_renewals(n, seed):
    rng = np.random.default_rng(seed)
    usage = rng.normal(size=n)
    tenure = rng.normal(size=n)
    score = -0.3 - 0.45 * usage - 0.25 * tenure + rng.normal(scale=0.8, size=n)
    discount = 40.0 / (1.0 + np.exp(-score))
    renewed = rng.binomial(1, renewal_chance(discount, usage, tenure))
    return pd.DataFrame(
        {"usage": usage, "tenure": tenure, "discount": discount, "renewed": renewed}
    )


seeds = [int(s) for s in sys.argv[1:]]
curve = DoseResponse(doses=(5, 10, 15, 20, 25, 30), bandwidths=(2.5, 5), support=(2, 32))
rows = []
for seed in seeds:
    frame = simulate_renewals(4_000, seed)
    est = DoseResponseTMLE(
        curve,
        outcome_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=100, random_state=0),
        treatment_learner=LogisticRegression(max_iter=1000),
        density_bins=12,
        n_replicates=500,
        random_state=0,
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = est.fit(frame, outcome="renewed", treatment="discount", covariates=["usage", "tenure"])
    infl = res.diagnostics.influence().to_frame().set_index("name")
    sup = res.to_frame()
    for h in (2.5, 5.0):
        for dose in (15, 20, 25):
            name = f"dose_response[h={h:g},a={dose}]"
            k = sup[(sup.bandwidth == h) & (sup.dose == dose)].iloc[0]
            rows.append(
                dict(seed=seed, h=h, dose=dose, clever_kish=k.kish, ic_kish=infl.loc[name, "kish"],
                     kurt=infl.loc[name, "kurtosis"])
            )
out = pd.DataFrame(rows)
print(out.round(1).to_string(index=False))
print(out.groupby(["h", "dose"])[["clever_kish", "ic_kish"]].median().round(1))

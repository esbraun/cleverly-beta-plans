"""Two fixed diagnostic replays at e42b72ba. No coverage or timing inference.

Run with the library checkout on PYTHONPATH (including its tests package).
"""
from dataclasses import replace

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.inference.multiplier import median_bands, simultaneous_bands


def denominator():
    # Repeat an observed family verbatim. No estimation between the two calls.
    rng = np.random.default_rng(149)
    c = np.repeat(np.arange(60), 40)
    w = rng.normal(size=len(c))
    a = rng.binomial(1, expit(.4 * w))
    y = rng.binomial(1, expit(2.5 * rng.normal(size=60)[c] + .5 * a + .2 * w))
    data = pd.DataFrame(dict(W=w, A=a, Y=y, cl=c))
    fit = TMLE(
        outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
        estimands=["ey", "ate"], random_state=0, n_multiplier=10000, multiplier_kind="mammen",
    ).fit(data, outcome="Y", treatment="A", covariates=["W"], id="cl").single()
    fam = {k: fit.estimates[k] for k in fit.simultaneous.bands}
    print("factor and support", {k: (e.leverage.multiplier, e.support.label) for k, e in fam.items()})
    # Reverse only the variance multiplication. Same curves, cluster codes, order and seed.
    plain = {k: replace(e, variance=e.variance / e.leverage.multiplier, leverage=None)
             for k, e in fam.items()}
    for name, draw in [("as fitted", fam), ("variance factor removed", plain)]:
        single = simultaneous_bands(draw, cluster=c, random_state=0)
        doubled = median_bands([draw, draw], draw, cluster=c, random_state=0)
        print(name, "expect both draws equal direct", single.critical_value,
              "observed", doubled.draw_critical_values, "median", doubled.critical_value,
              "support direct/median", single.support.label, doubled.support.label,
              "ate direct/median", single.bands["ate"], doubled.bands["ate"])


def labels():
    # Fixed G44 fixture from tests/unit/test_longitudinal_repeats.py:1275-1285.
    from tests.unit._longitudinal_repeats_support import frame, ltmle

    fit = ltmle(frame(n=2000, seed=4601), repeats=3, random_state=11, simultaneous=True,
                multiplier_kind="mammen", band_scale="logit", band_reference="t",
                n_multiplier=10000)
    engine = fit.simultaneous
    family = {k: fit.estimates[k] for k in engine.bands}
    print("G44 members", {k: (e.support.row, e.support.label) for k, e in family.items()})
    direct = median_bands(
        [r.estimates for r in fit.repeats], family, random_state=fit.config.multiplier_seed,
        cluster=fit.data.cluster, alpha=engine.alpha, n_replicates=engine.n_replicates,
        kind=engine.kind, band_scale=engine.band_scale, band_reference=engine.reference,
    )
    print("repeated t band expect same endpoints and both experimental",
          "same endpoints", engine.bands == direct.bands,
          "same draws", engine.draw_critical_values == direct.draw_critical_values,
          "reference", engine.reference)
    print("engine", engine.support)
    print("direct", direct.support)


if __name__ == "__main__":
    denominator()
    labels()

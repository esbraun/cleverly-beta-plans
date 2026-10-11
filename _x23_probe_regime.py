"""X23 remediation: regimes and MSMs on the composite, exact law."""

import warnings

import numpy as np

import tests.unit.test_composite_missing_data as t
from cleverly.interventions import Rule, Static
from cleverly.msm import MSM
from tests import discrete_law_composite as dl

warnings.simplefilter("ignore")
for key in ("two", "three"):
    law = dl.LAWS[key]
    q = law.q
    codes = law.codes
    # rule: arm code 1 when W >= 1, else arm code 0, in label terms
    hi, lo = codes[1], codes[0]
    rule = Rule(lambda w, hi=hi, lo=lo: np.where(w["W"] >= 1, hi, lo), name="rule", rule_kind="known")
    for mu_label, mu in (("oracle", None), ("drift", 1 - q)):
        res = t._oracle_fit(
            key, guard=None, mu=mu, interventions=[Static(lo, name="ref"), rule], estimands=("ey_regime", "ate_regime")
        )
        col = {c: law.labels.index(c) for c in codes}
        d = np.array([col[hi] if w >= 1 else col[lo] for w in range(3)])
        truth = float(dl.P_W @ q[np.arange(3), d])
        print(key, mu_label, {k: round(v.psi, 6) for k, v in res.estimates.items()}, "truth rule", round(truth, 6), res.extra["missing_data"])
        res = t._oracle_fit(key, guard=None, mu=mu, msm=MSM.linear(), estimands=("msm",))
        print(key, mu_label, "msm", {k: round(v.psi, 6) for k, v in res.estimates.items()}, "arm means", np.round(dl.P_W @ q, 6))

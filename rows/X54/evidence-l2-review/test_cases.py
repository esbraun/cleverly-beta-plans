"""Scratch tests of the four fixes."""
import warnings
import numpy as np
import pytest
from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen
from tests.studies import clustered_panel_laws as law
from tests.studies import few_cluster_longitudinal_designs as designs


def fit(name, J, plans, frame=None, **o):
    D = law.DESIGNS_BY_NAME[name]
    n = law.columns(D); y = n.pop("outcome")
    w = {k: o.pop(k) for k in ("weights", "treatment_probabilities", "mechanism_law") if k in o}
    e = designs.subject(D, J, "ltmle_in_sample", "estimated", **o); e.regimens = plans
    f = law.draw(D, J, "equal40", 3) if frame is None else frame
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return e.fit(f, outcome=y, id=law.ID, **n, **w)


def onehot(rule):
    return Stochastic(lambda h: np.column_stack([1 - rule(h), rule(h)]), "o", density_kind="known")


@pytest.mark.parametrize("name", ["k1_l2_none_end", "k3_l2_censored_end", "k3_l2_none_survival"])
def test_equal_plans_read_equal_floors(name):
    K = law.DESIGNS_BY_NAME[name].nodes
    one = lambda h: np.ones(len(h))
    cut = lambda h: (h["W1"].to_numpy() > 0).astype(float)
    plans = {"never": 0, "always": 1,
             "call": DynamicRegimen("call", (one,) * K, rule_kind="known"),
             "point": DynamicRegimen("point", (onehot(one),) * K),
             "rule": DynamicRegimen("rule", (cut,) * K, rule_kind="known"),
             "hot": DynamicRegimen("hot", (onehot(cut),) * K)}
    r = fit(name, 12, plans)
    for k, e in r.estimates.items():
        for a, b in (("call", "always"), ("point", "always"), ("hot", "rule")):
            if a in k:
                t = r.estimates[k.replace(a, b)]
                np.testing.assert_allclose(e.psi, t.psi, atol=1e-12)
                assert (e.estimand_floor, e.inference) == (t.estimand_floor, t.inference), k


def test_refit_and_tilt():
    D = law.DESIGNS_BY_NAME["k2_l2_none_end"]
    f = law.draw(D, 250, "equal40", 3); f[law.ID] = np.asarray(f[law.ID]).astype(int) % 25
    r = fit("k2_l2_none_end", 25, {"never": 0, "always": 1}, f, g_bounds="auto")
    small = r.data.subset(np.flatnonzero(np.arange(len(f)) % 10 == 0))
    s = r.estimator.refit(small)
    assert set(s.estimand_floors.values()) == {40}
    from cleverly.longitudinal.estimator import _refit_bound
    again = _refit_bound(s, s.repeats[0], s.config.g_bounds)
    assert {k: v.inference for k, v in again.estimates.items()} == {k: v.inference for k, v in s.estimates.items()}

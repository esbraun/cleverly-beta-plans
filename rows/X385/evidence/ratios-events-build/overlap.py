"""A flat group on a shared prefix need not carry the full coefficient."""

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier, DummyRegressor
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.inference import influence
from cleverly.inference._hidden import _groups, _cuts
from cleverly.inference.delta import reference_quantile
from cleverly.longitudinal.sequential import boundary_coefficient, _level_rows

i = np.arange(2400)
a, b = i % 2, i // 2 % 2
s, x = i < 16, i < 1200
y = (i // 4 % 10 == 0).astype(int)
y[s & (b == 1)] = 0
f = pd.DataFrame(dict(S=s.astype(int), X=x.astype(int), A=a, B=b, Y=y))


def plan(name, u, v):
    def coin(k, prob):
        def chance(h):
            z = prob * np.asarray(h[k])
            return np.c_[1 - z, z]

        return Stochastic(chance, k, density_kind="known")

    return DynamicRegimen(name, (coin("X", u), coin("S", v)))


influence.HIDDEN_FLAG = 0.0
for eps, loss in [(0.1, False), (0.001, False), (0.00001, False), (0.001, True)]:
    opts = {}
    if loss:
        f["wt"] = 1 + (~x).astype(int)
        f["C1"], f["C2"] = 1, (i // 4 % 11 != 9).astype(int)
        f.loc[f.C2 == 0, "Y"] = np.nan
        opts = dict(censoring=["C1", "C2"], weights="wt")
    r = LTMLE(
        {"one": plan("one", 1 - eps, 1.0), "two": plan("two", eps, 0.5)},
        reference="two",
        n_folds=1,
        random_state=721338,
        simultaneous=False,
        censoring_learner=DummyClassifier(),
        outcome_learner=DummyClassifier(),
        treatment_learner=DummyClassifier(),
        pseudo_learner=DummyRegressor(),
    ).fit(f, treatment=["A", "B"], outcome="Y", baseline=["S", "X"], **opts)
    one, two, d = r.estimates.values()
    assert d._restored and d.node is None and d._added == d._hidden
    first, second = r.fits.values()
    rows = s & (b == 1)
    for fit in (first, second):
        ((t, label, value, mask),) = _level_rows(r.data, fit)
        assert (t, label, value) == (2, 1, 0) and np.array_equal(rows, mask)
    net = (boundary_coefficient(first, 2) - boundary_coefficient(second, 2))[rows]
    pop = one._record.population
    unit = pop.weights[rows] / np.prod(
        [n.bounded[rows, n.taken[rows]] for n in pop.nodes], axis=0
    )
    assert np.allclose(net, unit * np.where(a[rows], 1 - 1.5 * eps, 1.5 * eps - 0.5))
    groups = _groups(one._record, two._record, 0.05)
    ((_, _, e, bound),) = [g for g in groups if g[:2] == (1, 1)]
    assert np.array_equal(e != 0, rows) and np.all(y[rows] == 0)
    assert all(v == 0 for k, _, _, v in groups if k == 0)
    credit = sum(np.sum(z[rows] ** 2) for _, _, z, _ in groups) / pop.weights.sum() ** 2
    full = (
        _cuts(abs(net), abs(net), y[rows], np.ones(8), 0.05)
        / pop.weights.sum()
        / reference_quantile(0.05)
    ) ** 2
    assert full - credit > bound
    print(
        f"{loss=} {eps:g} rows={rows.sum()} net={min(net):g},{max(net):g} group={max(unit) * eps * 0.5:g}"
        f" before={bound:.8g} paid={d._added:.8g} full={full:.8g} residual={credit:.8g}"
    )

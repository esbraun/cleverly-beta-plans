import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier, DummyRegressor
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.inference._hidden import _groups, hidden_variance
from cleverly.inference.results import ratio_contrast


def fit(m=4, more=0, swap=False, period=10, size=300):
    i = np.arange(2400)
    a = i % 2
    b = i // 2 % 2
    s = i < 4 * m
    x = i < 4 * size
    y = ((i // 4 % period) == 0).astype(int)
    y[s & (a == 1) & (b == 1)] = 0
    y[3] = more
    f = pd.DataFrame(dict(S=s.astype(int), X=x.astype(int), A=a, B=b, Y=y))
    if swap:
        f = f.rename(columns={"X": "S", "S": "X", "A": "B", "B": "A"})
    mix = DynamicRegimen(
        "mix",
        (lambda h: np.asarray(h["X"]), lambda h: np.asarray(h["S"])),
        rule_kind="known",
    )
    return LTMLE(
        {"mix": mix, "fixed": (0, 0)},
        reference="fixed",
        n_folds=1,
        random_state=721331,
        simultaneous=False,
        outcome_learner=DummyClassifier(),
        treatment_learner=DummyClassifier(),
        pseudo_learner=DummyRegressor(),
    ).fit(f, treatment=["A", "B"], outcome="Y", baseline=["S", "X"])


from cleverly.inference import influence as ic


def read(swap):
    r = fit(swap=swap)
    d = {k: p._before_level or p for k, p in r.estimates.items() if k.startswith("ey")}
    a, b = d.values()
    assert all(p.supplies_inference for p in d.values())
    x, z = a._record, b._record
    assert x.shared(z) and x.compatible(z) and not x.identical(z)
    print("BA" if swap else "AB", "groups", [k + 1 for k, *_ in _groups(x, z, 0.05)])
    for kind, g in [
        ("diff", (1, -1)),
        ("rr", (1 / a.psi, -1 / b.psi)),
        ("or", (1 / (a.psi * (1 - a.psi)), -1 / (b.psi * (1 - b.psi)))),
    ]:
        h = hidden_variance(x, z, 0.05, g, require_group=True)
        c = (
            list(r.estimates.values())[-1]
            if kind == "diff"
            else ratio_contrast(
                d, *d, kind=kind, n=r.n, name=kind, alpha=0.05, own_target=True
            )
        )
        assert c.supplies_inference and c.node is None
        print(kind, "B %.9g added %.9g" % (h, c._added))
    return a.influence_curve - b.influence_curve


ic.HIDDEN_FLAG = 0.0
assert np.allclose(read(False), read(True))
for extra in [0, 1]:
    ic.HIDDEN_FLAG = 1.3 if extra else 0.0
    a, b, c = fit(more=extra, swap=True, period=5, size=6).estimates.values()
    print(
        extra,
        len(a._level_hits),
        c.inference,
        c._hidden_factor,
        c.std_error,
        np.ptp(c.ci),
    )

"""Three visits, two plans sharing paths, an intervening loss and uneven weights."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen, LTMLE
from cleverly.longitudinal.sequential import boundary_coefficient, scored_rows


def example(q, last=False):
    i = np.arange(2400)
    a = i % 2
    f = pd.DataFrame(dict(W=i // 2 % 2, wt=np.where(i == 1, 1.0e-9, 1.0 + i % 3)))
    alive = np.ones(len(f), bool)
    for k in (1, 2, 3):
        b = np.where(i % 47 == k, 1 - a, a) if k > 1 else a
        f[f"A{k}"] = np.where(alive, b, np.nan)
        c = (i % 43 != 3) if k == 2 else i >= 0
        f[f"C{k}"] = np.where(alive, c, np.nan)
        alive &= c
        y = (i % 17 == k + 4) & ((a == 0) | (k == 2) | (last and k == 3))
        f[f"Y{k}"] = np.where(alive, y, np.nan)
        alive &= ~y

    def plan(name, p):
        def coin(h):
            x = np.full(len(h["W"]), p)
            return np.c_[1 - x, x]

        def keep(h):
            x = np.asarray(h["A1"])
            return np.c_[1 - x, x]

        return DynamicRegimen(
            name,
            tuple(
                Stochastic(d, str(k), density_kind="known")
                for k, d in enumerate([coin, keep, keep])
            ),
        )

    r = LTMLE(
        {"one": plan("one", q), "two": plan("two", 0.5)},
        n_folds=1,
        random_state=721332,
        simultaneous=False,
        survival_model="hazard",
        outcome_learner=LogisticRegression(),
        treatment_learner=LogisticRegression(),
        censoring_learner=LogisticRegression(),
    ).fit(
        f,
        treatment=["A1", "A2", "A3"],
        outcome=["Y1", "Y2", "Y3"],
        censoring=["C1", "C2", "C3"],
        baseline=["W"],
        weights="wt",
    )
    return r


if __name__ == "__main__":
    for q in (0.3, 1.0e-7):
        r = example(q)
        for name, fit in r.fits.items():
            p = r.estimates[f"risk_regimen[{name}]"]
            e = p._before_level or p
            h = fit.horizon
            rows = scored_rows(r.data, fit) & (r.data.treatment[:, 0] == 1)
            c = boundary_coefficient(fit, h)
            print(
                q,
                name,
                len(fit._level_hits),
                e.inference,
                rows.sum(),
                c[rows].min(),
                end=" " if e.node and fit._level_hits else "",
            )
            if e.node and fit._level_hits:
                l = e.node.loadings
                v = l.loadings[:, l.levels.index(e.name), :]
                assert np.all(v[rows, l.times.index(h)] > 0)
                assert np.isclose(e.node.node_variance, (v**2).sum() / r.n**2, atol=0)
                print(l.times, e.node.node_variance)
            else:
                print()

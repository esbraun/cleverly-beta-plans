"""Paired checks with random outcomes, no selection for flags."""
import sys
from pathlib import Path
from revision import rev
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from tests.unit.test_boundary_node_mass import (
    LTMLE, DynamicRegimen, LinearRegression, drawn, logistic, quiet, share_of,
)
from cleverly.longitudinal.sequential import boundary_coefficient

plan = DynamicRegimen("plan", (
    drawn(lambda h: share_of(.5, h), "first"),
    drawn(lambda h: share_of(.9, h), "second"),
))
hidden = .8 * .5 * .9 * (.01 + .17 * .5)
truth = .2 + hidden


def draw(n, seed):
    rng = np.random.default_rng(seed)
    w = rng.binomial(1, .5, n)
    x = rng.normal(size=n)
    a = rng.binomial(1, .1, n)
    y = rng.binomial(1, .2, n)
    g = np.where(w, .02, .10)
    b = rng.binomial(1, g)
    z = rng.binomial(1, w * b * (.01 + .17 * a))
    df = pd.DataFrame(dict(W=w, X=x, A1=a, Y1=y, A2=np.where(y, np.nan, b), Y2=y | z))
    return df, np.column_stack([np.full(n, .1), g])


def fit(df, prob, mode, **options):
    columns = dict(treatment=["A1", "A2"], outcome=["Y1", "Y2"], baseline=["W", "X"])
    if mode.startswith("known"):
        columns["treatment_probabilities"] = prob
    if mode.endswith("low"):
        options["g_bounds"] = (.0001, 1.)
    if mode.endswith("trim"):
        options["ratio_trim"] = .9
    model = LTMLE({"plan": plan}, outcome_learner=logistic(),
                  treatment_learner=logistic() if mode.startswith("logit") else DecisionTreeClassifier(min_samples_leaf=25, random_state=7),
                  pseudo_learner=LinearRegression(), n_folds=2 if mode == "cross" else 1,
                  horizons=[2], random_state=0, simultaneous=False, **options)
    return quiet(lambda: model.fit(df, **columns))


def record(r, df):
    e = r["risk_regimen[plan @ t=2]"]
    f = r.fits["plan @ t=2"]
    alive = df.Y1.to_numpy() == 0
    risky = alive & (df.W.to_numpy() == 1) & (df.A2.to_numpy() == 1)
    double = risky & (df.A1.to_numpy() == 1)
    c = np.abs(boundary_coefficient(f, 2))
    raw = f.cumulative_unbounded[:, 1]
    clipped = raw < f.cumulative[:, 1]
    late = sum((c[alive & ~risky] > v).any() for v in c[double])
    lo, hi = e.ci if e.supplies_inference else (np.nan, np.nan)
    reach = getattr(e.node.loadings.nodes[0], "reach", None) if e.node else None
    return dict(flag=int((df.Y1 == df.Y2).all()), node=int(e.node is not None),
                psi=e.psi, var=e.variance, lo=lo, hi=hi, status=e.inference, label=e.support.label,
                reach=reach, lower=r.config.g_bounds[0], double=double.sum(), late=late,
                clipped=(clipped & double).sum(), high=(double & (raw > .002000001)).sum(),
                avg_g=raw[double].mean() if double.any() else np.nan)


if __name__ == "__main__":
    count = int(sys.argv[2])
    rows = []
    for n in (500, 2000, 5000):
        for seed in range(35300, 35300 + count):
            df, prob = draw(n, seed)
            for mode in ("known-low", "logit-low", "logit", "tree-low", "tree", "cross", "tree-trim"):
                row = dict(n=n, seed=seed, mode=mode)
                try:
                    row.update(record(fit(df, prob, mode), df))
                except Exception as err:
                    if count == 1:
                        raise
                    row.update(error=type(err).__name__, detail=str(err)[:140])
                rows.append(row)
                if count == 1:
                    print(row)
        print(rev, n, len(rows), flush=True)
    if count > 1:
        pd.DataFrame(rows).to_csv(Path(__file__).with_name("ordinary-" + rev + ".csv"),
                                  index=False, lineterminator="\n")

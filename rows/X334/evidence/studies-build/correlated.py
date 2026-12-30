from pilot import run, read, np, pd, sys
from tests.studies import correlated_contrast_interval as c
from itertools import product
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from unittest.mock import patch
from cleverly.inference import _hidden as hidden

LAWS = {
    "half_hidden": ([0.3, 0.2], [0.3, 0.3], [0.7, 0.5], [0.007, 0.004, 0.001, 0.006]),
    "none_hidden": (
        [0.7, 0.7, 0.7],
        [0.7, 0.6, 0.9],
        [0.3, 0.7, 0.4],
        [0.005, 0.164, 0.004, 0.018, 0.001, 0.031, 0.039, 0.03],
    ),
}


def sample(cell, seed, n=3000):
    g, p, q, risk = LAWS[cell]
    rng = np.random.default_rng(seed)
    k = len(g)
    a = rng.binomial(1, g, (n, k))
    prob = np.array(risk)[a @ (2 ** np.arange(k)[::-1])]
    d = pd.DataFrame(a, columns=[f"A{j + 1}" for j in range(k)]).assign(
        W=rng.normal(size=n), Y=rng.binomial(1, prob)
    )

    def plan(name, u):
        return c.DynamicRegimen(
            name,
            tuple(
                c.Stochastic(
                    lambda h, v=v: np.tile([1 - v, v], (len(h), 1)),
                    f"{name}{j}",
                    density_kind="known",
                )
                for j, v in enumerate(u)
            ),
            rule_kind="known",
        )

    def mean(u):
        return sum(
            r * np.prod(np.where(path, u, 1 - np.array(u)))
            for path, r in zip(product((0, 1), repeat=k), risk, strict=True)
        )

    def poly(m):
        return make_pipeline(PolynomialFeatures(k, interaction_only=True, include_bias=False), m)

    return (
        d,
        mean(p) - mean(q),
        dict(one=plan("one", p), zero=plan("zero", q)),
        poly(c._logistic()),
        poly(c.LinearRegression()),
        c.DummyClassifier(),
    )


def fitted(frame, truth, plans, outcome, pseudo, treatment):
    cols = tuple(x for x in frame if x.startswith("A"))
    fit = c.LTMLE(
        plans,
        reference="zero",
        n_folds=1,
        simultaneous=False,
        random_state=0,
        outcome_learner=outcome,
        pseudo_learner=pseudo,
        treatment_learner=treatment,
    ).fit(frame, outcome="Y", treatment=cols, baseline=("W",), time_varying=((),) * len(cols))
    return next(e for k, e in fit.estimates.items() if k.startswith("ate")), truth


def correlated(label, seed, i):
    if label in LAWS:
        d = sample(label, seed)
        e, t = fitted(*d)
    else:
        d = c._sample(label, c.SIZES[label], seed)
        fit = c._fit_longitudinal if label in ("policy_pair", "two_stochastic") else c._fit_point
        e, t = fit(*d)
    with (
        patch.object(c, "_fit_longitudinal", return_value=(e, t)),
        patch.object(c, "_fit_point", return_value=(e, t)),
    ):
        row = c._row(label, i, d)
    row.update(read(e, t))
    if label in ("none_hidden", "hidden_side", "two_ways") and not row["lost"]:
        orig = hidden.hazard_bound
        mult = 1.5 if label == "two_ways" else 1.25
        with patch.object(hidden, "hazard_bound", lambda *args: min(1.0, mult * orig(*args))):
            wide = hidden.hidden_variance(*(v._record for v in e.components), e.alpha)
        row["wide"] = np.sqrt(1 + wide / e.variance)
    return [row]


if __name__ == "__main__":
    for label in sys.argv[1:] or list(
        dict.fromkeys(
            [
                *LAWS,
                "policy_pair",
                "two_stochastic",
                "thin_tilt",
                "hidden_side",
                "two_ways",
                *c.SIZES,
            ]
        )
    ):
        run(label, correlated, 1000)

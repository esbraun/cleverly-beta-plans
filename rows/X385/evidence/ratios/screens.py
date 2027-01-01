"""Prospective screens. Equal marginal risks make both log truths zero."""

from ratios import *
from sklearn.dummy import DummyClassifier, DummyRegressor
from cleverly.interventions import Rule, Static, Stochastic
from cleverly.longitudinal import DynamicRegimen, LTMLE
from cleverly.estimators import TMLE

routes = ["rule", "share", "three", "end", "event", "single"]


def draw(route, thin, j):
    rng = np.random.default_rng([27010131, routes.index(route), thin, j])
    p = rng.choice([0.006, 0.08, 0.92, 0.994]) if thin else 0.30
    k = 3 if route == "three" else 2
    n = 2400 if route in ("end", "event") else k * 600
    i = np.arange(n)
    s = i // (2 * k) % 2
    a = i % k
    y = rng.binomial(1, p, n)
    frame = pd.DataFrame(dict(S=s, A=a, Y=y))
    opts = dict(
        random_state=17,
        simultaneous=False,
        outcome_learner=DummyClassifier(),
        treatment_learner=DummyClassifier(),
    )

    def mix(h):
        return np.asarray(h["S"]) * (k - 1)

    masks = [(a == v) & (s == b) for v in (0, k - 1) for b in (0, 1)]
    if route == "single":
        r = LTMLE(
            {"mix": DynamicRegimen("mix", (mix,), rule_kind="known"), "fixed": 0},
            reference="fixed",
            n_folds=1,
            **opts,
        ).fit(frame, treatment=["A"], outcome="Y", baseline=["S"])
        names = ["ey_regimen[mix]", "ey_regimen[fixed]"]
    elif route in ("end", "event"):
        frame["B"] = i // 2 % 2
        out = "Y"
        if route == "event":
            frame["E"] = rng.binomial(1, min(0.25, p), n)
            frame.loc[frame.E == 1, "B"] = np.nan
            frame["Y"] = np.maximum(frame.Y, frame.E)
            out = ["E", "Y"]
        r = LTMLE(
            {
                "mix": DynamicRegimen("mix", (mix, 1), rule_kind="known"),
                "fixed": (0, 1),
            },
            reference="fixed",
            n_folds=1,
            pseudo_learner=DummyRegressor(),
            **opts,
        ).fit(frame, treatment=["A", "B"], outcome=out, baseline=["S"])
        masks = [m & (frame.B.to_numpy() == 1) for m in masks]
        names = [
            next(
                x
                for x in reversed(list(r.estimates))
                if x.startswith(("ey", "risk_")) and word in x
            )
            for word in ("mix", "fixed")
        ]
    else:

        def prob(h):
            v = np.asarray(h["S"]) * 0.4
            return np.column_stack([1 - v, v])

        other = (
            Stochastic(prob, name="share", density_kind="known")
            if route == "share"
            else Static(0)
        )
        r = (
            TMLE(
                interventions=[Rule(mix, name="mix", rule_kind="known"), other],
                cross_fit=False,
                **opts,
            )
            .fit(frame, treatment="A", outcome="Y", covariates=["S"])
            .single()
        )
        names = [x for x in r.estimates if x.startswith("ey_regime[")]
    assert len(names) == 2
    rare = min(min(y[m].sum(), m.sum() - y[m].sum()) for m in masks)
    if route == "event":
        early = frame.E.to_numpy()
        rare = min(
            rare,
            min(
                min(early[m].sum(), m.sum() - early[m].sum())
                for m in [(a == v) & (s == b) for v in (0, 1) for b in (0, 1)]
            ),
        )
    out = []
    for kind in ["rr", "or"]:
        try:
            h, m, e = check(r, names, kind)
        except ValueError as exc:
            if "ratio needs both inputs" not in str(exc):
                raise
            out.extend(
                [
                    int(any(r.estimates[x]._level_hits for x in names)),
                    "domain",
                    0,
                    0,
                    0,
                    np.nan,
                    np.nan,
                ]
            )
            continue
        keep = e.supplies_inference
        if h and keep:
            assert m in ("paid", "zero")
            _, rev, f = check(r, names[::-1], kind)
            assert rev == m and np.allclose(f.ci, 1 / np.array(e.ci[::-1]))
        clean = keep and not h and rare >= 10 and not e._flag
        out.extend(
            [
                h,
                m,
                int(keep),
                int(clean),
                int(keep and e.ci[0] <= 1 <= e.ci[1]),
                e.inference_value,
                e.std_error if keep else np.nan,
            ]
        )
    return out

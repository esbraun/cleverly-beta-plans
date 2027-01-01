"""Prospective screens. Equal marginal risks make both log truths zero."""

import numpy as np
import pandas as pd
import warnings
from unittest.mock import patch
from cleverly.inference import _hidden as h
from cleverly.exceptions import DataError

warnings.simplefilter("ignore")
from sklearn.dummy import DummyClassifier, DummyRegressor
from cleverly.interventions import Rule, Static, Stochastic
from cleverly.longitudinal import DynamicRegimen, LTMLE
from cleverly.estimators import TMLE

routes = ["rule", "share", "three", "end", "event", "single"]


def draw(route, thin, j):
    rng = np.random.default_rng([719058624, routes.index(route), thin, j])
    p = rng.choice([0.006, 0.08, 0.92, 0.994]) if thin else 0.30
    k = 3 if route == "three" else 2
    n = 2400 if route in ("end", "event") else k * 600
    i = np.arange(n)
    s = i // (2 * k) % 2
    a = i % k
    y = rng.binomial(1, p, n)
    frame = pd.DataFrame(dict(S=s, A=a, Y=y))
    opts = dict(
        random_state=719058625,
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
    return r, names


def read(r, names):
    a, b = (r.estimates[name] for name in names)
    x, y = a._record, b._record
    counts = (len(a._level_hits), len(b._level_hits))
    for kind in ("diff", "rr", "or"):
        if kind == "diff":
            e = r.contrast(lambda p: p[0] - p[1], names)
            slopes = (1.0, -1.0)
        else:
            if not (0 < a.psi < 1 and 0 < b.psi < 1):
                continue
            e = r.ratio(*names, kind=kind)

            def slope(t):
                return 1 / t if kind == "rr" else 1 / (t * (1 - t))

            slopes = (slope(a.psi), -slope(b.psi))
        if not e.supplies_inference:
            continue
        if not any(counts):
            yield kind, 0, 1.0, 1.0, 1.0
            continue
        assert e._restored
        old = h.hidden_variance(x, y, e.alpha, slopes)

        def add(levels, items):
            return sum(v for _, v in levels) + sum(v for _, v in items)

        with patch.object(h, "_replace_levels", add):
            high = h.hidden_variance(x, y, e.alpha, slopes, level_counts=counts)
        n = e.node.node_variance if e.node else 0.0

        def se(v):
            return np.sqrt(e.variance + max(0.0, v - n))

        assert se(old) <= e.std_error + 1e-12 and e.std_error <= se(high) + 1e-12
        today = se(old)
        if e._several_decisions and today <= 1.3 * (1 + 1e-9) * np.sqrt(e.variance):
            today = np.sqrt(e.variance)
        yield (
            kind,
            1,
            e.std_error / today,
            e.std_error / se(old),
            e.std_error / se(high),
        )


if __name__ == "__main__":
    for route in routes:
        for thin in (0, 1):
            ratios = []
            for j in range(12 if not thin else 100):
                try:
                    r, names = draw(route, thin, j)
                except DataError as exc:
                    if "on every row the outcome regression is fitted on" not in str(
                        exc
                    ):
                        raise
                    continue
                ratios.extend(read(r, names))
            for k in ("diff", "rr", "or"):
                rows = [(x, y, z) for kind, hit, x, y, z in ratios if kind == k and hit]
                n = sum(kind == k for kind, *_ in ratios)
                print(
                    route,
                    thin,
                    k,
                    n,
                    len(rows),
                    *(np.mean(rows, axis=0) if rows else ["-", "-", "-"]),
                    flush=True,
                )

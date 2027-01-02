"""Independent pricing of flat follower sets on X384 records."""

import warnings
import numpy as np
from cleverly.inference import _hidden as h
from cleverly.inference.delta import reference_quantile


def price(x, y):
    p = x.population
    assert p is y.population
    i = np.arange(len(p.rows))
    col = (i, p.taken)
    scale = p.weights.sum() * reference_quantile(0.05)
    # The derivative of I*(T-Q)/g in Y is pi/g, even if T-Q vanishes.
    net = p.weights * (
        x.chances[col] / x.effective[col] - y.chances[col] / y.effective[col]
    )
    full = {}
    hits = 0
    for r in [x, y]:
        active = r.chances[col] > 0
        if np.ptp(p.outcome[active]) == 0:
            continue
        for a in np.unique(p.taken[active]):
            f = active & (p.taken == a)
            if np.ptp(p.outcome[f]) != 0:
                continue
            hits += 1
            f &= net != 0
            if f.any():
                idx = tuple(i[f])
                m = abs(net[f])
                full[idx] = max(
                    full.get(idx, 0.0),
                    (
                        h._cuts(
                            m,
                            m,
                            p.outcome[f],
                            r.prediction[f, a],
                            0.05,
                            prediction_atol=1e-10,
                        )
                        / scale
                    )
                    ** 2,
                )
    bills = dict.fromkeys(sorted(full, key=lambda g: (len(g), g)), 0.0)
    outside = 0.0
    for j, d in enumerate(h._gap(x.chances, y.chances).T):
        for sign, arm in [(1, x), (-1, y)]:
            k = sign * d > 0
            if not k.any():
                continue
            u = abs(d[k]) * p.weights[k]
            v = np.where(p.taken[k] == j, p.outcome[k], np.nan)
            reach = max(
                h._reach(u / p.raw[k, j], u, v, 0.05),
                h._cuts(
                    u / arm.effective[k, j],
                    u,
                    v,
                    arm.prediction[k, j],
                    0.05,
                    prediction_atol=1e-10,
                ),
            )
            credit = (
                np.sum((p.weights[k] * (x.load[k, j] - y.load[k, j])) ** 2)
                / p.weights.sum() ** 2
            )
            pay = max(0.0, (reach / scale) ** 2 - credit)
            subset = set(i[k & (p.taken == j)])
            for g in bills:
                if subset and subset.issubset(g):
                    bills[g] += pay
                    break
            else:
                outside += pay
    old = h.adaptive_variance(x, y, 0.05)
    assert old is not None and np.isclose(
        old, outside + sum(bills.values()), atol=1e-15, rtol=1e-12
    )
    new = outside + sum(max(v, full[k]) for k, v in bills.items())
    all_full = sum(full.values())
    assert max(old, all_full) - 1e-14 <= new <= old + all_full + 1e-14
    if hasattr(h, "_adaptive_levels"):
        built = h.adaptive_variance(x, y, 0.05, level_count=hits)
        np.testing.assert_allclose(built, new, atol=1e-15, rtol=1e-12)
    return tuple(map(float, (old, all_full, new, old + all_full)))


def example(rng=None):
    i = np.arange(96)
    a = i % 2
    v = i // 2 % 2
    w = np.ones(96) if rng is None else rng.uniform(0.01, 5, len(i))
    p = h.AdaptivePopulation(i, w, a, (a * v).astype(float), np.full((96, 2), 0.5))

    def record(b):
        if rng is None:
            u = np.where(a, 0.2 + 0.3 * b, 0.6)
            g = np.full((96, 2), 0.25 + 0.25 * b)
        else:
            u = rng.uniform(0.01, 0.99, len(i))
            u[i % 7 == 0] = 0.5
            u[i % (5 + b) == 0] = 0
            g = rng.uniform(0.1, 0.95, (96, 2))
        prob = np.column_stack((u, 1 - u))
        q = np.full_like(g, 0.2)
        e = np.where(a[:, None] == [0, 1], (prob * p.outcome[:, None] - q) / g, 0.0)
        return h.AdaptiveRecord(p, prob, g, q, e)

    return record(0), record(1)


def check_fit():
    import pandas as pd
    from sklearn.dummy import DummyClassifier
    from cleverly.estimators import AdaptiveIPTW
    from cleverly.interventions import Rule, Static
    from cleverly.estimators.serialize import loads, dumps
    from tests.studies import adaptive_iptw_laws as laws

    rng = np.random.default_rng(719058634)
    n = 2400
    s = rng.binomial(1, 0.12, n)
    a = rng.binomial(1, 0.22, n)
    y = np.where(s * a, 0, rng.binomial(1, 0.25, n)).astype(float)
    frame = pd.DataFrame(
        dict(
            A=a,
            Y=y,
            S=s,
            X=rng.normal(size=n),
            Z=np.arange(n) % 2,
            w=rng.uniform(0.1, 3, n),
        )
    )
    for missing in (False, True):
        data = frame.copy()
        if missing:
            data.loc[data.index % 17 == 0, "Y"] = np.nan
            data["observed"] = data.Y.notna().astype(int)
        opts = dict(
            interventions=[
                Static(0, name="never"),
                Rule(lambda w: np.asarray(w["S"]), name="mix", rule_kind="known"),
            ],
            cross_fit=True,
            n_folds=3,
            random_state=719058635,
            repeats=1 if missing else 3,
            simultaneous=False,
            reduced_outcome_learner=laws.DesignBasisGLM(1),
        )
        if missing:
            opts.update(missingness_learner=DummyClassifier())
        est = AdaptiveIPTW(**opts)
        r = est.fit(
            data,
            delta="observed" if missing else None,
            outcome="Y",
            treatment="A",
            covariates=["S", "X", "Z"],
            treatment_probabilities=np.tile([0.78, 0.22], (n, 1)),
            strata=["Z"],
            weights="w",
            mechanism_law="target",
        ).single()
        saved = loads(dumps(r))

        def bills(estimates):
            diffs = [e for k, e in estimates.items() if k.startswith("ate")]
            assert len(diffs) == 3
            if missing:
                assert all(
                    not e.supplies_inference and not e._adaptive_pair for e in diffs
                )
                return []
            results = [price(*e._adaptive_pair) for e in diffs]
            if hasattr(h, "_adaptive_levels"):
                for e, (_, _, amount, _) in zip(diffs, results, strict=True):
                    assert e._restored and e._adaptive_checked
                    np.testing.assert_allclose(e._added, amount, atol=1e-15, rtol=1e-12)
            return results

        if missing:
            bills(saved.estimates)
            print("missing outcome: all three comparisons outside known mechanism")
        else:
            for j, (draw, other) in enumerate(
                zip(r.repeats, saved.repeats, strict=True)
            ):
                assert bills(draw.estimates) == bills(other.estimates)
                print("weighted split", j, "overall and strata", bills(draw.estimates))
            if hasattr(h, "_adaptive_levels"):
                for k, item in saved.estimates.items():
                    if k.startswith("ate"):
                        assert item._restored and item._split_added
                        assert item.ci == r.estimates[k].ci
                for k, e in saved.repeats[0].estimates.items():
                    if k.startswith("ate"):
                        old, _, amount, high = price(*e._adaptive_pair)
                        print(
                            k,
                            "SE ratios",
                            *(
                                float(
                                    np.sqrt((e.variance + amount) / (e.variance + alt))
                                )
                                for alt in (old, high)
                            ),
                        )
            for bounds in [(0.3, 0.7), (0.01, 0.99)]:
                replay, _ = est.retarget(
                    r.data, r.nuisance, estimands=["ate_regime"], g_bounds=bounds
                )
                print("replay", bounds, bills(replay))


if __name__ == "__main__":
    print("old full new always")
    print("equal on flat level", *price(*example()))
    rng = np.random.default_rng(719058633)
    for _ in range(400):
        x, y = example(rng)
        np.testing.assert_allclose(price(x, y), price(y, x), atol=1e-14, rtol=1e-12)
    print("400 weighted overlaps, both orders, 3 inequalities passed")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        check_fit()

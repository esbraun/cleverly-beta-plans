"""Exploratory fits to raw medians. No timing and no new data draws."""

from replay import grid, single, median, factor
from collections import defaultdict
import numpy as np
from scipy.optimize import least_squares


def sample(pair):
    groups = defaultdict(list)
    for d in grid:
        if (
            not d["filler"]
            and d["kind"] != "triple"
            and d["threads"] == 1
            and (d["member"], d["task"]) == pair
        ):
            groups[d["cell"]].append(d)

    def row(d, v, prev):
        return [
            d["rows"],
            *d.get("counts", d.get("counts_binary_coded_mid_dense")),
            prev or 0.5,
            v,
        ]

    a = np.array(
        [
            row(
                g[0],
                median(x["cpu_s"] for x in g),
                median(x["observed_prev"] or 0.5 for x in g),
            )
            for g in groups.values()
        ]
    )
    b = np.array(
        [
            row(d, d["cpu_s_raw"], d["prevalence"])
            for d in single
            if (d["member"], d["task"]) == pair
        ]
    )
    return a, b


def predict(t, x, form):
    n, b, c, m, d, pi, y = x.T
    p = b + c + m + d
    if form.startswith("L"):
        k = 0.8 * n / p
        z = [np.ones_like(n), n, n * p, n * p * p, p * p]
        if form != "L1":
            z.append(p * p / (k - 1))
        if form == "LB":
            z[-1] *= 1 + b / p
        return np.column_stack(z) @ np.exp(t)
    f, g, a, h, u, v = np.exp(t[:6])
    beta, eb, ec, em, ed, r = t[6:12]
    l = np.log2(n / 10)
    mid = {
        "pool": v * l**ed,
        "flat": u * 10000 / n,
        "width": u * l,
        "rare": u * l,
        "scan": u * l,
        "linear": u + 0 * n,
        "tied": u * l**ed,
    }[form]
    return (
        f
        + g * n
        + p ** (beta - 1)
        * n
        * (
            a * b * l**eb
            + h * c * l**ec
            + mid * m
            + v
            * d
            * l**ed
            * (
                (
                    1
                    - t[12]
                    * np.sqrt(d / 106)
                    * np.log(np.maximum(0.0784, 4 * pi * (1 - pi)))
                )
                if form == "width"
                else ((4 * pi * (1 - pi)) ** (-t[12]) if len(t) > 12 else 1)
            )
        )
    ) * (
        np.maximum(0.0784, 4 * pi * (1 - pi)) if form == "width" else 4 * pi * (1 - pi)
    ) ** r


def fit(x, form, cls):
    if form.startswith("L"):
        t = np.log([0.03, 1e-7, 5e-8, 1e-11, 1e-7, 1e-6][: 5 if form == "L1" else 6])
        bounds = (-40, 5)
    else:
        t = [
            -1,
            -11,
            -13,
            -12,
            -12,
            -12,
            0.55 if cls else 0.99,
            0.8,
            0.8,
            0.8,
            0.8,
            0.1 if cls else 0,
        ]
        bounds = (
            [-40] * 6 + [0.3 if cls else 0.7] + [0] * 4 + [0],
            [5] * 6 + [1 if cls else 1.1] + [1.5] * 4 + [1 if cls else 1e-12],
        )
    if form.startswith("L"):
        return least_squares(
            lambda t: np.log(predict(t, x, form) / x[:, -1]), t, bounds=bounds
        ).x
    if form in ("rare", "width"):
        t.append(0.15)
        bounds[0].append(0)
        bounds[1].append(1)
    t = np.array(t, dtype=float)
    active = (
        [0, 1, 2, 3, 5, 6, 7, 8, 10]
        + ([4] if form != "pool" else [])
        + ([11] if cls else [])
    )
    if form in ("rare", "width"):
        active.append(12)

    def residual(z):
        t[active] = z
        return np.log(predict(t, x, form) / x[:, -1])

    res = least_squares(
        residual, t[active], bounds=np.array(bounds)[:, active], max_nfev=3000
    )
    t[active] = res.x
    return t


pairs = [("random_forest", t) for t in ("classification", "regression")] + [
    ("lasso", "regression")
]
if __name__ == "__main__":
    for pair in pairs:
        a, b = sample(pair)
        cls = pair[1] == "classification"
        print(pair, len(a), len(b))
        forest = pair[0] == "random_forest"
        for form in (
            ["pool", "flat", "linear", "tied", "scan"]
            + (["rare", "width"] if cls else [])
            if forest
            else ["L1", "L2", "LB"]
        ):
            for cut in [0] if forest else [1.25, 2]:
                x, y = [z[0.8 * z[:, 0] / z[:, 1:5].sum(axis=1) >= cut] for z in (a, b)]
                t = fit(x, form, cls)

                def summary(z):
                    r = predict(t, z, form) / z[:, -1]
                    return (
                        len(z),
                        round(float(np.mean(np.log(r) ** 2) ** 0.5), 4),
                        round(float(max(map(factor, r))), 4),
                        int(sum(factor(i) > 1.5 for i in r)),
                    )

                print(form, cut, summary(x), summary(y), t.round(3))
                for z in (x, y):
                    for w, r in zip(z, predict(t, z, form) / z[:, -1]):
                        if (
                            (forest and w[3] == sum(w[1:5]))
                            or (not forest and 0.8 * w[0] / sum(w[1:5]) < 2)
                            or factor(r) > 1.5
                        ):
                            print(int(w[0]), list(map(int, w[1:5])), round(float(r), 3))

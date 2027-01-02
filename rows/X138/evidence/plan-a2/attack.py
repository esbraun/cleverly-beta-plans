from forms import *
from itertools import product
from cleverly.learners import _cost as cost
from cleverly._planned_fits import _prevalence

for k in [32, 33, 255, 256]:
    v = np.r_[np.zeros(1024), np.arange(k)]
    print("cardinality", k, [cost.column_class(z) for z in (v, v[::-1], v * 1000)])
print(
    "empty prices",
    len(cost.COSTS),
    cost.fit_seconds("random_forest", "classification", 18000, (0, 0, 60, 0)),
)
print("prevalence", [_prevalence(np.array(y)) for y in ([], [0], [1], [0, 1])])
for pair in pairs:
    a, b = sample(pair)
    if pair == pairs[2]:
        a = a[0.8 * a[:, 0] >= 1.25 * a[:, 1:5].sum(axis=1)]
    form = "LB" if pair == pairs[2] else ("width" if pair == pairs[0] else "scan")
    t = fit(a, form, pair == pairs[0])
    r = predict(t, a, form) / a[:, -1]
    i = np.argmax(abs(np.log(r)))
    print(
        pair,
        "worst grid",
        a[i],
        float(r[i]),
        "miss count",
        sum(factor(x) > 1.5 for x in r),
    )
    print(
        "reversed fit max factor",
        max(
            map(
                factor,
                predict(fit(a[::-1], form, pair == pairs[0]), b, form)
                / predict(t, b, form),
            )
        ),
    )
    if pair != pairs[2]:
        for z in (a, b):
            for w in z:
                if w[3] == sum(w[1:5]):
                    print(
                        "pure mid",
                        int(w[0]),
                        int(w[3]),
                        "cpu",
                        w[-1],
                        "normalized",
                        w[-1] / w[0] / w[3] ** t[6],
                    )
    else:
        for n in [499, 500, 501, 504, 560, 800]:
            p = 320
            print(
                "boundary",
                n,
                0.8 * n / p,
                "LB seconds by binary count 0,160,320",
                predict(
                    t,
                    np.array([[n, j, 0, 0, p - j, 0.5, 0] for j in (0, 160, 320)]),
                    form,
                )
                if n >= 500
                else "refuse",
            )


# Exact normalized forest fixture, beta=.5. Old joint corner loses dense-only.
def score(m, d):
    return (0.1 * m + 4 * d) / (m + d) ** 0.5


print(
    "joint, max",
    score(99, 1),
    max(score(m, d) for m, d in product(range(100), range(2)) if m + d),
)
x, y = sample(pairs[0])
for form in ("scan", "width"):
    t = fit(x, form, True)
    print(
        form,
        "dense 355 rare predicted",
        predict(t, np.array([[10000, 0, 0, 0, 355, 0.0203, 1]]), form)[0],
    )
    for p in [0, 0.02, 0.5, 1]:
        if form == "width":
            print(
                "pi",
                p,
                "48 dense",
                predict(t, np.array([[9201, 0, 0, 0, 48, p, 1]]), form)[0],
            )
    for j in [0, 1, 2, 3]:
        z = x[:, j + 1] > 0
        if form == "width" and j == 3:
            # Withhold just the wide, rare pure dense cells to check the extra term.
            z = (x[:, 4] >= 100) & (x[:, 5] < 0.1) & (x[:, 1:4].sum(axis=1) == 0)
            u = fit(x[~z], form, True)
            ratios = predict(u, x[z], form) / x[z, -1]
            print(
                "wide rare absent in training",
                len(ratios),
                "max factor",
                max(map(factor, ratios)),
            )

"""Best simultaneous prediction if both medians were known."""

from forms import pairs, sample, fit, predict, factor, single
from math import sqrt

for pair in pairs:
    a, b = sample(pair)
    ds = [d for d in single if (d["member"], d["task"]) == pair]
    if pair == pairs[2]:
        a = a[0.8 * a[:, 0] >= 1.25 * a[:, 1:5].sum(axis=1)]
    form = "LB" if pair == pairs[2] else ("width" if pair == pairs[0] else "scan")
    preds = predict(fit(a, form, pair == pairs[0]), b, form)
    worst = [0] * 3
    for d, y in zip(ds, preds):
        raw, adj = d["cpu_s_raw"], d["cpu_s"]
        o = sqrt(raw * adj)
        vals = [
            max(factor(p / raw), factor(p / adj))
            for p in [d["attempt4_predicted_s"], y, o]
        ]
        worst = list(map(max, worst, vals))
        if vals[0] > 1.5:
            print(
                pair,
                "permitted",
                max(raw, adj) / 1.5,
                min(raw, adj) * 1.5,
                "min reduction",
                1 - 1.5 / vals[0],
                "candidate",
                float(y),
                "oracle",
                o,
                "factors",
                list(map(float, vals)),
            )
    print("worst old proposed oracle", list(map(float, worst)))
